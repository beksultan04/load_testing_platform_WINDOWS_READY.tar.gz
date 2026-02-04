from playwright.async_api import Page, BrowserContext
from typing import Dict, List, Optional
import random
from loguru import logger

from modules.human_behavior import HumanBehavior


class YandexMarketScenario:
    """Сценарии работы с Яндекс.Маркет"""
    
    BASE_URL = "https://market.yandex.ru"
    
    def __init__(self, context: BrowserContext):
        self.context = context
        self.behavior = HumanBehavior()
    
    async def navigate_to_market(self, page: Page) -> bool:
        """Переход на Яндекс.Маркет"""
        try:
            await page.goto(self.BASE_URL, wait_until='domcontentloaded', timeout=30000)
            await self.behavior.wait_random(2, 4)
            logger.info("Navigated to Yandex Market")
            return True
        except Exception as e:
            logger.error(f"Failed to navigate to Yandex Market: {e}")
            return False
    
    async def search_products(self, page: Page, queries: Optional[List[str]] = None) -> Dict:
        """
        Поиск товаров по ключевым словам
        
        Args:
            page: Страница браузера
            queries: Список поисковых запросов (генерируется автоматически если None)
        """
        
        if not queries:
            # Default product categories to search
            queries = random.sample([
                'наушники',
                'смартфон',
                'ноутбук',
                'умные часы',
                'powerbank',
                'беспроводная мышь',
                'клавиатура',
                'монитор',
                'планшет',
                'фитнес браслет'
            ], k=random.randint(3, 5))
        
        logger.info(f"Searching for products: {queries}")
        
        searched = []
        
        try:
            for query in queries:
                # Use search box
                try:
                    search_input = page.locator('input[name="text"], input[id*="search"], input[placeholder*="Искать"]').first
                    await search_input.click()
                    await self.behavior.wait_random(0.5, 1)
                    
                    await self.behavior.human_type(page, 'input[name="text"], input[id*="search"]', query)
                    await self.behavior.wait_random(0.5, 1)
                    
                    # Press Enter or click search button
                    await page.keyboard.press('Enter')
                    await self.behavior.wait_random(3, 5)
                    
                    # Scroll through results
                    await self.behavior.read_content(page, min_time=5, max_time=10)
                    
                    searched.append(query)
                    logger.debug(f"Searched for: {query}")
                    
                except Exception as e:
                    logger.debug(f"Error searching for {query}: {e}")
                    continue
            
            return {
                'status': 'success',
                'queries_searched': searched,
                'total_queries': len(queries)
            }
            
        except Exception as e:
            logger.error(f"Error during product search: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'queries_searched': searched
            }
    
    async def view_product_cards(self, page: Page, count: int = 10) -> Dict:
        """
        Просмотр карточек товаров
        
        Args:
            page: Страница браузера
            count: Количество карточек для просмотра
        """
        logger.info(f"Viewing {count} product cards")
        
        viewed = []
        
        try:
            # Make sure we're on a search results or category page
            current_url = page.url
            if 'search' not in current_url and 'catalog' not in current_url:
                await page.goto(f"{self.BASE_URL}/catalog", wait_until='domcontentloaded')
                await self.behavior.wait_random(2, 3)
            
            for i in range(count):
                # Scroll to find products
                await self.behavior.smooth_scroll(page, distance=random.randint(300, 600))
                await self.behavior.wait_random(1, 2)
                
                try:
                    # Find product cards (adjust selectors based on actual HTML)
                    products = page.locator(
                        '[data-zone-name="snippet-cell"], '
                        '[class*="product-card"], '
                        'article'
                    )
                    product_count = await products.count()
                    
                    if product_count > i:
                        product = products.nth(random.randint(i, min(product_count - 1, i + 5)))
                        
                        # Get product title
                        try:
                            title = await product.locator('h3, [class*="title"], a').first.inner_text()
                        except:
                            title = f"Product {i+1}"
                        
                        # Click on product
                        await product.click()
                        await self.behavior.wait_random(3, 5)
                        
                        # Read product details
                        await self.behavior.read_content(page, min_time=5, max_time=12)
                        
                        # Scroll to reviews sometimes
                        if random.random() < 0.3:
                            try:
                                reviews_section = page.locator('text="Отзывы", [id*="reviews"]').first
                                await reviews_section.scroll_into_view_if_needed()
                                await self.behavior.wait_random(2, 4)
                            except:
                                pass
                        
                        viewed.append(title)
                        logger.debug(f"Viewed product: {title}")
                        
                        # Go back
                        await page.go_back()
                        await self.behavior.wait_random(2, 3)
                        
                except Exception as e:
                    logger.debug(f"Error viewing product {i+1}: {e}")
                    continue
            
            return {
                'status': 'success',
                'products_viewed': len(viewed),
                'target_count': count,
                'titles': viewed[:5]  # First 5 titles
            }
            
        except Exception as e:
            logger.error(f"Error viewing product cards: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'products_viewed': len(viewed)
            }
    
    async def add_to_favorites(self, page: Page, count: int = 5) -> Dict:
        """
        Добавление товаров в избранное
        
        Args:
            page: Страница браузера
            count: Количество товаров
        """
        logger.info(f"Adding {count} products to favorites")
        
        added = []
        
        try:
            for i in range(count):
                await self.behavior.smooth_scroll(page, distance=random.randint(400, 700))
                await self.behavior.wait_random(1, 2)
                
                try:
                    # Find products
                    products = page.locator('[data-zone-name="snippet-cell"], article')
                    product_count = await products.count()
                    
                    if product_count > i:
                        product = products.nth(random.randint(i, min(product_count - 1, i + 5)))
                        
                        # Find favorite/wishlist button (heart icon)
                        try:
                            fav_button = product.locator(
                                'button[aria-label*="избранное"], '
                                '[class*="wishlist"], '
                                'button[title*="избранное"]'
                            ).first
                            
                            await fav_button.click(timeout=3000)
                            await self.behavior.wait_random(1, 2)
                            
                            try:
                                title = await product.locator('h3, [class*="title"]').first.inner_text()
                            except:
                                title = f"Product {i+1}"
                            
                            added.append(title)
                            logger.debug(f"Added to favorites: {title}")
                            
                        except Exception as e:
                            logger.debug(f"Could not add product {i+1} to favorites: {e}")
                        
                except Exception as e:
                    logger.debug(f"Error with product {i+1}: {e}")
                    continue
            
            return {
                'status': 'success',
                'added_count': len(added),
                'titles': added
            }
            
        except Exception as e:
            logger.error(f"Error adding to favorites: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'added_count': len(added)
            }
    
    async def add_to_cart(self, page: Page, count: int = 3) -> Dict:
        """
        Добавление товаров в корзину
        
        Args:
            page: Страница браузера
            count: Количество товаров
        """
        logger.info(f"Adding {count} products to cart")
        
        added = []
        
        try:
            for i in range(count):
                await self.behavior.smooth_scroll(page, distance=random.randint(400, 700))
                await self.behavior.wait_random(1, 2)
                
                try:
                    # Find products
                    products = page.locator('[data-zone-name="snippet-cell"], article')
                    product_count = await products.count()
                    
                    if product_count > i:
                        product = products.nth(random.randint(i, min(product_count - 1, i + 5)))
                        
                        # Click to open product page
                        await product.click()
                        await self.behavior.wait_random(2, 3)
                        
                        # Find "Add to cart" button
                        try:
                            cart_button = page.locator(
                                'button:has-text("В корзину"), '
                                'button[aria-label*="корзину"], '
                                '[data-auto="addToCart"]'
                            ).first
                            
                            await cart_button.click(timeout=5000)
                            await self.behavior.wait_random(1, 2)
                            
                            try:
                                title = await page.locator('h1').first.inner_text()
                            except:
                                title = f"Product {i+1}"
                            
                            added.append(title)
                            logger.debug(f"Added to cart: {title}")
                            
                            # Close cart popup if appears
                            try:
                                close_btn = page.locator('[class*="close"], button[aria-label*="закрыть"]').first
                                await close_btn.click(timeout=2000)
                            except:
                                pass
                            
                        except Exception as e:
                            logger.debug(f"Could not add to cart: {e}")
                        
                        # Go back
                        await page.go_back()
                        await self.behavior.wait_random(2, 3)
                        
                except Exception as e:
                    logger.debug(f"Error adding product {i+1} to cart: {e}")
                    continue
            
            return {
                'status': 'success',
                'added_count': len(added),
                'titles': added
            }
            
        except Exception as e:
            logger.error(f"Error adding to cart: {e}")
            return {
                'status': 'error',
                'error': str(e),
                'added_count': len(added)
            }
    
    async def full_warmup_scenario(self, page: Page) -> Dict:
        """
        Полный сценарий прогрева для Яндекс.Маркет
        """
        logger.info("Starting full Yandex Market warmup scenario")
        
        results = {
            'scenario': 'yandex_market_warmup',
            'steps': []
        }
        
        # Navigate
        if not await self.navigate_to_market(page):
            results['status'] = 'failed'
            return results
        
        # Step 1: Search products
        search_result = await self.search_products(page)
        results['steps'].append({'step': 'search_products', 'result': search_result})
        
        # Step 2: View product cards
        view_result = await self.view_product_cards(page, count=random.randint(8, 12))
        results['steps'].append({'step': 'view_products', 'result': view_result})
        
        # Step 3: Add to favorites
        fav_result = await self.add_to_favorites(page, count=random.randint(4, 7))
        results['steps'].append({'step': 'add_to_favorites', 'result': fav_result})
        
        # Step 4: Add to cart
        cart_result = await self.add_to_cart(page, count=random.randint(2, 4))
        results['steps'].append({'step': 'add_to_cart', 'result': cart_result})
        
        results['status'] = 'completed'
        logger.info("Yandex Market warmup scenario completed")
        
        return results
