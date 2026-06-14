"""Clients LLM (Claude / OpenAI) pour le Service 6."""

from __future__ import annotations

from anthropic import Anthropic
from openai import OpenAI

from src.config import (
    ANTHROPIC_API_KEY,
    LLM_MODEL,
    LLM_PROVIDER,
    OPENAI_API_KEY,
)
from src.reponse.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


def resolve_provider() -> str | None:
    if LLM_PROVIDER in ("claude", "anthropic"):
        return "claude"
    if LLM_PROVIDER in ("openai", "gpt"):
        return "openai"
    if ANTHROPIC_API_KEY:
        return "claude"
    if OPENAI_API_KEY:
        return "openai"
    return None


def resolve_model(provider: str | None) -> str:
    if LLM_MODEL:
        return LLM_MODEL
    if provider == "claude":
        return "claude-sonnet-4-20250514"
    return "gpt-4o-mini"


class LlmClient:
    def __init__(self, provider: str | None = None, model: str | None = None):
        self.provider = provider or resolve_provider()
        self.model = model or resolve_model(self.provider)
        self._anthropic = Anthropic(api_key=ANTHROPIC_API_KEY) if ANTHROPIC_API_KEY else None
        self._openai = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

    @property
    def is_available(self) -> bool:
        if self.provider == "claude":
            return self._anthropic is not None
        if self.provider == "openai":
            return self._openai is not None
        return False

    def generer(self, question: str, contexte: str) -> str:
        if not self.is_available:
            raise ValueError(
                "Aucune clé LLM configurée. Ajoutez ANTHROPIC_API_KEY ou OPENAI_API_KEY dans .env"
            )

        user_prompt = USER_PROMPT_TEMPLATE.format(context=contexte, question=question)

        if self.provider == "claude":
            return self._generer_claude(user_prompt)
        return self._generer_openai(user_prompt)

    def _generer_claude(self, user_prompt: str) -> str:
        message = self._anthropic.messages.create(
            model=self.model,
            max_tokens=2048,
            temperature=0.2,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": user_prompt}],
        )
        return message.content[0].text

    def _generer_openai(self, user_prompt: str) -> str:
        completion = self._openai.chat.completions.create(
            model=self.model,
            temperature=0.2,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        )
        return completion.choices[0].message.content or ""
