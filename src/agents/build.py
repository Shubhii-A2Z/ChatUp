from langgraph.store.postgres import PostgresStore
from configs import get_settings
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langchain.agents import create_agent
from dotenv import load_dotenv
from langmem import create_manage_memory_tool, create_search_memory_tool


def build_agent(checkpointer: PostgresSaver, store: PostgresStore)->CompiledStateGraph:
    settings=get_settings()
    load_dotenv()

    return create_agent(
        model=settings.chat_model,
        tools=[
            create_search_memory_tool(namespace=("user", "{langgraph_user_id}", "semantic")),
            create_manage_memory_tool(namespace=("user", "{langgraph_user_id}", "semantic")),
        ],
        store=store,
        checkpointer=checkpointer,
    ).with_config({
        "recursion_limit": 50
    })