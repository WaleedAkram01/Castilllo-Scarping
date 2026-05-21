import requests
from bs4 import BeautifulSoup
import re
import json

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "nl-BE,nl;q=0.9,en;q=0.8",
})

# Login
LOGIN_URL = "https://castillo-valere.com/mijn-account"
resp = session.get(LOGIN_URL)
soup = BeautifulSoup(resp.text, "lxml")
form = soup.find("form", class_="woocommerce-form-login")
nonce_input = form.find("input", {"name": "woocommerce-login-nonce"})
referer_input = form.find("input", {"name": "_wp_http_referer"})
data = {
    "username": "mathias", "password": "Castillo12345?",
    "woocommerce-login-nonce": nonce_input["value"],
    "_wp_http_referer": referer_input["value"],
    "login": "Aanmelden", "rememberme": "forever",
}
session.post(LOGIN_URL, data=data)
print("Login done\n")

# Fetch the start_design_url for product 2697
url = "https://castillo-valere.com/create-your-own/?product_id=2697&view=m"
resp2 = session.get(url, timeout=30)
html = resp2.text

print(f"Page size: {len(html)} bytes\n")

# 1. Look for cwidth / cheight in JS
print("=== cwidth / cheight in source ===")
for m in re.finditer(r'c(?:width|height)["\']?\s*[=:]\s*["\']?([\d.]+)', html):
    start = max(0, m.start() - 60)
    print(f"  {html[start:m.end()+60].strip()}")
    print()

# 2. Look for stage config JSON blob
print("=== stage.config / stageConfig in source ===")
for m in re.finditer(r'stageConfig|stage_config|"stage"\s*:', html[:50000]):
    start = max(0, m.start() - 20)
    print(f"  ...{html[start:m.start()+200]}...")
    print()

# 3. Look for width/height in mm
print("=== mm dimensions in source ===")
for m in re.finditer(r'[\d.]+\s*mm', html):
    start = max(0, m.start() - 40)
    print(f"  {html[start:m.end()+40].strip()}")

# 4. Look for nbd_product_data or similar WP localized data
print("\n=== wp_localize / product data JSON blobs ===")
for m in re.finditer(r'var\s+\w+\s*=\s*\{[^;]{10,200}', html):
    snippet = m.group(0)
    if any(k in snippet.lower() for k in ['width', 'height', 'stage', 'canvas', 'config']):
        print(f"  {snippet[:300]}")
        print()

# 5. Find all script tags and look for dimension-related data
print("=== Script tags with width/height config ===")
soup2 = BeautifulSoup(html, "lxml")
for script in soup2.find_all("script"):
    content = script.string or ""
    if any(k in content for k in ["cwidth", "cheight", "stage_width", "canvas_width", "product_width"]):
        print(f"--- SCRIPT (first 1000 chars) ---")
        print(content[:1000])
        print()
