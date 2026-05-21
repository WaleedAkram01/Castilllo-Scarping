"""Verify the new background_dimensions + canvas_dimensions format."""
import sys
sys.path.insert(0, ".")
from scraper import get_px_dimensions, _close_playwright_browser
import json

url = "https://castillo-valere.com/create-your-own/?product_id=2718&view=m"
print(f"Testing: {url}\n")

bg, canvas = get_px_dimensions(url)
_close_playwright_browser()

print("background_dimensions:")
print(json.dumps(bg, indent=2))
print()
print("canvas_dimensions:")
print(json.dumps(canvas, indent=2))
