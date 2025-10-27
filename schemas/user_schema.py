from pydantic import BaseModel, EmailStr


class SignupRequest(BaseModel):
    email: EmailStr


class VerifySignupRequest(BaseModel):
    email: EmailStr
    otp: str
    password: str


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class MessageResponse(BaseModel):
    message: str


class TokenResponse(BaseModel):
    """
    Response schema for login or token refresh operations.
    Includes both access and refresh tokens.
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
