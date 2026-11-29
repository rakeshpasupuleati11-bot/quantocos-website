"""Check restored inner pages: overflow, broken images, missing art, console errors."""
import asyncio
import sys
from pathlib import Path
from urllib.parse import quote

from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
PAGES = ["capabilities.html", "capabilities/creative.html", "capabilities/strategy.html",
         "pricing.html", "solutions/growth-marketing.html", "contact.html",
         "industries/retail.html", "why-quantocos.html"]
VIEWPORTS = [(1920, 1080), (1440, 900), (1366, 768), (1024, 768), (768, 1024), (390, 844), (360, 800)]


def url(rel):
    return "file:///" + quote(str((ROOT / rel).resolve()).replace("\\", "/"))


async def main():
    rows = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        for rel in PAGES:
            for w, h in VIEWPORTS:
                pg = await b.new_page(viewport={"width": w, "height": h})
                errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.on("requestfailed", lambda r: errs.append("FAILED " + r.url) if "fonts/" not in r.url else None)
                await pg.goto(url(rel), wait_until="load")
                await pg.wait_for_timeout(700)
                d = await pg.evaluate("""() => {
                  const de = document.documentElement;
                  const broken = [...document.images].filter(i => i.complete && i.naturalWidth === 0).map(i => i.getAttribute('src'));
                  const svgArt = [...document.querySelectorAll('img')].filter(i => (i.getAttribute('src')||'').includes('assets/v2/art/')).map(i => i.getAttribute('src'));
                  const over = [...document.querySelectorAll('body *')].filter(e => {
                    const r = e.getBoundingClientRect();
                    return r.right > de.clientWidth + 2 && r.width > 0 && getComputedStyle(e).position !== 'fixed';
                  }).slice(0, 4).map(e => (e.className || e.tagName).toString().slice(0, 40));
                  return {sw: de.scrollWidth, cw: de.clientWidth, broken, svgArt, over,
                          h1: document.querySelectorAll('h1').length};
                }""")
                badge = "" if d["sw"] <= d["cw"] + 1 else f" OVERFLOW +{d['sw'] - d['cw']}"
                if d["broken"] or d["svgArt"] or d["h1"] != 1 or badge or errs:
                    rows.append(f"{rel} @{w}x{h}: h1={d['h1']} broken={d['broken']} svgArt={d['svgArt']} over={d['over']}{badge} errs={errs[:2]}")
                if w == 1440 and rel in ("capabilities/creative.html", "pricing.html", "contact.html"):
                    shot = ROOT / "QA" / "review" / ("inner-" + rel.replace("/", "-") + ".png")
                    shot.parent.mkdir(parents=True, exist_ok=True)
                    await pg.screenshot(path=str(shot))
                await pg.close()
        await b.close()
    print("\n".join(rows) if rows else "all inner checks clean")
    print(f"{len(PAGES) * len(VIEWPORTS)} page/viewport combinations")


asyncio.run(main())
