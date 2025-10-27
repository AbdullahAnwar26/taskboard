import base64
from typing import Optional

PAGE_SIZE = int(__import__("os").environ.get("PAGE_SIZE", 10))


class ListTasksUseCase:
    def __init__(self, task_repo, task_category_repo, task_tag_repo):
        self.task_repo = task_repo
        self.task_category_repo = task_category_repo
        self.task_tag_repo = task_tag_repo

    def _decode_cursor(self, cursor: Optional[str]) -> Optional[str]:
        if not cursor:
            return None
        try:
            raw = base64.urlsafe_b64decode(cursor.encode()).decode()
            return raw
        except Exception:
            return None

    def _encode_cursor(self, last_id: str | None) -> Optional[str]:
        if not last_id:
            return None
        return base64.urlsafe_b64encode(last_id.encode()).decode()

    async def execute(
        self,
        category_id: str | None = None,
        tag_id: str | None = None,
        cursor: str | None = None,
        limit: int | None = None
    ):
        cursor_id = self._decode_cursor(cursor)
        limit = limit or PAGE_SIZE

        task_ids = None
        if category_id:
            task_ids = await self.task_category_repo.find_task_ids_by_category(category_id)
        if tag_id:
            ids_by_tag = await self.task_tag_repo.find_task_ids_by_tag(tag_id)
            if task_ids is None:
                task_ids = ids_by_tag
            else:
                # intersection
                task_ids = list(set(task_ids).intersection(set(ids_by_tag)))

        # Fetch paginated tasks from repository
        result = await self.task_repo.list_tasks({}, limit + 1, cursor_id)

        items = result["items"]
        next_cursor = result["next_cursor"]

        # Post-filter by task_ids if provided
        if task_ids is not None:
            if not task_ids:
                return {"items": [], "next_cursor": None}
            items = [i for i in items if i["id"] in task_ids]

        # Ensure only up to `limit` items are returned
        if len(items) > limit:
            last = items[limit - 1]
            next_cursor = self._encode_cursor(last["id"])
            items = items[:limit]

        # ✅ Final consistent response for FastAPI
        return {"items": items, "next_cursor": next_cursor}
