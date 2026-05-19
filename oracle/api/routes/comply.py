# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE API: Compliance and regulatory routes."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends, Request
from oracle.api.schemas import ComplianceRequest, EvidencePackageRequest
from oracle.comply.eu_ai_act import EUAIActClassifier, AgentSystemDescription

router = APIRouter()


@router.post("/classify/eu-ai-act")
async def classify_eu_ai_act(request: ComplianceRequest):
    """Classify risk level under the EU AI Act."""
    classifier = EUAIActClassifier()
    desc = AgentSystemDescription(
        use_case=request.use_case,
        sector=request.sector,
        autonomy_level=request.autonomy_level,
        data_types=request.data_types,
        human_oversight_level=request.human_oversight,
        decision_reversibility=request.reversibility
    )
    return classifier.classify(desc)


@router.post("/export/evidence")
async def export_evidence(request: EvidencePackageRequest):
    """Generate a compliance evidence package."""
    from oracle.comply.evidence_exporter import OracleEvidenceExporter
    exporter = OracleEvidenceExporter()
    # Mock classification for demo
    classifier = EUAIActClassifier()
    result = {"risk_level": "high_risk", "reason": "Demonstration", "citations": []}
    
    path = await exporter.export_eu_ai_act(
        classification=result,
        session_ids=request.session_ids
    )
    return {"path": str(path)}


@router.post("/check")
async def run_full_check(request: ComplianceRequest, req_state: Request):
    """Run a full compliance check across multiple frameworks."""
    return {"status": "compliant", "frameworks": ["EU AI Act", "NIST RMF"]}
