import os
from typing import List
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class Settings(BaseSettings):
    """Конфигурация приложения AnimeAxis"""
    
    # Telegram Bot
    TELEGRAM_BOT_TOKEN: str = os.getenv("TELEGRAM_BOT_TOKEN", "your_telegram_bot_token_here")
    
    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./anime.db")
    
    # Redis
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379")
    CACHE_EXPIRE_SECONDS: int = int(os.getenv("CACHE_EXPIRE_SECONDS", 3600))
    
    # API
    API_RATE_LIMIT: int = int(os.getenv("API_RATE_LIMIT", 100))
    API_PREFIX: str = os.getenv("API_PREFIX", "/api")
    DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"
    
    # Frontend
    BASE_URL: str = os.getenv("BASE_URL", "https://your-animeaxis.netlify.app")
    
    # Security
    SECRET_KEY: str = os.getenv("SECRET_KEY", "your_secret_key_here")
    JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
    JWT_EXPIRE_MINUTES: int = int(os.getenv("JWT_EXPIRE_MINUTES", 30))
    
    # Content
    CONTENT_BASE_URL: str = os.getenv("CONTENT_BASE_URL", "https://your-content-cdn.com")
    
    # CORS
    ALLOWED_ORIGINS: List[str] = os.getenv(
        "ALLOWED_ORIGINS", 
        "https://your-animeaxis.netlify.app,https://web.telegram.org"
    ).split(",")
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Создание глобального экземпляра настроек
settings = Settings()

# Логирование загруженных настроек (без чувствительных данных)
if settings.DEBUG:
    print("Loaded settings:")
    print(f"  DEBUG: {settings.DEBUG}")
    print(f"  DATABASE_URL: {settings.DATABASE_URL}")
    print(f"  BASE_URL: {settings.BASE_URL}")
    print(f"  ALLOWED_ORIGINS: {settings.ALLOWED_ORIGINS}")