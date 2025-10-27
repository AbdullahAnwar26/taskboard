from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional

class TaskCreate(BaseModel):
    title: str = Field(..., min_length=1)
    description: Optional[str] = None
    due_date: datetime
    category_ids: Optional[List[str]] = []
    tag_ids: Optional[List[str]] = []


class TaskResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    due_date: datetime
    status: str
    deleted: bool


class TaskListResponse(BaseModel):
    items: List[TaskResponse]
    next_cursor: Optional[str] = None
