from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException
import logging
import traceback

logger = logging.getLogger(__name__)

class AnimeAxisException(Exception):
    """Базовое исключение для AnimeAxis"""
    def __init__(self, message: str, code: str = "INTERNAL_ERROR", status_code: int = 500):
        self.message = message
        self.code = code
        self.status_code = status_code
        super().__init__(self.message)

class AnimeNotFoundException(AnimeAxisException):
    """Исключение: аниме не найдено"""
    def __init__(self, anime_id: str):
        super().__init__(
            message=f"Anime with ID '{anime_id}' not found",
            code="ANIME_NOT_FOUND",
            status_code=404
        )

class UserNotFoundException(AnimeAxisException):
    """Исключение: пользователь не найден"""
    def __init__(self, telegram_id: int):
        super().__init__(
            message=f"User with Telegram ID '{telegram_id}' not found",
            code="USER_NOT_FOUND",
            status_code=404
        )

class EpisodeNotFoundException(AnimeAxisException):
    """Исключение: серия не найдена"""
    def __init__(self, anime_id: str, episode_number: int):
        super().__init__(
            message=f"Episode {episode_number} not found in anime '{anime_id}'",
            code="EPISODE_NOT_FOUND",
            status_code=404
        )

class InvalidSearchQueryException(AnimeAxisException):
    """Исключение: неверный поисковый запрос"""
    def __init__(self, query: str):
        super().__init__(
            message=f"Invalid search query: '{query}'",
            code="INVALID_SEARCH_QUERY",
            status_code=400
        )

class RateLimitException(AnimeAxisException):
    """Исключение: превышен лимит запросов"""
    def __init__(self):
        super().__init__(
            message="Rate limit exceeded",
            code="RATE_LIMIT_EXCEEDED",
            status_code=429
        )

async def animeaxis_exception_handler(request: Request, exc: AnimeAxisException):
    """
    Обработчик кастомных исключений AnimeAxis
    """
    logger.error(f"AnimeAxisException: {exc.code} - {exc.message}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": None
            }
        }
    )

async def http_exception_handler(request: Request, exc: HTTPException):
    """
    Обработчик HTTP исключений
    """
    logger.warning(f"HTTPException: {exc.status_code} - {exc.detail}")
    
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": exc.detail,
                "details": None
            }
        }
    )

async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """
    Обработчик ошибок валидации
    """
    logger.warning(f"Validation error: {exc.errors()}")
    
    errors = []
    for error in exc.errors():
        errors.append({
            "field": " -> ".join(str(loc) for loc in error["loc"]),
            "message": error["msg"],
            "type": error["type"]
        })
    
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid request data",
                "details": errors
            }
        }
    )

async def general_exception_handler(request: Request, exc: Exception):
    """
    Обработчик общих исключений
    """
    # Логируем полный traceback
    logger.error(f"Unhandled exception: {str(exc)}")
    logger.error(traceback.format_exc())
    
    # В продакшене не показываем детали исключения
    error_message = "Internal server error"
    if hasattr(exc, "__class__"):
        error_message = f"Internal server error: {exc.__class__.__name__}"
    
    return JSONResponse(
        status_code=500,
        content={
            "error": {
                "code": "INTERNAL_SERVER_ERROR",
                "message": error_message,
                "details": None
            }
        }
    )

def setup_exception_handlers(app: FastAPI):
    """
    Настройка обработчиков исключений для приложения
    """
    # Кастомные исключения
    app.add_exception_handler(AnimeAxisException, animeaxis_exception_handler)
    app.add_exception_handler(AnimeNotFoundException, animeaxis_exception_handler)
    app.add_exception_handler(UserNotFoundException, animeaxis_exception_handler)
    app.add_exception_handler(EpisodeNotFoundException, animeaxis_exception_handler)
    app.add_exception_handler(InvalidSearchQueryException, animeaxis_exception_handler)
    app.add_exception_handler(RateLimitException, animeaxis_exception_handler)
    
    # Стандартные исключения FastAPI
    app.add_exception_handler(HTTPException, http_exception_handler)
    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
    
    # Общие исключения
    app.add_exception_handler(Exception, general_exception_handler)
    
    logger.info("Exception handlers setup completed")