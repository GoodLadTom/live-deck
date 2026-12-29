"""Keeps every deck new. The skill remembers each finished deck: its design, its scenes in words, and a fingerprint of the code.
  fresh.py suggest            four designs far from the recent ones (run before choosing)
  fresh.py used [word]        every scene used so far, or those with a word in them
  fresh.py plan               checks src/plan.json before anything is drawn: variety inside the deck, and scenes too like earlier ones
  fresh.py check              checks the built deck: the design, the scenes and the code against every earlier deck
  fresh.py add ["the verdict"]   remembers this deck. Run once, when it's delivered
  fresh.py import <folder> <name> <date> <brand>   adds an older deck"""
import itertools, random, zlib; from collections import Counter; from deckio import *
HOME = SKILL if (SKILL / 'ledger').exists() else KIT; LF, PF = HOME / 'ledger/ledger.json', HOME / 'ledger/prints.json'; LED, PR = J(LF, []), J(PF, {})
AX = {'bar': ['band', 'bare', 'foot'], 'progress': ['groups', 'rail', 'line', 'ticks', 'chapters'], 'head': ['words', 'mask', 'sweep', 'settle'], 'accent': ['ink', 'under', 'marker', 'quiet'], 'label': ['box', 'bare', 'rule', 'edge'], 'arrive': ['rise', 'side', 'clip'], 'ground': ['dots', 'lattice', 'lines', 'plain', 'own'], 'flip': ['circle', 'wipe', 'lift', 'slant', 'doors'], 'frame': ['panel', 'bare']}
KINDS = {'app': 'a real app doing real work', 'document': 'a page, email or slide being written, marked or fixed', 'data': 'figures or a chart that recalculates', 'place': 'a map, room, building or shelf', 'object': 'a physical thing: a phone, a clock, a tool', 'space': '3D depth', 'people': 'a crowd, a team, seats', 'time': 'the day, the hour or the plan, with its real contents', 'compare': 'two states you move between', 'sort': 'ranking, filtering or grouping in front of you', 'talk': 'a conversation or call', 'build': 'something assembling from its parts', 'game': 'the room votes, guesses or plays', 'tool': 'it really works: type, paste or drop something in', 'type': 'the words themselves are the picture', 'sound': 'a voice or a wave', 'route': 'something travelling through real stops'}
STOP = set('a an the and or of to in on at it its is are was that this with from into out up down by as for one two three each every when then them they you your their his her what which who press enter click drag back goes go comes come next slide scene picture shows room all but not be has have over under after before until same own while only'.split())
stem = lambda w: re.sub(r'(ing|ed|es|s)$', '', w) if len(w) > 4 else w; bag = lambda s: {stem(w) for w in re.findall(r'[a-z]+', s.lower()) if w not in STOP and len(w) > 2}
def near(s, k=2, skip=None):
    a = bag(s); r = []
    for d in LED:
        if d['deck'] == skip: continue
        for i, v in d['scenes'].items(): b = bag(v); r.append((len(a & b) / max(1, min(len(a), len(b))), d['deck'], i, v))
    return sorted(r, reverse=True)[:k]
def prints(js):   # overlapping runs of ten tokens, with numbers and words blanked, so moving a copied scene about doesn't hide it
    js = re.sub(r'(?m)(^|\s)//.*$', '', js); js = re.sub(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"|`(?:[^`\\]|\\.)*`", ' S ', js); t = ['0' if re.match(r'[\d.]', x) else x for x in re.findall(r'[A-Za-z_$][\w$]*|\d*\.?\d+|[^\s\w]', js)]
    return sorted({h for h in (zlib.crc32(' '.join(t[i:i + 10]).encode()) for i in range(len(t) - 9)) if h % 3 == 0})
def read_deck(b):   # this skill's format, or a slides/<id>/demo.js folder from navaigate-present
    if list((b / 'src').glob('*.txt')) if (b / 'src').exists() else 0: return [(s['id'], s['js']) for s in slides(b / 'src')]
    d = J(b / 'deck.json', {}); return [(i, rd(b / 'slides' / i / 'demo.js')) for i in d.get('slides', []) if (b / 'slides' / i / 'demo.js').exists()]
def remember(b, name, date, brand, design, said=''):
    S = read_deck(b); LED[:] = [d for d in LED if d['deck'] != name]; sc = {i: scene_line(js)[:260] for i, js in S if len(scene_line(js)) > 20}; first = S[0][0] if S else ''
    LED.append({'deck': name, 'date': date, 'brand': brand, 'design': design, 'opening': sc.get(first, ''), 'scenes': sc, **({'said': said} if said else {})}); PR[name] = {i: prints(js) for i, js in S if len(js) > 300}
    for f in ('helpers.js', 'ground.js', 'kit.js'):
        if (b / 'src' / f).exists(): PR[name][f] = prints(rd(b / 'src' / f))
    LF.write_text(json.dumps(LED, ensure_ascii=False, indent=1), encoding='utf-8'); PF.write_text(json.dumps(PR, separators=(',', ':')), encoding='utf-8'); print(f'remembered {name}: {len(sc)} scenes')
LIMIT = .42   # scenes written from scratch share under .35, mostly the plumbing; a copied one shares far more
gap = lambda a, b: sum(1 for k in AX if a.get(k) != b.get(k))
cmd = sys.argv[1] if len(sys.argv) > 1 else 'help'; bad = 0
if cmd == 'suggest':
    rec = [d['design'] for d in LED if d.get('design')][-8:]; rnd = random.Random(); pool = [{k: rnd.choice(v) for k, v in AX.items()} for _ in range(4000)]; pool.sort(key=lambda d: -min([gap(d, r) for r in rec] or [9]) * 10 - sum(gap(d, r) for r in rec)); out = []
    for d in pool:
        if all(gap(d, x) >= 6 for x in out): out.append(d)
        if len(out) == 4: break
    for d in out: print(json.dumps(d))
    print('Each differs from every recent deck in at least', min(gap(d, r) for d in out for r in rec) if rec else 9, 'of 9 ways. Take the one that suits the subject, or mix. "own" ground means you draw it in src/ground.js.')
elif cmd == 'used':
    q = sys.argv[2].lower() if len(sys.argv) > 2 else ''
    for d in LED:
        r = [f'   {i}: {v}' for i, v in d['scenes'].items() if q in v.lower()]
        if r: print(f'{d["deck"]} ({d["date"]})', *r, sep='\n')
elif cmd == 'plan':
    need_deck(); P = J(B / 'src/plan.json') or sys.exit('no src/plan.json'); S = P['slides']; say = []; n = len(S); cnt = Counter(s['kind'] for s in S); lay = Counter(s['layout'] for s in S)
    for k in ('subject', 'room', 'world', 'feeling', 'opening', 'why_new'): say += [] if len(P.get(k, '')) > 12 else [f'"{k}" is missing or too thin']
    for a, b in zip(S, S[1:]):
        if a['kind'] == b['kind']: say.append(f'{a["id"]} and {b["id"]} are both "{a["kind"]}", side by side')
    for a, b, c in zip(S, S[1:], S[2:]):
        if a['layout'] == b['layout'] == c['layout']: say.append(f'{a["id"]}, {b["id"]}, {c["id"]}: three in a row laid out "{a["layout"]}"')
    for s in S:
        if s['kind'] not in KINDS: say.append(f'{s["id"]}: kind "{s["kind"]}" is not one of {", ".join(KINDS)}')
        if len(s.get('scene', '').split()) < 12: say.append(f'{s["id"]}: the scene is too vague to draw. Say what is on the picture and what happens')
        if len(s.get('press', '')) < 6: say.append(f'{s["id"]}: what does the presenter press or drag, and what does it show?')
        if len(s.get('stuff', '')) < 6: say.append(f'{s["id"]}: which real words, figures or files fill the picture?')
    for k, v in cnt.items():
        if v > max(3, n * .22): say.append(f'{v} of {n} scenes are "{k}": spread them out')
    if n >= 8 and len(cnt) < 6: say.append(f'only {len(cnt)} kinds of scene in {n} slides: use at least 6')
    if n >= 8 and len(lay) < 3: say.append(f'only {len(lay)} layouts in {n} slides: use at least 3')
    print('kinds', dict(cnt), '| layouts', dict(lay)); print('CHANGE:' if say else 'The plan is varied.', *say, sep='\n  '); print('\nNearest earlier scenes. If yours would look like one of these, change yours:')
    for s in [{'id': 'opening', 'scene': P.get('opening', '')}] + S:
        for v, d, i, t in near(s['scene'], 1): print(f'  {round(v * 100):3}%  {s["id"]}: {s["scene"][:90]}\n        {d} / {i}: {t[:130]}') if v >= .3 else None
    bad = len(say)
elif cmd == 'check':
    need_deck(); name = J(B / 'src/deck.json')['title']; design = J(B / 'src/design.json', {}); hits = []
    for d in LED:
        if d['deck'] != name and d.get('design') and design and d in [x for x in LED if x.get('design')][-6:] and gap(d['design'], design) < 5: hits.append(f'the design differs from "{d["deck"]}" in only {gap(d["design"], design)} of {len(AX)} ways')
    own = [(i, js) for i, js in read_deck(B)] + [(f, rd(B / 'src' / f)) for f in ('helpers.js', 'ground.js') if (B / 'src' / f).exists()]
    for i, js in own:
        a = set(prints(js)); r = sorted(((len(a & set(q)) / max(1, len(a)), d, k) for d, pr in PR.items() if d != name for k, q in pr.items()), reverse=True)[:1] if len(a) > 25 else []
        if r and r[0][0] > LIMIT: hits.append(f'{i}: {round(r[0][0] * 100)}% of its code is the same as {r[0][1]} / {r[0][2]}: that is a copy, not a new scene')
        v = near(scene_line(js), 1, name)
        if v and v[0][0] > .72 and len(bag(scene_line(js))) > 5: hits.append(f'{i}: reads like {v[0][1]} / {v[0][2]}: {v[0][3][:110]}')
    twin = []
    for (i, x), (j, y) in itertools.combinations(own, 2):
        a, b = set(prints(x)), set(prints(y)); m = min(len(a), len(b))
        if m > 25 and len(a & b) / m > .5: twin.append((len(a & b) / m, i, j))
    hits += [f'{i} and {j} share {round(v * 100)}% of their code: they will look alike' for v, i, j in sorted(twin, reverse=True)[:6]] + ([f'and {len(twin) - 6} more pairs like that'] if len(twin) > 6 else [])
    print('REPEATS:' if hits else f'New: nothing like the {len(LED)} decks before it.', *hits, sep='\n  '); bad = len(hits)
elif cmd == 'add':
    need_deck(); import datetime; remember(B, J(B / 'src/deck.json')['title'], datetime.date.today().isoformat(), J(B / 'brand/light.json')['name'], J(B / 'src/design.json', {}), ' '.join(sys.argv[2:]))
elif cmd == 'import': b = Path(sys.argv[2]); remember(b if (b / 'src').exists() or (b / 'slides').exists() else b / '_build', sys.argv[3], sys.argv[4], sys.argv[5], json.loads(sys.argv[6]) if len(sys.argv) > 6 else {})
else: print(__doc__, '\nkinds:', *[f'  {k}: {v}' for k, v in KINDS.items()], sep='\n')
sys.exit(1 if bad else 0)
