"""LiteLLM proxy client per DevIQ IVP standards."""

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_litellm import ChatLiteLLM

from {{ cookiecutter.module_name }}.config import settings


def get_llm() -> BaseChatModel:
    """Return a LiteLLM-backed chat model routed through the DevIQ proxy."""
    return ChatLiteLLM(
        model=f"bedrock/{settings.bedrock_llm_model}",
        api_base=settings.litellm_proxy_url,
        temperature=0.0,
    )
