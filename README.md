# Myntra Lipstick Scraper

This repo scrapes lipstick products from Myntra's Personal Care listing:

`https://www.myntra.com/personal-care?f=Categories%3ALipstick`

It collects product data from up to 5 pages and exports the results to a CSV file.

## Output

Running the scraper creates:

- `myntra_lipstick.csv`

The CSV currently includes these fields:

- `brand`
- `name`
- `visible_description`
- `discounted_price`
- `original_price`
- `discount`
- `rating`
- `primary_colour`
- `size`
- `category`
- `image_url`
- `product_url`
- `breadcrumb`
- `page_number`

## Files

- `scraper_main.py` - main scraper and CSV export flow
- `browser_setup.py` - Playwright browser setup utilities
- `page_scroller.py` - page scrolling helper
- `product_extractor.py` - card extraction helper
- `pagination.py` - next-page navigation helper
- `requirements_scraper.txt` - Python dependencies
- `myntra_lipstick.csv` - generated output

## Setup

Use Python 3.11+.

Install dependencies:

```powershell
pip install -r requirements_scraper.txt
```

If you want to use the Playwright-based helpers too, install Chromium:

```powershell
python -m playwright install chromium
```

## Run

```powershell
python scraper_main.py
```

Successful execution writes the CSV to the project root.

## Current Task Result

The scraper has already been run for this task and produced:

- `250` products
- `5` pages
- `50` products per page

## Notes

- The script includes `product_url` and breadcrumb details as requested.
- Breadcrumb is exported as: `Home / Personal Care / Lipstick`
- Myntra can block or vary some request paths, so the scraper uses the most reliable accessible listing data flow available in this environment.
