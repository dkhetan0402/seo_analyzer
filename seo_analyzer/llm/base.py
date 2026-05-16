"""LLM provider interface. Each provider returns raw text; JSON parsing happens upstream."""
from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    name: str
    default_model: str

    @abstractmethod
    def is_available(self) -> tuple[bool, str]:
        """Return (available, reason_if_not). Checks SDK install + API key."""

    @abstractmethod
    def critique(self, system_prompt: str, user_prompt: str,
                 model: str | None = None, max_tokens: int = 1500) -> str:
        """Send request, return assistant text. Raise on failure."""
