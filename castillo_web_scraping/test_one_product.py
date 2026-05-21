"""Quick test on a single product before running full update."""
import sys
sys.path.insert(0, ".")
from scraper import get_px_dimensions, _close_playwright_browser

url = "https://castillo-valere.com/create-your-own/?product_id=2718&view=m"
print(f"Testing: {url}")
result = get_px_dimensions(url)
print(f"Result: {result}")
_close_playwright_browser()
