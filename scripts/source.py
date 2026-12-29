"""python source.py <file> [more files] [--out folder]: reads the words out of someone's material (.pptx .docx .html .md .txt .pdf) and writes
words.txt (everything it says, slide by slide) and, from a .pptx or a file whose slides carry notes, notes.json ([{say, do, ask}] for each slide).
It takes only words. How the original looks is never a guide to how the new deck looks."""
import zipfile, xml.etree.ElementTree as X, html; from deckio import *
A = sys.argv[1:]; out = Path(A.pop(A.index('--out') + 1)) if '--out' in A else (B / 'source' if (B / 'src').exists() else Path('.')); A = [a for a in A if a != '--out']; out.mkdir(parents=True, exist_ok=True)
T = '{http://schemas.openxmlformats.org/drawingml/2006/main}'; W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'; R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}'
def paras(x, ns): return [t for t in (''.join((r.text or '') if r.tag == ns + 't' else ' ' if r.tag in (ns + 'br', ns + 'tab') else '' for r in p.iter()).strip() for p in x.iter(ns + 'p')) if t]
def sort_notes(lines):   # lines under a heading like "Say", "Do", "If they ask" go to that part; the rest are things to say
    n, k = {'say': [], 'do': [], 'ask': []}, 'say'
    for l in lines:
        m = re.match(r'(?i)^(say|script|do|demo|action|if (?:they|someone|asked)[^:]{0,20}|ask|questions?|q&a)\s*:?\s*$', l) or re.match(r'(?i)^(say|do|ask|if they ask)\s*:\s*(.+)$', l)
        if m: w = m.group(1).lower(); k = 'do' if w in ('do', 'demo', 'action') else 'say' if w in ('say', 'script') else 'ask'; l = m.group(2) if m.lastindex and m.lastindex > 1 else ''
        if l and not re.fullmatch(r'\d+', l): n[k].append(l)
    return n
def pptx(f):
    z = zipfile.ZipFile(f); P = X.fromstring(z.read('ppt/presentation.xml')); rel = {r.get('Id'): r.get('Target') for r in X.fromstring(z.read('ppt/_rels/presentation.xml.rels'))}; o, N = [], []
    for i, s in enumerate(x for x in P.iter() if x.tag.endswith('}sldId')):
        p = 'ppt/' + rel[s.get(R + 'id')].lstrip('/').removeprefix('ppt/'); o += [f'\n=== {i + 1}' + (' (hidden)' if X.fromstring(z.read(p)).get('show') == '0' else '')] + paras(X.fromstring(z.read(p)), T); q = p.replace('slides/', 'slides/_rels/') + '.rels'; n = []
        if q in z.namelist():
            for r in X.fromstring(z.read(q)):
                if r.get('Type').endswith('/notesSlide'):
                    x = X.fromstring(z.read('ppt/notesSlides/' + r.get('Target').split('/')[-1]))
                    for sp in x.iter('{http://schemas.openxmlformats.org/presentationml/2006/main}sp'):
                        ph = [e for e in sp.iter() if e.tag.endswith('}ph')]
                        if ph and ph[0].get('type') == 'body': n += paras(sp, T)
        N.append(sort_notes(n))
    return o, N
def htm(s):
    s = re.sub(r'(?is)<(script|style|svg|head)\b.*?</\1>', ' ', s); parts = re.split(r'(?i)<section\b', s); o = []
    for i, p in enumerate(parts):
        t = [re.sub(r'\s+', ' ', html.unescape(x)).strip() for x in re.sub(r'(?s)<[^>]+>', '\n', re.sub(r'(?i)</?(b|i|em|strong|span|a|mark|code|kbd|sup|sub)\b[^>]*>', '', ('<' if i else '') + p)).split('\n')]; t = [x for x in t if x]
        if t: o += ([f'\n=== {i}'] if len(parts) > 1 else []) + t
    return o
words, notes = [], []
for a in map(Path, A):
    e = a.suffix.lower(); words.append(f'\n##### {a.name}')
    if e == '.pptx': o, n = pptx(a); words += o; notes += n
    elif e == '.docx': words += paras(X.fromstring(zipfile.ZipFile(a).read('word/document.xml')), W)
    elif e in ('.html', '.htm'):
        o = htm(rd(a)); words += o
        if len(' '.join(o)) < 400 or 'window.' in rd(a): print(f'  look: {a.name} draws some of its words with code, so open it in a browser and check nothing is missing from words.txt')
    elif e == '.pdf':
        try: from pypdf import PdfReader
        except ImportError: sys.exit('a PDF needs pypdf: pip install pypdf')
        for i, p in enumerate(PdfReader(a).pages): words += [f'\n=== {i + 1}', p.extract_text()]
    else: words.append(rd(a))
t = '\n'.join(words).strip() + '\n'; (out / 'words.txt').write_text(t, encoding='utf-8'); print(f'{out / "words.txt"}: {len(t.split())} words, {t.count(chr(10) + "=== ")} slides')
if any(any(n.values()) for n in notes): (out / 'notes.json').write_text(json.dumps(notes, ensure_ascii=False, indent=1), encoding='utf-8'); print(f'{out / "notes.json"}: speaker notes for {sum(any(n.values()) for n in notes)} slides')
