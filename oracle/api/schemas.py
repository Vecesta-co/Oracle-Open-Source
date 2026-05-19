# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Pydantic v2 schemas for ORACLE-OS API."""

from datetime import datetime
from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, ConfigDict, Field


class AgentRunRequest(BaseModel):
    """Request to start an agent session."""
    goal: str
    model_provider: str = "ollama"
    model_id: str = "llama3"
    tools: List[str] = Field(default_factory=list)
    initial_context: Dict[str, Any] = Field(default_factory=dict)
    enable_hitl: bool = True
    
    model_config = ConfigDict(
        str_strip_whitespace=True,
        json_schema_extra={
            "example": {
                "goal": "Analyze the financial reports for Q3 2024",
                "model_provider": "ollama",
                "model_id": "llama3",
                "tools": ["web_search", "calculator"]
            }
        }
    )


class AgentSessionResponse(BaseModel):
    """Response containing session information."""
    session_id: str
    status: str
    start_time: datetime
    stream_url: Optional[str] = None


class BenchRunRequest(BaseModel):
    """Request to run an evaluation benchmark."""
    pack_id: str
    model_provider: str
    model_id: str
    n_shots: int = 0
    seed: int = 42
    sign: bool = True


class LedgerQuery(BaseModel):
    """Filters for querying the audit ledger."""
    session_id: Optional[str] = None
    agent_id: Optional[str] = None
    event_type: Optional[str] = None
    from_timestamp: Optional[datetime] = None
    to_timestamp: Optional[datetime] = None


class ComplianceRequest(BaseModel):
    """Request for risk classification or compliance check."""
    use_case: str
    sector: str
    autonomy_level: int
    data_types: List[str]
    human_oversight: str
    reversibility: bool


class EvidencePackageRequest(BaseModel):
    """Request to generate a compliance evidence package."""
    session_ids: List[str]
    framework: str = "eu_ai_act"
    format: str = "pdf"
