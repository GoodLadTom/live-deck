// L: the working parts every deck needs. E draws, P moves between slides, L joins them up.
// There are no pictures in here on purpose: windows, charts, people, clocks and wires are drawn fresh in each deck's own
// src/helpers.js and slides, so two decks never look alike.
// Every scene reads its words live from the copy (T('key')), so an edit on the page shows at once.
(() => {
  'use strict';
  const C = E.COL, $ = P.$, $$ = P.$$;
  const L = window.L = { next: {}, keys: {}, copies: [], stages: {} };
  L.t = (id, k) => { const v = k.split('.').reduce((o, x) => (o == null ? o : o[x]), P.S[id] && P.S[id].extra); return v == null ? '' : v; };

  /* ---------- pictures and logos (everything in _build/assets, by file name) ---------- */
  const imgs = L.imgs = {}, cache = {}, STEPS = [24, 32, 48, 64, 96, 128, 192, 256, 384, 512];
  for (const k in ASSETS) { const im = new Image(); im.onload = () => { im.ok = true; }; im.src = ASSETS[k]; imgs[k] = im; }
  // a logo in an s x s box. A one-colour mark (deck.json "mono") takes the theme's ink; tint forces a colour.
  // An SVG is worked out again every time it's drawn, which is slow, so it's drawn once near its size and that picture is used.
  L.icon = (c, k, x, y, s, a = 1, tint) => {
    const im = imgs[k]; if (!im) { if (!L.icon[k]) { L.icon[k] = 1; console.error('no picture called ' + k + ' in assets'); } return; } if (!im.ok || a <= .003) return;
    const r = im.width / im.height, w = r >= 1 ? s : s * r, h = r >= 1 ? s / r : s, col = tint || ((DECK.mono || []).includes(k) ? C.hi : ''), m = c.getTransform(), need = h * Math.hypot(m.a, m.b), H = STEPS.find(q => q >= need) || 512, key = k + col + H; let p = cache[key];
    if (!p) { p = cache[key] = document.createElement('canvas'); p.height = H; p.width = Math.max(1, Math.round(H * r)); const g = p.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, p.width, H); if (col) { g.globalCompositeOperation = 'source-in'; g.fillStyle = col; g.fillRect(0, 0, p.width, H); } }
    c.save(); c.globalAlpha *= a; c.drawImage(p, x + (s - w) / 2, y + (s - h) / 2, w, h); c.restore();
  };
  // a heavy picture drawn once, then moved about as a bitmap. It's drawn again for the other theme, and when the words are edited. q = how many pixels per unit
  const PC = {}; let ver = 0, ready = false; addEventListener('input', () => { ver++; });
  L.pic = (key, w, h, q, fn) => {
    ready = ready || Object.values(imgs).every(i => i.ok); const k = [E.DARK, ver, document.fonts.status, ready, q].join(); let p = PC[key]; if (!p) p = PC[key] = { cv: document.createElement('canvas') };
    if (p.k !== k) { p.k = k; p.cv.width = Math.ceil(w * q); p.cv.height = Math.ceil(h * q); const g = p.cv.getContext('2d'); g.setTransform(q, 0, 0, q, 0, 0); g.k = q; g.u = .7; g.imageSmoothingQuality = 'high'; fn(g); }
    return p.cv;
  };

  /* ---------- stages: eased values, clicks and drags on the drawing ---------- */
  let now = { hits: [], mouse: null };
  function keep() { const m = {}, f = (k, to, sp = 8) => { if (!(k in m)) m[k] = 0; m[k] = E.toward(m[k], to, f.dt, sp); if (Math.abs(m[k] - to) < .0004) m[k] = to; return m[k]; }; f.m = m; f.dt = .016; f.set = (k, v) => { m[k] = v; }; return f; }
  const inside = (R, p) => p && p[0] >= R.x && p[0] <= R.x + R.w && p[1] >= R.y && p[1] <= R.y + R.h;
  // L.stage(id, (c, t, K, s) => ..., { show, grab, drag, clear }). c draws in the slide's own W x H (s.DW, s.DH); t = seconds since the slide came in;
  // K('name', target, speed) = a value that eases to its target. grab(p) says if a drag may start at p; drag(p) runs as it moves, and the thing stays where it's left.
  L.stage = (id, draw, o = {}) => {
    const cv = $('#c-' + id), W = +cv.dataset.w, H = +cv.dataset.h, cover = cv.dataset.cover === '1', K = keep(), me = { hits: [], mouse: null };
    const fit = s => { const k = cover ? Math.max(s.W / W, s.H / H) : 1; return [k, cover ? (s.W - W * k) / 2 : 0, cover ? (s.H - H * k) / 2 : 0]; };
    const st = P.makeStage(cv, { ...(cover ? { dynamic: true } : { W, H }), DW: W, DH: H,
      onShow(s) { s.t = 0; if (o.show) o.show(K, s); },
      draw(c, t, s) {
        K.dt = Math.min(.05, s.dt || .016); me.hits = []; now = me; c.clearRect(0, 0, s.W, s.H); const [k, x, y] = fit(s); c.save(); c.translate(x, y); c.scale(k, k); c.k = s.scale * k; s.see = { x: -x / k, y: -y / k, w: s.W / k, h: s.H / k }; if (cover && s.u0 !== k + x + y) { s.u0 = k + x + y; const z = cv.parentNode.style; z.setProperty('--u', k + 'px'); z.setProperty('--x0', x + 'px'); z.setProperty('--y0', y + 'px'); }
        if (!o.clear && !cover && cv.parentNode.dataset.frame !== 'bare') { c.fillStyle = C.s1; c.fillRect(0, 0, W, H); } draw(c, t, K, s); c.restore(); } });
    const at = e => { const p = P.stagePoint(st, e), [k, x, y] = fit(st); return [(p[0] - x) / k, (p[1] - y) / k]; };
    let held = false, moved = false, from = null; if (o.grab) cv.style.touchAction = 'pan-y';
    cv.addEventListener('pointerdown', e => { moved = false; const p = from = at(e); if (o.grab && o.grab(p)) { held = true; cv.setPointerCapture(e.pointerId); o.drag(p, true); e.preventDefault(); } });
    for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { if (held && o.drop) o.drop(at(e)); held = false; });
    cv.addEventListener('pointermove', e => { me.mouse = at(e); if (held) { if (Math.hypot(me.mouse[0] - from[0], me.mouse[1] - from[1]) > 3) moved = true; o.drag(me.mouse, false); } cv.style.cursor = held || (o.grab && o.grab(me.mouse)) ? (o.cursor || 'grab') : me.hits.some(h => inside(h.R, me.mouse)) ? 'pointer' : ''; });
    cv.addEventListener('pointerleave', () => { me.mouse = null; });
    cv.addEventListener('click', e => { if (moved) { moved = false; return; } const p = at(e), h = me.hits.filter(x => inside(x.R, p)).pop(); if (h) h.fn(p); });
    st.K = K; st.me = me; L.stages[id] = st; return st;
  };
  L.hit = (R, fn) => { now.hits.push({ R, fn }); return inside(R, now.mouse); };   // a place on the drawing that can be clicked; true while the pointer is over it
  // where the words sit, in the drawing's units, so a full-screen scene can keep clear of them
  L.zone = id => { const st = L.stages[id], a = st.canvas.getBoundingClientRect(), b = $(`#${id} .copy`).getBoundingClientRect(), s = st.see || { x: 0, y: 0, w: st.DW }, k = s.w / a.width; return { x: s.x + (b.x - a.x) * k, y: s.y + (b.y - a.y) * k, w: b.width * k, h: b.height * k }; };
  L.leave = (id, fn) => P.off(id, () => setTimeout(() => { if (P.current() !== id) fn(); }, 700));   // put it back once it's off the screen
  // a segmented control or a list: Enter presses the next one, and it starts again after you leave
  L.pick = (id, sel, fn) => {
    const el = $(sel), B = $$('button', el);
    el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; B.forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); fn(B.indexOf(b)); });
    const at = () => B.findIndex(b => b.classList.contains('on')); L.next[id] = () => B[(at() + 1) % B.length].click(); L.leave(id, () => { if (at() !== 0) B[0].click(); });
  };
  // steps: Enter (or the button o.go) goes to the next, and after the last it starts again. s.te(i) = seconds since step i, or -1. Use s.t = t in draw and { show: s.show }
  // o.words: a list in #extra with the button's words for each step, first one included
  L.steps = (id, n, o = {}) => {
    const btn = o.go && $(o.go), lab = () => { if (btn && o.words) btn.textContent = L.t(id, o.words + '.' + s.i); }; if (o.words) addEventListener('input', () => setTimeout(lab, 0));
    const s = { i: 0, t: 0, T: Array(n + 1).fill(-99) }; s.set = i => { for (let j = s.i + 1; j <= i; j++) s.T[j] = s.t; s.i = i; if (!i) s.T.fill(-99); lab(); if (o.on) o.on(i); };
    s.te = i => s.i >= i ? s.t - s.T[i] : -1; s.next = () => s.set((s.i + 1) % (n + 1)); s.show = () => { s.T.fill(-99); }; L.next[id] = s.next; L.leave(id, () => s.set(0)); if (btn) btn.addEventListener('click', s.next); lab(); return s;
  };

  /* ---------- drawing words and plain shapes ---------- */
  L.paper = () => E.DARK ? C.s2 : C.ground;                                   // a sheet lying on the stage
  L.wash = k => E.mixHex(L.paper(), C.accent, E.DARK ? k * 2 : k);             // that sheet, tinted by k
  L.card = (c, R, a = 1, o = {}) => E.card(c, R, a, o.fill || L.paper(), o.lift || 0, o.edge || C.line);
  L.tx = (c, s, x, y, size, col = C.text, a = 1, w = 400, al = 'left') => E.text(c, s, x, y, size, col, a, w, al);
  L.p = (c, s, x, y, size, maxW, col = C.text, a = 1, w = 400, lead = 1.42, al = 'left') => E.para(c, s, x, y, size, maxW, col, a, w, lead, E.FONT, al);
  L.h = (c, s, x, y, size, maxW, col = C.hi, a = 1, al = 'left', lead = 1.1) => { const ls = L.even(c, s, size, maxW, E.HEADW, E.HEAD); ls.forEach((l, i) => E.text(c, l, x, y + i * size * lead, size, col, a, E.HEADW, al, 'top', E.HEAD, -size * .025)); return ls.length * size * lead; };
  L.box = (c, x, y, w, h, r, col, a = 1) => { if (a <= .003 || w <= 0 || h <= 0) return; c.save(); c.globalAlpha *= a; E.rr(c, x, y, w, h, r); c.fillStyle = col; c.fill(); c.restore(); };
  L.edge = (c, x, y, w, h, r, col, a = 1, lw = 1.5) => { if (a <= .003) return; c.save(); c.globalAlpha *= a; E.rr(c, x, y, w, h, r); c.strokeStyle = col; c.lineWidth = lw; c.stroke(); c.restore(); };
  L.clip = (c, x, y, w, h, r = 0) => { E.rr(c, x, y, w, h, r); c.clip(); };
  L.fitAll = (c, a, z, maxW, w = 600, font) => Math.min(...a.map(s => E.fit(c, s, z, maxW, w, font || E.FONT)));   // one size that fits every line in a set
  // words with parts that can be marked, struck out, typed on or faded. segs: [{ s, col, w, hl, strike, a }], o: { size, maxW, lead, k (typed so far, 0 to 1), a, col, w, caret }
  L.rich = (c, segs, x, y, o) => {
    const z = o.size, lh = z * (o.lead || 1.45), sp = E.tw(c, ' ', z, 400), ws = []; let cx = x, cy = y, n = 0;
    segs.forEach((g, gi) => String(g.s).split(/\s+/).filter(Boolean).forEach((s, wi) => {
      const w = E.tw(c, s, z, g.w || o.w || 400), stick = wi === 0 && /^[,.;:?!]/.test(s);
      if (stick) cx -= sp; else if (cx > x && cx + w > x + o.maxW) { cx = x; cy += lh; }
      ws.push({ s, x: cx, y: cy, w, g, gi, n }); n += s.length + 1; cx += w + sp;
    }));
    const upto = (o.k ?? 1) * n, a = o.a ?? 1;
    const runs = []; ws.forEach(v => { if (!v.g.hl || v.n >= upto) return; const r = runs[runs.length - 1]; if (r && r.gi === v.gi && r.y === v.y) r.x1 = v.x + v.w; else runs.push({ gi: v.gi, g: v.g, x: v.x, x1: v.x + v.w, y: v.y }); });
    runs.forEach(r => L.box(c, r.x - z * .11, r.y - z * .16, (r.x1 - r.x + z * .22) * Math.min(1, r.g.hl), z * 1.36, 4, C.accent, a * (r.g.a ?? 1) * (E.DARK ? .42 : .14)));
    ws.forEach((v, i) => {
      const g = v.g, nx = ws[i + 1], ext = nx && nx.gi === v.gi && nx.y === v.y ? sp + 1 : 0, ga = a * (g.a ?? 1); if (v.n >= upto || ga <= .003) return;
      E.text(c, upto - v.n >= v.s.length ? v.s : v.s.slice(0, Math.ceil(upto - v.n)), v.x, v.y, z, g.col || o.col || C.text, ga, g.w || o.w || 400, 'left', 'top');
      if (g.strike) { c.save(); c.globalAlpha *= ga; c.fillStyle = C.accentInk; c.fillRect(v.x - 1, v.y + z * .52, (v.w + ext + 2) * Math.min(1, g.strike), Math.max(2, z * .09)); c.restore(); }
    });
    if (o.caret && upto < n + 40) { const v = ws.filter(q => q.n < upto).pop() || ws[0]; if (v && Math.sin(performance.now() / 160) > -.2) { c.fillStyle = C.accent; c.globalAlpha = a; c.fillRect(v.x + E.tw(c, v.s.slice(0, Math.max(0, Math.ceil(upto - v.n))), z, v.g.w || o.w || 400) + 3, v.y - 1, 2.5, z * 1.15); c.globalAlpha = 1; } }
    return { h: cy + lh - y, ws, n };
  };
  // a wrap with even lines, so no word is left alone on the last one
  const EV = new Map(); L.even = (c, s, size, maxW, w, font) => { const key = [s, size, maxW, w, font, document.fonts.status].join('|'), hit = EV.get(key); if (hit) return hit; if (EV.size > 400) EV.clear(); const n = E.wrap(c, s, size, maxW, w, font).length; let m = maxW; while (n > 1 && m > 40 && E.wrap(c, s, size, m - 6, w, font).length === n) m -= 6; const r = E.wrap(c, s, size, m, w, font); EV.set(key, r); return r; };

  /* ---------- the plumbing for 3D scenes (the scene itself is yours) ---------- */
  L.m4 = {
    mul: (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let v = 0; for (let k = 0; k < 4; k++) v += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = v; } return o; },
    persp: (fov, asp, n, f) => { const t = 1 / Math.tan(fov / 2); return new Float32Array([t / asp, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]); },
    look: (e, c) => { const s = (a, b) => a.map((v, i) => v - b[i]), n = a => { const l = Math.hypot(...a) || 1; return a.map(v => v / l); }, x3 = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], d = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], z = n(s(e, c)), x = n(x3([0, 1, 0], z)), y = x3(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -d(x, e), -d(y, e), -d(z, e), 1]); },
    at: (m, p) => { const q = [0, 1, 2, 3].map(i => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i]); return [q[0] / q[3], q[1] / q[3], q[3]]; },   // where a point lands on the screen, -1 to 1, and how far away it is
  };
  L.gl = cv => {   // gives { gl, program(vs, fs) -> { p, U }, texture(canvas) }, or null when the computer has no WebGL2 (draw a flat version then)
    const gl = cv.getContext('webgl2', { antialias: true, alpha: true, premultipliedAlpha: true }); if (!gl) return null;
    return { gl, program(v, f) { const p = gl.createProgram(); for (const [t, q] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const h = gl.createShader(t); gl.shaderSource(h, '#version 300 es\nprecision highp float;\n' + q); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) console.error('shader: ' + gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); const U = {}; for (let i = 0; i < gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i++) { const n = gl.getActiveUniform(p, i).name.replace(/\[0\]$/, ''); U[n] = gl.getUniformLocation(p, n); } return { p, U }; },
      texture(src, old) { const t = old || gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE); return t; } };
  };
  // the pointer over the whole window, eased, -0.5 to 0.5: for scenes that lean with the mouse. Call lean(dt) in draw
  L.lean = (sp = 3) => { const m = [0, 0], v = [0, 0]; addEventListener('pointermove', e => { m[0] = e.clientX / innerWidth - .5; m[1] = e.clientY / innerHeight - .5; }); return dt => { v[0] = E.toward(v[0], m[0], dt, sp); v[1] = E.toward(v[1], m[1], dt, sp); return v; }; };

  /* ---------- time: a clock that keeps going while you're on another slide. It only keeps time; draw its face yourself ---------- */
  // mins: the length of each part. Buttons #<id>-go and #<id>-rs start and reset it when the slide has them. k.s() = seconds left, k.txt() = "4:59", k.starts, k.jump(i)
  L.clock = (id, mins) => {
    const total = mins.reduce((a, b) => a + b, 0) * 60, k = { total, left: total, end: 0, run: false, starts: mins.map((_, i) => mins.slice(0, i).reduce((a, b) => a + b, 0) * 60) }, go = $('#' + id + '-go'), rs = $('#' + id + '-rs'), W = DECK.words || {}, lab = () => { if (go) go.textContent = k.run ? W.pause || 'Pause' : W.start || 'Start'; };
    k.s = () => { if (k.run) { k.left = Math.max(0, (k.end - Date.now()) / 1000); if (!k.left) { k.run = false; lab(); } } return k.left; };
    k.txt = () => { const s = Math.ceil(k.s() - .001); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); };
    k.play = () => { k.s(); if (k.run) k.run = false; else { if (!k.left) k.left = total; k.end = Date.now() + k.left * 1000; k.run = true; } lab(); };
    k.jump = i => { k.left = total - k.starts[i]; k.end = Date.now() + k.left * 1000; }; k.reset = () => { k.run = false; k.left = total; lab(); };
    if (go) go.addEventListener('click', k.play); if (rs) { rs.addEventListener('click', k.reset); rs.textContent = W.reset || 'Reset'; } lab(); L.next[id] = k.play; return k;
  };

  /* ---------- light and dark ---------- */
  const root = document.documentElement, SUN = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.6v2M12 19.4v2M2.6 12h2M19.4 12h2M5.4 5.4l1.4 1.4M17.2 17.2l1.4 1.4M5.4 18.6l1.4-1.4M17.2 6.8l1.4-1.4"/></svg>', MOON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M20 14.2A8.2 8.2 0 0 1 9.8 4a8.2 8.2 0 1 0 10.2 10.2Z"/></svg>';
  let NW = null;
  function setTheme(m) { root.dataset.theme = m; Object.assign(E.COL, BRANDS[m].col); BRAND.mode = m; E.DARK = m === 'dark'; $('#theme-btn').innerHTML = E.DARK ? SUN : MOON; try { localStorage.setItem('deck-theme', m); } catch (e) {} if (NW && !NW.closed) drawNotes(); }
  L.flip = () => {
    const m = E.DARK ? 'light' : 'dark'; if (!document.startViewTransition || matchMedia('(prefers-reduced-motion:reduce)').matches) return setTheme(m);
    const r = $('#theme-btn').getBoundingClientRect(), x = r.x + r.width / 2, y = r.y + r.height / 2, R = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
    const F = { circle: [`circle(0 at ${x}px ${y}px)`, `circle(${R}px at ${x}px ${y}px)`], wipe: ['inset(0 0 0 100%)', 'inset(0)'], lift: ['inset(100% 0 0 0)', 'inset(0)'], slant: ['polygon(100% 0,130% 0,130% 100%,130% 100%)', 'polygon(-30% 0,130% 0,130% 100%,0 100%)'], doors: ['inset(0 50% 0 50%)', 'inset(0)'] };
    document.startViewTransition(() => setTheme(m)).ready.then(() => root.animate({ clipPath: F[(DECK.design || {}).flip] || F.circle }, { duration: 650, easing: 'cubic-bezier(.6,0,.2,1)', pseudoElement: '::view-transition-new(root)' })).catch(() => {});
  };

  /* ---------- the presenter's notes, in their own window ---------- */
  function drawNotes() {
    if (!NW || NW.closed) return; const id = P.current(), n = NOTES[id] || {}, s = P.S[id] || {}, d = NW.document, W = DECK.words || {}, li = (a, t) => a && a.length ? `<h2>${t}</h2><ul>${a.map(x => `<li>${P.esc(x)}</li>`).join('')}</ul>` : '';
    d.title = 'Notes'; d.head.innerHTML = `<title>Notes</title><style>body{margin:0;padding:34px 38px;font:19px/1.55 ${E.FONT};background:${C.ground};color:${C.text}}h1{font:600 34px/1.15 ${E.HEAD};margin:4px 0 22px;letter-spacing:-.02em}h2{font:600 16px/1 ${E.FONT};color:${C.accentInk};margin:28px 0 10px}p{margin:0 0 12px}.say p{font-size:23px;line-height:1.5}li{margin:0 0 8px}small{color:${C.muted};font-size:16px}</style>`;
    d.body.innerHTML = `<small>${P.esc(n.time || '')}</small><h1>${P.esc(s.headline || '')}</h1><div class="say">${(n.say || []).map(x => `<p>${P.esc(x)}</p>`).join('')}</div>${li(n.do, W.do || 'Do')}${li(n.ask, W.ask || 'If they ask')}${n.next ? `<h2>${W.next || 'Next'}</h2><p>${P.esc(n.next)}</p>` : ''}`; NW.scrollTo(0, 0);
  }
  L.notes = () => { NW = window.open('', 'deck-notes', 'width=780,height=920'); if (!NW) return L.say('Your browser blocked the notes window. Allow pop-ups for this file.'); drawNotes(); NW.onkeydown = e => { if (/^(Arrow|Page|Home|End| |Enter)/.test(e.key)) { e.preventDefault(); key(e) || dispatchEvent(new KeyboardEvent('keydown', { key: e.key })); } }; };

  /* ---------- edit the words of this slide, then save a copy ---------- */
  let panel;
  function bind(id) { const sec = $('#' + id), s = P.S[id]; $$('[data-c]', sec).forEach(el => { const v = el.dataset.c.split('.').reduce((o, k) => o == null ? o : o[k], s); if (v == null) return; if (el.dataset.c === 'headline') P.kinetic(el, v, v.includes(s.hl) ? s.hl : ''); else el.textContent = v; }); }
  function fields(o, out) { for (const k in o) { if (k === 'id') continue; const v = o[k]; if (typeof v === 'string') out.push([o, k]); else if (v && typeof v === 'object') fields(v, out); } return out; }
  L.edit = () => { if (!panel) { panel = document.createElement('aside'); panel.id = 'edit'; document.body.appendChild(panel); } if (panel.classList.toggle('on')) fillEdit(); };
  function fillEdit() {
    const id = P.current(); panel.innerHTML = '<div class="eh"><b>Edit this slide</b><button class="btn sm" id="ed-save">Save a copy</button><button class="btn ghost sm" id="ed-x">Close</button></div>';
    fields(P.S[id], []).forEach(([o, k]) => { const a = document.createElement('textarea'); a.value = o[k]; a.rows = Math.min(6, Math.ceil(o[k].length / 38) || 1); a.addEventListener('input', () => { o[k] = a.value; bind(id); }); panel.appendChild(a); });
    $('#ed-x').onclick = L.edit; $('#ed-save').onclick = save;
  }
  L.source = () => {   // the page as it was before any script ran, with the edited words put in
    const all = [...document.scripts], i = all.findIndex(s => s.id === 'snap'), json = 'window.COPY = ' + JSON.stringify({ slides: COPY.slides }).replace(/<\//g, '<\\/') + ';';
    return '<!doctype html>\n' + SNAP.replace(/<\/body>\s*<\/html>\s*$/, '') + all.slice(i + 1).map(s => s.id === 'copy' ? `<script id="copy">${json}<\/script>` : `<script>${s.textContent}<\/script>`).join('\n') + '</body></html>';
  };
  function save() { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([L.source()], { type: 'text/html' })); a.download = DECK.title.replace(/[\\/:*?"<>|]/g, ' -') + ' - edited.html'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); }

  /* ---------- copy to the clipboard, small messages, keys ---------- */
  let say; L.say = m => { if (!say) { say = document.createElement('div'); say.id = 'say'; document.body.appendChild(say); } say.textContent = m; say.classList.add('on'); clearTimeout(say.t); say.t = setTimeout(() => say.classList.remove('on'), 1800); };
  // if the browser blocks the clipboard, the old way is used. Its text box is fixed in place, or the page would scroll to the next slide to show it.
  L.copy = (sel, txt) => { const b = $(sel); let was = '', tm = 0; L.copies.push(sel); b.addEventListener('click', () => { const s = txt(), ok = () => { if (!tm) was = b.textContent; clearTimeout(tm); b.textContent = (DECK.words || {}).copied || 'Copied'; tm = setTimeout(() => { b.textContent = was; tm = 0; }, 1400); }, old = () => { const a = document.createElement('textarea'); a.value = s; a.style.cssText = 'position:fixed;left:0;top:0;width:1px;height:1px;opacity:0'; document.body.appendChild(a); a.focus({ preventScroll: true }); a.select(); document.execCommand('copy'); a.remove(); ok(); }; navigator.clipboard ? navigator.clipboard.writeText(s).then(ok, old) : old(); }); };
  const typing = e => e.target && e.target.closest && e.target.closest('input:not([type=range]),textarea,[contenteditable]');
  function key(e) {
    if (e.key === 'Escape' && typing(e)) { e.target.blur(); return true; }   // Escape leaves a text box, so the arrows move the deck again
    if (e.metaKey || e.ctrlKey || e.altKey || typing(e)) return false; const k = e.key; if (e.repeat && /^(Enter|[a-z1-9])$/i.test(k)) { e.preventDefault(); return true; }   // a key held down counts once
    if (k === 'Enter') { e.preventDefault(); if (L.next[P.current()]) L.next[P.current()](); return true; }
    if (/^t$/i.test(k)) L.flip(); else if (/^s$/i.test(k)) L.notes(); else if (/^e$/i.test(k)) L.edit(); else if (/^[1-9]$/.test(k) && L.keys[P.current()]) L.keys[P.current()](+k); else return false; return true;
  }
  addEventListener('keydown', key);
  addEventListener('keydown', e => { if (e.target.closest && e.target.closest('[contenteditable]')) e.stopPropagation(); }, true);   // someone typing on a slide must not move the deck
  L.start = () => {
    $$('img[data-a]').forEach(im => { im.src = ASSETS[im.dataset.a]; }); setTheme(root.dataset.theme); $('#theme-btn').onclick = L.flip;
    $$('section.step').forEach(s => { const lg = $$('.logo-reveal', s); P.on(s.id, () => { root.dataset.here = s.id; lg.forEach(x => { x.classList.remove('show'); void x.offsetWidth; x.classList.add('show'); }); drawNotes(); if (panel && panel.classList.contains('on')) fillEdit(); }); });
  };
})();
