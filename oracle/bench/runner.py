# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""ORACLE Bench Runner: Evaluation harness for models and agents."""

import asyncio
import hashlib
import json
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import structlog

from oracle.adapters.base import BaseModelAdapter, Message
from oracle.ledger.signing import OracleSigner

logger = structlog.get_logger(__name__)


@dataclass
class BenchItem:
    """A single evaluation item (e.g., a question)."""
    id: str
    prompt: str
    expected_answer: str
    category: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


@dataclass
class BenchResult:
    """Result of a benchmark run."""
    pack_id: str
    model_id: str
    accuracy: float
    total_items: int
    correct_items: int
    duration_seconds: float
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    item_results: List[Dict[str, Any]] = field(default_factory=list)
    contamination_score: float = 0.0
    hardware_profile: Dict[str, Any] = field(default_factory=dict)


class OracleBenchRunner:
    """Executes benchmarks against models and records reproducible results."""

    def __init__(self, signer: Optional[OracleSigner] = None):
        """Initialize the bench runner."""
        self.signer = signer

    def _compute_file_hash(self, path: Path) -> str:
        """Compute SHA-256 hash of a file."""
        sha256_hash = hashlib.sha256()
        with open(path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()

    async def run(self, 
                  pack_id: str, 
                  items: List[BenchItem], 
                  model_adapter: BaseModelAdapter,
                  n_shots: int = 0,
                  seed: int = 42) -> BenchResult:
        """Run a benchmark pack against a model.
        
        Args:
            pack_id: ID of the benchmark pack.
            items: List of items to evaluate.
            model_adapter: Adapter for the model to test.
            n_shots: Number of few-shot examples to include.
            seed: Random seed for reproducibility.
            
        Returns:
            BenchResult: Detailed evaluation results.
        """
        logger.info("starting_bench", pack_id=pack_id, model_id=model_adapter.model_id, count=len(items))
        
        start_time = time.time()
        correct_count = 0
        item_results = []

        for item in items:
            # Construct prompt (handling few-shot if needed)
            prompt = item.prompt
            
            try:
                response = await model_adapter.complete(prompt)
                prediction = response.text.strip()
                
                # Simple accuracy check (can be improved with scoring methods)
                is_correct = (prediction.lower() == item.expected_answer.lower())
                if is_correct:
                    correct_count += 1
                
                item_results.append({
                    "item_id": item.id,
                    "prediction": prediction,
                    "expected": item.expected_answer,
                    "is_correct": is_correct,
                    "latency_ms": response.latency_ms
                })
            except Exception as e:
                logger.error("bench_item_failed", item_id=item.id, error=str(e))
                item_results.append({
                    "item_id": item.id,
                    "error": str(e),
                    "is_correct": False
                })

        duration = time.time() - start_time
        accuracy = (correct_count / len(items)) if items else 0.0
        
        result = BenchResult(
            pack_id=pack_id,
            model_id=model_adapter.model_id,
            accuracy=accuracy,
            total_items=len(items),
            correct_items=correct_count,
            duration_seconds=duration,
            item_results=item_results,
            hardware_profile={
                "os": os.name,
                "timestamp": datetime.now(timezone.utc).isoformat()
            }
        )
        
        logger.info("bench_completed", pack_id=pack_id, accuracy=accuracy)
        return result

    def sign_result(self, result: BenchResult) -> Dict[str, Any]:
        """Sign a benchmark result for reproducibility."""
        if not self.signer:
            raise ValueError("No signer provided for signing benchmark results.")
            
        data = {
            "pack_id": result.pack_id,
            "model_id": result.model_id,
            "accuracy": result.accuracy,
            "timestamp": result.timestamp.isoformat(),
            "item_results_hash": hashlib.sha256(json.dumps(result.item_results).encode()).hexdigest()
        }
        
        signature = self.signer.sign(data)
        public_key = self.signer.signing_key.verify_key.encode(
            encoder=nacl.encoding.Base64Encoder
        ).decode("utf-8")
        
        return {
            "result": data,
            "signature": signature,
            "public_key": public_key
        }
