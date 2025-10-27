from .base_repository import BaseRepository
from bson import ObjectId

class TagRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, "tags")

    async def create(self, data: dict):
        res = await self.collection.insert_one(data)
        return str(res.inserted_id)

    async def get(self, tag_id: str):
        doc = await self.collection.find_one({"_id": ObjectId(tag_id)})
        if not doc: return None
        doc["id"] = str(doc["_id"]); doc.pop("_id", None)
        return doc
