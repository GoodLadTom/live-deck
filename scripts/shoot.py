"""python _build/kit/scripts/shoot.py W H light|dark <outdir> [ids] [--page file.html]
Every slide as it arrives and after each press of Enter (#set "presses"; without it, one). Saves pictures, and reports:
  collide  two pieces of text overlap          edge   text runs out of its drawing       bars   something sits under the top bar or the progress
  small    text under 11 px on this screen     empty  a big part of the picture is flat  still  nothing moves while it waits     dead  Enter changes nothing
A real exception (a card lying over another on purpose) goes in src/allow.json as [["slide", "start of the message", "why"]]."""
import io; from deckio import *; from PIL import Image, ImageChops; from playwright.sync_api import sync_playwright
need_deck(); A = [x for x in sys.argv[1:]]; page = A.pop(A.index('--page') + 1) if '--page' in A else None; A = [x for x in A if x != '--page']
W, H, th, out = int(A[0]), int(A[1]), A[2], Path(A[3]); only = A[4].split(',') if len(A) > 4 else None; out.mkdir(parents=True, exist_ok=True)
SET = {s['id']: s['set'] for s in slides(B / 'src')}; ALLOW = J(B / 'src/allow.json', [])
PROBE = '''()=>{const o=E.text;window.__T=[];let fr=[];E.text=function(c,s,x,y,size,col,a=1,w=500,al='left',base='middle',font,sp=0){const r=o.apply(this,arguments),v=c.canvas;if(v.id&&v.id!=='bg'&&c.globalAlpha*a>.35&&String(s).trim()){c.save();c.font=`${w} ${size}px ${font||E.FONT}`;c.letterSpacing=sp+'px';const m=c.measureText(s).width;c.restore();const X=al==='center'?x-m/2:al==='right'?x-m:x,Y=base==='top'?y+size*.12:y-size*.36,t=c.getTransform(),b=v.__r||(v.__r=v.getBoundingClientRect()),k=v.width/b.width;if(Math.abs(t.b)<.001&&Math.abs(t.c)<.001)fr.push([String(s),(t.a*X+t.e)/k,(t.d*Y+t.f)/k,m*t.a/k,size*.74*t.d/k,v.id,size*t.d/k])}return r};const f=()=>{window.__T=fr;fr=[];document.querySelectorAll('canvas').forEach(v=>{v.__r=0});requestAnimationFrame(f)};requestAnimationFrame(f)}'''
CHECK = '''(id)=>{const T=(window.__T||[]).filter(t=>t[5]==='c-'+id),b=[],sec=document.getElementById(id),cv=document.getElementById('c-'+id),R=cv&&cv.getBoundingClientRect(),cover=cv&&cv.dataset.cover==='1';
const bars=['top','bottom'].map(i=>document.getElementById(i).getBoundingClientRect()).filter(r=>r.width*r.height>0),hit=(r,q)=>Math.min(r.right,q.right)-Math.max(r.left,q.left)>2&&Math.min(r.bottom,q.bottom)-Math.max(r.top,q.top)>2;
for(const t of T){if(!cover&&(t[1]<2||t[1]+t[3]>R.width-2||t[2]<1||t[2]+t[4]>R.height-1))b.push('edge: '+t[0]);if(cover){const q={left:R.left+t[1],right:R.left+t[1]+t[3],top:R.top+t[2],bottom:R.top+t[2]+t[4]};if(q.right>0&&q.left<innerWidth){if(bars.some(r=>hit(q,r)))b.push('bars: '+t[0]);const cp=[...sec.querySelectorAll('.copy .h,.copy .lede,.copy .label,.copy button')].some(e=>hit(q,e.getBoundingClientRect()));if(cp)b.push('collide: '+t[0]+' | the words of the slide')}}if(t[6]<11)b.push('small: '+Math.round(t[6]*10)/10+' px '+t[0])}
for(let i=0;i<T.length;i++)for(let j=i+1;j<T.length;j++){const p=T[i],q=T[j],ox=Math.min(p[1]+p[3],q[1]+q[3])-Math.max(p[1],q[1]),oy=Math.min(p[2]+p[4],q[2]+q[4])-Math.max(p[2],q[2]);if(ox>3&&oy>3&&!(p[0]===q[0]&&ox>p[3]*.9))b.push('collide: '+p[0]+' | '+q[0])}
for(const e of sec.querySelectorAll('.copy *,.stage')){const r=e.getBoundingClientRect();if(r.width<2||getComputedStyle(e).visibility==='hidden'||e.closest('svg'))continue;if(bars.some(q=>hit(r,q)))b.push('bars: '+(e.id||e.className||e.tagName));if(r.right>innerWidth+1||r.left<-1||r.bottom>innerHeight+1)b.push('off the screen: '+(e.id||e.className||e.tagName))}
return [...new Set(b)]}'''
def gray(png): return Image.open(io.BytesIO(png)).convert('L')
def flat(im):   # the biggest rectangle with nothing in it, as a share of the picture
    n = 24; m = max(1, round(n * im.height / im.width)); im = im.resize((n * 8, m * 8), Image.BILINEAR); px = im.load(); ht, best = [0] * n, 0
    for y in range(m):
        for x in range(n):
            v = [px[x * 8 + i, y * 8 + j] for i in range(8) for j in range(8)]; ht[x] = ht[x] + 1 if max(v) - min(v) < 7 else 0
        for x in range(n):
            lo = ht[x]
            for x2 in range(x, n): lo = min(lo, ht[x2]); best = max(best, lo * (x2 - x + 1))
            if not lo: continue
    return best / (n * m)
def moved(a, b): d = ImageChops.difference(a, b); return sum(d.point(lambda v: 255 if v > 9 else 0).histogram()[255:]) / (a.width * a.height)
with sync_playwright() as p:
    b = launch(p); g = b.new_page(viewport={'width': W, 'height': H}); msg = []; g.on('console', lambda m: msg.append(m.type + ': ' + m.text[:400]) if m.type in ('error', 'warning') else None); g.on('pageerror', lambda e: msg.append('PAGEERROR ' + str(e)[:400]))
    g.add_init_script(f"localStorage.setItem('deck-theme','{th}')"); g.goto((Path(page).resolve() if page else B.parent / J(B / 'src/deck.json').get('out', 'index.html')).as_uri()); g.wait_for_timeout(1200); g.evaluate(PROBE); ids = g.evaluate("[...document.querySelectorAll('section.step')].map(s=>s.id)"); bad = 0
    for i, s in enumerate(ids):
        if only and s not in only: continue
        g.evaluate(f"document.getElementById('{s}').scrollIntoView({{behavior:'instant'}})"); g.mouse.move(W - 3, H // 2); g.wait_for_timeout(2300); last = None
        box = g.evaluate(f"()=>{{const e=document.querySelector('#{s} .stage, #{s} .field, #{s} .demo')||document.getElementById('{s}'),r=e.getBoundingClientRect(),x=Math.max(0,r.x),y=Math.max(0,r.y);return {{x,y,width:Math.min(innerWidth,r.right)-x,height:Math.min(innerHeight,r.bottom)-y}}}}")
        for n in range(SET.get(s, {}).get('presses', 1) + 1):
            if n: g.keyboard.press('Enter'); g.wait_for_timeout(2400)
            r = g.evaluate(CHECK, s); one = gray(g.screenshot(clip=box)); g.wait_for_timeout(350); two = gray(g.screenshot(clip=box)); mv, fl = moved(one, two), flat(two)
            if fl > .34: r.append(f'empty: {round(fl * 100)}% of the picture is one flat area')
            if mv < .00004: r.append('still: nothing moves while it waits')
            if last is not None and moved(last, two) < .004: r.append('dead: Enter changes almost nothing')
            last = two; r = [x for x in r if not any(q[0] == s and x.startswith(q[1]) for q in ALLOW)]; bad += len(r)
            if r: print(f'{s}.{n}', *r[:9], sep='\n   ')
            g.screenshot(path=str(out / f'{i + 1:02d}_{s}_{n}.jpg'), type='jpeg', quality=90)
    print(f'{W}x{H} {th}: to look at {bad}; missing', g.evaluate('window.__missing'), 'console', list(dict.fromkeys(msg)) or 'clean'); b.close()
