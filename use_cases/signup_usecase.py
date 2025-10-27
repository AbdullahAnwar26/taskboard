from utils.otp_helper import OTPManager

class SignupUseCase:
    def __init__(self, user_repo):
        self.user_repo = user_repo

    async def execute(self, email: str):
        """Handles signup by checking if user exists and sending OTP."""
        user = await self.user_repo.get_by_email(email)
        if user:
            return {"success": False, "message": "User already exists. Please login."}

        otp_result = OTPManager.generate_otp(email)

        # Return the message provided by OTPManager
        return {
            "success": otp_result["success"],
            "message": otp_result["message"]
        }
