import random
import asyncio
from typing import Tuple, Optional
from playwright.async_api import Page, Locator
from loguru import logger

from core.config import settings


class HumanBehavior:
    """Модуль имитации человеческого поведения в браузере"""
    
    @staticmethod
    def random_delay(min_delay: Optional[float] = None, max_delay: Optional[float] = None) -> float:
        """Генерация случайной задержки"""
        min_d = min_delay or settings.MIN_ACTION_DELAY
        max_d = max_delay or settings.MAX_ACTION_DELAY
        return random.uniform(min_d, max_d)
    
    @staticmethod
    async def wait_random(min_delay: Optional[float] = None, max_delay: Optional[float] = None):
        """Случайная пауза"""
        delay = HumanBehavior.random_delay(min_delay, max_delay)
        await asyncio.sleep(delay)
    
    @staticmethod
    async def human_type(page: Page, selector: str, text: str, clear_first: bool = True):
        """
        Имитация человеческого ввода текста
        
        Args:
            page: Страница Playwright
            selector: CSS селектор элемента
            text: Текст для ввода
            clear_first: Очистить поле перед вводом
        """
        element = page.locator(selector)
        await element.wait_for(state='visible', timeout=10000)
        
        if clear_first:
            await element.click()
            await page.keyboard.press('Control+A')
            await page.keyboard.press('Backspace')
            await asyncio.sleep(0.1)
        
        # Type with random delays between characters
        for char in text:
            await element.type(char, delay=random.randint(*settings.HUMAN_TYPING_SPEED))
            
            # Random micro-pauses
            if random.random() < 0.1:  # 10% chance
                await asyncio.sleep(random.uniform(0.1, 0.3))
        
        logger.debug(f"Typed '{text}' into {selector}")
    
    @staticmethod
    async def human_click(page: Page, selector: str, delay_before: bool = True):
        """
        Имитация человеческого клика
        
        Args:
            page: Страница Playwright
            selector: CSS селектор элемента
            delay_before: Добавить задержку перед кликом
        """
        if delay_before:
            await HumanBehavior.wait_random(0.5, 1.5)
        
        element = page.locator(selector)
        await element.wait_for(state='visible', timeout=10000)
        
        # Move mouse to element (simulate hover)
        box = await element.bounding_box()
        if box:
            # Random point within element
            x = box['x'] + random.uniform(5, box['width'] - 5)
            y = box['y'] + random.uniform(5, box['height'] - 5)
            
            await page.mouse.move(x, y)
            await asyncio.sleep(random.uniform(0.1, 0.3))
        
        # Click
        await element.click()
        logger.debug(f"Clicked on {selector}")
    
    @staticmethod
    async def smooth_scroll(
        page: Page,
        direction: str = 'down',
        distance: int = None,
        duration: float = None
    ):
        """
        Плавная прокрутка страницы
        
        Args:
            page: Страница Playwright
            direction: 'down', 'up', 'to_bottom', 'to_top'
            distance: Расстояние прокрутки в пикселях (если не указано - рандомное)
            duration: Длительность прокрутки в секундах
        """
        
        if direction == 'to_bottom':
            await page.evaluate('window.scrollTo({ top: document.body.scrollHeight, behavior: "smooth" })')
            await asyncio.sleep(random.uniform(1.5, 3.0))
            return
        
        if direction == 'to_top':
            await page.evaluate('window.scrollTo({ top: 0, behavior: "smooth" })')
            await asyncio.sleep(random.uniform(1.0, 2.0))
            return
        
        # Random scroll distance
        if not distance:
            distance = random.randint(300, 800)
        
        if direction == 'up':
            distance = -distance
        
        # Random duration
        if not duration:
            duration = random.uniform(0.5, 1.5)
        
        # Smooth scroll in steps
        steps = random.randint(10, 20)
        step_distance = distance / steps
        step_delay = duration / steps
        
        for _ in range(steps):
            await page.evaluate(f'window.scrollBy({{ top: {step_distance}, behavior: "auto" }})')
            await asyncio.sleep(step_delay)
            
            # Random micro-pauses
            if random.random() < 0.15:
                await asyncio.sleep(random.uniform(0.1, 0.3))
        
        logger.debug(f"Scrolled {direction} by {distance}px")
    
    @staticmethod
    async def read_content(page: Page, min_time: float = 3.0, max_time: float = 10.0):
        """
        Имитация чтения контента (прокрутка + паузы)
        
        Args:
            page: Страница Playwright
            min_time: Минимальное время чтения
            max_time: Максимальное время чтения
        """
        total_time = random.uniform(min_time, max_time)
        elapsed = 0
        
        while elapsed < total_time:
            # Scroll down a bit
            await HumanBehavior.smooth_scroll(page, direction='down', distance=random.randint(200, 500))
            
            # Pause to "read"
            pause = random.uniform(2, 5)
            await asyncio.sleep(pause)
            elapsed += pause
            
            # Sometimes scroll up
            if random.random() < 0.2:
                await HumanBehavior.smooth_scroll(page, direction='up', distance=random.randint(100, 300))
                await asyncio.sleep(random.uniform(1, 2))
        
        logger.debug(f"Content reading simulation completed ({total_time:.1f}s)")
    
    @staticmethod
    async def random_mouse_movement(page: Page, count: int = 3):
        """Случайные движения мышью для имитации активности"""
        
        viewport = page.viewport_size
        
        for _ in range(count):
            x = random.randint(100, viewport['width'] - 100)
            y = random.randint(100, viewport['height'] - 100)
            
            await page.mouse.move(x, y)
            await asyncio.sleep(random.uniform(0.3, 0.8))
    
    @staticmethod
    async def simulate_video_watching(
        page: Page,
        duration_minutes: float,
        interaction_probability: float = 0.3
    ):
        """
        Имитация просмотра видео
        
        Args:
            page: Страница Playwright
            duration_minutes: Длительность просмотра в минутах
            interaction_probability: Вероятность взаимодействия (пауза, перемотка)
        """
        total_seconds = duration_minutes * 60
        elapsed = 0
        
        logger.info(f"Starting video watching simulation for {duration_minutes} minutes")
        
        while elapsed < total_seconds:
            # Wait random interval
            wait_time = random.uniform(30, 120)  # 30-120 seconds
            await asyncio.sleep(wait_time)
            elapsed += wait_time
            
            # Random interactions
            if random.random() < interaction_probability:
                action = random.choice(['pause', 'seek', 'volume', 'fullscreen', 'mouse_move'])
                
                if action == 'pause':
                    # Pause video
                    logger.debug("Pausing video")
                    await asyncio.sleep(random.uniform(3, 10))
                    logger.debug("Resuming video")
                
                elif action == 'seek':
                    # Simulate seeking
                    logger.debug("Seeking in video")
                    await asyncio.sleep(random.uniform(1, 2))
                
                elif action == 'mouse_move':
                    await HumanBehavior.random_mouse_movement(page, count=2)
        
        logger.info(f"Video watching simulation completed ({elapsed/60:.1f} minutes)")
    
    @staticmethod
    async def simulate_audio_listening(
        page: Page,
        duration_minutes: float,
        skip_probability: float = 0.15
    ):
        """
        Имитация прослушивания аудио/музыки
        
        Args:
            page: Страница Playwright
            duration_minutes: Длительность прослушивания
            skip_probability: Вероятность пропуска трека
        """
        total_seconds = duration_minutes * 60
        elapsed = 0
        tracks_played = 0
        
        logger.info(f"Starting audio listening simulation for {duration_minutes} minutes")
        
        while elapsed < total_seconds:
            # Average track duration 3-5 minutes
            track_duration = random.uniform(180, 300)
            
            # Sometimes skip track early
            if random.random() < skip_probability:
                actual_duration = random.uniform(30, 120)
                logger.debug(f"Skipping track after {actual_duration}s")
            else:
                actual_duration = track_duration
            
            await asyncio.sleep(actual_duration)
            elapsed += actual_duration
            tracks_played += 1
            
            # Small pause between tracks
            await asyncio.sleep(random.uniform(0.5, 2))
        
        logger.info(f"Audio listening completed: {tracks_played} tracks, {elapsed/60:.1f} minutes")
        return tracks_played
    
    @staticmethod
    async def browse_catalog(
        page: Page,
        items_count: int = 10,
        click_probability: float = 0.4
    ):
        """
        Имитация просмотра каталога товаров/контента
        
        Args:
            page: Страница Playwright
            items_count: Количество элементов для просмотра
            click_probability: Вероятность клика по элементу
        """
        
        for i in range(items_count):
            # Scroll to next item
            await HumanBehavior.smooth_scroll(page, distance=random.randint(300, 600))
            
            # Pause to "look"
            await asyncio.sleep(random.uniform(1, 3))
            
            # Sometimes click on item
            if random.random() < click_probability:
                logger.debug(f"Would click on item {i+1}")
                # Here you would implement actual click logic based on page structure
                await HumanBehavior.wait_random(2, 4)
                
                # Go back
                await page.go_back()
                await asyncio.sleep(random.uniform(1, 2))
        
        logger.debug(f"Catalog browsing completed: {items_count} items")
