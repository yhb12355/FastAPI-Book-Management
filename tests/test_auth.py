# tests/test_auth.py
import pytest

@pytest.mark.asyncio
async def test_register_success(async_client):
    """测试注册成功"""
    resp = await async_client.post(
        "/auth/register",
        params={"username": "alice", "password": "123456"}
    )
    assert resp.status_code == 200
    assert resp.json()["message"] == "注册成功，请登录"

@pytest.mark.asyncio
async def test_register_duplicate(async_client):
    """测试重复注册（先注册一次，再注册同样的用户名）"""
    await async_client.post("/auth/register", params={"username": "bob", "password": "123456"})
    resp2 = await async_client.post("/auth/register", params={"username": "bob", "password": "123456"})
    assert resp2.status_code == 400
    assert "已被注册" in resp2.text

@pytest.mark.asyncio
async def test_login_success(async_client):
    """测试登录成功，返回 Token"""
    await async_client.post("/auth/register", params={"username": "carol", "password": "123456"})
    resp = await async_client.post(
        "/auth/login",
        data={"username": "carol", "password": "123456"}  # 注意：OAuth2 表单用 data，不是 json
    )
    assert resp.status_code == 200
    assert "access_token" in resp.json()

@pytest.mark.asyncio
async def test_login_wrong_password(async_client):
    """测试密码错误，返回 401"""
    await async_client.post("/auth/register", params={"username": "dave", "password": "123456"})
    resp = await async_client.post(
        "/auth/login",
        data={"username": "dave", "password": "wrong"}
    )
    assert resp.status_code == 401