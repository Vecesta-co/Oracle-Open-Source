# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Comply: Colorado AI Act (SB24-205) compliance checker."""

from datetime import date
from typing import Any, Dict, List, Optional
from pydantic import BaseModel


class Obligation(BaseModel):
    """A compliance obligation under the Colorado AI Act."""
    id: str
    title: str
    description: str
    is_required: bool


class ColoradoAIActChecker:
    """Colorado AI Act (effective July 1, 2026) compliance checker."""

    def is_high_consequence(self, decision_type: str, sector: str) -> bool:
        """Determine if a decision is 'high-consequence' under the Act."""
        high_consequence_sectors = {
            "education", "employment", "financial_services", 
            "healthcare", "housing", "insurance", "legal_services"
        }
        return sector.lower() in high_consequence_sectors

    def get_obligations(self, decision_type: str, sector: str) -> List[Obligation]:
        """Get compliance obligations based on risk profile."""
        is_high = self.is_high_consequence(decision_type, sector)
        
        obligations = [
            Obligation(
                id="CO-1",
                title="Duty of Reasonable Care",
                description="Avoid algorithmic discrimination.",
                is_required=True
            ),
            Obligation(
                id="CO-2",
                title="Consumer Disclosure",
                description="Inform consumers that an AI system is being used.",
                is_required=True
            )
        ]
        
        if is_high:
            obligations.extend([
                Obligation(
                    id="CO-3",
                    title="Impact Assessment",
                    description="Conduct annual algorithm impact assessments.",
                    is_required=True
                ),
                Obligation(
                    id="CO-4",
                    title="Risk Management Program",
                    description="Maintain a risk management program based on NIST RMF.",
                    is_required=True
                )
            ])
            
        return obligations

    def check_annual_assessment_due(self, last_assessment_date: Optional[date]) -> bool:
        """Check if an annual impact assessment is due."""
        if not last_assessment_date:
            return True
        
        today = date.today()
        diff = today - last_assessment_date
        return diff.days >= 365
