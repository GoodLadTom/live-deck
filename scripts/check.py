"""python _build/kit/scripts/check.py [tests|pictures] [--quick]: builds the deck, then runs every test, several at a time: words, no-repeats, moving about, notes, editing, copy buttons, checks.py, and pictures at three sizes in both themes.
Pictures land in _build/shots/<size>. tests or pictures runs just that half. --quick takes only the 1920x1080 light set. The full run of a 25-slide deck takes a few minutes."""
import subprocess, time; from concurrent.futures import ThreadPoolExecutor; from deckio import *
need_deck(); H = Path(__file__).parent; t0 = time.time(); P = [sys.executable, '-X', 'utf8']
def sh(*a): r = subprocess.run([*P, *map(str, a)], capture_output=True, text=True, encoding='utf-8', errors='replace'); return r.returncode, (r.stdout + r.stderr[-1500:]).strip()
c, o = sh(H / 'build.py'); print(o)
if c: sys.exit(1)
ids = [s['id'] for s in slides(B / 'src')]; n = 5; cut = [ids[i:i + n] for i in range(0, len(ids), n)]; J1 = [('words', H / 'words.py'), ('fresh', H / 'fresh.py', 'check')] + [(f'functions {x}', H / 'functions.py', x) for x in 'abc']
if (B / 'checks.py').exists(): J1 += [(f'checks {x}', B / 'checks.py', x) for x in sh(B / 'checks.py', '--parts')[1].split()]
for W, HH, th in ((1920, 1080, 'light'), (1440, 900, 'dark'), (1280, 720, 'light'))[:1 if '--quick' in sys.argv else 3]: J1 += [(f'{W}x{HH} {th} {k + 1}/{len(cut)}', H / 'shoot.py', W, HH, th, B / f'shots/{W}_{th}', ','.join(q)) for k, q in enumerate(cut)]
half = [x for x in sys.argv[1:] if x in ('tests', 'pictures')]; fails = []
if half: J1 = [j for j in J1 if ('shoot.py' in str(j[1])) == (half[0] == 'pictures')]
with ThreadPoolExecutor(5) as ex:   # five browsers at once is as many as the graphics card takes without slowing the scenes down
    for j, (c, o) in zip(J1, ex.map(lambda j: sh(*j[1:]), J1)):
        lines = [l for l in o.split('\n') if not l.startswith('pass')]; good = not c and not re.search(r'FAIL|Traceback|to look at [1-9]|PAGEERROR|error:', o); fails += [] if good else [j[0]]; print(f'\n== {j[0]}: {"ok" if good else "LOOK"}', *(lines if not good or j[0] in ('words', 'fresh') else lines[-1:]), sep='\n   ')
print(f'\n{round(time.time() - t0)} s. {"Everything passed." if not fails else "To look at: " + ", ".join(fails)}\nNow look at every picture at full size (sheet.py). A test can\'t tell you if a slide is any good.')
