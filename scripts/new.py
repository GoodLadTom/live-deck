"""python new.py "<deck folder>" "<title>" <brand> [--from file ...] [--logos claude,teams]
Starts a deck: its own copy of the tools, the brand in light and dark, and empty files to fill. Nothing in it draws a picture: that's the work.
<brand> is example, a brand folder, or a brand set up with navaigate-present. --from reads someone's words and notes into _build/source."""
import shutil, subprocess; from deckio import *; import brandkit as bk
A = sys.argv[1:]; opt = lambda k: A.pop(A.index(k) + 1) if k in A else ''
logos = [x for x in opt('--logos').split(',') if x]; A = [a for a in A if a != '--logos']; src = []
if '--from' in A: i = A.index('--from'); src = A[i + 1:]; A = A[:i]
if len(A) != 3: sys.exit(__doc__)
D, title, ref = Path(A[0]), A[1], A[2]; Q = D / '_build'
if (Q / 'src').exists(): sys.exit(f'{D} already has a deck in it. Choose another folder: a finished deck is never overwritten.')
found = [p for p in (Path(ref), KIT / 'brands' / ref, bk.BRANDS / ref) if (p / 'light.json').exists() or (p / 'dark.json').exists() or (p / 'brand.json').exists()]
if not found: sys.exit(f'no brand called "{ref}". There is: ' + ', '.join(sorted({p.name for r in (KIT / 'brands', bk.BRANDS) if r.exists() for p in r.iterdir() if p.is_dir()})) + '. To add one, see references/DESIGN.md, "A brand".')
bd = found[0]
for d in ('src', 'assets', 'source'): (Q / d).mkdir(parents=True, exist_ok=True)
shutil.copytree(bd, Q / 'brand', dirs_exist_ok=True); shutil.copytree(KIT / 'scripts', Q / 'kit/scripts', ignore=shutil.ignore_patterns('__pycache__', 'new.py')); shutil.copytree(KIT / 'template', Q / 'kit/template')
for l in logos:
    p = KIT / 'logos' / f'{l}.svg'
    if p.exists(): shutil.copy(p, Q / 'assets')
    else: print(f'  look: no logo called {l}. Get the official file and put it in _build/assets')
br = Q / 'brand'
if not (br / 'light.json').exists() or not (br / 'dark.json').exists():   # one theme only: make the other from the same colours
    have = J(br / 'light.json') or J(br / 'dark.json') or J(br / 'brand.json'); c = have['colours']; mode = have.get('mode') or ('light' if bk.lum(c['ground']) > .35 else 'dark'); other = {'light': 'dark', 'dark': 'light'}[mode]; have['mode'] = mode
    deep = c['text'] if mode == 'light' else c['ground']; k = 0
    while bk.lum(deep) > .012: deep = bk.mix(deep, '#000000', .15)
    pale = bk.mix(c['ground'] if mode == 'light' else c['text'], '#FFFFFF', .5); tw = json.loads(json.dumps(have)); tw['mode'] = other
    tw['colours'] = {**{k: v for k, v in c.items() if k in ('accent', 'accent2', 'bad')}, 'ground': deep if other == 'dark' else pale, 'text': bk.mix(pale, '#FFFFFF', .4) if other == 'dark' else deep}
    lg = tw.get('logo') or {}; lg['file'] = lg.get(other) or lg.get('file') or ''; tw['logo'] = lg
    for m, b in ((mode, have), (other, tw)): (br / f'{m}.json').write_text(json.dumps(b, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'  look: this brand only had a {mode} theme, so the {other} one was made from its colours. Look at it, and check the logo reads on it (a brand\'s own {other} logo goes in brand/{other}.json under logo.file)')
W = lambda n, s: (Q / 'src' / n).write_text(s, encoding='utf-8')
W('deck.json', json.dumps({'title': title, 'groups': [], 'mono': [x for x in ('openai',) if x in logos], 'original': not src, 'out': 'index.html'}, indent=1, ensure_ascii=False))
W('design.json', '{}'); W('plan.json', json.dumps({'subject': '', 'room': '', 'world': '', 'feeling': '', 'opening': '', 'why_new': '', 'slides': []}, indent=1))
W('design.css', '/* This deck\'s own styles: type sizes, how the words sit, anything that gives it its own character. Colours come from var(--...). */\n')
W('helpers.js', '// This deck\'s own drawing parts (its windows, its people, its paper), used by two or more slides. Put them on L: L.sheet = (c, x, y, ...) => { ... };\n(() => { \'use strict\'; const C = E.COL;\n\n})();\n')
W('ground.js', '// The page behind every slide, when design.json has "ground": "own". Quiet, slow and cheap: it runs on every frame.\n// L.ground = (c, t, w, h, u) => { const C = E.COL; };\n')
if src: subprocess.run([sys.executable, str(KIT / 'scripts/source.py'), *src, '--out', str(Q / 'source')], check=True)
print(f'started {D}\nNow, from that folder: python _build/kit/scripts/fresh.py suggest, then write src/design.json, src/deck.json groups and src/plan.json')
