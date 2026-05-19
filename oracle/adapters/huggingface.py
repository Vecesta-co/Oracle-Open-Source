# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""HuggingFace adapter for inference API and local transformers."""

import os
import time
from typing import Any, Dict, List, Optional

import httpx
import structlog

from oracle.adapters.base import BaseModelAdapter, CompletionResult, Message, ToolSpec

logger = structlog.get_logger(__name__)


class HuggingFaceAdapter(BaseModelAdapter):
    """Adapter for interacting with HuggingFace Inference API."""

    def __init__(self, model_id: str, api_key: Optional[str] = None):
        super().__init__(model_id=model_id, provider="huggingface")
        self.api_key = api_key or os.getenv("HUGGINGFACE_API_KEY")
        self.base_url = f"https://api-inference.huggingface.co/models/{model_id}"

    @property
    def supports_tool_calling(self) -> bool:
        return False # Standard HF Inference API does not natively support tool calling schema yet

    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        async with httpx.AsyncClient(timeout=60.0) as client:
            headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
            response = await client.post(
                self.base_url,
                json={"inputs": prompt, "parameters": kwargs},
                headers=headers
            )
            response.raise_for_status()
            data = response.json()
            
            # HF returns list for text-generation
            generated_text = data[0]["generated_text"] if isinstance(data, list) else data.get("generated_text", "")
            
            return CompletionResult(
                text=generated_text,
                usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
                latency_ms=(time.time() - start_time) * 1000,
                model_id=self.model_id,
                provider="huggingface",
                raw_response=data
            )

    async def chat(self, messages: List[Message], **kwargs: Any) -> CompletionResult:
        # Construct prompt from messages (simplistic template)
        prompt = ""
        for m in messages:
            prompt += f"{m.role}: {m.content}\n"
        prompt += "assistant:"
        return await self.complete(prompt, **kwargs)

    async def embed(self, text: str) -> List[float]:
        async with httpx.AsyncClient() as client:
            headers = {"Authorization": f"Bearer {self.api_key}"} if self.api_key else {}
            # Use a specialized embedding model for this call if current model is not for embeddings
            response = await client.post(
                "https://api-inference.huggingface.co/models/sentence-transformers/all-MiniLM-L6-v2",
                json={"inputs": text},
                headers=headers
            )
            response.raise_for_status()
            return response.json()
