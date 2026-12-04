from services import MemoryService
from utils import UserIdDependency, AppRuntimeDependency
from dtos import MemoryListResponseDTO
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