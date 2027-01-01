'use strict';
// ---------- UI layer ----------
// Menus are real HTML over the canvas (sharp text, native scrolling, responsive layout); the canvas behind them
// draws the poster art and live fighters. One spatial navigator drives every screen from keyboard or gamepad.
const UI = (() => {
  const root = typeof document !== 'undefined' && document.getElementById ? document.getElementById('ui') : null;
  if (!root) return { mount() {}, clear() {}, update() {}, toast() {}, live: false, $: () => null, $$: () => [] };
  let scene = null, sel = null;
  const toasts = document.getElementById('toasts');
  const items = () => [...root.querySelectorAll('[data-a]')].filter(e => !e.disabled && e.offsetParent !== null);
  function select(e, quiet) {
    if (!e || e === sel) return;
    if (sel) sel.classList.remove('sel');
    sel = e; e.classList.add('sel');
    if (e.scrollIntoView && !quiet) e.scrollIntoView({ block: 'nearest', inline: 'nearest' });
    if (!quiet) Sound.play('cursor');
    if (scene && scene.onSelect) scene.onSelect(e.dataset.a, e);
  }
  function move(dx, dy) {
    const list = items(); if (!list.length) return;
    if (!sel || !list.includes(sel)) { select(root.querySelector('[data-first]') || list[0]); return; }
    if (dx && sel.dataset.adj !== undefined) { scene.act(sel.dataset.a, sel, dx); return; }
    const c = sel.getBoundingClientRect(), cx = c.left + c.width / 2, cy = c.top + c.height / 2;
    let best = null, bs = 1e9;
    for (const e of list) {
      if (e === sel) continue;
      const r = e.getBoundingClientRect(), ex = r.left + r.width / 2, ey = r.top + r.height / 2;
      // distance along the pressed direction, plus a penalty for drifting off its line
      const along = dx ? (ex - cx) * dx : (ey - cy) * dy;
      // it has to lie beyond this item's edge, not merely have its centre further along
      if (dx ? (dx > 0 ? r.left < c.right - 12 : r.right > c.left + 12) : (dy > 0 ? r.top < c.bottom - 12 : r.bottom > c.top + 12)) continue;
      const gap = dx ? Math.max(0, Math.max(r.top - c.bottom, c.top - r.bottom)) : Math.max(0, Math.max(r.left - c.right, c.left - r.right));
      const off = dx ? Math.abs(ey - cy) : Math.abs(ex - cx);
      const s = along + gap * 4 + off * .6;
      if (s < bs) { bs = s; best = e; }
    }
    if (best) select(best);
    else if (dy) { root.scrollBy({ top: dy * 60 }); }
  }
  root.addEventListener('click', e => {
    const b = e.target.closest('[data-a]');
    if (!b || b.disabled || !scene) { if (scene && scene.tap && !b) scene.tap(); return; }
    select(b, true);
    buzz(6);
    // adjustable rows: the left half of the value steps down
    const v = b.dataset.adj !== undefined && b.querySelector('b'), r = v && v.getBoundingClientRect();
    scene.act(b.dataset.a, b, r && e.clientX >= r.left - 12 && e.clientX < r.left + r.width / 2 ? -1 : 1);
  });
  root.addEventListener('pointerover', e => { if (e.pointerType !== 'mouse') return; const b = e.target.closest('[data-a]'); if (b && !b.disabled) select(b, b === sel); });
  return {
    live: true,
    // keep: re-select the same action after a re-render, so navigation doesn't jump
    mount(s, cls, html, keep) {
      const was = keep && sel ? sel.dataset.a : null, top = keep ? root.scrollTop : 0;
      scene = s; sel = null;
      root.className = 'screen ' + cls + (keep ? ' still' : '');
      root.innerHTML = html;
      root.hidden = false;
      root.scrollTop = top;
      if (in3d()) G3.onPortrait = () => { if (scene) paintHeads(); }; // tiles fill in as each portrait is shot
      paintHeads();
      const e = (was && items().find(q => q.dataset.a === was)) || root.querySelector('[data-first]') || items()[0];
      if (e) select(e, true);
    },
    clear() { if (!scene) return; scene = null; sel = null; root.hidden = true; root.innerHTML = ''; root.className = ''; },
    update() {
      document.body.classList.toggle('touch', Input.device === 'touch');
      if (!scene || scene.noNav) return;
      if (Input.menuY()) move(0, Input.menuY()); else if (Input.menuX()) move(Input.menuX(), 0);
      if (Input.back() && scene.back) { Sound.play('back'); scene.back(); return; }
      if (Input.confirm()) { if (sel && root.contains(sel) && !sel.disabled) scene.act(sel.dataset.a, sel, 1); else if (scene.tap) scene.tap(); }
    },
    toast(title, body, col) {
      const d = document.createElement('div'); d.className = 'toast'; if (col) d.style.setProperty('--c', col);
      const a = document.createElement('b'), c = document.createElement('span'); a.textContent = title; c.textContent = body; d.append(a, c);
      toasts.append(d); setTimeout(() => d.remove(), 3800);
    },
    $: q => root.querySelector(q), $$: q => [...root.querySelectorAll(q)],
  };
  function paintHeads() {
    for (const c of root.querySelectorAll('canvas[data-head]')) {
      const d = c.dataset.head === 'agi' ? agiDef(CHARS.claude) : skinDef(CHARS[c.dataset.head], c.dataset.skin || 'std');
      const r = Math.min(2, window.devicePixelRatio || 1), w = Math.max(40, c.clientWidth), h = Math.max(40, c.clientHeight);
      c.width = w * r; c.height = h * r;
      const x = c.getContext('2d');
      if (in3d()) { const im = G3.portrait(d, c.dataset.expr || 'normal'); if (im) { const q = Math.max(c.width, c.height); x.drawImage(im, (c.width - q) / 2, (c.height - q) * .45, q, q); } continue; }
      x.scale(r, r);
      x.translate(w / 2, h * (+c.dataset.y || .56));
      drawHeadArt(x, d, Math.min(w, h) * (+c.dataset.k || .34), c.dataset.expr || 'normal', 60, false);
    }
  }
})();
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const head = (id, o = {}) => `<canvas class="head ${o.cls || ''}" data-head="${id}" data-skin="${o.skin || 'std'}" data-expr="${o.expr || 'normal'}" data-k="${o.k || .34}" aria-hidden="true"></canvas>`;
// motion inputs as inline SVG arrows, e.g. motion('236', 'P')
const motion = (dirs, btn) => `<span class="mo">${[...dirs].map(d => `<svg viewBox="-12 -12 24 24"><path transform="rotate(${DIR_ANGLE[d]})" d="M10 0L0 -8.500V-3H-10V3H0V8.500Z"/></svg>`).join('')}<b>${btn}</b></span>`;

// ---------- 3D backdrops ----------
// With WebGL every menu is a lit scene: posterBg() picks the arena, menuActor() places fighters, and menu3d() shoots it
const in3d = () => typeof G3 !== 'undefined' && G3.ok && !G3.lost && !G3.off && Settings.gfx !== 3;
const Menu3 = { stage: 'library', actors: [], dim: .5, custom: null, t: 0 };
const stageFor = d => (d && (d.base || d).stage) || 'library';
function menu3d(scene) {
  const M = Menu3; if (TOUCH && (M.skip = !M.skip) && M.id === scene) return; // phones shoot menus at 30 fps
  const t = scene.t || 0, dt = TOUCH ? 2 : 1, fresh = M.id !== scene; M.id = scene;
  if (M.custom) { M.custom.dt = dt; G3.scene(M.custom); return; }
  const a = M.actors[0], s0 = a ? a.s * 116 : H / 4, x = a ? a.x : W / 2, y = a ? a.y : H * .9, drift = REDUCED_MOTION ? 0 : Math.sin(t * .006) * .22;
  G3.scene({ id: scene, stage: M.stage, dim: M.dim, dt, actors: M.actors.map(q => ({ def: q.def, pose: q.pose, x: (q.x - x) / s0, z: 0, face: q.face, expr: q.expr, yaw: q.yaw, reset: fresh || q.def !== M.def })), cam: { plane: [-x / s0, (W - x) / s0, (y - H) / s0, y / s0, drift, 1.3, 5.6] } });
  M.def = a && a.def;
}
// dark glass behind text, with one hot edge
function glass(ctx, pts, col) {
  ctx.beginPath(); pts.forEach((p, i) => ctx[i ? 'lineTo' : 'moveTo'](p[0], p[1])); ctx.closePath(); ctx.fillStyle = 'rgba(9,7,14,.8)'; ctx.fill();
  const g = ctx.createLinearGradient(0, 0, 0, H); g.addColorStop(0, col || '#ff3b30'); g.addColorStop(1, 'rgba(255,255,255,.12)'); ctx.strokeStyle = g; ctx.lineWidth = 2; ctx.stroke();
}

// ---------- Poster art ----------
const _tone = new Map();
// halftone dots growing toward the bottom edge, cached per size and colour
function halftone(ctx, col, x, y, w, h, flip) {
  const k = [col, Math.round(w), Math.round(h)].join();
  let c = _tone.get(k);
  if (!c) {
    if (_tone.size > 8) { const k0 = _tone.keys().next().value; freeCanvas(_tone.get(k0)); _tone.delete(k0); }
    c = makeCanvas(w, h); const q = c.getContext('2d'), s = 13;
    q.fillStyle = col; q.beginPath();
    for (let r = 0, yy = 0; yy < h + s; r++, yy += s * .87) for (let xx = (r % 2) * s / 2; xx < w + s; xx += s) {
      const rad = s * .66 * Math.pow(yy / h, 1.5); if (rad < .7) continue;
      q.moveTo(xx + rad, yy); q.arc(xx, yy, rad, 0, 7);
    }
    q.fill(); _tone.set(k, c);
  }
  ctx.save(); ctx.translate(x, y + (flip ? h : 0)); ctx.scale(1, flip ? -1 : 1); ctx.drawImage(c, 0, 0); ctx.restore();
}
const _lum = c => { const [r, g, b] = hexToRgb(c); return (r * .3 + g * .59 + b * .11) / 255; };
// flat colour field, slow sunburst from (cx, cy), halftone falling into ink at the bottom
function posterBg(ctx, col, t, o = {}) {
  if (in3d()) { Menu3.actors = []; Menu3.custom = null; Menu3.stage = o.stage || stageFor(o.def || me()); Menu3.dim = o.dim || .5; ctx.clearRect(0, 0, W, H); const g = ctx.createLinearGradient(0, H * .55, 0, H); g.addColorStop(0, 'rgba(6,4,10,0)'); g.addColorStop(1, 'rgba(6,4,10,.7)'); ctx.fillStyle = g; ctx.fillRect(0, H * .55, W, H * .45); return; }
  const cx = o.cx == null ? W * .7 : o.cx, cy = o.cy == null ? H * .55 : o.cy, R = Math.hypot(W, H);
  ctx.fillStyle = col; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(cx, cy); ctx.rotate(REDUCED_MOTION ? .1 : t * .0009);
  ctx.fillStyle = shade(col, _lum(col) > .6 ? -.09 : .13);
  ctx.beginPath();
  for (let i = 0; i < 14; i++) { const a = i / 14 * Math.PI * 2, b = a + Math.PI / 14; ctx.moveTo(0, 0); ctx.lineTo(Math.cos(a) * R, Math.sin(a) * R); ctx.lineTo(Math.cos(b) * R, Math.sin(b) * R); }
  ctx.fill(); ctx.restore();
  const hh = H * .5;
  halftone(ctx, shade(col, -.42), 0, H - hh, W, hh);
}
// torn ink slab used behind text columns; edge points wobble deterministically
function inkSlab(ctx, pts, col) {
  if (in3d()) { glass(ctx, pts, me().color); return; }
  const r = seededRng(77);
  ctx.fillStyle = col || OUT; ctx.beginPath();
  for (let i = 0; i < pts.length; i++) {
    const [x0, y0] = pts[i], [x1, y1] = pts[(i + 1) % pts.length], L = Math.hypot(x1 - x0, y1 - y0), n = Math.max(2, Math.round(L / 26));
    for (let j = 0; j < n; j++) { const k = j / n, e = (r() - .5) * 9; ctx.lineTo(x0 + (x1 - x0) * k + (y1 - y0) / L * e, y0 + (y1 - y0) * k - (x1 - x0) / L * e); }
  }
  ctx.closePath(); ctx.fill();
}
function ghostWord(ctx, word, cx, cy, maxW, col) {
  if (in3d()) return;
  ctx.save(); ctx.font = `400 100px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  const k = maxW / Math.max(1, ctx.measureText(word).width);
  ctx.translate(cx, cy); ctx.transform(1, 0, -.14, 1, 0, 0); ctx.scale(k, k);
  ctx.fillStyle = col; ctx.fillText(word, 0, 0); ctx.restore();
}
// Anton needs no synthetic bold; every display string goes through here
function disp(ctx, s, x, y, size, col, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.transform(1, 0, o.skew == null ? -.16 : o.skew, 1, 0, 0);
  ctx.font = `400 ${size}px ${FONT}`; ctx.textAlign = o.align || 'left'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'round';
  if (o.stroke !== false) { ctx.strokeStyle = o.stroke || OUT; ctx.lineWidth = o.sw || Math.max(4, size * .16); ctx.strokeText(s, 0, 0); if (o.drop) ctx.strokeText(s, o.drop, o.drop); }
  ctx.fillStyle = col; ctx.fillText(s, 0, 0);
  ctx.restore();
}

// ---------- Fight HUD ----------
function barPath(ctx, x, y, w, h, sk) { ctx.beginPath(); ctx.moveTo(x + sk, y); ctx.lineTo(x + w + sk, y); ctx.lineTo(x + w, y + h); ctx.lineTo(x, y + h); ctx.closePath(); }
function drawHudSide(ctx, f, side, t, g) {
  const R = side === 1, insX = R ? Render.insR || 0 : Render.insL || 0, y0 = 12 + (Render.insT || 0) * .6;
  const ps = 60, tm = 44, w = W / 2 - tm - ps - 26 - insX, sk = R ? -9 : 9;
  const dir = R ? -1 : 1, px0 = R ? W - 12 - insX - ps : 12 + insX;
  const bx = R ? W / 2 + tm + 6 : W / 2 - tm - 6 - w, by = y0 + 5, bh = 25;
  const col = f.def.color, r = f.hp / f.maxHp, rd = f.dispHp / f.maxHp, low = r <= .3 && r > 0;
  // portrait tile
  ctx.save();
  barPath(ctx, px0 - 3, y0 - 3, ps + 6, ps + 6, sk * .7); ctx.fillStyle = OUT; ctx.fill();
  barPath(ctx, px0, y0, ps, ps, sk * .7); ctx.fillStyle = col; ctx.fill(); ctx.save(); ctx.clip();
  ctx.fillStyle = 'rgba(20,16,28,.28)'; ctx.beginPath(); ctx.moveTo(px0 - 10, y0 + ps); ctx.lineTo(px0 + ps + 10, y0 + ps * .2); ctx.lineTo(px0 + ps + 10, y0 + ps); ctx.fill();
  const jolt = f.hitstop > 0 && f.shakeT > 0 ? (t % 2 ? 3 : -3) : 0;
  const im = in3d() ? G3.portrait(f.def, 'normal') : null;
  if (im) { ctx.translate(px0 + ps / 2 + jolt, y0 + ps / 2); ctx.scale(R ? -1 : 1, 1); ctx.drawImage(im, -ps * .6, -ps * .6, ps * 1.2, ps * 1.2); }
  else if (!in3d()) { ctx.translate(px0 + ps / 2 + jolt, y0 + ps * .56); drawHeadArt(ctx, f.def, 21, f.exprNow(), t, R); }
  ctx.restore();
  // health
  barPath(ctx, bx - 4, by - 4, w + 8, bh + 8, sk); ctx.fillStyle = OUT; ctx.fill();
  barPath(ctx, bx, by, w, bh, sk); ctx.fillStyle = '#4A1524'; ctx.fill();
  ctx.save(); barPath(ctx, bx, by, w, bh, sk); ctx.clip();
  const seg = (k, c) => { const ww = w * k + (k > 0 ? 9 : 0); ctx.fillStyle = c; barPath(ctx, R ? bx - 9 : bx + w - ww + 9, by, ww, bh, sk); ctx.fill(); };
  if (rd > r) seg(rd, f.combo > 0 ? '#FFFFFF' : '#FF4A3D');
  if (f.grey > 0) seg(Math.min(1, (f.hp + f.grey) / f.maxHp), '#A79FBE'); // damage you can still win back
  const c = ctx.createLinearGradient(0, by, 0, by + bh); (low ? ((t >> 3) % 2 ? ['#FF7A50', '#E0281C', '#8E1210'] : ['#FFB070', '#FF6A2C', '#B03410']) : ['#FFF0A0', '#FFC21E', '#D9760A']).forEach((q, i) => c.addColorStop([0, .45, 1][i], q));
  if (r > 0) { seg(r, c); }
  ctx.fillStyle = 'rgba(255,255,255,.3)'; ctx.fillRect(bx - 12, by, w + 24, 3);
  ctx.fillStyle = 'rgba(20,16,28,.16)'; ctx.fillRect(bx - 12, by + bh - 7, w + 24, 7);
  ctx.restore();
  // super meter
  const mw = w * .62, mx = R ? bx + w - mw - 0 : bx, my = by + bh + 9, mh = 10, mk = clamp(f.meter / 100, 0, 1), need = f.mods.superCost, full = f.meter >= need;
  barPath(ctx, mx - 3, my - 3, mw + 6, mh + 6, sk * .5); ctx.fillStyle = OUT; ctx.fill();
  ctx.save(); barPath(ctx, mx, my, mw, mh, sk * .5); ctx.clip(); ctx.fillStyle = '#2B2440'; ctx.fillRect(mx - 9, my, mw + 18, mh);
  ctx.fillStyle = full ? ((t >> 2) % 3 ? '#4DE3FF' : '#FFFFFF') : '#2F9BFF';
  if (R) ctx.fillRect(mx + mw * (1 - mk), my, mw * mk + 9, mh); else ctx.fillRect(mx - 9, my, mw * mk + 9, mh);
  if (!full) { const k3 = Math.floor(f.meter / 33) * .33; ctx.fillStyle = '#4DE3FF'; if (k3 > 0) ctx.fillRect(R ? mx + mw * (1 - k3) : mx - 9, my, mw * k3 + 9, mh); }
  for (const q of need < 100 ? [.33, need / 100] : [.33, .66]) { ctx.fillStyle = OUT; ctx.fillRect((R ? mx + mw * (1 - q) : mx + mw * q) - 1.5, my, 3, mh); }
  ctx.restore();
  // what is special about this fighter, and whether Overclock is still there
  const small = w < 260, py = my + mh + 12, pip = (i, on, col2) => { const x = R ? bx + w - 8 - i * 17 : bx + 8 + i * 17; ctx.fillStyle = OUT; ctx.beginPath(); ctx.arc(x, py + 3, 8, 0, 7); ctx.fill(); ctx.fillStyle = on ? col2 : '#4A4160'; ctx.beginPath(); ctx.arc(x, py + 3, 5, 0, 7); ctx.fill(); };
  const res = { gpt: ['TOKENS', f.ammo, 4, '#7CF2C0'], gemini: ['HEAT', f.heat, 3, ['#FF8A3C', '#FF8A3C', '#FFB84D', '#6FB5FF'][f.heat]], grok: ['WILD', f.wild, 3, '#FF4D9D'] }[f.id]; let off = 0;
  if (res) { for (let i = 0; i < res[2]; i++) pip(i, i < res[1], res[3]); off = res[2] * 17 + 6; disp(ctx, res[0], R ? bx + w - off : bx + off, py + 8, 14, '#fff', { align: R ? 'right' : 'left', sw: 3 }); off += res[0].length * 7.5 + 12; }
  if (f.ocT > 0) { const ow = 84, ox = R ? bx + w - off - ow : bx + off; barPath(ctx, ox - 2, py - 3, ow + 4, 12, 3); ctx.fillStyle = OUT; ctx.fill(); ctx.fillStyle = (t >> 2) % 3 ? '#FF5A3C' : '#FFD02E'; ctx.fillRect(R ? ox + ow * (1 - f.ocT / SIM.OC) : ox, py, ow * f.ocT / SIM.OC, 6); }
  else if (!f.ocUsed) disp(ctx, small ? 'OC' : 'OVERCLOCK', R ? bx + w - off : bx + off, py + 8, 14, '#FF9A5A', { align: R ? 'right' : 'left', sw: 3 });
  // name, round wins
  const nx = R ? bx + w - mw - 14 : bx + mw + 16;
  if (f.canLast && !g.training) disp(ctx, small ? 'LAST' : 'LAST STAND', nx, my + 12, 17, (t >> 3) % 2 ? '#FF5A3C' : '#fff', { align: R ? 'right' : 'left', sw: 4 });
  else if (full && !small) disp(ctx, 'SUPER', nx, my + 12, 17, '#4DE3FF', { align: R ? 'right' : 'left', sw: 4 });
  else if (!small) disp(ctx, f.def.name, nx, my + 12, 17, '#fff', { align: R ? 'right' : 'left', sw: 4 });
  if (!g.training && g.roundsToWin > 1) for (let i = 0; i < g.roundsToWin; i++) winMark(ctx, W / 2 + dir * -1 * (tm + 14 + i * 21), my + 7, i < f.wins);
  ctx.restore();
}
function winMark(ctx, x, y, on) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4);
  ctx.fillStyle = OUT; ctx.fillRect(-8.5, -8.5, 17, 17); ctx.fillStyle = on ? '#FFD02E' : '#5A5068'; ctx.fillRect(-5.5, -5.5, 11, 11);
  ctx.restore();
}
function drawTimer(ctx, s, hot, t) {
  const y0 = 10 + (Render.insT || 0) * .6;
  ctx.fillStyle = OUT; ctx.beginPath(); ctx.moveTo(W / 2 - 36, y0); ctx.lineTo(W / 2 + 36, y0); ctx.lineTo(W / 2 + 28, y0 + 54); ctx.lineTo(W / 2 - 28, y0 + 54); ctx.fill();
  const k = hot ? 1 + Math.max(0, 1 - (t % 60) / 12) * .25 : 1;
  ctx.save(); ctx.translate(W / 2, y0 + 44); ctx.scale(k, k); disp(ctx, s, 0, 0, 40, hot ? '#FF5A3C' : '#fff', { align: 'center', skew: 0, stroke: false }); ctx.restore();
}
function drawBubble(ctx, text, x, y, a) {
  ctx.save(); ctx.globalAlpha = a;
  ctx.font = `600 18px ${FONT_UI}`;
  const lines = wrapLines(ctx, text, 240), w = Math.max(...lines.map(l => ctx.measureText(l).width)) + 28, h = lines.length * 21 + 16;
  const bx = clamp(x - w / 2, 10, W - w - 10), by = Math.max(96, y - h - 16), tx = clamp(x, bx + 20, bx + w - 20);
  ctx.lineJoin = 'round'; ctx.strokeStyle = OUT; ctx.lineWidth = 7; ctx.fillStyle = '#fff';
  ctx.beginPath(); ctx.moveTo(bx + 6, by); ctx.lineTo(bx + w, by + 3); ctx.lineTo(bx + w - 5, by + h); ctx.lineTo(tx + 9, by + h); ctx.lineTo(tx, by + h + 15); ctx.lineTo(tx - 7, by + h); ctx.lineTo(bx, by + h - 3); ctx.closePath(); ctx.stroke(); ctx.fill();
  ctx.fillStyle = OUT; ctx.textAlign = 'left'; ctx.textBaseline = 'alphabetic';
  lines.forEach((l, i) => ctx.fillText(l, bx + 14, by + 24 + i * 21));
  ctx.restore();
}
// big slammed announcement on an ink band
function bigText(ctx, s, k, o = {}) {
  const inn = clamp(k / .13, 0, 1), sc = lerp(2.2, 1, Ease.outCubic(inn)), out = k > .86 ? (1 - k) / .14 : 1;
  let size = Math.min(o.size || 120, W * (o.fit || .8) / (s.length * .46));
  const y = o.y || H * .46, bh = size * 1.02 * Ease.outCubic(inn) * out;
  ctx.save();
  if (o.band !== false && typeof in3d === 'function' && in3d()) { // over the 3D arena: a smoked strip that fades out at both ends
    const h = bh * 1.12, g = ctx.createLinearGradient(0, 0, W, 0), c = o.col || '#FFD02E'; g.addColorStop(0, 'rgba(8,6,14,0)'); g.addColorStop(.22, 'rgba(8,6,14,.72)'); g.addColorStop(.78, 'rgba(8,6,14,.72)'); g.addColorStop(1, 'rgba(8,6,14,0)');
    ctx.fillStyle = g; ctx.fillRect(0, y - h / 2, W, h); ctx.fillStyle = c; for (const e of [y - h / 2, y + h / 2]) for (let i = 0; i < 12; i++) { ctx.globalAlpha = Math.sin((i + .5) / 12 * Math.PI); ctx.fillRect(W * (.08 + i * .07), e - 1.5, W * .07 + .5, 3); } ctx.globalAlpha = 1;
  } else if (o.band !== false) {
    ctx.save(); ctx.translate(W / 2, y); ctx.transform(1, -.055, 0, 1, 0, 0);
    ctx.fillStyle = OUT; ctx.fillRect(-W, -bh * .62, W * 2, bh * 1.24); ctx.fillStyle = o.col || '#FFD02E'; ctx.fillRect(-W, -bh * .62 - 9, W * 2, 5); ctx.fillRect(-W, bh * .62 + 4, W * 2, 5); ctx.restore();
  }
  ctx.globalAlpha = clamp(Math.min(inn * 2, out * 1.5), 0, 1);
  ctx.translate(W / 2, y); ctx.transform(1, -.055, 0, 1, 0, 0); ctx.scale(sc, sc);
  disp(ctx, s, 0, size * .4, size, o.text || '#fff', { align: 'center', sw: size * .13, drop: 3 });
  ctx.restore();
}
