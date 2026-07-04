from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError

from enum import Enum
from app.database import engine
from app import models
from app.schemas import ApiResponse
from app.routers import books, auth
from app.logger import logger
from starlette.exceptions import HTTPException as StarletteHTTPException


import asyncio
#----------外接数据库---------------
@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时执行: 创建数据库表（如果不存在）[reference:29]
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)
    yield
    # 关闭时执行: 可以在这里关闭数据库引擎等
    await engine.dispose()

# 创建 FastAPI 实例，并传入 lifespan 管理器
application = FastAPI(
    lifespan=lifespan, 
    title="图书管理系统 API",
    description="这是一个基于 FastAPI 的图书管理后端服务。", 
    version="1.0.0",
    swagger_ui_parameters={"locale": "zh-CN"} 
                     )

# ---------- 注册路由 ----------
application.include_router(books.router) 
application.include_router(auth.router)

# ---------- 全局异常拦截（统一包装格式）----------
# 1. 拦截 FastAPI 自带的 404/401/403 等 HTTP 异常
@application.exception_handler(StarletteHTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content=ApiResponse(code=exc.status_code, message=exc.detail, data=None).model_dump()
    )

# 2. 拦截 Pydantic 参数校验失败（请求体/查询参数格式不对）
@application.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    # 把校验失败的细节拼接成一条 readable 的报错
    errors = []
    for error in exc.errors():
        field = "->".join(str(loc) for loc in error['loc'])
        errors.append(f"{field}: {error['msg']}")
    detail_msg = "; ".join(errors)
    
    return JSONResponse(
        status_code=422,
        content=ApiResponse(code=422, message=f"参数校验失败: {detail_msg}", data=None).model_dump()
    )

@application.exception_handler(Exception)
async def general_exception_handler(request, exc):
    # 注意：这里最好用日志记录一下 exc，方便排查（我们明天加日志，今天先这样）
    return JSONResponse(
        status_code=500,
        content=ApiResponse(code=500, message=f"服务器开小差了: {str(exc)}", data=None).model_dump()
    )


