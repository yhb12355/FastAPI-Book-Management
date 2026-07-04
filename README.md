# FastAPI 图书管理系统

一个基于 FastAPI + SQLAlchemy + JWT 的 RESTful API 图书管理项目。

## 技术栈

- FastAPI
- SQLAlchemy 2.0 (异步)
- JWT (python-jose)
- bcrypt
- Alembic
- pytest + pytest-asyncio

## 主要功能

- 用户注册 / JWT 登录
- 书籍 CRUD（创建、查询、更新、删除）
- 创建时自动查重（书名 + 作者）
- 支持按状态过滤 + 分页
- 异步并发获取书籍详情 + 名言（asyncio.gather）
- 统一响应格式与全局异常处理
- 单元测试覆盖核心接口

## 快速开始

```bash
# 克隆项目
git clone https://github.com/yhb12355/FastAPI-Book-Management.git

# 进入目录
cd FastAPI-Book-Management

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 创建 .env 文件，写入 SECRET_KEY
echo "SECRET_KEY=your-secret-key" > .env

# 执行数据库迁移
alembic upgrade head

# 启动服务
fastapi dev backend/main.py
