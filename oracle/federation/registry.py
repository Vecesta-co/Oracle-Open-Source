# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Federation Registry: Community result sharing client."""

from typing import List
import json
from oracle.federation.manifest import FederationManifest
from oracle.federation.ipfs import IPFSClient

class CommunityRegistry:
    """Client for sharing and discovering evaluation results."""

    def __init__(self):
        self.ipfs = IPFSClient()

    async def share_result(self, manifest: FederationManifest) -> bool:
        """Share a signed result manifest with the community."""
        # 1. Serialize manifest
        manifest_data = manifest.model_dump_json()
        
        # 2. Pin to IPFS
        try:
            cid = await self.ipfs.add_file(manifest_data)
            # Update manifest with CID if not already set
            manifest.results_cid = cid
            return True
        except Exception:
            return False

    async def list_community_results(self, pack_id: str) -> List[FederationManifest]:
        """Discover results shared by the community for a specific pack."""
        # This would typically query an IPNS name or a smart contract / DHT
        # For now, we return empty list as we don't have a global index implemented
        return []
