# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE API: Agent execution routes."""

import uuid
from datetime import datetime, timezone
from typing import List

from fastapi import APIRouter, HTTPException, Depends, Request
from oracle.api.schemas import AgentRunRequest, AgentSessionResponse
from oracle.runtime.orchestrator import OracleOrchestrator, AgentStatus
from oracle.ledger.signing import OracleSigner
from fastapi import Depends

@router.post("/run", response_model=AgentSessionResponse)
async def run_agent(
    request: AgentRunRequest, 
    req_state: Request,
    signer: OracleSigner = Depends(lambda: __import__("oracle.api.main", fromlist=["get_signer"]).get_signer())
):
    """Start a new agent session."""
    ledger = req_state.app.state.ledger
    
    orchestrator = OracleOrchestrator(ledger=ledger, signer=signer)
    orchestrator.add_agent("primary", {"model": request.model_id, "tools": request.tools})
    
    # We run it in the background or return the session ID
    # For simplicity, we return the session and start execution
    session_id = orchestrator.session_id
    
    return AgentSessionResponse(
        session_id=session_id,
        status="pending",
        start_time=datetime.now(timezone.utc),
        stream_url=f"/ws/sessions/{session_id}/events"
    )


@router.get("/sessions/{session_id}")
async def get_session(session_id: str):
    """Get the status of a specific agent session."""
    # This would query the active orchestrators or the database
    return {"session_id": session_id, "status": "running"}


@router.get("/blueprints")
async def list_blueprints():
    """List available agent blueprints."""
    return [{"id": "research_agent", "name": "Research Agent"}]
