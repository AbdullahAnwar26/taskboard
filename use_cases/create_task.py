from datetime import datetime
from bson import ObjectId

class CreateTaskUseCase:
    def __init__(self, task_repository, task_category_repo, task_tag_repo):
        self.task_repo = task_repository
        self.task_category_repo = task_category_repo
        self.task_tag_repo = task_tag_repo

    async def execute(self, payload: dict):
        # payload contains: title, description, due_date, category_ids, tag_ids
        task_data = {
            "title": payload["title"],
            "description": payload.get("description"),
            "due_date": payload["due_date"],
            "status": "pending"
        }
        task_id = await self.task_repo.create(task_data)

        # create relationships
        for cid in payload.get("category_ids", []) or []:
            await self.task_category_repo.add(task_id, cid)

        for tid in payload.get("tag_ids", []) or []:
            await self.task_tag_repo.add(task_id, tid)

        return task_id
