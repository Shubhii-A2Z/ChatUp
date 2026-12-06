from pydantic import BaseModel, Field

class CompactThreadResultDTO(BaseModel):
    thread_id: str=Field(..., description="The thread id")
    compacted: bool=Field(..., description="Whether the thread was compacted")
    trigger: str=Field(..., description="The trigger")
    messages_before: int=Field(..., description="The number of messages before compaction")
    messages_after: int=Field(..., description="The number of messages after compaction")
    detail: str | None=Field(default="", description="The detail of the compaction")
    summary: str | None=Field(default="", description="The summary of the compaction")
    summary_preview: str | None=Field(default="", description="The preview of the summary")