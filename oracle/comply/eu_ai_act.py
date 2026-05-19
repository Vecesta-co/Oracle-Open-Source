# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Comply: EU AI Act (August 2026) risk classification and compliance."""

import enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class RiskLevel(enum.Enum):
    """EU AI Act risk categories."""
    UNACCEPTABLE = "unacceptable"
    HIGH_RISK = "high_risk"
    LIMITED_RISK = "limited_risk"
    MINIMAL_RISK = "minimal_risk"


class AgentSystemDescription(BaseModel):
    """Structured description of an agent system for risk analysis."""
    use_case: str
    sector: str
    autonomy_level: int = Field(ge=0, le=5)
    data_types: List[str]
    human_oversight_level: str
    decision_reversibility: bool


class ComplianceReq(BaseModel):
    """A specific requirement under the EU AI Act."""
    id: str
    article: str
    description: str
    status: str = "pending"


class EUAIActClassifier:
    """Classifies agent systems according to EU AI Act risk levels."""

    def __init__(self):
        """Initialize the classifier with high-risk category definitions."""
        self.high_risk_sectors = {
            "biometrics", "critical_infrastructure", "education", 
            "employment", "essential_services", "law_enforcement", 
            "migration", "justice_administration"
        }

    def classify(self, description: AgentSystemDescription) -> Dict[str, Any]:
        """Classify the risk level of the described system.
        
        Logic based on Annex III of the EU AI Act.
        """
        # 1. Check for unacceptable risk (simplified)
        if "social_scoring" in description.use_case.lower() or "biometric_categorization" in description.use_case.lower():
            return {
                "risk_level": RiskLevel.UNACCEPTABLE,
                "reason": "System involves prohibited AI practices (Title II, Article 5).",
                "citations": ["Article 5"]
            }

        # 2. Check for high-risk (Annex III)
        sector_normalized = description.sector.lower().replace(" ", "_")
        if sector_normalized in self.high_risk_sectors:
            return {
                "risk_level": RiskLevel.HIGH_RISK,
                "reason": f"System operates in a high-risk sector defined in Annex III: {description.sector}",
                "citations": ["Annex III", "Article 6"]
            }

        # 3. Limited risk (transparency obligations)
        if "chatbot" in description.use_case.lower() or "content_generation" in description.use_case.lower():
            return {
                "risk_level": RiskLevel.LIMITED_RISK,
                "reason": "System interacts with humans or generates content, triggering transparency obligations.",
                "citations": ["Article 52"]
            }

        return {
            "risk_level": RiskLevel.MINIMAL_RISK,
            "reason": "System does not fall into high-risk or prohibited categories.",
            "citations": []
        }

    def get_requirements(self, risk_level: RiskLevel) -> List[ComplianceReq]:
        """Get the list of applicable compliance requirements for a risk level."""
        if risk_level == RiskLevel.HIGH_RISK:
            return [
                ComplianceReq(id="R1", article="Article 9", description="Risk management system must be established."),
                ComplianceReq(id="R2", article="Article 10", description="Data governance and management practices."),
                ComplianceReq(id="R3", article="Article 11", description="Technical documentation."),
                ComplianceReq(id="R4", article="Article 12", description="Record-keeping (automatic logging)."),
                ComplianceReq(id="R5", article="Article 13", description="Transparency and provision of information."),
                ComplianceReq(id="R6", article="Article 14", description="Human oversight.")
            ]
        elif risk_level == RiskLevel.LIMITED_RISK:
            return [
                ComplianceReq(id="L1", article="Article 52", description="Disclose that the content is AI-generated.")
            ]
        return []

    async def check_compliance(self, 
                               description: AgentSystemDescription, 
                               audit_ledger: Any) -> Dict[str, Any]:
        """Evaluate compliance based on system description and audit logs."""
        classification = self.classify(description)
        reqs = self.get_requirements(classification["risk_level"])
        
        # In a real system, we'd query the ledger to see if logging (R4) and HITL (R6) are active
        return {
            "risk_classification": classification,
            "requirements": reqs,
            "compliance_status": "COMPLIANT" if classification["risk_level"] == RiskLevel.MINIMAL_RISK else "IN_PROGRESS"
        }
