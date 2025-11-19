from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship, Session  # Добавлен Session
from sqlalchemy.sql import func
from datetime import datetime, timedelta
import logging
from typing import Generator, Any, Dict  # Добавлены импорты для типов

from config import settings

logger = logging.getLogger(__name__)

# Создание движка базы данных
try:
    engine = create_engine(
        settings.DATABASE_URL,
        connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
        echo=settings.DEBUG
    )
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    Base = declarative_base()
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Error creating database engine: {e}")
    raise

class User(Base):
    """Модель пользователя AnimeAxis"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    telegram_id = Column(Integer, unique=True, index=True, nullable=False)
    username = Column(String(100), nullable=False)
    first_name = Column(String(100))
    last_name = Column(String(100))
    language_code = Column(String(10), default="ru")
    theme_dark = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_active = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    watch_history = relationship("WatchHistory", back_populates="user", cascade="all, delete-orphan")
    favorites = relationship("Favorite", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.username} (ID: {self.telegram_id})>"
    
    def to_dict(self) -> Dict[str, Any]:  # Добавлена аннотация типа
        """Преобразование объекта в словарь"""
        return {
            'id': self.id,
            'telegram_id': self.telegram_id,
            'username': self.username,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'language_code': self.language_code,
            'theme_dark': self.theme_dark,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'last_active': self.last_active.isoformat() if self.last_active else None
        }

class WatchHistory(Base):
    """История просмотров пользователя"""
    __tablename__ = "watch_history"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(String(100), nullable=False)
    anime_title = Column(String(200))
    episode_number = Column(Integer, nullable=False)
    episode_title = Column(String(200))
    progress_seconds = Column(Integer, default=0)
    duration_seconds = Column(Integer, default=0)
    watched_at = Column(DateTime, default=datetime.utcnow)
    completed = Column(Boolean, default=False)
    
    # Связи
    user = relationship("User", back_populates="watch_history")
    
    def __repr__(self):
        return f"<WatchHistory user:{self.user_id} anime:{self.anime_id} ep:{self.episode_number}>"
    
    def to_dict(self) -> Dict[str, Any]:  # Добавлена аннотация типа
        """Преобразование объекта в словарь"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'anime_id': self.anime_id,
            'anime_title': self.anime_title,
            'episode_number': self.episode_number,
            'episode_title': self.episode_title,
            'progress_seconds': self.progress_seconds,
            'duration_seconds': self.duration_seconds,
            'watched_at': self.watched_at.isoformat() if self.watched_at else None,
            'completed': self.completed
        }

class Favorite(Base):
    """Избранные аниме пользователя"""
    __tablename__ = "favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    anime_id = Column(String(100), nullable=False)
    anime_title = Column(String(200))
    added_at = Column(DateTime, default=datetime.utcnow)
    
    # Связи
    user = relationship("User", back_populates="favorites")
    
    def __repr__(self):
        return f"<Favorite user:{self.user_id} anime:{self.anime_id}>"
    
    def to_dict(self) -> Dict[str, Any]:  # Добавлена аннотация типа
        """Преобразование объекта в словарь"""
        return {
            'id': self.id,
            'user_id': self.user_id,
            'anime_id': self.anime_id,
            'anime_title': self.anime_title,
            'added_at': self.added_at.isoformat() if self.added_at else None
        }

class AnimeCache(Base):
    """Кэш данных об аниме"""
    __tablename__ = "anime_cache"
    
    id = Column(Integer, primary_key=True, index=True)
    anime_id = Column(String(100), unique=True, index=True, nullable=False)
    data = Column(Text, nullable=False)  # JSON данные
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    expires_at = Column(DateTime, nullable=False)
    
    def __repr__(self):
        return f"<AnimeCache {self.anime_id}>"
    
    def __init__(self, **kwargs):
        # Устанавливаем время истечения по умолчанию (24 часа)
        if 'expires_at' not in kwargs:
            kwargs['expires_at'] = datetime.utcnow() + timedelta(hours=24)
        super().__init__(**kwargs)
    
    def to_dict(self) -> Dict[str, Any]:  # Добавлена аннотация типа
        """Преобразование объекта в словарь"""
        return {
            'id': self.id,
            'anime_id': self.anime_id,
            'data': self.data,
            'last_updated': self.last_updated.isoformat() if self.last_updated else None,
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }
    
    def is_expired(self) -> bool:  # Добавлена аннотация типа
        """Проверка, истек ли срок действия кэша"""
        return datetime.utcnow() > self.expires_at

def get_db() -> Generator[Session, None, None]:  # Исправленная аннотация типа
    """Зависимость для получения сессии базы данных"""
    db = SessionLocal()
    try:
        yield db
    except Exception as e:
        logger.error(f"Database session error: {e}")
        db.rollback()
        raise
    finally:
        db.close()

def init_db():
    """Инициализация базы данных (создание таблиц)"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables created successfully")
        
        # Логирование созданных таблиц
        tables = Base.metadata.tables.keys()
        logger.info(f"Created tables: {', '.join(tables)}")
        
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise

def get_table_stats(db: Session) -> Dict[str, int]:  # Исправленная аннотация типа
    """Получение статистики по таблицам"""
    try:
        stats = {}
        
        # Количество пользователей
        user_count = db.query(User).count()
        stats['users'] = user_count
        
        # Количество записей в истории просмотров
        history_count = db.query(WatchHistory).count()
        stats['watch_history'] = history_count
        
        # Количество избранных
        favorites_count = db.query(Favorite).count()
        stats['favorites'] = favorites_count
        
        # Количество кэшированных аниме
        cache_count = db.query(AnimeCache).count()
        stats['anime_cache'] = cache_count
        
        return stats
        
    except Exception as e:
        logger.error(f"Error getting table stats: {e}")
        return {}

# Инициализация базы данных при импорте
if __name__ != "__main__":
    init_db()