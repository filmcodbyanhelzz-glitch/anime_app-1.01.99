#!/usr/bin/env python3
"""
Скрипт для инициализации базы данных AnimeAxis
"""

import sys
import os
import logging
from sqlalchemy import create_engine

# Добавляем родительскую директорию в путь для импортов
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import Base, engine
from config import settings

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def init_database():
    """Инициализация базы данных - создание всех таблиц"""
    try:
        logger.info("Starting database initialization...")
        logger.info(f"Database URL: {settings.DATABASE_URL}")
        
        # Создание всех таблиц
        Base.metadata.create_all(bind=engine)
        
        logger.info("Database tables created successfully!")
        logger.info("Created tables:")
        for table in Base.metadata.tables:
            logger.info(f"  - {table}")
            
    except Exception as e:
        logger.error(f"Error initializing database: {e}")
        sys.exit(1)

def drop_database():
    """Удаление всех таблиц из базы данных (очистка)"""
    try:
        logger.warning("Dropping all database tables...")
        
        confirmation = input("Are you sure you want to drop all tables? (yes/no): ")
        if confirmation.lower() != 'yes':
            logger.info("Operation cancelled")
            return
        
        Base.metadata.drop_all(bind=engine)
        logger.info("All database tables dropped successfully!")
        
    except Exception as e:
        logger.error(f"Error dropping database: {e}")
        sys.exit(1)

def check_database():
    """Проверка состояния базы данных"""
    try:
        logger.info("Checking database connection...")
        
        # Проверка подключения
        with engine.connect() as conn:
            result = conn.execute("SELECT 1")
            logger.info("Database connection: OK")
            
        # Проверка существования таблиц
        existing_tables = Base.metadata.tables.keys()
        logger.info(f"Existing tables: {len(existing_tables)}")
        for table in existing_tables:
            logger.info(f"  - {table}")
            
    except Exception as e:
        logger.error(f"Error checking database: {e}")
        sys.exit(1)

def main():
    """Основная функция скрипта"""
    import argparse
    
    parser = argparse.ArgumentParser(description="AnimeAxis Database Management")
    parser.add_argument(
        'action',
        choices=['init', 'drop', 'check', 'reset'],
        help='Action to perform: init, drop, check, or reset'
    )
    
    args = parser.parse_args()
    
    if args.action == 'init':
        init_database()
    elif args.action == 'drop':
        drop_database()
    elif args.action == 'check':
        check_database()
    elif args.action == 'reset':
        drop_database()
        init_database()

if __name__ == "__main__":
    main()