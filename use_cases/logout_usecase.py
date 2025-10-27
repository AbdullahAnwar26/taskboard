class LogoutUseCase:
    def __init__(self, user_repo):
        self.user_repo = user_repo

    async def execute(self, email: str):
        await self.user_repo.remove_refresh_token(email)
        return {"message": "Logged out successfully"}
