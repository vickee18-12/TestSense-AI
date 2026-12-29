import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


def get_env_value(name: str, default: str) -> str:
    """
    Return a non-empty environment variable value.
    Use the default when the variable is missing or blank.
    """

    value = os.getenv(name)

    if value is None or not value.strip():
        return default

    return value.strip()


@dataclass(frozen=True)
class Settings:
    embedding_provider: str
    local_embedding_model: str
    openai_api_key: str | None
    openai_embedding_model: str
    llm_provider: str
    ollama_model: str
    ollama_base_url: str
    openai_llm_model: str


def get_settings() -> Settings:
    return Settings(
        embedding_provider=get_env_value(
            "EMBEDDING_PROVIDER",
            "local",
        ).lower(),
        local_embedding_model=get_env_value(
            "LOCAL_EMBEDDING_MODEL",
            "sentence-transformers/all-MiniLM-L6-v2",
        ),
        openai_api_key=(os.getenv("OPENAI_API_KEY", "").strip() or None),
        openai_embedding_model=get_env_value(
            "OPENAI_EMBEDDING_MODEL",
            "text-embedding-3-small",
        ),
        llm_provider=get_env_value("LLM_PROVIDER", "local").lower(),
        ollama_model=get_env_value("OLLAMA_MODEL", "llama3.1:8b"),
        ollama_base_url=get_env_value("OLLAMA_BASE_URL", "http://localhost:11434"),
        openai_llm_model=get_env_value("OPENAI_LLM_MODEL", "gpt-4o-mini"),
    )
