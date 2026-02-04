from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import asyncio
from datetime import datetime
from loguru import logger
import sys

from core.config import settings
from core.browser import browser_manager
from modules.orchestrator import orchestrator

# Configure logging
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level=settings.LOG_LEVEL
)
logger.add(
    "./logs/platform_{time:YYYY-MM-DD}.log",
    rotation="00:00",
    retention="30 days",
    level="DEBUG"
)

app = FastAPI(
    title="Load Testing Platform",
    description="Comprehensive load testing platform with user flow simulation",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# WebSocket connection manager
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}
    
    async def connect(self, websocket: WebSocket, client_id: str):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"WebSocket client connected: {client_id}")
    
    def disconnect(self, client_id: str):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"WebSocket client disconnected: {client_id}")
    
    async def send_message(self, client_id: str, message: dict):
        if client_id in self.active_connections:
            await self.active_connections[client_id].send_json(message)
    
    async def broadcast(self, message: dict):
        for connection in self.active_connections.values():
            await connection.send_json(message)

manager = ConnectionManager()


# Pydantic models
class ProfileCreate(BaseModel):
    phone_number: str
    password: Optional[str] = None
    email: Optional[str] = None
    proxy_url: str
    proxy_type: str = "mobile"

class SessionCreate(BaseModel):
    profile_id: int
    scenarios: Optional[List[str]] = None

class ManualControl(BaseModel):
    action: str
    params: Optional[Dict] = None


# Startup/Shutdown events
@app.on_event("startup")
async def startup_event():
    """Инициализация при запуске"""
    logger.info("Starting Load Testing Platform...")
    
    # Initialize browser
    await browser_manager.initialize()
    
    logger.info("Platform started successfully")

@app.on_event("shutdown")
async def shutdown_event():
    """Очистка при остановке"""
    logger.info("Shutting down Load Testing Platform...")
    
    # Close all active sessions
    for session_id in list(orchestrator.active_sessions.keys()):
        await orchestrator.close_session(session_id, save=True)
    
    # Shutdown browser
    await browser_manager.shutdown()
    
    logger.info("Platform shutdown completed")


# Health check
@app.get("/health")
async def health_check():
    """Проверка состояния системы"""
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "active_sessions": len(orchestrator.active_sessions),
        "browser_contexts": len(browser_manager.active_contexts)
    }


# Profile management endpoints
@app.post("/api/profiles")
async def create_profile(profile: ProfileCreate):
    """Создание нового профиля"""
    
    # In real implementation, this would:
    # 1. Create profile in database
    # 2. Initialize browser context
    # 3. Perform registration if needed
    
    logger.info(f"Creating profile: {profile.phone_number}")
    
    # Mock response
    return {
        "status": "created",
        "profile_id": 1,
        "phone_number": profile.phone_number,
        "proxy_assigned": profile.proxy_url
    }

@app.get("/api/profiles/{profile_id}")
async def get_profile(profile_id: int):
    """Получение информации о профиле"""
    
    # Mock response
    return {
        "profile_id": profile_id,
        "phone_number": "+79991234567",
        "status": "ready",
        "trust_score": 75.5,
        "activity_days": 15,
        "services": {
            "music": {"active": True, "playlists": 3},
            "kinopoisk": {"active": True, "watchlist": 12},
            "market": {"active": True, "favorites": 25}
        }
    }

@app.get("/api/profiles")
async def list_profiles(
    status: Optional[str] = None,
    limit: int = 50,
    offset: int = 0
):
    """Список всех профилей"""
    
    # Mock response
    return {
        "total": 100,
        "limit": limit,
        "offset": offset,
        "profiles": [
            {
                "profile_id": i,
                "phone_number": f"+7999{i:07d}",
                "status": "ready",
                "trust_score": 70 + i % 30
            }
            for i in range(offset, min(offset + limit, 100))
        ]
    }


# Session management endpoints
@app.post("/api/sessions")
async def create_session(
    session_data: SessionCreate,
    background_tasks: BackgroundTasks
):
    """Создание новой тестовой сессии"""
    
    try:
        # Mock profile object
        from core.models import Profile
        profile = Profile(
            id=session_data.profile_id,
            phone_number="+79991234567",
            proxy_url="http://proxy.example.com:8080",
            fingerprint=None,
            cookies=None,
            local_storage=None
        )
        
        # Create session
        session_id = await orchestrator.create_profile_session(
            profile=profile,
            session_config={"scenarios": session_data.scenarios or []}
        )
        
        # Run warmup in background
        if session_data.scenarios:
            background_tasks.add_task(
                orchestrator.run_warmup_scenario,
                session_id,
                session_data.scenarios
            )
        
        return {
            "status": "created",
            "session_id": session_id,
            "profile_id": session_data.profile_id
        }
        
    except Exception as e:
        logger.error(f"Error creating session: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/sessions/{session_id}")
async def get_session(session_id: str):
    """Получение статуса сессии"""
    
    session = orchestrator.active_sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    return {
        "session_id": session_id,
        "profile_id": session.profile.id,
        "status": "paused" if session.paused else "running",
        "created_at": session.created_at.isoformat(),
        "last_activity": session.last_activity.isoformat(),
        "waiting_for_input": session.waiting_for_input
    }

@app.delete("/api/sessions/{session_id}")
async def close_session(session_id: str, save: bool = True):
    """Закрытие сессии"""
    
    try:
        await orchestrator.close_session(session_id, save=save)
        return {"status": "closed", "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Manual control endpoint
@app.post("/api/sessions/{session_id}/control")
async def control_session(session_id: str, control: ManualControl):
    """Ручное управление сессией"""
    
    try:
        result = await orchestrator.manual_control_session(
            session_id=session_id,
            action=control.action,
            params=control.params
        )
        
        # Broadcast event to WebSocket
        await manager.broadcast({
            "type": "session_control",
            "session_id": session_id,
            "action": control.action,
            "result": result,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return result
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# Scenario execution
@app.post("/api/sessions/{session_id}/scenarios/run")
async def run_scenarios(
    session_id: str,
    scenarios: List[str],
    background_tasks: BackgroundTasks
):
    """Запуск сценариев для существующей сессии"""
    
    session = orchestrator.active_sessions.get(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Run in background
    background_tasks.add_task(
        orchestrator.run_warmup_scenario,
        session_id,
        scenarios
    )
    
    return {
        "status": "started",
        "session_id": session_id,
        "scenarios": scenarios
    }


# WebSocket endpoint for real-time monitoring
@app.websocket("/ws/{client_id}")
async def websocket_endpoint(websocket: WebSocket, client_id: str):
    """WebSocket для real-time мониторинга и управления"""
    
    await manager.connect(websocket, client_id)
    
    try:
        while True:
            # Receive messages from client
            data = await websocket.receive_json()
            
            message_type = data.get("type")
            
            if message_type == "ping":
                await manager.send_message(client_id, {
                    "type": "pong",
                    "timestamp": datetime.utcnow().isoformat()
                })
            
            elif message_type == "subscribe_session":
                session_id = data.get("session_id")
                # Store subscription (in real app, use Redis or similar)
                await manager.send_message(client_id, {
                    "type": "subscribed",
                    "session_id": session_id
                })
            
            elif message_type == "control":
                # Manual control via WebSocket
                session_id = data.get("session_id")
                action = data.get("action")
                params = data.get("params", {})
                
                result = await orchestrator.manual_control_session(
                    session_id,
                    action,
                    params
                )
                
                await manager.send_message(client_id, {
                    "type": "control_result",
                    "session_id": session_id,
                    "result": result
                })
            
    except WebSocketDisconnect:
        manager.disconnect(client_id)
    except Exception as e:
        logger.error(f"WebSocket error for {client_id}: {e}")
        manager.disconnect(client_id)


# Batch operations
@app.post("/api/batch/warmup")
async def batch_warmup(
    profile_ids: List[int],
    scenarios: List[str],
    background_tasks: BackgroundTasks
):
    """Запуск batch прогрева для множества профилей"""
    
    logger.info(f"Starting batch warmup for {len(profile_ids)} profiles")
    
    created_sessions = []
    
    for profile_id in profile_ids[:settings.MAX_CONCURRENT_SESSIONS]:
        # Mock profile
        from core.models import Profile
        profile = Profile(
            id=profile_id,
            phone_number=f"+7999{profile_id:07d}",
            proxy_url=f"http://proxy{profile_id}.example.com:8080",
            fingerprint=None,
            cookies=None,
            local_storage=None
        )
        
        try:
            session_id = await orchestrator.create_profile_session(
                profile=profile,
                session_config={"scenarios": scenarios}
            )
            
            created_sessions.append(session_id)
            
            # Run warmup in background
            background_tasks.add_task(
                orchestrator.run_warmup_scenario,
                session_id,
                scenarios
            )
            
        except Exception as e:
            logger.error(f"Error creating session for profile {profile_id}: {e}")
    
    return {
        "status": "started",
        "total_profiles": len(profile_ids),
        "sessions_created": len(created_sessions),
        "session_ids": created_sessions
    }


# Statistics endpoint
@app.get("/api/stats")
async def get_statistics():
    """Получение статистики платформы"""
    
    return {
        "active_sessions": len(orchestrator.active_sessions),
        "browser_contexts": len(browser_manager.active_contexts),
        "websocket_connections": len(manager.active_connections),
        "uptime_seconds": 0,  # Calculate actual uptime
        "timestamp": datetime.utcnow().isoformat()
    }


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        workers=settings.API_WORKERS,
        reload=False
    )
