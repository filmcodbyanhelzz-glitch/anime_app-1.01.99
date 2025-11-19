from sqlalchemy import create_engine, Column, Integer, String, DateTime, Text, Boolean, Float, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
from datetime import datetime
import logging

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
    """Модель пользователя"""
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
    watch_history = relationship("WatchHistory", back_populates="user")
    favorites = relationship("Favorite", back_populates="user")
    
    def __repr__(self):
        return f"<User {self.username} (ID: {self.telegram_id})>"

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

def get_db():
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
    except Exception as e:
        logger.error(f"Error creating database tables: {e}")
        raise

# Инициализация базы данных при импорте
if __name__ != "__main__":
    init_db()