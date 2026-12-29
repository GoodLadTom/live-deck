"""python _build/kit/scripts/words.py: reads every word on the slides and lists what a careful editor would stop at:
sentences and figures that aren't in source/words.txt (for a deck you're writing yourself, deck.json "original": true, only the figures), words typed into the code (they can't be edited on the page), and slop."""
from deckio import *
need_deck(); S = slides(B / 'src'); src = B / 'source/words.txt'; T = rd(src) if src.exists() else ''; brand = J(B / 'brand/light.json')
nz = lambda x: ' ' + re.sub(r'[^\w%]+', ' ', x.lower().replace('\u2019', "'").replace("'", '')).strip() + ' '; NT = nz(T); nums = set(re.findall(r'\d+(?:[.,]\d+)*', T))
SLOP = 'delve|leverage|harness|unlock|unleash|foster|showcase|tackle|streamline|empower|reimagine|revolutioni[sz]e|robust|seamless(?:ly)?|groundbreaking|transformative|cutting-edge|pivotal|comprehensive|game-?changer|supercharge|elevate|synergy|ecosystem|paradigm|journey|at its core|in today|let\'s dive'
US = r'\b(?:color|center|organiz|optimiz|analyz|personaliz|summariz|prioritiz|behavior|favorite|catalog\b|gray\b)\w*'
new, figs, slop, code = [], [], [], []; ORIG = J(B / 'src/deck.json').get('original')
for s in S:
    for k, v in [('label', s['label']), ('headline', s['headline']), ('body', s['body'])] + list(strings(s['extra'])):
        if T and not ORIG and len(v.split()) > 1 and nz(v) not in NT: new.append(f'{s["id"]:10} {k:14} {v[:150]}')
        if T: figs += [f'{s["id"]:10} {n:8} in "{v[:90]}"' for n in re.findall(r'\d+(?:[.,]\d+)*', v) if n not in nums]
        hit = re.findall(r'(?i)\b(?:' + SLOP + r')\b', v) + ([] if not brand.get('locale', 'en-GB').startswith('en-GB') else re.findall(US, v, re.I)) + re.findall('[\u2014\u2013]| -- |[\U0001F300-\U0001FAFF\u2600-\u27BF]', v)
        if hit: slop.append(f'{s["id"]:10} {hit} in "{v[:90]}"')
    for v in re.findall(r"'((?:[^'\\\n]|\\.){4,})'|\"((?:[^\"\\\n]|\\.){4,})\"|`((?:[^`\\]|\\.){4,})`", re.sub(r'(?m)//.*$', '', s['js'])):
        v = ''.join(v)
        if re.search(r'[A-Za-z]{2,} [A-Za-z]{2,}', v) and not re.search(r'[<>#;={}]|px|rgba|Georgia|serif', v): code.append(f'{s["id"]:10} {v[:110]}')
for t, a in (('NOT IN THE SOURCE (fine for small button words; not for sentences unless you were asked to write)', new), ('FIGURES NOT IN THE SOURCE (each needs a reason)', figs), ('SLOP, DASHES, EMOJI, US SPELLING', slop), ('WORDS TYPED INTO THE CODE (move them to #extra)', code)):
    print(f'{t}: {len(a) or "none"}', *a[:60], sep='\n  ')
if not T: print('no source/words.txt, so nothing was compared with a source: check every fact by hand')
long = [f'{s["id"]} ({len(s["body"].split())} words)' for s in S if len(s['body'].split()) > 45] + [f'{s["id"]} (headline {len(s["headline"].split())} words)' for s in S if len(s['headline'].split()) > 12]; print('TOO LONG TO TAKE IN:', long or 'none')
