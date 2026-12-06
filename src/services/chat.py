from collections.abc import Iterator
from agents import AppRuntime, iterate_chat_sse_events
from configs import get_settings
from repositories import ThreadRepository
from psycopg_pool import ConnectionPool
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_openai import ChatOpenAI


class ChatService:

    def __init__(self, pool: ConnectionPool, runtime: AppRuntime):
        self.pool=pool
        self.thread_repository=ThreadRepository(self.pool)
        self.settings=get_settings()
        self.runtime=runtime


    def chat_once(self, user_id: str, thread_id: str, message: str)->tuple[str, str]:
        self.thread_repository.thread_belongs_to_a_user(thread_id, user_id)

        reply, _ = self.runtime.chat(user_id=user_id, thread_id=thread_id, user_message=message)

        return reply, thread_id


    def touch_thread(self, thread_id: str):
        self.thread_repository.touch_thread(thread_id)
    

    def get_thread_messages(self, user_id: str, thread_id: str)->list[dict[str, str]]:
        self.thread_repository.thread_belongs_to_a_user(thread_id, user_id)
        return self.runtime.get_chat_history(user_id, thread_id)
    

    def chat_stream(self, user_id: str, thread_id: str, message: str)->Iterator[str]:
        self.thread_repository.thread_belongs_to_a_user(thread_id, user_id)
        config=self.runtime._chat_config(user_id=user_id, thread_id=thread_id)

        def events()->Iterator[str]:

            # Every single string yielded by the agent is forwarded to the caller (FastAPI's StreamingResponse)
            # yield from: blocks events() until "iterate_chat_sse_events()" finishes its job
            yield from iterate_chat_sse_events(
                agent=self.runtime.agent,
                config=config,
                user_message=message,
                thread_id=thread_id,
            )

            snapshot=self.runtime.agent.get_state(config=config)
            messages=(snapshot.values or {}).get("messages") or []

            self.runtime.memory.schedule_background(messages, config)
            self.touch_thread(thread_id=thread_id)
        
        return events()
    

    def get_thread_compaction(self, user_id: str, thread_id: str)->dict:
        self.thread_repository.thread_belongs_to_a_user(thread_id, user_id)
        summary=self.runtime.get_compaction_summary(user_id, thread_id)
        return {
            "thread_id": thread_id,
            "has_compaction": summary is not None,
            "summary": summary
        }
    

    def compact_thread_history(self, user_id: str, thread_id: str)->dict:
        self.thread_repository.thread_belongs_to_a_user(thread_id, user_id)
        result=self.runtime.compact_thread(user_id=user_id, thread_id=thread_id)

        if result.get("compacted") is True:
            self.touch_thread(thread_id)
        
        return result