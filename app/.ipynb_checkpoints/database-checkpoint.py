from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession
from sqlalchemy.orm import DeclarativeBase

# 1. 指定数据库文件地址，+aiosqlite 表示使用异步驱动[reference:6]
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./books.db"

# 2. 创建异步引擎（中央厨房）[reference:7][reference:8]
engine = create_async_engine(
    SQLALCHEMY_DATABASE_URL,
    echo=True,  # 开发时设为 True，可以在控制台看到执行的SQL语句[reference:9]
)

# 3. 创建异步会话工厂（订单篮生成器）[reference:10][reference:11]
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 提交后让对象不过期，方便后续操作[reference:12]
)

# 4. 模型基类[reference:13][reference:14]
class Base(DeclarativeBase):
    pass

# ---------获取数据库会话------------
async def get_db() -> AsyncSession:
    async with AsyncSessionLocal() as session:
        yield session