"""
Configuration settings for the backend application
"""

from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    # API Settings
    API_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api"
    DEBUG: bool = True
    
    # CORS Settings
    FRONTEND_URL: str = "http://localhost:3000"
    
    # Email Processing Settings
    MAX_EMAILS_TO_PROCESS: int = 50
    EMAIL_CACHE_TTL: int = 3600  # 1 hour
    
    class Config:
        env_file = ".env"

@lru_cache()
def get_settings():
    return Settings()
