from agents.schemas import SemanticFact
from langmem import ReflectionExecutor, create_memory_manager
from dataclasses import dataclass
from configs import get_settings, Settings
from langgraph.store.postgres import PostgresStore


def build_store()->PostgresStore:
    settings=get_settings()
    store=PostgresStore.from_conn_string(settings.database_url)
    store.setup()
    return store


@dataclass
class MemoryRuntime:

    setting: Settings
    semantic: ReflectionExecutor


def build_memory_runtime(store: PostgresStore)->MemoryRuntime:

    settings=get_settings()
    semantic_manager=create_memory_manager(
        settings.memory_model,
        ("user", "{langgraph_user_id}", "semantic"),
        store,
        schemas=[SemanticFact],
        instructions="Extract durable facts and preferences from the conversation. Focus on what is important for assistant to remember for future.",
    )

    return MemoryRuntime(
        settings,
        semantic=ReflectionExecutor(semantic_manager, store=store)
    )