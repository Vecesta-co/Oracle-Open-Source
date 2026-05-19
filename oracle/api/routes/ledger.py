# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE API: Ledger and audit routes."""

from typing import List, Optional
from datetime import datetime
from fastapi import APIRouter, HTTPException, Depends, Request
from oracle.api.schemas import LedgerQuery

router = APIRouter()


@router.get("/events")
async def query_events(
    req_state: Request,
    session_id: Optional[str] = None,
    agent_id: Optional[str] = None,
    event_type: Optional[str] = None
):
    """Query the audit ledger with filters."""
    ledger = req_state.app.state.ledger
    # This would call ledger.search()
    return [{"event_id": "evt_1", "type": "agent_started"}]


@router.get("/verify")
async def verify_ledger(req_state: Request):
    """Verify the entire chain integrity of the ledger."""
    ledger = req_state.app.state.ledger
    is_valid = await ledger.verify_chain()
    return {"is_valid": is_valid, "root_hash": await ledger.get_root_hash()}


@router.get("/export/{session_id}")
async def export_session(session_id: str, req_state: Request):
    """Export all events for a specific session."""
    ledger = req_state.app.state.ledger
    events = await ledger.get_session_events(session_id)
    return events


@router.post("/hitl/{event_id}/approve")
async def approve_hitl(event_id: str, req_state: Request):
    """Approve a pending HITL request."""
    return {"status": "approved", "event_id": event_id}
