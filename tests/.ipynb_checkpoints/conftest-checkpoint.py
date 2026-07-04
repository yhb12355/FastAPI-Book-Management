# tests/conftest.py
import sys
from pathlib import Path

# 项目根目录（FastAPILearn）
sys.path.append(str(Path(__file__).parent.parent))

import pytest
import pytest_asyncio
from typing import AsyncGenerator
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

# ✅ 关键修改：从 backend.main 导入 application
from backend.main import application
from app.database import Base, get_db
from app import models


# ---------- 1. 测试数据库 ----------
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestAsyncSessionLocal = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ---------- 2. 重写依赖注入 ----------
async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
    async with TestAsyncSessionLocal() as session:
        yield session

application.dependency_overrides[get_db] = override_get_db

# ---------- 3. 修复：使用 pytest_asyncio.fixture 装饰异步 autouse fixture ----------
@pytest_asyncio.fixture(autouse=True, scope="function")  # 👈 关键改动
async def setup_database():
    """每个测试前创建表，测试后删除表"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)

# ---------- 4. HTTP 客户端 fixture ----------
@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    transport = ASGITransport(app=application)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        yield client

# ---------- 5. 获取 Token 的辅助 fixture ----------
@pytest.fixture
async def get_token(async_client: AsyncClient) -> str:
    # 注册
    reg_resp = await async_client.post(
        "/auth/register",
        params={"username": "testuser", "password": "testpass123"}
    )
    assert reg_resp.status_code == 200
    # 登录
    login_resp = await async_client.post(
        "/auth/login",
        data={"username": "testuser", "password": "testpass123"}
    )
    assert login_resp.status_code == 200
    return login_resp.json()["access_token"]