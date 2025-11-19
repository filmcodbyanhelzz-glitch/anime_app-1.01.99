from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class Episode(BaseModel):
    """Модель серии аниме"""
    number: int = Field(..., description="Номер серии")
    title: str = Field(..., description="Название серии")
    video_url: str = Field(..., description="URL видео")
    duration: int = Field(..., description="Длительность в секундах")
    description: Optional[str] = Field(None, description="Описание серии")

class Season(BaseModel):
    """Модель сезона аниме"""
    id: str = Field(..., description="ID сезона")
    number: int = Field(..., description="Номер сезона")
    title: str = Field(..., description="Название сезона")
    episodes_count: int = Field(..., description="Количество серий")
    episodes: List[Episode] = Field(..., description="Список серий")

class Anime(BaseModel):
    """Модель аниме"""
    id: str = Field(..., description="ID аниме")
    title: str = Field(..., description="Название аниме")
    poster: str = Field(..., description="URL постера")
    description: str = Field(..., description="Описание аниме")
    rating: float = Field(..., ge=0, le=10, description="Рейтинг")
    status: str = Field(..., description="Статус (Завершено, Онгоинг и т.д.)")
    genres: List[str] = Field(..., description="Список жанров")
    year: int = Field(..., description="Год выпуска")
    total_episodes: int = Field(..., description="Общее количество серий")
    seasons: List[Season] = Field(..., description="Список сезонов")

class AnimeResponse(Anime):
    """Модель ответа для одного аниме"""
    pass

class AnimeListResponse(BaseModel):
    """Модель ответа для списка аниме"""
    anime_list: List[Anime] = Field(..., description="Список аниме")
    pagination: Dict[str, Any] = Field(..., description="Информация о пагинации")

class SearchResponse(BaseModel):
    """Модель ответа для поиска"""
    results: List[Anime] = Field(..., description="Результаты поиска")
    query: str = Field(..., description="Поисковый запрос")
    pagination: Dict[str, Any] = Field(..., description="Информация о пагинации")

class EpisodeResponse(BaseModel):
    """Модель ответа для серии"""
    anime: Anime = Field(..., description="Информация об аниме")
    season: Season = Field(..., description="Информация о сезоне")
    episode: Episode = Field(..., description="Информация о серии")

class SeasonResponse(BaseModel):
    """Модель ответа для сезона"""
    anime_id: str = Field(..., description="ID аниме")
    anime_title: str = Field(..., description="Название аниме")
    season: Season = Field(..., description="Информация о сезоне")

class GenreResponse(BaseModel):
    """Модель ответа для жанров"""
    genres: List[str] = Field(..., description="Список жанров")
    total: int = Field(..., description="Общее количество жанров")