from __future__ import annotations

from agents.memory_runtime import build_store, build_memory_runtime
from typing import TYPE_CHECKING, Any
from langchain_core.messages import BaseMessage, AIMessage, HumanMessage, SystemMessage, ToolMessage
from configs import get_settings
from langgraph.checkpoint.postgres import PostgresSaver

if TYPE_CHECKING:
    from agents.app_runtime import AppRuntime


def create_app_runtime()->AppRuntime:
    from agents.build import build_agent
    from agents.app_runtime import AppRuntime

    settings=get_settings()

    checkpointer_cm=PostgresSaver.from_conn_string(settings.database_url)
    checkpointer=checkpointer_cm.__enter__()

    checkpointer.setup()
    store, store_cm=build_store()

    agent=build_agent(checkpointer, store)
    memory=build_memory_runtime(store)

    return AppRuntime(
        setting=settings,
        checkpointer=checkpointer,
        agent=agent,
        _checkpointer_cm=checkpointer_cm,
        _store_cm=store_cm,
        store=store,
        memory=memory
    )


def extract_assistant_reply(messages: list[BaseMessage])->str:
    """
    extract the assistant reply from the last state of the graph
    """

    for message in reversed(messages):
        if not isinstance(message, AIMessage):
            continue

        text=_content(message).strip()
        if text:
            return text
    return ""


def _content(message: BaseMessage)->str:
    """
    Extract readable text from a LangChain message.

    A message's content can be stored in different formats:
    1. A simple string
    2. A list of content blocks (text, images, etc.)

    This function extracts only the text and ignores
    non-text content such as images.
    """

    # Getting the actual content of message
    # e.g. message.content="Hello!" OR message.content=[{"type": "text", "text": "Hello!"}]
    content=message.content

    # Case 1: If content is already simple string
    # Nothing needs to be extracted, return directly
    if isinstance(content, str):
        return content
    
    # Case 2: Content is list of blocks
    # e.g. content = [{"type": "text", "text": "Hello!"}, {"type": "image", "url": "..."}]
    if isinstance(content, list):

        # We only care about text and ignore images/other types of content
        parts: list[str]=[]

        for block in content:

            # If block is a dictionary of type text, extract its text value
            if isinstance(block, dict) and block.get("type")=="text":
                parts.append(str(block.get("text", "")))
            
            # If content list contains plain strings, keep them as-is
            elif isinstance(block, str):
                parts.append(block)
        
        # Combine all extracted text pieces into one string, separated by a newline.
        return "\n".join(parts)
    return str(content)


def checkpoint_to_message(messages: list[BaseMessage])->list[dict[str, str]]:
    """Showing list of AI & Human messages stored inside checkpointer"""

    output: list[dict[str, str]]=[]

    for message in messages:
        if isinstance(message, HumanMessage):
            text=_content(message)
            if text.strip():
                output.append({
                    "role": "user",
                    "content": text
                })
        elif isinstance(message, AIMessage):
            text=_content(message)
            if text.strip():
                output.append({
                    "role": "assistant",
                    "content": text
                })

    return output


def message_to_openai_dict(messages: list[BaseMessage])->list[dict[str, Any]]:
    """Convert LangGraph BaseMessage objects into the format used by the Groq/OpenAI API"""
    output: list[dict[str, Any]] = []

    for message in messages:
        if isinstance(message, HumanMessage):
            output.append({
                "role": "user",
                "content": _content(message)
            })
        elif isinstance(message, AIMessage):
            output.append({
                "role": "assistant",
                "content": _content(message)
            })
        elif isinstance(message, SystemMessage):
            output.append({
                "role": "system",
                "content": _content(message)
            })
        elif isinstance(message, ToolMessage):
            output.append({
                "role": "tool",
                "content": _content(message),
                "tool_call_id": message.tool_call_id
            })
        else:
            raise TypeError(f"Unsupported message type for OpenAI conversion")
    
    return output


_SUMMARY_HEADER="Here is a summary of the conversation to date:\n\n"


def is_summarization_message(message: BaseMessage)->bool:
    """Check if the message is a summarization message."""
    if not isinstance(message, HumanMessage):
        return False
    
    # This check is to find if the message is a summarization message, which is injected by the middleware
    return (message.additional_kwargs or {}).get("lc_source")=="summarization"


def extract_compaction_summary(messages: list[BaseMessage])->str | None:
    """Return the latest summarization message from the list of messages"""
    for message in messages:
        if not is_summarization_message(message):
            continue
        text=_content(message).strip()
        if text.startswith(_SUMMARY_HEADER):
            text=text[len(_SUMMARY_HEADER):].strip()
        return text or None
    return None