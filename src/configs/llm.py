
from langchain_openai import ChatOpenAI
from functools import lru_cache
from configs import get_settings
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_ollama import ChatOllama


MODEL_MAX_OUTPUT_TOKENS = 2048


@lru_cache
def _create_llm_model(model_name: str)->ChatOpenAI:
    """
    Create and cache an LLM chat model.

    Models with the same name reuse the same ChatGoogleGenerativeAI instance.
    This avoids repeatedly initializing model clients across the
    agent, memory extraction, and summarization workflows.
    """

    settings=get_settings()

    return ChatOpenAI(
        model=model_name,
        max_tokens=MODEL_MAX_OUTPUT_TOKENS,
        base_url=settings.llm_base_url,
        api_key=settings.freeai_api_key
    )


def get_chat_model()->ChatOpenAI:
    settings=get_settings()

    model_name=settings.chat_model

    return _create_llm_model(model_name)


def get_memory_model()->ChatOpenAI:
    settings=get_settings()

    model_name=settings.memory_model

    return _create_llm_model(model_name)


def get_summarization_model()->ChatOpenAI:
    settings=get_settings()

    model_name=settings.summarization_model

    return _create_llm_model(model_name)