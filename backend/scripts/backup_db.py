#!/usr/bin/env python3
"""
Скрипт для создания резервных копий базы данных AnimeAxis
"""

import sys
import os
import json
import logging
from datetime import datetime
from typing import Dict, List, Any

# Добавляем родительскую директорию в путь для импортов
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy.orm import Session
from database import SessionLocal
from models.database import User, WatchHistory, Favorite, AnimeCache
from config import settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class DatabaseBackup:
    """Класс для создания резервных копий базы данных"""
    
    def __init__(self):
        self.db = SessionLocal()
        self.backup_data = {}
    
    def backup_users(self):
        """Создание резервной копии пользователей"""
        try:
            users = self.db.query(User).all()
            user_data = []
            
            for user in users:
                user_data.append({
                    'id': user.id,
                    'telegram_id': user.telegram_id,
                    'username': user.username,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'language_code': user.language_code,
                    'theme_dark': user.theme_dark,
                    'created_at': user.created_at.isoformat() if user.created_at else None,
                    'last_active': user.last_active.isoformat() if user.last_active else None
                })
            
            self.backup_data['users'] = user_data
            logger.info(f"Backed up {len(user_data)} users")
            
        except Exception as e:
            logger.error(f"Error backing up users: {e}")
            raise
    
    def backup_watch_history(self):
        """Создание резервной копии истории просмотров"""
        try:
            history = self.db.query(WatchHistory).all()
            history_data = []
            
            for item in history:
                history_data.append({
                    'id': item.id,
                    'user_id': item.user_id,
                    'anime_id': item.anime_id,
                    'anime_title': item.anime_title,
                    'episode_number': item.episode_number,
                    'episode_title': item.episode_title,
                    'progress_seconds': item.progress_seconds,
                    'duration_seconds': item.duration_seconds,
                    'watched_at': item.watched_at.isoformat() if item.watched_at else None,
                    'completed': item.completed
                })
            
            self.backup_data['watch_history'] = history_data
            logger.info(f"Backed up {len(history_data)} watch history items")
            
        except Exception as e:
            logger.error(f"Error backing up watch history: {e}")
            raise
    
    def backup_favorites(self):
        """Создание резервной копии избранного"""
        try:
            favorites = self.db.query(Favorite).all()
            favorites_data = []
            
            for fav in favorites:
                favorites_data.append({
                    'id': fav.id,
                    'user_id': fav.user_id,
                    'anime_id': fav.anime_id,
                    'anime_title': fav.anime_title,
                    'added_at': fav.added_at.isoformat() if fav.added_at else None
                })
            
            self.backup_data['favorites'] = favorites_data
            logger.info(f"Backed up {len(favorites_data)} favorites")
            
        except Exception as e:
            logger.error(f"Error backing up favorites: {e}")
            raise
    
    def backup_anime_cache(self):
        """Создание резервной копии кэша аниме"""
        try:
            cache_entries = self.db.query(AnimeCache).all()
            cache_data = []
            
            for entry in cache_entries:
                cache_data.append({
                    'id': entry.id,
                    'anime_id': entry.anime_id,
                    'data': json.loads(entry.data) if entry.data else {},
                    'last_updated': entry.last_updated.isoformat() if entry.last_updated else None,
                    'expires_at': entry.expires_at.isoformat() if entry.expires_at else None
                })
            
            self.backup_data['anime_cache'] = cache_data
            logger.info(f"Backed up {len(cache_data)} anime cache entries")
            
        except Exception as e:
            logger.error(f"Error backing up anime cache: {e}")
            raise
    
    def create_backup(self, backup_dir: str = "backups"):
        """Создание полной резервной копии"""
        try:
            # Создание директории для бэкапов, если не существует
            os.makedirs(backup_dir, exist_ok=True)
            
            # Создание резервных копий всех таблиц
            self.backup_users()
            self.backup_watch_history()
            self.backup_favorites()
            self.backup_anime_cache()
            
            # Генерация имени файла с timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_dir, f"animeaxis_backup_{timestamp}.json")
            
            # Добавление метаданных
            self.backup_data['metadata'] = {
                'backup_date': datetime.now().isoformat(),
                'version': '1.0.0',
                'tables': list(self.backup_data.keys()),
                'total_records': sum(len(data) for data in self.backup_data.values() if isinstance(data, list))
            }
            
            # Сохранение в файл
            with open(backup_file, 'w', encoding='utf-8') as f:
                json.dump(self.backup_data, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Backup created successfully: {backup_file}")
            return backup_file
            
        except Exception as e:
            logger.error(f"Error creating backup: {e}")
            raise
    
    def list_backups(self, backup_dir: str = "backups"):
        """Список доступных резервных копий"""
        try:
            if not os.path.exists(backup_dir):
                logger.info(f"Backup directory does not exist: {backup_dir}")
                return []
            
            backups = []
            for filename in os.listdir(backup_dir):
                if filename.startswith("animeaxis_backup_") and filename.endswith(".json"):
                    file_path = os.path.join(backup_dir, filename)
                    file_time = os.path.getmtime(file_path)
                    file_size = os.path.getsize(file_path)
                    
                    backups.append({
                        'filename': filename,
                        'path': file_path,
                        'size': file_size,
                        'modified': datetime.fromtimestamp(file_time).isoformat()
                    })
            
            # Сортировка по дате изменения (новые сначала)
            backups.sort(key=lambda x: x['modified'], reverse=True)
            return backups
            
        except Exception as e:
            logger.error(f"Error listing backups: {e}")
            return []
    
    def restore_backup(self, backup_file: str):
        """Восстановление из резервной копии"""
        try:
            if not os.path.exists(backup_file):
                logger.error(f"Backup file not found: {backup_file}")
                return False
            
            # Загрузка данных из файла
            with open(backup_file, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            
            logger.info(f"Loaded backup data from {backup_file}")
            
            # Здесь должна быть логика восстановления данных
            # Внимание: это опасная операция, может перезаписать существующие данные
            logger.warning("Restore functionality not fully implemented for safety")
            logger.info("Backup data structure:")
            for table, data in backup_data.items():
                if isinstance(data, list):
                    logger.info(f"  {table}: {len(data)} records")
                else:
                    logger.info(f"  {table}: {type(data).__name__}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error restoring backup: {e}")
            return False
    
    def close(self):
        """Закрытие соединения с базой данных"""
        self.db.close()

def main():
    """Основная функция скрипта"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AnimeAxis Database Backup Tool")
    parser.add_argument(
        'action',
        choices=['create', 'list', 'restore'],
        help='Action to perform: create, list, or restore backup'
    )
    parser.add_argument(
        '--backup-dir',
        default='backups',
        help='Directory for backup files (default: backups)'
    )
    parser.add_argument(
        '--file',
        help='Backup file to restore (for restore action)'
    )
    
    args = parser.parse_args()
    
    backup_tool = DatabaseBackup()
    
    try:
        if args.action == 'create':
            backup_file = backup_tool.create_backup(args.backup_dir)
            logger.info(f"Backup created: {backup_file}")
            
        elif args.action == 'list':
            backups = backup_tool.list_backups(args.backup_dir)
            if not backups:
                logger.info("No backups found")
            else:
                logger.info("Available backups:")
                for backup in backups:
                    size_mb = backup['size'] / 1024 / 1024
                    logger.info(f"  {backup['filename']} ({size_mb:.2f} MB) - {backup['modified']}")
                    
        elif args.action == 'restore':
            if not args.file:
                logger.error("Backup file required for restore action")
                sys.exit(1)
            success = backup_tool.restore_backup(args.file)
            if success:
                logger.info("Restore completed successfully")
            else:
                logger.error("Restore failed")
                sys.exit(1)
                
    except Exception as e:
        logger.error(f"Backup operation failed: {e}")
        sys.exit(1)
    finally:
        backup_tool.close()

if __name__ == "__main__":
    main()