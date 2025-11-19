from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
import logging

from database import User, WatchHistory

logger = logging.getLogger(__name__)

class UserService:
    """Сервис для работы с пользователями"""
    
    @staticmethod
    def get_or_create_user(
        db: Session, 
        telegram_id: int, 
        username: str,
        first_name: Optional[str] = None,
        last_name: Optional[str] = None,
        language_code: str = "ru"
    ) -> User:
        """
        Получить или создать пользователя
        """
        try:
            user = db.query(User).filter(User.telegram_id == telegram_id).first()
            
            if user:
                # Обновляем информацию о пользователе
                user.username = username
                user.first_name = first_name
                user.last_name = last_name
                user.language_code = language_code
                user.last_active = datetime.utcnow()
                logger.info(f"Updated existing user: {username} (ID: {telegram_id})")
            else:
                # Создаем нового пользователя
                user = User(
                    telegram_id=telegram_id,
                    username=username,
                    first_name=first_name,
                    last_name=last_name,
                    language_code=language_code,
                    created_at=datetime.utcnow(),
                    last_active=datetime.utcnow()
                )
                db.add(user)
                logger.info(f"Created new user: {username} (ID: {telegram_id})")
            
            db.commit()
            db.refresh(user)
            return user
            
        except Exception as e:
            logger.error(f"Error in get_or_create_user: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def update_watch_history(
        db: Session,
        user_id: int,
        anime_id: str,
        anime_title: str,
        episode_number: int,
        episode_title: str,
        progress_seconds: int = 0,
        duration_seconds: int = 0,
        completed: bool = False
    ) -> WatchHistory:
        """
        Обновить историю просмотров пользователя
        """
        try:
            # Ищем существующую запись
            history = db.query(WatchHistory).filter(
                WatchHistory.user_id == user_id,
                WatchHistory.anime_id == anime_id,
                WatchHistory.episode_number == episode_number
            ).first()
            
            if history:
                # Обновляем существующую запись
                history.progress_seconds = progress_seconds
                history.duration_seconds = duration_seconds
                history.completed = completed
                history.watched_at = datetime.utcnow()
                logger.info(f"Updated watch history for user {user_id}, anime {anime_id}, episode {episode_number}")
            else:
                # Создаем новую запись
                history = WatchHistory(
                    user_id=user_id,
                    anime_id=anime_id,
                    anime_title=anime_title,
                    episode_number=episode_number,
                    episode_title=episode_title,
                    progress_seconds=progress_seconds,
                    duration_seconds=duration_seconds,
                    completed=completed,
                    watched_at=datetime.utcnow()
                )
                db.add(history)
                logger.info(f"Created new watch history for user {user_id}, anime {anime_id}, episode {episode_number}")
            
            db.commit()
            db.refresh(history)
            return history
            
        except Exception as e:
            logger.error(f"Error updating watch history: {e}")
            db.rollback()
            raise
    
    @staticmethod
    def get_user_stats(db: Session, user_id: int) -> dict:
        """
        Получить статистику пользователя
        """
        try:
            # Общее время просмотра
            total_watch_time = db.query(WatchHistory.progress_seconds)\
                .filter(WatchHistory.user_id == user_id)\
                .all()
            total_seconds = sum([item[0] for item in total_watch_time if item[0]])
            
            # Количество просмотренных серий
            watched_episodes = db.query(WatchHistory)\
                .filter(
                    WatchHistory.user_id == user_id,
                    WatchHistory.completed == True
                )\
                .count()
            
            # Количество уникальных аниме
            unique_anime = db.query(WatchHistory.anime_id)\
                .filter(WatchHistory.user_id == user_id)\
                .distinct()\
                .count()
            
            return {
                "total_watch_time_seconds": total_seconds,
                "total_watch_time_hours": round(total_seconds / 3600, 2),
                "watched_episodes": watched_episodes,
                "unique_anime": unique_anime
            }
            
        except Exception as e:
            logger.error(f"Error getting user stats for {user_id}: {e}")
            return {
                "total_watch_time_seconds": 0,
                "total_watch_time_hours": 0,
                "watched_episodes": 0,
                "unique_anime": 0
            }
    
    @staticmethod
    def get_recently_watched(db: Session, user_id: int, limit: int = 10) -> list:
        """
        Получить недавно просмотренные аниме
        """
        try:
            recent = db.query(WatchHistory)\
                .filter(WatchHistory.user_id == user_id)\
                .order_by(WatchHistory.watched_at.desc())\
                .limit(limit)\
                .all()
            
            return [
                {
                    "anime_id": item.anime_id,
                    "anime_title": item.anime_title,
                    "episode_number": item.episode_number,
                    "episode_title": item.episode_title,
                    "progress_seconds": item.progress_seconds,
                    "duration_seconds": item.duration_seconds,
                    "watched_at": item.watched_at,
                    "completed": item.completed
                }
                for item in recent
            ]
            
        except Exception as e:
            logger.error(f"Error getting recently watched for {user_id}: {e}")
            return []

# Глобальный экземпляр сервиса
user_service = UserService()