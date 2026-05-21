import sys, json
sys.path.insert(0, ".")
from scraper import session, login, CANVAS_AREA_W, CANVAS_AREA_H

login()

url = "https://castillo-valere.com/create-your-own/?product_id=1273&view=m"
print(f"Fetching: {url}")

resp = session.get(url, timeout=30)
print(f"Status: {resp.status_code}  Size: {len(resp.text)}")

html = resp.text
idx = html.find("product_data:")
print(f"product_data found at index: {idx}")

if idx != -1:
    json_start = html.index("{", idx)
    decoder = json.JSONDecoder()
    product_data, _ = decoder.raw_decode(html, json_start)
    sides = product_data.get("product", [])
    print(f"Sides count: {len(sides)}")
    for i, side in enumerate(sides):
        pw = float(side.get("product_width", 0))
        ph = float(side.get("product_height", 0))
        rw = float(side.get("real_width", 0))
        rh = float(side.get("real_height", 0))
        print(f"Side {i}: product={pw}x{ph}mm  real={rw}x{rh}mm")
        scale = min(CANVAS_AREA_W/pw, CANVAS_AREA_H/ph) if pw>0 and ph>0 else 0
        print(f"  scale={scale:.4f}  BG={round(pw*scale,3)}x{round(ph*scale,3)}  Canvas={round(rw*scale,3)}x{round(rh*scale,3)}")
        print(f"  Expected BG=615.962x437  Canvas=166.476x99.886")
