"""python _build/kit/scripts/soak.py [seconds=60]: presents the deck by itself, pressing Enter and moving about in both themes, and reports errors, memory and whether it gets slower. For a long talk run it once at 240."""
import time; from deckio import *; from playwright.sync_api import sync_playwright
need_deck(); T = int(sys.argv[1]) if len(sys.argv) > 1 else 60; M = "new Promise(r=>{let n=0,t0=performance.now();const s=()=>{n++;performance.now()-t0>900?r(Math.round(n/.9)):requestAnimationFrame(s)};requestAnimationFrame(s)})"
with sync_playwright() as p:
    b = launch(p); g = b.new_page(viewport={'width': 1920, 'height': 1080}); er = []; g.on('pageerror', lambda e: er.append(str(e)[:200])); g.on('crash', lambda e: er.append('the page crashed')); g.goto((B.parent / J(B / 'src/deck.json').get('out', 'index.html')).as_uri()); g.wait_for_timeout(1500)
    mem = lambda: round(g.evaluate('performance.memory.usedJSHeapSize') / 1e6); n = g.evaluate("document.querySelectorAll('section.step').length"); f0, m0, t0, k = g.evaluate(M), mem(), time.time(), 0
    while time.time() - t0 < T:
        k += 1; g.keyboard.press('Home' if k % (n + 3) == 0 else 'ArrowUp' if k % 7 == 0 else 'ArrowDown'); g.wait_for_timeout(700); g.keyboard.press('Enter'); g.wait_for_timeout(500)
        if k % 11 == 0: g.keyboard.press('t')
    g.keyboard.press('Home'); g.wait_for_timeout(2000); print(f'{k} moves in {T} s; first slide {f0} then {g.evaluate(M)} frames a second; memory {m0} then {mem()} MB; errors: {er or "none"}'); b.close()
