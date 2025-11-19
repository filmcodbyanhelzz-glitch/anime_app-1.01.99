import time
import random
import string
from typing import Any, Dict, List
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

def generate_random_string(length: int = 10) -> str:
    """
    Генерация случайной строки
    """
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))

def format_duration(seconds: int) -> str:
    """
    Форматирование длительности в читаемый вид
    """
    if not seconds:
        return "0:00"
    
    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    
    if hours > 0:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    else:
        return f"{minutes}:{secs:02d}"

def parse_duration(duration_str: str) -> int:
    """
    Парсинг длительности из строки в секунды
    """
    try:
        parts = duration_str.split(':')
        if len(parts) == 3:  # HH:MM:SS
            hours, minutes, seconds = map(int, parts)
            return hours * 3600 + minutes * 60 + seconds
        elif len(parts) == 2:  # MM:SS
            minutes, seconds = map(int, parts)
            return minutes * 60 + seconds
        else:
            return 0
    except (ValueError, TypeError):
        return 0

def format_file_size(size_bytes: int) -> str:
    """
    Форматирование размера файла в читаемый вид
    """
    if size_bytes == 0:
        return "0 B"
    
    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1
    
    return f"{size_bytes:.2f} {size_names[i]}"

def get_time_ago(timestamp: datetime) -> str:
    """
    Получить строку "сколько времени назад"
    """
    now = datetime.utcnow()
    diff = now - timestamp
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} год назад" if years == 1 else f"{years} лет назад"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} месяц назад" if months == 1 else f"{months} месяцев назад"
    elif diff.days > 0:
        return f"{diff.days} день назад" if diff.days == 1 else f"{diff.days} дней назад"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} час назад" if hours == 1 else f"{hours} часов назад"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} минуту назад" if minutes == 1 else f"{minutes} минут назад"
    else:
        return "только что"

def chunk_list(lst: List[Any], chunk_size: int) -> List[List[Any]]:
    """
    Разделение списка на чанки
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]

def flatten_list(nested_list: List[List[Any]]) -> List[Any]:
    """
    Выравнивание вложенного списка
    """
    return [item for sublist in nested_list for item in sublist]

def safe_get(dictionary: Dict, keys: List[str], default: Any = None) -> Any:
    """
    Безопасное получение значения из словаря по цепочке ключей
    """
    try:
        current = dictionary
        for key in keys:
            current = current[key]
        return current
    except (KeyError, TypeError, IndexError):
        return default

def retry_on_exception(max_retries: int = 3, delay: float = 1.0):
    """
    Декоратор для повторения операции при исключении
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            for attempt in range(max_retries):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    if attempt == max_retries - 1:
                        raise e
                    logger.warning(f"Attempt {attempt + 1} failed: {e}. Retrying in {delay} seconds...")
                    time.sleep(delay)
            return None
        return wrapper
    return decorator

def format_anime_title(title: str, max_length: int = 50) -> str:
    """
    Форматирование названия аниме для отображения
    """
    if len(title) <= max_length:
        return title
    
    return title[:max_length - 3] + "..."

def calculate_watch_progress(progress_seconds: int, duration_seconds: int) -> float:
    """
    Расчет прогресса просмотра в процентах
    """
    if not duration_seconds or not progress_seconds:
        return 0.0
    
    progress = (progress_seconds / duration_seconds) * 100
    return min(progress, 100.0)

def is_anime_completed(progress_seconds: int, duration_seconds: int, threshold: float = 0.95) -> bool:
    """
    Проверка, завершено ли просмотр аниме
    """
    if not duration_seconds:
        return False
    
    progress_ratio = progress_seconds / duration_seconds
    return progress_ratio >= threshold