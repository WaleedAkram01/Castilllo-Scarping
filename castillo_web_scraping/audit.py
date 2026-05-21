"""Full audit: print every product's dimension status."""
import json
from pathlib import Path

OUTPUT_DIR = Path("output")
json_files = sorted(OUTPUT_DIR.rglob("products.json"))

total = 0
ok = 0
no_bg = 0  # canvas-only (bg=null, canvas set)
no_design = 0  # no design tool (both null, start_design_url null)
broken = 0  # has start_design_url but null dimensions

for json_file in json_files:
    parts = json_file.parts
    cat = parts[-3]
    subcat = parts[-2]
    with open(json_file, "r", encoding="utf-8") as f:
        products = json.load(f)

    print(f"\n[{cat} / {subcat}]")
    for p in products:
        total += 1
        sdu = p.get("start_design_url")
        bg = p.get("background_dimensions")
        cv = p.get("canvas_dimensions")

        if bg and cv:
            status = "OK    "
            ok += 1
        elif cv and not bg:
            status = "no-bg "
            no_bg += 1
        elif not sdu:
            status = "no-tool"
            no_design += 1
        else:
            status = "BROKEN"
            broken += 1

        bg_str = f"{bg['width']}x{bg['height']}" if bg else "null"
        cv_str = f"{cv['width']}x{cv['height']}" if cv else "null"
        print(f"  [{status}] {p['title']}")
        if status not in ("no-tool",):
            print(f"           BG={bg_str}  Canvas={cv_str}")

print(f"\n{'='*60}")
print(f"TOTAL:    {total}")
print(f"OK:       {ok}  (bg + canvas)")
print(f"no-bg:    {no_bg}  (canvas only, bg=null by design)")
print(f"no-tool:  {no_design}  (no design tool, all null)")
print(f"BROKEN:   {broken}  (has URL but null dims)")
