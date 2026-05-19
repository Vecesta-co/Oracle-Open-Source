# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Bench Artifact: Self-contained, signed evaluation results."""

import json
import zipfile
from pathlib import Path
from typing import Any, Dict, Optional

import structlog

from oracle.ledger.signing import OracleSigner

logger = structlog.get_logger(__name__)


class BenchArtifactSigner:
    """Signs and bundles evaluation result artifacts."""

    def __init__(self, signer: Optional[OracleSigner] = None):
        """Initialize the artifact signer."""
        self.signer = signer

    def create_artifact(self, 
                        results: Dict[str, Any], 
                        contamination_report: Dict[str, Any],
                        output_path: Path) -> Path:
        """Create a signed .oracle-artifact ZIP file.
        
        The artifact contains:
        - results.json: The raw evaluation data.
        - manifest.json: Metadata and cryptographic signatures.
        - contamination.json: The contamination analysis.
        """
        if not self.signer:
            raise ValueError("Signer required to create an artifact.")

        # Prepare manifest
        manifest = {
            "creator": "ORACLE-OS",
            "version": "0.1.0",
            "timestamp": results.get("timestamp"),
            "model_id": results.get("model_id"),
            "pack_id": results.get("pack_id"),
            "hashes": {
                "results": self._compute_hash(results),
                "contamination": self._compute_hash(contamination_report)
            }
        }
        
        # Sign the manifest
        signature = self.signer.sign(manifest)
        manifest["signature"] = signature
        manifest["public_key"] = self.signer.signing_key.verify_key.encode(
            encoder=nacl.encoding.Base64Encoder
        ).decode("utf-8")

        # Bundle into ZIP
        artifact_path = output_path.with_suffix(".oracle-artifact")
        with zipfile.ZipFile(artifact_path, 'w') as zf:
            zf.writestr("results.json", json.dumps(results, indent=2))
            zf.writestr("contamination.json", json.dumps(contamination_report, indent=2))
            zf.writestr("manifest.json", json.dumps(manifest, indent=2))
            
        logger.info("artifact_created", path=str(artifact_path))
        return artifact_path

    def _compute_hash(self, data: Dict[str, Any]) -> str:
        """Compute hash for data dictionary."""
        return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()

    def verify_artifact(self, artifact_path: Path) -> Dict[str, Any]:
        """Verify the integrity and signature of an .oracle-artifact file."""
        with zipfile.ZipFile(artifact_path, 'r') as zf:
            manifest = json.loads(zf.read("manifest.json"))
            results_raw = zf.read("results.json")
            contamination_raw = zf.read("contamination.json")

        # 1. Verify signatures
        sig = manifest.pop("signature")
        pub_key = manifest.pop("public_key")
        
        if not OracleSigner.verify(manifest, sig, pub_key):
            return {"is_valid": False, "error": "Invalid signature on manifest."}

        # 2. Verify file hashes
        results_hash = hashlib.sha256(results_raw).hexdigest()
        if results_hash != manifest["hashes"]["results"]:
            return {"is_valid": False, "error": "Results hash mismatch."}

        return {"is_valid": True, "manifest": manifest}
