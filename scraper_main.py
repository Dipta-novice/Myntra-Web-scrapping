import csv
import json
import ssl
import urllib.parse
import urllib.request
from dataclasses import dataclass
from http.cookiejar import CookieJar
from pathlib import Path


BASE_URL = "https://www.myntra.com"
LISTING_PATH = "/personal-care"
LISTING_URL = f"{BASE_URL}{LISTING_PATH}?f=Categories%3ALipstick"
MAX_PAGES = 5
ROWS_PER_PAGE = 50
DEFAULT_BREADCRUMB = "Home / Personal Care / Lipstick"
OUTPUT_CSV = Path("myntra_lipstick2.csv")
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)


@dataclass
class FetchResult:
    products: list[dict]
    pagination_context: str | None = None


def build_opener() -> urllib.request.OpenerDirector:
    cookie_jar = CookieJar()
    context = ssl.create_default_context()
    opener = urllib.request.build_opener(
        urllib.request.HTTPCookieProcessor(cookie_jar),
        urllib.request.HTTPSHandler(context=context),
    )
    opener.addheaders = [
        ("User-Agent", USER_AGENT),
        ("Accept", "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8"),
        ("Accept-Language", "en-IN,en;q=0.9"),
    ]
    return opener


def seed_session(opener: urllib.request.OpenerDirector) -> None:
    with opener.open(LISTING_URL, timeout=30) as response:
        response.read()


def fetch_html_listing(opener: urllib.request.OpenerDirector, page_number: int) -> FetchResult:
    params = {
        "f": "Categories:Lipstick",
        "rows": str(ROWS_PER_PAGE),
        "o": str(max((page_number - 1) * ROWS_PER_PAGE - 1, 0)),
        "plaEnabled": "false",
        "xdEnabled": "false",
        "isFacet": "true",
        "p": str(page_number),
    }
    url = f"{BASE_URL}{LISTING_PATH}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(url, headers={"Referer": LISTING_URL})
    with opener.open(request, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")
    data = extract_myntra_state(html)
    products = normalize_products(data["searchData"]["results"]["products"], page_number)
    return FetchResult(products=products)


def fetch_gateway_page(
    opener: urllib.request.OpenerDirector,
    page_number: int,
    pagination_context: str,
) -> FetchResult:
    params = {
        "f": "Categories:Lipstick",
        "rows": str(ROWS_PER_PAGE),
        "o": str((page_number - 1) * ROWS_PER_PAGE - 1),
        "plaEnabled": "false",
        "xdEnabled": "false",
        "isFacet": "true",
        "p": str(page_number),
    }
    url = f"{BASE_URL}/gateway/v4/search{LISTING_PATH}?{urllib.parse.urlencode(params)}"
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json, text/plain, */*",
            "Referer": LISTING_URL,
            "app": "web",
            "x-myntra-app": "appFamily=MyntraRetailWeb;",
            "pagination-context": pagination_context,
        },
    )
    with opener.open(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
        next_context = response.headers.get("pagination-context")
    products = normalize_products(payload.get("products", []), page_number)
    return FetchResult(products=products, pagination_context=next_context)


def extract_myntra_state(html: str) -> dict:
    marker = "window.__myx = "
    start = html.index(marker) + len(marker)
    end = html.index("</script>", start)
    return json.loads(html[start:end].rstrip(";"))


def normalize_products(raw_products: list[dict], page_number: int) -> list[dict]:
    normalized = []
    for product in raw_products:
        rating = product.get("rating")
        rating_count = product.get("ratingCount")
        normalized.append(
            {
                "brand": product.get("brand", ""),
                "name": product.get("productName") or product.get("product", ""),
                "visible_description": product.get("additionalInfo", ""),
                "discounted_price": product.get("price", ""),
                "original_price": product.get("mrp", ""),
                "discount": product.get("discountDisplayLabel", ""),
                "rating": f"{rating} ({rating_count})" if rating and rating_count else rating or "",
                "primary_colour": product.get("primaryColour", ""),
                "size": product.get("sizes", ""),
                "category": product.get("category", ""),
                "image_url": product.get("searchImage", ""),
                "product_url": f"{BASE_URL}/{product.get('landingPageUrl', '').lstrip('/')}",
                "breadcrumb": DEFAULT_BREADCRUMB,
                "page_number": page_number,
            }
        )
    return normalized


def dedupe_products(products: list[dict]) -> list[dict]:
    seen = set()
    deduped = []
    for product in products:
        url = product["product_url"]
        if not url or url in seen:
            continue
        seen.add(url)
        deduped.append(product)
    return deduped


def write_csv(products: list[dict], path: Path) -> None:
    if not products:
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(products[0].keys()))
        writer.writeheader()
        writer.writerows(products)


def main() -> None:
    opener = build_opener()
    all_products: list[dict] = []

    seed_session(opener)

    first_page = fetch_html_listing(opener, page_number=1)
    all_products.extend(first_page.products)

    pagination_context = '{"refresh":true,"v":1}'
    for page_number in range(2, MAX_PAGES + 1):
        try:
            result = fetch_gateway_page(opener, page_number, pagination_context)
            if not result.products:
                break
            all_products.extend(result.products)
            if result.pagination_context:
                pagination_context = result.pagination_context
        except Exception:
            # Myntra sometimes rejects deeper API pagination for non-browser sessions.
            break

    products = dedupe_products(all_products)
    write_csv(products, OUTPUT_CSV)
    print(f"Saved {len(products)} products to {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
