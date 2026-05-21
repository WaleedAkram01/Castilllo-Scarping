import sys, json
sys.path.insert(0, ".")
from scraper import compute_dimensions, login

login()

tests = [
    ("https://castillo-valere.com/create-your-own/?product_id=1273&view=m",
     "BG=615.962x437  Canvas=166.476x99.886"),
    ("https://castillo-valere.com/create-your-own/?product_id=2697&view=m",
     "BG=600.875x437  Canvas=445.74x117.99"),
    ("https://castillo-valere.com/create-your-own/?product_id=2673&view=m",
     "user: no background (canvas=full stage)"),
]

for url, expected in tests:
    bg, canvas = compute_dimensions(url)
    print(f"\nURL   : {url}")
    print(f"Expect: {expected}")
    print(f"BG    : {bg}")
    print(f"Canvas: {canvas}")
