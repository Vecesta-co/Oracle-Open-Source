# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

import pytest
import nacl.signing
from oracle.ledger.ledger import OracleLedger
from oracle.ledger.signing import OracleSigner

@pytest.mark.asyncio
async def test_ledger_append_and_verify():
    """Test that appending to the ledger and verifying the chain works."""
    # Use in-memory SQLite for testing
    ledger = OracleLedger(db_url="sqlite+aiosqlite:///:memory:")
    await ledger.initialize()
    
    # Setup signer
    pub, priv = OracleSigner.generate_keypair()
    signer = OracleSigner(private_key_b64=priv)
    
    # Append events
    await ledger.append("test_event", {"data": "first"}, signer)
    await ledger.append("test_event", {"data": "second"}, signer)
    
    # Verify chain
    is_valid = await ledger.verify_chain()
    assert is_valid is True

@pytest.mark.asyncio
async def test_ledger_tamper_detection():
    """Test that tampering with the database is detected."""
    ledger = OracleLedger(db_url="sqlite+aiosqlite:///:memory:")
    await ledger.initialize()
    
    pub, priv = OracleSigner.generate_keypair()
    signer = OracleSigner(private_key_b64=priv)
    
    await ledger.append("test_event", {"data": "secure"}, signer)
    
    # Tamper with the database directly using an async session
    async with ledger.async_session() as session:
        from oracle.ledger.ledger import LedgerEntry
        from sqlalchemy import select
        result = await session.execute(select(LedgerEntry))
        entry = result.scalar_one()
        entry.payload = {"data": "tampered"} # Change data without updating hash
        await session.commit()
    
    # Verify chain should now fail
    is_valid = await ledger.verify_chain()
    assert is_valid is False
