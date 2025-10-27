from dataclasses import dataclass
from datetime import datetime

@dataclass
class TaskEntity:
    id: str | None
    title: str
    description: str
    due_date: datetime
    status: str = "pending"
    deleted: bool = False
    created_at: datetime | None = None
    updated_at: datetime | None = None
