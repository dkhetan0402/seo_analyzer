"""Provider factory. Resolves either an explicit choice or auto-detects from env."""
from __future__ import annotations

from seo_analyzer.llm.anthropic_provider import AnthropicProvider
from seo_analyzer.llm.base import LLMProvider
from seo_analyzer.llm.gemini_provider import GeminiProvider
from seo_analyzer.llm.openai_provider import OpenAIProvider

REGISTRY: dict[str, type[LLMProvider]] = {
    "anthropic": AnthropicProvider,
    "openai": OpenAIProvider,
    "gemini": GeminiProvider,
}

# Auto-detect priority. Anthropic first because the prompt was tuned with Claude in mind,
# but any provider will work — same JSON contract.
AUTO_ORDER = ("anthropic", "openai", "gemini")


def get_provider(choice: str) -> LLMProvider:
    """
    choice: 'auto' | 'anthropic' | 'openai' | 'gemini'
    Returns a usable provider or raises with a clear message.
    """
    if choice != "auto":
        if choice not in REGISTRY:
            raise ValueError(f"Unknown provider: {choice}. Choose one of: {list(REGISTRY)} or 'auto'.")
        prov = REGISTRY[choice]()
        ok, reason = prov.is_available()
        if not ok:
            raise RuntimeError(f"Provider '{choice}' unavailable: {reason}")
        return prov

    # Auto: try each in order, return first available
    reasons = []
    for name in AUTO_ORDER:
        prov = REGISTRY[name]()
        ok, reason = prov.is_available()
        if ok:
            return prov
        reasons.append(f"  - {name}: {reason}")
    raise RuntimeError(
        "No LLM provider available. Set one of ANTHROPIC_API_KEY, OPENAI_API_KEY, "
        "or GOOGLE_API_KEY and install the matching SDK.\n" + "\n".join(reasons)
    )
