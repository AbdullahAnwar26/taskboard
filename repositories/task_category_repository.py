from .base_repository import BaseRepository
from bson import ObjectId

class TaskCategoryRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, "tasks_categories")

    async def add(self, task_id: str, category_id: str):
        await self.collection.insert_one({"task_id": task_id, "category_id": category_id})

    async def find_task_ids_by_category(self, category_id: str):
        cursor = self.collection.find({"category_id": category_id})
        return [doc["task_id"] async for doc in cursor]
