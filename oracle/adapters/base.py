# ╔══════════════════════════════════════════════════════════╗
# ║         ORACLE-OS — Vecêstá.co Open Intelligence        ║
# ║         Constructed and Owned by Vecêstá.co             ║
# ║         https://github.com/vecesta-co/oracle-os         ║
# ║         License: Apache 2.0                             ║
# ╚══════════════════════════════════════════════════════════╝

"""Base Model Adapter for ORACLE-OS."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional


@dataclass
class Message:
    """A single message in a chat conversation."""
    role: str  # "system", "user", "assistant", "tool"
    content: str
    tool_calls: Optional[List[Dict[str, Any]]] = None
    tool_call_id: Optional[str] = None


@dataclass
class CompletionResult:
    """Result of a model completion or chat request."""
    text: str
    usage: Dict[str, int] = field(default_factory=lambda: {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0})
    latency_ms: float = 0.0
    model_id: str = ""
    provider: str = ""
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    raw_response: Any = None


@dataclass
class ToolSpec:
    """Specification for a tool that can be called by the model."""
    name: str
    description: str
    parameters: Dict[str, Any]


class BaseModelAdapter(ABC):
    """Abstract base class for all AI model providers."""

    def __init__(self, model_id: str, provider: str):
        self.model_id = model_id
        self.provider = provider

    @property
    @abstractmethod
    def supports_tool_calling(self) -> bool:
        """Whether the model supports native function/tool calling."""
        pass

    @property
    def context_window(self) -> int:
        """Context window size in tokens."""
        return 4096

    @abstractmethod
    async def complete(self, prompt: str, **kwargs: Any) -> CompletionResult:
        """Generate a completion for a simple text prompt."""
        pass

    @abstractmethod
    async def chat(self, messages: List[Message], **kwargs: Any) -> CompletionResult:
        """Generate a response for a list of chat messages."""
        pass

    @abstractmethod
    async def embed(self, text: str) -> List[float]:
        """Generate a vector embedding for a piece of text."""
        pass

    async def tool_call(self, 
                        messages: List[Message], 
                        tools: List[ToolSpec], 
                        **kwargs: Any) -> CompletionResult:
        """Generate a response with tool calls if supported."""
        if not self.supports_tool_calling:
            raise NotImplementedError(f"Model {self.model_id} does not support tool calling.")
        return await self.chat(messages, tools=tools, **kwargs)
