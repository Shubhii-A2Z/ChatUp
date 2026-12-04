from pydantic import BaseModel, Field

class MemoryListResponseDTO(BaseModel):
    semantic: list[dict]=Field(..., description="The semantic memory")
    episodic: list[dict]=Field(..., description="The episodic memory")
    profile: list[dict]=Field(..., description="The profile memory")
    procedural: list[dict]=Field(..., description="The procedural memory")