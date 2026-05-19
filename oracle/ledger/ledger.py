# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Ledger™: Cryptographically signed, append-only audit log."""

import hashlib
import json
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Union

import nacl.encoding
import structlog
from sqlalchemy import Column, Integer, String, JSON, DateTime, LargeBinary, Float, select, desc
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

from oracle.config import config
from oracle.ledger.signing import OracleSigner

logger = structlog.get_logger(__name__)
Base = declarative_base()


class LedgerEntry(Base):
    """SQLAlchemy model for a ledger event."""
    __tablename__ = "oracle_ledger"

    sequence_number = Column(Integer, primary_key=True, autoincrement=True)
    event_id = Column(String(36), unique=True, nullable=False, default=lambda: str(uuid.uuid4()))
    timestamp = Column(Float, nullable=False)  # Unix epoch milliseconds
    session_id = Column(String(255), index=True)
    agent_id = Column(String(255), index=True)
    event_type = Column(String(100), nullable=False)
    payload = Column(JSON, nullable=False)
    previous_hash = Column(String(64), nullable=True)  # SHA-256
    event_hash = Column(String(64), nullable=False)    # SHA-256
    signature = Column(String(255), nullable=False)   # Ed25519 Base64
    public_key = Column(String(255), nullable=False)   # Ed25519 Base64


class OracleLedger:
    """Manages the append-only audit log with cryptographic integrity."""

    def __init__(self, db_url: Optional[str] = None):
        """Initialize the ledger with a database connection.
        
        Args:
            db_url: Async SQLAlchemy database URL. Defaults to config.database_url.
        """
        self.db_url = db_url or config.database_url
        if "sqlite" in self.db_url:
            # Handle SQLite async path correctly
            if not self.db_url.startswith("sqlite+aiosqlite"):
                self.db_url = self.db_url.replace("sqlite", "sqlite+aiosqlite")
        
        self.engine = create_async_engine(self.db_url)
        self.async_session = async_sessionmaker(self.engine, expire_on_commit=False)

    async def initialize(self) -> None:
        """Create tables if they don't exist."""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("ledger_initialized", db_url=self.db_url)

    def _compute_hash(self, data: Dict[str, Any]) -> str:
        """Compute SHA-256 hash of a dictionary."""
        serialized = json.dumps(data, sort_keys=True).encode("utf-8")
        return hashlib.sha256(serialized).hexdigest()

    async def append(self, 
                     event_type: str, 
                     payload: Dict[str, Any], 
                     signer: OracleSigner,
                     session_id: Optional[str] = None, 
                     agent_id: Optional[str] = None) -> LedgerEntry:
        """Append a new event to the ledger.
        
        Args:
            event_type: Category of the event.
            payload: Event data.
            signer: Signer instance with private key.
            session_id: Optional session identifier.
            agent_id: Optional agent identifier.
            
        Returns:
            LedgerEntry: The persisted ledger entry.
        """
        async with self.async_session() as session:
            # 1. Get the hash of the previous entry
            result = await session.execute(
                select(LedgerEntry).order_by(desc(LedgerEntry.sequence_number)).limit(1)
            )
            previous_entry = result.scalar_one_or_none()
            previous_hash = previous_entry.event_hash if previous_entry else "0" * 64

            # 2. Prepare the event data for hashing
            # Use Unix epoch milliseconds for absolute determinism
            timestamp_ms = time.time() * 1000
            event_data = {
                "event_type": event_type,
                "payload": payload,
                "previous_hash": previous_hash,
                "session_id": session_id,
                "agent_id": agent_id,
                "timestamp": timestamp_ms
            }
            
            event_hash = self._compute_hash(event_data)
            
            # 3. Sign the event hash
            signature = signer.sign(event_hash)
            public_key = signer.signing_key.verify_key.encode(
                encoder=nacl.encoding.Base64Encoder
            ).decode("utf-8")

            # 4. Create and persist the entry
            entry = LedgerEntry(
                event_type=event_type,
                payload=payload,
                session_id=session_id,
                agent_id=agent_id,
                previous_hash=previous_hash,
                event_hash=event_hash,
                signature=signature,
                public_key=public_key,
                timestamp=timestamp_ms
            )
            
            session.add(entry)
            await session.commit()
            await session.refresh(entry)
            
            logger.info("event_appended", 
                        event_id=entry.event_id, 
                        seq=entry.sequence_number, 
                        hash=entry.event_hash)
            return entry

    async def verify_chain(self, from_seq: int = 0) -> bool:
        """Verify the integrity of the entire ledger chain.
        
        Args:
            from_seq: Starting sequence number for verification.
            
        Returns:
            bool: True if the chain is intact, False if any tampering is detected.
        """
        async with self.async_session() as session:
            result = await session.execute(
                select(LedgerEntry).where(LedgerEntry.sequence_number >= from_seq).order_by(LedgerEntry.sequence_number)
            )
            entries = result.scalars().all()
            
            if not entries:
                return True

            for i, entry in enumerate(entries):
                # 1. Verify hash integrity
                event_data = {
                    "event_type": entry.event_type,
                    "payload": entry.payload,
                    "previous_hash": entry.previous_hash,
                    "session_id": entry.session_id,
                    "agent_id": entry.agent_id,
                    "timestamp": entry.timestamp
                }
                computed_hash = self._compute_hash(event_data)
                
                if computed_hash != entry.event_hash:
                    logger.error("integrity_failure", 
                                 reason="hash_mismatch", 
                                 seq=entry.sequence_number,
                                 expected=entry.event_hash,
                                 computed=computed_hash)
                    return False

                # 2. Verify signature
                if not OracleSigner.verify(entry.event_hash, entry.signature, entry.public_key):
                    logger.error("integrity_failure", 
                                 reason="signature_invalid", 
                                 seq=entry.sequence_number)
                    return False

                # 3. Verify chain linkage
                if i > 0:
                    prev_entry = entries[i-1]
                    if entry.previous_hash != prev_entry.event_hash:
                        logger.error("integrity_failure", 
                                     reason="chain_broken", 
                                     seq=entry.sequence_number)
                        return False
            
            return True

    async def get_session_events(self, session_id: str) -> List[LedgerEntry]:
        """Retrieve all events for a specific session."""
        async with self.async_session() as session:
            result = await session.execute(
                select(LedgerEntry).where(LedgerEntry.session_id == session_id).order_by(LedgerEntry.sequence_number)
            )
            return result.scalars().all()

    async def get_root_hash(self) -> str:
        """Get the latest hash in the ledger (the tip of the Merkle chain)."""
        async with self.async_session() as session:
            result = await session.execute(
                select(LedgerEntry).order_by(desc(LedgerEntry.sequence_number)).limit(1)
            )
            entry = result.scalar_one_or_none()
            return entry.event_hash if entry else "0" * 64
