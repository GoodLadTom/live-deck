"""python _build/kit/scripts/build.py [--only id,id] [--out file.html]
Turns src/*.txt (the slides), src/design.json, src/design.css, src/helpers.js, src/ground.js and brand/ into one offline HTML file.
--only builds just those slides, for working on a few at a time (default out: _build/test.html)."""
import base64, json, re, sys
from pathlib import Path
from deckio import *
import brandkit as bk
need_deck(); a = sys.argv[1:]; opt = lambda k: a[a.index(k) + 1] if k in a else None
only = opt('--only'); deck = J(B / 'src/deck.json'); design = J(B / 'src/design.json', {}); S = slides(B / 'src'); bad, warn = [], []
ORDER = [s['id'] for s in S]
if only: S = [s for s in S if s['id'] in only.split(',')]
TPL = KIT / 'template'; safe = lambda c: re.sub(r'</(script)', lambda m: r'<\/' + m.group(1), c, flags=re.I); js = lambda o: json.dumps(o, ensure_ascii=False).replace('</', '<\\/')

brands = {m: {**J(B / f'brand/{m}.json'), '_dir': str(B / 'brand')} for m in ('light', 'dark')}; D = {m: bk.derive(b) for m, b in brands.items()}
logo = ''.join(f'<span class="lg-{m}">{bk.logo_markup(b)}</span>' for m, b in brands.items())
def sized(svg):   # an SVG drawn on a canvas needs a width and a height, not only a viewBox
    head = re.search(r'<svg\b[^>]*>', svg).group(0); vb = re.search(r'viewBox="([^"]+)"', head)
    if not vb: return svg
    v = re.split(r'[ ,]+', vb.group(1).strip()); return svg.replace(head, re.sub(r'\s(width|height)="[^"]*"', '', head)[:-1] + f' width="{float(v[2]) * 256 / float(v[3]):.1f}" height="256">', 1)
MIME = {'.svg': 'svg+xml', '.png': 'png', '.jpg': 'jpeg', '.jpeg': 'jpeg', '.webp': 'webp'}; assets = {}
for p in sorted((B / 'assets').glob('*')):
    if p.suffix.lower() in MIME: assets[p.stem] = f'data:image/{MIME[p.suffix.lower()]};base64,' + base64.b64encode(sized(rd(p)).encode() if p.suffix == '.svg' else p.read_bytes()).decode()

LAY = {'right': (900, 760), 'left': (900, 760), 'top': (1640, 620), 'under': (1640, 620), 'half': (1080, 1000), 'half-left': (1080, 1000), 'full': (1920, 1080)}
TAKEN = {'top', 'bottom', 'bg', 'count', 'edit', 'say', 'snap', 'copy', 'where-grp', 'where-step', 'fs-btn', 'theme-btn', 'ed-save', 'ed-x'}
def seg(m, sid): return f'<div class="row" data-r><div class="seg" id="{sid}-seg" role="group">' + ''.join(f'<button{" class=on" if i == 0 else ""}><span data-c="extra.{m[1]}.{i}"></span></button>' for i in range(int(m[2]))) + '</div></div>'
def pick(m, sid): return f'<div class="pick" id="{sid}-pick" data-r>' + ''.join(f'<button{" class=on" if i == 0 else ""}><span data-c="extra.{m[1]}.{i}"></span></button>' for i in range(int(m[2]))) + '</div>'
def section(s):
    i, st = s['id'], s['set']; lay = st.get('layout', 'right')
    if s.get('section'): return s['section'].replace('<!--LOGO-->', logo)
    if lay not in LAY: bad.append(f'{i}: layout "{lay}" is not one of {", ".join(LAY)}'); lay = 'right'
    w, h = st.get('size', LAY[lay]); ctl = re.sub(r'\{pick (\w+) (\d)\}', lambda m: pick(m, i), re.sub(r'\{seg (\w+) (\d)\}', lambda m: seg(m, i), s.get('ctl', ''))).replace('<!--LOGO-->', logo)
    cover = lay in ('half', 'half-left', 'full'); cv = f'<canvas id="c-{i}" data-w="{w}" data-h="{h}"{" data-cover=1" if cover else ""} aria-hidden="true"></canvas>'
    label = f'<div class="label" data-r><i></i><span data-c="label"></span></div>' if s['label'] else ''; hd = f'{label}<h2 class="h{" xl" if st.get("big") else ""}" data-c="headline"></h2>'; lede = '<p class="lede" data-r data-c="body"></p>' if s['body'] else ''
    copy = f'<div class="copy"><div>{hd}</div><div>{lede}{ctl}</div></div>' if lay in ('top', 'under') else f'<div class="copy">{hd}{lede}{ctl}</div>'
    if cover: body = f'<div class="field">{cv}{s.get("over", "")}</div>{copy}'
    else: body = copy + '<div class="demo">' + (s.get('stage') or f'<div class="stage fit" data-frame="{st.get("frame", design.get("frame", "panel"))}" data-r style="--w:{w};--h:{h}">{cv}{s.get("over", "")}</div>') + '</div>'
    return f'<section class="step" id="{i}" data-group="{s["group"]}" data-layout="{lay}"' + (f' data-at="{st["at"]}"' if st.get('at') else '') + f'>{body}</section>'

groups = {g for g, _ in deck['groups']}; seen, secs, css, demos, copies, notes = set(), [], [], [], [], {}
for f in ('design.css',):
    if (B / 'src' / f).exists(): css.append(rd(B / 'src' / f))
raw = J(B / 'source/notes.json')
for n, s in enumerate(S):
    i = s['id']
    if i in seen: bad.append(f'{i}: two slides share this id')
    if i in TAKEN or not re.fullmatch(r'[a-z][a-z0-9]*', i): bad.append(f'{i}: pick another id (lower-case letters and numbers, not one the page uses)')
    seen.add(i)
    if s['group'] not in groups: bad.append(f'{i}: group "{s["group"]}" is not in deck.json')
    if s['hl'] and s['hl'] not in s['headline']: bad.append(f'{i}: the accent phrase "{s["hl"]}" is not in the headline')
    if not s['js']: warn.append(f'{i}: no #js, so nothing is drawn')
    elif len(scene_line(s['js'])) < 25: warn.append(f'{i}: start #js with a // line saying what the room sees happen')
    hexes = re.findall(r"'#[0-9A-Fa-f]{6}'", s['js']);
    if hexes: warn.append(f'{i}: colours typed into the code {sorted(set(hexes))[:4]}: use E.COL, unless it is a real product or customer colour')
    secs.append(section(s)); copies.append({k: s[k] for k in ('id', 'label', 'headline', 'hl', 'body', 'extra')})
    if s.get('css'):
        loose = [r.strip() for r in re.findall(r'(?:^|\})\s*([^{}@]+)\{', re.sub(r'/\*.*?\*/', '', s['css'], flags=re.S)) if f'#{i}' not in r]
        if loose: bad.append(f'{i}: #css rules without #{i} would change every slide: {loose[:3]}')
        css.append(s['css'])
    if s['js']: demos.append(f"/* {i} */\n(() => {{ 'use strict'; const ID = '{i}', T = k => L.t(ID, k), C = E.COL;\ntry {{\n{safe(s['js'])}\n}} catch (err) {{ console.error('slide {i}: ' + (err && err.stack || err)); }}\n}})();")
    N = dict(s.get('notes') or {})
    if 'from' in N and raw:   # the speaker's own notes, by slide number in the source; a list picks lines
        fr = N.pop('from'); fr = fr if isinstance(fr, list) else [fr]
        for k in ('say', 'do', 'ask'):
            have = [x for q in fr for x in raw[q - 1].get(k, [])]; v = N.get(k); N[k] = have if v is None else [have[x] if isinstance(x, int) else x for x in v]
    if N:
        k = ORDER.index(i) + 1; nxt = next((x['headline'] for x in slides(B / 'src') if k < len(ORDER) and x['id'] == ORDER[k]), '')
        notes[i] = {**N, 'next': nxt}
    else: warn.append(f'{i}: no speaker notes')
if raw and not only:
    used = {x for v in notes.values() for k in ('say', 'ask') for x in v.get(k, [])}; lost = [f'{q + 1}: {x[:80]}' for q, r in enumerate(raw) for k in ('say', 'ask') for x in r.get(k, []) if x not in used]
    if lost: warn.append(f'{len(lost)} of the speaker\'s own lines are not used: ' + ' / '.join(lost[:6]))

page = rd(TPL / 'page.html').replace('/*SLIDE_CSS*/', '/*SLIDE_CSS*/', 1)
attrs = ''.join(f' data-{k}="{design[k]}"' for k in ('bar', 'progress', 'head', 'accent', 'label', 'arrive') if design.get(k))
for m in D: D[m]['js']['ground'] = design.get('ground') if design.get('ground') not in (None, 'own') else 'plain'
theme = ("window.BRANDS = " + js({m: D[m]['js'] for m in D}) + f";\n(() => {{ let m; try {{ m = localStorage.getItem('deck-theme'); }} catch (e) {{}} m = m === 'dark' || m === 'light' ? m : '{design.get('opens', 'light')}'; document.documentElement.dataset.theme = m; window.BRAND = JSON.parse(JSON.stringify(BRANDS[m])); }})();")
page = page.replace('/*BRAND_CSS*/', bk.css_block(D['light']) + '\n}\n:root[data-theme=dark]{\n' + bk.css_block(D['dark']) + '\n}\n:root{')
own = [f for f in ('helpers.js', 'ground.js') if (B / 'src' / f).exists()]
parts = {'{{DESIGN}}': attrs, '{{TITLE}}': deck['title'], '{{LANG}}': brands['light'].get('lang', brands['light'].get('locale', 'en-GB')), '{{FONT_LINK}}': bk.font_link(brands['light']), '{{FONT_FACES}}': bk.font_faces(brands['light']), '{{BRAND_LABEL}}': brands['light']['name'], '{{LOGO}}': logo,
         '<!--SECTIONS-->': '\n'.join(secs), '/*SLIDE_CSS*/': '\n'.join(css), '/*BRAND*/': theme, '/*DECK*/': 'window.DECK = ' + js({**{k: deck.get(k) for k in ('title', 'groups', 'words', 'mono') if deck.get(k)}, 'design': design}) + ';',
         '/*COPY*/': 'window.COPY = ' + js({'slides': copies}) + ';', '/*DATA*/': 'window.NOTES = ' + js(notes) + ';\nwindow.ASSETS = ' + js(assets) + ';', '/*ENGINE*/': safe(rd(TPL / 'engine.js')), '/*CORE*/': safe(rd(TPL / 'core.js')),
         '/*DEMOS*/': '\n\n'.join([safe(rd(TPL / 'lib.js'))] + [safe(rd(B / 'src' / f)) for f in own] + demos), '/*START*/': 'L.start(); P.start();'}
html = re.sub('|'.join(re.escape(k) for k in parts), lambda m: parts[m.group(0)], page)
out = Path(opt('--out')) if opt('--out') else (B / 'test.html' if only else B.parent / deck.get('out', 'index.html')); out.write_text(html, encoding='utf-8', newline='\n')
print(f'wrote {out} ({len(html) // 1024} KB), {len(S)} slides')
if 'https://fonts.googleapis.com' in html: warn.append('the fonts come from Google, so the deck is not fully offline: put the .woff2 files in brand/fonts and list them under fonts.files')
for m in D:
    weak = [f'{k} {v:.1f}:1' for k, v, need in D[m]['report'] if v < need - .05]
    if weak: warn.append(f'{m} theme, weak contrast: ' + ', '.join(weak))
for w in warn: print('  look:', w)
if bad: print('PROBLEMS', *bad, sep='\n  '); sys.exit(1)
