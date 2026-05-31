"""API 测试"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.db.database import Base, get_db

# 测试数据库 URL
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:postgres@localhost:5432/test_personal_ai"

# 创建测试引擎
engine = create_async_engine(TEST_DATABASE_URL, echo=True)
TestSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


async def override_get_db():
    """覆盖数据库依赖"""
    async with TestSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture
def test_user():
    """测试用户数据"""
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpassword123"
    }


@pytest.fixture
def auth_headers(test_user):
    """认证头"""
    # 注册用户
    client.post("/api/v1/auth/register", json=test_user)
    
    # 登录获取 token
    response = client.post("/api/v1/auth/login", json={
        "username": test_user["username"],
        "password": test_user["password"]
    })
    token = response.json()["access_token"]
    
    return {"Authorization": f"Bearer {token}"}


def test_health_check():
    """测试健康检查"""
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_register_user(test_user):
    """测试用户注册"""
    response = client.post("/api/v1/auth/register", json=test_user)
    assert response.status_code == 200
    data = response.json()
    assert data["username"] == test_user["username"]
    assert data["email"] == test_user["email"]
    assert "id" in data


def test_register_duplicate_user(test_user):
    """测试重复注册"""
    # 第一次注册
    client.post("/api/v1/auth/register", json=test_user)
    
    # 第二次注册应该失败
    response = client.post("/api/v1/auth/register", json=test_user)
    assert response.status_code == 400


def test_login_user(test_user):
    """测试用户登录"""
    # 先注册
    client.post("/api/v1/auth/register", json=test_user)
    
    # 登录
    response = client.post("/api/v1/auth/login", json={
        "username": test_user["username"],
        "password": test_user["password"]
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(test_user):
    """测试错误密码登录"""
    # 先注册
    client.post("/api/v1/auth/register", json=test_user)
    
    # 使用错误密码登录
    response = client.post("/api/v1/auth/login", json={
        "username": test_user["username"],
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_get_current_user(auth_headers):
    """测试获取当前用户"""
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "username" in data
    assert "email" in data


def test_ai_query(auth_headers):
    """测试 AI 查询"""
    query_data = {
        "query": "你好，请介绍一下自己",
        "use_memory": True
    }
    response = client.post(
        "/api/v1/ai/query",
        json=query_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "confidence" in data


def test_get_interactions(auth_headers):
    """测试获取交互历史"""
    # 先创建一个交互
    query_data = {"query": "测试查询", "use_memory": True}
    client.post("/api/v1/ai/query", json=query_data, headers=auth_headers)
    
    # 获取交互历史
    response = client.get("/api/v1/interactions", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_preferences(auth_headers):
    """测试获取用户偏好"""
    response = client.get("/api/v1/preferences", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_create_preference(auth_headers):
    """测试创建用户偏好"""
    pref_data = {
        "category": "topic",
        "key": "technology",
        "value": "python",
        "confidence": 0.8
    }
    response = client.post(
        "/api/v1/preferences",
        json=pref_data,
        headers=auth_headers
    )
    assert response.status_code == 200
    data = response.json()
    assert data["category"] == pref_data["category"]
    assert data["key"] == pref_data["key"]


def test_get_user_profile(auth_headers):
    """测试获取用户画像"""
    response = client.get("/api/v1/learning/profile", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "topics" in data
    assert "styles" in data


def test_get_daily_summary(auth_headers):
    """测试获取每日摘要"""
    response = client.get("/api/v1/learning/daily-summary", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert "date" in data
    assert "total_interactions" in data


def test_unauthorized_access():
    """测试未授权访问"""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == 401


def test_invalid_token():
    """测试无效 token"""
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.get("/api/v1/auth/me", headers=headers)
    assert response.status_code == 401