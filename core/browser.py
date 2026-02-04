from playwright.async_api import async_playwright, Browser, BrowserContext, Page
from playwright_stealth import stealth_async
from typing import Optional, Dict, Any, List
import random
import asyncio
import json
from pathlib import Path
from loguru import logger

from core.config import settings


class BrowserManager:
    """Менеджер браузерных контекстов с анти-детект функционалом"""
    
    def __init__(self):
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.active_contexts: Dict[str, BrowserContext] = {}
        
    async def initialize(self):
        """Инициализация Playwright"""
        self.playwright = await async_playwright().start()
        
        # Launch browser with anti-detection args
        self.browser = await self.playwright.chromium.launch(
            headless=settings.HEADLESS,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage',
                '--disable-web-security',
                '--disable-features=IsolateOrigins,site-per-process',
                '--no-sandbox',
                '--disable-setuid-sandbox',
                '--disable-infobars',
                '--window-position=0,0',
                '--ignore-certificate-errors',
                '--ignore-certificate-errors-spki-list',
                '--disable-background-timer-throttling',
                '--disable-backgrounding-occluded-windows',
                '--disable-renderer-backgrounding'
            ]
        )
        logger.info("Browser initialized successfully")
        
    async def shutdown(self):
        """Остановка браузера"""
        for context_id in list(self.active_contexts.keys()):
            await self.close_context(context_id)
            
        if self.browser:
            await self.browser.close()
        if self.playwright:
            await self.playwright.stop()
        logger.info("Browser shutdown completed")
    
    def _generate_fingerprint(self) -> Dict[str, Any]:
        """Генерация уникального fingerprint для контекста"""
        
        # Random viewport sizes (desktop)
        viewports = [
            {'width': 1920, 'height': 1080},
            {'width': 1366, 'height': 768},
            {'width': 1536, 'height': 864},
            {'width': 1440, 'height': 900},
            {'width': 1600, 'height': 900},
        ]
        
        # User agents (recent Chrome on Windows/Mac)
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        # Locales
        locales = ['ru-RU', 'en-US', 'ru-KZ']
        timezones = ['Europe/Moscow', 'Asia/Bishkek', 'Asia/Almaty']
        
        return {
            'viewport': random.choice(viewports),
            'user_agent': random.choice(user_agents),
            'locale': random.choice(locales),
            'timezone_id': random.choice(timezones),
            'device_scale_factor': random.choice([1, 1.25, 1.5, 2]),
            'has_touch': False,
            'is_mobile': False
        }
    
    async def create_context(
        self,
        context_id: str,
        proxy: Optional[str] = None,
        fingerprint: Optional[Dict] = None,
        persistent: bool = True,
        storage_state: Optional[Dict] = None
    ) -> BrowserContext:
        """
        Создание нового браузерного контекста
        
        Args:
            context_id: Уникальный идентификатор контекста
            proxy: URL прокси-сервера
            fingerprint: Параметры fingerprint (если None - генерируется автоматически)
            persistent: Сохранять ли контекст на диск
            storage_state: Предзагруженное состояние (cookies, localStorage)
        """
        
        if not fingerprint:
            fingerprint = self._generate_fingerprint()
        
        # Context options
        context_options = {
            'viewport': fingerprint['viewport'],
            'user_agent': fingerprint['user_agent'],
            'locale': fingerprint['locale'],
            'timezone_id': fingerprint['timezone_id'],
            'device_scale_factor': fingerprint.get('device_scale_factor', 1),
            'has_touch': fingerprint.get('has_touch', False),
            'is_mobile': fingerprint.get('is_mobile', False),
            'permissions': ['geolocation', 'notifications'],
            'accept_downloads': True,
            'ignore_https_errors': True
        }
        
        # Add proxy if provided
        if proxy:
            # Parse proxy URL: http://user:pass@host:port
            context_options['proxy'] = {
                'server': proxy
            }
        
        # Add storage state if provided
        if storage_state:
            context_options['storage_state'] = storage_state
        
        # Create persistent context if needed
        if persistent:
            context_path = settings.CONTEXT_STORAGE_PATH / context_id
            context_path.mkdir(parents=True, exist_ok=True)
            
            # Save fingerprint
            with open(context_path / 'fingerprint.json', 'w') as f:
                json.dump(fingerprint, f, indent=2)
        
        # Create context
        context = await self.browser.new_context(**context_options)
        
        # Apply stealth scripts to hide automation
        await self._apply_stealth_scripts(context)
        
        self.active_contexts[context_id] = context
        logger.info(f"Context created: {context_id} with proxy: {proxy}")
        
        return context
    
    async def _apply_stealth_scripts(self, context: BrowserContext):
        """Применение анти-детект скриптов к контексту"""
        
        # Remove webdriver flag
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false,
            });
        """)
        
        # Mock plugins
        await context.add_init_script("""
            Object.defineProperty(navigator, 'plugins', {
                get: () => [1, 2, 3, 4, 5],
            });
        """)
        
        # Mock languages
        await context.add_init_script("""
            Object.defineProperty(navigator, 'languages', {
                get: () => ['ru-RU', 'ru', 'en-US', 'en'],
            });
        """)
        
        # Chrome runtime
        await context.add_init_script("""
            window.chrome = {
                runtime: {},
            };
        """)
        
        # Permissions
        await context.add_init_script("""
            const originalQuery = window.navigator.permissions.query;
            window.navigator.permissions.query = (parameters) => (
                parameters.name === 'notifications' ?
                    Promise.resolve({ state: Notification.permission }) :
                    originalQuery(parameters)
            );
        """)
    
    async def load_context(self, context_id: str, profile_data: Dict) -> BrowserContext:
        """
        Загрузка сохраненного контекста из базы
        
        Args:
            context_id: ID контекста
            profile_data: Данные профиля из БД (cookies, localStorage, fingerprint, proxy)
        """
        
        # Load fingerprint
        fingerprint = profile_data.get('fingerprint')
        
        # Prepare storage state
        storage_state = None
        if profile_data.get('cookies'):
            storage_state = {
                'cookies': profile_data['cookies'],
                'origins': []
            }
            
            # Add localStorage if available
            if profile_data.get('local_storage'):
                for origin, data in profile_data['local_storage'].items():
                    storage_state['origins'].append({
                        'origin': origin,
                        'localStorage': [{'name': k, 'value': v} for k, v in data.items()]
                    })
        
        return await self.create_context(
            context_id=context_id,
            proxy=profile_data.get('proxy_url'),
            fingerprint=fingerprint,
            storage_state=storage_state,
            persistent=True
        )
    
    async def save_context(self, context_id: str) -> Dict[str, Any]:
        """
        Сохранение текущего состояния контекста
        
        Returns:
            Dict with cookies, localStorage, sessionStorage
        """
        
        context = self.active_contexts.get(context_id)
        if not context:
            raise ValueError(f"Context {context_id} not found")
        
        # Get cookies
        cookies = await context.cookies()
        
        # Get storage state
        storage_state = await context.storage_state()
        
        # Extract localStorage per origin
        local_storage = {}
        for origin_data in storage_state.get('origins', []):
            origin = origin_data['origin']
            local_storage[origin] = {
                item['name']: item['value']
                for item in origin_data.get('localStorage', [])
            }
        
        return {
            'cookies': cookies,
            'local_storage': local_storage,
            'storage_state': storage_state
        }
    
    async def close_context(self, context_id: str, save: bool = True) -> Optional[Dict]:
        """Закрытие контекста с опциональным сохранением"""
        
        context = self.active_contexts.get(context_id)
        if not context:
            return None
        
        saved_state = None
        if save:
            saved_state = await self.save_context(context_id)
        
        await context.close()
        del self.active_contexts[context_id]
        
        logger.info(f"Context closed: {context_id}")
        return saved_state
    
    def get_context(self, context_id: str) -> Optional[BrowserContext]:
        """Получение активного контекста"""
        return self.active_contexts.get(context_id)


# Global browser manager instance
browser_manager = BrowserManager()
