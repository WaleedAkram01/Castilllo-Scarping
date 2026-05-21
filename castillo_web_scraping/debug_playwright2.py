"""Extract stage.config dimensions directly from AngularJS scope."""
from playwright.sync_api import sync_playwright

LOGIN_URL = "https://castillo-valere.com/mijn-account"
START_DESIGN_URL = "https://castillo-valere.com/create-your-own/?product_id=2718&view=m"

JS_GET_DIMS = """
() => {
    // Try AngularJS scope on stage element
    var stageEl = document.querySelector('.stage-main-wrap');
    if (!stageEl) return {error: 'stage-main-wrap not found'};

    var scope = angular.element(stageEl).scope();
    if (!scope) return {error: 'no scope'};

    var cfg = scope.stage ? scope.stage.config : null;
    var states = scope.stage ? scope.stage.states : null;

    if (!cfg) return {error: 'no stage config', scopeKeys: Object.keys(scope)};

    // Current scale ratio
    var scaleRatio = 1;
    if (states && states.scaleRange && states.currentScaleIndex !== undefined) {
        scaleRatio = states.scaleRange[states.currentScaleIndex].ratio;
    }

    return {
        cwidth:        cfg.cwidth,
        cheight:       cfg.cheight,
        scaleRatio:    scaleRatio,
        renderedStageW: cfg.cwidth * scaleRatio,
        renderedStageH: cfg.cheight * scaleRatio,
        scaleRange:    states ? states.scaleRange : null,
        currentIdx:    states ? states.currentScaleIndex : null,
    };
}
"""

JS_GET_CANVAS = """
() => {
    // Get canvas area dimensions from the design zone
    var canvasContainer = document.querySelector('.canvas-container');
    if (!canvasContainer) return {error: 'canvas-container not found'};

    var style = window.getComputedStyle(canvasContainer);
    var upperCanvas = document.querySelector('canvas.upper-canvas');
    var upperStyle = upperCanvas ? window.getComputedStyle(upperCanvas) : null;

    return {
        containerWidth:  canvasContainer.offsetWidth,
        containerHeight: canvasContainer.offsetHeight,
        upperCanvasW: upperCanvas ? upperCanvas.offsetWidth : null,
        upperCanvasH: upperCanvas ? upperCanvas.offsetHeight : null,
        upperStyleW:  upperStyle ? upperStyle.width : null,
        upperStyleH:  upperStyle ? upperStyle.height : null,
    };
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    context = browser.new_context(viewport={"width": 1920, "height": 1080})
    page = context.new_page()

    page.goto(LOGIN_URL, wait_until="networkidle", timeout=30000)
    page.fill("input[name='username']", "mathias")
    page.fill("input[name='password']", "Castillo12345?")
    page.click("button[name='login']")
    page.wait_for_load_state("networkidle")
    print("Login done\n")

    page.goto(START_DESIGN_URL, wait_until="networkidle", timeout=60000)
    page.wait_for_selector("canvas.upper-canvas", timeout=30000)
    page.wait_for_timeout(3000)

    result = page.evaluate(JS_GET_DIMS)
    print("Stage config from Angular scope:")
    for k, v in result.items():
        print(f"  {k}: {v}")

    canvas_result = page.evaluate(JS_GET_CANVAS)
    print("\nCanvas container dims:")
    for k, v in canvas_result.items():
        print(f"  {k}: {v}")

    # Also get inline styles directly
    stage_style = page.query_selector(".stage-main.nbd-without-shadow")
    upper_canvas = page.query_selector("canvas.upper-canvas")
    print(f"\nstage-main inline style: {stage_style.get_attribute('style') if stage_style else 'not found'}")
    print(f"upper-canvas inline style: {upper_canvas.get_attribute('style') if upper_canvas else 'not found'}")

    print("\n\nExpected: Stage 624x272.693  Canvas 491.339x122.835")

    browser.close()
