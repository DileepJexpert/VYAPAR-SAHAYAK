"""Create initial admin user."""

import asyncio
import sys

from passlib.hash import bcrypt
from sqlalchemy import select

from src.database import async_session
from src.models import AdminUser


async def create_admin(username: str = "admin", password: str = "admin123", name: str = "Admin"):
    async with async_session() as db:
        result = await db.execute(select(AdminUser).where(AdminUser.username == username))
        existing = result.scalar_one_or_none()
        if existing:
            print(f"Admin user '{username}' already exists.")
            return

        admin = AdminUser(
            username=username,
            password_hash=bcrypt.hash(password),
            name=name,
            role="super_admin",
        )
        db.add(admin)
        await db.commit()
        print(f"Admin user '{username}' created successfully.")


if __name__ == "__main__":
    username = sys.argv[1] if len(sys.argv) > 1 else "admin"
    password = sys.argv[2] if len(sys.argv) > 2 else "admin123"
    name = sys.argv[3] if len(sys.argv) > 3 else "Admin"
    asyncio.run(create_admin(username, password, name))
