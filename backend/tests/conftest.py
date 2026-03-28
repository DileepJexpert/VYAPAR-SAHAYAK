"""Pytest fixtures for backend tests."""

import asyncio
from datetime import datetime, timezone
from uuid import uuid4

import pytest
import pytest_asyncio
from httpx import ASGITransport, AsyncClient
from passlib.hash import bcrypt
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.database import Base, get_db
from src.main import app
from src.models import AdminUser, Business, Contact, Product, Transaction


# Use SQLite for tests (in-memory)
TEST_DATABASE_URL = "sqlite+aiosqlite:///./test.db"

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestingSession = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def db():
    async with TestingSession() as session:
        yield session


async def override_get_db():
    async with TestingSession() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


app.dependency_overrides[get_db] = override_get_db


@pytest_asyncio.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


@pytest_asyncio.fixture
async def admin_user(db: AsyncSession):
    admin = AdminUser(
        username="testadmin",
        password_hash=bcrypt.hash("testpass"),
        name="Test Admin",
        role="admin",
    )
    db.add(admin)
    await db.commit()
    return admin


@pytest_asyncio.fixture
async def sample_business(db: AsyncSession):
    biz = Business(
        phone_number="+919876543210",
        business_name="Test Store",
        owner_name="Test Owner",
        language="hinglish",
    )
    db.add(biz)
    await db.commit()
    return biz


@pytest_asyncio.fixture
async def sample_contact(db: AsyncSession, sample_business: Business):
    contact = Contact(
        business_id=sample_business.id,
        name="Sharma ji",
        name_normalized="sharma",
        phone_number="+919876543299",
        contact_type="customer",
        running_balance=500000,  # 5000 rupees
    )
    db.add(contact)
    await db.commit()
    return contact


@pytest_asyncio.fixture
async def admin_token(client: AsyncClient, admin_user: AdminUser):
    resp = await client.post("/api/v1/auth/admin/login", json={
        "username": "testadmin",
        "password": "testpass",
    })
    return resp.json()["access_token"]


@pytest_asyncio.fixture
async def owner_token(client: AsyncClient, sample_business: Business, db: AsyncSession):
    from src.auth.jwt_handler import create_owner_tokens
    tokens = create_owner_tokens(sample_business.id, sample_business.phone_number)
    return tokens["access_token"]
