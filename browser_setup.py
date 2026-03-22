import asyncio
import random

from playwright.async_api import async_playwright


STEALTH_JS = """
Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]});
window.chrome = {runtime: {}};
"""

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/123.0.0.0 Safari/537.36",
]


async def create_stealth_browser(proxy_url: str | None = None, headless: bool = True):
    pw = await async_playwright().start()
    launch_args = {
        "headless": headless,
        "args": [
            "--no-sandbox",
            "--disable-blink-features=AutomationControlled",
            "--disable-http2",
        ],
    }
    if proxy_url:
        launch_args["proxy"] = {"server": proxy_url}

    browser = await pw.chromium.launch(**launch_args)
    context = await browser.new_context(
        user_agent=random.choice(USER_AGENTS),
        viewport={"width": 1366, "height": 768},
        locale="en-IN",
        timezone_id="Asia/Kolkata",
        ignore_https_errors=True,
    )
    await context.add_init_script(STEALTH_JS)
    return pw, browser, context


async def human_delay(min_ms: int = 800, max_ms: int = 2500):
    await asyncio.sleep(random.uniform(min_ms, max_ms) / 1000)
