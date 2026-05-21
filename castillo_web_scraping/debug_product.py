import requests
from bs4 import BeautifulSoup
import re

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
})

LOGIN_URL = "https://castillo-valere.com/mijn-account"
resp = session.get(LOGIN_URL)
soup = BeautifulSoup(resp.text, "lxml")
form = soup.find("form", class_="woocommerce-form-login")
nonce_input = form.find("input", {"name": "woocommerce-login-nonce"})
referer_input = form.find("input", {"name": "_wp_http_referer"})
data = {
    "username": "mathias",
    "password": "Castillo12345?",
    "woocommerce-login-nonce": nonce_input["value"],
    "_wp_http_referer": referer_input["value"],
    "login": "Aanmelden",
    "rememberme": "forever",
}
session.post(LOGIN_URL, data=data)
print("Login done")

resp2 = session.get("https://castillo-valere.com/product/nummerplaat-klein-leeg/", timeout=30)
html = resp2.text
soup3 = BeautifulSoup(html, "lxml")

print("\n=== body classes ===")
body = soup3.find("body")
if body:
    print(body.get("class"))

print("\n=== post/product id in JS ===")
for m in re.finditer(r'"post_?id"\s*:\s*(\d+)', html):
    print(f"  {m.group(0)}")
for m in re.finditer(r'product_id["\']?\s*[=:]\s*["\']?(\d+)', html):
    print(f"  {m.group(0)}")

print("\n=== data-product_id attributes ===")
for tag in soup3.find_all(attrs={"data-product_id": True}):
    print(f"  {tag.name} data-product_id={tag['data-product_id']}")
for tag in soup3.find_all(attrs={"data-product-id": True}):
    print(f"  {tag.name} data-product-id={tag['data-product-id']}")

print("\n=== form inputs with product in name ===")
for inp in soup3.find_all("input"):
    name = inp.get("name", "")
    val = inp.get("value", "")
    if "product" in name.lower() or "post" in name.lower() or name == "add-to-cart":
        print(f"  name={name!r} value={val!r}")

print("\n=== Add to cart button ===")
for btn in soup3.find_all("button"):
    print(f"  {btn.get('class')} name={btn.get('name')} val={btn.get('value')}")

print("\n=== Snippet around create_design_url ===")
idx = html.find("create_design_url")
if idx != -1:
    print(html[max(0, idx-50):idx+300])
