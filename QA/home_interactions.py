"""Homepage responsive + interaction regression after scroll refinement."""
import asyncio
import sys
from pathlib import Path

from playwright.async_api import async_playwright

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
URL = (ROOT / "index.html").as_uri()
VIEWPORTS = [(1920, 1080), (1440, 900), (1280, 800), (1100, 800), (901, 700),
             (900, 800), (768, 1024), (390, 844)]
fails = []


def check(ok, msg):
    print(("PASS  " if ok else "FAIL  ") + msg)
    if not ok:
        fails.append(msg)


async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch()

        # horizontal overflow at every width
        for w, h in VIEWPORTS:
            ctx = await b.new_context(viewport={"width": w, "height": h})
            pg = await ctx.new_page()
            await pg.goto(URL, wait_until="load")
            await pg.wait_for_timeout(1200)
            over = await pg.evaluate("() => document.documentElement.scrollWidth - innerWidth")
            check(over <= 1, f"{w}x{h}: no horizontal overflow (overflow={over})")

            # all plan prices present and visible, no swipe needed
            vis = await pg.evaluate("""() => {
              const txt = document.body.innerText;
              const prices = ['$3,000','$6,000','$9,000'];
              const all = prices.every(p => txt.includes(p));
              const cards = [...document.querySelectorAll('#plans .pp-card')];
              const anyVisible = cards.some(c => {
                const r = c.getBoundingClientRect();
                return r.width > 0 && r.height > 0;
              });
              return {all, anyVisible};
            }""")
            check(vis["all"] and vis["anyVisible"], f"{w}x{h}: three plan prices in text and cards render")
            await ctx.close()

        # interactions at 1440
        ctx = await b.new_context(viewport={"width": 1440, "height": 900})
        pg = await ctx.new_page()
        await pg.goto(URL, wait_until="load")
        await pg.wait_for_timeout(2200)

        # trust marquee: one line, six items, pause control wired
        tm = await pg.evaluate("""() => {
          const root = document.querySelector('.tm');
          if (!root) return null;
          const track = root.querySelector('.tm__track');
          const h = root.getBoundingClientRect().height;
          const vis = root.querySelector('.tm__group:not([aria-hidden])');
          return {
            items: vis ? vis.querySelectorAll('li').length : 0,
            dup: root.querySelectorAll('.tm__group[aria-hidden="true"]').length,
            h: Math.round(h),
            anim: getComputedStyle(track).animationName,
            paused: root.getAttribute('data-paused'),
            statBox: !!document.querySelector('.hero__stats'),
            factsInPricing: !!document.querySelector('#pricing #facts'),
          };
        }""")
        check(tm is not None and tm["items"] == 6 and tm["dup"] == 1,
              f"marquee: six items + one duplicated group ({tm})")
        check(tm and 58 <= tm["h"] <= 82, f"marquee height inside 58-82px ({tm and tm['h']})")
        check(tm and tm["anim"] != "none" and not tm["statBox"] and tm["factsInPricing"],
              f"marquee animates, hero box gone, stats in pricing ({tm})")
        pb = await pg.query_selector(".tm__pause")
        if pb:
            await pb.click()
            await pg.wait_for_timeout(200)
            paused = await pg.evaluate("""() => {
              const r = document.querySelector('.tm');
              return {d: r.getAttribute('data-paused'),
                      p: r.querySelector('.tm__pause').getAttribute('aria-pressed'),
                      state: getComputedStyle(r.querySelector('.tm__track')).animationPlayState};
            }""")
            check(paused["d"] == "true" and paused["p"] == "true" and paused["state"] == "paused",
                  f"pause button stops the marquee ({paused})")
            await pb.click()
            await pg.wait_for_timeout(200)
        else:
            check(False, "pause button present")

        tabs = await pg.query_selector_all(".story-tabs__btn")
        check(len(tabs) == 4, f"story tabs built ({len(tabs)})")
        if len(tabs) == 4:
            await tabs[2].click()
            await pg.wait_for_timeout(350)
            vis = await pg.evaluate("""() => {
              const cards=[...document.querySelectorAll('[data-story-card]')];
              const on=cards.filter(c=>getComputedStyle(c).display!=='none');
              const pressed=[...document.querySelectorAll('.story-tabs__btn')]
                 .filter(b=>b.getAttribute('aria-pressed')==='true').length;
              return {on:on.length, pressed, counter:!!cards[2]};
            }""")
            check(vis["on"] == 1 and vis["pressed"] == 1, f"tab 3 shows exactly one card (on={vis['on']}, pressed={vis['pressed']})")
            await tabs[0].click()

        # planner: choose Strategy pod, change a quantity, read the estimate
        await pg.click('.podsel[data-pod="strategy"]')
        await pg.wait_for_timeout(250)
        checked = await pg.get_attribute('.podsel[data-pod="strategy"]', "aria-checked")
        price = await pg.inner_text("#pricing .panel__price")
        check(checked == "true" and "$" in price, f"planner selects Strategy ({checked}, {price.strip()})")
        before = await pg.inner_text("#pricing .panel__price")
        await pg.click('#pricing .dctrl[data-item="posts"] [data-plus]')
        await pg.wait_for_timeout(250)
        after = await pg.inner_text("#pricing .panel__price")
        check(before != after, f"stepper changes the estimate ({before.strip()} -> {after.strip()})")
        await pg.click("#pricing .panel__reset")

        # gates: click the third gate button
        gates = await pg.query_selector_all("#how .gate-node__btn")
        check(len(gates) == 5, f"five gates present ({len(gates)})")
        if len(gates) == 5:
            await gates[2].click()
            await pg.wait_for_timeout(400)
            on = await pg.evaluate("""() => ({
              panel: document.querySelectorAll('#how .gate-panel.is-on').length,
              active: document.querySelectorAll('#how .gate-node__btn.is-active').length
            })""")
            check(on["panel"] == 1 and on["active"] == 1,
                  f"gate selection exclusive (panel={on['panel']}, active={on['active']})")

        # comparison model switch
        await pg.click('.versus-tab[data-model="inhouse"]')
        await pg.wait_for_timeout(300)
        them = await pg.inner_text("#compare thead .cmp__them .cmp__who")
        check("In-house" in them, f"comparison switch updates label ({them.strip()})")

        # FAQ opens
        await pg.click("#faq .acc summary")
        await pg.wait_for_timeout(250)
        opened = await pg.evaluate("() => document.querySelectorAll('#faq .acc details[open]').length")
        check(opened >= 1, f"FAQ accordion opens ({opened})")

        # reduced motion: content visible, no hidden cards
        await ctx.close()
        rctx = await b.new_context(viewport={"width": 1440, "height": 900}, reduced_motion="reduce")
        rp = await rctx.new_page()
        await rp.goto(URL, wait_until="load")
        await rp.wait_for_timeout(1200)
        hidden = await rp.evaluate("""() => {
          const els=[...document.querySelectorAll('.story-block,.trust-card,.pp-card,.gate-node,main section')];
          return els.filter(e=>{const s=getComputedStyle(e);return s.visibility==='hidden'||+s.opacity===0;}).length;
        }""")
        check(hidden == 0, f"reduced motion: nothing left invisible ({hidden})")
        tmr = await rp.evaluate("""() => {
          const t = document.querySelector('.tm__track');
          const p = document.querySelector('.tm__pause');
          const d = document.querySelector('.tm__group[aria-hidden="true"]');
          return {anim: getComputedStyle(t).animationName,
                  pause: p ? getComputedStyle(p).display : 'missing',
                  dup: d ? getComputedStyle(d).display : 'missing'};
        }""")
        check(tmr["anim"] == "none" and tmr["pause"] == "none" and tmr["dup"] == "none",
              f"reduced motion: marquee static, control hidden ({tmr})")
        await rctx.close()

        # no JavaScript: four story cards readable and all prices present
        nctx = await b.new_context(viewport={"width": 1440, "height": 900}, java_script_enabled=False)
        np_ = await nctx.new_page()
        await np_.goto(URL, wait_until="load")
        await np_.wait_for_timeout(500)
        cards = await np_.evaluate("() => document.querySelectorAll('[data-story-card]').length")
        txt = await np_.inner_text("main")
        check(cards == 4 and "$9,000" in txt, f"no-JS: four cards stacked ({cards}) and prices readable")
        await nctx.close()

        # accessibility: one h1, alt on images, skip link
        actx = await b.new_context(viewport={"width": 1440, "height": 900})
        ap = await actx.new_page()
        await ap.goto(URL, wait_until="load")
        h1 = await ap.evaluate("() => document.querySelectorAll('h1').length")
        noalt = await ap.evaluate("() => [...document.querySelectorAll('img')].filter(i=>!i.hasAttribute('alt')).length")
        skip = await ap.evaluate("() => document.querySelectorAll('a.skip-link,.skip').length")
        check(h1 == 1, f"exactly one h1 ({h1})")
        check(noalt == 0, f"every img has alt ({noalt} missing)")
        check(skip >= 1, f"skip link present ({skip})")
        await actx.close()

        await b.close()

    print(f"\n{len(fails)} failure(s)")
    return 1 if fails else 0


raise SystemExit(asyncio.run(main()))
