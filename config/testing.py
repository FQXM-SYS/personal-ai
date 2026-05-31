"""测试环境配置"""

from app.core.config import Settings


class TestingSettings(Settings):
    """测试环境设置"""
    
    DEBUG: bool = True
    
    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/test_personal_ai"
    
    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/1"
    
    # 日志配置
    LOG_LEVEL: str = "DEBUG"
    
    # 测试配置
    TESTING: bool = True
    
    class Config:
        env_file = ".env.test"


testing_settings = TestingSettings()