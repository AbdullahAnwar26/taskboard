class DeleteTaskUseCase:
    def __init__(self, task_repo):
        self.task_repo = task_repo

    async def execute(self, task_id: str):
        ok = await self.task_repo.soft_delete(task_id)
        if not ok:
            raise ValueError("Task not found or could not delete")
        return ok
