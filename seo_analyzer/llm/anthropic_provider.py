"""Anthropic Claude provider."""
from __future__ import annotations

import os

from seo_analyzer.llm.base import LLMProvider


class AnthropicProvider(LLMProvider):
    name = "anthropic"
    default_model = "claude-sonnet-4-6"
    env_var = "ANTHROPIC_API_KEY"

    def __init__(self):
        self._client = None

    def is_available(self) -> tuple[bool, str]:
        try:
            import anthropic  # noqa: F401
        except ImportError:
            return False, "anthropic SDK not installed (pip install anthropic)"
        if not os.environ.get(self.env_var):
            return False, f"{self.env_var} not set"
        return True, ""

    def critique(self, system_prompt, user_prompt, model=None, max_tokens=1500):
        from anthropic import Anthropic
        if self._client is None:
            self._client = Anthropic(api_key=os.environ[self.env_var])
        resp = self._client.messages.create(
            model=model or self.default_model,
            max_tokens=max_tokens,
            system=system_prompt,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return "".join(b.text for b in resp.content if hasattr(b, "text"))
