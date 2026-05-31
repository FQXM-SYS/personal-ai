"""API 路由定义"""

from datetime import timedelta
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.core.config import settings
from app.db.database import get_db
from app.db.models import User, Interaction, UserPreference
from app.models.schemas import (
    UserCreate, UserResponse, UserLogin, Token,
    InteractionCreate, InteractionResponse,
    PreferenceCreate, PreferenceResponse,
    AIQuery, AIResponse, PushMessage,
    DailySummary, LearningLogResponse
)
from app.services.auth_service import AuthService
from app.services.ai_service import ai_service
from app.services.model_service import model_service
from app.learning.learning_service import learning_service
from app.push.push_service import push_service
from app.db.obsidian_storage import obsidian_storage

api_router = APIRouter()


# 认证相关路由
@api_router.post("/auth/register", response_model=UserResponse, tags=["认证"])
async def register(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """用户注册"""
    # 检查用户名是否已存在
    result = await db.execute(
        select(User).where(User.username == user_data.username)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查邮箱是否已存在
    result = await db.execute(
        select(User).where(User.email == user_data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="邮箱已被注册"
        )
    
    # 创建用户
    hashed_password = AuthService.get_password_hash(user_data.password)
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hashed_password
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return user


@api_router.post("/auth/login", response_model=Token, tags=["认证"])
async def login(
    user_data: UserLogin,
    db: AsyncSession = Depends(get_db)
):
    """用户登录"""
    user = await AuthService.authenticate_user(
        db, user_data.username, user_data.password
    )
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="用户名或密码错误",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = AuthService.create_access_token(
        data={"sub": user.username},
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    
    return {"access_token": access_token, "token_type": "bearer"}


@api_router.get("/auth/me", response_model=UserResponse, tags=["认证"])
async def get_current_user(
    current_user: User = Depends(AuthService.get_current_user)
):
    """获取当前用户信息"""
    return current_user


# AI 交互路由
@api_router.post("/ai/query", response_model=AIResponse, tags=["AI"])
async def ai_query(
    query_data: AIQuery,
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """AI 查询 - 支持模型切换"""
    # 获取用户上下文
    context = ai_service.get_user_context(current_user.id)
    if query_data.context:
        context = f"{context}\n{query_data.context}"
    
    # 生成响应（使用模型服务）
    result = await model_service.generate_response(
        query=query_data.query,
        user_id=current_user.id,
        context=context
    )
    
    # 记录交互到 Obsidian
    obsidian_storage.save_interaction(
        user_id=current_user.id,
        interaction_type="query",
        content=query_data.query,
        response=result["response"],
        metadata={"model": result.get("model")}
    )
    
    # 记录到数据库
    interaction = Interaction(
        user_id=current_user.id,
        interaction_type="query",
        content=query_data.query,
        response=result["response"],
        metadata=result.get("metadata")
    )
    db.add(interaction)
    await db.commit()
    
    # 触发学习
    await learning_service.learn_from_interaction(
        db, current_user.id, interaction
    )
    
    return AIResponse(
        response=result["response"],
        confidence=result["confidence"],
        metadata=result.get("metadata")
    )


# 模型管理路由
@api_router.get("/models", tags=["模型"])
async def get_models(
    current_user: User = Depends(AuthService.get_current_user)
):
    """获取可用模型列表"""
    return model_service.get_available_models()


@api_router.get("/models/current", tags=["模型"])
async def get_current_model(
    current_user: User = Depends(AuthService.get_current_user)
):
    """获取当前使用的模型"""
    return model_service.get_current_model()


@api_router.post("/models/switch/{model_id}", tags=["模型"])
async def switch_model(
    model_id: str,
    current_user: User = Depends(AuthService.get_current_user)
):
    """切换模型"""
    try:
        result = model_service.switch_model(model_id)
        return result
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@api_router.delete("/models/history", tags=["模型"])
async def clear_model_history(
    current_user: User = Depends(AuthService.get_current_user)
):
    """清除对话历史"""
    model_service.clear_history(current_user.id)
    return {"message": "对话历史已清除"}


# 交互记录路由
@api_router.get(
    "/interactions",
    response_model=List[InteractionResponse],
    tags=["交互"]
)
async def get_interactions(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取交互历史"""
    result = await db.execute(
        select(Interaction)
        .where(Interaction.user_id == current_user.id)
        .order_by(Interaction.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    return result.scalars().all()


@api_router.get(
    "/interactions/{interaction_id}",
    response_model=InteractionResponse,
    tags=["交互"]
)
async def get_interaction(
    interaction_id: str,
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取单个交互详情"""
    result = await db.execute(
        select(Interaction).where(
            Interaction.id == interaction_id,
            Interaction.user_id == current_user.id
        )
    )
    interaction = result.scalar_one_or_none()
    if not interaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="交互记录不存在"
        )
    return interaction


# 用户偏好路由
@api_router.get(
    "/preferences",
    response_model=List[PreferenceResponse],
    tags=["偏好"]
)
async def get_preferences(
    category: Optional[str] = None,
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户偏好"""
    query = select(UserPreference).where(
        UserPreference.user_id == current_user.id
    )
    if category:
        query = query.where(UserPreference.category == category)
    
    result = await db.execute(query)
    return result.scalars().all()


@api_router.post(
    "/preferences",
    response_model=PreferenceResponse,
    tags=["偏好"]
)
async def create_preference(
    pref_data: PreferenceCreate,
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建用户偏好"""
    preference = UserPreference(
        user_id=current_user.id,
        category=pref_data.category,
        key=pref_data.key,
        value=pref_data.value,
        confidence=pref_data.confidence
    )
    db.add(preference)
    await db.commit()
    await db.refresh(preference)
    return preference


# 学习和摘要路由
@api_router.get(
    "/learning/profile",
    tags=["学习"]
)
async def get_user_profile(
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户画像"""
    profile = await learning_service.get_user_profile(
        db, current_user.id
    )
    return profile


@api_router.get(
    "/learning/daily-summary",
    response_model=DailySummary,
    tags=["学习"]
)
async def get_daily_summary(
    current_user: User = Depends(AuthService.get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取每日摘要"""
    summary = await learning_service.generate_daily_summary(
        db, current_user.id
    )
    return summary


# 推送路由
@api_router.post("/push/send", tags=["推送"])
async def send_push(
    message: PushMessage,
    current_user: User = Depends(AuthService.get_current_user)
):
    """发送推送"""
    result = await push_service.send_push(
        current_user.id,
        message.dict(),
        message.channels
    )
    return result


# 系统路由
@api_router.get("/health", tags=["系统"])
async def health_check():
    """健康检查"""
    return {
        "status": "healthy",
        "version": settings.APP_VERSION,
        "timestamp": func.now()
    }