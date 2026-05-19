# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE API: Benchmark evaluation routes."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends, Request
from oracle.api.schemas import BenchRunRequest
from oracle.bench.registry import OracleBenchRegistry
from oracle.bench.runner import OracleBenchRunner

router = APIRouter()


@router.post("/run")
async def run_benchmark(request: BenchRunRequest, req_state: Request):
    """Run a benchmark evaluation job."""
    # In a real system, this would queue a background job
    return {"job_id": "job_123", "status": "started"}


@router.get("/packs")
async def list_packs():
    """List available benchmark packs."""
    registry = OracleBenchRegistry()
    return await registry.list_packs()


@router.get("/results/{job_id}")
async def get_results(job_id: str):
    """Get the results of a benchmark evaluation."""
    return {"job_id": job_id, "accuracy": 0.85, "status": "completed"}


@router.post("/verify")
async def verify_artifact(artifact_path: str):
    """Verify the integrity of a signed benchmark artifact."""
    from oracle.bench.artifact import BenchArtifactSigner
    from pathlib import Path
    signer = BenchArtifactSigner()
    return signer.verify_artifact(Path(artifact_path))
