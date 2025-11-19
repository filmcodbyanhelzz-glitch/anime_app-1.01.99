import json
import aiofiles
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
import redis
import logging
from datetime import datetime, timedelta

from config import settings
from database import AnimeCache

logger = logging.getLogger(__name__)

class AnimeService:
    """Сервис для работы с данными аниме"""
    
    def __init__(self):
        try:
            self.redis_client = redis.from_url(settings.REDIS_URL)
            self.anime_data = None
            logger.info("AnimeService initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing AnimeService: {e}")
            raise
    
    async def load_anime_data(self) -> Dict:
        """Загрузка данных об аниме из JSON файла"""
        cache_key = "anime_data"
        
        try:
            # Пробуем получить из Redis кэша
            cached_data = self.redis_client.get(cache_key)
            if cached_data:
                logger.info("Loaded anime data from Redis cache")
                return json.loads(cached_data)
            
            # Пробуем получить из базы данных
            # (здесь должна быть логика получения из БД, если нужно)
            
            # Загружаем из файла
            async with aiofiles.open('../content/anime_list.json', 'r', encoding='utf-8') as f:
                content = await f.read()
                self.anime_data = json.loads(content)
                
                # Кэшируем в Redis на 1 час
                self.redis_client.setex(
                    cache_key, 
                    settings.CACHE_EXPIRE_SECONDS, 
                    json.dumps(self.anime_data)
                )
                
                logger.info("Loaded anime data from file and cached in Redis")
                return self.anime_data
                
        except FileNotFoundError:
            logger.error("Anime data file not found")
            return {}
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing anime data JSON: {e}")
            return {}
        except Exception as e:
            logger.error(f"Error loading anime data: {e}")
            return {}
    
    async def get_all_anime(self) -> List[Dict]:
        """Получить все аниме"""
        try:
            data = await self.load_anime_data()
            return data.get("anime_list", [])
        except Exception as e:
            logger.error(f"Error getting all anime: {e}")
            return []
    
    async def search_anime(self, query: str) -> List[Dict]:
        """Поиск аниме по названию и описанию"""
        try:
            anime_list = await self.get_all_anime()
            query = query.lower().strip()
            
            if not query:
                return anime_list
            
            results = []
            for anime in anime_list:
                # Поиск по названию
                if query in anime.get("title", "").lower():
                    results.append(anime)
                    continue
                
                # Поиск по описанию
                if query in anime.get("description", "").lower():
                    results.append(anime)
                    continue
                
                # Поиск по жанрам
                genres = [g.lower() for g in anime.get("genres", [])]
                if any(query in genre for genre in genres):
                    results.append(anime)
                    continue
            
            logger.info(f"Search for '{query}' found {len(results)} results")
            return results
            
        except Exception as e:
            logger.error(f"Error searching anime: {e}")
            return []
    
    async def get_anime_by_id(self, anime_id: str) -> Optional[Dict]:
        """Получить аниме по ID"""
        try:
            anime_list = await self.get_all_anime()
            
            for anime in anime_list:
                if anime.get("id") == anime_id:
                    return anime
            
            logger.warning(f"Anime with ID '{anime_id}' not found")
            return None
            
        except Exception as e:
            logger.error(f"Error getting anime by ID {anime_id}: {e}")
            return None
    
    async def get_episode(self, anime_id: str, episode_number: int) -> Optional[Dict]:
        """Получить информацию о конкретной серии"""
        try:
            anime = await self.get_anime_by_id(anime_id)
            if not anime:
                return None
            
            for season in anime.get("seasons", []):
                for episode in season.get("episodes", []):
                    if episode.get("number") == episode_number:
                        return {
                            "anime": anime,
                            "season": season,
                            "episode": episode
                        }
            
            logger.warning(f"Episode {episode_number} not found in anime {anime_id}")
            return None
            
        except Exception as e:
            logger.error(f"Error getting episode {episode_number} of {anime_id}: {e}")
            return None
    
    async def get_recommendations(self, anime_id: str, limit: int = 10) -> List[Dict]:
        """Получить рекомендации на основе аниме"""
        try:
            target_anime = await self.get_anime_by_id(anime_id)
            if not target_anime:
                return []
            
            target_genres = set(target_anime.get("genres", []))
            all_anime = await self.get_all_anime()
            
            recommendations = []
            for anime in all_anime:
                if anime["id"] == anime_id:
                    continue
                
                # Вычисляем схожесть по жанрам
                anime_genres = set(anime.get("genres", []))
                common_genres = target_genres.intersection(anime_genres)
                similarity = len(common_genres) / len(target_genres) if target_genres else 0
                
                if similarity > 0.3:  # Минимальная схожесть 30%
                    recommendations.append({
                        "anime": anime,
                        "similarity": similarity,
                        "common_genres": list(common_genres)
                    })
            
            # Сортируем по схожести и берем топ
            recommendations.sort(key=lambda x: x["similarity"], reverse=True)
            return recommendations[:limit]
            
        except Exception as e:
            logger.error(f"Error getting recommendations for {anime_id}: {e}")
            return []

# Глобальный экземпляр сервиса
anime_service = AnimeService()