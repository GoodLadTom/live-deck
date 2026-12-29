"""Turn a brand.json into everything a deck needs: CSS tokens, the BRAND object the engine reads, the font links and
the logo markup. Used by build.py (every build) and brand.py (setup and checks).

A brand needs only three colours (ground, text, accent). Everything else is derived and contrast-checked here, so a
slide never hard-codes a colour and the same slides work for a light or a dark brand.
"""
import base64, json, os, re, urllib.parse, urllib.request
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
# A member's brands live in their own home folder, not in the skill, so updating the skill never touches them.
# NAVAIGATE_PRESENT_HOME moves it (for a shared drive, say).
HOME = Path(os.environ.get('NAVAIGATE_PRESENT_HOME') or (Path.home() / '.navaigate-present'))
BRANDS = HOME / 'brands'

CORNERS = {   # css: pill radius, inner pill radius, card radius, small radius; js: card, pill, small
    'pill': ('999px', '999px', '24px', '16px', (22, 999, 12)),
    'soft': ('10px', '7px', '18px', '12px', (16, 10, 9)),
    'square': ('3px', '2px', '6px', '4px', (6, 3, 3)),
}
DEFAULT_FALLBACK = {'head': 'system-ui, sans-serif', 'body': 'system-ui, sans-serif', 'label': 'system-ui, sans-serif'}


# ---------- colour maths ----------
def rgb(h):
    h = h.strip().lstrip('#')
    if len(h) == 3: h = ''.join(ch * 2 for ch in h)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def hexc(c):
    return '#%02X%02X%02X' % tuple(max(0, min(255, round(v))) for v in c)


def mix(a, b, k):
    A, B = rgb(a), rgb(b)
    return hexc(tuple(A[i] + (B[i] - A[i]) * k for i in range(3)))


def rgba(h, a):
    r, g, b = rgb(h); return f'rgba({r},{g},{b},{a})'


def lum(h):
    def ch(v):
        v /= 255; return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb(h); return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True); return (la + 0.05) / (lb + 0.05)


def towards(c, target, against, need):
    """Move colour c towards target until it reaches the contrast ratio `need` against `against`."""
    k, out = 0.0, c
    while contrast(out, against) < need and k < 1:
        k += 0.04; out = mix(c, target, k)
    return out


def best_on(bg):
    return '#0A0A0A' if contrast('#0A0A0A', bg) >= contrast('#FFFFFF', bg) else '#FFFFFF'


# ---------- loading ----------
def brand_dir(ref, deck_dir=None):
    """ref is a brand slug (a folder in BRANDS, ~/.navaigate-present/brands) or a path to a brand folder or brand.json."""
    p = Path(ref)
    if p.suffix == '.json' and p.exists(): return p.parent
    if p.is_dir() and (p / 'brand.json').exists(): return p
    if deck_dir and (Path(deck_dir) / ref / 'brand.json').exists(): return Path(deck_dir) / ref
    d = BRANDS / ref
    if (d / 'brand.json').exists(): return d
    have = sorted(x.name for x in BRANDS.iterdir() if (x / 'brand.json').exists()) if BRANDS.exists() else []
    raise SystemExit(f'brand "{ref}" not found. Brands set up so far: {", ".join(have) or "none"}. Set this brand up first (SKILL.md, section 1).')


def load(ref, deck_dir=None):
    d = brand_dir(ref, deck_dir)
    b = json.loads((d / 'brand.json').read_text(encoding='utf-8'))
    b['_dir'] = str(d)
    return b


# ---------- derivation ----------
def derive(b):
    c = b.get('colours', {})
    for k in ('ground', 'text', 'accent'):
        if not re.fullmatch(r'#[0-9A-Fa-f]{6}|#[0-9A-Fa-f]{3}', c.get(k, '')):
            raise SystemExit(f'brand.json colours.{k} must be a hex colour like #E4572E (got {c.get(k)!r})')
    ground, text, accent = hexc(rgb(c['ground'])), hexc(rgb(c['text'])), hexc(rgb(c['accent']))
    mode = b.get('mode') or ('light' if lum(ground) > 0.35 else 'dark')
    dark = mode == 'dark'
    if contrast(text, ground) < 7:
        text = towards(text, '#FFFFFF' if dark else '#000000', ground, 7)
    if dark:
        s1 = c.get('surface') or mix(ground, text, 0.05); s2 = c.get('surface2') or mix(ground, text, 0.085); s3 = c.get('surface3') or mix(ground, text, 0.12)
        hi = mix(text, '#FFFFFF', 0.5) if text.upper() != '#FFFFFF' else '#FFFFFF'
        la = (0.08, 0.15, 0.28)
    else:
        s1 = c.get('surface') or ('#FFFFFF' if lum(ground) < 0.97 else mix(ground, text, 0.03))
        s2 = c.get('surface2') or mix(ground, text, 0.035); s3 = c.get('surface3') or mix(ground, text, 0.07)
        hi = mix(text, '#000000', 0.3)
        la = (0.09, 0.15, 0.26)
    muted = towards(c.get('muted') or mix(text, ground, 0.36), text, ground, 4.5)
    muted = towards(muted, text, s1, 4.5)
    dim = towards(mix(text, ground, 0.52), text, ground, 3.0)
    accent_ink = towards(towards(accent, hi, ground, 4.5), hi, s1, 4.5)
    accent2 = hexc(rgb(c.get('accent2') or '#22B366'))
    bad = hexc(rgb(c.get('bad') or '#E5484D'))
    col = {
        'ground': ground, 's1': hexc(rgb(s1)), 's2': s2, 's3': s3,
        'line': rgba(text, la[0]), 'line2': rgba(text, la[1]), 'line3': rgba(text, la[2]),
        'text': text, 'hi': hi, 'muted': muted, 'dim': dim,
        'accent': accent, 'accentInk': accent_ink,
        'accentSoft': mix(accent, '#FFFFFF', 0.18) if dark else mix(accent, '#000000', 0.12),
        'accentPale': mix(accent, '#FFFFFF', 0.62),
        'accent2': accent2, 'good': accent2, 'bad': bad,
        'onAccent': best_on(accent), 'onHi': best_on(hi), 'white': '#FFFFFF', 'ink': '#0A0A0A',
    }
    corners = b.get('corners', 'soft'); corners = corners if corners in CORNERS else 'soft'
    rp, rpin, r, rsm, jsr = CORNERS[corners]
    f = b.get('fonts', {})

    def fam(role):
        x = f.get(role) or {}
        fam_ = x.get('family') or (f.get('body') or {}).get('family') or 'Inter'
        return f'"{fam_}", ' + (x.get('fallback') or DEFAULT_FALLBACK[role])
    head_w = int((f.get('head') or {}).get('weight', 600))
    lab = f.get('label') or {}
    upper, track = lab.get('upper', True), float(lab.get('tracking', 0.16 if lab.get('upper', True) else 0.02))
    head_track = float((f.get('head') or {}).get('tracking', -0.036))
    logo = b.get('logo') or {}
    css = {
        'ground': ground, 's1': col['s1'], 's2': s2, 's3': s3, 'line': col['line'], 'line2': col['line2'], 'line3': col['line3'],
        'text': text, 'hi': hi, 'muted': muted, 'dim': dim,
        'accent': accent, 'accent-ink': accent_ink, 'accent-hover': col['accentSoft'], 'accent-wash': rgba(accent, 0.12 if dark else 0.1),
        'accent-line': rgba(accent, 0.38), 'accent2': accent2, 'bad': bad, 'on-accent': col['onAccent'], 'on-hi': col['onHi'],
        'topbar': rgba(ground, 0.82), 'track': rgba(text, 0.12), 'hover': rgba(text, 0.04),
        'thumb': hi if dark else '#FFFFFF', 'thumb-shadow': 'rgba(0,0,0,.5)' if dark else 'rgba(20,22,32,.18)',
        'bezel': '#141619' if dark else '#1C1D21',
        'shadow': '0 34px 90px -44px rgba(0,0,0,.85),0 2px 10px -4px rgba(0,0,0,.5)' if dark else '0 16px 44px rgba(24,26,36,.08),0 1px 3px rgba(24,26,36,.05)',
        'lift': 'none' if dark else '0 6px 18px rgba(24,26,36,.06)',
        'dot-glow': f'0 0 12px {rgba(accent, 0.55)}' if dark else 'none',
        'head': fam('head'), 'body': fam('body'), 'label': fam('label'), 'head-w': str(head_w), 'head-track': f'{head_track}em',
        'lt': f'{track}em', 'lc': 'uppercase' if upper else 'none',
        'rp': rp, 'rp-in': rpin, 'r': r, 'r-sm': rsm,
        'logo-h': f'{min(64, max(24, int(logo.get("height", 46))))}px',
    }
    load_list = []
    for role, weights in (('head', (head_w, 500)), ('body', (400, 500, 600)), ('label', (500, 600))):
        name = ((f.get(role) or {}).get('family')) or ((f.get('body') or {}).get('family')) or 'Inter'
        for w in weights: load_list.append(f'{w} 20px "{name}"')
    js = {
        'name': b.get('name', 'Brand'), 'mode': mode, 'ground': b.get('ground', 'dots'), 'locale': b.get('locale', 'en-GB'),
        'currency': b.get('currency', 'GBP'), 'col': col,
        'font': {'head': fam('head'), 'body': fam('body'), 'label': fam('label'), 'headWeight': head_w, 'labelUpper': upper,
                 'labelTrack': track, 'load': sorted(set(load_list))},
        'radius': {'card': jsr[0], 'pill': jsr[1], 'small': jsr[2]},
    }
    report = [
        ('text on the ground', contrast(text, ground), 7), ('muted text on the ground', contrast(muted, ground), 4.5),
        ('muted text on a card', contrast(muted, col['s1']), 4.5), ('labels (dim) on the ground', contrast(dim, ground), 3),
        ('accent words on the ground', contrast(accent_ink, ground), 4.5), ('button words on the accent', contrast(col['onAccent'], accent), 4.5),
    ]
    return {'mode': mode, 'col': col, 'css': css, 'js': js, 'report': report, 'corners': corners}


def css_block(d):
    return '\n'.join(f'  --{k}:{v};' for k, v in d['css'].items())


# ---------- fonts ----------
def google_families(b):
    """{family: [weights]} for every Google font the brand uses (skipping families supplied as files)."""
    f = b.get('fonts', {}); files = {x.get('family') for x in f.get('files', [])}
    want = {}
    roles = {'head': ((f.get('head') or {}).get('weight', 600), 500), 'body': (400, 500, 600), 'label': (500, 600)}
    for role, ws in roles.items():
        name = ((f.get(role) or {}).get('family')) or ((f.get('body') or {}).get('family')) or 'Inter'
        if name in files or (f.get(role) or {}).get('source') == 'system': continue
        want.setdefault(name, set()).update(int(w) for w in ws)
    over = b.get('googleWeights') or {}   # written by brand.py check when a family lacks a weight
    return {k: sorted(over.get(k, v)) for k, v in want.items()}


def google_url(family, weights):
    return 'https://fonts.googleapis.com/css2?family=' + urllib.parse.quote_plus(family) + ':wght@' + ';'.join(map(str, weights)) + '&display=swap'


def font_link(b):
    fams = google_families(b)
    if not fams: return ''
    links = ['<link rel="preconnect" href="https://fonts.googleapis.com">', '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>']
    # one link per family, so a family that lacks a weight never takes the others down with it
    links += [f'<link href="{google_url(k, v)}" rel="stylesheet">' for k, v in fams.items()]
    return '\n'.join(links)


def font_faces(b):
    out = []
    for x in (b.get('fonts') or {}).get('files', []):
        p = Path(b['_dir']) / x['file']
        if not p.exists(): print(f'  font file missing: {p}'); continue
        fmt = {'.woff2': 'woff2', '.woff': 'woff', '.ttf': 'truetype', '.otf': 'opentype'}.get(p.suffix.lower(), 'woff2')
        data = base64.b64encode(p.read_bytes()).decode()
        out.append(f'@font-face{{font-family:"{x["family"]}";font-weight:{x.get("weight", 400)};font-style:{x.get("style", "normal")};font-display:swap;'
                   f'src:url(data:font/{fmt};base64,{data}) format("{fmt}")}}')
    return '\n'.join(out)


def check_google(b):
    """Fetch each Google family's CSS; drop weights the family doesn't have. Returns ({family: weights}, problems)."""
    ok, problems = {}, []
    for fam_, ws in google_families(b).items():
        def works(w):
            try:
                req = urllib.request.Request(google_url(fam_, w), headers={'User-Agent': 'Mozilla/5.0'})
                with urllib.request.urlopen(req, timeout=15) as r: return r.status == 200
            except Exception: return False
        if works(ws): ok[fam_] = ws; continue
        good = [w for w in ws if works([w])]
        if not good:   # none of the asked-for weights: find the nearest the family does have (Space Mono is 400 and 700 only)
            near = sorted({100, 200, 300, 400, 500, 600, 700, 800, 900} - set(ws), key=lambda w: min(abs(w - x) for x in ws))
            good = sorted(w for w in near[:4] if works([w]))[:3]
        if good: ok[fam_] = good; problems.append(f'{fam_}: using weights {good} (it has no {sorted(set(ws) - set(good))}); the browser picks the nearest')
        else: problems.append(f'{fam_}: not on Google Fonts (check the spelling, or supply the font files)')
    return ok, problems


# ---------- logo ----------
def logo_markup(b, which='file'):
    lg = b.get('logo') or {}
    name = lg.get(which) or lg.get('file')
    if not name: return f'<span class="brand-word">{b.get("name", "")}</span>'
    p = Path(b['_dir']) / name
    if not p.exists(): raise SystemExit(f'logo file not found: {p}')
    if p.suffix.lower() == '.svg':
        svg = p.read_text(encoding='utf-8')
        svg = re.sub(r'<\?xml[^>]*>\s*', '', svg); svg = re.sub(r'<!DOCTYPE[^>]*>\s*', '', svg, flags=re.I)
        svg = svg.replace('role="img"', 'aria-hidden="true"')
        head = re.search(r'<svg\b[^>]*>', svg)
        if head and 'viewBox' not in head.group(0):   # without a viewBox a logo can't scale to fit its box
            w, h = re.search(r'(?<![\w-])width="([\d.]+)', head.group(0)), re.search(r'(?<![\w-])height="([\d.]+)', head.group(0))
            if w and h: svg = svg.replace(head.group(0), head.group(0)[:-1] + f' viewBox="0 0 {w.group(1)} {h.group(1)}">', 1)
        return svg.strip()
    mime = {'.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp'}.get(p.suffix.lower(), 'image/png')
    return f'<img alt="" src="data:{mime};base64,{base64.b64encode(p.read_bytes()).decode()}">'
