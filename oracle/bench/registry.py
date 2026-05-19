# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Bench Registry: Benchmark pack discovery and management."""

import json
from pathlib import Path
from typing import Any, Dict, List, Optional

import httpx
import yaml
import structlog
from pydantic import BaseModel

from oracle.config import config

logger = structlog.get_logger(__name__)


class BenchmarkPackMeta(BaseModel):
    """Metadata for a benchmark pack."""
    id: str
    name: str
    version: str
    description: str
    author: str
    tags: List[str]
    license: str
    dataset_release_date: str
    item_count: int
    scoring_method: str


class OracleBenchRegistry:
    """Client for local and remote benchmark registries."""

    def __init__(self, local_path: Optional[Path] = None):
        """Initialize the registry."""
        self.local_path = local_path or config.oracle_home / "benchmarks"
        self.local_path.mkdir(parents=True, exist_ok=True)
        self.remote_url = config.benchmark_registry_url

    async def list_packs(self) -> List[BenchmarkPackMeta]:
        """List all available benchmark packs (local and remote)."""
        packs = await self._load_local_packs()
        
        try:
            remote_packs = await self._fetch_remote_packs()
            # Merge local and remote, local takes priority for same ID
            existing_ids = {p.id for p in packs}
            for rp in remote_packs:
                if rp.id not in existing_ids:
                    packs.append(rp)
        except Exception as e:
            logger.warning("failed_to_fetch_remote_registry", error=str(e))
            
        return packs

    async def _load_local_packs(self) -> List[BenchmarkPackMeta]:
        """Load packs from the local filesystem."""
        packs = []
        for file in self.local_path.glob("*.yaml"):
            try:
                with open(file, "r") as f:
                    data = yaml.safe_load(f)
                    packs.append(BenchmarkPackMeta(**data))
            except Exception as e:
                logger.error("failed_to_load_local_pack", file=file.name, error=str(e))
        return packs

    async def _fetch_remote_packs(self) -> List[BenchmarkPackMeta]:
        """Fetch the remote registry index."""
        async with httpx.AsyncClient() as client:
            response = await client.get(self.remote_url)
            response.raise_for_status()
            data = response.json()
            return [BenchmarkPackMeta(**p) for p in data]

    async def download_pack(self, pack_id: str) -> Path:
        """Download a benchmark pack from the remote registry."""
        # In a real implementation, this would fetch the full YAML/JSON for the pack
        # For now, we mock the download logic
        logger.info("downloading_pack", pack_id=pack_id)
        # Mock download...
        return self.local_path / f"{pack_id}.yaml"
