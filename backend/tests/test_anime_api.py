import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create test tables
Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

class TestAnimeAPI:
    def setup_method(self):
        """Setup before each test"""
        self.test_anime_data = {
            "id": "test-anime-1",
            "title": "Test Anime",
            "poster": "https://example.com/poster.jpg",
            "description": "Test description",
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
                            "description": "Test episode"
                        }
                    ]
                }
            ]
        }

    def test_get_all_anime(self):
        """Test getting all anime"""
        response = client.get("/api/anime/")
        assert response.status_code == 200
        data = response.json()
        assert "anime_list" in data
        assert "pagination" in data

    def test_get_anime_by_id(self):
        """Test getting anime by ID"""
        # First, create a test anime
        response = client.post("/api/anime/", json=self.test_anime_data)
        assert response.status_code in [200, 201]
        
        # Then get it by ID
        response = client.get(f"/api/anime/{self.test_anime_data['id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["id"] == self.test_anime_data["id"]
        assert data["title"] == self.test_anime_data["title"]

    def test_get_anime_not_found(self):
        """Test getting non-existent anime"""
        response = client.get("/api/anime/non-existent-id")
        assert response.status_code == 404

    def test_search_anime(self):
        """Test searching anime"""
        response = client.get("/api/anime/search?q=test")
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "query" in data
        assert "pagination" in data

    def test_search_short_query(self):
        """Test search with short query"""
        response = client.get("/api/anime/search?q=t")
        assert response.status_code == 400

    def test_get_episode(self):
        """Test getting episode information"""
        # First create anime
        client.post("/api/anime/", json=self.test_anime_data)
        
        response = client.get(f"/api/anime/{self.test_anime_data['id']}/episode/1")
        assert response.status_code == 200
        data = response.json()
        assert "anime" in data
        assert "season" in data
        assert "episode" in data

    def test_get_episode_not_found(self):
        """Test getting non-existent episode"""
        response = client.get("/api/anime/test-anime-1/episode/999")
        assert response.status_code == 404

    def test_get_genres(self):
        """Test getting genres list"""
        response = client.get("/api/anime/genres/list")
        assert response.status_code == 200
        data = response.json()
        assert "genres" in data
        assert "total" in data

    def test_get_anime_by_genre(self):
        """Test getting anime by genre"""
        response = client.get("/api/anime/genres/Драма")
        assert response.status_code == 200
        data = response.json()
        assert "genre" in data
        assert "anime_list" in data
        assert "pagination" in data

    def test_pagination(self):
        """Test pagination functionality"""
        response = client.get("/api/anime/?page=2&limit=5")
        assert response.status_code == 200
        data = response.json()
        assert "pagination" in data
        pagination = data["pagination"]
        assert "page" in pagination
        assert "limit" in pagination
        assert "total" in pagination
        assert "total_pages" in pagination

    def test_invalid_pagination(self):
        """Test invalid pagination parameters"""
        response = client.get("/api/anime/?page=0&limit=0")
        assert response.status_code == 422  # Validation error

    def teardown_method(self):
        """Cleanup after each test"""
        # Clean up test data
        db = TestingSessionLocal()
        try:
            # Add cleanup logic here if needed
            pass
        finally:
            db.close()