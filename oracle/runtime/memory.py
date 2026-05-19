# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Memory Manager: Dual-layer short-term (Redis) and long-term (Postgres) memory."""

import json
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import redis.asyncio as redis
from sqlalchemy import Column, Integer, String, JSON, DateTime, Float, select, delete
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector

from oracle.config import config

Base = declarative_base()


class MemoryRecord(Base):
    """SQLAlchemy model for long-term semantic memory."""
    __tablename__ = "oracle_memory"

    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(String(255), index=True)
    agent_id = Column(String(255), index=True)
    content = Column(String, nullable=False)
    embedding = Column(Vector(1536))  # Default for OpenAI, configurable
    metadata_json = Column(JSON, nullable=True)
    ledger_event_id = Column(String(36), nullable=True)
    timestamp = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    expires_at = Column(DateTime(timezone=True), nullable=True)


class OracleMemoryManager:
    """Manages ephemeral and persistent memory for agents."""

    def __init__(self, redis_url: Optional[str] = None, db_url: Optional[str] = None):
        """Initialize memory connections."""
        self.redis_url = redis_url or config.redis_url
        self.db_url = db_url or config.database_url
        
        # Redis setup
        self.redis = redis.from_url(self.redis_url, decode_responses=True)
        
        # Postgres setup
        self.engine = create_async_engine(self.db_url)
        self.async_session = async_sessionmaker(self.engine, expire_on_commit=False)

    async def initialize(self) -> None:
        """Create database tables and enable pgvector extension."""
        async with self.engine.begin() as conn:
            await conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
            await conn.run_sync(Base.metadata.create_all)

    # Short-term memory (Redis)
    
    async def store_short(self, session_id: str, key: str, value: Any, ttl_seconds: int = 3600) -> None:
        """Store value in short-term memory."""
        redis_key = f"oracle:short:{session_id}:{key}"
        val_str = json.dumps(value)
        await self.redis.set(redis_key, val_str, ex=ttl_seconds)

    async def retrieve_short(self, session_id: str, key: str) -> Any:
        """Retrieve value from short-term memory."""
        redis_key = f"oracle:short:{session_id}:{key}"
        val_str = await self.redis.get(redis_key)
        return json.loads(val_str) if val_str else None

    async def summarize_and_evict(self, 
                                 session_id: str, 
                                 threshold_chars: int = 20000,
                                 model_adapter: Any = None) -> bool:
        """Compress old short-term memory into long-term semantic memory."""
        # Get all conversation history in Redis
        keys = await self.redis.keys(f"oracle:short:{session_id}:*")
        if not keys:
            return False
            
        # For simplicity, we assume 'history' key contains the conversation
        history_key = f"oracle:short:{session_id}:history"
        history_str = await self.redis.get(history_key)
        
        if not history_str or len(history_str) < threshold_chars:
            return False
            
        if not model_adapter:
            from oracle.adapters.ollama import OllamaAdapter
            model_adapter = OllamaAdapter(model_id="llama3")

        # Generate summary
        summary_prompt = f"Summarize the following conversation history concisely for memory retention:\n\n{history_str}"
        summary_resp = await model_adapter.complete(summary_prompt)
        summary_text = summary_resp.text
        
        # Get embedding for the summary
        embedding = await model_adapter.embed(summary_text)
        
        # Store in long-term memory
        await self.store_long(
            session_id=session_id,
            content=summary_text,
            embedding=embedding,
            metadata={"type": "summary", "original_len": len(history_str)}
        )
        
        # Evict (clear history in Redis or truncate it)
        # Here we truncate to keep only the last few messages
        history = json.loads(history_str)
        if isinstance(history, list):
            history = history[-5:] # Keep last 5 messages
            await self.redis.set(history_key, json.dumps(history))
            
        return True

    # Long-term memory (Postgres + pgvector)

    async def store_long(self, 
                         session_id: str, 
                         content: str, 
                         embedding: List[float],
                         metadata: Optional[Dict[str, Any]] = None,
                         agent_id: Optional[str] = None,
                         ledger_event_id: Optional[str] = None,
                         ttl_days: Optional[int] = None) -> None:
        """Store a record in long-term semantic memory."""
        expires_at = None
        if ttl_days:
            from datetime import timedelta
            expires_at = datetime.now(timezone.utc) + timedelta(days=ttl_days)

        async with self.async_session() as session:
            record = MemoryRecord(
                session_id=session_id,
                agent_id=agent_id,
                content=content,
                embedding=embedding,
                metadata_json=metadata,
                ledger_event_id=ledger_event_id,
                expires_at=expires_at
            )
            session.add(record)
            await session.commit()

    async def semantic_search(self, 
                              query_embedding: List[float], 
                              top_k: int = 5,
                              session_id: Optional[str] = None) -> List[MemoryRecord]:
        """Perform a semantic search for similar memory records."""
        async with self.async_session() as session:
            stmt = select(MemoryRecord).order_by(
                MemoryRecord.embedding.cosine_distance(query_embedding)
            ).limit(top_k)
            
            if session_id:
                stmt = stmt.where(MemoryRecord.session_id == session_id)
                
            result = await session.execute(stmt)
            return result.scalars().all()

    async def clear_session(self, session_id: str) -> None:
        """Clear both short and long term memory for a session."""
        # Clear Redis
        keys = await self.redis.keys(f"oracle:short:{session_id}:*")
        if keys:
            await self.redis.delete(*keys)
            
        # Clear Postgres
        async with self.async_session() as session:
            await session.execute(delete(MemoryRecord).where(MemoryRecord.session_id == session_id))
            await session.commit()

    async def run_decay_policy(self) -> int:
        """Remove expired memory records. Returns number of records removed."""
        async with self.async_session() as session:
            now = datetime.now(timezone.utc)
            stmt = delete(MemoryRecord).where(MemoryRecord.expires_at < now)
            result = await session.execute(stmt)
            await session.commit()
            return result.rowcount
