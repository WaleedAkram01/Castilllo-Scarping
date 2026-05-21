import sys, json, re
sys.path.insert(0, ".")
from scraper import session, login

login()

# Look at one failing page in detail
url = "https://castillo-valere.com/product/doming-70mm-x-20mm/"
resp = session.get(url, timeout=30)
html = resp.text

# Find create-your-own context
idx = html.find("create-your-own")
if idx != -1:
    print("Context around 'create-your-own':")
    print(html[max(0,idx-200):idx+300])
    print("\n---")

# Look for nbdesigner_params or similar
for marker in ["nbdesigner_params", "nb_params", "ajax_url", "nbd_product", "product_id"]:
    for m in re.finditer(re.escape(marker), html, re.I):
        i = m.start()
        snippet = html[max(0,i-50):i+200]
        print(f"\n'{marker}' at {i}:")
        print(snippet)
        print("---")
