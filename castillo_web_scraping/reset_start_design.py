"""Reset start_design_url to None in all products.json so update_start_design_urls() re-fetches them."""
import json
from pathlib import Path

OUTPUT_DIR = Path("output")
for json_file in sorted(OUTPUT_DIR.rglob("products.json")):
    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)
    for p in products:
        p["start_design_url"] = None
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(products, f, ensure_ascii=False, indent=2)
    print(f"Reset: {json_file}")

print("Done resetting.")
