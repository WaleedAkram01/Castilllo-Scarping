import requests
from bs4 import BeautifulSoup
import re
import json

session = requests.Session()
session.headers.update({
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "nl-BE,nl;q=0.9,en;q=0.8",
})

# Login
LOGIN_URL = "https://castillo-valere.com/mijn-account"
resp = session.get(LOGIN_URL)
soup = BeautifulSoup(resp.text, "lxml")
form = soup.find("form", class_="woocommerce-form-login")
nonce_input = form.find("input", {"name": "woocommerce-login-nonce"})
referer_input = form.find("input", {"name": "_wp_http_referer"})
session.post(LOGIN_URL, data={
    "username": "mathias", "password": "Castillo12345?",
    "woocommerce-login-nonce": nonce_input["value"],
    "_wp_http_referer": referer_input["value"],
    "login": "Aanmelden", "rememberme": "forever",
})
print("Login done\n")

url = "https://castillo-valere.com/create-your-own/?product_id=2697&view=m"
resp2 = session.get(url, timeout=30)
html = resp2.text

# Extract full NBDESIGNCONFIG
print("=== Full NBDESIGNCONFIG ===")
m = re.search(r'var NBDESIGNCONFIG\s*=\s*\{(.+?)\};', html, re.DOTALL)
if m:
    config_str = "{" + m.group(1) + "}"
    print(config_str[:3000])

# Extract nonce values for AJAX
nonce_match = re.search(r'nonce["\']?\s*:\s*["\']([a-z0-9]+)["\']', html)
nonce_get_match = re.search(r'nonce_get["\']?\s*:\s*["\']([a-z0-9]+)["\']', html)
nonce = nonce_match.group(1) if nonce_match else ""
nonce_get = nonce_get_match.group(1) if nonce_get_match else ""
print(f"\nNonce: {nonce}")
print(f"Nonce_get: {nonce_get}")

AJAX_URL = "https://castillo-valere.com/wp-admin/admin-ajax.php"

# Try common NB Designer AJAX actions that return product/stage config
actions_to_try = [
    "nbd_get_product_data",
    "nbd_get_stage",
    "nbd_load_product",
    "nbd_get_product_info",
    "get_product_data",
    "nbd_load_data",
    "nbd_init_product",
]

print("\n=== Trying AJAX actions ===")
for action in actions_to_try:
    r = session.post(AJAX_URL, data={
        "action": action,
        "product_id": "2697",
        "nonce": nonce,
        "nonce_get": nonce_get,
    }, timeout=15)
    if r.status_code == 200 and r.text.strip() not in ["-1", "0", ""]:
        print(f"\n[{action}] -> {r.status_code}")
        print(r.text[:500])
    else:
        print(f"[{action}] -> {r.status_code} empty/denied")

# Also try GET requests
print("\n=== Trying AJAX GET actions ===")
for action in actions_to_try:
    r = session.get(AJAX_URL, params={
        "action": action,
        "product_id": "2697",
        "nonce": nonce_get,
    }, timeout=15)
    if r.status_code == 200 and r.text.strip() not in ["-1", "0", ""]:
        print(f"\n[{action} GET] -> {r.status_code}")
        print(r.text[:500])
    else:
        print(f"[{action} GET] -> {r.status_code} empty/denied")
