from fastapi import APIRouter, HTTPException
from schemas.category_schema import CategoryCreate
from container import get_container
from use_cases.create_category import CreateCategoryUseCase

router = APIRouter(prefix="/categories", tags=["categories"])
container = get_container()

@router.post("", status_code=201)
async def create_category(payload: CategoryCreate):
    """
    Create a new category.
    """
    uc: CreateCategoryUseCase = container.resolve(CreateCategoryUseCase)
    category_id = await uc.execute(payload.model_dump())
    return {"id": category_id, "message": "Category created"}
