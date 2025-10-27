from .base_repository import BaseRepository
from datetime import datetime
from bson import ObjectId
from typing import Optional, List

class TaskRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, "tasks")

    async def create(self, data: dict):
        now = datetime.utcnow()
        doc = {
            **data,
            "status": data.get("status", "pending"),
            "deleted": False,
            "created_at": now,
            "updated_at": now
        }
        res = await self.collection.insert_one(doc)
        return str(res.inserted_id)

    async def get(self, task_id: str) -> Optional[dict]:
        doc = await self.collection.find_one({"_id": ObjectId(task_id), "deleted": False})
        if not doc:
            return None
        doc["id"] = str(doc["_id"])
        doc.pop("_id", None)
        return doc

    async def update_status(self, task_id: str, status: str) -> bool:
        res = await self.collection.update_one(
            {"_id": ObjectId(task_id), "deleted": False},
            {"$set": {"status": status, "updated_at": datetime.utcnow()}}
        )
        return res.modified_count == 1

    async def soft_delete(self, task_id: str) -> bool:
        res = await self.collection.update_one(
            {"_id": ObjectId(task_id)},
            {"$set": {"deleted": True, "updated_at": datetime.utcnow()}}
        )
        return res.modified_count == 1

    async def list(self, limit: int, cursor_id: str | None = None) -> List[dict]:
        # Fetch all tasks (used when no search query is provided)
        q = {"deleted": False}
        if cursor_id:
            q["_id"] = {"$gt": ObjectId(cursor_id)}

        cursor = self.collection.find(q).sort("_id", 1).limit(limit)
        items = []
        async for doc in cursor:
            doc["id"] = str(doc["_id"])
            doc.pop("_id", None)
            items.append(doc)
        return items

    async def mark_overdue(self):
        now = datetime.utcnow()
        res = await self.collection.update_many(
            {"due_date": {"$lt": now}, "status": {"$ne": "overdue"}, "deleted": False},
            {"$set": {"status": "overdue", "updated_at": now}}
        )
        return res.modified_count

    async def search(self, keyword: str, limit: int, cursor_id: str | None = None):
        q = {
            "deleted": False,
            "$or": [
                {"title": {"$regex": keyword, "$options": "i"}},
                {"description": {"$regex": keyword, "$options": "i"}},
            ],
        }
        if cursor_id:
            q["_id"] = {"$gt": ObjectId(cursor_id)}
        cursor = self.collection.find(q).sort("_id", 1).limit(limit)
        items = []
        async for doc in cursor:
            doc["id"] = str(doc["_id"])
            doc.pop("_id", None)
            items.append(doc)
        return items


    # 🆕 ADD THIS METHOD BELOW
    async def list_tasks(self, filter_query=None, limit=10, cursor=None):
        query = filter_query or {"deleted": False}

        if cursor:
            try:
                query["_id"] = {"$gt": ObjectId(cursor)}
            except Exception:
                print(f"⚠️ Invalid cursor id: {cursor}")
                return {"items": [], "next_cursor": None}

        cursor_obj = self.collection.find(query).sort("_id", 1).limit(limit)
        items = []
        async for doc in cursor_obj:
            doc["id"] = str(doc["_id"])
            doc.pop("_id", None)
            items.append(doc)

        next_cursor = str(items[-1]["id"]) if len(items) == limit else None

        return {"items": items, "next_cursor": next_cursor}
