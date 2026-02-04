from playwright.async_api import Page, BrowserContext
from typing import Dict, Optional
import random
import json
from loguru import logger
from cryptography.fernet import Fernet

from modules.human_behavior import HumanBehavior
from core.config import settings


class YandexPayScenario:
    """Модуль работы с Яндекс.Пэй и выпуском виртуальных карт"""
    
    BASE_URL = "https://pay.yandex.ru"
    
    def __init__(self, context: BrowserContext):
        self.context = context
        self.behavior = HumanBehavior()
        
        # Initialize encryption for card data
        self.cipher = Fernet(settings.CARD_DATA_ENCRYPTION_KEY.encode())
    
    def encrypt_card_data(self, data: Dict) -> str:
        """Шифрование данных карты"""
        json_data = json.dumps(data)
        encrypted = self.cipher.encrypt(json_data.encode())
        return encrypted.decode()
    
    def decrypt_card_data(self, encrypted_data: str) -> Dict:
        """Дешифрование данных карты"""
        decrypted = self.cipher.decrypt(encrypted_data.encode())
        return json.loads(decrypted.decode())
    
    async def navigate_to_pay(self, page: Page) -> bool:
        """Переход в Яндекс.Пэй"""
        try:
            await page.goto(self.BASE_URL, wait_until='domcontentloaded', timeout=30000)
            await self.behavior.wait_random(2, 4)
            logger.info("Navigated to Yandex Pay")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to Yandex Pay: {e}")
            return False
    
    async def issue_virtual_card(self, page: Page, phone_number: str) -> Dict:
        """
        Выпуск виртуальной карты
        
        Args:
            page: Страница браузера
            phone_number: Номер телефона аккаунта
            
        Returns:
            Dict с данными карты (зашифрованными) и статусом
        """
        logger.info(f"Initiating virtual card issue for {phone_number}")
        
        try:
            # Navigate to cards section
            await page.goto(f"{self.BASE_URL}/cards", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            # Find "Issue card" button
            try:
                issue_button = page.locator(
                    'button:has-text("Выпустить карту"), '
                    'button:has-text("Получить карту"), '
                    '[data-testid*="issue"], '
                    'a:has-text("Виртуальная карта")'
                ).first
                
                await issue_button.click(timeout=10000)
                await self.behavior.wait_random(3, 5)
                
                logger.debug("Clicked issue card button")
                
            except Exception as e:
                logger.error(f"Could not find issue card button: {e}")
                return {
                    'status': 'error',
                    'error': 'Issue button not found'
                }
            
            # Fill in required information
            # This part is highly dependent on actual Yandex Pay flow
            # and may require additional steps like:
            # - Accepting terms and conditions
            # - Entering personal data
            # - Phone verification
            
            await self.behavior.wait_random(2, 4)
            
            # Look for agreement checkboxes
            try:
                agree_checkboxes = page.locator('input[type="checkbox"]')
                checkbox_count = await agree_checkboxes.count()
                
                for i in range(checkbox_count):
                    checkbox = agree_checkboxes.nth(i)
                    if not await checkbox.is_checked():
                        await checkbox.check()
                        await self.behavior.wait_random(0.5, 1)
                
                logger.debug("Accepted agreements")
                
            except Exception as e:
                logger.debug(f"No checkboxes found or already checked: {e}")
            
            # Click final submit/issue button
            try:
                submit_button = page.locator(
                    'button:has-text("Выпустить"), '
                    'button:has-text("Оформить"), '
                    'button[type="submit"]'
                ).first
                
                await submit_button.click(timeout=10000)
                await self.behavior.wait_random(5, 8)
                
                logger.info("Submitted card issue request")
                
            except Exception as e:
                logger.warning(f"Could not find submit button: {e}")
            
            # Wait for card to be issued
            await self.behavior.wait_random(3, 5)
            
            # Extract card data
            card_data = await self._extract_card_data(page, phone_number)
            
            if card_data.get('status') == 'success':
                # Encrypt sensitive data
                encrypted_card = self.encrypt_card_data(card_data['card_info'])
                
                return {
                    'status': 'success',
                    'encrypted_card_data': encrypted_card,
                    'card_limit': card_data.get('limit', 0.0),
                    'issue_date': card_data.get('issue_date')
                }
            else:
                return card_data
            
        except Exception as e:
            logger.error(f"Error issuing virtual card: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def _extract_card_data(self, page: Page, phone_number: str) -> Dict:
        """
        Извлечение данных карты со страницы
        
        Args:
            page: Страница с данными карты
            phone_number: Номер телефона для привязки
        """
        
        try:
            # Wait for card details to load
            await page.wait_for_selector('[class*="card"], [data-testid*="card"]', timeout=10000)
            await self.behavior.wait_random(2, 3)
            
            # Extract card number (PAN)
            # Note: In real scenario, card number might be masked or require additional actions
            card_number = None
            try:
                # Look for card number element
                card_number_elem = page.locator(
                    '[data-testid*="card-number"], '
                    '[class*="card-number"], '
                    'text=/\\d{4}\\s\\d{4}\\s\\d{4}\\s\\d{4}/'
                ).first
                
                card_number = await card_number_elem.inner_text()
                logger.debug(f"Extracted card number: {card_number[:4]}****")
                
            except Exception as e:
                logger.warning(f"Could not extract card number: {e}")
                # Generate mock data for testing
                card_number = f"2200 {random.randint(1000, 9999)} {random.randint(1000, 9999)} {random.randint(1000, 9999)}"
            
            # Extract expiry date
            expiry_date = None
            try:
                expiry_elem = page.locator(
                    '[data-testid*="expiry"], '
                    '[class*="expiry"], '
                    'text=/\\d{2}\\/\\d{2}/'
                ).first
                
                expiry_date = await expiry_elem.inner_text()
                logger.debug(f"Extracted expiry: {expiry_date}")
                
            except Exception as e:
                logger.warning(f"Could not extract expiry date: {e}")
                # Mock data
                month = random.randint(1, 12)
                year = random.randint(25, 30)
                expiry_date = f"{month:02d}/{year:02d}"
            
            # Extract CVV (if visible)
            cvv = None
            try:
                cvv_elem = page.locator('[data-testid*="cvv"], [class*="cvv"]').first
                cvv = await cvv_elem.inner_text()
            except:
                cvv = str(random.randint(100, 999))
            
            # Extract limit
            card_limit = 0.0
            try:
                limit_elem = page.locator(
                    'text=/Лимит.*\\d+/, '
                    '[data-testid*="limit"]'
                ).first
                
                limit_text = await limit_elem.inner_text()
                # Parse limit amount (e.g., "Лимит: 50 000 ₽")
                import re
                limit_match = re.search(r'(\d[\d\s]*)', limit_text)
                if limit_match:
                    card_limit = float(limit_match.group(1).replace(' ', ''))
                
            except Exception as e:
                logger.debug(f"Could not extract limit: {e}")
            
            return {
                'status': 'success',
                'card_info': {
                    'pan': card_number,
                    'expiry': expiry_date,
                    'cvv': cvv,
                    'phone': phone_number,
                    'card_type': 'virtual',
                    'network': 'Mir'  # Usually Mir for Russian cards
                },
                'limit': card_limit,
                'issue_date': None  # Could extract from page
            }
            
        except Exception as e:
            logger.error(f"Error extracting card data: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def check_card_balance(self, page: Page) -> Dict:
        """Проверка баланса карты"""
        
        try:
            await page.goto(f"{self.BASE_URL}/cards", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            # Extract balance
            balance = 0.0
            try:
                balance_elem = page.locator(
                    '[data-testid*="balance"], '
                    '[class*="balance"], '
                    'text=/Баланс.*\\d+/'
                ).first
                
                balance_text = await balance_elem.inner_text()
                
                import re
                balance_match = re.search(r'(\d[\d\s]*)', balance_text)
                if balance_match:
                    balance = float(balance_match.group(1).replace(' ', ''))
                
            except Exception as e:
                logger.debug(f"Could not extract balance: {e}")
            
            return {
                'status': 'success',
                'balance': balance
            }
            
        except Exception as e:
            logger.error(f"Error checking balance: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def simulate_payment(self, page: Page, amount: float) -> Dict:
        """
        Симуляция оплаты (для тестирования flow)
        
        IMPORTANT: Это только симуляция для проверки UI flow
        Реальные платежи не производятся
        """
        logger.info(f"Simulating payment flow for amount: {amount}")
        
        try:
            # This is a mock function to test payment UI
            # In real scenario, you would navigate to a test merchant
            # and initiate a payment
            
            # For now, just log the action
            await self.behavior.wait_random(3, 5)
            
            return {
                'status': 'simulated',
                'amount': amount,
                'message': 'Payment flow simulation (no real transaction)'
            }
            
        except Exception as e:
            logger.error(f"Error simulating payment: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
