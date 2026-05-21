import requests
from bs4 import BeautifulSoup
import json
import os
import re
import time
from urllib.parse import urljoin, urlparse
from pathlib import Path

BASE_URL = "https://castillo-valere.com"
LOGIN_URL = f"{BASE_URL}/mijn-account"
USERNAME = "mathias"
PASSWORD = "Castillo12345?"

CATEGORIES = [
    [
        "Nummerplaten",
        [
            "https://castillo-valere.com/product-categorie/nummerplaten/parkeerverbod",
            "https://castillo-valere.com/product-categorie/nummerplaten/reflecto",
            "https://castillo-valere.com/product-categorie/nummerplaten/showroomplaten",
        ],
    ],
    [
        "SignDesign I",
        [
            "https://castillo-valere.com/product-categorie/signdesign-i/vinyl",
            "https://castillo-valere.com/product-categorie/signdesign-i/hd-film",
            "https://castillo-valere.com/product-categorie/signdesign-i/linten",
            "https://castillo-valere.com/product-categorie/signdesign-i/sleutelhangers",
        ],
    ],
    [
        "SignDesign II",
        [
            "https://castillo-valere.com/product-categorie/signdesign-ii/metal-series",
            "https://castillo-valere.com/product-categorie/signdesign-ii/acryl-2mm",
            "https://castillo-valere.com/product-categorie/signdesign-ii/acryl-3mm",
            "https://castillo-valere.com/product-categorie/signdesign-ii/doming",
            "https://castillo-valere.com/product-categorie/signdesign-ii/huisnummers",
        ],
    ],
    [
        "SignDesign Thermo",
        [
            "https://castillo-valere.com/product-categorie/signdesign-thermo/aluminium-plaatjes-thermo",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/cristal-thermo",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/fotokaders-thermo",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/inters-thermo",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/sleutelhangers-thermo",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/bord-met-steel",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/keramiek",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/diversen-thermo",
            "https://castillo-valere.com/product-categorie/signdesign-thermo/hubo",
        ],
    ],
    ["Plaatkaders", []],
]

OUTPUT_DIR = Path("output")

session = requests.Session()
session.headers.update(
    {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept-Language": "nl-BE,nl;q=0.9,en;q=0.8",
    }
)


def login():
    print("Logging in...")
    resp = session.get(LOGIN_URL)
    soup = BeautifulSoup(resp.text, "lxml")

    form = soup.find("form", class_="woocommerce-form-login")
    if not form:
        print("  Login form not found, continuing without login")
        return False

    nonce_input = form.find("input", {"name": "woocommerce-login-nonce"})
    referer_input = form.find("input", {"name": "_wp_http_referer"})

    data = {
        "username": USERNAME,
        "password": PASSWORD,
        "woocommerce-login-nonce": nonce_input["value"] if nonce_input else "",
        "_wp_http_referer": referer_input["value"] if referer_input else "/mijn-account/",
        "login": "Aanmelden",
        "rememberme": "forever",
    }

    resp = session.post(LOGIN_URL, data=data)
    soup2 = BeautifulSoup(resp.text, "lxml")

    # Check if logged in: WooCommerce shows logout link when authenticated
    if soup2.find("a", href=re.compile(r"logout")):
        print("  Login successful")
        return True

    print("  Login may have failed — check credentials. Continuing anyway...")
    return False


def sanitize_name(name):
    """Remove characters not safe for folder/file names."""
    return re.sub(r'[<>:"/\\|?*]', "_", name).strip()


def get_subcat_label(url):
    """Extract human-readable name from URL slug."""
    slug = url.rstrip("/").split("/")[-1]
    return slug.replace("-", " ").title()


def extract_image_url(img_tag):
    """Try multiple attributes to find the real image URL (lazy-load friendly)."""
    if img_tag is None:
        return None
    for attr in ("data-src", "data-lazy-src", "data-original", "src"):
        val = img_tag.get(attr, "")
        if val and not val.endswith("placeholder") and "data:image" not in val:
            return val
    return None


def scrape_subcategory(url):
    """Scrape all products from a subcategory, following pagination."""
    products = []
    page = 1

    while True:
        page_url = url if page == 1 else f"{url.rstrip('/')}/page/{page}/"
        try:
            resp = session.get(page_url, timeout=30)
        except requests.RequestException as e:
            print(f"    Request error on page {page}: {e}")
            break

        if resp.status_code == 404:
            break

        soup = BeautifulSoup(resp.text, "lxml")

        items = soup.select("ul.products li.product")
        if not items:
            # Fallback: some themes use different selectors
            items = soup.select(".products .product")

        if not items:
            if page == 1:
                print("    No products found (page may require login or is empty)")
            break

        for item in items:
            title_el = item.select_one(
                ".woocommerce-loop-product__title, h2.woocommerce-loop-product__title, h2, h3"
            )
            img_el = item.select_one("img")
            link_el = item.select_one("a.woocommerce-loop-product__link, a")

            title = title_el.get_text(strip=True) if title_el else "Unknown"
            img_url = extract_image_url(img_el)
            product_url = link_el["href"] if link_el and link_el.get("href") else None

            products.append(
                {
                    "title": title,
                    "image_url": img_url,
                    "product_url": product_url,
                    "local_image": None,
                }
            )

        next_btn = soup.select_one("a.next.page-numbers")
        if not next_btn:
            break

        page += 1
        time.sleep(0.5)

    return products


def download_image(url, save_path):
    if not url:
        return False
    try:
        resp = session.get(url, timeout=30)
        if resp.status_code == 200:
            save_path.write_bytes(resp.content)
            return True
    except Exception as e:
        print(f"      Image download failed ({url}): {e}")
    return False


def get_start_design_url(product_url):
    """Visit product page, extract product ID from body class, build Start Design URL.
    Validates the URL actually exists (200) before returning it."""
    if not product_url:
        return None
    try:
        resp = session.get(product_url, timeout=30)
        if resp.status_code != 200:
            return None
        soup = BeautifulSoup(resp.text, "lxml")
        body = soup.find("body")
        if body:
            classes = body.get("class", [])
            for cls in classes:
                if cls.startswith("postid-"):
                    product_id = cls.split("-")[1]
                    design_url = f"{BASE_URL}/create-your-own/?product_id={product_id}&view=m"
                    # Validate: design tool must be configured for this product
                    check = session.head(design_url, timeout=15, allow_redirects=True)
                    if check.status_code == 200:
                        return design_url
                    return None
        return None
    except Exception as e:
        print(f"      get_start_design_url error ({product_url}): {e}")
        return None


# Canvas area available in the user's browser (DevTools open, derived from verified products)
# Verified: product_id=2697 bg=600.875x437, product_id=2718 bg=624x272.693
CANVAS_AREA_W = 624.0
CANVAS_AREA_H = 437.0


def _make_canvas_style(width_px, height_px):
    return {
        "position": "absolute",
        "width": f"{width_px}px",
        "height": f"{height_px}px",
        "left": "0px",
        "top": "0px",
        "touch-action": "none",
        "user-select": "none",
        "cursor": "default",
    }


def _zero_dims():
    return {"width": 0, "height": 0}, _make_canvas_style(0, 0)


def compute_dimensions(start_design_url):
    """
    Compute exact pixel dimensions from product_data embedded in the page HTML.
    Formula: scale = min(CANVAS_AREA_W / product_w_mm, CANVAS_AREA_H / product_h_mm)
    Verified against user's browser DevTools values.

    Returns (background_dimensions, canvas_dimensions).
    background_dimensions is None when canvas covers the full stage (no visible background border).
    Retries up to 3 times on network errors.
    """
    if not start_design_url:
        return None, None

    for attempt in range(3):
        try:
            resp = session.get(start_design_url, timeout=30)
            if resp.status_code != 200:
                time.sleep(1)
                continue
            html = resp.text

            idx = html.find("product_data:")
            if idx == -1:
                return None, None

            json_start = html.index("{", idx)
            decoder = json.JSONDecoder()
            product_data, _ = decoder.raw_decode(html, json_start)

            sides = product_data.get("product", [])
            if not sides:
                return None, None

            side = sides[0]
            pw = float(side.get("product_width", 0))
            ph = float(side.get("product_height", 0))
            rw = float(side.get("real_width", 0))
            rh = float(side.get("real_height", 0))

            if pw <= 0 or ph <= 0:
                return None, None

            scale = min(CANVAS_AREA_W / pw, CANVAS_AREA_H / ph)

            bg_w = round(pw * scale, 3)
            bg_h = round(ph * scale, 3)
            cw   = round(rw * scale, 3)
            ch   = round(rh * scale, 3)

            canvas = _make_canvas_style(cw, ch)

            # If canvas covers the full stage (no visible background border), background is None
            if abs(bg_w - cw) < 0.01 and abs(bg_h - ch) < 0.01:
                return None, canvas

            return {"width": bg_w, "height": bg_h}, canvas

        except Exception as e:
            print(f"      attempt {attempt+1} error ({start_design_url}): {e}")
            time.sleep(1.5)

    return None, None


def update_all_dimensions():
    """Recompute background_dimensions + canvas_dimensions for every product.
    Removes any old 'dimensions' and 'px_dimensions' fields."""
    login()

    json_files = sorted(OUTPUT_DIR.rglob("products.json"))
    if not json_files:
        print("No products.json files found. Run main() first.")
        return

    for json_file in json_files:
        parts = json_file.parts
        cat_folder = parts[-3]
        subcat_folder = parts[-2]
        print(f"\n[{cat_folder} / {subcat_folder}]")

        with open(json_file, "r", encoding="utf-8") as f:
            products = json.load(f)

        for product in products:
            product.pop("dimensions", None)
            product.pop("px_dimensions", None)

            bg, canvas = compute_dimensions(product.get("start_design_url"))
            product["background_dimensions"] = bg
            product["canvas_dimensions"] = canvas

            if bg and canvas:
                print(f"  [OK]  {product['title']}")
                print(f"        BG: {bg['width']}x{bg['height']}  |  Canvas: {canvas['width']}x{canvas['height']}")
            elif canvas:
                print(f"  [no-bg] {product['title']}  Canvas: {canvas['width']}x{canvas['height']}")
            else:
                print(f"  [--]  {product['title']} (not found)")

            time.sleep(0.2)

        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(products, f, ensure_ascii=False, indent=2)

    # Rebuild master JSON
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


def update_start_design_urls():
    """Add start_design_url to all products in existing products.json files."""
    login()

    json_files = sorted(OUTPUT_DIR.rglob("products.json"))
    if not json_files:
        print("No products.json files found. Run main() first to scrape data.")
        return

    for json_file in json_files:
        parts = json_file.parts
        cat_folder = parts[-3]
        subcat_folder = parts[-2]
        print(f"\n[{cat_folder} / {subcat_folder}]")

        with open(json_file, "r", encoding="utf-8") as f:
            products = json.load(f)

        changed = False
        for product in products:
            if product.get("start_design_url"):
                print(f"  [skip] {product['title']}")
                continue

            start_url = get_start_design_url(product.get("product_url"))
            product["start_design_url"] = start_url
            changed = True

            if start_url:
                print(f"  [OK]   {product['title']}")
                print(f"         {start_url}")
            else:
                print(f"  [--]   {product['title']} (not found)")

            time.sleep(0.3)

        if changed:
            with open(json_file, "w", encoding="utf-8") as f:
                json.dump(products, f, ensure_ascii=False, indent=2)

    # Rebuild master all_products.json from updated subcategory files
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


def main():
    login()

    all_data = {}

    for category_name, subcategory_urls in CATEGORIES:
        print(f"\n[Category] {category_name}")
        cat_dir = OUTPUT_DIR / sanitize_name(category_name)
        cat_dir.mkdir(parents=True, exist_ok=True)

        all_data[category_name] = {}

        if not subcategory_urls:
            print("  No subcategories defined.")
            continue

        for url in subcategory_urls:
            subcat_label = get_subcat_label(url)
            print(f"  [Subcategory] {subcat_label}  ({url})")

            subcat_dir = cat_dir / sanitize_name(subcat_label)
            images_dir = subcat_dir / "images"
            images_dir.mkdir(parents=True, exist_ok=True)

            products = scrape_subcategory(url)
            print(f"    Found {len(products)} products")

            for product in products:
                img_url = product["image_url"]
                if img_url:
                    parsed = urlparse(img_url)
                    ext = os.path.splitext(parsed.path)[1] or ".jpg"
                    safe_title = sanitize_name(product["title"])[:60]
                    img_filename = f"{safe_title}{ext}"
                    img_path = images_dir / img_filename

                    if download_image(img_url, img_path):
                        # Store relative path for portability
                        product["local_image"] = str(
                            img_path.relative_to(OUTPUT_DIR)
                        )
                        print(f"      Saved: {img_filename}")

                time.sleep(0.2)

            # Write per-subcategory JSON
            json_path = subcat_dir / "products.json"
            with open(json_path, "w", encoding="utf-8") as f:
                json.dump(products, f, ensure_ascii=False, indent=2)

            all_data[category_name][subcat_label] = products
            time.sleep(0.5)

    # Write master JSON with everything
    master_path = OUTPUT_DIR / "all_products.json"
    with open(master_path, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

    print(f"\nDone! Master file: {master_path}")


if __name__ == "__main__":
    update_all_dimensions()
