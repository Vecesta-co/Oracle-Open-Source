# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""OpenAI adapter for cloud model inference."""

import os
import time
from typing import Any, Dict, List, Optional

from openai import AsyncOpenAI
import structlog

from oracle.adapters.base import BaseModelAdapter, CompletionResult, Message, ToolSpec

logger = structlog.get_logger(__name__)


class OpenAIAdapter(BaseModelAdapter):
    """Adapter for interacting with OpenAI API."""

    def __init__(self, model_id: str = "gpt-4o", api_key: Optional[str] = None):
        super().__init__(model_id=model_id, provider="openai")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            logger.warning("openai_api_key_missing")
        self.client = AsyncOpenAI(api_key=self.api_key)

    @property
    def supports_tool_calling(self) -> bool:
        return True

    @property
    def context_window(self) -> int:
        if "gpt-4" in self.model_id:
            return 128000
        return 16384

    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        response = await self.client.chat.completions.create(
            model=self.model_id,
            messages=[{"role": "user", "content": prompt}],
            **kwargs
        )
        
        usage = response.usage
        return CompletionResult(
            text=response.choices[0].message.content or "",
            usage={
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens
            },
            latency_ms=(time.time() - start_time) * 1000,
            model_id=self.model_id,
            provider="openai",
            raw_response=response
        )

    async def chat(self, messages: List[Message], **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        formatted_messages = []
        for m in messages:
            msg = {"role": m.role, "content": m.content}
            if m.tool_calls:
                msg["tool_calls"] = m.tool_calls
            if m.tool_call_id:
                msg["tool_call_id"] = m.tool_call_id
            formatted_messages.append(msg)

        # Handle tools parameter conversion to OpenAI format if needed
        if "tools" in kwargs and isinstance(kwargs["tools"][0], ToolSpec):
            kwargs["tools"] = [
                {
                    "type": "function",
                    "function": {
                        "name": t.name,
                        "description": t.description,
                        "parameters": t.parameters
                    }
                } for t in kwargs["tools"]
            ]

        response = await self.client.chat.completions.create(
            model=self.model_id,
            messages=formatted_messages,
            **kwargs
        )
        
        usage = response.usage
        return CompletionResult(
            text=response.choices[0].message.content or "",
            usage={
                "prompt_tokens": usage.prompt_tokens,
                "completion_tokens": usage.completion_tokens,
                "total_tokens": usage.total_tokens
            },
            latency_ms=(time.time() - start_time) * 1000,
            model_id=self.model_id,
            provider="openai",
            raw_response=response
        )

    async def embed(self, text: str) -> List[float]:
        response = await self.client.embeddings.create(
            model="text-embedding-3-small",
            input=text
        )
        return response.data[0].embedding
