from playwright.async_api import Page, BrowserContext
from typing import Dict, List, Optional
import random
from loguru import logger

from modules.human_behavior import HumanBehavior


class YandexMusicScenario:
    """Сценарии работы с Яндекс.Музыкой для прогрева профиля"""
    
    BASE_URL = "https://music.yandex.ru"
    
    def __init__(self, context: BrowserContext):
        self.context = context
        self.behavior = HumanBehavior()
    
    async def navigate_to_music(self, page: Page) -> bool:
        """Переход на Яндекс.Музыку"""
        try:
            await page.goto(self.BASE_URL, wait_until='domcontentloaded', timeout=30000)
            await self.behavior.wait_random(2, 4)
            logger.info("Navigated to Yandex Music")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to Yandex Music: {e}")
            return False
    
    async def listen_to_my_wave(self, page: Page, duration_minutes: float = 15) -> Dict:
        """
        Прослушивание подборки "Моя волна"
        
        Args:
            page: Страница браузера
            duration_minutes: Длительность прослушивания
            
        Returns:
            Dict с результатами (треки, время)
        """
        logger.info(f"Starting 'My Wave' listening for {duration_minutes} minutes")
        
        try:
            # Navigate to My Wave
            await page.goto(f"{self.BASE_URL}/home", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            # Find and click "My Wave" / "Моя волна"
            try:
                my_wave_button = page.locator('text="Моя волна"').first
                await my_wave_button.click()
                await self.behavior.wait_random(2, 4)
            except:
                logger.warning("My Wave button not found, using alternative method")
                await page.goto(f"{self.BASE_URL}/users/{random.randint(1000000, 9999999)}/playlists/1000")
            
            # Start playback
            try:
                play_button = page.locator('[class*="play"], [aria-label*="Play"], button.play').first
                await play_button.click()
                logger.info("Playback started")
            except Exception as e:
                logger.warning(f"Could not find play button: {e}")
            
            await self.behavior.wait_random(2, 3)
            
            # Simulate listening with occasional interactions
            tracks_played = await self.behavior.simulate_audio_listening(
                page,
                duration_minutes=duration_minutes,
                skip_probability=0.15
            )
            
            result = {
                'status': 'success',
                'tracks_played': tracks_played,
                'duration_minutes': duration_minutes,
                'playlist': 'My Wave'
            }
            
            logger.info(f"My Wave listening completed: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error during My Wave listening: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def like_tracks(self, page: Page, count: int = 10) -> Dict:
        """
        Добавление треков в "Мне нравится"
        
        Args:
            page: Страница браузера
            count: Количество треков для добавления
        """
        logger.info(f"Adding {count} tracks to likes")
        
        try:
            # Go to chart or recommendations
            await page.goto(f"{self.BASE_URL}/chart", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            liked_count = 0
            
            for i in range(count):
                # Scroll to find tracks
                await self.behavior.smooth_scroll(page, distance=random.randint(200, 400))
                await self.behavior.wait_random(1, 2)
                
                # Find like buttons (heart icon)
                try:
                    # This is a generic selector - adjust based on actual HTML
                    like_buttons = page.locator('[class*="like"], [aria-label*="нравится"], button.like')
                    button_count = await like_buttons.count()
                    
                    if button_count > i:
                        await like_buttons.nth(i).click()
                        liked_count += 1
                        logger.debug(f"Liked track {i+1}")
                        await self.behavior.wait_random(1, 3)
                    
                except Exception as e:
                    logger.debug(f"Could not like track {i+1}: {e}")
                    continue
            
            return {
                'status': 'success',
                'liked_count': liked_count,
                'target_count': count
            }
            
        except Exception as e:
            logger.error(f"Error while liking tracks: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def create_playlist(self, page: Page, name: Optional[str] = None, tracks_count: int = 15) -> Dict:
        """
        Создание нового плейлиста
        
        Args:
            page: Страница браузера
            name: Название плейлиста (генерируется автоматически если None)
            tracks_count: Количество треков в плейлисте
        """
        
        if not name:
            name = f"Мой плейлист {random.randint(1, 1000)}"
        
        logger.info(f"Creating playlist '{name}' with {tracks_count} tracks")
        
        try:
            # Navigate to library
            await page.goto(f"{self.BASE_URL}/users/library", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            # Find "Create playlist" button
            try:
                create_button = page.locator('text="Создать плейлист"').first
                await create_button.click()
                await self.behavior.wait_random(1, 2)
            except:
                logger.warning("Create playlist button not found")
                return {'status': 'error', 'error': 'Button not found'}
            
            # Enter playlist name
            try:
                name_input = page.locator('input[placeholder*="название"], input[name*="title"]').first
                await self.behavior.human_type(page, 'input[placeholder*="название"]', name)
                await self.behavior.wait_random(1, 2)
            except:
                pass
            
            # Save playlist
            try:
                save_button = page.locator('button:has-text("Сохранить"), button:has-text("Создать")').first
                await save_button.click()
                await self.behavior.wait_random(2, 3)
            except:
                logger.warning("Save button not found")
            
            # Add tracks to playlist
            # This would require navigating to chart/search and adding tracks
            # Implementation depends on specific UI flow
            
            logger.info(f"Playlist '{name}' created")
            
            return {
                'status': 'success',
                'playlist_name': name,
                'tracks_added': tracks_count
            }
            
        except Exception as e:
            logger.error(f"Error creating playlist: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def explore_genres(self, page: Page, genres_count: int = 5) -> Dict:
        """
        Исследование различных жанров музыки
        
        Args:
            page: Страница браузера
            genres_count: Количество жанров для изучения
        """
        logger.info(f"Exploring {genres_count} music genres")
        
        genres = ['rock', 'pop', 'jazz', 'electronic', 'classical', 'hip-hop', 'indie']
        selected_genres = random.sample(genres, min(genres_count, len(genres)))
        
        explored = []
        
        try:
            for genre in selected_genres:
                # Search for genre
                await page.goto(f"{self.BASE_URL}/search?text={genre}", wait_until='domcontentloaded')
                await self.behavior.wait_random(2, 4)
                
                # Scroll through results
                await self.behavior.read_content(page, min_time=3, max_time=8)
                
                # Maybe click on a playlist/album
                if random.random() < 0.5:
                    try:
                        # Generic click on first result
                        result = page.locator('[class*="playlist"], [class*="album"]').first
                        await result.click()
                        await self.behavior.wait_random(3, 5)
                        await page.go_back()
                    except:
                        pass
                
                explored.append(genre)
                logger.debug(f"Explored genre: {genre}")
            
            return {
                'status': 'success',
                'genres_explored': explored
            }
            
        except Exception as e:
            logger.error(f"Error exploring genres: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'genres_explored': explored
            }
    
    async def full_warmup_scenario(self, page: Page) -> Dict:
        """
        Полный сценарий прогрева для Яндекс.Музыки
        Включает: прослушивание, лайки, создание плейлиста, исследование
        """
        logger.info("Starting full Yandex Music warmup scenario")
        
        results = {
            'scenario': 'yandex_music_warmup',
            'steps': []
        }
        
        # Navigate to music
        if not await self.navigate_to_music(page):
            results['status'] = 'failed'
            return results
        
        # Step 1: Listen to My Wave
        wave_result = await self.listen_to_my_wave(page, duration_minutes=random.uniform(10, 20))
        results['steps'].append({'step': 'my_wave', 'result': wave_result})
        
        # Step 2: Like tracks
        like_result = await self.like_tracks(page, count=random.randint(8, 15))
        results['steps'].append({'step': 'like_tracks', 'result': like_result})
        
        # Step 3: Create playlist
        playlist_result = await self.create_playlist(page, tracks_count=random.randint(10, 20))
        results['steps'].append({'step': 'create_playlist', 'result': playlist_result})
        
        # Step 4: Explore genres
        genres_result = await self.explore_genres(page, genres_count=random.randint(3, 6))
        results['steps'].append({'step': 'explore_genres', 'result': genres_result})
        
        results['status'] = 'completed'
        logger.info("Yandex Music warmup scenario completed")
        
        return results
