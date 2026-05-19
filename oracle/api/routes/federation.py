# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE API: Federation and community sharing routes."""

from typing import List
from fastapi import APIRouter, HTTPException, Depends, Request
from oracle.federation.manifest import FederationManifest
from oracle.federation.registry import CommunityRegistry

router = APIRouter()


@router.post("/share")
async def share_result(manifest: FederationManifest):
    """Share a signed result manifest with the community registry."""
    registry = CommunityRegistry()
    success = await registry.share_result(manifest)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to share result.")
    return {"status": "shared", "manifest_id": manifest.results_cid}


@router.get("/results/{pack_id}")
async def list_community_results(pack_id: str):
    """List results shared by the community for a specific pack."""
    registry = CommunityRegistry()
    return await registry.list_community_results(pack_id)
