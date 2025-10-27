class UpdateTaskStatusUseCase:
    def __init__(self, task_repo):
        self.task_repo = task_repo

    async def execute(self, task_id: str, status: str):
        ok = await self.task_repo.update_status(task_id, status)
        if not ok:
            raise ValueError("Task not found or could not update")
        return ok
