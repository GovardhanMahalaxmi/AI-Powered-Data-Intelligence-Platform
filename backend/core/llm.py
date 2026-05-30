"""LLM factory — OCI GenAI primary, Claude fallback."""
import logging
from functools import lru_cache
from langchain_core.language_models import BaseChatModel
from backend.core.config import settings

logger = logging.getLogger(__name__)


@lru_cache(maxsize=2)
def get_llm(streaming: bool = False) -> BaseChatModel:
    if settings.LLM_PROVIDER == "oci":
        return _oci(streaming)
    elif settings.LLM_PROVIDER == "anthropic":
        return _anthropic(streaming)
    return _openai(streaming)


def _oci(streaming: bool) -> BaseChatModel:
    try:
        from langchain_community.chat_models.oci_generative_ai import ChatOCIGenAI
        return ChatOCIGenAI(
            model_id=settings.OCI_MODEL_ID,
            service_endpoint=settings.OCI_GENAI_ENDPOINT,
            compartment_id=settings.OCI_COMPARTMENT_ID,
            model_kwargs={"temperature": 0.0, "max_tokens": 2048},
            streaming=streaming,
        )
    except Exception as e:
        logger.warning(f"OCI GenAI unavailable: {e}. Falling back to Claude.")
        return _anthropic(streaming)


def _anthropic(streaming: bool) -> BaseChatModel:
    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(
        model="claude-3-5-sonnet-20241022",
        api_key=settings.ANTHROPIC_API_KEY,
        max_tokens=2048,
        streaming=streaming,
    )


def _openai(streaming: bool) -> BaseChatModel:
    from langchain_openai import ChatOpenAI
    return ChatOpenAI(
        model="gpt-4o",
        api_key=settings.OPENAI_API_KEY,
        max_tokens=2048,
        streaming=streaming,
    )
