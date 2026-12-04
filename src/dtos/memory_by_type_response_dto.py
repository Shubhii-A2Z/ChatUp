from pydantic import BaseModel, Field
from typing import Literal


MemoryType=Literal["semantic", "episodes", "procedural", "profile"]


class MemoryByTypeResponseDTO(BaseModel):

    memory_type: MemoryType=Field(..., description="The memory queried")
    items: list[dict]=Field(..., description="Store items for this memory type")