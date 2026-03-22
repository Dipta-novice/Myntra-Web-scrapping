import asyncio
import random


async def scroll_to_load(page, scroll_pause: float = 1.2, max_scrolls: int = 8):
    """Scroll incrementally to trigger lazy-loaded product cards."""
    prev_height = 0
    for _ in range(max_scrolls):
        await page.evaluate("window.scrollBy(0, window.innerHeight * 0.8)")
        await asyncio.sleep(scroll_pause + random.uniform(0, 0.5))
        new_height = await page.evaluate("document.body.scrollHeight")
        if new_height == prev_height:
            break
        prev_height = new_height
