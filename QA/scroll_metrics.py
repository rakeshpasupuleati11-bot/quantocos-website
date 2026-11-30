"""Homepage scroll metrics: before/after comparison at desktop and mobile widths."""
import asyncio
import json
import sys
from pathlib import Path

from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()

JS = """() => {
  const doc = document.documentElement;
  const top = sel => { const el = document.querySelector(sel); return el ? Math.round(el.getBoundingClientRect().top + scrollY) : null; };
  const secs = [...document.querySelectorAll('section')].map(s => ({
    id: s.id || s.className.split(' ')[0],
    top: Math.round(s.getBoundingClientRect().top + scrollY),
    h: Math.round(s.getBoundingClientRect().height)
  }));
  const main = document.querySelector('main') || document.body;
  const words = (main.innerText || '').trim().split(/\\s+/).filter(Boolean).length;
  return {
    scrollHeight: doc.scrollHeight,
    viewport: innerHeight,
    scrollDistance: doc.scrollHeight - innerHeight,
    viewports: +((doc.scrollHeight - innerHeight) / innerHeight).toFixed(2),
    sections: secs.length,
    words,
    toPlans: top('#plans'),
    toPlanner: top('#pricing'),
    toPilot: top('#pilot-band'),
    toCompare: top('#compare'),
    toStart: top('#start'),
    heights: secs
  };
}"""


async def run(pw, w, h, tag):
    b = await pw.chromium.launch()
    ctx = await b.new_context(viewport={"width": w, "height": h})
    pg = await ctx.new_page()
    await pg.goto(URL, wait_until="load")
    await pg.wait_for_timeout(2500)
    m = await pg.evaluate(JS)
    print(f"[{tag} {w}x{h}] height={m['scrollHeight']} scroll={m['scrollDistance']} "
          f"viewports={m['viewports']} sections={m['sections']} words={m['words']} "
          f"plans={m['toPlans']} planner={m['toPlanner']} pilot={m['toPilot']} "
          f"compare={m['toCompare']} start={m['toStart']}")
    for s in m["heights"]:
        print(f"    {s['id']:<14} top={s['top']:>6} h={s['h']:>6}")
    await b.close()
    return m


async def main():
    out = {}
    async with async_playwright() as pw:
        out["desktop"] = await run(pw, 1440, 900, sys.argv[1] if len(sys.argv) > 1 else "run")
        out["mobile"] = await run(pw, 390, 844, sys.argv[1] if len(sys.argv) > 1 else "run")
    tag = sys.argv[1] if len(sys.argv) > 1 else "run"
    (ROOT / "QA" / f"scroll-{tag}.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


asyncio.run(main())
