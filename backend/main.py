from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse, FileResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
import logging
import os
from datetime import datetime

from config import settings
from database import get_db, engine, Base
from handlers.telegram_handler import telegram_bot
from handlers.anime_handler import router as anime_router
from handlers.user_handler import router as user_router
from utils.error_handlers import setup_exception_handlers

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Создание приложения FastAPI
app = FastAPI(
    title="AnimeAxis API",
    description="Backend API для Telegram Mini App AnimeAxis",
    version="1.0.0",
    docs_url="/docs" if settings.DEBUG else None,
    redoc_url="/redoc" if settings.DEBUG else None
)

# Настройка CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Подключение обработчиков ошибок
setup_exception_handlers(app)

# Монтирование статических файлов
app.mount("/static", StaticFiles(directory="static"), name="static")

# Подключение роутеров
app.include_router(anime_router, prefix="/api/anime", tags=["anime"])
app.include_router(user_router, prefix="/api/users", tags=["users"])

# Инициализация базы данных
@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске"""
    try:
        # Создание таблиц
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Запуск Telegram бота (если токен указан)
        if settings.TELEGRAM_BOT_TOKEN and settings.TELEGRAM_BOT_TOKEN != "your_telegram_bot_token_here":
            await telegram_bot.set_webhook()
            logger.info("Telegram bot webhook set successfully")
        else:
            logger.warning("Telegram bot token not set, bot will not work")
            
    except Exception as e:
        logger.error(f"Error during startup: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Очистка при завершении"""
    logger.info("Shutting down AnimeAxis API")

# Базовые эндпоинты
@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "AnimeAxis API",
        "version": "1.0.0",
        "status": "running",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/health")
async def health_check():
    """Проверка здоровья приложения"""
    return {
        "status": "healthy",
        "database": "connected",
        "cache": "connected",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/status")
async def api_status():
    """Статус API"""
    return {
        "api_version": "1.0.0",
        "server_time": datetime.utcnow().isoformat(),
        "features": {
            "anime_catalog": True,
            "user_profiles": True,
            "watch_history": True,
            "search": True
        }
    }

# Эндпоинт для Telegram webhook
@app.post("/webhook")
async def telegram_webhook(request: Request):
    """Webhook для Telegram бота"""
    try:
        data = await request.json()
        await telegram_bot.process_update(data)
        return JSONResponse(content={"status": "ok"})
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

# Обслуживание статических файлов для фронтенда
@app.get("/{full_path:path}")
async def serve_frontend(full_path: str):
    """Обслуживание фронтенда (для SPA)"""
    frontend_path = os.path.join("static", "frontend", full_path)
    if os.path.exists(frontend_path):
        return FileResponse(frontend_path)
    
    # Если файл не найден, возвращаем index.html для SPA роутинга
    index_path = os.path.join("static", "frontend", "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    
    raise HTTPException(status_code=404, detail="File not found")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
        log_level="info"
    )