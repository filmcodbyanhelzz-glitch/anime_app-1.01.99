from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy.orm import Session
from typing import List, Optional
from datetime import datetime
import logging 

from backend.models.database import get_db, User, WatchHistory, Favorite
from services.user_service import UserService
from models.user_models import (
    UserResponse, UserCreate, WatchHistoryResponse, 
    WatchHistoryUpdate, FavoriteResponse
)

router = APIRouter()
logger = logging.getLogger(__name__)
user_service = UserService()

@router.post("/", response_model=UserResponse)
async def create_user(
    user_data: UserCreate,
    db: Session = Depends(get_db)
):
    """
    Создать нового пользователя или получить существующего
    """
    try:
        logger.info(f"Creating/getting user with telegram_id: {user_data.telegram_id}")
        
        user = user_service.get_or_create_user(
            db=db,
            telegram_id=user_data.telegram_id,
            username=user_data.username,
            first_name=user_data.first_name,
            last_name=user_data.last_name,
            language_code=user_data.language_code
        )
        
        return UserResponse(
            id=user.id,
            telegram_id=user.telegram_id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            language_code=user.language_code,
            theme_dark=user.theme_dark,
            created_at=user.created_at,
            last_active=user.last_active
        )
        
    except Exception as e:
        logger.error(f"Error creating user: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{telegram_id}", response_model=UserResponse)
async def get_user(telegram_id: int = Path(..., description="Telegram ID пользователя"),
    db: Session = Depends(get_db)
):
    """
    Получить информацию о пользователе по Telegram ID
    """
    try:
        logger.info(f"Fetching user with telegram_id: {telegram_id}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Обновляем время последней активности
        user.last_active = datetime.utcnow()
        db.commit()
        
        return UserResponse(
            id=user.id,
            telegram_id=user.telegram_id,
            username=user.username,
            first_name=user.first_name,
            last_name=user.last_name,
            language_code=user.language_code,
            theme_dark=user.theme_dark,
            created_at=user.created_at,
            last_active=user.last_active
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{telegram_id}/watch-history", response_model=List[WatchHistoryResponse])
async def get_watch_history(
    telegram_id: int = Path(..., description="Telegram ID пользователя"),
    limit: int = str(50, ge=1, le=100, description="Лимит записей"),
    db: Session = Depends(get_db)
):
    """
    Получить историю просмотров пользователя
    """
    try:
        logger.info(f"Fetching watch history for user: {telegram_id}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        history = db.query(WatchHistory)\
            .filter(WatchHistory.user_id == user.id)\
            .order_by(WatchHistory.watched_at.desc())\
            .limit(limit)\
            .all()
        
        return [
            WatchHistoryResponse(
                id=item.id,
                anime_id=item.anime_id,
                anime_title=item.anime_title,
                episode_number=item.episode_number,
                episode_title=item.episode_title,
                progress_seconds=item.progress_seconds,
                duration_seconds=item.duration_seconds,
                watched_at=item.watched_at,
                completed=item.completed
            )
            for item in history
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching watch history for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/{telegram_id}/watch-history")
async def update_watch_history(
    telegram_id: int = str(..., description="Telegram ID пользователя"),
    history_data: WatchHistoryUpdate = None,
    db: Session = Depends(get_db)
):
    """
    Обновить историю просмотров пользователя
    """
    try:
        logger.info(f"Updating watch history for user: {telegram_id}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not history_data:
            raise HTTPException(status_code=400, detail="History data required")
        
        # Обновляем или создаем запись в истории
        history = user_service.update_watch_history(
            db=db,
            user_id=user.id,
            anime_id=history_data.anime_id,
            anime_title=history_data.anime_title,
            episode_number=history_data.episode_number,
            episode_title=history_data.episode_title,
            progress_seconds=history_data.progress_seconds,
            duration_seconds=history_data.duration_seconds,
            completed=history_data.completed
        )
        
        return {
            "status": "success",
            "history_id": history.id,
            "message": "Watch history updated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating watch history for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{telegram_id}/favorites", response_model=List[FavoriteResponse])
async def get_favorites(
    telegram_id: int = str(..., description="Telegram ID пользователя"),
    db: Session = Depends(get_db)
):
    """
    Получить список избранных аниме пользователя
    """
    try:
        logger.info(f"Fetching favorites for user: {telegram_id}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        favorites = db.query(Favorite)\
            .filter(Favorite.user_id == user.id)\
            .order_by(Favorite.added_at.desc())\
            .all()
        
        return [
            FavoriteResponse(
                id=item.id,
                anime_id=item.anime_id,
                anime_title=item.anime_title,
                added_at=item.added_at
            )
            for item in favorites
        ]
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching favorites for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.post("/{telegram_id}/favorites/{anime_id}")
async def add_to_favorites(
    telegram_id: int = str(..., description="Telegram ID пользователя"),
    anime_id: str = str(..., description="ID аниме"),
    anime_title: str = str(..., description="Название аниме"),
    db: Session = Depends(get_db)
):
    """
    Добавить аниме в избранное
    """
    try:
        logger.info(f"Adding anime {anime_id} to favorites for user: {telegram_id}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Проверяем, нет ли уже этого аниме в избранном
        existing_favorite = db.query(Favorite)\
            .filter(
                Favorite.user_id == user.id,
                Favorite.anime_id == anime_id
            )\
            .first()
        
        if existing_favorite:
            raise HTTPException(status_code=400, detail="Anime already in favorites")
        
        # Добавляем в избранное
        favorite = Favorite(
            user_id=user.id,
            anime_id=anime_id,
            anime_title=anime_title,
            added_at=datetime.utcnow()
        )
        
        db.add(favorite)
        db.commit()
        db.refresh(favorite)
        
        return {
            "status": "success",
            "favorite_id": favorite.id,
            "message": "Anime added to favorites successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error adding favorite for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.delete("/{telegram_id}/favorites/{anime_id}")
async def remove_from_favorites(
    telegram_id: int = str(..., description="Telegram ID пользователя"),
    anime_id: str = str(..., description="ID аниме"),
    db: Session = Depends(get_db)
):
    """
    Удалить аниме из избранного
    """
    try:
        logger.info(f"Removing anime {anime_id} from favorites for user: {telegram_id}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        # Находим запись в избранном
        favorite = db.query(Favorite)\
            .filter(
                Favorite.user_id == user.id,
                Favorite.anime_id == anime_id
            )\
            .first()
        
        if not favorite:
            raise HTTPException(status_code=404, detail="Favorite not found")
        
        # Удаляем из избранного
        db.delete(favorite)
        db.commit()
        
        return {
            "status": "success",
            "message": "Anime removed from favorites successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error removing favorite for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.put("/{telegram_id}/theme")
async def update_theme(
    telegram_id: int = str(..., description="Telegram ID пользователя"),
    theme_dark: bool = str(..., description="Темная тема (true/false)"),
    db: Session = Depends(get_db)
):
    """
    Обновить настройку темы пользователя
    """
    try:
        logger.info(f"Updating theme for user {telegram_id} to dark: {theme_dark}")
        
        user = db.query(User).filter(User.telegram_id == telegram_id).first()
        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        user.theme_dark = theme_dark
        db.commit()
        
        return {
            "status": "success",
            "theme_dark": theme_dark,
            "message": "Theme updated successfully"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating theme for user {telegram_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")