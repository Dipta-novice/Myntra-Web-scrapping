from urllib.parse import urljoin


BASE_URL = "https://www.myntra.com/"
DEFAULT_BREADCRUMB = "Home / Personal Care / Lipstick"


async def extract_products(page) -> list[dict]:
    """Extract the product card content visible on the current listing page."""
    await page.wait_for_selector(".product-base", timeout=15000)
    cards = await page.query_selector_all(".product-base")
    products = []

    for card in cards:
        try:
            brand = await _text(card, ".product-brand")
            name = await _text(card, ".product-product")
            discounted_price = await _text(card, ".product-discountedPrice")
            original_price = await _text(card, ".product-strike")
            discount = await _text(card, ".product-discountPercentage")
            rating = await _text(card, ".product-ratingsContainer span")
            image_url = await _attr(card, "img.img-responsive", "src")
            product_link = await _attr(card, "a", "href")

            products.append(
                {
                    "brand": brand,
                    "name": name,
                    "discounted_price": discounted_price,
                    "original_price": original_price,
                    "discount": discount,
                    "rating": rating,
                    "image_url": image_url,
                    "product_url": urljoin(BASE_URL, product_link) if product_link else "",
                    "breadcrumb": DEFAULT_BREADCRUMB,
                }
            )
        except Exception:
            continue

    return products


async def _text(el, selector: str) -> str:
    node = await el.query_selector(selector)
    if not node:
        return ""
    return (await node.inner_text()).strip()


async def _attr(el, selector: str, attr: str) -> str:
    node = await el.query_selector(selector)
    if not node:
        return ""
    return await node.get_attribute(attr) or ""
