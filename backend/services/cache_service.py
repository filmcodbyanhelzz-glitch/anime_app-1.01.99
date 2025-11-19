import redis
import json
import logging
from typing import Optional, Any
from datetime import timedelta

from config import settings

logger = logging.getLogger(__name__)

class CacheService:
    """Сервис для работы с кэшем Redis"""
    
    def __init__(self):
        try:
            self.redis_client = redis.from_url(settings.REDIS_URL)
            logger.info("CacheService initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing CacheService: {e}")
            raise
    
    def get(self, key: str) -> Optional[Any]:
        """
        Получить значение из кэша
        """
        try:
            value = self.redis_client.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception as e:
            logger.error(f"Error getting key {key} from cache: {e}")
            return None
    
    def set(self, key: str, value: Any, expire_seconds: int = None) -> bool:
        """
        Установить значение в кэш
        """
        try:
            if expire_seconds is None:
                expire_seconds = settings.CACHE_EXPIRE_SECONDS
            
            serialized_value = json.dumps(value)
            self.redis_client.setex(key, expire_seconds, serialized_value)
            return True
        except Exception as e:
            logger.error(f"Error setting key {key} in cache: {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """
        Удалить значение из кэша
        """
        try:
            self.redis_client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Error deleting key {key} from cache: {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """
        Проверить существование ключа в кэше
        """
        try:
            return bool(self.redis_client.exists(key))
        except Exception as e:
            logger.error(f"Error checking key {key} in cache: {e}")
            return False
    
    def clear_pattern(self, pattern: str) -> int:
        """
        Очистить ключи по паттерну
        """
        try:
            keys = self.redis_client.keys(pattern)
            if keys:
                return self.redis_client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Error clearing pattern {pattern} from cache: {e}")
            return 0
    
    def get_ttl(self, key: str) -> Optional[int]:
        """
        Получить оставшееся время жизни ключа
        """
        try:
            return self.redis_client.ttl(key)
        except Exception as e:
            logger.error(f"Error getting TTL for key {key}: {e}")
            return None

# Глобальный экземпляр сервиса кэширования
cache_service = CacheService()