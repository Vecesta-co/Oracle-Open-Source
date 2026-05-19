# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Federation: IPFS integration for decentralized sharing."""

import httpx
from typing import Any, Dict, Optional
from oracle.config import config

class IPFSClient:
    """Client for interacting with a local or remote IPFS node."""

    def __init__(self, base_url: Optional[str] = None):
        self.base_url = base_url or config.ipfs_url

    async def add_file(self, content: bytes) -> str:
        """Add content to IPFS and return the CID."""
        async with httpx.AsyncClient() as client:
            files = {'file': content}
            response = await client.post(f"{self.base_url}/api/v0/add", files=files)
            response.raise_for_status()
            return response.json()["Hash"]

    async def get_file(self, cid: str) -> bytes:
        """Retrieve content from IPFS by CID."""
        async with httpx.AsyncClient() as client:
            response = await client.post(f"{self.base_url}/api/v0/cat", params={"arg": cid})
            response.raise_for_status()
            return response.content
