# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Ollama adapter for local model inference."""

import time
from typing import Any, Dict, List, Optional

import httpx
import structlog

from oracle.adapters.base import BaseModelAdapter, CompletionResult, Message, ToolSpec
from oracle.config import config

logger = structlog.get_logger(__name__)


class OllamaAdapter(BaseModelAdapter):
    """Adapter for interacting with local Ollama instances."""

    def __init__(self, model_id: str = "llama3", base_url: Optional[str] = None):
        super().__init__(model_id=model_id, provider="ollama")
        self.base_url = base_url or config.ollama_url

    @property
    def supports_tool_calling(self) -> bool:
        # Most modern Ollama models support it via structured output or specific formatting
        # For simplicity, we assume newer models like llama3.1/3.2 support it
        return "3.1" in self.model_id or "3.2" in self.model_id or "tools" in self.model_id

    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json={
                    "model": self.model_id,
                    "prompt": prompt,
                    "stream": False,
                    **kwargs
                }
            )
            response.raise_for_status()
            data = response.json()
            
            return CompletionResult(
                text=data["response"],
                usage={
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0),
                    "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
                },
                latency_ms=(time.time() - start_time) * 1000,
                model_id=self.model_id,
                provider="ollama",
                raw_response=data
            )

    async def chat(self, messages: List[Message], **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        formatted_messages = [
            {"role": m.role, "content": m.content} for m in messages
        ]
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            payload = {
                "model": self.model_id,
                "messages": formatted_messages,
                "stream": False,
                **kwargs
            }
            
            # Add tools if provided and supported
            if "tools" in kwargs:
                payload["tools"] = kwargs["tools"]

            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload
            )
            response.raise_for_status()
            data = response.json()
            message = data["message"]
            
            return CompletionResult(
                text=message.get("content", ""),
                usage={
                    "prompt_tokens": data.get("prompt_eval_count", 0),
                    "completion_tokens": data.get("eval_count", 0),
                    "total_tokens": data.get("prompt_eval_count", 0) + data.get("eval_count", 0)
                },
                latency_ms=(time.time() - start_time) * 1000,
                model_id=self.model_id,
                provider="ollama",
                raw_response=data
            )

    async def embed(self, text: str) -> List[float]:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{self.base_url}/api/embeddings",
                json={
                    "model": self.model_id,
                    "prompt": text
                }
            )
            response.raise_for_status()
            return response.json()["embedding"]
