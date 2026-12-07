from http import HTTPStatus
from alembic.util import exc
from fastapi.responses import StreamingResponse
from fastapi import APIRouter, Query, HTTPException
from services import ChatService
from dtos import ChatResponseDTO, ChatRequestDTO, CompactionSummaryResponseDTO, CompactThreadResultDTO
from utils import UserIdDependency, PoolDependency, AppRuntimeDependency
from schemas import MessageResponse

router=APIRouter(prefix="/api/threads", tags=["chat"])

@router.get(
    path="/{thread_id}/messages",
    response_model=MessageResponse
)
def list_thread_messages(thread_id: str, pool: PoolDependency, runtime: AppRuntimeDependency,user_id: UserIdDependency)->MessageResponse:
    chat_service=ChatService(pool, runtime)
    messages=chat_service.get_thread_messages(user_id, thread_id)

    return MessageResponse(
        thread_id=thread_id,
        messages=messages
    )


@router.post(
    path="/{thread_id}/chat",
    response_model=ChatResponseDTO
)
def chat_in_thread(
    thread_id: str,
    body: ChatRequestDTO,
    pool: PoolDependency,
    runtime: AppRuntimeDependency,
    user_id: UserIdDependency
)->ChatResponseDTO:
    chat_service=ChatService(pool, runtime)

    try:
        reply, thread_id=chat_service.chat_once(user_id, thread_id, body.message)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    chat_service.touch_thread(thread_id)

    return ChatResponseDTO(
        reply=reply,
        thread_id=thread_id
    )


@router.post(
    path="/{thread_id}/chat/stream"
)
def stream_chat_in_thread(
    thread_id: str,
    body: ChatRequestDTO,
    pool: PoolDependency,
    runtime: AppRuntimeDependency,
    user_id: UserIdDependency
):
    chat_service=ChatService(pool, runtime)

    try:
        events=chat_service.chat_stream(user_id, thread_id, body.message)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, detail=str(e))
    
    # Events are generated in chunks by iterate_chat_sse_events (in chat.py), and each chunk is sent to the client as a separate Server-Sent Event
    return StreamingResponse(
        content=events,
        media_type="text/event-stream", # Server-Sent Events, browser keeps the connection alive and listens for new events from the server
        headers={
            "X-Accel-Buffering": "no", # Prevents Nginx/reverse proxies from buffering chunks
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@router.get(
    path="/{thread_id}/compaction",
    response_model=CompactionSummaryResponseDTO
)
def get_thread_compaction_summary(
    thread_id: str,
    pool: PoolDependency,
    user_id: UserIdDependency,
    runtime: AppRuntimeDependency
)->CompactionSummaryResponseDTO:
    chat_service=ChatService(pool, runtime)

    try:
        result=chat_service.get_thread_compaction(user_id, thread_id)
    except Exception as e:
        raise HTTPException(status_code=HTTPStatus.INTERNAL_SERVER_ERROR, detail=str(e))
    
    return CompactionSummaryResponseDTO(**result)


@router.post(
    path="/{thread_id}/compact",
    response_model=CompactThreadResultDTO
)
def compact_thread(
    thread_id: str,
    pool: PoolDependency,
    user_id: UserIdDependency,
    runtime: AppRuntimeDependency
)->CompactThreadResultDTO:
    chat_service=ChatService(pool, runtime)

    try:
        result=chat_service.compact_thread_history(user_id, thread_id)
    except Exception as e:
        raise HTTPException(HTTPStatus.INTERNAL_SERVER_ERROR, detail=str(e))
    
    return CompactThreadResultDTO(**result)