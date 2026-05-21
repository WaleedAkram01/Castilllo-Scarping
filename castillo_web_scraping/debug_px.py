"""Check if pixel dimensions can be calculated from product_data (no headless browser needed)."""
import requests
from bs4 import BeautifulSoup
import re
import json

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "nl-BE,nl;q=0.9,en;q=0.8",
})

LOGIN_URL = "https://castillo-valere.com/mijn-account"
resp = session.get(LOGIN_URL)
soup = BeautifulSoup(resp.text, "lxml")
form = soup.find("form", class_="woocommerce-form-login")
session.post(LOGIN_URL, data={
    "username": "mathias", "password": "Castillo12345?",
    "woocommerce-login-nonce": form.find("input", {"name": "woocommerce-login-nonce"})["value"],
    "_wp_http_referer": form.find("input", {"name": "_wp_http_referer"})["value"],
    "login": "Aanmelden", "rememberme": "forever",
})
print("Login done\n")

def get_product_data(product_id):
    url = f"https://castillo-valere.com/create-your-own/?product_id={product_id}&view=m"
    resp = session.get(url, timeout=30)
    html = resp.text
    idx = html.find("product_data:")
    if idx == -1:
        return None
    json_start = html.index("{", idx)
    decoder = json.JSONDecoder()
    product_data, _ = decoder.raw_decode(html, json_start)
    return product_data

# Test with product 2718 (Nummerplaat_leeg 200x50)
# User's browser shows: Stage 624x272.693px, Canvas 491.339x122.835px
pd = get_product_data(2718)
sides = pd.get("product", [])
print(f"Product 2718 — sides count: {len(sides)}\n")

for i, side in enumerate(sides):
    print(f"Side {i}: {side.get('orientation_name')}")

    img_w = float(side.get("img_src_width", 0))
    img_h = float(side.get("img_src_height", 0))
    ratio = float(side.get("ratio", 1))
    pw = float(side.get("product_width", 0))
    ph = float(side.get("product_height", 0))
    rw = float(side.get("real_width", 0))
    rh = float(side.get("real_height", 0))

    # img_src_width/height are the stage pixel dimensions
    print(f"  img_src_width  : {img_w}")
    print(f"  img_src_height : {img_h}")
    print(f"  ratio          : {ratio}")
    print(f"  product_width  : {pw} mm")
    print(f"  product_height : {ph} mm")
    print(f"  real_width     : {rw} mm (canvas)")
    print(f"  real_height    : {rh} mm (canvas)")

    # Calculate canvas pixels using ratio
    canvas_px_w = rw * ratio
    canvas_px_h = rh * ratio
    print(f"\n  → Stage  pixels (img_src)      : {img_w} x {img_h}")
    print(f"  → Canvas pixels (real * ratio) : {canvas_px_w:.3f} x {canvas_px_h:.3f}")
    print(f"\n  Expected from browser: Stage=624x272.693  Canvas=491.339x122.835")
    print()
