# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Federation: Signed result manifests for result sharing."""

from datetime import datetime, timezone
from typing import Any, Dict, List
from pydantic import BaseModel

class FederationManifest(BaseModel):
    """A signed manifest describing shared evaluation results."""
    version: str = "0.1.0"
    creator: str
    timestamp: datetime = datetime.now(timezone.utc)
    results_cid: str
    pack_id: str
    model_id: str
    accuracy: float
    signature: str
    public_key: str
