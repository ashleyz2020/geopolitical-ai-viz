"""Layout check for story/index.html: screenshots every screen at five window sizes and flags layout problems.

Run from anywhere:  python scripts/qa_layout.py   (needs Playwright)
Writes screenshots/qa/<width>x<height>/NN.png plus a step-by-step set (hero_N.png, frame5_N.png),
and prints every problem it finds. Exit code 1 if anything is flagged.

What counts as a problem:
- two pieces of visible text overlapping each other
- text covered by another element (the chip menu, a sticky chart), except the intended scrollytelling cases
- text sticking out of its card or chart
- the page or a card scrolling sideways
- an embedded dashboard that needs its own scrollbar, or has overlapping text inside it
- text with less than 4.5:1 contrast (3:1 for large text)
- a tooltip that opens partly off screen
"""
import json
import pathlib
import sys

from playwright.sync_api import sync_playwright

REPO = pathlib.Path(__file__).resolve().parent.parent
OUT = REPO / "screenshots" / "qa"
VIEWPORTS = [(1440, 900), (1280, 800), (1920, 1080), (1024, 768), (390, 844)]

DETECT = r"""
() => {
  const vw = innerWidth, vh = innerHeight, out = [];
  const label = el => {
    const parts = [];
    for (let e = el; e && e.nodeType === 1 && parts.length < 3; e = e.parentElement)
      parts.push(e.tagName.toLowerCase() + (e.id ? "#" + e.id : "") + (e.classList && e.classList.length ? "." + [...e.classList].join(".") : ""));
    return parts.join(" < ");
  };
  const opac = el => {
    let o = 1;
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === "none" || cs.visibility === "hidden") return 0;
      o *= parseFloat(cs.opacity);
    }
    return o;
  };
  const rgba = s => { const m = (s || "").match(/[\d.]+/g); if (!m) return null; return [+m[0], +m[1], +m[2], m.length > 3 ? +m[3] : 1]; };
  const lum = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : Math.pow((v + .055) / 1.055, 2.4); };
    return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); };
  const contrast = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
  // the color behind an element: composite every background up the tree onto the page navy.
  // A gradient counts as its lightest solid stop (the worst case for light text).
  const bgOf = el => {
    const layers = [];
    for (let e = el; e && e.nodeType === 1; e = e.parentElement) {
      const cs = getComputedStyle(e);
      const c = rgba(cs.backgroundColor);
      if (c && c[3] > 0) layers.push(c);
      if (cs.backgroundImage && cs.backgroundImage.includes("linear-gradient")) {
        const stops = (cs.backgroundImage.match(/rgba?\([^)]+\)/g) || []).map(rgba).filter(x => x[3] > .5);
        if (stops.length) layers.push(stops.sort((a, b) => lum(b) - lum(a))[0]);
      }
      if (c && c[3] >= 1) break;
    }
    let col = [11, 21, 48];
    for (let i = layers.length - 1; i >= 0; i--) col = over(layers[i], col);
    return col;
  };
  const related = (a, b) => a === b || a.contains(b) || b.contains(a);
  const sameSvg = (el, top) => el.closest("svg") && top.closest("svg") === el.closest("svg");
  // text sitting under something on purpose: scroll steps passing under a sticky chart, and the
  // small corner menu button (a floating control, listed separately in the report)
  const intended = (el, top) => (el.closest(".hstep") && top.closest(".hero-graphic")) ||
                                (el.closest(".step") && top.closest(".scrolly-graphic")) ||
                                (el.closest(".scrolly-graphic") && top.closest(".step")) ||
                                (el.closest(".hstep") && top.closest(".hstep"));
  const fab = top => top.closest(".chip-toggle");
  // 1. collect visible text boxes
  const boxes = [];
  const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (tw.nextNode()) {
    const t = tw.currentNode, el = t.parentElement;
    if (!t.textContent.trim() || !el || el.closest("svg, script, style, .skip")) continue;
    const o = opac(el); if (o < .15) continue;
    const r = document.createRange(); r.selectNodeContents(t);
    for (const rc of r.getClientRects()) {
      if (rc.width < 2 || rc.height < 2 || rc.bottom < 0 || rc.top > vh) continue;
      boxes.push({ el, o, text: t.textContent.trim().slice(0, 50), r: { l: rc.left, t: rc.top + rc.height * .18, r: rc.right, b: rc.bottom - rc.height * .18 } });
    }
  }
  document.querySelectorAll("svg text").forEach(el => {
    if (el.closest("defs")) return;
    const o = opac(el); if (o < .15) return;
    const rc = el.getBoundingClientRect();
    if (rc.width < 2 || rc.bottom < 0 || rc.top > vh) return;
    boxes.push({ el, o, svg: true, text: el.textContent.trim().slice(0, 50), r: { l: rc.left, t: rc.top + rc.height * .2, r: rc.right, b: rc.bottom - rc.height * .2 } });
  });

  // 2. text on text: only a problem when both are actually showing at the spot where they meet
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    if (a.el === b.el || a.el.contains(b.el) || b.el.contains(a.el)) continue;
    const w = Math.min(a.r.r, b.r.r) - Math.max(a.r.l, b.r.l), h = Math.min(a.r.b, b.r.b) - Math.max(a.r.t, b.r.t);
    if (w <= 1.5 || h <= 1.5) continue;
    const px = (Math.max(a.r.l, b.r.l) + Math.min(a.r.r, b.r.r)) / 2, py = (Math.max(a.r.t, b.r.t) + Math.min(a.r.b, b.r.b)) / 2;
    const top = document.elementFromPoint(px, py);
    if (!top) continue;
    const ra = related(a.el, top) || sameSvg(a.el, top), rb = related(b.el, top) || sameSvg(b.el, top);
    if (ra && !rb) { if (!intended(b.el, top) && !fab(top)) out.push({ kind: "covered", a: b.text, where: label(b.el), by: label(top) }); continue; }
    if (rb && !ra) { if (!intended(a.el, top) && !fab(top)) out.push({ kind: "covered", a: a.text, where: label(a.el), by: label(top) }); continue; }
    if (!ra && !rb && (intended(a.el, top) || intended(b.el, top) || fab(top))) continue;
    out.push({ kind: "text overlap", a: a.text, b: b.text, where: label(a.el) + "  |  " + label(b.el) });
  }

  // 3. covered text, text outside its card, contrast
  for (const bx of boxes) {
    const cx = (bx.r.l + bx.r.r) / 2, cy = (bx.r.t + bx.r.b) / 2;
    if (cx < 0 || cx > vw || cy < 0 || cy > vh) continue;
    const top = document.elementFromPoint(cx, cy);
    if (top && !(related(bx.el, top) || (bx.svg && sameSvg(bx.el, top)))) {
      if (fab(top)) out.push({ kind: "under the corner menu button (floating control)", a: bx.text });
      else if (!intended(bx.el, top)) out.push({ kind: "covered", a: bx.text, where: label(bx.el), by: label(top) });
    }
    const box = bx.el.closest(".fig, .card-wip, .step > *, .takeaways li, .hd, .lpy, .csc");
    if (box) {
      const br = box.getBoundingClientRect();
      if (bx.r.l < br.left - 1 || bx.r.r > br.right + 1) out.push({ kind: "outside its card", a: bx.text, where: label(bx.el), card: label(box) });
    }
    if (bx.r.l < -1 || bx.r.r > vw + 1) out.push({ kind: "off screen", a: bx.text, where: label(bx.el) });
    if (bx.o > .9) {
      const cs = getComputedStyle(bx.el);
      const fg = rgba(bx.svg ? cs.fill : cs.color);
      if (fg && fg[3] > .5 && !(bx.svg && /url|none/.test(cs.fill))) {
        const size = parseFloat(cs.fontSize), bold = parseInt(cs.fontWeight) >= 700;
        const need = size >= 24 || (size >= 18.6 && bold) ? 3 : 4.5;
        const c = contrast(fg, bgOf(bx.el));
        if (c < need - .05) out.push({ kind: "low contrast", a: bx.text, where: label(bx.el), ratio: c.toFixed(2), need });
      }
    }
  }

  // 4. sideways scrolling
  if (document.documentElement.scrollWidth > document.documentElement.clientWidth + 1)
    out.push({ kind: "page scrolls sideways", a: document.documentElement.scrollWidth + " > " + document.documentElement.clientWidth });
  document.querySelectorAll(".fig, .card-wip, .frame, .act-open, .hero-scrolly").forEach(el => {
    if (el.scrollWidth > el.clientWidth + 1 && getComputedStyle(el).overflowX !== "visible")
      out.push({ kind: "card scrolls sideways", a: label(el) });
    const r = el.getBoundingClientRect();
    if (r.right > vw + 1 && r.bottom > 0 && r.top < vh) out.push({ kind: "wider than screen", a: label(el), right: Math.round(r.right) });
  });
  return out;
}
"""

FRAME_CHECK = r"""
() => {
  const out = [];
  const de = document.documentElement;
  if (de.scrollHeight > innerHeight + 2) out.push({ kind: "iframe needs a scrollbar", a: de.scrollHeight + " > " + innerHeight });
  if (de.scrollWidth > innerWidth + 2) out.push({ kind: "iframe scrolls sideways", a: de.scrollWidth + " > " + innerWidth });
  const boxes = [];
  document.querySelectorAll("svg text, .legend span, .status b, h2, .hint, .note, label").forEach(el => {
    const cs = getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || el.closest("[style*='display: none']")) return;
    let hidden = false; for (let e = el; e && e.nodeType === 1; e = e.parentElement) if (getComputedStyle(e).display === "none") hidden = true;
    if (hidden || !el.textContent.trim()) return;
    const r = el.getBoundingClientRect(); if (r.width < 2) return;
    boxes.push({ el, t: el.textContent.trim().slice(0, 40), r: { l: r.left, t: r.top + r.height * .2, r: r.right, b: r.bottom - r.height * .2 } });
  });
  for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {
    const a = boxes[i], b = boxes[j];
    if (a.el.contains(b.el) || b.el.contains(a.el)) continue;
    const w = Math.min(a.r.r, b.r.r) - Math.max(a.r.l, b.r.l), h = Math.min(a.r.b, b.r.b) - Math.max(a.r.t, b.r.t);
    if (w > 1.5 && h > 1.5) out.push({ kind: "text overlap in iframe", a: a.t, b: b.t });
  }
  return out;
}
"""


def settle(page, ms=1500):
    page.wait_for_timeout(ms)


def run_viewport(browser, w, h, problems):
    tag = f"{w}x{h}"
    d = OUT / tag
    d.mkdir(parents=True, exist_ok=True)
    for old in d.glob("*.png"):
        old.unlink()
    page = browser.new_page(viewport={"width": w, "height": h})
    errs = []
    page.on("console", lambda m: errs.append(m.text) if m.type in ("error", "warning") else None)
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto((REPO / "story" / "index.html").as_uri())
    page.add_style_tag(content="html{scroll-behavior:auto!important}")
    settle(page, 1800)
    # load everything once (iframes, draw-ins), then come back to the top
    total = page.evaluate("document.documentElement.scrollHeight")
    for y in range(0, total, h // 2):
        page.evaluate(f"window.scrollTo(0,{y})")
        page.wait_for_timeout(120)
    settle(page, 1500)

    def check(name):
        for p in page.evaluate(DETECT):
            p["at"] = f"{tag} {name}"
            problems.append(p)

    # every screen, top to bottom
    total = page.evaluate("document.documentElement.scrollHeight")
    n, y = 0, 0
    while y < total:
        page.evaluate(f"window.scrollTo(0,{y})")
        settle(page, 1000)
        page.screenshot(path=str(d / f"{n:02d}.png"))
        check(f"screen {n:02d}")
        n += 1
        y += h
    # every scroll step of the hero and of frame 5
    for sel, name in ((".hstep", "hero"), ("#frame5 .step", "frame5")):
        for i in range(page.locator(sel).count()):
            page.evaluate(f"(() => {{ const s = document.querySelectorAll('{sel}')[{i}];"
                          f" window.scrollTo(0, s.getBoundingClientRect().top + scrollY - innerHeight * 0.35); }})()")
            settle(page, 1400)
            page.screenshot(path=str(d / f"{name}_{i}.png"))
            check(f"{name} step {i}")
    # embedded dashboards
    for f in page.frames[1:]:
        for p in f.evaluate(FRAME_CHECK):
            p["at"] = f"{tag} iframe {f.url.split('id=')[-1]}"
            problems.append(p)
    # tooltips stay on screen: hover near the right edge of the country chart and of the hero dots
    for sel in ("#countryShare .csc-overlay", "#heroDots svg"):
        loc = page.locator(sel).first
        loc.scroll_into_view_if_needed()
        settle(page, 600)
        box = loc.bounding_box()
        if not box:
            continue
        for fx in (0.97, 0.03):
            page.mouse.move(box["x"] + box["width"] * fx, box["y"] + box["height"] * 0.85)
            page.wait_for_timeout(250)
            for tip in (".csc-tip.on", ".hd-tip.on"):
                t = page.locator(tip)
                if t.count():
                    tb = t.first.bounding_box()
                    if tb and (tb["x"] < 0 or tb["x"] + tb["width"] > w + 1 or tb["y"] < 0 or tb["y"] + tb["height"] > h + 1):
                        problems.append({"kind": "tooltip off screen", "a": tip, "at": f"{tag} {sel} x={fx}"})
    for e in errs:
        problems.append({"kind": "console", "a": e, "at": tag})
    page.close()
    return n


def main():
    problems = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        only = sys.argv[1:]   # optional: e.g. 390x844 1024x768
        for w, h in [v for v in VIEWPORTS if not only or f"{v[0]}x{v[1]}" in only]:
            n = run_viewport(b, w, h, problems)
            print(f"{w}x{h}: {n} screens")
        b.close()
    # the corner menu button floats over whatever scrolls under it (by design); count it, don't fail on it
    floating = [p for p in problems if p["kind"].startswith("under the corner")]
    problems = [p for p in problems if not p["kind"].startswith("under the corner")]
    print(f"{len(floating)} text spots pass under the floating corner menu button while scrolling (by design)")
    # one line per distinct problem
    seen = {}
    for pr in problems:
        key = json.dumps({k: v for k, v in pr.items() if k != "at"}, sort_keys=True)
        seen.setdefault(key, []).append(pr["at"])
    for key, ats in seen.items():
        print(key, "\n    at:", ", ".join(ats[:4]) + (f" (+{len(ats) - 4} more)" if len(ats) > 4 else ""))
    print(f"{len(seen)} distinct problems")
    sys.exit(1 if seen else 0)


if __name__ == "__main__":
    main()
