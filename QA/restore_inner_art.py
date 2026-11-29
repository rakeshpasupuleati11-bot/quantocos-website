"""Restore the original inner-page art and motion wiring from the 42cd996 baseline.

Keeps later factual fixes (credit-pool chart values, legibility) intact. Only:
  * the hero art block (brand SVG plate -> original photo)
  * the bento media image (brand SVG -> original photo)
  * the extra page-motion.css link (original motion came from motion.js)
"""
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parent.parent
BASE = "42cd996"

PAGES = subprocess.run(
    ["git", "diff", "--name-only", BASE, "--", "*.html"],
    cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
).stdout.split()

ART = re.compile(r'<div class="phero__art[^"]*"[^>]*>.*?</div>', re.S)
BENTO = re.compile(r'<img src="[^"]*assets/v2/art/deliverables\.svg"[^>]*>')
PMOTION = re.compile(r'^.*page-motion\.css\?v=1.*\r?\n', re.M)

fail = []
for rel in PAGES:
    if rel == "index.html":
        continue
    p = ROOT / rel
    cur = p.read_text(encoding="utf-8")
    base = subprocess.run(["git", "show", f"{BASE}:{rel}"], cwd=ROOT,
                          capture_output=True, text=True, encoding="utf-8").stdout
    if not base:
        fail.append((rel, "no baseline"))
        continue

    cur_art = ART.findall(cur)
    base_art = ART.findall(base)
    if len(cur_art) != len(base_art):
        fail.append((rel, f"art blocks cur={len(cur_art)} base={len(base_art)}"))
        continue

    for c, b in zip(cur_art, base_art):
        cur = cur.replace(c, b)

    cur_bento = BENTO.findall(cur)
    base_bento = re.findall(
        r'<article class="pbento__cell pbento__cell--wide[^>]*>(<img [^>]*loading="lazy"[^>]*>)',
        base)
    if cur_bento:
        if len(cur_bento) != len(base_bento):
            fail.append((rel, f"bento cur={len(cur_bento)} base={len(base_bento)}"))
            continue
        for c, b in zip(cur_bento, base_bento):
            cur = cur.replace(c, b)

    cur = PMOTION.sub("", cur)
    p.write_text(cur, encoding="utf-8")
    print(f"ok  {rel}  art={len(cur_art)} bento={len(cur_bento)}")

for rel, why in fail:
    print(f"FAIL {rel}: {why}")
print(f"\n{len(PAGES) - 1 - len(fail)} restored, {len(fail)} failed")
