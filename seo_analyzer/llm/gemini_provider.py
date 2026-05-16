"""Google Gemini provider."""
from __future__ import annotations

import os

from seo_analyzer.llm.base import LLMProvider


class GeminiProvider(LLMProvider):
    name = "gemini"
    default_model = "gemini-1.5-pro"
    # Google's official SDK uses GOOGLE_API_KEY; some users set GEMINI_API_KEY too.
    env_vars = ("GOOGLE_API_KEY", "GEMINI_API_KEY")

    def __init__(self):
        self._configured = False

    def _api_key(self) -> str | None:
        for v in self.env_vars:
            if os.environ.get(v):
                return os.environ[v]
        return None

    def is_available(self) -> tuple[bool, str]:
        try:
            import google.generativeai  # noqa: F401
        except ImportError:
            return False, "google-generativeai SDK not installed (pip install google-generativeai)"
        if not self._api_key():
            return False, f"Neither {self.env_vars[0]} nor {self.env_vars[1]} set"
        return True, ""

    def critique(self, system_prompt, user_prompt, model=None, max_tokens=1500):
        import google.generativeai as genai
        if not self._configured:
            genai.configure(api_key=self._api_key())
            self._configured = True
        model_obj = genai.GenerativeModel(
            model_name=model or self.default_model,
            system_instruction=system_prompt,
        )
        resp = model_obj.generate_content(
            user_prompt,
            generation_config={"max_output_tokens": max_tokens},
        )
        return resp.text or ""
