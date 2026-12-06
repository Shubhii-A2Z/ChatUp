from agents import _content, extract_assistant_reply
from langchain_core.messages import AIMessage, ToolMessage
from collections.abc import Iterator
from langchain_core.runnables import RunnableConfig
from langgraph.graph.state import CompiledStateGraph
import json
from typing import Any


def _emit(event: dict[str, Any])->str:
    """Utility to convert event object into SSE-compatible string our frontend supports."""
    return f"data: {json.dumps(event, ensure_ascii=False)}\n\n"


def _args_summary(args: Any)->str:
    if args is None:
        return ""
    
    if isinstance(args, str):
        return args
    
    try:
        return json.dumps(args, ensure_ascii=False)
    except TypeError:
        return str(args)


def iterate_chat_sse_events(
    agent: CompiledStateGraph,
    user_message: str,
    config: RunnableConfig,
    thread_id: str
)->Iterator[str]:
    """
    This iterator yields SSE events to be consumed by the frontend to stream the agent's response.
    """

    yield _emit({"type": "start"})
    yield _emit({"type": "status", "message": "Thinking"})

    started_tokens=False
    try:
        for stream_mode, data in agent.stream(
            input={"messages": [{"role": "user", "content": user_message}]},
            config=config,
            stream_mode=["messages", "updates"]
        ):
            if stream_mode=="messages":
                message, _metadata=data
                if not isinstance(message, AIMessage):
                    continue
                text=_content(message)
                if not text:
                    continue
                if not started_tokens:
                    started_tokens=True
                    yield _emit({"type":"token_start"})
                yield _emit({"type": "token", "content": text})
                continue
            
            if stream_mode!="updates" or not isinstance(data, dict):
                continue
            for update in data.values():
                if not isinstance(update, dict):
                    continue
                messages=update.get("messages", [])
                if not isinstance(messages, list):
                    messages=[messages]
                
                for message in messages:
                    if isinstance(message, AIMessage):
                        for call in message.tool_calls or []:
                            yield _emit(
                                {
                                    "type": "tool_call",
                                    "name": call.get("name") or "",
                                    "args_summary": _args_summary(call.get("args"))
                                }
                            )
                    elif isinstance(message, ToolMessage):
                        yield _emit(
                            {
                                "type": "tool_result",
                                "name": message.name or "",
                                "preview": _content(message)
                            }
                        )

        snapshot=agent.get_state(config=config)
        messages=(snapshot.values or {}).get("messages") or []

        yield _emit(
            {
                "type": "done",
                "reply": extract_assistant_reply(messages),
                "thread_id": thread_id
            }
        )
    except Exception as e:
        yield _emit({
            "type": "error",
            "message": str(e)
        })