from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from selectolax.parser import HTMLParser
from datetime import datetime, timezone
from urllib.parse import urljoin, urlparse
import asyncio
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class JSScraper:
    """Scrapes JS-rendered content using Playwright"""
    
    def __init__(self):
        self.timeout = 30000  # 30 seconds in milliseconds
        self.wait_after_load = 2000  # 2 seconds
        
    async def scrape(self, url: str) -> Dict[str, Any]:
        """Scrape a URL with JS rendering and interactions"""
        
        errors = []
        interactions = {
            "clicks": [],
            "scrolls": 0,
            "pages": [url]
        }
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(
                viewport={"width": 1920, "height": 1080},
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            )
            page = await context.new_page()
            
            try:
                # Navigate to URL
                logger.info(f"Navigating to {url}")
                await page.goto(url, wait_until="networkidle", timeout=self.timeout)
                await asyncio.sleep(self.wait_after_load / 1000)
                
                # Handle cookie banners and modals
                await self._dismiss_overlays(page)
                
                # Perform interactions
                await self._handle_tabs(page, interactions)
                await self._handle_load_more(page, interactions)
                await self._handle_scroll_and_pagination(page, interactions, url)
                
                # Get final HTML
                html = await page.content()
                final_url = page.url
                interactions["pages"].append(final_url)
                
                # Parse with static parser
                tree = HTMLParser(html)
                from scraper.static_scraper import StaticScraper
                static_scraper = StaticScraper()
                
                meta = static_scraper._extract_metadata(tree, final_url)
                sections = static_scraper._extract_sections(tree, final_url)
                
                result = {
                    "url": url,
                    "scrapedAt": datetime.now(timezone.utc).isoformat(),
                    "meta": meta,
                    "sections": sections,
                    "interactions": interactions,
                    "errors": errors
                }
                
            except PlaywrightTimeoutError as e:
                logger.error(f"Timeout during JS rendering: {str(e)}")
                errors.append({
                    "message": f"Timeout waiting for page load: {str(e)}",
                    "phase": "render"
                })
                raise
                
            except Exception as e:
                logger.error(f"Error during JS rendering: {str(e)}")
                errors.append({
                    "message": f"JS rendering error: {str(e)}",
                    "phase": "render"
                })
                raise
                
            finally:
                await browser.close()
        
        return result
    
    async def _dismiss_overlays(self, page):
        """Dismiss common overlays like cookie banners and modals"""
        
        # Common selectors for cookie banners and modals
        dismiss_selectors = [
            "button:has-text('Accept')",
            "button:has-text('Accept All')",
            "button:has-text('I Agree')",
            "button:has-text('Agree')",
            "button:has-text('OK')",
            "button:has-text('Close')",
            "button:has-text('Dismiss')",
            "[aria-label='Close']",
            "[aria-label='Dismiss']",
            ".cookie-accept",
            ".accept-cookies",
            "#accept-cookies",
        ]
        
        for selector in dismiss_selectors:
            try:
                element = page.locator(selector).first
                if await element.is_visible(timeout=1000):
                    await element.click(timeout=2000)
                    logger.info(f"Dismissed overlay: {selector}")
                    await asyncio.sleep(0.5)
                    break
            except:
                continue
    
    async def _handle_tabs(self, page, interactions: Dict):
        """Handle tab clicks to reveal hidden content"""
        
        # Look for common tab patterns
        tab_selectors = [
            "[role='tab']",
            ".tab",
            "[data-tab]",
            "button[aria-selected]",
        ]
        
        for selector in tab_selectors:
            try:
                tabs = page.locator(selector)
                count = await tabs.count()
                
                if count > 0:
                    logger.info(f"Found {count} tabs with selector: {selector}")
                    # Click up to 3 tabs
                    for i in range(min(count, 3)):
                        try:
                            tab = tabs.nth(i)
                            if await tab.is_visible(timeout=1000):
                                await tab.click(timeout=2000)
                                interactions["clicks"].append(f"{selector}:nth({i})")
                                await asyncio.sleep(1)
                        except:
                            continue
                    break
                    
            except Exception as e:
                logger.debug(f"No tabs found for selector {selector}: {str(e)}")
                continue
    
    async def _handle_load_more(self, page, interactions: Dict):
        """Handle 'Load More' or 'Show More' buttons"""
        
        load_more_selectors = [
            "button:has-text('Load More')",
            "button:has-text('Show More')",
            "button:has-text('Load more')",
            "button:has-text('Show more')",
            "button:has-text('See More')",
            "button:has-text('View More')",
            ".load-more",
            "[aria-label*='Load more']",
        ]
        
        clicks = 0
        max_clicks = 3
        
        for selector in load_more_selectors:
            while clicks < max_clicks:
                try:
                    button = page.locator(selector).first
                    if await button.is_visible(timeout=1000):
                        await button.click(timeout=2000)
                        interactions["clicks"].append(selector)
                        clicks += 1
                        logger.info(f"Clicked 'Load More' button: {selector}")
                        await asyncio.sleep(2)  # Wait for content to load
                    else:
                        break
                except:
                    break
            
            if clicks > 0:
                break
    
    async def _handle_scroll_and_pagination(self, page, interactions: Dict, base_url: str):
        """Handle infinite scroll and pagination"""
        
        # Try infinite scroll first
        scroll_count = await self._infinite_scroll(page, interactions)
        
        # If no scrolling happened, try pagination
        if scroll_count == 0:
            await self._handle_pagination(page, interactions, base_url)
    
    async def _infinite_scroll(self, page, interactions: Dict) -> int:
        """Perform infinite scroll to load more content"""
        
        max_scrolls = 3
        scroll_count = 0
        
        try:
            for i in range(max_scrolls):
                # Get current scroll height
                prev_height = await page.evaluate("document.body.scrollHeight")
                
                # Scroll to bottom
                await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                scroll_count += 1
                interactions["scrolls"] += 1
                
                # Wait for new content
                await asyncio.sleep(2)
                
                # Check if new content loaded
                new_height = await page.evaluate("document.body.scrollHeight")
                
                if new_height == prev_height:
                    # No new content loaded, stop scrolling
                    break
                    
                logger.info(f"Scrolled {i+1}/{max_scrolls}, height: {prev_height} -> {new_height}")
                
        except Exception as e:
            logger.error(f"Error during infinite scroll: {str(e)}")
        
        return scroll_count
    
    async def _handle_pagination(self, page, interactions: Dict, base_url: str):
        """Follow pagination links"""
        
        next_selectors = [
            "a:has-text('Next')",
            "a:has-text('next')",
            "[aria-label='Next']",
            "[aria-label='Next page']",
            ".next",
            ".pagination-next",
            "a[rel='next']",
        ]
        
        max_pages = 3
        pages_visited = 1
        
        while pages_visited < max_pages:
            clicked = False
            
            for selector in next_selectors:
                try:
                    next_button = page.locator(selector).first
                    if await next_button.is_visible(timeout=1000):
                        # Get href before clicking
                        href = await next_button.get_attribute("href")
                        
                        await next_button.click(timeout=2000)
                        interactions["clicks"].append(selector)
                        
                        # Wait for navigation
                        await page.wait_for_load_state("networkidle", timeout=self.timeout)
                        await asyncio.sleep(1)
                        
                        # Track page URL
                        new_url = page.url
                        if new_url not in interactions["pages"]:
                            interactions["pages"].append(new_url)
                        
                        pages_visited += 1
                        clicked = True
                        logger.info(f"Navigated to page {pages_visited}: {new_url}")
                        break
                        
                except Exception as e:
                    logger.debug(f"Could not click pagination: {str(e)}")
                    continue
            
            if not clicked:
                # No more pagination links found
                break
