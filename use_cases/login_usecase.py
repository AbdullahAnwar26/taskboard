from utils.auth_helper import create_access_token, create_refresh_token

class LoginUseCase:
    def __init__(self, user_repo):
        self.user_repo = user_repo

    async def execute(self, email: str, password: str):
        user = await self.user_repo.get_by_email(email)
        if not user:
            return {"error": "User not found"}
        if not self.user_repo.verify_password(password, user["password"]):
            return {"error": "Incorrect password"}

        access_token = create_access_token({"sub": user["id"], "email": email})
        refresh_token = create_refresh_token({"sub": user["id"], "email": email})

        # Save refresh token for later logout / verification
        await self.user_repo.update_refresh_token(email, refresh_token)

        return {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "token_type": "bearer"
        }
