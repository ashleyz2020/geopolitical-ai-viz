"""Open every page in headless Chromium, fail on any console error, and save screenshots.

Needs Playwright:  pip install playwright && python -m playwright install chromium
Run from anywhere:  python scripts/render_screenshots.py

Also renders story/drafts/drafts.html into the two draft PNGs used by the story page.
"""
import pathlib
import sys

from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
SHOTS = REPO / "screenshots"
errors = []


def open_page(browser, rel, width=1280, height=900, scale=2):
    page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=scale)
    page.on("console", lambda m: errors.append(f"{rel}: {m.type}: {m.text}") if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: errors.append(f"{rel}: pageerror: {e}"))
    path, _, query = rel.partition("?")
    page.goto((REPO / path).as_uri() + ("?" + query if query else ""))
    page.wait_for_timeout(700)
    return page


def scroll_through(page):
    """Scroll to the bottom in steps so lazy iframes load and scroll steps fire, then back to the top."""
    total = page.evaluate("document.documentElement.scrollHeight")
    for y in range(0, total + 600, 500):
        page.mouse.wheel(0, 500)
        page.wait_for_timeout(60)
    page.wait_for_timeout(1200)
    page.evaluate("window.scrollTo(0, 0)")
    page.wait_for_timeout(1800)


def stitch(page, out):
    import io
    from PIL import Image
    page.add_style_tag(content="html{scroll-behavior:auto!important} .chipnav,.progress{display:none!important}")
    total = page.evaluate("document.documentElement.scrollHeight")
    vw, vh = page.viewport_size["width"], page.viewport_size["height"]
    sheet = Image.new("RGB", (vw, total), "white")
    y = 0
    while y < total:
        page.evaluate(f"window.scrollTo(0, {y})")
        page.wait_for_timeout(1700)
        top = page.evaluate("window.scrollY")
        tile = Image.open(io.BytesIO(page.screenshot()))
        sheet.paste(tile.crop((0, y - top, vw, vh)), (0, y))
        y += vh
    sheet.save(out)


def main():
    SHOTS.mkdir(exist_ok=True)
    with sync_playwright() as p:
        # keep iframes in the same process so full-page captures include them
        b = p.chromium.launch(args=["--disable-features=IsolateOrigins,site-per-process", "--disable-site-isolation-trials"])

        # design drafts -> story/img
        pg = open_page(b, "story/drafts/drafts.html", 900, 1000)
        pg.locator("#frame1").screenshot(path=str(REPO / "story/img/draft_frame1_hook.png"))
        pg.locator("#frame7").screenshot(path=str(REPO / "story/img/draft_frame7_bubbles.png"))
        pg.close()
        pg = open_page(b, "story/drafts/drafts.html?theme=dark", 900, 1000)
        pg.locator("#frame1").screenshot(path=str(REPO / "story/img/draft_frame1_hook_dark.png"))
        pg.locator("#frame7").screenshot(path=str(REPO / "story/img/draft_frame7_bubbles_dark.png"))
        pg.close()

        # country share chart, plain and with the year tooltip and an event tooltip
        pg = open_page(b, "country-share/index.html", 1100, 1000)
        pg.screenshot(path=str(SHOTS / "country_share.png"), full_page=True)
        box = pg.locator(".csc-overlay").bounding_box()
        pg.mouse.move(box["x"] + box["width"] * 0.80, box["y"] + box["height"] * 0.5)
        pg.wait_for_timeout(300)
        pg.locator(".csc").screenshot(path=str(SHOTS / "country_share_tooltip.png"))
        ev = pg.locator(".csc-ev.main").bounding_box()
        pg.mouse.move(ev["x"] + ev["width"] / 2, ev["y"] + ev["height"] * 0.7)
        pg.wait_for_timeout(300)
        pg.locator(".csc").screenshot(path=str(SHOTS / "country_share_event_tooltip.png"))
        pg.mouse.move(5, 5)
        pg.click("text=Stacked share")
        pg.wait_for_timeout(400)
        pg.locator(".csc").screenshot(path=str(SHOTS / "country_share_stacked.png"))
        pg.close()

        # Prototype B on its own, default view and hovering OpenAI
        pg = open_page(b, "prototype-who-builds/index.html", 1200, 1200)
        pg.screenshot(path=str(SHOTS / "prototype_b.png"), full_page=True)
        pg.close()
        pg = open_page(b, "prototype-who-builds/index.html?range=2012-2016", 1200, 1200)
        pg.screenshot(path=str(SHOTS / "prototype_b_2012_2016.png"), full_page=True)
        pg.close()
        pg = open_page(b, "prototype-who-builds/index.html?theme=dark", 1200, 1200)
        pg.screenshot(path=str(SHOTS / "prototype_b_dark.png"), full_page=True)
        pg.close()
        pg = open_page(b, "country-share/index.html?theme=dark", 1100, 1000)
        pg.screenshot(path=str(SHOTS / "country_share_dark.png"), full_page=True)
        pg.close()

        # the story page: hero steps first, then everything else
        pg = open_page(b, "story/index.html", 1280, 900)
        pg.wait_for_timeout(1800)
        pg.screenshot(path=str(SHOTS / "story_hero_step0.png"))
        for i in range(1, 4):
            pg.evaluate(f"window.scrollTo(0, document.querySelectorAll('.hstep')[{i}].offsetTop - innerHeight * 0.3)")
            pg.wait_for_timeout(2200)
            pg.screenshot(path=str(SHOTS / f"story_hero_step{i}.png"))
        pg.evaluate("window.scrollTo(0, 0)")
        scroll_through(pg)
        pg.screenshot(path=str(SHOTS / "story_top.png"))
        for f in ("frame1", "frame2", "frame3", "frame6", "frame7", "frame8"):
            pg.locator(f"#{f}").screenshot(path=str(SHOTS / f"story_{f}.png"))
        pg.locator("#frame4").scroll_into_view_if_needed()
        pg.click("#frame4 .seg button[data-range='2025-2025']")
        pg.wait_for_timeout(800)
        pg.locator("#frame4").screenshot(path=str(SHOTS / "story_frame4_2025.png"))
        for i in range(3):
            pg.locator(f"#frame5 .step[data-step='{i}']").scroll_into_view_if_needed()
            pg.evaluate(f"window.scrollBy(0, document.querySelector(\"#frame5 .step[data-step='{i}']\").getBoundingClientRect().top - innerHeight * 0.3)")
            pg.wait_for_timeout(700)
            pg.screenshot(path=str(SHOTS / f"story_frame5_step{i}.png"))
        pg.close()

        # full page: headless Chromium skips painting iframes that are off screen in a full-page capture,
        # so stitch it together from one screenshot per screen instead (nav hidden so it isn't repeated)
        pg = open_page(b, "story/index.html", 1280, 900, scale=1)
        scroll_through(pg)
        stitch(pg, SHOTS / "story_full.png")
        pg.close()

        # phone width
        pg = open_page(b, "story/index.html", 390, 844)
        scroll_through(pg)
        pg.screenshot(path=str(SHOTS / "story_phone_top.png"))
        pg.evaluate("window.scrollTo(0, document.querySelectorAll('.hstep')[3].offsetTop - innerHeight * 0.3)")
        pg.wait_for_timeout(2200)
        pg.screenshot(path=str(SHOTS / "story_phone_hero_step3.png"))
        pg.locator("#frame5 .step[data-step='2']").scroll_into_view_if_needed()
        pg.wait_for_timeout(700)
        pg.screenshot(path=str(SHOTS / "story_phone_frame5.png"))
        overflow = pg.evaluate("document.documentElement.scrollWidth > document.documentElement.clientWidth")
        if overflow:
            errors.append("story/index.html: horizontal scroll at 390px wide")
        pg.close()

        b.close()

    print("screenshots in", SHOTS.relative_to(REPO))
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("no console errors")


if __name__ == "__main__":
    main()
