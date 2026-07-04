# tests/test_books.py
import pytest

@pytest.mark.asyncio
async def test_create_book_success(async_client, get_token):
    """测试带 Token 创建书籍成功"""
    headers = {"Authorization": f"Bearer {get_token}"}
    resp = await async_client.post(
        "/books/",
        json={"title": "测试驱动开发", "author": "Kent Beck", "year": 2000},
        headers=headers
    )
    assert resp.status_code == 201
    assert resp.json()["data"]["title"] == "测试驱动开发"
    assert resp.json()["data"]["id"] is not None

@pytest.mark.asyncio
async def test_create_book_duplicate(async_client, get_token):
    """测试创建重复书籍（书名+作者相同）"""
    headers = {"Authorization": f"Bearer {get_token}"}
    book_data = {"title": "重构", "author": "Martin Fowler", "year": 1999}
    
    # 第一次创建
    await async_client.post("/books/", json=book_data, headers=headers)
    # 第二次创建（应该返回已存在）
    resp2 = await async_client.post("/books/", json=book_data, headers=headers)
    assert resp2.status_code == 201  # 我们自定义的返回是 201，但 data 里有内容
    assert resp2.json()["message"] == "该书已存在，无需重复添加"

@pytest.mark.asyncio
async def test_create_book_without_token(async_client):
    """测试不传 Token 访问受保护接口，应返回 401"""
    resp = await async_client.post(
        "/books/",
        json={"title": "无权限", "author": "匿名"}
    )
    assert resp.status_code == 401

@pytest.mark.asyncio
async def test_list_books(async_client, get_token):
    """测试获取书籍列表"""
    headers = {"Authorization": f"Bearer {get_token}"}
    # 先创建两本书
    await async_client.post("/books/", json={"title": "书A", "author": "A"}, headers=headers)
    await async_client.post("/books/", json={"title": "书B", "author": "B"}, headers=headers)
    
    resp = await async_client.get("/books/", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()["data"]) >= 2

@pytest.mark.asyncio
async def test_get_single_book(async_client, get_token):
    """测试获取单本书籍"""
    headers = {"Authorization": f"Bearer {get_token}"}
    # 创建一本
    create_resp = await async_client.post(
        "/books/",
        json={"title": "单本测试", "author": "测试员"},
        headers=headers
    )
    book_id = create_resp.json()["data"]["id"]
    
    # 获取它
    resp = await async_client.get(f"/books/{book_id}", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["data"]["title"] == "单本测试"