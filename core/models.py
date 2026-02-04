from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import json

Base = declarative_base()


class Profile(Base):
    """Модель тестового профиля пользователя"""
    __tablename__ = "profiles"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    phone_number = Column(String(20), unique=True, nullable=False, index=True)
    
    # Credentials
    password = Column(String(255))
    email = Column(String(255))
    
    # Proxy binding (1 profile = 1 proxy)
    proxy_url = Column(String(512), nullable=False)
    proxy_type = Column(String(20))  # mobile, residential, datacenter
    
    # Session data
    browser_context_path = Column(String(512))
    cookies = Column(JSON)
    local_storage = Column(JSON)
    fingerprint = Column(JSON)
    
    # Trust score metrics
    trust_score = Column(Float, default=0.0)
    activity_days = Column(Integer, default=0)
    
    # Service states
    music_playlists = Column(JSON, default=list)
    kinopoisk_watchlist = Column(JSON, default=list)
    market_favorites = Column(JSON, default=list)
    
    # Financial data (encrypted)
    virtual_card_data = Column(Text)  # Encrypted JSON
    card_limit = Column(Float, default=0.0)
    
    # Status
    status = Column(String(50), default="created")  # created, warming, ready, active, blocked
    last_activity = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Metadata
    metadata = Column(JSON, default=dict)


class Session(Base):
    """Модель активной тестовой сессии"""
    __tablename__ = "sessions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    profile_id = Column(Integer, nullable=False, index=True)
    
    # Session info
    session_id = Column(String(64), unique=True, nullable=False, index=True)
    browser_context_id = Column(String(128))
    
    # Status
    status = Column(String(50), default="initializing")  # initializing, running, paused, completed, failed
    current_scenario = Column(String(100))
    progress = Column(Float, default=0.0)
    
    # Timing
    started_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, default=0)
    
    # Metrics
    actions_completed = Column(Integer, default=0)
    errors_count = Column(Integer, default=0)
    last_error = Column(Text)
    
    # Logs
    logs = Column(JSON, default=list)
    
    # WebSocket control
    websocket_connection_id = Column(String(128))
    manual_pause_requested = Column(Boolean, default=False)
    manual_input_required = Column(Boolean, default=False)
    manual_input_type = Column(String(50))  # sms_code, 3ds_code, captcha
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ScenarioExecution(Base):
    """Модель выполнения конкретного сценария"""
    __tablename__ = "scenario_executions"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    session_id = Column(Integer, nullable=False, index=True)
    
    scenario_type = Column(String(100), nullable=False)  # music, kinopoisk, market, payment
    scenario_config = Column(JSON)
    
    status = Column(String(50), default="pending")
    result = Column(JSON)
    
    started_at = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)
    duration_seconds = Column(Integer, default=0)
    
    # Metrics
    steps_completed = Column(Integer, default=0)
    steps_total = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)


class ProxyPool(Base):
    """Пул прокси-серверов"""
    __tablename__ = "proxy_pool"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    proxy_url = Column(String(512), unique=True, nullable=False)
    proxy_type = Column(String(20), nullable=False)  # mobile, residential, datacenter
    
    # Location
    country = Column(String(5))
    city = Column(String(100))
    
    # Status
    is_active = Column(Boolean, default=True)
    is_assigned = Column(Boolean, default=False)
    assigned_to_profile_id = Column(Integer, nullable=True)
    
    # Health metrics
    success_rate = Column(Float, default=100.0)
    last_check = Column(DateTime, nullable=True)
    response_time_ms = Column(Integer, default=0)
    
    # Usage
    total_requests = Column(Integer, default=0)
    failed_requests = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Event(Base):
    """Модель событий для WebSocket трансляции"""
    __tablename__ = "events"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    
    event_type = Column(String(50), nullable=False, index=True)
    session_id = Column(Integer, nullable=True, index=True)
    profile_id = Column(Integer, nullable=True, index=True)
    
    severity = Column(String(20), default="info")  # debug, info, warning, error, critical
    message = Column(Text)
    data = Column(JSON)
    
    screenshot_path = Column(String(512), nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
