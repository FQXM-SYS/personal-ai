"""生产环境配置"""

from app.core.config import Settings


class ProductionSettings(Settings):
    """生产环境设置"""
    
    DEBUG: bool = False
    
    # 安全配置
    SECRET_KEY: str = "change-this-to-a-very-secure-random-key"
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://user:password@db:5432/personal_ai"
    
    # Redis 配置
    REDIS_URL: str = "redis://redis:6379/0"
    
    # 日志配置
    LOG_LEVEL: str = "WARNING"
    
    # CORS 配置
    ALLOWED_ORIGINS: list = ["https://yourdomain.com"]
    
    class Config:
        env_file = ".env.production"


production_settings = ProductionSettings()