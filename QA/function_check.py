"""Smoke-test the interactive components that the restoration could have broken."""
import asyncio
import sys
from pathlib import Path
from urllib.parse import quote

from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent


def url(rel):
    return "file:///" + quote(str((ROOT / rel).resolve()).replace("\\", "/"))


async def check():
    out = []
    async with async_playwright() as pw:
        b = await pw.chromium.launch()
        pg = await b.new_page(viewport={"width": 1440, "height": 900})
        pg.on("pageerror", lambda e: out.append("JS ERROR " + str(e)))

        await pg.goto(url("index.html"), wait_until="load")
        await pg.wait_for_timeout(900)

        # drawer (mobile width only — the burger is hidden on desktop)
        await pg.set_viewport_size({"width": 390, "height": 844})
        await pg.wait_for_timeout(300)
        toggle = pg.locator("[data-drawer-open], .nav__toggle, [aria-controls='drawer']").first
        if await toggle.count() and await toggle.is_visible():
            await toggle.click()
            await pg.wait_for_timeout(450)
            state = await pg.evaluate("""() => {
              const d = document.querySelector('.drawer, #drawer');
              return d ? {open: d.classList.contains('is-open') || d.getAttribute('aria-hidden') === 'false',
                          visible: d.getBoundingClientRect().width > 0} : null;
            }""")
            out.append(f"drawer: {state}")
            await pg.keyboard.press("Escape")
            await pg.wait_for_timeout(300)
        else:
            out.append("drawer: no toggle found")
        await pg.set_viewport_size({"width": 1440, "height": 900})
        await pg.wait_for_timeout(300)

        # credit planner
        planner = await pg.evaluate("""() => {
          const root = document.querySelector('.planner');
          if (!root) return 'no planner';
          const before = root.innerText.replace(/\\s+/g, ' ').slice(0, 160);
          const btns = root.querySelectorAll('button');
          return {buttons: btns.length, before};
        }""")
        out.append(f"planner: {planner}")

        # homepage FAQ accordion
        faq = await pg.evaluate("""() => {
          const d = document.querySelector('#faq details, #faq .faq__item button');
          if (!d) return 'no faq control';
          d.click();
          return d.tagName + ' clicked';
        }""")
        out.append(f"faq: {faq}")

        await pg.goto(url("capabilities/creative.html"), wait_until="load")
        await pg.wait_for_timeout(600)
        tabs = await pg.evaluate("""() => {
          const t = [...document.querySelectorAll('.ptabs__tab, [role=tab]')];
          if (t.length < 2) return 'tabs: ' + t.length;
          t[1].click();
          const active = document.querySelector('.ptabs__panel.is-active, [role=tabpanel]:not([hidden])');
          return {tabs: t.length, active: active ? (active.id || active.className).slice(0, 40) : null};
        }""")
        out.append(f"tabs: {tabs}")

        await pg.goto(url("contact.html"), wait_until="load")
        await pg.wait_for_timeout(500)
        form = await pg.evaluate("""() => {
          const f = document.querySelector('form');
          if (!f) return 'no form';
          const req = f.querySelectorAll('[required]').length;
          return {action: f.getAttribute('action') || '(none)', endpoint: !!f.querySelector('[data-endpoint]'),
                  required: req, fields: f.querySelectorAll('input,textarea,select').length};
        }""")
        out.append(f"form: {form}")
        await b.close()

    print("\n".join(str(o) for o in out))


asyncio.run(check())
