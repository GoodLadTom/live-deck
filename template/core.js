// live-deck core: the presentation machinery, shared by every deck.
// Copy binding (data-c), the word-by-word headline with its accent phrase, reveal order (data-r), canvas stages that draw
// only while on screen, the page ground (the brand's pattern) with click ripples, grouped progress, keyboard and full screen, the control
// helpers, and one animation loop. Slide demos use window.P (below) and never re-implement any of this.
(() => {
  'use strict';
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const DECK = window.DECK || { groups: [] }, OPENED_AT = location.hash;   // read now: the first slide writes its own name there as soon as it shows

  /* ================= copy ================= */
  const S = {}; ((window.COPY && window.COPY.slides) || []).forEach(s => { S[s.id] = s; });
  const missing = [];
  const get = (id, path) => path.split('.').reduce((o, k) => (o == null ? undefined : o[k]), S[id]);
  // X(id, key): a slide's extra string (button words, readout templates); logs it as missing when absent
  const X = (id, key, fallback = '') => { const v = get(id, 'extra.' + key); if (v == null) { missing.push(`${id}:extra.${key}`); return fallback; } return v; };
  const tpl = (s, o) => String(s || '').replace(/\{(\w+)\}/g, (m, k) => (o[k] != null ? o[k] : m));
  function kinetic(el, text, hl) {   // the headline lands word by word; the key phrase takes the accent
    const words = s => s.split(/(\s+)/).filter(x => x.length);
    let i = 0, html = '';
    const wspan = w => /^\s+$/.test(w) ? ' ' : `<span class="w" style="--i:${i++}">${esc(w)}</span>`;
    const at = hl ? text.indexOf(hl) : -1;
    if (at < 0) { html = words(text).map(wspan).join(''); }
    else {
      html += words(text.slice(0, at)).map(wspan).join('');
      // punctuation straight after the accent phrase (". , ! ?") stays on its line: never a lone full stop
      // (the phrase's last word and the punctuation share a no-wrap box; the rest of the phrase can still wrap)
      const rest = text.slice(at + hl.length), stick = (rest.match(/^[^\s]+/) || [''])[0];
      const hw = words(hl), i0 = i;
      if (stick && hw.length) {
        const last = hw.pop();
        if (hw.length) html += `<span class="hl" style="--i:${i0}">` + hw.map(wspan).join('') + '</span>';
        html += `<span style="white-space:nowrap"><span class="hl" style="--i:${i0}">${wspan(last)}</span>${wspan(stick)}</span>`;
      } else html += `<span class="hl" style="--i:${i0}">` + hw.map(wspan).join('') + '</span>';
      html += words(rest.slice(stick.length)).map(wspan).join('');
    }
    el.innerHTML = html;
  }
  $$('section.step').forEach(sec => {
    $$('[data-c]', sec).forEach(el => {
      const v = get(sec.id, el.dataset.c);
      if (v == null) { missing.push(`${sec.id}:${el.dataset.c}`); return; }
      if (el.dataset.c === 'headline') kinetic(el, v, S[sec.id].hl); else if (el.hasAttribute('data-html')) el.innerHTML = v; else el.textContent = v;
    });
    $$('[data-r]', sec).forEach((el, k) => el.style.setProperty('--d', k));
  });

  /* ================= stages: each canvas draws only while on screen ================= */
  const stages = [];
  function sizeStage(st) {
    const r = st.canvas.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1);
    const w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (st.canvas.width !== w) st.canvas.width = w;
    if (st.canvas.height !== h) st.canvas.height = h;
    if (st.dynamic) { st.W = r.width || 1; st.H = r.height || 1; }
    st.scale = w / st.W; st.c.k = st.scale; st.c.u = st.u || Math.min(st.W, st.H) / 1080;
    if (st.onSize) st.onSize(st);
  }
  function paint(st) { const c = st.c; c.setTransform(st.scale, 0, 0, st.scale, 0, 0); c.globalAlpha = 1; c.u = st.u || Math.min(st.W, st.H) / 1080; st.draw(c, st.t, st); }
  // makeStage(canvas, { W, H, draw(c, t, st), onShow(st), dynamic, onSize, u, playing, speed })
  //   W x H is the drawing space (the canvas keeps that aspect via CSS); dynamic: true uses the canvas's CSS size.
  //   st.t runs while visible and playing; set st.t = 0 to replay. onShow fires each time it scrolls into view.
  function makeStage(canvas, o) {
    if (!canvas) return null;
    const st = Object.assign({ canvas, c: canvas.getContext('2d'), t: 0, dt: 0, speed: 1, playing: true, visible: false, W: 100, H: 100, scale: 1 }, o);
    sizeStage(st);
    new ResizeObserver(() => { sizeStage(st); if (st.visible) paint(st); }).observe(canvas);
    new IntersectionObserver(es => { for (const e of es) { const was = st.visible; st.visible = e.isIntersecting; if (st.visible && !was && st.onShow) st.onShow(st); } }).observe(canvas);
    stages.push(st); return st;
  }
  // pointer position in a stage's drawing units
  function stagePoint(st, e) { const r = st.canvas.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * st.W, (e.clientY - r.top) / r.height * st.H]; }
  const fontsReady = Promise.all((window.E && E.FONTS || []).map(f => document.fonts.load(f))).catch(() => {}).then(() => document.fonts.ready);

  /* ================= the page ground: the pattern, or the deck's own L.ground ================= */
  const bg = $('#bg'), bgc = bg.getContext('2d'), ripples = [];
  let BW = 0, BH = 0, BD = 1;
  function bgSize() { BD = Math.min(1.5, window.devicePixelRatio || 1); BW = innerWidth; BH = innerHeight; bg.width = Math.round(BW * BD); bg.height = Math.round(BH * BD); }
  addEventListener('resize', bgSize); bgSize();
  addEventListener('pointerdown', e => { if (e.target.closest('button, input, canvas:not(#bg), a, .phase, .rc, label')) return; ripples.push([e.clientX, e.clientY, performance.now() / 1000]); if (ripples.length > 4) ripples.shift(); });
  function drawBg(T) { bgc.setTransform(BD, 0, 0, BD, 0, 0); const u = Math.max(0.75, Math.min(BW, BH) / 1080); if (window.L && L.ground) { bgc.fillStyle = E.COL.ground; bgc.fillRect(0, 0, BW, BH); bgc.save(); L.ground(bgc, T, BW, BH, u, ripples); bgc.restore(); } else E.bg.page(bgc, T, BW, BH, u, 1, { ripples }); }

  /* ================= navigation ================= */
  const GROUPS = DECK.groups || [];
  const sections = $$('section.step'), N = sections.length, hooks = {}, leaves = {};
  const bottom = $('#bottom');
  GROUPS.forEach(([g, name]) => {
    const list = sections.filter(s => s.dataset.group === g); if (!list.length) return;
    const d = document.createElement('div'); d.className = 'grp'; d.dataset.g = g; d.style.setProperty('--n', list.length);
    d.innerHTML = `<span>${esc(name)}</span><div class="segs">${list.map(s => `<button class="seg-b" data-go="${sections.indexOf(s)}" aria-label="${esc((S[s.id] && S[s.id].label) || s.id)}"></button>`).join('')}</div>`;
    bottom.appendChild(d);
  });
  let cur = -1;
  function go(i) { sections[Math.max(0, Math.min(N - 1, i))].scrollIntoView({ behavior: 'smooth', block: 'start' }); }
  function goId(id) { const i = sections.findIndex(s => s.id === id); if (i >= 0) go(i); }
  function setActive(i) {
    if (i === cur) return; const prev = cur; cur = i;
    const s = sections[i], g = s.dataset.group;
    $$('.seg-b').forEach(b => { const k = +b.dataset.go; b.classList.toggle('on', k === i); b.classList.toggle('past', k < i); });
    $$('.grp').forEach(d => d.classList.toggle('on', d.dataset.g === g));
    $('#count').innerHTML = `<b>${String(i + 1).padStart(2, '0')}</b> / ${String(N).padStart(2, '0')}`;
    const gname = (GROUPS.find(x => x[0] === g) || [, ''])[1], label = (S[s.id] && S[s.id].label) || '', dup = label.toLowerCase().includes(gname.toLowerCase());
    $('#where-grp').textContent = dup ? '' : gname; $('.where i').style.display = dup || !gname ? 'none' : '';
    $('#where-step').textContent = label;
    history.replaceState(null, '', '#' + s.id);
    if (prev >= 0 && leaves[sections[prev].id]) leaves[sections[prev].id]();
    if (hooks[s.id]) hooks[s.id]();
  }
  const secIO = new IntersectionObserver(es => {
    for (const e of es) {
      if (e.intersectionRatio >= 0.55) { e.target.classList.add('in'); setActive(sections.indexOf(e.target)); }
      else if (!e.isIntersecting) e.target.classList.remove('in');
    }
  }, { threshold: [0, 0.55] });
  sections.forEach(s => secIO.observe(s));
  document.addEventListener('click', e => { const a = e.target.closest('[data-go]'); if (!a) return; e.preventDefault(); const v = a.dataset.go; if (/^\d+$/.test(v)) go(+v); else goId(v); });
  const fullscreen = () => { if (!document.fullscreenElement) document.documentElement.requestFullscreen?.(); else document.exitFullscreen?.(); };
  $('#fs-btn').addEventListener('click', fullscreen);
  addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target.closest && e.target.closest('input, textarea, select')) return;
    const k = e.key;
    if (k === 'ArrowDown' || k === 'PageDown' || k === ' ' || k === 'ArrowRight') { e.preventDefault(); go(cur + 1); }
    else if (k === 'ArrowUp' || k === 'PageUp' || k === 'ArrowLeft') { e.preventDefault(); go(cur - 1); }
    else if (k === 'Home') { e.preventDefault(); go(0); }
    else if (k === 'End') { e.preventDefault(); go(N - 1); }
    else if (k === 'f' || k === 'F') fullscreen();
  });
  // after a click, hand the keyboard back to the page so Space moves on instead of pressing the button again
  // (only buttons and sliders: a text box must keep focus so it can be typed in)
  document.addEventListener('pointerup', e => { const b = e.target.closest && e.target.closest('button, input[type=range], input[type=checkbox]'); if (b) setTimeout(() => b.blur(), 0); });

  /* ================= control helpers ================= */
  // seg(el, fn): a segmented control; the clicked button gets .on; fn(value, button)
  function seg(el, fn) { if (!el) return; el.addEventListener('click', e => { const b = e.target.closest('button'); if (!b || !el.contains(b)) return; $$('button', el).forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-pressed', x === b); }); fn(b.dataset.v, b); }); }
  // tabs(el, fn): underline tabs (.tab); the clicked tab gets .on
  function tabs(el, fn) { if (!el) return; el.addEventListener('click', e => { const b = e.target.closest('.tab'); if (!b) return; $$('.tab', el).forEach(x => { x.classList.toggle('on', x === b); x.setAttribute('aria-selected', x === b); }); fn(b.dataset.v, b); }); }
  // slider(input, fn, fmt, out): a range input with a filled track; fn(number) on input; out (an <output>) shows fmt(v)
  function slider(input, fn, fmt, out) {
    if (!input) return;
    const upd = () => { const v = +input.value, p = (v - +input.min) / (+input.max - +input.min) * 100; input.style.setProperty('--p', p + '%'); if (out && fmt) out.textContent = fmt(v); fn && fn(v); };
    input.addEventListener('input', upd); upd(); return upd;
  }
  // toggle(btn, fn): a pressable on/off button (.on); fn(isOn)
  function toggle(btn, fn) { if (!btn) return; btn.addEventListener('click', () => { const on = !btn.classList.contains('on'); btn.classList.toggle('on', on); btn.setAttribute('aria-pressed', on); fn(on); }); }
  // count(el, value, fmt): eases a number shown in an element to a new value
  const counters = new Map();
  function count(el, value, fmt = v => Math.round(v).toLocaleString((window.BRAND && BRAND.locale) || 'en-GB'), dur = 0.6) { if (!el) return; const c = counters.get(el) || { v: value, from: value, to: value, t0: 0, fmt }; c.from = c.v; c.to = value; c.t0 = performance.now() / 1000; c.dur = dur; c.fmt = fmt; counters.set(el, c); }
  function tickCounters(T) { for (const [el, c] of counters) { const k = E.outExpo(E.clamp((T - c.t0) / (c.dur || 0.6))); c.v = E.lerp(c.from, c.to, k); el.textContent = c.fmt(c.v); } }

  /* ================= start ================= */
  let last = performance.now();
  function loop(now) {
    const dt = Math.min(0.1, (now - last) / 1000); last = now;
    for (const st of stages) if (st.visible) { if (st.playing) st.t += dt * st.speed; st.dt = dt; paint(st); }
    tickCounters(now / 1000);
    drawBg(now / 1000);
    requestAnimationFrame(loop);
  }
  function start() {
    fontsReady.then(() => { requestAnimationFrame(loop); });
    const startAt = sections.findIndex(s => '#' + s.id === OPENED_AT);
    if (startAt > 0) sections[startAt].scrollIntoView({ behavior: 'instant', block: 'start' });
    window.__missing = missing;
    if (missing.length) console.warn('COPY MISSING: ' + missing.join(', '));
  }

  // what slide demos get: P.on(id, fn) runs fn each time slide id becomes current; P.off(id, fn) when it is left
  window.P = {
    $, $$, esc, S, X, tpl, kinetic, makeStage, stagePoint, sizeStage, seg, tabs, slider, toggle, count, go, goId, fontsReady,
    on: (id, fn) => { const p = hooks[id]; hooks[id] = p ? () => { p(); fn(); } : fn; },
    off: (id, fn) => { const p = leaves[id]; leaves[id] = p ? () => { p(); fn(); } : fn; },
    current: () => sections[cur] && sections[cur].id,
    start,
  };
})();
