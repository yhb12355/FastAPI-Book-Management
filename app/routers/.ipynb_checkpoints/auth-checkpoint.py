from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import timedelta
from app.logger import logger
from app.database import get_db
from app.models import User
from app.schemas import ApiResponse
from app.security import (
    get_password_hash, verify_password, create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES
)

router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register")
async def register(username: str, password: str, db: AsyncSession = Depends(get_db)):
    """注册新用户"""
    # 1. 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == username))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="用户名已被注册")
    
    # 2. 创建新用户（密码加密后存储）
    hashed_pwd = get_password_hash(password)
    new_user = User(username=username, password_hash=hashed_pwd)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    logger.info(f"用户注册成功: {username}")
    return ApiResponse(message="注册成功，请登录")

@router.post("/login")
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: AsyncSession = Depends(get_db)
):
    """登录接口，返回 JWT Token"""
    # 1. 查询用户
    result = await db.execute(select(User).where(User.username == form_data.username))
    user = result.scalars().first()
    
    # 2. 校验用户名和密码
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 3. 生成 Token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.username}, expires_delta=access_token_expires
    )

    logger.info(f"用户登录成功: {form_data.username}")
    return {"access_token": access_token, "token_type": "bearer"}