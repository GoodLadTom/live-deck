"""python _build/kit/scripts/functions.py a|b|c: a = moving through the deck; b = theme, notes, editing, saving; c = every copy button, with the clipboard allowed and blocked. A deck's own controls are tested in its checks.py."""
import io, tempfile; from PIL import Image; from deckio import *; from playwright.sync_api import sync_playwright
need_deck(); URL = (B.parent / J(B / 'src/deck.json').get('out', 'index.html')).as_uri(); part = sys.argv[1] if len(sys.argv) > 1 else 'abc'; R = []; FL = J(B / 'src/design.json', {}).get('opens', 'light')
def ok(n, v, x=''): R.append(bool(v)); print('pass' if v else 'FAIL', n, x)
with sync_playwright() as p:
    b = launch(p); cx = b.new_context(viewport={'width': 1600, 'height': 900}, accept_downloads=True); cx.grant_permissions(['clipboard-read', 'clipboard-write']); g = cx.new_page(); msg, req = [], []
    g.on('pageerror', lambda e: msg.append(str(e)[:200])); g.on('console', lambda m: msg.append(m.text[:200]) if m.type == 'error' else None); g.on('request', lambda r: req.append(r.url) if r.url.startswith('http') else None)
    g.goto(URL); w = g.wait_for_timeout; w(900); cur = lambda: g.evaluate('P.current()'); th = lambda: g.evaluate('document.documentElement.dataset.theme'); ids = g.evaluate("[...document.querySelectorAll('section.step')].map(s=>s.id)")
    if 'a' in part:
        go = lambda k, want: (g.keyboard.press(k), [w(100) for _ in range(30) if cur() != want], w(750), cur())[-1]; seen = [cur()]
        for i in ids[1:]: seen.append(go('ArrowDown', i))
        ok('down moves exactly one slide', seen == ids, [x for x, y in zip(seen, ids) if x != y][:4]); back = []
        for i in ids[::-1][1:6]: back.append(go('ArrowUp', i))
        ok('up goes back one at a time', back == ids[::-1][1:6]); ok('Home', go('Home', ids[0]) == ids[0]); ok('End', go('End', ids[-1]) == ids[-1])
        held = g.evaluate("i=>{const was=L.next[i];let n=0;L.next[i]=()=>n++;for(let k=0;k<6;k++)dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',repeat:k>0}));L.next[i]=was;return n}", cur()); ok('Enter held down counts once', held == 1, held)
        ok('Enter works on every slide', g.evaluate('[...document.querySelectorAll("section.step")].every(s=>L.next[s.id])'), g.evaluate('[...document.querySelectorAll("section.step")].map(s=>s.id).filter(i=>!L.next[i])'))
    if 'b' in part:
        k = min(4, len(ids) - 2); other = {'light': 'dark', 'dark': 'light'}[FL]
        def logo():   # how far the logo's darkest and lightest parts are from each other: a dark logo on a dark theme can't be seen
            z = Image.open(io.BytesIO(g.locator('.brand').screenshot())).convert('L').getextrema(); return z[1] - z[0]
        one = logo(); g.keyboard.press('t'); w(900); two = logo(); g.keyboard.press('t'); w(900); ok('the logo can be seen in both themes', min(one, two) > 90, {'first theme': one, 'other theme': two})
        ok('opens ' + FL, th() == FL); g.click('#theme-btn'); w(900); ok('the button changes the theme', th() == other); g.reload(); w(900); ok('the choice is remembered', th() == other); g.keyboard.press('t'); w(900); ok('T changes it back', th() == FL)
        with cx.expect_page() as pi: g.evaluate(f"P.goId('{ids[k]}')"); w(1500); g.keyboard.press('s')
        N = pi.value; w(700); h = N.inner_text('h1'); ok('notes open on this slide', bool(h), h); g.bring_to_front(); g.keyboard.press('ArrowDown'); w(1300); ok('notes follow the slides', N.inner_text('h1') != h, N.inner_text('h1'))
        g.keyboard.press('e'); w(400); f = g.evaluate("()=>{const s=P.S[P.current()];return [...document.querySelectorAll('#edit textarea')].findIndex(t=>t.value===s.headline)}"); g.locator('#edit textarea').nth(f).fill('A changed headline'); w(300); ok('editing changes the slide', 'changed' in g.inner_text(f'#{ids[k + 1]} [data-c=headline]'))
        with g.expect_download() as dl: g.click('#ed-save')
        f = Path(tempfile.mkdtemp()) / 'saved.html'; dl.value.save_as(f); q = cx.new_page(); er = []; q.on('pageerror', lambda e: er.append(str(e)[:200])); q.goto(f.as_uri()); q.wait_for_timeout(1200); ok('a saved copy opens with the edit', 'changed' in q.inner_text(f'#{ids[k + 1]} [data-c=headline]') and not er, er); q.evaluate(f"P.goId('{ids[k]}')"); q.wait_for_timeout(1500); q.reload(); q.wait_for_timeout(1300); ok('a reload stays on the slide you were on', q.evaluate('P.current()') == ids[k]); ok('a saved copy has every slide', q.evaluate("document.querySelectorAll('section.step').length") == len(ids)); q.close()
    if 'c' in part:
        CP = g.evaluate("L.copies.map(s=>[s,document.querySelector(s).closest('section').id])"); empty, stuck = [], []
        for s, i in CP: g.evaluate(f"P.goId('{i}')"); w(1100); g.evaluate("navigator.clipboard.writeText('')"); g.click(s); w(200); empty += [s] if len(g.evaluate('navigator.clipboard.readText()').strip()) < 2 else []
        ok(f'{len(CP)} copy buttons give text', not empty, empty); g.evaluate("()=>{navigator.clipboard.writeText=()=>Promise.reject(1)}"); w(1500)
        for s, i in CP: g.evaluate(f"P.goId('{i}')"); w(1100); l0, y = g.inner_text(s), g.evaluate('scrollY'); g.click(s); g.click(s); w(1700); stuck += [s] if cur() != i or abs(g.evaluate('scrollY') - y) > 2 or g.inner_text(s) != l0 else []
        ok('with the clipboard blocked the slide stays, and the button goes back', not stuck, stuck)
    ok('no errors', not msg, msg[:3]); ok('asks the internet for nothing', not req, req[:3]); print(part, sum(R), 'pass', len(R) - sum(R), 'fail'); b.close(); sys.exit(0 if all(R) else 1)
