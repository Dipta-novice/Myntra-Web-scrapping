from browser_setup import human_delay


async def go_to_next_page(page) -> bool:
    """Move to the next listing page when Myntra exposes pagination."""
    try:
        next_btn = await page.query_selector("li.pagination-next:not(.pagination-disabled) a")
        if not next_btn:
            return False

        await next_btn.click()
        await page.wait_for_load_state("domcontentloaded", timeout=15000)
        await human_delay(1500, 3000)
        return True
    except Exception:
        return False
