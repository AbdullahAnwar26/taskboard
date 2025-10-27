import asyncio
import os

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from controllers.task_controller import router as task_router
from controllers.category_controller import router as category_router
from controllers.tag_controller import router as tag_router
from controllers.auth_controller import router as auth_router
from container import create_container
from utils.auth_helper import decode_token as decode_access_token  # ✅ fixed import
from dotenv import load_dotenv  # ✅ load environment variables

# --- Load environment variables from .env ---
load_dotenv()

# --- Security setup ---
security = HTTPBearer()

def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    Global dependency to verify JWT token for protected routes.
    """
    token = credentials.credentials
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    return payload

# --- FastAPI app setup ---
app = FastAPI(title="TaskBoard API")

# --- Include Routers ---
# Auth routes (public)
app.include_router(auth_router)

# Protected routes (require valid token)
app.include_router(task_router, dependencies=[Depends(get_current_user)])
app.include_router(category_router, dependencies=[Depends(get_current_user)])
app.include_router(tag_router, dependencies=[Depends(get_current_user)])

# --- Dependency container ---
container = create_container()

# --- Startup event ---
@app.on_event("startup")
async def startup_event():
    """
    Starts the OverdueWorker as a background task without blocking the main event loop.
    """
    await container.resolve_background_job()

# --- Root route ---
@app.get("/")
def root():
    """
    Simple health check route.
    """
    return {"message": "TaskBoard API is running 🚀"}
