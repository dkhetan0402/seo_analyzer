"""OpenAI GPT provider."""
from __future__ import annotations

import os

from seo_analyzer.llm.base import LLMProvider


class OpenAIProvider(LLMProvider):
    name = "openai"
    default_model = "gpt-4o"
    env_var = "OPENAI_API_KEY"

    def __init__(self):
        self._client = None

    def is_available(self) -> tuple[bool, str]:
        try:
            import openai  # noqa: F401
        except ImportError:
            return False, "openai SDK not installed (pip install openai)"
        if not os.environ.get(self.env_var):
            return False, f"{self.env_var} not set"
        return True, ""

    def critique(self, system_prompt, user_prompt, model=None, max_tokens=1500):
        from openai import OpenAI
        if self._client is None:
            self._client = OpenAI(api_key=os.environ[self.env_var])
        resp = self._client.chat.completions.create(
            model=model or self.default_model,
            max_completion_tokens=max_tokens,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        )
        return resp.choices[0].message.content or ""
