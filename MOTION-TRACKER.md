# Motion engineering tracker

Baseline checkpoint: `eb6c597` (design restoration). Tag: `motion-baseline-eb6c597`.

| Phase | State | What shipped |
|---|---|---|
| P0 checkpoint | done | tag on eb6c597 |
| P1 audit + utilities | done | `assets/v2/motion-craft.css` created; `page-motion.css` re-linked |
| P2 homepage hero + sections | done | hero entrance; 14 section identities (fit, facts, problems, model, workspace, how, story, plans, planner, pilot, compare, trust, faq, start) |
| P3 pinned stages | preserved | storyboard gate pin + story pin, capabilities rail untouched |
| P4 capability/solution/industry | done | page-motion families re-linked on all inner pages; hub plate reveals added |
| P5 pricing/company/resource/contact | done | pricing plate sequence kept; editorial art wipes; contact focus ring |
| P6 micro-interactions | done | menus, drawer, accordion, tabs, filters, footer underlines, media hover |
| P7 responsive | verified | homepage 7 viewports clean; inner 8 pages × 7 clean |
| P8 reduced motion + a11y | verified | reduce context: no animation, content visible; keyboard paths unchanged |
| P9 regression | done for batch | build --check clean; check_site 0/0; qa_browser 217/217 |
| P10 deploy | done | commit `60c6792` pushed; live Pages verified |

## Motion families in use

- Load: hero entrance (home), inner hero entrance (all non-home).
- Scroll: motion.js IntersectionObserver (single owner) + `:has(.is-in)` choreography in motion-craft.
- Scroll-driven (progressive): trust strip via `animation-timeline: view()`.
- Hover/UI: menu stagger, drawer stagger, accordion settle, tab cross-fade, filter settle, media push-in.
- Bespoke (unchanged): storyboard pins, capabilities rail, compare tabs, planner gauge, pilot counters, refine workspace.

## Rules held

- No new library, no second IntersectionObserver, no new tokens.
- Every hidden state is gated on `.reveal-armed`/`.is-in`; without JS the page renders complete.
- Reduced motion disables every rule added; nothing relies on animation to be readable.

## Checkpoint — 2026-11-30

- Phase: complete. P1–P10 deployed on `main`, live at
  https://rakeshpasupuleati11-bot.github.io/quantocos-website/
- Commit: `60c6792` (80 HTML wired, `motion-craft.css`, `page-motion.css`, this file).
- Verified: `build.py --check` clean; `check_site.py` 80 · 0/0; `qa_browser.py` 217/217;
  inner 56 viewport checks clean; homepage 7 viewports clean; reduced-motion context
  shows no animation with all content visible.
- Measured Lighthouse (live, mobile lab, local JSON in `QA/lh-motion-*.json`):
  home 98/100/100/100, LCP 1.4 s, CLS 0 · pricing 100/100/100/100, LCP 1.5 s, CLS 0.
- Next action: none in this program. Deeper per-section GSAP choreography for the
  pinned deliverables stage is optional and not started.
