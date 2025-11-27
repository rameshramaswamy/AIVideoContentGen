# app/core/config.py
from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache

class Settings(BaseSettings):
    PROJECT_NAME: str = "JewelAI Core"
    API_V1_STR: str = "/api/v1"
    
    # Database (PostgreSQL)
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "password"
    POSTGRES_DB: str = "jewel_ai_db"
    SQLALCHEMY_DATABASE_URI: Optional[str] = None

    # Async Worker (Redis)
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    CELERY_BROKER_URL: Optional[str] = None
    CELERY_RESULT_BACKEND: Optional[str] = None

    # Storage (AWS S3 / R2)
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_BUCKET_NAME: str = "jewel-ai-assets"
    AWS_REGION: str = "us-east-1"

    # Vector DB (Pinecone)
    PINECONE_API_KEY: str = ""
    PINECONE_ENV: str = ""

    # AI Provider Keys
    FAL_KEY: str = ""        # For Flux & LoRA Training
    KLING_KEY: str = ""      # For Video
    SYNCLABS_KEY: str = ""   # For Lip Sync
    
    # Model Endpoints (Configurable so we don't hardcode)
    FLUX_ENDPOINT: str = "fal-ai/flux-pro/v1.1"
    KLING_ENDPOINT: str = "https://api.klingai.com/v1/videos/image2video"
    
    class Config:
        case_sensitive = True
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if not self.SQLALCHEMY_DATABASE_URI:
            self.SQLALCHEMY_DATABASE_URI = f"postgresql://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}/{self.POSTGRES_DB}"
        if not self.CELERY_BROKER_URL:
            self.CELERY_BROKER_URL = f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"
            self.CELERY_RESULT_BACKEND = f"redis://{self.REDIS_HOST}:{self.REDIS_PORT}/0"

@lru_cache()
def get_settings():
    return Settings()