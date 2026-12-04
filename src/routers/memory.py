from services import MemoryService
from utils import UserIdDependency, AppRuntimeDependency
from dtos import MemoryListResponseDTO, MemoryByTypeResponseDTO, MemoryType
from fastapi import APIRouter, Query

router=APIRouter(prefix="/api/memory", tags=["memory"])

@router.get(
    path="/",
    response_model=MemoryListResponseDTO
)
def list_memory(user_id: UserIdDependency, runtime: AppRuntimeDependency)->MemoryListResponseDTO:
    memory_service=MemoryService(runtime)
    data=memory_service.list_all_memory(user_id)
    return MemoryListResponseDTO(**data)


@router.get(
    path="/{memory_type}",
    response_model=MemoryByTypeResponseDTO
)
def list_memory_by_type(memory_type: MemoryType, user_id: UserIdDependency, runtime: AppRuntimeDependency)->MemoryByTypeResponseDTO:
    memory_service=MemoryService(runtime)
    items=memory_service.list_memory_by_type(user_id, memory_type)
    return MemoryByTypeResponseDTO(
        memory_type=memory_type,
        items=items
    )