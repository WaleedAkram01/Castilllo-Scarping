"""Test Playwright to extract exact pixel dimensions for product 2718."""
from playwright.sync_api import sync_playwright
import time

LOGIN_URL = "https://castillo-valere.com/mijn-account"
START_DESIGN_URL = "https://castillo-valere.com/create-your-own/?product_id=2718&view=m"

def get_px_dims(page, url):
    page.goto(url, wait_until="networkidle", timeout=60000)

    # Wait for the Angular design canvas to fully render
    page.wait_for_selector("canvas.upper-canvas", timeout=30000)
    page.wait_for_timeout(2000)  # extra buffer for Angular bindings

    # Stage background: div.stage-main.nbd-without-shadow
    stage = page.query_selector(".stage-main.nbd-without-shadow")
    if not stage:
        stage = page.query_selector(".stage-main-wrap")

    # Canvas: canvas.upper-canvas
    canvas = page.query_selector("canvas.upper-canvas")

    stage_style = stage.get_attribute("style") if stage else "not found"
    canvas_style = canvas.get_attribute("style") if canvas else "not found"

    stage_box = stage.bounding_box() if stage else None
    canvas_box = canvas.bounding_box() if canvas else None

    return stage_style, canvas_style, stage_box, canvas_box


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1920, "height": 1080})
    page = context.new_page()

    # Login
    page.goto(LOGIN_URL, wait_until="networkidle", timeout=30000)
    page.fill("input[name='username']", "mathias")
    page.fill("input[name='password']", "Castillo12345?")
    page.click("button[name='login']")
    page.wait_for_load_state("networkidle")
    print("Login done\n")

    stage_style, canvas_style, stage_box, canvas_box = get_px_dims(page, START_DESIGN_URL)

    print(f"Stage style  : {stage_style}")
    print(f"Canvas style : {canvas_style}")
    print(f"Stage box    : {stage_box}")
    print(f"Canvas box   : {canvas_box}")
    print()
    print("Expected:")
    print("  Stage  : width: 624px; height: 272.693px")
    print("  Canvas : width: 491.339px; height: 122.835px")

    browser.close()
