"""应用配置管理"""

from typing import Optional
from pydantic_settings import BaseSettings
from pydantic import Field


class Settings(BaseSettings):
    """应用设置"""
    
    # 应用配置
    APP_NAME: str = "PersonalAI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "change-this-to-a-random-secret-key"
    
    # 数据库配置 - 支持 Obsidian 本地存储
    DATABASE_TYPE: str = "obsidian"  # obsidian 或 postgresql
    DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost:5432/personal_ai"
    OBSIDIAN_VAULT_PATH: str = "C:\\Users\\15037\\Documents\\ObsidianVault"
    OBSIDIAN_AI_FOLDER: str = "PersonalAI"
    
    # AI 模型配置 - 小米模型
    XIAOMI_API_KEY: str = "tp-c38ix58ofhhoe55juz57oscee74vvex6ycglq9tdzp0vdswt"
    XIAOMI_API_URL: str = "https://api.xiaomi.com/v1"
    DEFAULT_MODEL: str = "xiaomi-megrez"
    
    # 模型列表
    AVAILABLE_MODELS: dict = {
        "xiaomi-megrez": {
            "name": "小米 Megrez",
            "provider": "xiaomi",
            "description": "小米自研大模型，适合通用对话"
        },
        "xiaomi-7b": {
            "name": "小米 7B",
            "provider": "xiaomi",
            "description": "轻量级模型，响应速度快"
        },
        "gpt-3.5-turbo": {
            "name": "GPT-3.5 Turbo",
            "provider": "openai",
            "description": "OpenAI 模型，需要 API Key"
        },
        "gpt-4": {
            "name": "GPT-4",
            "provider": "openai",
            "description": "OpenAI 高级模型"
        },
        "claude-3-sonnet": {
            "name": "Claude 3 Sonnet",
            "provider": "anthropic",
            "description": "Anthropic 模型"
        },
        "local-model": {
            "name": "本地模型",
            "provider": "local",
            "description": "本地运行的模型，无需网络"
        }
    }
    
    # 推送配置
    WECHAT_WEBHOOK_URL: str = "https://qyapi.weixin.qq.com/cgi-bin/webhook/send?key=8ee6047f-1352-48eb-95c5-203cd38caff8"
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_CHAT_ID: Optional[str] = None
    
    # 学习配置
    LEARNING_INTERVAL_HOURS: int = 24
    MIN_INTERACTIONS_FOR_LEARNING: int = 10
    
    # 定时推送配置
    DAILY_SUMMARY_HOUR: int = 9
    WEEKLY_SUMMARY_DAY: str = "monday"
    
    # JWT 配置
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


settings = Settings()