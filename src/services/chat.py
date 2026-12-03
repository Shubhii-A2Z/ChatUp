from agents import AppRuntime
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