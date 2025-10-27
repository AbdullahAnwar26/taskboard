class CreateCategoryUseCase:
    def __init__(self, category_repo):
        self.category_repo = category_repo

    async def execute(self, payload: dict):
        return await self.category_repo.create(payload)
