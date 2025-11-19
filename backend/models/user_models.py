from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    """Модель для создания пользователя"""
    telegram_id: int = Field(..., description="Telegram ID пользователя")
    username: str = Field(..., description="Имя пользователя")
    first_name: Optional[str] = Field(None, description="Имя")
    last_name: Optional[str] = Field(None, description="Фамилия")
    language_code: Optional[str] = Field("ru", description="Код языка")

class UserResponse(BaseModel):
    """Модель ответа для пользователя"""
    id: int = Field(..., description="ID пользователя")
    telegram_id: int = Field(..., description="Telegram ID пользователя")
    username: str = Field(..., description="Имя пользователя")
    first_name: Optional[str] = Field(None, description="Имя")
    last_name: Optional[str] = Field(None, description="Фамилия")
    language_code: Optional[str] = Field("ru", description="Код языка")
    theme_dark: bool = Field(True, description="Темная тема")
    created_at: datetime = Field(..., description="Дата создания")
    last_active: datetime = Field(..., description="Последняя активность")

class WatchHistoryUpdate(BaseModel):
    """Модель для обновления истории просмотров"""
    anime_id: str = Field(..., description="ID аниме")
    anime_title: str = Field(..., description="Название аниме")
    episode_number: int = Field(..., description="Номер серии")
    episode_title: str = Field(..., description="Название серии")
    progress_seconds: int = Field(0, description="Прогресс в секундах")
    duration_seconds: int = Field(0, description="Длительность в секундах")
    completed: bool = Field(False, description="Просмотрено полностью")

class WatchHistoryResponse(BaseModel):
    """Модель ответа для истории просмотров"""
    id: int = Field(..., description="ID записи")
    anime_id: str = Field(..., description="ID аниме")
    anime_title: str = Field(..., description="Название аниме")
    episode_number: int = Field(..., description="Номер серии")
    episode_title: str = Field(..., description="Название серии")
    progress_seconds: int = Field(0, description="Прогресс в секундах")
    duration_seconds: int = Field(0, description="Длительность в секундах")
    watched_at: datetime = Field(..., description="Время просмотра")
    completed: bool = Field(False, description="Просмотрено полностью")

class FavoriteResponse(BaseModel):
    """Модель ответа для избранного"""
    id: int = Field(..., description="ID записи")
    anime_id: str = Field(..., description="ID аниме")
    anime_title: str = Field(..., description="Название аниме")
    added_at: datetime = Field(..., description="Время добавления")