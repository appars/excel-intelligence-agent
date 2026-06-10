from typing import Any

try:
    from langchain_openai import ChatOpenAI
except ModuleNotFoundError:  # Allows deterministic local tests before optional AI deps are installed.
    ChatOpenAI = None  # type: ignore[assignment]

from app.core.config import Settings


class LLMClientFactory:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def create(self) -> Any | None:
        if not self.settings.openai_api_key or ChatOpenAI is None:
            return None
        return ChatOpenAI(
            model=self.settings.openai_model,
            api_key=self.settings.openai_api_key,
            temperature=0.2,
        )
