from pydantic_settings import BaseSettings
from typing import Optional, List
from pathlib import Path


class Settings(BaseSettings):
    """Конфигурация платформы нагрузочного тестирования"""
    
    # API Settings
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    
    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/platform.db"
    REDIS_URL: str = "redis://localhost:6379"
    
    # Browser Settings
    HEADLESS: bool = True
    BROWSER_TIMEOUT: int = 60000
    MAX_CONCURRENT_SESSIONS: int = 100
    
    # Session Storage
    SESSION_STORAGE_PATH: Path = Path("./storage/sessions")
    CONTEXT_STORAGE_PATH: Path = Path("./storage/contexts")
    SCREENSHOTS_PATH: Path = Path("./storage/screenshots")
    
    # Proxy Settings
    PROXY_ROTATION_ENABLED: bool = True
    PROXY_LIST_FILE: Optional[str] = None
    MOBILE_PROXY_RATIO: float = 0.7  # 70% mobile proxies
    
    # Anti-Detection
    STEALTH_MODE: bool = True
    RANDOM_USER_AGENT: bool = True
    VIEWPORT_RANDOMIZATION: bool = True
    FINGERPRINT_ROTATION: bool = True
    
    # Behavioral Settings
    MIN_ACTION_DELAY: float = 0.5
    MAX_ACTION_DELAY: float = 3.0
    MIN_SCROLL_DELAY: float = 0.3
    MAX_SCROLL_DELAY: float = 1.5
    HUMAN_TYPING_SPEED: tuple = (50, 150)  # ms per character
    
    # User Flow Modules
    YANDEX_MUSIC_ENABLED: bool = True
    KINOPOISK_ENABLED: bool = True
    YANDEX_MARKET_ENABLED: bool = True
    YANDEX_SEARCH_ENABLED: bool = True
    
    # Financial Module
    AUTO_CARD_ISSUE: bool = True
    CARD_DATA_ENCRYPTION_KEY: str = "change-me-in-production"
    
    # Monitoring
    WEBSOCKET_BROADCAST_ENABLED: bool = True
    METRICS_ENABLED: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Queue Settings
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"
    
    # Security
    SECRET_KEY: str = "change-me-in-production-very-secret-key"
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8080"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Create necessary directories
for path in [
    settings.SESSION_STORAGE_PATH,
    settings.CONTEXT_STORAGE_PATH,
    settings.SCREENSHOTS_PATH,
    Path("./data"),
    Path("./logs")
]:
    path.mkdir(parents=True, exist_ok=True)
