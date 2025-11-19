import hmac
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
import logging

from config import settings

logger = logging.getLogger(__name__)

# Контекст для хэширования паролей
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Проверка пароля
    """
    try:
        return pwd_context.verify(plain_password, hashed_password)
    except Exception as e:
        logger.error(f"Error verifying password: {e}")
        return False

def get_password_hash(password: str) -> str:
    """
    Хэширование пароля
    """
    try:
        return pwd_context.hash(password)
    except Exception as e:
        logger.error(f"Error hashing password: {e}")
        raise

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Создание JWT токена
    """
    try:
        to_encode = data.copy()
        
        if expires_delta:
            expire = datetime.utcnow() + expires_delta
        else:
            expire = datetime.utcnow() + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
        
        to_encode.update({"exp": expire})
        encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
        return encoded_jwt
        
    except Exception as e:
        logger.error(f"Error creating access token: {e}")
        raise

def verify_token(token: str) -> Optional[dict]:
    """
    Верификация JWT токена
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
        return payload
    except JWTError as e:
        logger.error(f"Error verifying token: {e}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error verifying token: {e}")
        return None

def generate_telegram_hash(data: dict, bot_token: str) -> str:
    """
    Генерация хэша для проверки данных от Telegram
    """
    try:
        import hashlib
        import hmac
        
        data_check_string = "\n".join([f"{k}={v}" for k, v in sorted(data.items())])
        secret_key = hashlib.sha256(bot_token.encode()).digest()
        
        hmac_result = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256
        )
        
        return hmac_result.hexdigest()
        
    except Exception as e:
        logger.error(f"Error generating Telegram hash: {e}")
        raise

def validate_telegram_data(data: dict, bot_token: str) -> bool:
    """
    Валидация данных от Telegram WebApp
    """
    try:
        hash_value = data.get('hash')
        if not hash_value:
            return False
        
        data_copy = data.copy()
        data_copy.pop('hash', None)
        
        generated_hash = generate_telegram_hash(data_copy, bot_token)
        return hmac.compare_digest(hash_value, generated_hash)
        
    except Exception as e:
        logger.error(f"Error validating Telegram data: {e}")
        return False