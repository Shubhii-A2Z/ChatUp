import os
from functools import lru_cache
from pydantic_settings import SettingsConfigDict
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """
    Env settings for the application
    Automatically reads configurations from environment variables and validate them at runtime.
    """

    # Loading the configs from .env file
    model_config=SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    postgres_user: str="chatup"
    postgres_password: str="chatup"
    postgres_db: str="chatup"
    postgres_host: str="localhost"
    postgres_port: str="5432"

    database_url: str

    postgres_pool_min_size: int=1 # Minimum number of connections to keep open
    postgres_pool_max_size: int=8 # Maximum number of connections to keep open
    postgres_pool_open: bool=True # Whether to open connection pool

    llm_api_key: str=""
    chat_model: str=""
    llm_base_url: str=""
    memory_model: str=""
    summarization_model: str="groq:qwen/qwen3.8-27b"

    langsmith_tracing: bool=False
    langsmith_api_key: str=""
    langsmith_project: str=""

    e2b_api_key: str=""
    e2b_sandbox_timeout_seconds: int=600
    e2b_execution_timeout_seconds: int=60

    groq_api_key: str=""
    freeai_api_key: str=""

    memory_debounce_seconds: float=8.0

    compaction_auto_enabled: bool=True # Enable Auto Memory Compaction
    compaction_trigger_messages: int=30 # After how many number of messages to trigger compaction
    compaction_trigger_tokens: int=30000 # After how many number of tokens to trigger compaction
    compaction_keep_messages: int=10 # How many number of messages to keep after compaction

    @property
    def database_url(self)->str:
        return (
            f"postgresql://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}"
            f"/{self.postgres_db}"
        )
    
    @property
    def postgres_row_factory(self):
        from psycopg.rows import dict_row

        return dict_row


def _export_provider_env(settings: Settings)->None:
    """
    Copy provider settings into os.environ before any model call

    Pydantic loads .env into Settings only. Langchain & Langsmith read the
    process environment, and LangSmith caches those lookups.
    """

    if settings.groq_api_key:
        os.environ.setdefault("GROQ_API_KEY", settings.groq_api_key)
    if settings.langsmith_api_key:
        os.environ.setdefault("LANGSMITH_API_KEY", settings.langsmith_api_key)
    if settings.e2b_api_key:
        os.environ.setdefault("E2B_API_KEY", settings.e2b_api_key)
    if settings.langsmith_project:
        os.environ.setdefault("LANGSMITH_PROJECT", settings.langsmith_project)
    if settings.langsmith_tracing:
        os.environ.setdefault("LANGSMITH_TRACING", "true")
    else:
        os.environ.setdefault("LANGSMITH_TRACING", "false")

    from langsmith.utils import get_env_var
    get_env_var.cache_clear()


@lru_cache
def get_settings()->Settings:
    settings=Settings()
    _export_provider_env(settings)
    return settings