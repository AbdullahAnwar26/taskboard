class CreateTagUseCase:
    def __init__(self, tag_repo):
        self.tag_repo = tag_repo

    async def execute(self, payload: dict):
        return await self.tag_repo.create(payload)
