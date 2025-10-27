from .base_repository import BaseRepository
from bson import ObjectId

class CategoryRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, "categories")

    async def create(self, data: dict):
        res = await self.collection.insert_one(data)
        return str(res.inserted_id)

    async def get(self, category_id: str):
        doc = await self.collection.find_one({"_id": ObjectId(category_id)})
        if not doc: return None
        doc["id"] = str(doc["_id"]); doc.pop("_id", None)
        return doc
