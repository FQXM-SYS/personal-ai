"""开发环境配置"""

from app.core.config import Settings


class DevelopmentSettings(Settings):
    """开发环境设置"""
    
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/personal_ai"
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # 日志配置
    LOG_LEVEL: str = "DEBUG"
    
    # CORS 配置
    ALLOWED_ORIGINS: list = ["*"]
    
    class Config:
        env_file = ".env"


development_settings = DevelopmentSettings()