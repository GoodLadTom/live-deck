"""For a deck's own checks.py: uses the deck the way a presenter does. See references/TEST.md.
    import sys; sys.path.insert(0, str(Path(__file__).resolve().parent / 'kit/scripts')); from presenter import run
    def a(d): d.go('prices'); d.enter(); d.ok('prices: the total is right', '62' in d.words())
    run(a=a, b=b)      # python checks.py [a|b]: each part runs on its own, so parts can run side by side"""
from deckio import *; from playwright.sync_api import sync_playwright
PROBE = "()=>{const o=E.text;let fr=[];window.__W=[];E.text=function(c,s){const r=o.apply(this,arguments);if((arguments[6]??1)*c.globalAlpha>.5)fr.push([c.canvas.id,String(s)]);return r};const f=()=>{window.__W=fr;fr=[];requestAnimationFrame(f)};requestAnimationFrame(f)}"
class Deck:
    def __init__(d, b):
        d.cx = b.new_context(viewport={'width': 1600, 'height': 900}); d.cx.grant_permissions(['clipboard-read', 'clipboard-write']); d.g = d.cx.new_page(); d.err, d.R, d.id = [], [], ''
        d.g.on('pageerror', lambda e: d.err.append(str(e)[:200])); d.g.on('console', lambda m: d.err.append(m.text[:200]) if m.type == 'error' else None); d.g.goto((B.parent / J(B / 'src/deck.json').get('out', 'index.html')).as_uri()); d.wait(900); d.g.evaluate(PROBE)
    def wait(d, ms): d.g.wait_for_timeout(ms)
    def ok(d, name, v, got=''): d.R.append(bool(v)); print('pass' if v else 'FAIL', name, '' if v else str(got)[:300])
    def go(d, i): d.id = i; d.g.evaluate(f"P.goId('{i}')"); d.wait(1500)
    def enter(d, n=1, ms=700): [(d.g.keyboard.press('Enter'), d.wait(ms)) for _ in range(n)]
    def words(d):   # everything written on this slide's drawing now, plus the words beside it
        for _ in range(25):
            r = ' '.join(d.g.evaluate("i=>window.__W.filter(t=>t[0]==='c-'+i).map(t=>t[1])", d.id))
            if r: break
            d.wait(60)
        return r + ' ' + d.g.inner_text(f'#{d.id}')
    def soon(d, name, text, ms=9000):   # passes when the words arrive: a scene's clock runs slow on a busy computer
        t = 0
        while text not in d.words() and t < ms: d.wait(250); t += 250
        d.ok(name, text in d.words(), d.words()[-200:])
    def at(d, x, y): return d.g.evaluate("([i,x,y])=>{const c=document.getElementById('c-'+i),r=c.getBoundingClientRect(),s=(L.stages[i]||{}).see||{x:0,y:0,w:+c.dataset.w};return [r.x+(x-s.x)*r.width/s.w,r.y+(y-s.y)*r.width/s.w]}", [d.id, x, y])
    def click(d, x, y, ms=450): d.g.mouse.move(*d.at(x, y)); d.wait(100); d.g.mouse.click(*d.at(x, y)); d.wait(ms)          # x, y in the drawing's own units
    def press(d, sel, ms=450): d.g.click(sel); d.wait(ms)
    def drag(d, a, b, ms=500): d.g.mouse.move(*d.at(*a)); d.wait(80); d.g.mouse.down(); d.g.mouse.move(*d.at(*b), steps=10); d.wait(120); d.g.mouse.up(); d.g.mouse.move(5, 5); d.wait(ms)
    def copied(d, sel): d.g.click(sel); d.wait(200); return d.g.evaluate('navigator.clipboard.readText()').replace('\r', '').strip()
    def js(d, s, a=None): return d.g.evaluate(s, a)
def run(**parts):
    ask = sys.argv[1] if len(sys.argv) > 1 else None
    if ask == '--parts': print(' '.join(parts)); return
    bad = 0
    with sync_playwright() as p:
        b = launch(p)
        for k, fn in parts.items():
            if ask and k != ask: continue
            d = Deck(b); fn(d); d.ok('no errors', not d.err, d.err[:3]); print(k, sum(d.R), 'pass', len(d.R) - sum(d.R), 'fail'); bad += len(d.R) - sum(d.R); d.cx.close()
        b.close()
    sys.exit(1 if bad else 0)
