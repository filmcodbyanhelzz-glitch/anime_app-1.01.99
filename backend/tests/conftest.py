import pytest
import os
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

# Test database configuration
TEST_DATABASE_URL = "sqlite:///./test_animeaxis.db"

@pytest.fixture(scope="session")
def test_engine():
    """Create test database engine"""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    yield engine
    
    # Cleanup after tests
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def test_session(test_engine):
    """Create a fresh database session for each test"""
    connection = test_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture(scope="function")
def test_client(test_session):
    """Create test client with overridden database session"""
    def override_get_db():
        try:
            yield test_session
        finally:
            pass
    
    app.dependency_overrides[get_db] = override_get_db
    client = TestClient(app)
    yield client
    app.dependency_overrides.clear()

@pytest.fixture
def sample_anime_data():
    """Sample anime data for testing"""
    return {
        "id": "test-anime-1",
        "title": "Test Anime",
        "poster": "https://example.com/poster.jpg",
        "description": "This is a test anime description",
        "rating": 8.5,
        "status": "Завершено",
        "genres": ["Драма", "Экшен"],
        "year": 2023,
        "total_episodes": 12,
        "seasons": [
            {
                "id": "season1",
                "number": 1,
                "title": "Первый сезон",
                "episodes_count": 12,
                "episodes": [
                    {
                        "number": 1,
                        "title": "Первая серия",
                        "video_url": "https://example.com/video.mp4",
                        "duration": 1440,
                        "description": "Test episode description"
                    }
                ]
            }
        ]
    }

@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        "telegram_id": 123456789,
        "username": "test_user",
        "first_name": "Test",
        "last_name": "User",
        "language_code": "ru"
    }

@pytest.fixture
def sample_watch_history_data():
    """Sample watch history data for testing"""
    return {
        "anime_id": "test-anime-1",
        "anime_title": "Test Anime",
        "episode_number": 1,
        "episode_title": "Test Episode",
        "progress_seconds": 600,
        "duration_seconds": 1440,
        "completed": False
    }

# Environment variables for testing
@pytest.fixture(autouse=True)
def setup_test_environment():
    """Setup test environment"""
    os.environ["TESTING"] = "True"
    os.environ["DATABASE_URL"] = TEST_DATABASE_URL
    yield
    # Cleanup environment variables if needed
    if "TESTING" in os.environ:
        del os.environ["TESTING"]