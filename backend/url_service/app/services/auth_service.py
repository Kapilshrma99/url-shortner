from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.shared.models import User
from backend.shared.security import create_access_token, hash_password, verify_password


class AuthService:
    @staticmethod
    async def register(db: AsyncSession, email: str, password: str) -> User:
        existing = await db.scalar(select(User).where(User.email == email))
        if existing:
            raise ValueError("Email already registered")
        user = User(email=email, password_hash=hash_password(password))
        db.add(user)
        await db.commit()
        await db.refresh(user)
        return user

    @staticmethod
    async def login(db: AsyncSession, email: str, password: str) -> tuple[str, User]:
        user = await db.scalar(select(User).where(User.email == email))
        if not user or not verify_password(password, user.password_hash):
            raise ValueError("Invalid email or password")
        if not user.is_active:
            raise ValueError("User is inactive")
        return create_access_token(user.id, user.email), user
