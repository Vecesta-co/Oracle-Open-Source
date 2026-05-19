# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Contamination Checker: Detects benchmark data leakage in models."""

import hashlib
from datetime import date
from typing import Dict, List, Optional

import structlog

logger = structlog.get_logger(__name__)


class ContaminationChecker:
    """Analyzes models and datasets for potential training data leakage."""

    def __init__(self):
        """Initialize the checker with a knowledge base of training cutoffs."""
        # This would ideally be loaded from a community-maintained YAML
        self.model_cutoffs: Dict[str, date] = {
            "gpt-4": date(2023, 12, 1),
            "llama3": date(2023, 12, 1),
            "claude-3-5-sonnet": date(2024, 4, 1),
        }

    def check_temporal(self, 
                       model_id: str, 
                       dataset_release_date: date) -> float:
        """Compute a risk score based on temporal overlap.
        
        If model training ended AFTER the dataset was released, there is high risk.
        """
        cutoff = self.model_cutoffs.get(model_id)
        if not cutoff:
            logger.warning("unknown_model_cutoff", model_id=model_id)
            return 0.5  # Neutral risk if unknown
            
        if cutoff > dataset_release_date:
            # High risk: model was trained after the benchmark was public
            return 1.0
        
        return 0.0

    def check_overlap(self, 
                      dataset_hashes: List[str], 
                      training_hashes: List[str]) -> float:
        """Check for exact string matches between dataset and training data (if available)."""
        if not training_hashes:
            return 0.0
            
        intersection = set(dataset_hashes).intersection(set(training_hashes))
        return len(intersection) / len(dataset_hashes) if dataset_hashes else 0.0

    def generate_report(self, 
                        model_id: str, 
                        pack_id: str, 
                        dataset_release_date: str) -> Dict[str, Any]:
        """Generate a contamination risk report."""
        try:
            rel_date = date.fromisoformat(dataset_release_date)
            temporal_risk = self.check_temporal(model_id, rel_date)
        except ValueError:
            temporal_risk = 0.5

        risk_level = "LOW"
        if temporal_risk > 0.8:
            risk_level = "HIGH"
        elif temporal_risk > 0.4:
            risk_level = "MEDIUM"

        return {
            "model_id": model_id,
            "pack_id": pack_id,
            "temporal_contamination_risk": temporal_risk,
            "risk_level": risk_level,
            "recommendation": "Results may be artificially inflated." if risk_level == "HIGH" else "Results are likely reliable."
        }
