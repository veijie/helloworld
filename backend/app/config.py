from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""

    # API配置
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_V1_PREFIX: str = "/api/v1"
    PROJECT_NAME: str = "BI Framework"

    # 安全配置
    SECRET_KEY: str = "dev-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    # 数据库配置
    DATABASE_URL: str = "sqlite:///./bi_framework.db"

    # Anthropic API配置（可选）
    ANTHROPIC_API_KEY: str = ""

    # 异常检测阈值
    ANOMALY_Z_SCORE_THRESHOLD: float = 2.5
    ANOMALY_MIN_DATA_POINTS: int = 5

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    return Settings()
