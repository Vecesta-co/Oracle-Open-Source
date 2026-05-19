# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Ledger Verifier: Independent audit verification tools."""

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from pydantic import BaseModel

from oracle.ledger.signing import OracleSigner


class EventVerificationResult(BaseModel):
    """Result of verifying a single ledger event."""
    sequence_number: int
    event_id: str
    is_valid: bool
    hash_valid: bool
    signature_valid: bool
    chain_valid: bool
    error: Optional[str] = None


class VerificationReport(BaseModel):
    """Full verification report for a ledger."""
    total_events: int
    valid_events: int
    invalid_events: int
    tamper_detected: bool
    first_event_timestamp: Optional[datetime]
    last_event_timestamp: Optional[datetime]
    merkle_root_hash: str
    public_key_fingerprints: List[str]
    details: List[EventVerificationResult]


class OracleLedgerVerifier:
    """Independent auditor for ORACLE-OS ledgers.
    
    This class is designed to have minimal dependencies (sqlite3, hashlib, json, PyNaCl)
    to allow third-party auditors to verify logs without the full ORACLE-OS runtime.
    """

    @staticmethod
    def _compute_hash(data: Dict[str, Any]) -> str:
        """Compute SHA-256 hash of a dictionary."""
        serialized = json.dumps(data, sort_keys=True).encode("utf-8")
        return hashlib.sha256(serialized).hexdigest()

    @staticmethod
    def _get_key_fingerprint(public_key_b64: str) -> str:
        """Get a human-readable fingerprint for a public key."""
        return hashlib.sha256(public_key_b64.encode()).hexdigest()[:16]

    def verify_ledger_file(self, sqlite_path: Union[str, Path]) -> VerificationReport:
        """Verify an entire SQLite ledger file.
        
        Args:
            sqlite_path: Path to the .db file.
            
        Returns:
            VerificationReport: Comprehensive audit report.
        """
        conn = sqlite3.connect(sqlite_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM oracle_ledger ORDER BY sequence_number")
            rows = cursor.fetchall()
        except sqlite3.OperationalError:
            raise ValueError(f"File at {sqlite_path} does not appear to be a valid ORACLE ledger.")
        finally:
            conn.close()

        results = []
        valid_count = 0
        invalid_count = 0
        public_keys = set()
        
        previous_entry_hash = "0" * 64
        
        for row in rows:
            event_id = row['event_id']
            seq = row['sequence_number']
            
            # Extract data for hash verification
            # Handle potential payload deserialization
            payload = json.loads(row['payload']) if isinstance(row['payload'], str) else row['payload']
            
            event_data = {
                "event_type": row['event_type'],
                "payload": payload,
                "previous_hash": row['previous_hash'],
                "session_id": row['session_id'],
                "agent_id": row['agent_id'],
                "timestamp": row['timestamp']
            }
            
            # 1. Verify Hash
            computed_hash = self._compute_hash(event_data)
            hash_valid = (computed_hash == row['event_hash'])
            
            # 2. Verify Signature
            sig_valid = OracleSigner.verify(row['event_hash'], row['signature'], row['public_key'])
            
            # 3. Verify Chain Linkage
            chain_valid = (row['previous_hash'] == previous_entry_hash)
            
            is_valid = hash_valid and sig_valid and chain_valid
            
            error_msg = None
            if not is_valid:
                reasons = []
                if not hash_valid: reasons.append("Hash mismatch")
                if not sig_valid: reasons.append("Invalid signature")
                if not chain_valid: reasons.append("Chain broken")
                error_msg = "; ".join(reasons)
                invalid_count += 1
            else:
                valid_count += 1
            
            results.append(EventVerificationResult(
                sequence_number=seq,
                event_id=event_id,
                is_valid=is_valid,
                hash_valid=hash_valid,
                signature_valid=sig_valid,
                chain_valid=chain_valid,
                error=error_msg
            ))
            
            public_keys.add(self._get_key_fingerprint(row['public_key']))
            previous_entry_hash = row['event_hash']

        first_ts = datetime.fromtimestamp(rows[0]['timestamp'] / 1000, tz=timezone.utc) if rows else None
        last_ts = datetime.fromtimestamp(rows[-1]['timestamp'] / 1000, tz=timezone.utc) if rows else None
        merkle_root = rows[-1]['event_hash'] if rows else "0" * 64

        return VerificationReport(
            total_events=len(rows),
            valid_events=valid_count,
            invalid_events=invalid_count,
            tamper_detected=(invalid_count > 0),
            first_event_timestamp=first_ts,
            last_event_timestamp=last_ts,
            merkle_root_hash=merkle_root,
            public_key_fingerprints=list(public_keys),
            details=results
        )

    def generate_verification_report(self, 
                                      sqlite_path: Union[str, Path], 
                                      output_format: str = "json") -> str:
        """Generate a verification report in the specified format.
        
        Args:
            sqlite_path: Path to the ledger.
            output_format: "json", "html", or "txt".
            
        Returns:
            str: The formatted report.
        """
        report = self.verify_ledger_file(sqlite_path)
        
        if output_format == "json":
            return report.model_dump_json(indent=2)
        
        # Simple text representation
        lines = [
            "ORACLE-OS Audit Verification Report",
            "====================================",
            f"Ledger Path: {sqlite_path}",
            f"Timestamp: {datetime.now().isoformat()}",
            "",
            "Summary:",
            f"  Total Events:      {report.total_events}",
            f"  Valid Events:      {report.valid_events}",
            f"  Invalid Events:    {report.invalid_events}",
            f"  Tamper Detected:   {'YES ❌' if report.tamper_detected else 'NO ✅'}",
            "",
            "Chain Details:",
            f"  Merkle Root:       {report.merkle_root_hash}",
            f"  First Event:       {report.first_event_timestamp}",
            f"  Last Event:        {report.last_event_timestamp}",
            "",
            "Signing Identities (Fingerprints):"
        ]
        for fp in report.public_key_fingerprints:
            lines.append(f"  - {fp}")
            
        return "\n".join(lines)
