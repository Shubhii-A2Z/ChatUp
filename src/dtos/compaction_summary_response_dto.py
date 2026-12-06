from pydantic import BaseModel, Field


class CompactionSummaryResponseDTO(BaseModel):
    thread_id: str=Field(..., description="The thread id")
    has_compaction: bool = Field(..., description="Whether the thread has a compaction")
    summary: str | None=Field(None, description="The summary")