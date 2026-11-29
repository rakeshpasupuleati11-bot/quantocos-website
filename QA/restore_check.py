"""Compare the restored homepage's section stack against the 27 Nov Figma capture.

Prints each top-level section's rendered height at 1920x1080 so it can be read
against the capture's recorded frame heights, plus overflow and console errors.
"""
import asyncio
import sys
from pathlib import Path
from urllib.parse import quote

from playwright.async_api import async_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "index.html"

# frame heights recorded in the html.to.design capture (1920 viewport)
CAPTURE = [
    ("hero", 1200.0),
    ("facts", 52.5),
    ("commercial", 795.5),
    ("problems", 748.6),
    ("solution", 793.8),
    ("pods", 951.2),
    ("workspace", 935.9),
    ("how", 1144.2),
    ("deliverables", 2458.4),
    ("plans", 1289.1),
    ("planner", 1310.6),
    ("pilot", 626.8),
    ("compare", 1183.6),
    ("trust", 1036.7),
    ("faq", 599.0),
    ("start", 649.4),
]


async def main():
    errs = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1920, "height": 1200})
        pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "CORS" not in m.text and "font" not in m.text.lower() else None)
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("requestfailed", lambda r: errs.append("FAILED " + r.url))
        await pg.goto("file:///" + quote(str(PAGE).replace("\\", "/")), wait_until="load")
        await pg.wait_for_timeout(1200)
        data = await pg.evaluate(
            """() => {
              const out = [];
              const main = document.querySelector('main');
              for (const el of main.children) {
                const row = {id: el.id || el.className, h: Math.round(el.getBoundingClientRect().height * 10) / 10};
                if (row.h > 2000 && !el.id) {
                  row.kids = [...el.children].map(c => ({c: (c.id || c.className || c.tagName).slice(0, 40), h: Math.round(c.getBoundingClientRect().height)}));
                }
                out.push(row);
              }
              const pins = [...document.querySelectorAll('.pin-spacer')].map(p => ({
                host: (p.firstElementChild && (p.firstElementChild.id || p.firstElementChild.className || '')).toString().slice(0, 50),
                h: Math.round(p.getBoundingClientRect().height)}));
              return {out, pins, docH: Math.round(document.documentElement.scrollHeight),
                      sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth,
                      h1: document.querySelectorAll('h1').length};
            }"""
        )
        shot = ROOT / "QA" / "review" / "restore-home-1920.png"
        shot.parent.mkdir(parents=True, exist_ok=True)
        await pg.screenshot(path=str(shot), full_page=False)
        await b.close()

    print("H1:", data["h1"], "| document height:", data["docH"], "| overflow:", data["sw"] > data["cw"])
    for item in data["out"]:
        print(f"{str(item['id'])[:20]:20} {item['h']:9.1f}")
        for k in item.get("kids", []):
            print(f"    - {k['c']:40} {k['h']}")
    print("pin-spacers:", data["pins"] or "none")
    print("console errors:", errs[:5] or "none")


asyncio.run(main())
