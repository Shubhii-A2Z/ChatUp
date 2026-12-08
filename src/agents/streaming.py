from agents.utils import is_summarization_message, extract_compaction_summary
from agents import _content, extract_assistant_reply
from langchain_core.messages import AIMessage, ToolMessage, RemoveMessage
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

    # Emits start event to the frontend to display Thinking status while waiting for LLM first response
    yield _emit({"type": "start"})
    yield _emit({"type": "status", "message": "Thinking"})

    started_tokens=False

    prior_state_messages=(agent.get_state(config).values or {}).get("messages", [])
    message_count=len(prior_state_messages)+1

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

                # Emits token_start event to the frontend to hide Thinking status and start displaying tokens
                if not started_tokens:
                    started_tokens=True
                    yield _emit({"type":"token_start"})
                
                # Emits token events to the frontend to display tokens
                yield _emit({"type": "token", "content": text})
                continue
            
            if stream_mode!="updates" or not isinstance(data, dict):
                continue
            for update in data.values():
                if not isinstance(update, dict):
                    continue

                # Extracts messages from the update
                messages=update.get("messages", [])
                if not isinstance(messages, list):
                    messages=[messages]
                
                # Skipping message of instance RemoveMessage as these are compacted by the Summarization Middleware
                messages_kept=[message for message in messages if not isinstance(message, RemoveMessage)]

                # Checking if there is a message which is both of type RemoveMessage and is summarization message
                if any(isinstance(message, RemoveMessage) for message in messages) and any(is_summarization_message(message) for message in messages_kept):
                    summary=extract_compaction_summary(messages_kept) or ""

                    # Emitting the summary
                    yield _emit({
                        "type": "compaction",
                        "trigger": "auto",
                        "messages_before": message_count,
                        "messages_after": len(messages_kept),
                        "summary_preview": summary[:240] or None
                    })

                    # Updating the message count after compaction
                    message_count=len(messages_kept)
                    continue
                
                # Update message count with the number of messages added to the thread
                message_count+=len(messages_kept)

                for message in messages_kept:
                    # AIMessage with tool_calls
                    if isinstance(message, AIMessage):
                        # Extracts tool calls from the message so the UI can display "Searching docs..." or "Running tool X...".
                        for call in message.tool_calls or []:
                            yield _emit(
                                {
                                    "type": "tool_call",
                                    "name": call.get("name") or "",
                                    "args_summary": _args_summary(call.get("args"))
                                }
                            )
                    elif isinstance(message, ToolMessage):
                        # Checking if the tool call is for render_ui
                        if message.name=="render_ui":
                            raw_content=_content(message)
                            try:
                                payload=json.loads(raw_content)

                                if not isinstance(payload, dict):
                                    raise ValueError("The render_ui tool must return a JSON object")

                                if payload.get("error"):
                                    yield _emit(
                                        {
                                            "type": "tool_result",
                                            "name": "render_ui",
                                            "preview": payload["error"]
                                        }
                                    )
                                    continue
                                
                                surface_id=payload["surface_id"]
                                a2ui_messages=payload["messages"]

                                if not isinstance(a2ui_messages, list):
                                    raise ValueError(f"The A2UI message field must be a list.")
                                
                                yield _emit(
                                    {
                                        "type": "a2ui",
                                        "surface_id": surface_id,
                                        "messages": a2ui_messages
                                    }
                                )
                            except (json.JSONDecodeError, KeyError, TypeError):
                                yield _emit(
                                    {
                                        "type": "tool_result",
                                        "name": "render_ui",
                                        "preview": raw_content
                                    }
                                )
                            continue
                        # ToolMessage: shows the output of the tool call. This is what the user sees when the agent calls the search_documents tool
                        yield _emit(
                            {
                                "type": "tool_result",
                                "name": message.name or "",
                                "preview": _content(message)
                            }
                        )

        # Once agent.stream() finishes all loops,
        # it queries the checkpointer via agent.get_state(config=config) to get the saved conversation state
        snapshot=agent.get_state(config=config)

        # Getting the messages from the snapshot
        messages=(snapshot.values or {}).get("messages") or []

        # Emits done event to the frontend to display the final reply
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