# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE HITL: Human-in-the-loop oversight and gating."""

import asyncio
import enum
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

import structlog

from oracle.ledger.ledger import OracleLedger
from oracle.ledger.signing import OracleSigner

logger = structlog.get_logger(__name__)


class GateType(enum.Enum):
    """Types of HITL gates."""
    BLOCKING = "blocking"  # Execution stops until human response
    TIMEOUT = "timeout"    # Auto-resolves after period
    ASYNC = "async"        # Notification sent, execution continues


class HITLDecision(enum.Enum):
    """Possible outcomes of a human review."""
    APPROVED = "approved"
    REJECTED = "rejected"
    MODIFIED = "modified"
    TIMED_OUT = "timed_out"


@dataclass
class HITLRequest:
    """Represents an outstanding approval request."""
    request_id: str
    action: Dict[str, Any]
    gate_type: GateType
    session_id: str
    timestamp: float = field(default_factory=time.time)
    future: asyncio.Future = field(default_factory=asyncio.Future)


class OracleHITLGate:
    """Manages human oversight for sensitive agent actions."""

    def __init__(self, ledger: Optional[OracleLedger] = None, signer: Optional[OracleSigner] = None):
        """Initialize the HITL gate."""
        self.ledger = ledger
        self.signer = signer
        self.pending_requests: Dict[str, HITLRequest] = {}
        self.webhooks: List[str] = []

    async def _emit_event(self, event_type: str, payload: Dict[str, Any], session_id: str) -> str:
        """Log HITL events to the ledger."""
        if self.ledger and self.signer:
            entry = await self.ledger.append(
                event_type=event_type,
                payload=payload,
                signer=self.signer,
                session_id=session_id
            )
            return entry.event_id
        return ""

    async def request_approval(self, 
                               action: Dict[str, Any], 
                               session_id: str,
                               gate_type: GateType = GateType.BLOCKING, 
                               timeout_seconds: int = 300) -> HITLDecision:
        """Request human approval for an action.
        
        Args:
            action: The action details (e.g., tool call, file write).
            session_id: Session identifier.
            gate_type: The type of gate to apply.
            timeout_seconds: Timeout for the request.
            
        Returns:
            HITLDecision: The human's decision or timeout.
        """
        request_id = f"hitl_{uuid.uuid4().hex[:8]}"
        request = HITLRequest(
            request_id=request_id,
            action=action,
            gate_type=gate_type,
            session_id=session_id
        )
        self.pending_requests[request_id] = request
        
        logger.info("hitl_request_created", 
                    request_id=request_id, 
                    type=gate_type.value,
                    action=action)
        
        await self._emit_event("hitl_requested", {
            "request_id": request_id,
            "gate_type": gate_type.value,
            "action": action
        }, session_id)

        # Notify channels (mocked for now)
        # In real implementation: send to WebSocket, Webhook, etc.
        
        if gate_type == GateType.ASYNC:
            return HITLDecision.APPROVED # Continues immediately

        try:
            # Wait for decision or timeout
            decision = await asyncio.wait_for(request.future, timeout=timeout_seconds)
            return decision
        except asyncio.TimeoutError:
            logger.warning("hitl_request_timeout", request_id=request_id)
            await self._emit_event("hitl_timeout", {"request_id": request_id}, session_id)
            return HITLDecision.TIMED_OUT
        finally:
            self.pending_requests.pop(request_id, None)

    async def provide_decision(self, 
                               request_id: str, 
                               decision: HITLDecision, 
                               comment: Optional[str] = None) -> bool:
        """Provide a human decision for a pending request."""
        request = self.pending_requests.get(request_id)
        if not request:
            return False
            
        if not request.future.done():
            request.future.set_result(decision)
            
        await self._emit_event("hitl_decision", {
            "request_id": request_id,
            "decision": decision.value,
            "comment": comment
        }, request.session_id)
        
        logger.info("hitl_decision_received", 
                    request_id=request_id, 
                    decision=decision.value)
        return True

    def register_webhook(self, url: str) -> None:
        """Register an external webhook for approval notifications."""
        self.webhooks.append(url)
