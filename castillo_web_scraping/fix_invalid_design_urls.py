"""
Fix products where start_design_url returns 404.
These products have no NB Designer template configured, so:
  - start_design_url -> null
  - background_dimensions -> null (already)
  - canvas_dimensions -> null (already)
"""
import sys, json, time
sys.path.insert(0, ".")
from pathlib import Path
from scraper import session, login, OUTPUT_DIR

login()

json_files = sorted(Path(OUTPUT_DIR).rglob("products.json"))
total_fixed = 0
total_checked = 0

for json_file in json_files:
    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)

    changed = False
    for product in products:
        sdu = product.get("start_design_url")
        if not sdu:
            continue
        # Only check products with null canvas_dimensions (potential broken URL)
        if product.get("canvas_dimensions") is not None:
            continue

        total_checked += 1
        try:
            resp = session.head(sdu, timeout=15, allow_redirects=True)
            status = resp.status_code
        except Exception as e:
            print(f"  ERROR checking {sdu}: {e}")
            status = 0

        if status == 404 or status == 0:
            print(f"  [FIX] {product['title']}")
            print(f"        {sdu}  -> 404, setting start_design_url=null")
            product["start_design_url"] = None
            changed = True
            total_fixed += 1
        else:
            print(f"  [OK?] {product['title']}  status={status}")

        time.sleep(0.2)

    if changed:
        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(products, f, ensure_ascii=False, indent=2)

# Rebuild master JSON
all_data = {}
for json_file in sorted(Path(OUTPUT_DIR).rglob("products.json")):
    parts = json_file.parts
    cat_key = parts[-3]
    subcat_key = parts[-2]
    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)
    if cat_key not in all_data:
        all_data[cat_key] = {}
    all_data[cat_key][subcat_key] = products

master_path = Path(OUTPUT_DIR) / "all_products.json"
with open(master_path, "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)

print(f"\nChecked {total_checked} products with null canvas_dimensions.")
print(f"Fixed {total_fixed} products with invalid start_design_url (set to null).")
print(f"Master file updated: {master_path}")
