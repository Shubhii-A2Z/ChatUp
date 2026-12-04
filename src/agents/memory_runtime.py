from __future__ import annotations

from contextlib import AbstractContextManager
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import BaseMessage
from agents.schemas import SemanticFact, UserProfile, Episode, ProceduralBehavior
from langmem import ReflectionExecutor, create_memory_store_manager
from dataclasses import dataclass
from configs import get_settings, Settings
from langgraph.store.postgres import PostgresStore


def build_store()->tuple[PostgresStore, AbstractContextManager[PostgresStore]]:
    settings=get_settings()
    store_cm=PostgresStore.from_conn_string(settings.database_url)
    store=store_cm.__enter__()
    store._cm=store_cm
    store.setup()
    return store, store_cm


@dataclass
class MemoryRuntime:

    setting: Settings
    semantic: ReflectionExecutor
    profile: ReflectionExecutor
    episodic: ReflectionExecutor
    procedural: ReflectionExecutor

    def schedule_background(self, messages: list[BaseMessage], config: RunnableConfig)->None:
        """Scheduling background extraction after 'delay' seconds of inactivity on this thread"""

        from agents.utils import message_to_openai_dict

        payload={"messages": message_to_openai_dict(messages=messages)}
        delay=int(self.setting.memory_debounce_seconds)
        for executor in (self.semantic, self.profile, self.episodic, self.procedural):
            executor.submit(payload, config=config, after_seconds=delay)


def build_memory_runtime(store: PostgresStore)->MemoryRuntime:

    settings=get_settings()
    model=settings.memory_model or settings.chat_model

    semantic_manager=create_memory_store_manager(
        model,
        namespace=("user", "{langgraph_user_id}", "semantic"),
        store=store,
        schemas=[SemanticFact],
        instructions="Extract durable facts and preferences from the conversation. Focus on what is important for assistant to remember for future.",
    )

    profile_manager=create_memory_store_manager(
        model,
        namespace=("user", "{langgraph_user_id}", "profile"),
        store=store,
        schemas=[UserProfile],
        instructions="Extract user profile information from the conversation. Focus on what is important for assistant to remember for future.",
    )

    episodic_manager=create_memory_store_manager(
        model,
        namespace=("user", "{langgraph_user_id}", "episodic"),
        store=store,
        schemas=[Episode],
        instructions="Extract episodes from the conversation. Focus on what is important for assistant to remember for future.",
    )

    procedural_manager=create_memory_store_manager(
        model,
        namespace=("user", "{langgraph_user_id}", "procedural"),
        store=store,
        schemas=[ProceduralBehavior],
        instructions="Extract procedures from the conversation. Focus on what is important for assistant to remember for future.",
    )

    return MemoryRuntime(
        settings,
        semantic=ReflectionExecutor(semantic_manager, store=store),
        profile=ReflectionExecutor(profile_manager, store=store),
        episodic=ReflectionExecutor(episodic_manager, store=store),
        procedural=ReflectionExecutor(procedural_manager, store=store)
    )