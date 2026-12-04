from agents import AppRuntime


class MemoryService:

    def __init__(self, runtime: AppRuntime):
        self.runtime=runtime


    def list_all_memory(self, user_id: str)->dict[str, list[dict]]:
        return self.runtime.list_memories(user_id)
    

    def list_memory_by_type(self, user_id: str, memory_type: str)->list[dict]:
        return self.runtime.list_memories_by_type(user_id, memory_type)