from .base_repository import BaseRepository
from bson import ObjectId

class TaskTagRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, "tasks_tags")

    async def add(self, task_id: str, tag_id: str):
        await self.collection.insert_one({"task_id": task_id, "tag_id": tag_id})

    async def find_task_ids_by_tag(self, tag_id: str):
        cursor = self.collection.find({"tag_id": tag_id})
        return [doc["task_id"] async for doc in cursor]
