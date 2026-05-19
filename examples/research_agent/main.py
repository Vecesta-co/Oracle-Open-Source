# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Example: Sovereign Research Agent using ORACLE-OS."""

import asyncio
from oracle.runtime.orchestrator import OracleOrchestrator
from oracle.ledger.ledger import OracleLedger
from oracle.ledger.signing import OracleSigner

async def run_example():
    print("Starting ORACLE Research Agent Example...")
    
    # Initialize ledger and identity
    ledger = OracleLedger()
    await ledger.initialize()
    
    signer = OracleSigner()
    # In production, load your key; here we generate one
    _, priv = OracleSigner.generate_keypair()
    signer.signing_key = nacl.signing.SigningKey(priv, encoder=nacl.encoding.Base64Encoder)

    async with OracleOrchestrator(ledger=ledger, signer=signer) as orchestrator:
        orchestrator.add_agent("planner", {"model": "llama3", "task": "Create research plan"})
        orchestrator.add_agent("researcher", {"model": "llama3", "task": "Search for academic papers"}, dependencies=["planner"])
        orchestrator.add_agent("summarizer", {"model": "llama3", "task": "Summarize findings"}, dependencies=["researcher"])

        print(f"Session ID: {orchestrator.session_id}")
        result = await orchestrator.run({"goal": "Research the impact of sovereign AI runtimes"})
        
        print(f"Status: {result.status}")
        print(f"Final Root Hash: {await ledger.get_root_hash()}")

if __name__ == "__main__":
    asyncio.run(run_example())
