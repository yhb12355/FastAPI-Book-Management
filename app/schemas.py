# app/schemas.py
from pydantic import BaseModel, ConfigDict, Field
from typing import Generic, TypeVar, Optional, List

from app.enums import BookStatus

# ---------- 泛型统一响应模型 ----------
# 定义一个泛型变量 T，表示 data 字段可以是任意类型
T = TypeVar('T')

class BookBase(BaseModel):
    title: str
    author: str
    year: Optional[int] = None
    status: str = "available"

# 这就是我们统一返回的“金标准”格式
class ApiResponse(BaseModel, Generic[T]):
     # 这行是关键！告诉 Pydantic 允许读取 ORM 对象的属性
    model_config = ConfigDict(from_attributes=True)
    code: int = 0          # 业务状态码：0 代表成功，非 0 代表失败
    message: str = "success"  # 提示信息
    data: Optional[T] = None  # 真正的数据包（可以是字典、列表、或单个对象）


# ---------- 书籍相关 Pydantic 模型 ----------

# 用于创建书籍的模型
class BookCreate(BaseModel):
    title: str
    author: str
    year: Optional[int] = Field(default = None, ge = 1900, le =2026)
    status: BookStatus = BookStatus.AVAILABLE

# 用于返回书籍信息的模型（包含id）
class BookResponse(BookBase):
    id: int
    title: str
    author: str
    year: Optional[int]
    status: BookStatus
    model_config = ConfigDict(from_attributes = True)  # 允许从ORM转换


class BookFilterParams(BaseModel):
    status: Optional[BookStatus] = Field(
        default=None, 
        description="按状态过滤"
    )
    limit: int = Field(
        default=10, 
        ge=1, 
        le=100, 
        description="每页条数"
    )
    offset: int = Field(
        default=0, 
        ge=0, 
        description="跳过前面N条"
    )

