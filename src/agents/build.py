from langgraph.store.postgres import PostgresStore
from configs import get_settings
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langchain.agents import create_agent
from dotenv import load_dotenv


def build_agent(checkpointer: PostgresSaver, store: PostgresStore)->CompiledStateGraph:
    settings=get_settings()
    load_dotenv()

    return create_agent(
        model=settings.chat_model,
        tools=[],
        store=store,
        checkpointer=checkpointer,
    ).with_config({
        "recursion_limit": 50
    })