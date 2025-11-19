import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from database import Base, get_db

# Test database
SQLALCHEMY_DATABASE_URL = "sqlite:///./test_users.db"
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

class TestUserAPI:
    def setup_method(self):
        """Setup before each test"""
        self.test_user_data = {
            "telegram_id": 123456789,
            "username": "test_user",
            "first_name": "Test",
            "last_name": "User",
            "language_code": "ru"
        }

    def test_create_user(self):
        """Test creating a new user"""
        response = client.post("/api/users/", json=self.test_user_data)
        assert response.status_code == 200
        data = response.json()
        assert data["telegram_id"] == self.test_user_data["telegram_id"]
        assert data["username"] == self.test_user_data["username"]

    def test_get_user(self):
        """Test getting user by Telegram ID"""
        # First create user
        client.post("/api/users/", json=self.test_user_data)
        
        response = client.get(f"/api/users/{self.test_user_data['telegram_id']}")
        assert response.status_code == 200
        data = response.json()
        assert data["telegram_id"] == self.test_user_data["telegram_id"]

    def test_get_user_not_found(self):
        """Test getting non-existent user"""
        response = client.get("/api/users/999999999")
        assert response.status_code == 404

    def test_update_watch_history(self):
        """Test updating watch history"""
        # First create user
        client.post("/api/users/", json=self.test_user_data)
        
        history_data = {
            "anime_id": "test-anime-1",
            "anime_title": "Test Anime",
            "episode_number": 1,
            "episode_title": "Test Episode",
            "progress_seconds": 600,
            "duration_seconds": 1440,
            "completed": False
        }
        
        response = client.post(
            f"/api/users/{self.test_user_data['telegram_id']}/watch-history",
            json=history_data
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

    def test_get_watch_history(self):
        """Test getting watch history"""
        # First create user and history
        client.post("/api/users/", json=self.test_user_data)
        
        history_data = {
            "anime_id": "test-anime-1",
            "anime_title": "Test Anime",
            "episode_number": 1,
            "episode_title": "Test Episode",
            "progress_seconds": 600,
            "duration_seconds": 1440,
            "completed": False
        }
        client.post(f"/api/users/{self.test_user_data['telegram_id']}/watch-history", json=history_data)
        
        response = client.get(f"/api/users/{self.test_user_data['telegram_id']}/watch-history")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        if len(data) > 0:
            assert data[0]["anime_id"] == history_data["anime_id"]

    def test_add_to_favorites(self):
        """Test adding anime to favorites"""
        client.post("/api/users/", json=self.test_user_data)
        
        response = client.post(
            f"/api/users/{self.test_user_data['telegram_id']}/favorites/test-anime-1",
            params={"anime_title": "Test Anime"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

    def test_get_favorites(self):
        """Test getting user favorites"""
        client.post("/api/users/", json=self.test_user_data)
        
        # First add to favorites
        client.post(
            f"/api/users/{self.test_user_data['telegram_id']}/favorites/test-anime-1",
            params={"anime_title": "Test Anime"}
        )
        
        response = client.get(f"/api/users/{self.test_user_data['telegram_id']}/favorites")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)

    def test_remove_from_favorites(self):
        """Test removing anime from favorites"""
        client.post("/api/users/", json=self.test_user_data)
        
        # First add to favorites
        client.post(
            f"/api/users/{self.test_user_data['telegram_id']}/favorites/test-anime-1",
            params={"anime_title": "Test Anime"}
        )
        
        # Then remove
        response = client.delete(
            f"/api/users/{self.test_user_data['telegram_id']}/favorites/test-anime-1"
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"

    def test_update_theme(self):
        """Test updating user theme"""
        client.post("/api/users/", json=self.test_user_data)
        
        response = client.put(
            f"/api/users/{self.test_user_data['telegram_id']}/theme",
            params={"theme_dark": False}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["theme_dark"] == False

    def test_duplicate_user_creation(self):
        """Test creating duplicate user"""
        # Create user first time
        client.post("/api/users/", json=self.test_user_data)
        
        # Try to create again
        response = client.post("/api/users/", json=self.test_user_data)
        assert response.status_code == 200  # Should return existing user

    def test_invalid_watch_history_data(self):
        """Test updating watch history with invalid data"""
        client.post("/api/users/", json=self.test_user_data)
        
        response = client.post(
            f"/api/users/{self.test_user_data['telegram_id']}/watch-history",
            json={}  # Empty data
        )
        assert response.status_code == 400

    def teardown_method(self):
        """Cleanup after each test"""
        # Clean up test data
        db = TestingSessionLocal()
        try:
            # Add cleanup logic here if needed
            pass
        finally:
            db.close()