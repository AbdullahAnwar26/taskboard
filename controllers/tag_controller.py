from fastapi import APIRouter
from schemas.tag_schema import TagCreate
from container import get_container
from use_cases.create_tag import CreateTagUseCase

router = APIRouter(prefix="/tags", tags=["tags"])
container = get_container()

@router.post("", status_code=201)
async def create_tag(payload: TagCreate):
    """
    Create a new tag.
    """
    uc: CreateTagUseCase = container.resolve(CreateTagUseCase)
    tag_id = await uc.execute(payload.model_dump())
    return {"id": tag_id, "message": "Tag created"}
