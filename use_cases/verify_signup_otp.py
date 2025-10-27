from utils.otp_helper import OTPManager

class VerifySignupOTPUseCase:
    def __init__(self, user_repo):
        self.user_repo = user_repo

    async def execute(self, email: str, otp: str, password: str):
        if not OTPManager.verify_otp(email, otp):
            return {"error": "Invalid or expired OTP"}
        user = await self.user_repo.create_user(email, password)
        return {"message": "User registered successfully", "user": user}
