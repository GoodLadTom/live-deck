"""Shared by the other scripts: reads a deck's source. Not run on its own."""
import json, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding='utf-8')
    except Exception: pass
KIT = Path(__file__).resolve().parent.parent                       # the skill, or a deck's own _build/kit
B = KIT.parent                                                     # a deck's _build, when run from its kit
SKILL = Path.home() / '.claude/skills/live-deck'
BLOCKS = 'set|ctl|over|stage|section|extra|notes|css|js'
rd = lambda p: Path(p).read_text(encoding='utf-8')
J = lambda p, d=None: json.loads(rd(p)) if Path(p).exists() else d

def need_deck():
    if not (B / 'src').exists(): sys.exit("run this from the deck: python _build/kit/scripts/" + Path(sys.argv[0]).name)
    return B

def slides(src):
    """Every slide in src/*.txt, in order: {id, group, label, headline, hl, body, and one entry per # block}."""
    out = []
    for f in sorted(Path(src).glob('*.txt')):
        for part in re.split(r'(?m)^@@ ', rd(f))[1:]:
            head, *bl = re.split(r'(?m)^#(' + BLOCKS + r')[ \t]*$\n?', part)
            h = [x.strip() for x in head.strip('\n').split('\n')]
            if len(h) < 6: sys.exit(f'{f.name}: "@@ {h[0]}" needs five lines under it: group, label, headline, accent phrase, body (got {len(h) - 1})')
            s = dict(zip(('id', 'group', 'label', 'headline', 'hl', 'body'), h[:5] + [' '.join(h[5:]).strip()])); s['file'] = f.name
            for k, v in zip(bl[::2], bl[1::2]):
                if k in ('set', 'extra', 'notes'):
                    try: s[k] = json.loads(v)
                    except json.JSONDecodeError as e: sys.exit(f'{f.name}, {h[0]}, #{k}: {e}')
                else: s[k] = v.strip()
            s.setdefault('set', {}); s.setdefault('extra', {}); s.setdefault('js', ''); out.append(s)
    return out

def scene_line(js):
    m = re.match(r'\s*//\s*(.+)', js or ''); return m.group(1).strip() if m else ''

def strings(o, path=''):
    if isinstance(o, str): yield path, o
    elif isinstance(o, dict):
        for k, v in o.items(): yield from strings(v, f'{path}.{k}' if path else str(k))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from strings(v, f'{path}.{i}')

def launch(p, **k):   # a browser that uses the graphics card, so frame rates mean something
    return p.chromium.launch(args=['--use-angle=d3d11', '--enable-gpu'] if sys.platform == 'win32' else [], **k)
