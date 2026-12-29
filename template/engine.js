// live-deck engine (E): curves, text, cards, charts and grounds, in the brand's colours. No pictures live here.
// language (house curves, cursor, ripple, cards, smooth chart lines), with the brand poured in: every colour comes from window.BRAND.col, which build.py derives from the brand's
// brand.json, so the same demo draws correctly on a light or a dark brand.
// Sizes: c.u = 1 at 1080 px on the short side of the stage. c.k = device pixels per drawing unit (shadows need it).
(function () {
  'use strict';
  const E = window.E = {};
  const B = window.BRAND || { col: {}, font: {}, mode: 'dark' };
  E.BRAND = B;
  E.mulberry32 = function (a) { return function () { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; };
  const clamp = E.clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const lerp = E.lerp = (a, b, k) => a + (b - a) * k;
  const prog = E.prog = (t, a, b) => clamp((t - a) / (b - a));
  E.smooth = (a, b, x) => { const k = clamp((x - a) / (b - a)); return k * k * (3 - 2 * k); };
  E.bezier = function (x1, y1, x2, y2) {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const sx = u => ((ax * u + bx) * u + cx) * u, sy = u => ((ay * u + by) * u + cy) * u, dx = u => (3 * ax * u + 2 * bx) * u + cx;
    return x => { if (x <= 0) return 0; if (x >= 1) return 1; let u = x; for (let i = 0; i < 8; i++) { const e = sx(u) - x; if (Math.abs(e) < 1e-6) break; u -= e / (dx(u) || 1e-6); } return sy(clamp(u)); };
  };
  // the house curves: outExpo lands things, inExpo sends them away, inOut moves between states, soft for drifts
  const outExpo = E.outExpo = E.bezier(0.16, 1, 0.3, 1);
  E.inExpo = E.bezier(0.7, 0, 0.84, 0); E.inOut = E.bezier(0.7, 0, 0.2, 1); E.soft = E.bezier(0.45, 0, 0.25, 1); E.drawOn = E.bezier(0.45, 0, 0.2, 1);
  E.rise = (t, a, d = 0.6) => outExpo(prog(t, a, a + d));
  E.spring = (k, freq = 2.2, damp = 6.5) => { if (k <= 0) return 0; if (k >= 1) return 1; return 1 - Math.exp(-damp * k) * Math.cos(freq * 2 * Math.PI * k) * (1 - k * 0.02); };
  // ease a value towards a target each frame (frame-rate independent): v = E.toward(v, target, dt, speed)
  E.toward = (v, target, dt, speed = 8) => v + (target - v) * (1 - Math.exp(-speed * dt));
  const hexRGB = E.hexRGB = h => { const n = parseInt(h.slice(1), 16); return [n >> 16, n >> 8 & 255, n & 255]; };
  const rgba = E.rgba = (hex, a) => { const [r, g, b] = hexRGB(hex); return `rgba(${r},${g},${b},${a})`; };
  E.mixHex = (a, b, k) => { const A = hexRGB(a), Bc = hexRGB(b); return `rgb(${Math.round(lerp(A[0], Bc[0], k))},${Math.round(lerp(A[1], Bc[1], k))},${Math.round(lerp(A[2], Bc[2], k))})`; };
  E.mixRect = (a, b, k) => ({ x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), w: lerp(a.w, b.w, k), h: lerp(a.h, b.h, k), r: lerp(a.r || 0, b.r || 0, k) });
  // colour with alpha from a hex or an rgb() string
  E.colA = (col, a) => col[0] === '#' ? rgba(col, a) : col.replace(/^rgba?\(([^,]+),([^,]+),([^,)]+)(,[^)]*)?\)$/, `rgba($1,$2,$3,${a})`);
  const rr = E.rr = (c, x, y, w, h, r) => { w = Math.max(0, w); h = Math.max(0, h); r = Math.max(0, Math.min(r || 0, w / 2, h / 2)); c.beginPath(); c.moveTo(x + r, y); c.arcTo(x + w, y, x + w, y + h, r); c.arcTo(x + w, y + h, x, y + h, r); c.arcTo(x, y + h, x, y, r); c.arcTo(x, y, x + w, y, r); c.closePath(); };

  // ======================= the brand =======================
  // E.COL: ground (page), s1 s2 s3 (surfaces, from the ground towards the text), line line2 line3 (hairlines),
  // text, hi (headlines), muted, dim, accent (fills), accentInk (accent you can read as text on the ground),
  // accentSoft, accentPale, accent2, bad, good, onAccent (text on an accent fill), onHi, white, ink.
  const COL = E.COL = Object.assign({
    ground: '#0B0C0E', s1: '#141518', s2: '#1A1C20', s3: '#22252A', line: 'rgba(255,255,255,0.08)', line2: 'rgba(255,255,255,0.15)', line3: 'rgba(255,255,255,0.28)',
    text: '#EBEBEB', hi: '#F7F7F5', muted: '#A3A3A3', dim: '#74767C', accent: '#BFBFBF', accentInk: '#D0D0D0', accentSoft: '#CCCCCC', accentPale: '#E6E6E6',
    accent2: '#8C8C8C', bad: '#E5484D', good: '#8C8C8C', onAccent: '#0A0A0A', onHi: '#0A0A0A', white: '#FFFFFF', ink: '#0A0A0A',
  }, B.col || {});
  E.DARK = B.mode !== 'light';
  // corner radius for drawn cards and pills, from the brand's corner style (pill, soft or square)
  E.R = Object.assign({ card: 18, pill: 999, small: 10 }, B.radius || {});
  const F = B.font || {};
  const FONT = E.FONT = F.body || 'Inter, system-ui, sans-serif';
  const HEAD = E.HEAD = E.TIGHT = F.head || FONT;
  const LABEL = E.LABEL = F.label || FONT;
  const HEADW = E.HEADW = F.headWeight || 600;
  E.LABEL_UPPER = F.labelUpper !== false; E.LABEL_TRACK = F.labelTrack ?? 0.16;
  E.FONTS = F.load || [];
  const K = c => c.k || 1, U = c => c.u || 1;

  // ======================= numbers =======================
  const LOC = B.locale || 'en-GB', CUR = B.currency || 'GBP';
  E.num = (n, dp = 0) => Number(n).toLocaleString(LOC, { minimumFractionDigits: dp, maximumFractionDigits: dp });
  E.money = (n, dp = 0) => new Intl.NumberFormat(LOC, { style: 'currency', currency: CUR, minimumFractionDigits: dp, maximumFractionDigits: dp }).format(n);
  E.money0 = n => E.money(Math.round(n));
  const SYM = (() => { try { return new Intl.NumberFormat(LOC, { style: 'currency', currency: CUR }).formatToParts(0).find(p => p.type === 'currency').value; } catch (e) { return ''; } })();
  E.short = n => { const a = Math.abs(n), s = n < 0 ? '-' : ''; if (a >= 1e6) return s + SYM + (a / 1e6).toFixed(a >= 1e7 ? 1 : 2).replace(/\.?0+$/, '') + 'm'; if (a >= 1e3) return s + SYM + Math.round(a / 1e3) + 'k'; return s + SYM + Math.round(a); };
  E.pct = (x, dp = 1) => (x * 100).toFixed(dp) + '%';

  // ======================= type =======================
  E.text = function (c, s, x, y, size, col, a = 1, weight = 500, align = 'left', base = 'middle', font = FONT, spacing = 0) {
    if (a <= 0.003) return; c.save(); c.globalAlpha *= a; c.font = `${weight} ${size}px ${font}`; c.fillStyle = col; c.textAlign = align; c.textBaseline = base;
    if ('letterSpacing' in c) c.letterSpacing = spacing + 'px'; c.fillText(s, x, y); c.restore();
  };
  // the brand's label style (tracked capitals unless the brand says otherwise)
  E.label = (c, s, x, y, size, col = COL.dim, a = 1, align = 'left', spacing = E.LABEL_TRACK) => { size = Math.max(size, 10.5); E.text(c, E.LABEL_UPPER ? String(s).toUpperCase() : s, x, y, size, col, a, 500, align, 'middle', LABEL, size * spacing); };
  E.head = (c, s, x, y, size, col = COL.hi, a = 1, align = 'left', weight = HEADW) => E.text(c, s, x, y, size, col, a, weight, align, 'middle', HEAD, -size * 0.03);
  E.tw = function (c, s, size, weight = 500, font = FONT, spacing = 0) { c.save(); c.font = `${weight} ${size}px ${font}`; if ('letterSpacing' in c) c.letterSpacing = spacing + 'px'; const w = c.measureText(s).width; c.restore(); return w; };
  // wrap words into lines no wider than maxW; returns the lines
  E.wrap = function (c, s, size, maxW, weight = 400, font = FONT) {
    const out = []; let line = '';
    for (const w of String(s).split(/\s+/)) { const t = line ? line + ' ' + w : w; if (line && E.tw(c, t, size, weight, font) > maxW) { out.push(line); line = w; } else line = t; }
    if (line) out.push(line); return out;
  };
  E.para = function (c, s, x, y, size, maxW, col, a = 1, weight = 400, lead = 1.45, font = FONT, align = 'left') {
    const lines = E.wrap(c, s, size, maxW, weight, font); lines.forEach((l, i) => E.text(c, l, x, y + i * size * lead, size, col, a, weight, align, 'top', font)); return lines.length * size * lead;
  };
  // shrink a size until the words fit maxW (for figures that grow as a slider moves)
  E.fit = (c, s, size, maxW, weight = 600, font = HEAD) => { let z = size; while (z > 8 && E.tw(c, s, z, weight, font) > maxW) z *= 0.94; return z; };

  // ======================= surfaces =======================
  // a card: one soft shadow (deeper on dark brands) and a hairline edge. R: {x, y, w, h, r}; r defaults to the brand's
  E.card = function (c, R, a = 1, fill = COL.s1, lift = 0, edge = COL.line) {
    if (a <= 0.003 || R.w < 1 || R.h < 1) return; const k = K(c) * U(c), s = 1 + 0.025 * lift, cx = R.x + R.w / 2, cy = R.y + R.h / 2, r = R.r ?? E.R.card;
    c.save(); c.globalAlpha *= a; if (lift) { c.translate(cx, cy); c.scale(s, s); c.translate(-cx, -cy); }
    c.save(); c.shadowColor = E.DARK ? `rgba(0,0,0,${0.45 + 0.2 * lift})` : `rgba(20,22,32,${0.07 + 0.08 * lift})`; c.shadowBlur = (E.DARK ? 40 + 40 * lift : 26 + 26 * lift) * k; c.shadowOffsetY = (E.DARK ? 18 + 20 * lift : 10 + 12 * lift) * k;
    rr(c, R.x, R.y, R.w, R.h, r); c.fillStyle = fill; c.fill(); c.restore();
    rr(c, R.x + 0.5, R.y + 0.5, R.w - 1, R.h - 1, r); c.strokeStyle = edge; c.lineWidth = 1; c.stroke();
    c.restore();
  };
  // a dashed waiting slot: what's coming, staged so the frame never has dead space
  E.slot = function (c, R, a = 1, col = COL.line3) { if (a <= 0.003) return; c.save(); c.globalAlpha *= a; c.setLineDash([6 * U(c) * 1.6, 6 * U(c) * 1.6]); c.lineWidth = 1.4 * Math.max(1, U(c)); c.strokeStyle = col; rr(c, R.x, R.y, R.w, R.h, R.r ?? E.R.card); c.stroke(); c.restore(); };
  // a tag sized from its words, with the brand's corners. o: { fill, stroke, color, size, weight, font, dot, align: 'center', a, shadow, w }
  E.pill = function (c, x, y, h, label, o = {}) {
    const size = o.size || h * 0.42, w = (o.w || E.tw(c, label, size, o.weight || 500, o.font || FONT) + h * 0.9 + (o.dot ? h * 0.45 : 0));
    const X = o.align === 'center' ? x - w / 2 : x, a = o.a ?? 1, r = Math.min(h / 2, E.R.pill);
    if (a <= 0.003) return w;
    c.save(); c.globalAlpha *= a;
    if (o.shadow) { c.save(); c.shadowColor = E.DARK ? 'rgba(0,0,0,0.4)' : 'rgba(20,22,32,0.12)'; c.shadowBlur = 18 * K(c) * U(c); c.shadowOffsetY = 6 * K(c) * U(c); rr(c, X, y, w, h, r); c.fillStyle = o.fill || COL.s2; c.fill(); c.restore(); }
    else { rr(c, X, y, w, h, r); c.fillStyle = o.fill || COL.s2; c.fill(); }
    if (o.stroke !== false) { rr(c, X + 0.5, y + 0.5, w - 1, h - 1, r); c.strokeStyle = o.stroke || COL.line2; c.lineWidth = 1; c.stroke(); }
    let tx = X + h * 0.45;
    if (o.dot) { c.beginPath(); c.arc(tx + h * 0.1, y + h / 2, h * 0.11, 0, 6.283); c.fillStyle = o.dot; c.fill(); tx += h * 0.45; }
    E.text(c, label, tx, y + h / 2 + 0.5, size, o.color || COL.text, 1, o.weight || 500, 'left', 'middle', o.font || FONT);
    c.restore(); return w;
  };

  // ======================= pointer and feedback =======================
  E.cursor = function (c, x, y, pressK = 0, scale = 1.35, a = 1) {
    if (a <= 0.003) return; const s = 1 - 0.18 * Math.sin(clamp(pressK) * Math.PI);
    c.save(); c.globalAlpha *= a; c.translate(x, y); c.scale(scale * s, scale * s);
    c.shadowColor = 'rgba(0,0,0,0.35)'; c.shadowBlur = 10 * K(c) * scale; c.shadowOffsetY = 3 * K(c) * scale;
    c.beginPath(); c.moveTo(0, 0); c.lineTo(0, 30); c.lineTo(7.5, 23); c.lineTo(12.5, 34); c.lineTo(17, 32); c.lineTo(12, 21.5); c.lineTo(22, 21.5); c.closePath();
    c.fillStyle = '#111'; c.fill(); c.shadowColor = 'transparent'; c.strokeStyle = '#fff'; c.lineWidth = 2; c.stroke(); c.restore();
  };
  // click impact: a colour tint and two rings
  E.ripple = function (c, x, y, k, col, maxR, W, H, a = 1) {
    if (k <= 0 || k >= 1) return; const e = outExpo(k);
    c.save();
    const g = c.createRadialGradient(x, y, 0, x, y, lerp(60, maxR, e)); g.addColorStop(0, E.colA(col, 0.2 * a * Math.pow(1 - k, 1.4))); g.addColorStop(1, E.colA(col, 0)); c.fillStyle = g; c.fillRect(0, 0, W, H);
    for (const [d, s] of [[0, 1], [0.1, 0.62]]) { const kk = clamp((k - d) / (1 - d)); if (kk <= 0) continue; c.beginPath(); c.arc(x, y, lerp(10, maxR * 0.5 * s, outExpo(kk)), 0, 6.283); c.strokeStyle = E.colA(col, 0.5 * a * (1 - kk)); c.lineWidth = 1.5; c.stroke(); }
    c.restore();
  };
  E.burst = function (c, t, t0, x, y, cols, n = 26, speed = 380, life = 0.8, seed = 1) {
    const dt = t - t0; if (dt <= 0 || dt > life) return; const r = E.mulberry32(seed); c.save();
    for (let i = 0; i < n; i++) { const ang = r() * 6.283, sp = speed * (0.3 + r() * 0.7), d = sp * outExpo(dt / life) * 0.55, sz = (2.5 + r() * 3) * U(c) * 1.6; c.globalAlpha = (1 - dt / life) * (0.45 + r() * 0.5); c.fillStyle = cols[Math.floor(r() * cols.length)]; c.beginPath(); c.arc(x + Math.cos(ang) * d, y + Math.sin(ang) * d, sz / 2, 0, 6.283); c.fill(); }
    c.restore();
  };
  E.tick = function (c, cx, cy, s, col, a = 1, lw = 3) {
    if (a <= 0.003) return; c.save(); c.globalAlpha *= a; c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round';
    c.beginPath(); c.moveTo(cx - s * 0.45, cy + s * 0.02); c.lineTo(cx - s * 0.12, cy + s * 0.34); c.lineTo(cx + s * 0.48, cy - s * 0.36); c.stroke(); c.restore();
  };
  E.tickBadge = function (c, cx, cy, r, a = 1, col = COL.accent, ink = COL.onAccent) { if (a <= 0.003) return; c.save(); c.globalAlpha *= a; c.beginPath(); c.arc(cx, cy, r, 0, 6.283); c.fillStyle = col; c.fill(); c.restore(); E.tick(c, cx, cy, r * 1.05, ink, a, Math.max(1.5, r * 0.22)); };
  E.cross = function (c, cx, cy, s, col, a = 1, lw = 3) { if (a <= 0.003) return; c.save(); c.globalAlpha *= a; c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.beginPath(); c.moveTo(cx - s / 2, cy - s / 2); c.lineTo(cx + s / 2, cy + s / 2); c.moveTo(cx + s / 2, cy - s / 2); c.lineTo(cx - s / 2, cy + s / 2); c.stroke(); c.restore(); };
  // a focus ring: a rounded outline that glides between targets (pass the eased rect)
  E.ring = function (c, R, col = COL.accent, a = 1, lw = 2.5, pad = 6) { if (a <= 0.003) return; c.save(); c.globalAlpha *= a; rr(c, R.x - pad, R.y - pad, R.w + pad * 2, R.h + pad * 2, (R.r ?? E.R.small) + pad); c.strokeStyle = col; c.lineWidth = lw; c.stroke(); c.restore(); };

  // ======================= charts =======================
  // smooth chart lines: a monotone cubic as Bezier segments, never a polyline
  E.monoTangents = function (P) {
    const n = P.length, m = [], tg = new Array(n);
    for (let i = 0; i < n - 1; i++) m[i] = (P[i + 1][1] - P[i][1]) / (P[i + 1][0] - P[i][0]);
    tg[0] = m[0]; tg[n - 1] = m[n - 2];
    for (let i = 1; i < n - 1; i++) tg[i] = m[i - 1] * m[i] <= 0 ? 0 : (m[i - 1] + m[i]) / 2;
    for (let i = 0; i < n - 1; i++) { if (m[i] === 0) { tg[i] = tg[i + 1] = 0; continue; } const a = tg[i] / m[i], b = tg[i + 1] / m[i], s = a * a + b * b; if (s > 9) { const k = 3 / Math.sqrt(s); tg[i] = k * a * m[i]; tg[i + 1] = k * b * m[i]; } }
    return tg;
  };
  E.monoPath = function (c, P, T, move = true) { if (move) c.moveTo(P[0][0], P[0][1]); else c.lineTo(P[0][0], P[0][1]); for (let i = 0; i < P.length - 1; i++) { const dx = (P[i + 1][0] - P[i][0]) / 3; c.bezierCurveTo(P[i][0] + dx, P[i][1] + T[i] * dx, P[i + 1][0] - dx, P[i + 1][1] - T[i + 1] * dx, P[i + 1][0], P[i + 1][1]); } };
  E.monoY = function (P, T, x) { let i = 0; while (i < P.length - 2 && x > P[i + 1][0]) i++; const h = P[i + 1][0] - P[i][0], s = clamp((x - P[i][0]) / h), s2 = s * s, s3 = s2 * s; return (2 * s3 - 3 * s2 + 1) * P[i][1] + (s3 - 2 * s2 + s) * h * T[i] + (-2 * s3 + 3 * s2) * P[i + 1][1] + (s3 - s2) * h * T[i + 1]; };
  // a chart line drawn on up to x = upto, with a dot riding the leading edge
  E.chartLine = function (c, P, upto, col, lw = 3, dotR = 5) {
    if (P.length < 2) return; const T = E.monoTangents(P); c.save(); c.beginPath(); c.rect(P[0][0] - 10, -1e4, upto - P[0][0] + 10, 2e4); c.clip();
    c.beginPath(); E.monoPath(c, P, T); c.strokeStyle = col; c.lineWidth = lw; c.lineCap = 'round'; c.lineJoin = 'round'; c.stroke(); c.restore();
    if (dotR && upto > P[0][0] && upto < P[P.length - 1][0] + 1) { const x = Math.min(upto, P[P.length - 1][0]), y = E.monoY(P, T, x); c.beginPath(); c.arc(x, y, dotR, 0, 6.283); c.fillStyle = col; c.fill(); c.beginPath(); c.arc(x, y, dotR * 2.2, 0, 6.283); c.fillStyle = E.colA(col, 0.16); c.fill(); }
  };
  // the area under a smooth line, down to y0, filled with a vertical fade
  E.chartArea = function (c, P, upto, y0, col, a0 = 0.32, a1 = 0.02) {
    if (P.length < 2) return; const T = E.monoTangents(P); let top = Infinity; for (const p of P) top = Math.min(top, p[1]);
    c.save(); c.beginPath(); c.rect(P[0][0], -1e4, upto - P[0][0], 2e4); c.clip();
    c.beginPath(); E.monoPath(c, P, T); c.lineTo(P[P.length - 1][0], y0); c.lineTo(P[0][0], y0); c.closePath();
    const g = c.createLinearGradient(0, top, 0, y0); g.addColorStop(0, E.colA(col, a0)); g.addColorStop(1, E.colA(col, a1)); c.fillStyle = g; c.fill(); c.restore();
  };
  // a soft gridline set: n lines between y0 and y1 with labels from fmt(value)
  E.grid = function (c, x0, x1, y0, y1, vmin, vmax, n, fmt, o = {}) {
    for (let i = 0; i <= n; i++) {
      const v = vmin + (vmax - vmin) * i / n, y = lerp(y0, y1, i / n);
      c.fillStyle = o.line || COL.line; c.fillRect(x0, Math.round(y), x1 - x0, 1);
      if (fmt) E.text(c, fmt(v), x0 - 10, y, o.size || 12, o.col || COL.dim, 1, 500, 'right', 'middle', o.font || FONT);
    }
  };

  // ======================= grounds =======================
  // E.bg.page is the page behind every slide, in the brand's pattern (B.ground: dots, lattice, lines or plain).
  // All patterns move slowly, warm towards the accent where they swell, and ripple where you click.
  // o: { ripples: [[x, y, t0]], pattern, glow: [cx, cy] (0-1), strength }
  
  function rippleBump(x, y, u, t, rip) { let b = 0; for (const [rx, ry, t0] of rip) { const age = t - t0; if (age < 0 || age > 1.6) continue; const dd = (Math.hypot(x - rx, y - ry) - age * 900 * u) / u; b += Math.exp(-(dd * dd) / 3600) * (1 - age / 1.6) * 1.6; } return b; }
  E.bg = {
    page(c, t, W, H, u, a = 1, o = {}) {
      const pat = o.pattern || B.ground || 'dots', str = o.strength ?? 1, rip = o.ripples || [];
      c.save(); c.globalAlpha = a; c.fillStyle = COL.ground; c.fillRect(0, 0, W, H);
      const gx = W * ((o.glow && o.glow[0]) ?? 0.78), gy = H * ((o.glow && o.glow[1]) ?? 0.18), g = c.createRadialGradient(gx, gy, 0, gx, gy, Math.max(W, H) * 0.7);
      g.addColorStop(0, E.colA(COL.accent, (E.DARK ? 0.05 : 0.04) * str)); g.addColorStop(1, E.colA(COL.accent, 0)); c.fillStyle = g; c.fillRect(0, 0, W, H);
      if (pat === 'lattice') { E.bg.lattice(c, t, W, H, u, a, { strength: str, noFill: true }); }
      else if (pat === 'lines') {
        const s = 64 * u; c.lineWidth = Math.max(1, u * 0.8);
        for (let x = (t * 4 * u) % s; x < W; x += s) { c.strokeStyle = E.colA(COL.text, (E.DARK ? 0.05 : 0.06) * str); c.beginPath(); c.moveTo(x + 0.5, 0); c.lineTo(x + 0.5, H); c.stroke(); }
        for (let y = (t * 2 * u) % s; y < H; y += s) { c.strokeStyle = E.colA(COL.text, (E.DARK ? 0.05 : 0.06) * str); c.beginPath(); c.moveTo(0, y + 0.5); c.lineTo(W, y + 0.5); c.stroke(); }
        for (const [rx, ry, t0] of rip) { const age = t - t0; if (age < 0 || age > 1.6) continue; c.beginPath(); c.arc(rx, ry, age * 900 * u, 0, 6.283); c.strokeStyle = E.colA(COL.accent, 0.25 * (1 - age / 1.6)); c.lineWidth = 2 * u; c.stroke(); }
      } else if (pat !== 'plain') {
        const s = 30 * u;
        for (let x = s / 2; x < W; x += s) for (let y = s / 2; y < H; y += s) {
          const xu = x / u, yu = y / u;
          let bump = Math.pow(Math.max(0, Math.sin(xu * 0.0045 + yu * 0.0032 - t * 1.1) * Math.sin(-xu * 0.0028 + yu * 0.0051 - t * 0.7 + 1.7)), 2) * 0.6;
          bump += rippleBump(x, y, u, t, rip);
          const sz = (1.6 + bump * 1.8) * Math.max(1, u * 0.9);
          c.globalAlpha = a * ((E.DARK ? 0.07 : 0.09) + bump * 0.12) * str; c.fillStyle = bump > 0.18 ? COL.accent : COL.text; c.beginPath(); c.arc(x, y, sz * 0.55, 0, 6.283); c.fill();
        }
      } else {
        for (const [rx, ry, t0] of rip) { const age = t - t0; if (age < 0 || age > 1.6) continue; c.beginPath(); c.arc(rx, ry, age * 900 * u, 0, 6.283); c.strokeStyle = E.colA(COL.accent, 0.22 * (1 - age / 1.6)); c.lineWidth = 2 * u; c.stroke(); }
      }
      c.restore();
    },
    // lattice: verticals and +/-30 degree lines drifting upwards, faded at the edges. For openers and closes, or a page.
    lattice(c, t, W, H, u, a = 1, o = {}) {
      const cx = W / 2, cy = H / 2, sp = (o.spacing || 72) * u, side = (sp * 2) / Math.sqrt(3), T = Math.tan(Math.PI / 6);
      c.save(); c.globalAlpha = a; if (!o.noFill) { c.fillStyle = o.fill || COL.ground; c.fillRect(0, 0, W, H); }
      const dy = (((t * (o.speed ?? 6) * u) % side) + side) % side, Rmax = Math.hypot(W, H) * 0.62, col = o.col || COL.accent, al = (E.DARK ? 0.075 : 0.1) * (o.strength ?? 1);
      const m = c.createRadialGradient(cx, cy, 0, cx, cy, Rmax); m.addColorStop(0, E.colA(col, al)); m.addColorStop(0.65, E.colA(col, al * 0.55)); m.addColorStop(1, E.colA(col, 0));
      c.strokeStyle = m; c.lineWidth = Math.max(1, u); c.beginPath();
      const ni = Math.ceil(W / 2 / sp) + 1; for (let i = -ni; i <= ni; i++) { const x = cx + i * sp + 0.5; c.moveTo(x, 0); c.lineTo(x, H); }
      const nj = Math.ceil((H / 2 + (W / 2) * T) / side) + 2;
      for (let j = -nj; j <= nj; j++) { const y = cy + j * side + dy; c.moveTo(0, y + cx * T); c.lineTo(W, y - (W - cx) * T); c.moveTo(0, y - cx * T); c.lineTo(W, y + (W - cx) * T); }
      c.stroke(); c.restore();
    },
  };
})();
