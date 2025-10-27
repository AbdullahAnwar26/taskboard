import base64
PAGE_SIZE = int(__import__("os").environ.get("PAGE_SIZE", 10))

class SearchTasksUseCase:
    def __init__(self, task_repo):
        self.task_repo = task_repo

    def _encode_cursor(self, last_id: str | None) -> str | None:
        if not last_id:
            return None
        return base64.urlsafe_b64encode(last_id.encode()).decode()

    def _decode_cursor(self, cursor: str | None) -> str | None:
        if not cursor:
            return None
        try:
            return base64.urlsafe_b64decode(cursor.encode()).decode()
        except Exception:
            return None

    async def execute(self, q: str | None = None, cursor: str | None = None, limit: int | None = None):
        cursor_id = self._decode_cursor(cursor)
        limit = limit or PAGE_SIZE

        # Use search if query exists, otherwise list all tasks
        if q:
            items = await self.task_repo.search(q, limit + 1, cursor_id)
        else:
            items = await self.task_repo.list(limit + 1, cursor_id)

        next_cursor = None
        if len(items) > limit:
            next_cursor = self._encode_cursor(items[limit - 1]["id"])
            items = items[:limit]

        return {"items": items, "next_cursor": next_cursor}
