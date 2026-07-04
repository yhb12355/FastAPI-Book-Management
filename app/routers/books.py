from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Annotated, List
import asyncio
from app.database import get_db
from app import models
from app.schemas import ApiResponse, BookCreate, BookResponse, BookFilterParams
from app.enums import BookStatus
from app.security import get_current_user
from app.models import User  # 确保 User 模型已导入

# 1. 创建路由实例（相当于一个小型的 FastAPI 应用）
router = APIRouter(prefix="/books", tags=["书籍管理"])

# ---------- 名言库（这里保留着） ----------
QUOTES_MAP = {
    1: "给岁月以文明，而不是给文明以岁月。",
    2: "活着，在我们中国的语言里充满了力量。",
    3: "买下一张永久车票，登上一列永无终点的火车。",
    4: "人类以为自己驯化了植物，其实是植物驯化了智人。",
    5: "星星之火，可以燎原。",
}
async def fetch_quote_by_id(book_id: int):
    await asyncio.sleep(1)
    return QUOTES_MAP.get(book_id, "此书暂无名言加持。")


# ---------- API 路由 ----------

# 1. 创建书籍（带查重）
@router.post("/", status_code=201)
async def create_book(book: BookCreate, db: AsyncSession = Depends(get_db), current_user: User = Depends(get_current_user)):
    # 查重逻辑
    stmt = select(models.Book).where(
        models.Book.title == book.title,
        models.Book.author == book.author
    )
    result = await db.execute(stmt)
    existing = result.scalars().first()
    if existing:
        return ApiResponse(
            data=BookResponse.model_validate(existing),
            message="该书已存在，无需重复添加"
        )
    
    db_book = models.Book(**book.model_dump())
    db.add(db_book)
    await db.commit()
    await db.refresh(db_book)
    return ApiResponse(data=BookResponse.model_validate(db_book), message="创建成功")


# 2. 获取书籍列表（支持过滤+分页）
@router.get("/")
async def list_books(
    filter_params: Annotated[BookFilterParams, Query()],
    db: AsyncSession = Depends(get_db)
):
    query = select(models.Book)
    if filter_params.status:
        query = query.where(models.Book.status == filter_params.status.value)
    query = query.offset(filter_params.offset).limit(filter_params.limit)
    result = await db.execute(query)
    books = result.scalars().all()
    return ApiResponse(data=[BookResponse.model_validate(b) for b in books])

# 3. 获取详情+名言（异步并发）
@router.get("/{book_id}/detail")
async def get_book_detail(book_id: int, db: AsyncSession = Depends(get_db)):
    book_task = db.get(models.Book, book_id)
    quote_task = fetch_quote_by_id(book_id)
    book, quote = await asyncio.gather(book_task, quote_task)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return {
        "book": BookResponse.model_validate(book),
        "quote": quote
    }

# 4. 获取单本
@router.get("/{book_id}")
async def get_book(book_id: int, db: AsyncSession = Depends(get_db)):
    book = await db.get(models.Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return ApiResponse(data=BookResponse.model_validate(book))


# 5. 修改书籍（PUT 全量更新）
@router.put("/{book_id}")
async def update_book(
    book_id: int,
    book_update: BookCreate,  # 复用创建时的模型
    db: AsyncSession = Depends(get_db)
):
    # 1. 检查要修改的书是否存在
    db_book = await db.get(models.Book, book_id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # 2. 检查修改后的 (书名+作者) 是否与其他书冲突（排除自己）
    conflict_stmt = select(models.Book).where(
        models.Book.title == book_update.title,
        models.Book.author == book_update.author,
        models.Book.id != book_id  # 排除自己
    )
    result = await db.execute(conflict_stmt)
    if result.scalars().first():
        raise HTTPException(
            status_code=409,  # Conflict
            detail="另一本书已存在相同的书名和作者，无法修改"
        )
    
    # 3. 执行更新（直接修改字段值）
    db_book.title = book_update.title
    db_book.author = book_update.author
    db_book.year = book_update.year
    db_book.status = book_update.status.value  # 转成字符串存入数据库
    
    await db.commit()
    await db.refresh(db_book)
    
    return ApiResponse(
        data=BookResponse.model_validate(db_book),
        message="书籍更新成功"
    )

# 6. 删除书籍（物理删除）
@router.delete("/{book_id}")
async def delete_book(book_id: int, db: AsyncSession = Depends(get_db)):
    # 1. 检查是否存在
    db_book = await db.get(models.Book, book_id)
    if not db_book:
        raise HTTPException(status_code=404, detail="Book not found")
    
    # 2. 执行删除
    await db.delete(db_book)
    await db.commit()
    
    return ApiResponse(
        data=None,
        message="书籍删除成功"
    )
