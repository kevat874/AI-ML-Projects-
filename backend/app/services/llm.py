"""
Single entry point for getting a chat model, so the rest of the codebase
(agents, report generation, evaluation) never imports a provider SDK directly.
Switch providers with the LLM_PROVIDER env var -- no other code changes.
"""
from functools import lru_cache

from app.core.config import settings


@lru_cache
def get_chat_model(temperature: float = 0.2):
    provider = settings.LLM_PROVIDER.lower()

    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GEMINI_API_KEY,
            temperature=temperature,
        )

    # default: openai
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(
        model=settings.OPENAI_MODEL,
        api_key=settings.OPENAI_API_KEY,
        temperature=temperature,
    )
