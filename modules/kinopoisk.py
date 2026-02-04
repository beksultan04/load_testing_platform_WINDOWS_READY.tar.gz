from playwright.async_api import Page, BrowserContext
from typing import Dict, List, Optional
import random
from loguru import logger

from modules.human_behavior import HumanBehavior


class KinopoiskScenario:
    """Сценарии работы с Кинопоиском для прогрева профиля"""
    
    BASE_URL = "https://www.kinopoisk.ru"
    
    def __init__(self, context: BrowserContext):
        self.context = context
        self.behavior = HumanBehavior()
    
    async def navigate_to_kinopoisk(self, page: Page) -> bool:
        """Переход на Кинопоиск"""
        try:
            await page.goto(self.BASE_URL, wait_until='domcontentloaded', timeout=30000)
            await self.behavior.wait_random(2, 4)
            logger.info("Navigated to Kinopoisk")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to Kinopoisk: {e}")
            return False
    
    async def watch_trailers(self, page: Page, count: int = 3) -> Dict:
        """
        Просмотр трейлеров фильмов
        
        Args:
            page: Страница браузера
            count: Количество трейлеров
        """
        logger.info(f"Watching {count} trailers")
        
        watched = []
        
        try:
            # Navigate to popular movies
            await page.goto(f"{self.BASE_URL}/lists/movies/popular/", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            # Find movie cards
            for i in range(count):
                # Scroll to find movies
                await self.behavior.smooth_scroll(page, distance=random.randint(300, 600))
                await self.behavior.wait_random(1, 2)
                
                try:
                    # Click on movie (adjust selector based on actual HTML)
                    movies = page.locator('[class*="styles_root"], [data-tid="card"], .item')
                    movie_count = await movies.count()
                    
                    if movie_count > i:
                        movie = movies.nth(random.randint(0, min(movie_count - 1, i + 5)))
                        
                        # Get movie title if possible
                        try:
                            title = await movie.locator('[class*="title"], h3, a').first.inner_text()
                        except:
                            title = f"Movie {i+1}"
                        
                        await movie.click()
                        await self.behavior.wait_random(3, 5)
                        
                        # Look for trailer button
                        try:
                            trailer_button = page.locator('text="Трейлер", [class*="trailer"], button:has-text("Смотреть")').first
                            await trailer_button.click(timeout=5000)
                            await self.behavior.wait_random(2, 3)
                            
                            # Watch trailer for 30-90 seconds
                            watch_duration = random.uniform(30, 90)
                            logger.debug(f"Watching trailer for {watch_duration}s")
                            await self.behavior.simulate_video_watching(page, duration_minutes=watch_duration/60)
                            
                            # Close trailer
                            try:
                                close_button = page.locator('[class*="close"], button[aria-label*="закрыть"]').first
                                await close_button.click()
                            except:
                                await page.keyboard.press('Escape')
                            
                            watched.append(title)
                            
                        except Exception as e:
                            logger.debug(f"No trailer found for {title}: {e}")
                        
                        # Go back to list
                        await page.go_back()
                        await self.behavior.wait_random(2, 3)
                        
                except Exception as e:
                    logger.debug(f"Error watching trailer {i+1}: {e}")
                    continue
            
            return {
                'status': 'success',
                'trailers_watched': len(watched),
                'titles': watched
            }
            
        except Exception as e:
            logger.error(f"Error during trailer watching: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'trailers_watched': len(watched)
            }
    
    async def add_to_watchlist(self, page: Page, count: int = 5) -> Dict:
        """
        Добавление фильмов в список "Буду смотреть"
        
        Args:
            page: Страница браузера
            count: Количество фильмов
        """
        logger.info(f"Adding {count} movies to watchlist")
        
        added = []
        
        try:
            # Navigate to recommendations or top movies
            await page.goto(f"{self.BASE_URL}/lists/movies/top250/", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            for i in range(count):
                await self.behavior.smooth_scroll(page, distance=random.randint(400, 800))
                await self.behavior.wait_random(1, 2)
                
                try:
                    # Click on movie
                    movies = page.locator('[class*="styles_root"], [data-tid="card"], .item')
                    movie_count = await movies.count()
                    
                    if movie_count > i:
                        movie = movies.nth(random.randint(i, min(movie_count - 1, i + 10)))
                        
                        try:
                            title = await movie.locator('[class*="title"], h3, a').first.inner_text()
                        except:
                            title = f"Movie {i+1}"
                        
                        await movie.click()
                        await self.behavior.wait_random(3, 4)
                        
                        # Find and click "Will watch" button
                        try:
                            # Look for bookmark/watchlist button
                            watchlist_btn = page.locator(
                                'button:has-text("Буду смотреть"), '
                                '[aria-label*="Буду смотреть"], '
                                '[class*="watchlist"], '
                                'button[data-tid*="watchlist"]'
                            ).first
                            
                            await watchlist_btn.click(timeout=5000)
                            await self.behavior.wait_random(1, 2)
                            
                            added.append(title)
                            logger.debug(f"Added to watchlist: {title}")
                            
                        except Exception as e:
                            logger.debug(f"Could not add {title} to watchlist: {e}")
                        
                        # Go back
                        await page.go_back()
                        await self.behavior.wait_random(2, 3)
                        
                except Exception as e:
                    logger.debug(f"Error adding movie {i+1}: {e}")
                    continue
            
            return {
                'status': 'success',
                'added_count': len(added),
                'titles': added
            }
            
        except Exception as e:
            logger.error(f"Error adding to watchlist: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'added_count': len(added)
            }
    
    async def watch_series_episodes(self, page: Page, episodes_count: int = 3) -> Dict:
        """
        Фоновый запуск серий сериала
        
        Args:
            page: Страница браузера
            episodes_count: Количество серий (3-5 рекомендуется)
        """
        logger.info(f"Watching {episodes_count} series episodes")
        
        try:
            # Navigate to series section
            await page.goto(f"{self.BASE_URL}/series/", wait_until='domcontentloaded')
            await self.behavior.wait_random(2, 3)
            
            # Find a series
            await self.behavior.smooth_scroll(page, distance=random.randint(300, 600))
            
            try:
                series_cards = page.locator('[class*="styles_root"], [data-tid="card"], .item')
                series = series_cards.first
                
                series_title = "Series"
                try:
                    series_title = await series.locator('[class*="title"], h3, a').first.inner_text()
                except:
                    pass
                
                await series.click()
                await self.behavior.wait_random(3, 5)
                
                logger.info(f"Selected series: {series_title}")
                
            except Exception as e:
                logger.warning(f"Could not select series: {e}")
                return {'status': 'error', 'error': 'Could not find series'}
            
            episodes_watched = 0
            
            # Watch episodes
            for ep in range(episodes_count):
                try:
                    # Find play button or episode
                    play_button = page.locator(
                        'button:has-text("Смотреть"), '
                        '[class*="play"], '
                        'button[aria-label*="Play"]'
                    ).first
                    
                    await play_button.click(timeout=10000)
                    await self.behavior.wait_random(3, 5)
                    
                    # Watch episode for 15-25 minutes (simulated)
                    episode_duration = random.uniform(15, 25)
                    logger.info(f"Watching episode {ep+1} for {episode_duration:.1f} minutes")
                    
                    await self.behavior.simulate_video_watching(
                        page,
                        duration_minutes=episode_duration,
                        interaction_probability=0.2
                    )
                    
                    episodes_watched += 1
                    
                    # Try to find next episode button
                    try:
                        next_button = page.locator(
                            'button:has-text("Следующая серия"), '
                            '[class*="next"], '
                            'button[aria-label*="Next"]'
                        ).first
                        await next_button.click(timeout=5000)
                        await self.behavior.wait_random(3, 5)
                    except:
                        logger.debug("No next episode button found")
                        break
                    
                except Exception as e:
                    logger.error(f"Error watching episode {ep+1}: {e}")
                    break
            
            return {
                'status': 'success',
                'series_title': series_title,
                'episodes_watched': episodes_watched,
                'target_episodes': episodes_count
            }
            
        except Exception as e:
            logger.error(f"Error during series watching: {e}")
            return {
                'status': 'error',
                'error': str(e)
            }
    
    async def full_warmup_scenario(self, page: Page) -> Dict:
        """
        Полный сценарий прогрева для Кинопоиска
        """
        logger.info("Starting full Kinopoisk warmup scenario")
        
        results = {
            'scenario': 'kinopoisk_warmup',
            'steps': []
        }
        
        # Navigate
        if not await self.navigate_to_kinopoisk(page):
            results['status'] = 'failed'
            return results
        
        # Step 1: Watch trailers
        trailers_result = await self.watch_trailers(page, count=random.randint(2, 4))
        results['steps'].append({'step': 'watch_trailers', 'result': trailers_result})
        
        # Step 2: Add to watchlist
        watchlist_result = await self.add_to_watchlist(page, count=random.randint(4, 7))
        results['steps'].append({'step': 'add_to_watchlist', 'result': watchlist_result})
        
        # Step 3: Watch series episodes
        series_result = await self.watch_series_episodes(page, episodes_count=random.randint(3, 5))
        results['steps'].append({'step': 'watch_series', 'result': series_result})
        
        results['status'] = 'completed'
        logger.info("Kinopoisk warmup scenario completed")
        
        return results
