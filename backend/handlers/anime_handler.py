from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session
from typing import List, Optional
import logging
import json

from database import get_db
from services.anime_service import anime_service
from models.anime_models import AnimeResponse, AnimeListResponse, SearchResponse

router = APIRouter()
logger = logging.getLogger(__name__)

@router.get("/", response_model=AnimeListResponse)
async def get_all_anime(
    page: int = Query(1, ge=1, description="Номер страницы"),
    limit: int = Query(20, ge=1, le=100, description="Количество элементов на странице"),
    db: Session = Depends(get_db)
):
    """
    Получить список всех аниме с пагинацией
    """
    try:
        logger.info(f"Fetching anime list - page {page}, limit {limit}")
        
        anime_list = await anime_service.get_all_anime()
        
        # Пагинация
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        paginated_anime = anime_list[start_idx:end_idx]
        
        total = len(anime_list)
        total_pages = (total + limit - 1) // limit
        
        return AnimeListResponse(
            anime_list=paginated_anime,
            pagination={
                "page": page,
                "limit": limit,
                "total": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        )
        
    except Exception as e:
        logger.error(f"Error fetching anime list: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/search", response_model=SearchResponse)
async def search_anime(
    q: str = Query(..., min_length=1, description="Поисковый запрос"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    limit: int = Query(20, ge=1, le=100, description="Количество элементов на странице"),
    db: Session = Depends(get_db)
):
    """
    Поиск аниме по названию и описанию
    """
    try:
        logger.info(f"Searching anime with query: '{q}'")
        
        if len(q) < 2:
            raise HTTPException(status_code=400, detail="Search query too short")
        
        results = await anime_service.search_anime(q)
        
        # Пагинация результатов поиска
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        paginated_results = results[start_idx:end_idx]
        
        total = len(results)
        total_pages = (total + limit - 1) // limit
        
        return SearchResponse(
            results=paginated_results,
            query=q,
            pagination={
                "page": page,
                "limit": limit,
                "total": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error searching anime: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{anime_id}", response_model=AnimeResponse)
async def get_anime(
    anime_id: str = Path(..., description="ID аниме"),
    db: Session = Depends(get_db)
):
    """
    Получить подробную информацию об аниме по ID
    """
    try:
        logger.info(f"Fetching anime with ID: {anime_id}")
        
        anime = await anime_service.get_anime_by_id(anime_id)
        if not anime:
            raise HTTPException(status_code=404, detail="Anime not found")
        
        return AnimeResponse(**anime)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching anime {anime_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{anime_id}/episode/{episode_number}")
async def get_episode(
    anime_id: str = Path(..., description="ID аниме"),
    episode_number: int = Path(..., ge=1, description="Номер серии"),
    db: Session = Depends(get_db)
):
    """
    Получить информацию о конкретной серии аниме
    """
    try:
        logger.info(f"Fetching episode {episode_number} of anime {anime_id}")
        
        episode_info = await anime_service.get_episode(anime_id, episode_number)
        if not episode_info:
            raise HTTPException(status_code=404, detail="Episode not found")
        
        return episode_info
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching episode {episode_number} of {anime_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{anime_id}/seasons")
async def get_anime_seasons(
    anime_id: str = Path(..., description="ID аниме"),
    db: Session = Depends(get_db)
):
    """
    Получить список сезонов аниме
    """
    try:
        logger.info(f"Fetching seasons for anime {anime_id}")
        
        anime = await anime_service.get_anime_by_id(anime_id)
        if not anime:
            raise HTTPException(status_code=404, detail="Anime not found")
        
        seasons = anime.get("seasons", [])
        
        return {
            "anime_id": anime_id,
            "anime_title": anime.get("title"),
            "seasons": seasons
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching seasons for {anime_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/{anime_id}/season/{season_number}/episodes")
async def get_season_episodes(
    anime_id: str = Path(..., description="ID аниме"),
    season_number: int = Path(..., ge=1, description="Номер сезона"),
    db: Session = Depends(get_db)
):
    """
    Получить список серий конкретного сезона
    """
    try:
        logger.info(f"Fetching episodes for season {season_number} of anime {anime_id}")
        
        anime = await anime_service.get_anime_by_id(anime_id)
        if not anime:
            raise HTTPException(status_code=404, detail="Anime not found")
        
        season = next((s for s in anime.get("seasons", []) if s.get("number") == season_number), None)
        if not season:
            raise HTTPException(status_code=404, detail="Season not found")
        
        return {
            "anime_id": anime_id,
            "anime_title": anime.get("title"),
            "season": season,
            "episodes": season.get("episodes", [])
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching episodes for season {season_number} of {anime_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/genres/list")
async def get_genres():
    """
    Получить список всех доступных жанров
    """
    try:
        logger.info("Fetching available genres")
        
        anime_list = await anime_service.get_all_anime()
        
        # Собираем все уникальные жанры
        genres = set()
        for anime in anime_list:
            for genre in anime.get("genres", []):
                genres.add(genre)
        
        return {
            "genres": sorted(list(genres)),
            "total": len(genres)
        }
        
    except Exception as e:
        logger.error(f"Error fetching genres: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")

@router.get("/genres/{genre_name}")
async def get_anime_by_genre(
    genre_name: str = Path(..., description="Название жанра"),
    page: int = Query(1, ge=1, description="Номер страницы"),
    limit: int = Query(20, ge=1, le=100, description="Количество элементов на странице"),
    db: Session = Depends(get_db)
):
    """
    Получить аниме по жанру
    """
    try:
        logger.info(f"Fetching anime by genre: {genre_name}")
        
        anime_list = await anime_service.get_all_anime()
        
        # Фильтрация по жанру
        filtered_anime = [
            anime for anime in anime_list 
            if genre_name.lower() in [g.lower() for g in anime.get("genres", [])]
        ]
        
        # Пагинация
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        paginated_anime = filtered_anime[start_idx:end_idx]
        
        total = len(filtered_anime)
        total_pages = (total + limit - 1) // limit
        
        return {
            "genre": genre_name,
            "anime_list": paginated_anime,
            "pagination": {
                "page": page,
                "limit": limit,
                "total": total,
                "total_pages": total_pages,
                "has_next": page < total_pages,
                "has_prev": page > 1
            }
        }
        
    except Exception as e:
        logger.error(f"Error fetching anime by genre {genre_name}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")