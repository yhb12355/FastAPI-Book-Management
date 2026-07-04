# app/models.py
from sqlalchemy import String, Integer
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class Book(Base):
    __tablename__ = "books"  # 对应数据库中的表名[reference:18]

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String, index=True)
    author: Mapped[str] = mapped_column(String, index=True)
    year: Mapped[int] = mapped_column(Integer, nullable=True)  # nullable=True 表示该字段允许为空
    status: Mapped[str] = mapped_column(String, default="available")  # 设置默认值

# ========== 新增：用户表 ==========
class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String, unique=True, index=True, nullable=False)  # 唯一索引
    password_hash: Mapped[str] = mapped_column(String, nullable=False)  # 存加密后的密码