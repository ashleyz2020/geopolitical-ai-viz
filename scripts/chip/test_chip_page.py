"""Opens index.html (the chip page) from file:// in headless Chromium (software WebGL), checks hover, click, keyboard, touch,
reduced motion, ?capture=1 and ?embed=1, fails on any console error, and saves screenshots to screenshots/chip/.
Run:  python scripts/chip/test_chip_page.py   (needs: pip install playwright && python -m playwright install chromium)
Software WebGL is slow; the whole run takes a few minutes."""
import sys, time, json, pathlib, tempfile
from playwright.sync_api import sync_playwright
REPO = pathlib.Path(__file__).resolve().parents[2]
OUT = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "screenshots/chip"
OUT.mkdir(parents=True, exist_ok=True)
url = (REPO / "index.html").as_uri()
errors = []
def mock_host():
    """A stand-in page with the chip in an iframe on the right, to check ?embed=1."""
    f = pathlib.Path(tempfile.mkdtemp()) / "embed_mock.html"
    f.write_text('<!doctype html><html><body style="margin:0;background:#04060d;color:#e8f1ff;font:15px sans-serif">'
        '<header style="display:grid;grid-template-columns:1fr 1fr;align-items:center;padding:40px 32px;gap:24px">'
        '<div><h1 style="font-size:64px;margin:0">Embed test</h1><p>A page header with the chip embedded on the right.</p></div>'
        f'<iframe src="{url}?embed=1&bg=04060d" title="3D chip" style="width:100%;height:520px;border:0"></iframe>'
        '</header></body></html>')
    return f.as_uri()
def watch(pg, n):
    pg.on("console", lambda m: errors.append(f"{n} {m.type}: {m.text}") if m.type in ("error", "warning") else None)
    pg.on("pageerror", lambda e: errors.append(f"{n} pageerror: {e}"))
def pins(pg):
    """Where each chip part's label points, in page pixels (0 who, 1 compute, 2 narrow, 3 US, 4 China, 5 policy)."""
    return pg.evaluate("window.__chipAnchors()")
with sync_playwright() as p:
    b = p.chromium.launch(args=["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"])
    # desktop
    pg = b.new_page(viewport={"width": 1440, "height": 900}); watch(pg, "desktop")
    t0 = time.time(); pg.goto(url); pg.wait_for_function("window.__chipReady === true", timeout=180000)
    print("desktop: chip ready %.2fs after navigation; decode+parse %s ms" % (time.time() - t0, pg.evaluate("window.__chipLoadMs")))
    pg.wait_for_timeout(2500)
    # the one-time color intro after the pulses: each part in its section color, in menu order
    ts = pg.evaluate("window.__chipState().tourStart")
    seen = []
    for k in range(6):
        pg.evaluate(f"window.__setTime({ts + 0.3 + k * 0.6})"); pg.wait_for_timeout(150)
        seen.append(pg.evaluate("window.__chipState().hover"))
        if k == 1: pg.screenshot(path=str(OUT / "chip_tour.png"))
    print("intro tour ->", seen)
    pg.evaluate("window.__setTime(16.9)")   # hold the clock (after the 22 pulses and the color intro, at a peak of the glow's breathing)
    pg.screenshot(path=str(OUT / "chip_desktop_1440x900.png"))
    pp = pins(pg)
    for idx, label, dx, dy in [(3, "us_china", 0, 60), (1, "compute", 0, -12), (0, "who", 60, 25), (5, "policy", 0, -4)]:
        pg.mouse.move(pp[idx][0] + dx, pp[idx][1] + dy); pg.wait_for_timeout(1500)
        print("hover", label, "->", pg.evaluate("window.__chipState().hover"))
        pg.screenshot(path=str(OUT / f"chip_hover_{label}.png"))
    # click navigates
    pg.mouse.click(pp[1][0], pp[1][1] - 12)
    pg.wait_for_url("**/story/index.html#frame3", wait_until="commit", timeout=60000)
    print("click compute ->", pg.url.split("m8_prototype/")[-1]); pg.goto("about:blank")
    pg.goto(url); pg.wait_for_function("window.__chipReady === true", timeout=180000)
    pg.evaluate("window.__setTime(16.9)"); pg.mouse.move(5, 5)
    for _ in range(4): pg.keyboard.press("Tab")
    print("keyboard focus ->", pg.evaluate("document.activeElement.textContent.slice(0,40)"), "| hover", pg.evaluate("window.__chipState().hover"))
    pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / "chip_desktop_full.png"), full_page=True)
    pg.close()
    # mobile
    ctx = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = ctx.new_page(); pg.set_default_timeout(150000); watch(pg, "mobile")
    t0 = time.time(); pg.goto(url); pg.wait_for_function("window.__chipReady === true", timeout=180000)
    print("mobile: chip ready %.2fs" % (time.time() - t0))
    pg.wait_for_timeout(2500)
    pg.evaluate("window.__setTime(16.9)")
    pg.screenshot(path=str(OUT / "chip_mobile_390x844.png"))
    pg.evaluate("document.getElementById('stage').scrollIntoView({block:'center'})"); pg.wait_for_timeout(1200)
    pp = pins(pg); pg.touchscreen.tap(pp[4][0], pp[4][1] + 30); pg.wait_for_timeout(1500)
    print("tap ->", pg.evaluate("window.__chipState().hover"), "| still on", pg.url.split("m8_prototype/")[-1])
    pg.screenshot(path=str(OUT / "chip_mobile_tap.png"))
    pg.evaluate("document.getElementById('sections').scrollIntoView()"); pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / "chip_mobile_sections.png"))
    ctx.close()
    # reduced motion + capture mode
    ctx = b.new_context(viewport={"width": 1280, "height": 800}, reduced_motion="reduce")
    pg = ctx.new_page(); watch(pg, "reduced"); pg.goto(url); pg.wait_for_function("window.__chipReady === true", timeout=180000)
    pg.wait_for_timeout(1500); print("reduced:", pg.evaluate("window.__chipState()"), "| ticker:", pg.evaluate("document.getElementById('ticker').innerText"))
    pg.screenshot(path=str(OUT / "chip_reduced_motion.png")); ctx.close()
    ctx = b.new_context(viewport={"width": 1280, "height": 720})
    pg = ctx.new_page(); watch(pg, "capture"); pg.goto(url + "?capture=1"); pg.wait_for_function("window.__heroReady === true", timeout=180000)
    pg.evaluate("window.__setTime(9.04)"); pg.wait_for_timeout(300)
    pg.screenshot(path=str(OUT / "chip_capture_t9.png")); ctx.close()
    ctx = b.new_context(viewport={"width": 1280, "height": 640})
    pg = ctx.new_page(); watch(pg, "embed"); pg.goto(mock_host())
    fr = pg.frames[1]; fr.wait_for_function("window.__chipReady === true", timeout=180000)
    fr.evaluate("window.__setTime(16.9)"); pg.wait_for_timeout(800)
    pg.screenshot(path=str(OUT / "chip_embed_mock.png")); ctx.close()
    b.close()
print("console errors:", json.dumps(errors, indent=1))
sys.exit(1 if errors else 0)
