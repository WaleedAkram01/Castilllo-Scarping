import sys, json
sys.path.insert(0, ".")
from scraper import session, login

login()

# Products that fail - sample one from each group
failing = [
    ("Doming 70mm x 20mm",    "https://castillo-valere.com/create-your-own/?product_id=298&view=m"),
    ("Doming 100mm x 20mm",   "https://castillo-valere.com/create-your-own/?product_id=461&view=m"),
    ("Doming Hartje klein",   "https://castillo-valere.com/create-your-own/?product_id=476&view=m"),
    ("Acryl 100mm x 100mm",   "https://castillo-valere.com/create-your-own/?product_id=1089&view=m"),
    ("Acryl Hartje klein",    "https://castillo-valere.com/create-your-own/?product_id=1084&view=m"),
    ("Acryl Ovaal 100x80mm",  "https://castillo-valere.com/create-your-own/?product_id=1083&view=m"),
]

for title, url in failing:
    print(f"\n{'='*60}")
    print(f"Product: {title}")
    print(f"URL: {url}")

    resp = session.get(url, timeout=30)
    print(f"Status: {resp.status_code}  Size: {len(resp.text)}")

    html = resp.text

    # Check for product_data
    idx_pd = html.find("product_data:")
    print(f"product_data found: {idx_pd != -1}  (at index {idx_pd})")

    # Check for NBDESIGNCONFIG
    idx_nb = html.find("NBDESIGNCONFIG")
    print(f"NBDESIGNCONFIG found: {idx_nb != -1}  (at index {idx_nb})")

    # Check for any JSON-like config
    for marker in ["nbdesigner_params", "nbParams", "design_config", "product_width", "real_width"]:
        idx = html.find(marker)
        print(f"  '{marker}': {'found at ' + str(idx) if idx != -1 else 'NOT FOUND'}")

    if idx_pd != -1:
        # Try to parse it
        try:
            json_start = html.index("{", idx_pd)
            decoder = json.JSONDecoder()
            product_data, _ = decoder.raw_decode(html, json_start)
            sides = product_data.get("product", [])
            print(f"  Sides: {len(sides)}")
            for i, side in enumerate(sides[:2]):
                pw = side.get("product_width", "N/A")
                ph = side.get("product_height", "N/A")
                rw = side.get("real_width", "N/A")
                rh = side.get("real_height", "N/A")
                print(f"  Side {i}: product={pw}x{ph}mm  real={rw}x{rh}mm")
        except Exception as e:
            print(f"  Parse error: {e}")

    # If no product_data, try to show context around any config
    if idx_pd == -1 and idx_nb != -1:
        snippet = html[max(0, idx_nb-50):idx_nb+500]
        print(f"\n  NBDESIGNCONFIG context:\n{snippet[:400]}")

    # Show last 200 chars to check for redirects or error pages
    print(f"\n  Page title: {html[html.find('<title>')+7:html.find('</title>')][:100]}")
