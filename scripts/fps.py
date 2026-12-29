"""python _build/kit/scripts/fps.py [ids]: frames a second on each slide at 1920x1080, just after Enter. Other work on the computer slows it, so run it alone and compare slides with each other."""
from deckio import *; from playwright.sync_api import sync_playwright
need_deck(); M = "new Promise(r=>{let n=0,t0=performance.now();const s=()=>{n++;performance.now()-t0>1200?r(Math.round(n/1.2)):requestAnimationFrame(s)};requestAnimationFrame(s)})"
with sync_playwright() as p:
    b = launch(p); g = b.new_page(viewport={'width': 1920, 'height': 1080}); g.goto((B.parent / J(B / 'src/deck.json').get('out', 'index.html')).as_uri()); g.wait_for_timeout(1200)
    ids = sys.argv[1].split(',') if len(sys.argv) > 1 else g.evaluate("[...document.querySelectorAll('section.step')].map(s=>s.id)"); o = []
    for i in ids: g.evaluate(f"document.getElementById('{i}').scrollIntoView({{behavior:'instant'}})"); g.wait_for_timeout(500); g.keyboard.press('Enter'); o.append((g.evaluate(M), i))
    print('slowest first:', sorted(o)[:10], '| under 45:', [i for v, i in sorted(o) if v < 45] or 'none'); b.close()
