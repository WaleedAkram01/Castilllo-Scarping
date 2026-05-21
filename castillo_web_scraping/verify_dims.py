"""Verify math formula gives EXACT values user confirmed in browser."""
import sys
sys.path.insert(0, ".")
from scraper import compute_dimensions, login

login()

tests = [
    ("https://castillo-valere.com/create-your-own/?product_id=2697&view=m",
     "BG=600.875x437  Canvas=445.74x117.99"),
    ("https://castillo-valere.com/create-your-own/?product_id=2718&view=m",
     "BG=624x272.693  Canvas=491.339x122.835"),
    ("https://castillo-valere.com/create-your-own/?product_id=2673&view=m",
     "user said no background dims"),
]

for url, expected in tests:
    bg, canvas = compute_dimensions(url)
    print(f"\nURL: {url}")
    print(f"  Expected : {expected}")
    print(f"  BG       : {bg}")
    print(f"  Canvas   : width={canvas['width']}  height={canvas['height']}")
