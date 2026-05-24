import json
from pathlib import Path

OUTPUT_DIR = Path("output")
json_files = sorted(OUTPUT_DIR.rglob("products.json"))

for json_file in json_files:
    parts = json_file.parts
    category = parts[-3]
    subcategory = parts[-2]

    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)

    updated = []
    for product in products:
        new_product = {"title": product["title"], "category": category, "subcategory": subcategory}
        for k, v in product.items():
            if k != "title":
                new_product[k] = v
        updated.append(new_product)

    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(updated, f, ensure_ascii=False, indent=2)

    print(f"[{category} / {subcategory}]  {len(updated)} products updated")

# Rebuild master all_products.json
all_data = {}
for json_file in sorted(OUTPUT_DIR.rglob("products.json")):
    parts = json_file.parts
    cat_key = parts[-3]
    subcat_key = parts[-2]
    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)
    if cat_key not in all_data:
        all_data[cat_key] = {}
    all_data[cat_key][subcat_key] = products

master_path = OUTPUT_DIR / "all_products.json"
with open(master_path, "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)

print(f"\nDone! Master file updated: {master_path}")
