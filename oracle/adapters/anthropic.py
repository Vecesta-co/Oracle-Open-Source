# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Anthropic adapter for cloud model inference."""

import os
import time
from typing import Any, Dict, List, Optional

from anthropic import AsyncAnthropic
import structlog

from oracle.adapters.base import BaseModelAdapter, CompletionResult, Message, ToolSpec

logger = structlog.get_logger(__name__)


class AnthropicAdapter(BaseModelAdapter):
    """Adapter for interacting with Anthropic Claude API."""

    def __init__(self, model_id: str = "claude-3-5-sonnet-20240620", api_key: Optional[str] = None):
        super().__init__(model_id=model_id, provider="anthropic")
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            logger.warning("anthropic_api_key_missing")
        self.client = AsyncAnthropic(api_key=self.api_key)

    @property
    def supports_tool_calling(self) -> bool:
        return True

    @property
    def context_window(self) -> int:
        return 200000

    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        return await self.chat([Message(role="user", content=prompt)], **kwargs)

    async def chat(self, messages: List[Message], **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        
        system_message = ""
        user_messages = []
        for m in messages:
            if m.role == "system":
                system_message = m.content
            else:
                user_messages.append({"role": m.role, "content": m.content})

        # Handle tools parameter conversion to Anthropic format
        if "tools" in kwargs and isinstance(kwargs["tools"][0], ToolSpec):
            kwargs["tools"] = [
                {
                    "name": t.name,
                    "description": t.description,
                    "input_schema": t.parameters
                } for t in kwargs["tools"]
            ]

        response = await self.client.messages.create(
            model=self.model_id,
            max_tokens=kwargs.get("max_tokens", 4096),
            system=system_message,
            messages=user_messages,
            **{k: v for k, v in kwargs.items() if k != "max_tokens"}
        )
        
        usage = response.usage
        return CompletionResult(
            text=response.content[0].text if response.content else "",
            usage={
                "prompt_tokens": usage.input_tokens,
                "completion_tokens": usage.output_tokens,
                "total_tokens": usage.input_tokens + usage.output_tokens
            },
            latency_ms=(time.time() - start_time) * 1000,
            model_id=self.model_id,
            provider="anthropic",
            raw_response=response
        )

    async def embed(self, text: str) -> List[float]:
        # Anthropic does not provide an embedding endpoint yet
        # Fallback to local or suggest alternative in real implementation
        raise NotImplementedError("Anthropic does not currently provide an embedding API.")
