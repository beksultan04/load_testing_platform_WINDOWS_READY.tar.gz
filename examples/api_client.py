"""
Примеры использования Load Testing Platform API
"""

import asyncio
import aiohttp
from typing import List, Dict


class LoadTestingClient:
    """Клиент для работы с Load Testing Platform API"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url
        self.session = None
    
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def health_check(self) -> Dict:
        """Проверка состояния системы"""
        async with self.session.get(f"{self.base_url}/health") as resp:
            return await resp.json()
    
    async def create_profile(
        self,
        phone_number: str,
        proxy_url: str,
        proxy_type: str = "mobile",
        password: str = None
    ) -> Dict:
        """Создание профиля"""
        data = {
            "phone_number": phone_number,
            "proxy_url": proxy_url,
            "proxy_type": proxy_type
        }
        if password:
            data["password"] = password
        
        async with self.session.post(
            f"{self.base_url}/api/profiles",
            json=data
        ) as resp:
            return await resp.json()
    
    async def get_profile(self, profile_id: int) -> Dict:
        """Получение информации о профиле"""
        async with self.session.get(
            f"{self.base_url}/api/profiles/{profile_id}"
        ) as resp:
            return await resp.json()
    
    async def list_profiles(
        self,
        status: str = None,
        limit: int = 50,
        offset: int = 0
    ) -> Dict:
        """Список профилей"""
        params = {"limit": limit, "offset": offset}
        if status:
            params["status"] = status
        
        async with self.session.get(
            f"{self.base_url}/api/profiles",
            params=params
        ) as resp:
            return await resp.json()
    
    async def create_session(
        self,
        profile_id: int,
        scenarios: List[str] = None
    ) -> Dict:
        """Создание тестовой сессии"""
        data = {"profile_id": profile_id}
        if scenarios:
            data["scenarios"] = scenarios
        
        async with self.session.post(
            f"{self.base_url}/api/sessions",
            json=data
        ) as resp:
            return await resp.json()
    
    async def get_session(self, session_id: str) -> Dict:
        """Получение статуса сессии"""
        async with self.session.get(
            f"{self.base_url}/api/sessions/{session_id}"
        ) as resp:
            return await resp.json()
    
    async def close_session(self, session_id: str, save: bool = True) -> Dict:
        """Закрытие сессии"""
        params = {"save": save}
        async with self.session.delete(
            f"{self.base_url}/api/sessions/{session_id}",
            params=params
        ) as resp:
            return await resp.json()
    
    async def control_session(
        self,
        session_id: str,
        action: str,
        params: Dict = None
    ) -> Dict:
        """Управление сессией"""
        data = {"action": action}
        if params:
            data["params"] = params
        
        async with self.session.post(
            f"{self.base_url}/api/sessions/{session_id}/control",
            json=data
        ) as resp:
            return await resp.json()
    
    async def run_scenarios(
        self,
        session_id: str,
        scenarios: List[str]
    ) -> Dict:
        """Запуск сценариев"""
        async with self.session.post(
            f"{self.base_url}/api/sessions/{session_id}/scenarios/run",
            json=scenarios
        ) as resp:
            return await resp.json()
    
    async def batch_warmup(
        self,
        profile_ids: List[int],
        scenarios: List[str]
    ) -> Dict:
        """Пакетный прогрев профилей"""
        data = {
            "profile_ids": profile_ids,
            "scenarios": scenarios
        }
        
        async with self.session.post(
            f"{self.base_url}/api/batch/warmup",
            json=data
        ) as resp:
            return await resp.json()
    
    async def get_stats(self) -> Dict:
        """Получение статистики"""
        async with self.session.get(f"{self.base_url}/api/stats") as resp:
            return await resp.json()


# ============================================
# Примеры использования
# ============================================

async def example_single_profile_warmup():
    """Пример: Прогрев одного профиля"""
    
    async with LoadTestingClient() as client:
        # 1. Проверка здоровья системы
        health = await client.health_check()
        print(f"System health: {health}")
        
        # 2. Создание профиля
        profile = await client.create_profile(
            phone_number="+79991234567",
            proxy_url="http://user:pass@proxy.example.com:8080",
            proxy_type="mobile"
        )
        profile_id = profile["profile_id"]
        print(f"Profile created: {profile_id}")
        
        # 3. Создание сессии с полным набором сценариев
        session = await client.create_session(
            profile_id=profile_id,
            scenarios=["music", "kinopoisk", "market", "pay"]
        )
        session_id = session["session_id"]
        print(f"Session created: {session_id}")
        
        # 4. Ожидание выполнения (в реальности отслеживаем через WebSocket)
        await asyncio.sleep(60)  # Подождем минуту
        
        # 5. Проверка статуса
        status = await client.get_session(session_id)
        print(f"Session status: {status}")
        
        # 6. Закрытие с сохранением
        await client.close_session(session_id, save=True)
        print("Session closed and saved")


async def example_batch_warmup():
    """Пример: Пакетный прогрев 10 профилей"""
    
    async with LoadTestingClient() as client:
        # Создаем 10 профилей
        profile_ids = []
        
        for i in range(1, 11):
            profile = await client.create_profile(
                phone_number=f"+7999{i:07d}",
                proxy_url=f"http://user:pass@proxy{i}.example.com:8080",
                proxy_type="mobile"
            )
            profile_ids.append(profile["profile_id"])
            print(f"Profile {i}/10 created")
        
        # Запуск пакетного прогрева
        result = await client.batch_warmup(
            profile_ids=profile_ids,
            scenarios=["music", "kinopoisk", "market"]
        )
        
        print(f"Batch warmup started:")
        print(f"  Total profiles: {result['total_profiles']}")
        print(f"  Sessions created: {result['sessions_created']}")
        print(f"  Session IDs: {result['session_ids']}")


async def example_manual_control():
    """Пример: Ручное управление сессией"""
    
    async with LoadTestingClient() as client:
        # Создаем профиль и сессию
        profile = await client.create_profile(
            phone_number="+79991234567",
            proxy_url="http://proxy.example.com:8080"
        )
        
        session = await client.create_session(
            profile_id=profile["profile_id"],
            scenarios=["pay"]  # Только финансовый сценарий
        )
        session_id = session["session_id"]
        
        # Подождем немного
        await asyncio.sleep(30)
        
        # Пауза сессии
        await client.control_session(session_id, action="pause")
        print("Session paused")
        
        # Сделаем скриншот
        screenshot_result = await client.control_session(
            session_id,
            action="screenshot"
        )
        print(f"Screenshot saved: {screenshot_result['screenshot_path']}")
        
        # Возобновим
        await client.control_session(session_id, action="resume")
        print("Session resumed")
        
        # Если нужен ввод кода
        await client.control_session(
            session_id,
            action="input_code",
            params={"code": "123456"}
        )
        print("Code submitted")


async def example_monitoring():
    """Пример: Мониторинг системы"""
    
    async with LoadTestingClient() as client:
        # Получаем статистику каждые 5 секунд
        for _ in range(12):  # 1 минута
            stats = await client.get_stats()
            
            print(f"\n=== System Stats ===")
            print(f"Active sessions: {stats['active_sessions']}")
            print(f"Browser contexts: {stats['browser_contexts']}")
            print(f"WebSocket connections: {stats['websocket_connections']}")
            print(f"Timestamp: {stats['timestamp']}")
            
            await asyncio.sleep(5)


async def example_progressive_warmup():
    """Пример: Прогрессивный прогрев с постепенным усложнением"""
    
    async with LoadTestingClient() as client:
        profile = await client.create_profile(
            phone_number="+79991234567",
            proxy_url="http://proxy.example.com:8080"
        )
        profile_id = profile["profile_id"]
        
        # День 1: Только музыка
        print("Day 1: Music warmup")
        session1 = await client.create_session(
            profile_id=profile_id,
            scenarios=["music"]
        )
        await asyncio.sleep(600)  # 10 минут
        await client.close_session(session1["session_id"], save=True)
        
        # День 2: Музыка + Кинопоиск
        print("Day 2: Music + Kinopoisk warmup")
        session2 = await client.create_session(
            profile_id=profile_id,
            scenarios=["music", "kinopoisk"]
        )
        await asyncio.sleep(900)  # 15 минут
        await client.close_session(session2["session_id"], save=True)
        
        # День 3: Все сценарии включая финансовый
        print("Day 3: Full warmup with Pay")
        session3 = await client.create_session(
            profile_id=profile_id,
            scenarios=["music", "kinopoisk", "market", "pay"]
        )
        await asyncio.sleep(1200)  # 20 минут
        await client.close_session(session3["session_id"], save=True)
        
        # Проверяем финальный статус профиля
        final_profile = await client.get_profile(profile_id)
        print(f"\nFinal profile state:")
        print(f"  Trust score: {final_profile['trust_score']}")
        print(f"  Activity days: {final_profile['activity_days']}")


# ============================================
# Запуск примеров
# ============================================

if __name__ == "__main__":
    print("Load Testing Platform - API Client Examples")
    print("=" * 60)
    print()
    print("Available examples:")
    print("1. Single profile warmup")
    print("2. Batch warmup (10 profiles)")
    print("3. Manual control")
    print("4. System monitoring")
    print("5. Progressive warmup")
    print()
    
    choice = input("Select example (1-5): ")
    
    if choice == "1":
        asyncio.run(example_single_profile_warmup())
    elif choice == "2":
        asyncio.run(example_batch_warmup())
    elif choice == "3":
        asyncio.run(example_manual_control())
    elif choice == "4":
        asyncio.run(example_monitoring())
    elif choice == "5":
        asyncio.run(example_progressive_warmup())
    else:
        print("Invalid choice")
