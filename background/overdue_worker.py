import asyncio
from datetime import timedelta
import os

INTERVAL_SECONDS = int(os.getenv("OVERDUE_JOB_INTERVAL", 60))  # run every 60 seconds by default

class OverdueWorker:
    def __init__(self, task_repository):
        self.task_repo = task_repository

    async def run_periodic(self):
        # Run indefinitely as a background coroutine
        while True:
            try:
                modified = await self.task_repo.mark_overdue()
                if modified:
                    print(f"[OverdueWorker] Marked {modified} tasks as overdue")
            except Exception as e:
                print("[OverdueWorker] Error:", e)
            await asyncio.sleep(INTERVAL_SECONDS)
