from fastapi import APIRouter, HTTPException, Query
from typing import Optional
from container import get_container
from schemas.task_schema import TaskCreate, TaskListResponse
from use_cases.create_task import CreateTaskUseCase
from use_cases.list_tasks import ListTasksUseCase
from use_cases.update_task_status import UpdateTaskStatusUseCase
from use_cases.delete_task import DeleteTaskUseCase
from use_cases.search_tasks import SearchTasksUseCase

router = APIRouter(prefix="/tasks", tags=["tasks"])
container = get_container()


@router.post("", status_code=201)
async def create_task(payload: TaskCreate):
    uc: CreateTaskUseCase = container.resolve(CreateTaskUseCase)
    task_id = await uc.execute(payload.model_dump())
    return {"id": task_id, "message": "Task created"}


@router.get("", response_model=TaskListResponse)
async def list_tasks(
    category_id: Optional[str] = Query(None),
    tag_id: Optional[str] = Query(None),
    cursor: Optional[str] = Query(None),
    limit: Optional[int] = Query(None)
):
    uc: ListTasksUseCase = container.resolve(ListTasksUseCase)
    result = await uc.execute(category_id=category_id, tag_id=tag_id, cursor=cursor, limit=limit)

    # Ensure response matches schema
    if isinstance(result, dict) and "items" in result:
        # Guarantee items is a list, not a dict
        result["items"] = list(result.get("items", []))
    else:
        result = {"items": [], "next_cursor": None}

    return result


@router.patch("/{task_id}/status")
async def update_status(task_id: str, status: str = Query(...)):
    uc: UpdateTaskStatusUseCase = container.resolve(UpdateTaskStatusUseCase)
    try:
        await uc.execute(task_id, status)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "Status updated"}


@router.delete("/{task_id}")
async def delete_task(task_id: str):
    uc: DeleteTaskUseCase = container.resolve(DeleteTaskUseCase)
    try:
        await uc.execute(task_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return {"message": "Task soft-deleted"}


@router.get("/search", response_model=TaskListResponse)
async def search(
    q: Optional[str] = Query(None),
    cursor: Optional[str] = Query(None),
    limit: Optional[int] = Query(None)
):
    uc: SearchTasksUseCase = container.resolve(SearchTasksUseCase)
    result = await uc.execute(q or "", cursor, limit)

    if isinstance(result, dict) and "items" in result:
        result["items"] = list(result.get("items", []))
    else:
        result = {"items": [], "next_cursor": None}

    return result