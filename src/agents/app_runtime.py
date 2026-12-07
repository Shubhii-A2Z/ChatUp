from agents.tools.e2b_tools import kill_sandboxes
from agents.memory_runtime import MemoryRuntime
from pydantic import Field
from contextlib import AbstractContextManager
from agents.utils import extract_assistant_reply, checkpoint_to_message, extract_compaction_summary
from langchain_core.runnables import RunnableConfig
from langchain_core.messages import BaseMessage
from langgraph.checkpoint.postgres import PostgresSaver
from configs import Settings
from langgraph.graph.state import CompiledStateGraph
from dataclasses import dataclass
from langgraph.store.postgres import PostgresStore
from agents.build import build_summarization_middleware


_MEMORY_SEARCH_LIMIT=50
_MEMORY_BUCKETS=(
    ("semantic", "semantic"),
    ("episodic", "episodic"),
    ("profile", "profile"),
    ("procedural", "procedural"),
)

@dataclass
class AppRuntime:

    setting: Settings
    checkpointer: PostgresSaver
    agent: CompiledStateGraph

    store: PostgresStore

    _sandbox_ids: dict[str, str]=Field(default_factory=dict, description="")

    _checkpointer_cm: AbstractContextManager[PostgresSaver] | None=Field(None, repr=False)
    _store_cm: AbstractContextManager[PostgresStore] | None=Field(None, repr=False)

    memory: MemoryRuntime | None=Field(..., init=False, repr=False)


    def chat(self, user_id: str, thread_id: str, user_message: str)->tuple[str, list[BaseMessage]]:
        config=self._chat_config(user_id, thread_id)
        self.agent.invoke(
            {"messages": [{"role": "user", "content": user_message}]},
            config=config
        )

        # Get current state of graph i.e. data being processed (messages, results etc)
        snapshot=self.agent.get_state(config)

        messages=(snapshot.values or {}).get("messages") or []

        self.memory.schedule_background(messages, config)

        return extract_assistant_reply(messages), messages


    def _chat_config(self, user_id: str, thread_id: str)->RunnableConfig:
        return {
            "configurable": {
                "thread_id": thread_id,
                "user_id": user_id,
                "langgraph_user_id": user_id
            }
        }


    def get_chat_history(self, user_id: str, thread_id: str)->list[dict[str, str]]:
        config=self._chat_config(user_id, thread_id)
        snapshot=self.agent.get_state(config=config)
        messages=(snapshot.values or {}).get("messages", [])
        return checkpoint_to_message(messages)
    

    def list_memories(
        self,
        user_id: str,
        limit: int=_MEMORY_SEARCH_LIMIT
    )->dict[str, list[dict]]:
        output: dict[str, list[dict]]={}

        for bucket, segment in _MEMORY_BUCKETS:
            namespace=("user", user_id, segment)
            items=self.store.search(namespace, limit=limit)
            output[bucket]=[item.dict() for item in items]

        return output
    

    def list_memories_by_type(
        self,
        user_id: str,
        memory_type: str,
        limit: int=_MEMORY_SEARCH_LIMIT
    )->list[dict]:
        segment_by_bucket=dict(_MEMORY_BUCKETS)
        segment=segment_by_bucket.get(memory_type)

        if segment is None:
            raise ValueError(
                f"Unknown memory type {memory_type!r}; expected one of: "
                f"{', '.join(segment_by_bucket)}"
            )
        
        namespace=("user", user_id, segment)
        items=self.store.search(namespace, limit=limit)

        return [item.dict() for item in items]


    def get_compaction_summary(
        self,
        user_id: str,
        thread_id: str
    )->str | None:
        config=self._chat_config(user_id, thread_id)
        snapshot=self.agent.get_state(config=config)
        messages=(snapshot.values or {}).get("messages", [])
        return extract_compaction_summary(messages)
    

    def compact_thread(
        self,
        user_id: str,
        thread_id: str
    )->dict:
        config=self._chat_config(user_id, thread_id)
        snapshot=self.agent.get_state(config)
        messages=(snapshot.values or {}).get("messages", [])
        
        summarization_midleware=build_summarization_middleware(manual=True)
        update=summarization_midleware.before_model({"messages": messages}, runtime=None)

        if update is None:
            return {
                "thread_id": thread_id,
                "compacted": False,
                "trigger": "manual",
                "messages_before": len(messages),
                "messages_after": len(messages),
                "detail": "Nothing to compact yet..",
                "summary": None,
                "summary_preview": None
            }
        
        self.agent.update_state(config=config, values=update)

        after_messages=(self.agent.get_state(config).values or {}).get("messages", [])
        summary=extract_compaction_summary(after_messages) or ""

        return {
            "thread_id": thread_id,
            "compacted": True,
            "trigger": "manual",
            "messages_before": len(messages),
            "messages_after": len(after_messages),
            "detail": None,
            "summary": summary,
            "summary_preview": summary[:240] + "..." if len(summary) > 240 else summary
        }


    def close(self)->None:
        kill_sandboxes(self._sandbox_ids)
        if self._checkpointer_cm is not None:
            self._checkpointer_cm.__exit__(None, None, None)
            self._checkpointer_cm=None

        if self._store_cm is not None:
            self._store_cm.__exit__(None, None, None)
            self._store_cm=None