import sys, json, re
sys.path.insert(0, ".")
from scraper import session, login
from bs4 import BeautifulSoup

login()

# Failing products - check their product pages
failing = [
    ("Doming 70mm x 20mm",    "https://castillo-valere.com/product/doming-70mm-x-20mm/"),
    ("Doming 100mm x 20mm",   "https://castillo-valere.com/product/luxe-100mm-x-20mm/"),
    ("Doming 100mm x 25mm",   "https://castillo-valere.com/product/luxe-100mm-x-25mm/"),
    ("Doming Hartje klein",   "https://castillo-valere.com/product/luxe-hartje-klein-100x80mm/"),
    ("Acryl 100mm x 100mm",   "https://castillo-valere.com/product/doming-100mm-x-100mm-kopie/"),
    ("Acryl Hartje klein",    "https://castillo-valere.com/product/acryl-hartje-klein-100x80mm/"),
    ("Acryl Ovaal 100x80mm",  "https://castillo-valere.com/product/acryl-ovaal-100x80mm-kopie/"),
    ("Doming 150mm x 100mm R","https://castillo-valere.com/product/luxe-150mm-x-100mm-r/"),
    ("Acryl 150mm x 120mm",   "https://castillo-valere.com/product/acryl-150mm-x-120mm/"),
    ("Doming 150mm x 120mm",  "https://castillo-valere.com/product/luxe-150mm-x-120mm/"),
]

for title, product_url in failing:
    print(f"\n{'='*60}")
    print(f"Product: {title}")
    print(f"URL: {product_url}")

    resp = session.get(product_url, timeout=30)
    print(f"Status: {resp.status_code}")

    if resp.status_code == 404:
        print("  Product page 404 - product no longer exists!")
        continue

    html = resp.text
    soup = BeautifulSoup(html, "lxml")

    # Get postid from body
    body = soup.find("body")
    postid = None
    if body:
        for cls in body.get("class", []):
            if cls.startswith("postid-"):
                postid = cls.split("-")[1]
    print(f"  postid from body: {postid}")

    # Look for any design-related links
    all_links = soup.find_all("a", href=True)
    design_links = [a["href"] for a in all_links if "create-your-own" in a["href"] or "product_id" in a["href"]]
    print(f"  Design links found: {design_links[:5]}")

    # Check if there's a Start Design button/link
    btns = soup.find_all(["a", "button"], string=re.compile(r"start|design|ontwerp", re.I))
    for btn in btns:
        print(f"  Button: '{btn.get_text(strip=True)}'  href={btn.get('href', 'N/A')}")

    # Look for product_id references in page source
    for m in re.finditer(r"product_id[\"'\s:=]+(\d+)", html):
        print(f"  product_id reference: {m.group(1)}")

    # Check for NBDesigner config in page source
    for marker in ["create-your-own", "product_id", "nbdesigner"]:
        indices = [m.start() for m in re.finditer(re.escape(marker), html, re.I)]
        if indices:
            print(f"  '{marker}' found at: {indices[:3]}")
            # Show context of first occurrence
            i = indices[0]
            print(f"    Context: ...{html[max(0,i-30):i+80]}...")
