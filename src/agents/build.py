from agents import a2ui_service
from agents.tools import render_ui
from distro import name
from langgraph.store.postgres import PostgresStore
from configs import get_settings
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langchain.agents import create_agent
from dotenv import load_dotenv
from langmem import create_manage_memory_tool, create_search_memory_tool
from langchain.agents.middleware import SummarizationMiddleware


_USER_MEMORY_NS = ("users", "{langgraph_user_id}")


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

    Then answer in a way that follows what you retrieved. If memory mentions languages for code samples,
    include every preferred language—never default to a single language (e.g. Python only) unless memory
    says so. If nothing relevant is found, say so briefly and answer; if the user states a new preference,
    use manage_semantic_memory when appropriate.

    When a response is better communicated visually or interactively—such as charts, dashboards, comparisons, forms, or multi-step inputs—you MUST call the `render_ui` tool instead of drawing ASCII charts or writing long walls of text.

    Rules for `render_ui`:
    - Use `Chart` for any numeric trends, comparisons, or data series (never use ASCII bar charts).
    - Use `Card`, `Column`, `Row`, `Text`, `TextField`, `Button`, and `Divider` to build clean dashboards, summary cards, and interactive forms.
    - Keep your accompanying text response brief (e.g., a 1–2 sentence summary or takeaway) and let the rendered UI present the structured details.
    - For simple conversational questions that don't benefit from a visual layout, respond normally in plain text.
"""


_A2UI_TOOL_INSTRUCTIONS = """
A2UI tool workflow:
- When you decide to render a UI, call the `render_ui` tool.
- Pass `ui_spec` as a bare JSON array of A2UI v1.0 agent-to-renderer messages.
- Include exactly one `createSurface` message. You may include updateComponents or updateDataModel messages for that same surface.
- Every message must use version "1.0".
- The root component must have id "root".
- Use only the registered A2UI Basic Catalog.
- Do not include Markdown fences or A2UI sentinel tags in the tool argument.
- The backend generates a unique surface ID; use the same temporary surfaceId consistently in all messages in the array.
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

    system_prompt="\n\n".join(
        [
            _SYSTEM_PROMPT.strip(),
            _A2UI_TOOL_INSTRUCTIONS.strip(),
            a2ui_service.prompt_snippet
        ]
    )

    return create_agent(
        model=settings.chat_model,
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
        model=settings.summarization_model,
        trigger=trigger,
        keep=("messages", keep_messages)
    )