from utils.auth_helper import decode_token, create_access_token

class RefreshUseCase:
    def __init__(self, user_repo):
        self.user_repo = user_repo

    async def execute(self, refresh_token: str):
        payload = decode_token(refresh_token, expected_type="refresh")
        email = payload.get("email")

        user = await self.user_repo.get_by_email(email)
        if not user:
            return {"error": "User not found"}

        # Optional: verify refresh token matches DB
        if user.get("refresh_token") != refresh_token:
            return {"error": "Invalid refresh token"}

        new_access_token = create_access_token({"sub": user["id"], "email": email})
        return {"access_token": new_access_token, "token_type": "bearer"}
