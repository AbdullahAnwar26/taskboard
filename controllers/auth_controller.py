from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from container import get_container
from schemas.user_schema import *
from use_cases.signup_usecase import SignupUseCase
from use_cases.verify_signup_otp import VerifySignupOTPUseCase
from use_cases.login_usecase import LoginUseCase
from use_cases.logout_usecase import LogoutUseCase
from use_cases.refresh_usecase import RefreshUseCase
from utils.auth_helper import decode_token, blacklist_token

router = APIRouter(prefix="/auth", tags=["auth"])
container = get_container()
security = HTTPBearer()


# -------------------------------
# Current User Helper
# -------------------------------
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    payload = decode_token(token, expected_type="access")
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired access token"
        )
    return payload


# -------------------------------
# Signup & Verification
# -------------------------------
@router.post("/signup", response_model=MessageResponse)
async def signup(payload: SignupRequest):
    uc = container.resolve(SignupUseCase)
    return await uc.execute(payload.email)


@router.post("/verify", response_model=MessageResponse)
async def verify_signup(payload: VerifySignupRequest):
    uc = container.resolve(VerifySignupOTPUseCase)
    result = await uc.execute(payload.email, payload.otp, payload.password)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return {"message": result["message"]}


# -------------------------------
# Login
# -------------------------------
@router.post("/login", response_model=TokenResponse)
async def login(payload: LoginRequest):
    uc = container.resolve(LoginUseCase)
    result = await uc.execute(payload.email, payload.password)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


# -------------------------------
# Refresh Token
# -------------------------------
@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(payload: dict):
    refresh_token = payload.get("refresh_token")
    if not refresh_token:
        raise HTTPException(status_code=400, detail="Refresh token is required")

    uc = container.resolve(RefreshUseCase)
    result = await uc.execute(refresh_token)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


# -------------------------------
# Logout (using refresh token only)
# -------------------------------
@router.post("/logout", response_model=MessageResponse)
async def logout(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Logs out the user by blacklisting the provided refresh token.
    Just send the refresh token in Authorization header:
    Bearer <refresh_token>
    """
    token = credentials.credentials
    payload = decode_token(token, expected_type="refresh")

    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired refresh token"
        )

    blacklist_token(token)
    uc = container.resolve(LogoutUseCase)
    await uc.execute(payload.get("sub"))
    return {"message": "Logged out successfully — refresh token invalidated."}
