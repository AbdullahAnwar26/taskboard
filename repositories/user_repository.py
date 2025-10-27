from .base_repository import BaseRepository
from bson import ObjectId
from datetime import datetime
from passlib.context import CryptContext

# --- Password hashing setup ---
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class UserRepository(BaseRepository):
    def __init__(self, db):
        super().__init__(db, "users")

    def hash_password(self, password: str) -> str:
        """
        Securely hash the password using bcrypt.
        Truncates to 72 bytes (bcrypt limit) to prevent ValueError.
        """
        if not password:
            raise ValueError("Password cannot be empty")

        # Truncate password to 72 bytes (bcrypt max length)
        password = password.encode("utf-8")[:72].decode("utf-8", errors="ignore")

        try:
            return pwd_context.hash(password)
        except Exception as e:
            print(f"❌ Error hashing password: {e}")
            raise ValueError("Error hashing password")

    def verify_password(self, plain: str, hashed: str) -> bool:
        """
        Verify a plain password against a bcrypt hash.
        """
        try:
            plain = plain.encode("utf-8")[:72].decode("utf-8", errors="ignore")
            return pwd_context.verify(plain, hashed)
        except Exception as e:
            print(f"❌ Error verifying password: {e}")
            return False

    async def get_by_email(self, email: str):
        """
        Find user by email.
        """
        user = await self.collection.find_one({"email": email})
        if user:
            user["id"] = str(user["_id"])
            user.pop("_id", None)
        return user

    async def create_user(self, email: str, password: str):
        """
        Create a new verified user with hashed password.
        """
        hashed_password = self.hash_password(password)
        doc = {
            "email": email,
            "password": hashed_password,
            "is_verified": True,
            "created_at": datetime.utcnow(),
            "refresh_token": None,  # reserved for later use
        }
        res = await self.collection.insert_one(doc)
        return {"id": str(res.inserted_id), "email": email, "is_verified": True}

    async def update_refresh_token(self, email: str, token: str):
        """
        Store or update a user's refresh token.
        """
        await self.collection.update_one({"email": email}, {"$set": {"refresh_token": token}})

    async def remove_refresh_token(self, email: str):
        """
        Remove user's refresh token on logout.
        """
        await self.collection.update_one({"email": email}, {"$unset": {"refresh_token": ""}})
