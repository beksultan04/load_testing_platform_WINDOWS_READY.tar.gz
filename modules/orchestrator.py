from playwright.async_api import BrowserContext, Page
from typing import Dict, List, Optional
import asyncio
import uuid
from datetime import datetime
from loguru import logger

from core.browser import browser_manager
from core.models import Profile, Session, ScenarioExecution
from modules.yandex_music import YandexMusicScenario
from modules.kinopoisk import KinopoiskScenario
from modules.yandex_market import YandexMarketScenario
from modules.yandex_pay import YandexPayScenario
from modules.human_behavior import HumanBehavior


class ProfileOrchestrator:
    """Главный оркестратор для управления профилями и выполнения сценариев"""
    
    def __init__(self):
        self.active_sessions: Dict[str, 'SessionContext'] = {}
        self.behavior = HumanBehavior()
    
    async def create_profile_session(
        self,
        profile: Profile,
        session_config: Dict
    ) -> str:
        """
        Создание новой сессии для профиля
        
        Args:
            profile: Объект профиля из БД
            session_config: Конфигурация сессии
            
        Returns:
            session_id
        """
        
        session_id = str(uuid.uuid4())
        context_id = f"profile_{profile.id}_{session_id}"
        
        logger.info(f"Creating session {session_id} for profile {profile.phone_number}")
        
        # Load or create browser context
        if profile.browser_context_path and profile.cookies:
            # Load existing context
            context = await browser_manager.load_context(
                context_id=context_id,
                profile_data={
                    'fingerprint': profile.fingerprint,
                    'proxy_url': profile.proxy_url,
                    'cookies': profile.cookies,
                    'local_storage': profile.local_storage
                }
            )
        else:
            # Create new context
            context = await browser_manager.create_context(
                context_id=context_id,
                proxy=profile.proxy_url,
                fingerprint=profile.fingerprint,
                persistent=True
            )
        
        # Create session context object
        session_ctx = SessionContext(
            session_id=session_id,
            profile=profile,
            context=context,
            config=session_config
        )
        
        self.active_sessions[session_id] = session_ctx
        
        logger.info(f"Session {session_id} created successfully")
        return session_id
    
    async def run_warmup_scenario(
        self,
        session_id: str,
        scenario_types: Optional[List[str]] = None
    ) -> Dict:
        """
        Запуск сценария прогрева профиля
        
        Args:
            session_id: ID сессии
            scenario_types: Типы сценариев для выполнения
                           (если None - выполняются все доступные)
        """
        
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        if not scenario_types:
            scenario_types = ['music', 'kinopoisk', 'market', 'pay']
        
        logger.info(f"Starting warmup scenarios: {scenario_types} for session {session_id}")
        
        results = {
            'session_id': session_id,
            'profile_id': session.profile.id,
            'scenarios': [],
            'started_at': datetime.utcnow().isoformat(),
            'status': 'running'
        }
        
        page = await session.context.new_page()
        
        try:
            # Execute each scenario
            for scenario_type in scenario_types:
                logger.info(f"Executing scenario: {scenario_type}")
                
                scenario_result = None
                
                if scenario_type == 'music':
                    music_scenario = YandexMusicScenario(session.context)
                    scenario_result = await music_scenario.full_warmup_scenario(page)
                
                elif scenario_type == 'kinopoisk':
                    kinopoisk_scenario = KinopoiskScenario(session.context)
                    scenario_result = await kinopoisk_scenario.full_warmup_scenario(page)
                
                elif scenario_type == 'market':
                    market_scenario = YandexMarketScenario(session.context)
                    scenario_result = await market_scenario.full_warmup_scenario(page)
                
                elif scenario_type == 'pay':
                    pay_scenario = YandexPayScenario(session.context)
                    
                    # Navigate to pay
                    await pay_scenario.navigate_to_pay(page)
                    
                    # Issue virtual card
                    card_result = await pay_scenario.issue_virtual_card(
                        page,
                        session.profile.phone_number
                    )
                    
                    scenario_result = {
                        'scenario': 'yandex_pay',
                        'status': card_result.get('status'),
                        'card_issued': card_result.get('status') == 'success',
                        'card_data': card_result
                    }
                
                if scenario_result:
                    results['scenarios'].append({
                        'type': scenario_type,
                        'result': scenario_result,
                        'completed_at': datetime.utcnow().isoformat()
                    })
                
                # Random delay between scenarios
                await self.behavior.wait_random(5, 15)
            
            results['status'] = 'completed'
            results['completed_at'] = datetime.utcnow().isoformat()
            
            # Save session state
            await self.save_session_state(session_id)
            
        except Exception as e:
            logger.error(f"Error during warmup scenario: {e}")
            results['status'] = 'failed'
            results['error'] = str(e)
        
        finally:
            await page.close()
        
        logger.info(f"Warmup scenarios completed for session {session_id}")
        return results
    
    async def save_session_state(self, session_id: str) -> Dict:
        """
        Сохранение текущего состояния сессии
        
        Args:
            session_id: ID сессии
            
        Returns:
            Сохраненные данные (cookies, localStorage, etc.)
        """
        
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        context_id = f"profile_{session.profile.id}_{session_id}"
        
        # Save browser context
        saved_state = await browser_manager.save_context(context_id)
        
        logger.info(f"Session state saved for {session_id}")
        
        return saved_state
    
    async def restore_session(self, session_id: str, profile: Profile) -> BrowserContext:
        """
        Восстановление сессии из сохраненного состояния
        
        Args:
            session_id: ID сессии
            profile: Объект профиля с сохраненными данными
        """
        
        context_id = f"profile_{profile.id}_{session_id}"
        
        # Load context from saved state
        context = await browser_manager.load_context(
            context_id=context_id,
            profile_data={
                'fingerprint': profile.fingerprint,
                'proxy_url': profile.proxy_url,
                'cookies': profile.cookies,
                'local_storage': profile.local_storage
            }
        )
        
        logger.info(f"Session restored: {session_id}")
        
        return context
    
    async def manual_control_session(
        self,
        session_id: str,
        action: str,
        params: Optional[Dict] = None
    ) -> Dict:
        """
        Ручное управление сессией через WebSocket
        
        Args:
            session_id: ID сессии
            action: Действие (pause, resume, input_code, screenshot)
            params: Параметры действия
        """
        
        session = self.active_sessions.get(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        logger.info(f"Manual control: {action} for session {session_id}")
        
        if action == 'pause':
            session.paused = True
            return {'status': 'paused'}
        
        elif action == 'resume':
            session.paused = False
            return {'status': 'resumed'}
        
        elif action == 'input_code':
            # Handle manual code input (SMS, 3DS)
            code = params.get('code')
            session.manual_input = code
            session.waiting_for_input = False
            
            return {'status': 'code_received', 'code': code}
        
        elif action == 'screenshot':
            # Take screenshot
            page = session.context.pages[0] if session.context.pages else None
            if page:
                screenshot_path = f"./storage/screenshots/{session_id}_{datetime.utcnow().timestamp()}.png"
                await page.screenshot(path=screenshot_path)
                return {'status': 'success', 'screenshot_path': screenshot_path}
        
        return {'status': 'unknown_action'}
    
    async def close_session(self, session_id: str, save: bool = True):
        """
        Закрытие сессии
        
        Args:
            session_id: ID сессии
            save: Сохранить состояние перед закрытием
        """
        
        session = self.active_sessions.get(session_id)
        if not session:
            return
        
        if save:
            await self.save_session_state(session_id)
        
        context_id = f"profile_{session.profile.id}_{session_id}"
        await browser_manager.close_context(context_id, save=save)
        
        del self.active_sessions[session_id]
        
        logger.info(f"Session closed: {session_id}")


class SessionContext:
    """Контекст активной сессии"""
    
    def __init__(
        self,
        session_id: str,
        profile: Profile,
        context: BrowserContext,
        config: Dict
    ):
        self.session_id = session_id
        self.profile = profile
        self.context = context
        self.config = config
        
        self.paused = False
        self.waiting_for_input = False
        self.manual_input = None
        
        self.created_at = datetime.utcnow()
        self.last_activity = datetime.utcnow()


# Global orchestrator instance
orchestrator = ProfileOrchestrator()
