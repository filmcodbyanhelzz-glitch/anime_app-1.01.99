#!/usr/bin/env python3
"""
Скрипт для импорта данных аниме из JSON файлов
"""

import sys
import os
import json
import logging
from typing import Dict, List, Any

# Добавляем родительскую директорию в путь для импортов
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from database import SessionLocal, engine
from models.anime_models import AnimeCache
from config import settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class AnimeImporter:
    """Класс для импорта данных аниме"""
    
    def __init__(self):
        self.db = SessionLocal()
    
    def load_anime_data(self, file_path: str) -> Dict[str, Any]:
        """Загрузка данных аниме из JSON файла"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            logger.info(f"Loaded anime data from {file_path}")
            return data
        except Exception as e:
            logger.error(f"Error loading anime data from {file_path}: {e}")
            return {}
    
    def import_to_cache(self, anime_data: Dict[str, Any]):
        """Импорт данных в кэш базы данных"""
        try:
            anime_list = anime_data.get('anime_list', [])
            
            for anime in anime_list:
                anime_id = anime.get('id')
                if not anime_id:
                    logger.warning("Skipping anime without ID")
                    continue
                
                # Проверяем, существует ли уже запись
                existing = self.db.query(AnimeCache).filter(AnimeCache.anime_id == anime_id).first()
                
                if existing:
                    # Обновляем существующую запись
                    existing.data = json.dumps(anime, ensure_ascii=False)
                    logger.info(f"Updated anime cache: {anime_id}")
                else:
                    # Создаем новую запись
                    cache_entry = AnimeCache(
                        anime_id=anime_id,
                        data=json.dumps(anime, ensure_ascii=False)
                    )
                    self.db.add(cache_entry)
                    logger.info(f"Created anime cache: {anime_id}")
            
            self.db.commit()
            logger.info(f"Successfully imported {len(anime_list)} anime to cache")
            
        except Exception as e:
            self.db.rollback()
            logger.error(f"Error importing anime to cache: {e}")
            raise
    
    def validate_anime_data(self, anime_data: Dict[str, Any]) -> bool:
        """Валидация данных аниме"""
        try:
            anime_list = anime_data.get('anime_list', [])
            
            if not anime_list:
                logger.error("No anime data found")
                return False
            
            required_fields = ['id', 'title', 'poster', 'description', 'rating', 'status', 'genres', 'year']
            
            for i, anime in enumerate(anime_list):
                # Проверка обязательных полей
                for field in required_fields:
                    if field not in anime:
                        logger.error(f"Anime at index {i} missing required field: {field}")
                        return False
                
                # Проверка сезонов и эпизодов
                seasons = anime.get('seasons', [])
                if not seasons:
                    logger.warning(f"Anime {anime['id']} has no seasons")
                
                for season in seasons:
                    episodes = season.get('episodes', [])
                    if not episodes:
                        logger.warning(f"Season {season.get('id')} in anime {anime['id']} has no episodes")
            
            logger.info("Anime data validation passed")
            return True
            
        except Exception as e:
            logger.error(f"Error validating anime data: {e}")
            return False
    
    def get_import_statistics(self, anime_data: Dict[str, Any]) -> Dict[str, Any]:
        """Получение статистики импорта"""
        anime_list = anime_data.get('anime_list', [])
        
        total_anime = len(anime_list)
        total_seasons = sum(len(anime.get('seasons', [])) for anime in anime_list)
        total_episodes = sum(
            len(season.get('episodes', [])) 
            for anime in anime_list 
            for season in anime.get('seasons', [])
        )
        
        # Статистика по жанрам
        genres = {}
        for anime in anime_list:
            for genre in anime.get('genres', []):
                genres[genre] = genres.get(genre, 0) + 1
        
        # Статистика по годам
        years = {}
        for anime in anime_list:
            year = anime.get('year')
            years[year] = years.get(year, 0) + 1
        
        return {
            'total_anime': total_anime,
            'total_seasons': total_seasons,
            'total_episodes': total_episodes,
            'genres': genres,
            'years': years
        }
    
    def cleanup_old_data(self):
        """Очистка старых данных из кэша"""
        try:
            # Здесь можно добавить логику очистки устаревших данных
            # Например, удаление записей старше определенной даты
            logger.info("Cleanup functionality not implemented yet")
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")
    
    def close(self):
        """Закрытие соединения с базой данных"""
        self.db.close()

def main():
    """Основная функция скрипта"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AnimeAxis Anime Data Importer")
    parser.add_argument(
        'file_path',
        help='Path to the JSON file containing anime data'
    )
    parser.add_argument(
        '--validate-only',
        action='store_true',
        help='Only validate the data without importing'
    )
    parser.add_argument(
        '--stats',
        action='store_true',
        help='Show import statistics'
    )
    
    args = parser.parse_args()
    
    # Проверка существования файла
    if not os.path.exists(args.file_path):
        logger.error(f"File not found: {args.file_path}")
        sys.exit(1)
    
    importer = AnimeImporter()
    
    try:
        # Загрузка данных
        anime_data = importer.load_anime_data(args.file_path)
        if not anime_data:
            sys.exit(1)
        
        # Валидация
        if not importer.validate_anime_data(anime_data):
            logger.error("Data validation failed")
            sys.exit(1)
        
        # Показ статистики
        if args.stats:
            stats = importer.get_import_statistics(anime_data)
            logger.info("Import Statistics:")
            logger.info(f"  Total Anime: {stats['total_anime']}")
            logger.info(f"  Total Seasons: {stats['total_seasons']}")
            logger.info(f"  Total Episodes: {stats['total_episodes']}")
            logger.info("  Genres:")
            for genre, count in sorted(stats['genres'].items()):
                logger.info(f"    - {genre}: {count}")
            logger.info("  Years:")
            for year, count in sorted(stats['years'].items()):
                logger.info(f"    - {year}: {count}")
        
        # Импорт (если не только валидация)
        if not args.validate_only:
            importer.import_to_cache(anime_data)
            logger.info("Import completed successfully!")
        
    except Exception as e:
        logger.error(f"Import failed: {e}")
        sys.exit(1)
    finally:
        importer.close()

if __name__ == "__main__":
    main()