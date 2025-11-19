import re
from typing import Optional
import logging

logger = logging.getLogger(__name__)

def validate_username(username: str) -> bool:
    """
    Валидация имени пользователя
    """
    if not username or len(username) < 3 or len(username) > 50:
        return False
    
    # Разрешаем буквы, цифры, подчеркивания и точки
    pattern = r'^[a-zA-Z0-9_.]+$'
    return bool(re.match(pattern, username))

def validate_telegram_id(telegram_id: int) -> bool:
    """
    Валидация Telegram ID
    """
    return isinstance(telegram_id, int) and telegram_id > 0

def validate_anime_id(anime_id: str) -> bool:
    """
    Валидация ID аниме
    """
    if not anime_id or len(anime_id) < 1 or len(anime_id) > 100:
        return False
    
    # Разрешаем буквы, цифры, дефисы и подчеркивания
    pattern = r'^[a-zA-Z0-9_-]+$'
    return bool(re.match(pattern, anime_id))

def validate_episode_number(episode_number: int) -> bool:
    """
    Валидация номера серии
    """
    return isinstance(episode_number, int) and episode_number > 0

def validate_video_url(url: str) -> bool:
    """
    Валидация URL видео
    """
    if not url:
        return False
    
    # Простая проверка URL
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))

def validate_email(email: str) -> Optional[str]:
    """
    Валидация email адреса
    """
    if not email:
        return None
    
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if re.match(pattern, email):
        return email.lower()
    
    return None

def sanitize_string(text: str, max_length: int = 1000) -> str:
    """
    Санитизация строки
    """
    if not text:
        return ""
    
    # Удаляем потенциально опасные символы
    sanitized = re.sub(r'[<>]', '', text)
    
    # Обрезаем до максимальной длины
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length]
    
    return sanitized.strip()

def validate_pagination_params(page: int, limit: int) -> tuple:
    """
    Валидация параметров пагинации
    """
    page = max(1, page)
    limit = max(1, min(limit, 100))  # Ограничиваем максимум 100 элементов
    return page, limit

def validate_search_query(query: str) -> Optional[str]:
    """
    Валидация поискового запроса
    """
    if not query:
        return None
    
    query = query.strip()
    if len(query) < 2 or len(query) > 100:
        return None
    
    # Санитизируем запрос
    query = sanitize_string(query, 100)
    
    return query

def validate_rating(rating: float) -> bool:
    """
    Валидация рейтинга
    """
    return isinstance(rating, (int, float)) and 0 <= rating <= 10

def validate_year(year: int) -> bool:
    """
    Валидация года
    """
    current_year = 2024  # Можно динамически получить
    return isinstance(year, int) and 1900 <= year <= current_year + 5