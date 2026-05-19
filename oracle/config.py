# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Configuration management for ORACLE-OS."""

import os
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class OracleConfig(BaseSettings):
    """Configuration for the ORACLE-OS system.
    
    Reads from environment variables (ORACLE_*) or a .env / config.yaml file.
    """
    
    # Core Paths
    oracle_home: Path = Field(
        default=Path.home() / ".oracle",
        description="Root directory for ORACLE-OS data"
    )
    
    # Database Configuration
    database_url: str = Field(
        default="postgresql+asyncpg://oracle:oracle@localhost:5432/oracle",
        description="Postgres connection string for long-term memory and audit persistence"
    )
    redis_url: str = Field(
        default="redis://localhost:6379/0",
        description="Redis connection string for short-term memory"
    )
    ledger_db_path: Optional[Path] = Field(
        default=None,
        description="Path to local SQLite ledger. Defaults to {oracle_home}/ledger.db"
    )
    
    # Agent Runtime
    default_model_provider: str = Field(
        default="ollama",
        description="Default AI model provider (ollama, openai, anthropic, gemini)"
    )
    ollama_url: str = Field(
        default="http://localhost:11434",
        description="Base URL for local Ollama instance"
    )
    max_agent_steps: int = Field(
        default=50,
        description="Maximum number of steps an agent can take in a single session"
    )
    sandbox_timeout_seconds: int = Field(
        default=30,
        description="Execution timeout for sandboxed tools"
    )
    enable_hitl: bool = Field(
        default=True,
        description="Enable Human-In-The-Loop gating"
    )
    hitl_default_timeout_seconds: int = Field(
        default=300,
        description="Default timeout for HITL approval requests"
    )
    
    # API Configuration
    api_host: str = Field(default="0.0.0.0", description="Host for the FastAPI server")
    api_port: int = Field(default=8000, description="Port for the FastAPI server")
    log_level: str = Field(default="INFO", description="Logging level (DEBUG, INFO, WARNING, ERROR)")
    
    # Evaluation & Federation
    benchmark_registry_url: str = Field(
        default="https://raw.githubusercontent.com/vecesta-co/oracle-os/main/benchmarks/registry.json",
        description="Remote URL for the community benchmark registry"
    )
    enable_federation: bool = Field(
        default=True,
        description="Enable decentralized result sharing via IPFS"
    )
    ipfs_url: str = Field(
        default="http://localhost:5001",
        description="Base URL for Kubo IPFS HTTP API"
    )
    
    # Cryptography
    signing_key_path: Optional[Path] = Field(
        default=None,
        description="Path to the Ed25519 private key. Defaults to {oracle_home}/keyring/oracle.key"
    )

    model_config = SettingsConfigDict(
        env_prefix="ORACLE_",
        env_file=".env",
        extra="ignore",
        str_strip_whitespace=True
    )

    def __init__(self, **values):
        super().__init__(**values)
        # Ensure oracle_home exists
        self.oracle_home.mkdir(parents=True, exist_ok=True)
        
        # Set default paths if not provided
        if not self.ledger_db_path:
            self.ledger_db_path = self.oracle_home / "ledger.db"
            
        if not self.signing_key_path:
            keyring_dir = self.oracle_home / "keyring"
            keyring_dir.mkdir(exist_ok=True)
            self.signing_key_path = keyring_dir / "oracle.key"


# Global configuration instance
config = OracleConfig()
