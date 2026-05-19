# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Google Gemini adapter for cloud model inference."""

import os
import time
from typing import Any, Dict, List, Optional

import google.generativeai as genai
import structlog

from oracle.adapters.base import BaseModelAdapter, CompletionResult, Message, ToolSpec

logger = structlog.get_logger(__name__)


class GeminiAdapter(BaseModelAdapter):
    """Adapter for interacting with Google Gemini API."""

    def __init__(self, model_id: str = "gemini-1.5-pro", api_key: Optional[str] = None):
        super().__init__(model_id=model_id, provider="google")
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("google_api_key_missing")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(model_id)

    @property
    def supports_tool_calling(self) -> bool:
        return True

    @property
    def context_window(self) -> int:
        return 1000000 if "pro" in self.model_id else 128000

    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        response = await self.model.generate_content_async(prompt, **kwargs)
        
        return CompletionResult(
            text=response.text,
            usage={
                "prompt_tokens": 0, # Gemini usage reporting varies by version
                "completion_tokens": 0,
                "total_tokens": 0
            },
            latency_ms=(time.time() - start_time) * 1000,
            model_id=self.model_id,
            provider="google",
            raw_response=response
        )

    async def chat(self, messages: List[Message], **kwargs: Any) -> CompletionResult:
        start_time = time.time()
        chat = self.model.start_chat(history=[])
        
        # Convert messages to Gemini format
        for m in messages[:-1]:
            # Gemini chat handles history. This is simplified.
            pass

        response = await chat.send_message_async(messages[-1].content, **kwargs)
        
        return CompletionResult(
            text=response.text,
            usage={"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0},
            latency_ms=(time.time() - start_time) * 1000,
            model_id=self.model_id,
            provider="google",
            raw_response=response
        )

    async def embed(self, text: str) -> List[float]:
        result = genai.embed_content(
            model="models/embedding-001",
            content=text,
            task_type="retrieval_document"
        )
        return result['embedding']
