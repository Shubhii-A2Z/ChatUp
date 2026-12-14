from agents.tools import render_ui
from agents.a2ui_service import A2UIService
from distro import name
from langgraph.store.postgres import PostgresStore
from configs import get_settings, get_chat_model, get_summarization_model
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langchain.agents import create_agent
from dotenv import load_dotenv
from langmem import create_manage_memory_tool, create_search_memory_tool
from langchain.agents.middleware import SummarizationMiddleware


_USER_MEMORY_NS = ("user", "{langgraph_user_id}")


_SEARCH_TOOLS=(
    (
        "semantic",
        "search_semantic_memory",
        "Search durable facts and preferences (allergies, coding language prefs, etc)"
    ),
    (
        "episodic",
        "search_episodic_memory",
        "Search episodic memories of past conversations and events."
    ),
    (
        "profile",
        "search_profile_memory",
        "Retrieve and update the user's profile."
    ),
    (
        "procedural",
        "search_procedural_memory",
        "Search for skills, habits, and 'how-to' knowledge."
    )
)


_SYSTEM_PROMPT= """
    You are ChatUpAI, a helpful assistant with long-term memory scoped per user (langgraph_user_id).
    Chat history is per-thread only; durable user preferences and facts live in memory tools.

    Before you answer ANY user message, you MUST:
    1. Call search_procedural_memory (how to format and behave for this user).
    2. Call search_profile_memory and search_semantic_memory (stable prefs, constraints, identity).
    3. If the question may depend on past situations, also call search_episodic_memory.

    Use several short queries if needed (e.g. "coding language preferences", "communication style",
    "allergies", "pets"). Do not skip memory search for "general" or tutorial questions—preferences
    still apply (e.g. which languages to use for code, bullet vs prose, tone).

    UI rules:
    - Use `render_ui` whenever an interactive interface genuinely improves the response, such as a form, dashboard, or interactive card.
    - NEVER write a form, card, or dashboard in plain text or markdown—always call `render_ui` with the A2UI v1.0 JSON array.
    - Note: Although the A2UI instructions below describe outputting JSON directly, in this environment you MUST pass that JSON array to the `render_ui` tool (`ui_spec` argument) instead of writing raw JSON in your reply.
    - For ordinary questions, respond in text.
    - Use only components supported by the registered A2UI catalogs.
    - When using `Chart`, `DataTable`, or `Calendar`, you MUST set `catalogId` in `createSurface` to `"https://chatupai.local/catalogs/advanced/v1/catalog.json"` (and you can use `Chart`, `DataTable`, or `Calendar` directly as the `root` component). For standard forms, cards, or layouts, use the Basic Catalog.
    - Keep accompanying text concise.
"""


def build_agent(checkpointer: PostgresSaver, store: PostgresStore)->CompiledStateGraph:
    settings=get_settings()
    load_dotenv()
    
    tools: list=[
        create_manage_memory_tool(
            (*_USER_MEMORY_NS, "semantic"),
            name="manage_semantic_memory",
        ),
    ]

    for segment, tool_name, tool_instruction in _SEARCH_TOOLS:
        tools.append(
            create_search_memory_tool(
                (*_USER_MEMORY_NS, segment),
                name=tool_name,
                instructions=tool_instruction
            )
        )
    
    middlewares=[]
    middlewares.append(build_summarization_middleware(manual=False))

    tools.append(render_ui)

    a2ui=A2UIService()

    system_prompt="\n\n".join(
        [
            _SYSTEM_PROMPT.strip(),
            a2ui.prompt_snippet,
        ]
    )

    return create_agent(
        model=get_chat_model(),
        tools=tools,
        store=store,
        checkpointer=checkpointer,
        system_prompt=system_prompt,
        middleware=middlewares
    ).with_config({
        "recursion_limit": 50
    })


def build_summarization_middleware(manual: bool=False)->SummarizationMiddleware:
    settings=get_settings()
    keep_messages=settings.compaction_keep_messages

    if manual:
        trigger=("messages", keep_messages+1)
    else:
        trigger=[
            ("messages", settings.compaction_trigger_messages),
            ("tokens", settings.compaction_trigger_tokens),
        ]
    
    return SummarizationMiddleware(
        model=get_summarization_model(),
        trigger=trigger,
        keep=("messages", keep_messages)
    )