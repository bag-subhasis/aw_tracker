import os
from typing import List
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Aboard Works Tracker"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    ENVIRONMENT: str = "development"
    
    # Database Settings
    DATABASE_URL: str = "postgresql://postgres:postgres@db:5432/abordworks_tracker"
    DB_HOST: str = "db"
    DB_PORT: int = 5432
    DB_NAME: str = "abordworks_tracker"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres"
    
    # Redis Settings
    REDIS_URL: str = "redis://redis:6379/0"
    REDIS_HOST: str = "redis"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # Celery Settings
    CELERY_BROKER_URL: str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://redis:6379/0"
    
    # Security
    SECRET_KEY: str = "your-super-secret-key-change-this-in-production-min-32-chars-long"
    JWT_SECRET_KEY: str = "jwt-secret-key-change-this-in-production-also-32-chars-min"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # File Upload
    UPLOAD_FOLDER: str = "/app/uploads"
    MAX_FILE_SIZE: int = 10485760  # 10MB
    
    # CORS - Simple string that we'll parse
    CORS_ORIGINS_RAW: str = "http://localhost:3000,http://localhost:8080"
    
    @property
    def CORS_ORIGINS(self) -> List[str]:
        """Parse CORS origins from comma-separated string"""
        return [origin.strip() for origin in self.CORS_ORIGINS_RAW.split(",")]
    
    model_config = {
        "env_file": ".env",
        "case_sensitive": True,
        "env_prefix": "",
        "extra": "ignore"
    }

# Environment variable mapping
def get_cors_origins():
    cors_str = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:8080")
    return [origin.strip() for origin in cors_str.split(",")]

# Create settings instance
settings = Settings()

# Override CORS_ORIGINS_RAW from environment
settings.CORS_ORIGINS_RAW = os.getenv("CORS_ORIGINS", settings.CORS_ORIGINS_RAW)