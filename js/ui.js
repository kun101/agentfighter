'use strict';
// ---------- steel ----------
// One small tile of brushed metal, drawn at start and used by every panel, button and bar (in the stylesheet as --grain)
const GRAIN = (() => {
  const c = document.createElement('canvas'), x = c.getContext('2d'), r = seededRng(77); c.width = c.height = 128;
  for (let i = 0; i < 400; i++) { const w = 20 + r() * 70, a = .02 + r() * .05, px = r() * 128, y = Math.floor(r() * 128); x.fillStyle = r() < .5 ? `rgba(255,255,255,${a})` : `rgba(0,0,0,${a})`; x.fillRect(px, y, w, 1); x.fillRect(px - 128, y, w, 1); }
  if (c.toDataURL && document.documentElement) document.documentElement.style.setProperty('--grain', `url(${c.toDataURL()})`);
  return c;
})();
function grain(ctx, x, y, w, h, op) { ctx.save(); ctx.globalCompositeOperation = op || 'overlay'; ctx.fillStyle = ctx.createPattern(GRAIN, 'repeat'); for (let i = 0; i < (op ? 1 : 3); i++) ctx.fillRect(x, y, w, h); ctx.restore(); }
const shade = (c, k) => { const q = hexToRgb(c).map(v => v * k); return rgbStr(q[0], q[1], q[2]); };
// portraits are cut out and chest-up; an older square shot is smaller and has its own background
const cutout = im => im.width > 300;

// ---------- UI layer ----------
// Menus are real HTML over the canvas (sharp text, native scrolling, responsive layout); the canvas behind them
// shows the arena and live fighters. One spatial navigator drives every screen from keyboard or gamepad.
const UI = (() => {
  const root = typeof document !== 'undefined' && document.getElementById ? document.getElementById('ui') : null;
  if (!root) return { mount() {}, clear() {}, update() {}, toast() {}, heads() {}, live: false, $: () => null, $$: () => [] };
  let scene = null, sel = null, last = null, streak = null;
  const CROP = { claude: .74, gpt: .54, gemini: .58, grok: .63, deepseek: .72, muse: .78 };
  const FACE = { claude: [.58, .42, .7], gpt: [.55, .32, .62], gemini: [.57, .32, .64], grok: [.53, .28, .62], deepseek: [.64, .54, .82], muse: [.57, .33, .76] }; // where the face is in the portrait (from the left, from the top) and how wide a flat little picture of it is
  const headTop = im => { if (im._top == null) { const N = im.width, d = im.getContext('2d').getImageData(0, 0, N, N >> 1).data; let y = 0; for (; y < N >> 1; y++) { let n = 0; for (let i = 0; i < N; i += 2) n += d[(y * N + i) * 4 + 3] > 128; if (n > 2) break; } im._top = y; } return im._top; };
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
    // leaning tiles reach into each other's boxes, so sideways a fair overlap is fine
    const c = sel.getBoundingClientRect(), ov = clamp(c.width * .28, 12, 60), cx = c.left + c.width / 2, cy = c.top + c.height / 2;
    let best = null, bs = 1e9;
    for (const e of list) {
      if (e === sel) continue;
      const r = e.getBoundingClientRect(), ex = r.left + r.width / 2, ey = r.top + r.height / 2;
      // distance along the pressed direction, plus a penalty for drifting off its line
      const along = dx ? (ex - cx) * dx : (ey - cy) * dy;
      // it has to lie beyond this item's edge, not merely have its centre further along
      if (dx ? (dx > 0 ? r.left < c.right - ov : r.right > c.left + ov) : (dy > 0 ? r.top < c.bottom - 12 : r.bottom > c.top + 12)) continue;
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
    live: true, heads: () => paintHeads(), headTop,
    // keep: re-select the same action after a re-render, so navigation doesn't jump
    mount(s, cls, html, keep) {
      const was = keep && sel ? sel.dataset.a : null, top = keep ? root.scrollTop : 0;
      if (last && last !== s && Settings.flashes && !/^(vs|fight|pause)/.test(cls)) { if (!streak) { streak = document.createElement('div'); streak.id = 'wipe'; root.after(streak); } streak.className = ''; void streak.offsetWidth; streak.className = 'on'; } last = s;
      scene = s; sel = null;
      root.className = 'screen ' + cls + (keep ? ' still' : '');
      root.innerHTML = html;
      root.hidden = false;
      root.scrollTop = top;
      G3.onPortrait = () => { if (scene) paintHeads(); }; // tiles fill in as each portrait is shot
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
      const r = Math.min(2, window.devicePixelRatio || 1), w = Math.max(40, c.clientWidth), h = Math.max(40, c.clientHeight), im = G3.portrait(d, c.dataset.expr || 'normal'), key = w * r + 'x' + h * r + !!im;
      if (c._k === key) continue; c._k = key; c.width = w * r; c.height = h * r; // painted already
      const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, 0, c.height); g.addColorStop(0, shade(d.color, .55)); g.addColorStop(1, '#0d0b11'); x.fillStyle = g; x.fillRect(0, 0, c.width, c.height); grain(x, 0, 0, c.width, c.height);
      if (!im) continue;
      if (!cutout(im)) { const q = Math.max(c.width, c.height); x.drawImage(im, (c.width - q) / 2, (c.height - q) * .45, q, q); continue; }
      // small square tiles: crop close to the face, starting just over the head, so all six heads are about the same size
      const N = im.width, a = c.width / c.height, tall = a < 1.25, F = FACE[c.dataset.head] || FACE.claude, sw = Math.min(N, N * (tall ? (CROP[c.dataset.head] || .7) * Math.min(1.1, a) : F[2])), sh = sw * c.height / c.width, sy = clamp(tall ? headTop(im) + sh * -.05 : F[1] * N - sh * .46, 0, N - sh);
      x.imageSmoothingQuality = 'high'; x.drawImage(im, clamp(F[0] * N - sw / 2, 0, N - sw), sy, sw, sh, 0, 0, c.width, c.height);
    }
  }
})();
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const head = (id, o = {}) => `<canvas class="head ${o.cls || ''}" data-head="${id}" data-skin="${o.skin || 'std'}" data-expr="${o.expr || 'normal'}" aria-hidden="true"></canvas>`;
// motion inputs as inline SVG arrows, e.g. motion('236', 'P')
const motion = (dirs, btn) => `<span class="mo">${[...dirs].map(d => `<svg viewBox="-12 -12 24 24"><path transform="rotate(${DIR_ANGLE[d]})" d="M10 0L0 -8.500V-3H-10V3H0V8.500Z"/></svg>`).join('')}<b>${btn}</b></span>`;

// ---------- 3D backdrops ----------
// Every menu is a lit scene: posterBg() picks the arena, menuActor() places fighters, and menu3d() shoots it
const Menu3 = { stage: 'library', actors: [], dim: .5, custom: null, t: 0 };
const stageFor = d => (d && (d.base || d).stage) || 'library';
function menu3d(scene) {
  const M = Menu3; if (TOUCH && (M.skip = !M.skip) && M.id === scene) return; // phones shoot menus at 30 fps
  const t = scene.t || 0, dt = TOUCH ? 2 : 1, fresh = M.id !== scene; M.id = scene;
  if (M.custom) { // half: a second camera on the same scene; its picture is kept in M.cut for the scene to draw over this one
    const c = M.custom; c.dt = dt; if (c.half) { c.half.dt = dt; G3.scene(c.half); const g = document.getElementById('gl'), q = M.cut || (M.cut = document.createElement('canvas')); if (q.width !== g.width || q.height !== g.height) { q.width = g.width; q.height = g.height; } q.getContext('2d').drawImage(g, 0, 0); c.dt = 0; }
    G3.scene(c); return;
  }
  const a = M.actors[0], s0 = a ? a.s * 116 : H / 4, x = a ? a.x : W / 2, y = a ? a.y : H * .9, drift = REDUCED_MOTION ? 0 : Math.sin(t * .006) * .22;
  G3.scene({ id: scene, stage: M.stage, dim: M.dim, dt, actors: M.actors.map(q => ({ def: q.def, pose: q.pose, x: (q.x - x) / s0, z: 0, face: q.face, expr: q.expr, yaw: q.yaw, reset: fresh || q.def !== M.def })), cam: { plane: [-x / s0, (W - x) / s0, (y - H) / s0, y / s0, drift, 1.3, 5.6] } });
  M.def = a && a.def;
}
// smoked steel behind text: it fades to clear where it ends, so no hard black block sits on the picture
function glass(ctx, pts) {
  const X = pts.map(p => p[0]), Y = pts.map(p => p[1]), x0 = Math.min(...X), x1 = Math.max(...X), y0 = Math.min(...Y), y1 = Math.max(...Y), L = x0 <= 0, full = L && x1 >= W, e = H * .1;
  const g = full ? ctx.createLinearGradient(0, y0 - e, 0, y1) : L ? ctx.createLinearGradient(x1 + e, 0, x0, 0) : ctx.createLinearGradient(x0 - e, 0, x1, 0);
  for (const [k, a] of full ? [[0, 0], [.12, .5], [.28, .82], [1, .9]] : [[0, 0], [.16, .36], [.36, .76], [.5, .86], [1, .9]]) g.addColorStop(k, `rgba(17,15,22,${a})`);
  ctx.fillStyle = g; if (full) ctx.fillRect(0, y0 - e, W, H); else ctx.fillRect(L ? 0 : x0 - e, 0, L ? x1 + e : W, H);
}

const _lum = c => { const [r, g, b] = hexToRgb(c); return (r * .3 + g * .59 + b * .11) / 255; };
// picks the arena behind a menu and darkens its lower half so text stays readable
function posterBg(ctx, o = {}) {
  Menu3.actors = []; Menu3.custom = null; Menu3.stage = o.stage || stageFor(o.def || me()); Menu3.dim = o.dim || .5;
  ctx.clearRect(0, 0, W, H); const g = ctx.createLinearGradient(0, H * .55, 0, H); g.addColorStop(0, 'rgba(6,4,10,0)'); g.addColorStop(1, 'rgba(6,4,10,.7)'); ctx.fillStyle = g; ctx.fillRect(0, H * .55, W, H * .45);
}
// Anton needs no synthetic bold; every display string goes through here. No outline: a soft shadow carries it.
// o.stroke asks for a thin rim (never over 6%), o.font 'ui' sets the text face
function disp(ctx, s, x, y, size, col, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.transform(1, 0, o.skew == null ? -.14 : o.skew, 1, 0, 0);
  ctx.font = o.font === 'ui' ? `800 ${size}px ${FONT_UI}` : `400 ${size}px ${FONT}`; ctx.textAlign = o.align || 'left'; ctx.textBaseline = 'alphabetic'; ctx.lineJoin = 'round';
  const d = Math.max(1, size * .028); ctx.fillStyle = 'rgba(6,5,9,.85)'; ctx.fillText(s, 0, d * 2); ctx.fillText(s, 0, d);
  if (o.stroke) { ctx.strokeStyle = o.stroke; ctx.lineWidth = Math.min(o.sw || 99, size * .06); ctx.strokeText(s, 0, 0); }
  ctx.fillStyle = col; ctx.fillText(s, 0, 0);
  ctx.restore();
}

// ---------- Fight HUD ----------
// Every piece is painted once into its own small canvas and then only copied, so a frame costs next to nothing.
// The right side is the left side mirrored: hudGeo counts x from the player's own edge of the screen.
function barPath(ctx, x, y, w, h, sk) { ctx.beginPath(); ctx.moveTo(x + sk, y); ctx.lineTo(x + w + sk, y); ctx.lineTo(x + w, y + h); ctx.lineTo(x, y + h); ctx.closePath(); }
const Hud = { map: new Map(), on: 0, g: null, a: 1, dy: 0, warm: 0 }, SLANT = .2126; // 12 degrees
const lab = n => Math.max(n, 12 / Render.scale); // nothing on the health bars is ever smaller than 12 pixels of the screen
function hudSprite(key, w, h, paint) {
  let s = Hud.map.get(key); if (s) return s;
  const c = document.createElement('canvas'), r = Render.px, x = c.getContext('2d'); c.width = Math.ceil(w * r); c.height = Math.ceil(h * r); x.scale(r, r); x.imageSmoothingQuality = 'high'; paint(x, w, h);
  Hud.map.set(key, s = { c, w: c.width / r, h: c.height / r }); return s;
}
const put = (ctx, s, x, y) => ctx.drawImage(s.c, x, y, s.w, s.h);
const vramp = (ctx, y0, y1, ...st) => { const g = ctx.createLinearGradient(0, y0, 0, y1); for (let i = 0; i < st.length; i += 2) g.addColorStop(st[i], st[i + 1]); return g; };
function hudGeo(side) {
  const P = Render.portrait, y0 = 8 + (Render.insT || 0) * .6, m = 10 + ((side ? Render.insR : Render.insL) || 0), tm = P ? 38 : 42, pw = P ? 70 : 80, bx = m + pw + 6, by = y0 + (P ? 27 : 21), bh = P ? 20 : 17, w = W / 2 - tm - bx, mh = P ? 10 : 8, my = by + bh + 6;
  return { P, y0, m, tm, px: m, py: y0 + (P ? 18 : 14), pw, ph: P ? 52 : 48, B: P ? 104 : 114, bx, by, bh, w, sk: bh * SLANT, mx: bx, my, mh, mw: w * .62, msk: mh * SLANT, ny: y0 + (P ? 21 : 16), ns: P ? lab(17) : lab(17), ry: y0 + (P ? 74 : 62), pitch: P ? 24 : 20, ls: P ? 13 : 11 };
}
// worn dark bronze: body, brushed grain, a lit top edge and a dark bottom one
function metal(x, px, y, w, h, tint) {
  const sk = h * SLANT; x.save(); x.shadowColor = 'rgba(0,0,0,.6)'; x.shadowBlur = 6 * Render.px; x.shadowOffsetY = 2 * Render.px; barPath(x, px, y, w, h, sk); x.fillStyle = vramp(x, y, y + h, 0, '#6b5a4a', .45, '#2a2420', 1, '#3d332c'); x.fill(); x.restore();
  x.save(); barPath(x, px, y, w, h, sk); x.clip(); if (tint) { x.globalAlpha = .45; x.fillStyle = tint; x.fillRect(px, y, w + sk, h); x.globalAlpha = 1; } grain(x, px, y, w + sk, h);
  x.fillStyle = 'rgba(255,232,200,.55)'; x.fillRect(px, y, w + sk, 1); x.fillStyle = 'rgba(0,0,0,.6)'; x.fillRect(px, y + h - 1, w + sk, 1); x.restore();
}
function trough(x, px, y, w, h) {
  const sk = h * SLANT; x.save(); barPath(x, px, y, w, h, sk); x.fillStyle = '#0a0507'; x.fill(); x.restore();
}
function hudFrame(x, G, col) {
  metal(x, G.mx - 3, G.my - 4, G.mw + 6, G.mh + 7); metal(x, G.px, G.py, G.pw, G.ph, col); metal(x, G.bx - 8, G.by - 3, G.w + 11, G.bh + 6);
  // the plate behind the portrait, in the fighter's own colour
  const sk = (G.ph - 6) * SLANT; x.save(); barPath(x, G.px + 3, G.py + 3, G.pw - 6, G.ph - 6, sk); x.clip(); x.fillStyle = vramp(x, G.py, G.py + G.ph, 0, shade(col, .6), 1, '#0d0b11'); x.fillRect(G.px, G.py, G.pw + 20, G.ph); grain(x, G.px, G.py, G.pw + 20, G.ph); x.restore();
  trough(x, G.bx, G.by, G.w, G.bh); trough(x, G.mx, G.my, G.mw, G.mh);
}
// what lies over the fill: shade under the frame's lip, the Last Stand mark at a quarter, the marks of the super meter
function hudOver(x, G, cost) {
  for (const [px, y, w, h, marks, mw] of [[G.bx, G.by, G.w, G.bh, [.75], 1.5], [G.mx, G.my, G.mw, G.mh, cost < 100 ? [.33, cost / 100] : [.33, .66], 2]]) {
    const sk = h * SLANT; x.save(); barPath(x, px, y, w, h, sk); x.clip(); x.fillStyle = vramp(x, y, y + 3, 0, 'rgba(0,0,0,.7)', 1, 'rgba(0,0,0,0)'); x.fillRect(px, y, w + sk, 3);
    for (const q of marks) { barPath(x, px + w * q - mw / 2, y, mw, h, sk); x.fillStyle = '#0a0507'; x.fill(); } x.restore();
  }
}
// lit amber with fine streaks, like light behind brushed glass; 10 units of glow lead the way
function hudFill(x, w, h, stops, edge, glow) {
  x.transform(1, 0, -SLANT, 1, h * SLANT, 0); x.fillStyle = vramp(x, 0, h, ...stops); x.fillRect(10, 0, w, h); const r = seededRng(41);
  for (let i = 0; i < w / 6; i++) { x.fillStyle = `rgba(${r() < .6 ? '255,246,214' : '120,40,4'},${.07 + r() * .12})`; x.fillRect(10 + r() * w, r() * h, 18 + r() * 60, .6 + r() * .9); }
  for (let i = 0; i < 7; i++) { const cx = 10 + r() * w, q = 20 + r() * 34, b = x.createLinearGradient(cx - q, 0, cx + q, 0); b.addColorStop(0, 'rgba(255,240,190,0)'); b.addColorStop(.5, 'rgba(255,240,190,.3)'); b.addColorStop(1, 'rgba(255,240,190,0)'); x.fillStyle = b; x.fillRect(cx - q, 1, q * 2, h - 3); }
  const g = x.createLinearGradient(0, 0, 22, 0); g.addColorStop(0, glow + '0)'); g.addColorStop(.45, glow + '.5)'); g.addColorStop(.46, glow + '.75)'); g.addColorStop(1, glow + '0)'); x.fillStyle = g; x.fillRect(0, 0, 22, h); x.fillStyle = edge; x.fillRect(10, 0, 2.5, h);
}
function hatch(x, w, h) {
  x.transform(1, 0, -SLANT, 1, h * SLANT, 0); x.fillStyle = vramp(x, 0, h, 0, '#6f89a8', .4, '#56708f', 1, '#36495f'); x.fillRect(0, 0, w, h); x.beginPath(); x.rect(0, 0, w, h); x.clip();
  x.strokeStyle = 'rgba(214,230,248,.5)'; x.lineWidth = 1.5; x.beginPath(); for (let i = -h; i < w + h; i += 6) { x.moveTo(i, h); x.lineTo(i + h, 0); } x.stroke(); x.fillStyle = '#0a0507'; x.fillRect(0, 0, 2, h);
}
// a word on a dark strip that fades out on both sides, painted once
function hudWord(s, size, col, o = {}) {
  return hudSprite('w' + s + size + col + (o.end ? 'R' : 'L'), s.length * size * .62 + (o.plate ? size * 4 : 16), size * 1.5, (x, w, h) => {
    x.font = o.ui ? `800 ${size}px ${FONT_UI}` : `400 ${size}px ${FONT}`; const tw = x.measureText(s).width, pw = Math.min(w, tw + (o.plate ? size * 3 : 14));
    if (o.plate) { const g = x.createLinearGradient(o.end ? w : 0, 0, o.end ? w - pw : pw, 0); g.addColorStop(0, 'rgba(10,8,13,0)'); g.addColorStop(.07, 'rgba(10,8,13,.72)'); g.addColorStop(.45, 'rgba(10,8,13,.5)'); g.addColorStop(1, 'rgba(10,8,13,0)'); x.fillStyle = g; x.fillRect(0, h * .12, w, h * .8); }
    disp(x, s, o.end ? w - 7 : 7, h * .76, size, col, { align: o.end ? 'right' : 'left', font: o.ui && 'ui' });
  });
}
const HURT = new Set(['hit', 'juggle', 'splat', 'locked', 'superlock', 'thrown', 'down', 'ko']);
const wordW = (s, size) => s.length * size * .46 + 14;
function hudLamp(x, s, on) {
  const w = s + 3, h = s; x.translate(8, 8);
  if (on) { x.save(); x.shadowColor = '#ff9a2e'; x.shadowBlur = 7 * Render.px; barPath(x, 0, 0, w, h, h * SLANT); x.fillStyle = '#ffb347'; x.fill(); x.restore(); }
  barPath(x, -1.5, -1.5, w + 3, h + 3, (h + 3) * SLANT); x.fillStyle = vramp(x, 0, h, 0, '#7d7068', 1, '#2c2521'); x.fill();
  barPath(x, 0, 0, w, h, h * SLANT); x.fillStyle = on ? vramp(x, 0, h, 0, '#fff0c4', .45, '#ffc247', 1, '#f08a1c') : vramp(x, 0, h, 0, '#0c0a0e', 1, '#1f1b23'); x.fill();
}
function hudCell(x, h, col, on) { const w = h * 1.75; x.translate(3, 3); barPath(x, -1.5, -1.5, w + 3, h + 3, (h + 3) * SLANT); x.fillStyle = 'rgba(9,7,12,.9)'; x.fill(); barPath(x, 0, 0, w, h, h * SLANT); x.fillStyle = on ? col : '#3a3542'; x.fill(); if (on) { x.fillStyle = 'rgba(255,255,255,.4)'; barPath(x, h * SLANT * .8, 0, w, 1.2, .2); x.fill(); } }
// how much closer each bust is brought, so six very different heads read at the same size
const BUST = { claude: 1.3, gpt: 1.22, gemini: 1.22, grok: 1.16, deepseek: 1.1 };
// chest-up in front of the frame: the head stands over the plate, the chest ends at its lower edge
function hudBust(f, expr, G) {
  const d = f.def, id = (d.isAGI ? 'agi' : (d.base || d).id) + '/' + (d.skin || 'std'), im = G3.portrait(d, expr), q = Hud.map.get('b' + id + expr); if (q) return q; if (!im) return expr === 'hurt' ? hudBust(f, 'angry', G) : null;
  const top = G.py - G.y0 + 8;
  return hudSprite('b' + id + expr, G.pw + 40, top + G.ph, x => {
    const sk = (G.ph - 6) * SLANT, cut = cutout(im); x.translate(20, 0); x.beginPath(); x.moveTo(3, top + G.ph - 3); x.lineTo(3 + sk, top + 3);
    if (cut) { x.lineTo(-20, top + 3); x.lineTo(-20, 0); x.lineTo(G.pw + 20, 0); x.lineTo(G.pw + 20, top + 3); } x.lineTo(G.pw - 3 + sk, top + 3); x.lineTo(G.pw - 3, top + G.ph - 3); x.closePath(); x.clip();
    if (cut) { const z = BUST[(d.base || d).id] || 1, q = G.B * z, y = Math.min(0, 5 - (UI.headTop ? UI.headTop(im) : 0) / im.height * q) - ((d.base || d).id === 'claude' ? q * .1 : 0); /* his halo may leave the screen, his face not */ x.drawImage(im, (G.pw + sk) / 2 - q * .53 + G.B * .01, y, q, q); } else { const s = G.pw * 1.16; x.drawImage(im, (G.pw + sk - s) / 2, top + 1 - s * .14, s, s); }
    x.fillStyle = vramp(x, top + G.ph * .55, top + G.ph, 0, 'rgba(13,11,17,0)', 1, 'rgba(13,11,17,.55)'); x.globalCompositeOperation = 'source-atop'; x.fillRect(-20, top, G.pw + 40, G.ph);
  });
}
function hudState(g) { // sprites belong to one fight at one size; alpha and slide come from the fight's own counters
  const R = Render, k = R.px * 1e6 + W * 997 + R.scale * 13 + (R.insL || 0) * 7 + (R.insR || 0) * 5 + (R.insT || 0) * 3 + (R.portrait ? .5 : 0); if (Hud.g !== g || Hud.on !== k) { Hud.map.clear(); Hud.g = g; Hud.on = k; Hud.warm = 0; }
  const a = g.phase === 'intro' ? 0 : g.phase === 'call' && g.round === 1 ? clamp(g.pt / 14, 0, 1) : g.phase === 'roundEnd' ? clamp((42 - g.pt) / 12, 0, 1) : g.phase === 'end' ? 0 : 1;
  Hud.dy = REDUCED_MOTION ? 0 : (1 - Ease.out(a)) * -18; Hud.a = a * (g.freeze > 0 ? .45 : 1);
}
function drawHudSide(ctx, f, side, t, g) {
  hudState(g); const bit = 1 << side; if (!Hud.a) { if (g.phase === 'intro') { G3.portrait(f.def, 'angry'); G3.portrait(f.def, 'hurt'); } if (Hud.warm & bit) return; } Hud.warm |= bit; // the first hidden frame paints the pieces
  const R = side === 1, G = hudGeo(side), A = Hud.a, { P, bx, by, bh, w, sk, mx, my, mh, mw, msk } = G, col = f.def.color, calm = REDUCED_MOTION || !Settings.flashes;
  const r = clamp(f.hp / f.maxHp, 0, 1), rd = clamp(f.dispHp / f.maxHp, 0, 1), low = r <= .3 && r > 0, last = f.canLast && !g.training, need = f.mods.superCost, mk = clamp(f.meter / 100, 0, 1), full = f.meter >= need;
  const X = (x, width) => R ? W - x - width : x; // for words, which are never mirrored
  ctx.save(); ctx.globalAlpha = A; ctx.translate(0, Hud.dy); ctx.save(); if (R) { ctx.translate(W, 0); ctx.scale(-1, 1); }
  const ox = G.m - 12, oy = G.y0 - 8, fw = W / 2 - G.tm + 14 - ox, fh = G.py + G.ph + 10 - oy, at = (key, paint) => put(ctx, hudSprite(key, fw, fh, x => { x.translate(-ox, -oy); paint(x); }), ox, oy);
  at('frame' + side, x => hudFrame(x, G, col));
  // health: what was just lost, what can still be won back, what is left
  ctx.save(); barPath(ctx, bx, by, w, bh, sk); ctx.clip();
  if (rd > r) { ctx.fillStyle = f.hitstop > 0 ? '#fff' : '#E0150C'; barPath(ctx, bx + w * (1 - rd), by, w * rd, bh, sk); ctx.fill(); }
  if (f.grey > 0 && r > 0) put(ctx, hudSprite('grey', w + sk + 4, bh, (x, q, h) => hatch(x, w + 4, h)), bx + w * (1 - Math.min(1, (f.hp + f.grey) / f.maxHp)), by);
  if (r > 0) put(ctx, hudSprite('hp', w + sk + 16, bh, (x, q, h) => hudFill(x, w + 6, h, [0, '#FFD98A', .12, '#FFF0C4', .35, '#FFB347', .75, '#F47A1C', 1, '#A8430C'], '#FFF3D0', 'rgba(255,214,130,')), bx - 10 + w * (1 - r), by);
  ctx.restore();
  // super meter: cells already earned are bright, the growing one is dimmer
  ctx.save(); barPath(ctx, mx, my, mw, mh, msk); ctx.clip();
  const ms = hudSprite(full ? 'mfull' : 'meter', mw + 4, mh, (x, q, h) => { x.fillStyle = full ? vramp(x, 0, h, 0, '#fff', .5, '#E8FBFF', 1, '#8fdcff') : vramp(x, 0, h, 0, '#a5e4ff', .3, '#5CC8FF', 1, '#2F7DFF'); x.fillRect(0, 0, q, h); }), k3 = full ? mk : Math.min(mk, Math.floor(f.meter / 33) * .33), part = (a, b) => { const x0 = a * ms.c.width, x1 = b * ms.c.width; if (x1 - x0 >= 1) ctx.drawImage(ms.c, x0, 0, x1 - x0, ms.c.height, mx + a * ms.w, my, (b - a) * ms.w, ms.h); };
  part(0, k3); if (mk > k3) { ctx.globalAlpha = A * .6; part(k3, mk); ctx.globalAlpha = A; }
  if (full && !calm) put(ctx, hudSprite('sweep', 60, mh, (x, q, h) => { const s = x.createLinearGradient(0, 0, q, 0); s.addColorStop(0, 'rgba(47,125,255,0)'); s.addColorStop(.5, 'rgba(47,125,255,.75)'); s.addColorStop(1, 'rgba(47,125,255,0)'); x.fillStyle = s; x.fillRect(0, 0, q, h); }), mx - 60 + (mw + 60) * (t % 90) / 90, my);
  ctx.restore(); at('over' + side, x => hudOver(x, G, need));
  if (low) { ctx.globalAlpha = A * (calm ? 1 : 0.78 + .22 * Math.sin(t / 60 * Math.PI * 2)); put(ctx, hudSprite('low', w + 40, 24, x => { x.shadowColor = '#FF3B30'; x.shadowBlur = 8 * Render.px; x.fillStyle = '#FF3B30'; for (let i = 0; i < 2; i++) { barPath(x, 12 + sk, 11, w + 9, 1.8, .4); x.fill(); } }), bx - 17, by - 14); ctx.globalAlpha = A; }
  if (last && !calm) { ctx.fillStyle = '#FF7A3C'; for (let i = 0; i < 12; i++) { const u = (t * (.011 + (i * 7 % 5) * .002) + i * .618) % 1, ex = bx + w * (1 - r) + (i * .381 % 1) * w * Math.max(r, .2); ctx.globalAlpha = A * (1 - u); ctx.fillRect(ex + Math.sin(u * 5 + i) * 3, by - 4 - u * 17, 2.2 - u, 2.2 - u); } ctx.globalAlpha = A; }
  const jolt = f.hitstop > 0 && f.shakeT > 0 ? (t % 2 ? 3 : -3) : 0, hurt = low || HURT.has(f.state), im = hudBust(f, hurt ? 'hurt' : 'angry', G); if (im) put(ctx, im, G.px - 20 + jolt, G.y0 - 8);
  // rounds won
  const n = g.training || g.roundsToWin < 2 ? 0 : g.roundsToWin, ly = my + mh / 2 - G.ls / 2, lx = i => W / 2 - G.tm - 14 - G.ls / 2 - i * G.pitch;
  const lamps = n && hudSprite('lamps' + f.wins, n * G.pitch + 20, G.ls + 18, x => { for (let i = 0; i < n; i++) { x.save(); x.translate((n - 1 - i) * G.pitch, 0); hudLamp(x, G.ls, i < f.wins); x.restore(); } });
  if (lamps) { put(ctx, lamps, lx(n - 1) - 8, ly - 8); if (f.wins && g.phase === 'call' && g.pt < 20 && !calm) { ctx.globalCompositeOperation = 'lighter'; ctx.globalAlpha = A * (1 - g.pt / 20); for (let j = 0; j < 2; j++) put(ctx, hudSprite('flare', G.ls + 24, G.ls + 18, x => hudLamp(x, G.ls, true)), lx(f.wins - 1) - 8, ly - 8); ctx.globalCompositeOperation = 'source-over'; ctx.globalAlpha = A; } }
  // the fighter's own resource: cells only when touch buttons are showing
  const res = { gpt: ['RAM', f.ammo, 4, '#7CF2C0'], gemini: ['HEAT', f.heat, 3, ['#58D6FF', '#58D6FF', '#8C7BFF', '#F08BE0'][f.heat]], grok: ['WILD', f.wild, 3, '#BFE6EF'] }[f.id], ch = P ? 9 : 7, cw = ch * 1.75 + 5, pad = typeof Touch !== 'undefined' && Touch.visible; let off = bx + 2;
  if (res) { put(ctx, hudSprite('cells' + res[1] + res[3], res[2] * cw + 8, ch + 6, x => { for (let i = 0; i < res[2]; i++) { x.save(); x.translate(i * cw, 0); hudCell(x, ch, res[3], i < res[1]); x.restore(); } }), off - 3, G.ry - ch / 2 - 3); off += res[2] * cw + 4; }
  const resX = off; if (res && !pad) off += wordW(res[0], lab(13)) + 6;
  if (f.ocT > 0) { const ow = 84 * f.ocT / SIM.OC; put(ctx, hudSprite('ocbg', 96, ch + 6, x => { x.translate(3, 3); barPath(x, -1.5, -1.5, 87, ch + 3, ch * SLANT); x.fillStyle = 'rgba(9,7,12,.9)'; x.fill(); }), off - 3, G.ry - ch / 2 - 3); ctx.fillStyle = '#FF7A3C'; barPath(ctx, off, G.ry - ch / 2, ow, ch, ch * SLANT); ctx.fill(); ctx.fillStyle = '#FFD98A'; barPath(ctx, off + ch * SLANT * .7, G.ry - ch / 2, ow, 2, .4); ctx.fill(); }
  ctx.restore();
  // words
  const word = (s, size, c, x, y, plate) => { const q = hudWord(s, size, c, { end: R, plate }); put(ctx, q, X(x - 7, q.w), y - size * 1.14); };
  word(last ? 'LAST STAND' : f.def.name.toUpperCase(), G.ns, last ? '#FF8A4C' : '#E9E5DF', bx + 4, G.ny, 1);
  if (full && mx + mw + wordW('SUPER', lab(14)) < (n ? lx(n - 1) : W / 2 - G.tm)) word('SUPER', lab(14), '#A9E8FF', mx + mw + 9, my + mh / 2 + lab(14) * .42);
  if (res && !pad) word(res[0], lab(13), '#E9E5DF', resX, G.ry + lab(13) * .42, 1);
  if (!pad && !f.ocUsed && !(f.ocT > 0)) word('OVERCLOCK', lab(13), '#FFA25E', off, G.ry + lab(13) * .42, 1);
  ctx.restore();
}
function hudDigit(ch, hot) {
  return hudSprite('n' + ch + hot, 40, 60, x => {
    x.translate(20, 51); x.font = `400 46px ${FONT}`; x.textAlign = 'center'; x.lineJoin = 'round'; x.shadowColor = 'rgba(0,0,0,.7)'; x.shadowBlur = 5 * Render.px; x.strokeStyle = '#0d0b11'; x.lineWidth = 2.4; x.strokeText(ch, 0, 0); x.shadowBlur = 0;
    x.fillStyle = hot ? vramp(x, -40, 0, 0, '#FFF0C4', .25, '#FFD98A', .6, '#F47A1C', 1, '#E0150C') : vramp(x, -40, 0, 0, '#F4F1EC', .42, '#C9C5CF', .56, '#8D8894', 1, '#D9D5DE'); x.fillText(ch, 0, 0);
    grain(x, -20, -42, 40, 46, 'source-atop');
  });
}
function drawTimer(ctx, s, hot, t) {
  if (!Hud.a) return; const y = 8 + (Render.insT || 0) * .6 + 26, k = hot && !REDUCED_MOTION ? 1 + Math.max(0, 1 - (t % 60) / 14) * .1 : 1; ctx.save(); ctx.globalAlpha = Hud.a; ctx.translate(W / 2, y + Hud.dy);
  put(ctx, hudSprite('ell', 120, 64, (x, w, h) => { x.translate(w / 2, h / 2); x.scale(1, h / w); const g = x.createRadialGradient(0, 0, 0, 0, 0, w / 2); g.addColorStop(0, 'rgba(8,7,11,.62)'); g.addColorStop(.55, 'rgba(8,7,11,.42)'); g.addColorStop(1, 'rgba(8,7,11,0)'); x.fillStyle = g; x.fillRect(-w / 2, -w / 2, w, w); }), -60, -32); ctx.scale(k, k);
  if (s === '--') put(ctx, hudSprite('inf', 72, 44, x => { x.translate(36, 22); x.lineCap = 'round'; for (const [c, q] of [['#0d0b11', 9], [vramp(x, -12, 12, 0, '#F4F1EC', .55, '#8D8894', 1, '#D9D5DE'), 6]]) { x.strokeStyle = c; x.lineWidth = q; x.beginPath(); x.moveTo(0, 0); x.bezierCurveTo(9, -14, 25, -14, 25, 0); x.bezierCurveTo(25, 14, 9, 14, 0, 0); x.bezierCurveTo(-9, -14, -25, -14, -25, 0); x.bezierCurveTo(-25, 14, -9, 14, 0, 0); x.stroke(); } }), -36, -22);
  else for (let i = 0, q = 24, x0 = -(s.length - 1) * q / 2; i < s.length; i++) put(ctx, hudDigit(s[i], hot), x0 + i * q - 20, -31);
  ctx.restore();
}
// the blow goes through the letters: one jagged split from edge to edge, dark with a lit lower lip
function bigCrack(x, w, size) {
  const r = seededRng(19), P = [], n = 11; for (let i = 0; i <= n; i++) P.push([(i / n - .5) * w * 1.04, -size * (.25 + .34 * i / n) + (r() - .5) * size * .17 * (i % 2 ? 1 : -1)]);
  const line = (dy, half) => { x.beginPath(); P.forEach(([px, py], i) => x[i ? 'lineTo' : 'moveTo'](px, py + dy - half * (i % n ? 1 : .2))); for (let i = n; i >= 0; i--) x.lineTo(P[i][0] + size * .012, P[i][1] + dy + half * (i % n ? 1 : .2)); x.closePath(); x.fill(); };
  x.save(); x.globalCompositeOperation = 'source-atop'; x.fillStyle = 'rgba(255,244,214,.9)'; line(size * .014, size * .02); x.fillStyle = '#12090a'; line(0, size * .017);
  x.strokeStyle = '#12090a'; x.lineWidth = size * .012; for (const i of [2, 4, 7, 9]) { const [px, py] = P[i], s = i % 4 ? 1 : -1; x.beginPath(); x.moveTo(px, py); x.lineTo(px + size * (.05 + r() * .06), py + s * size * (.1 + r() * .08)); x.lineTo(px + size * .04, py + s * size * (.2 + r() * .1)); x.stroke(); } x.restore();
}
// twelve sparks thrown out from behind the letters, gone in a third of a second
function bigSparks(ctx, k, w, size, A) {
  const u = clamp((k - .05) / .7, 0, 1); if (u <= 0 || u >= 1) return; const r = seededRng(5), e = 1 - (1 - u) ** 3; ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) { const a = (i + r()) / 12 * Math.PI * 2, d = .75 + r() * .8, c = Math.cos(a), q = Math.sin(a), x0 = c * w * .8, y0 = q * size * .3, L = (1 - u) * size * .42, x = x0 + c * d * size * 1.25 * e, y = y0 + q * d * size * .75 * e + u * u * size * .22; ctx.globalAlpha = A * (1 - u); ctx.strokeStyle = i % 3 ? '#FFB347' : '#FFF0C4'; ctx.lineWidth = 5.5 * (1 - u) + .8; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x - c * L, y - q * L * .6); ctx.stroke(); } ctx.restore();
}
// combo counter on a strip of smoked steel that comes in from the edge: the number, HITS and the rank beside it, the damage so far under it
// c: { n, t, dmg, pop } from the fight; on: how far the bars are in. On a phone held sideways it sits higher, clear of the buttons
function hudCombo(ctx, c, side, on = 1) {
  if (c.t <= 0 || c.n < 2 || on <= 0) return; const rank = COMBO_RANKS.find(q => c.n >= q[0]), x = 26 + ((side ? Render.insR : Render.insL) || 0), y = (Render.portrait ? 170 : typeof Touch !== 'undefined' && Touch.visible ? 151 : 172) + (Render.insT || 0) * .6, R = side === 1, u = clamp(c.t / 14, 0, 1), word = rank && rank[1], a = lab(20), b = lab(24), s = 58 + Math.min(14, c.n), dmg = c.t < 85 && c.dmg > 0, X = d => R ? W - x - d : x + d, al = { align: R ? 'right' : 'left' }, pop = REDUCED_MOTION ? 1 : 1 + c.pop / 8 * .22, h = s * 1.06 + 44;
  ctx.save(); ctx.globalAlpha *= u * on; if (!REDUCED_MOTION) ctx.translate((R ? 1 : -1) * (1 - Ease.outCubic(u)) * 40, 0);
  const p = hudSprite('combo' + R, 340, 128, (q, w, hh) => { if (R) { q.translate(w, 0); q.scale(-1, 1); } const g = q.createLinearGradient(0, 0, w, 0); g.addColorStop(0, 'rgba(13,11,17,.1)'); g.addColorStop(.08, 'rgba(13,11,17,.74)'); g.addColorStop(.5, 'rgba(13,11,17,.56)'); g.addColorStop(1, 'rgba(13,11,17,0)'); q.fillStyle = g; q.fillRect(0, 0, w, hh); q.globalCompositeOperation = 'source-atop'; grain(q, 0, 0, w, hh, 'source-atop'); const e = q.createLinearGradient(0, 0, w * .8, 0); e.addColorStop(0, 'rgba(255,232,200,.05)'); e.addColorStop(.1, 'rgba(255,232,200,.5)'); e.addColorStop(1, 'rgba(255,232,200,0)'); q.fillStyle = e; q.fillRect(0, 0, w, 1.2); q.globalCompositeOperation = 'destination-in'; q.fillStyle = vramp(q, 0, hh, 0, '#000', .6, '#000', 1, 'rgba(0,0,0,0)'); q.fillRect(0, 0, w, hh); });
  ctx.drawImage(p.c, R ? W - x + 26 - 340 : x - 26, y - s * .98, 340, dmg ? h + 12 : h - 10);
  ctx.save(); ctx.translate(X(0), y); ctx.scale(pop, pop); disp(ctx, String(c.n), 0, 0, s, c.pop > 5 ? '#fff0c4' : '#fff', al); ctx.restore();
  ctx.font = `400 ${s}px ${FONT}`; const nw = ctx.measureText(String(c.n)).width + 15; disp(ctx, 'HITS', X(nw), y, a, '#f2efe9', al); if (word) disp(ctx, word, X(nw + a * .2), y - a * 1.3, b, rank[2], al);
  if (dmg) disp(ctx, c.dmg + ' damage', X(0), y + a * 1.2, a, '#ffc247', { ...al, font: 'ui' }); ctx.restore();
}
// a round call or a result slammed onto the glass: brushed steel or hot metal, its light behind it, no box
function bigText(ctx, s, k, o = {}) {
  const inn = clamp(k / .12, 0, 1), e = Ease.outCubic(inn), out = k > .86 ? clamp((1 - k) / .14, 0, 1) : 1, hold = clamp((k - .12) / .74, 0, 1), size = Math.min(o.size || 120, W * (o.fit || .8) / (s.length * .46)), y = o.y || H * .46, hot = o.text === '#FFD02E' || o.hot, dim = o.text && o.text !== '#fff' && !hot, key = ['big', s, size, o.col, o.text].join();
  if (!Hud.map.has(key)) for (const q of Hud.map.keys()) if (q.startsWith('big')) Hud.map.delete(q); // only the one being shown is kept
  const sp = hudSprite(key, s.length * size * .5 + size * 1.2, size * 2, (x, w, h) => {
    x.translate(w / 2, h / 2 + size * .4); x.transform(1, 0, -.14, 1, 0, 0); x.font = `400 ${size}px ${FONT}`; x.textAlign = 'center'; x.lineJoin = 'round';
    x.save(); x.globalAlpha = .45; x.shadowColor = o.col || '#FFC247'; x.shadowBlur = size * .17 * Render.px; x.fillStyle = o.col || '#FFC247'; x.fillText(s, 0, 0); x.fillText(s, 0, 0); x.restore();
    x.save(); x.shadowColor = 'rgba(0,0,0,.8)'; x.shadowBlur = size * .1 * Render.px; x.shadowOffsetY = size * .03 * Render.px; x.strokeStyle = '#0d0b11'; x.lineWidth = size * .06; x.strokeText(s, 0, 0); x.restore();
    const top = -size * .86; x.fillStyle = '#fff'; x.fillText(s, 0, -Math.max(1, size * .014)); x.fillStyle = hot ? vramp(x, top, 0, 0, '#FFF0C4', .3, '#FFC247', .62, '#F47A1C', 1, '#C2200E') : dim ? vramp(x, top, 0, 0, '#a9a4b2', .5, '#6f6a78', 1, '#8d8894') : vramp(x, top, 0, 0, '#ffffff', .4, '#d6d2dc', .54, '#8d8894', .6, '#a5a0ac', 1, '#eeebf0'); x.fillText(s, 0, 0);
    if (/K\.O\.$/.test(s)) bigCrack(x, x.measureText(s).width, size);
    x.transform(1, 0, .14, 1, 0, 0); grain(x, -w / 2, -size, w, size * 1.1, 'source-atop');
  });
  const A = ctx.globalAlpha; ctx.save(); ctx.translate(W / 2, y);
  if (o.band !== false) { ctx.globalAlpha = A * Math.min(inn, out) * .8; const g = hudSprite('bigell', 200, 100, (x, w, h) => { x.translate(w / 2, h / 2); x.scale(1, h / w); const q = x.createRadialGradient(0, 0, 0, 0, 0, w / 2); q.addColorStop(0, 'rgba(8,7,11,.75)'); q.addColorStop(.5, 'rgba(8,7,11,.45)'); q.addColorStop(1, 'rgba(8,7,11,0)'); x.fillStyle = q; x.fillRect(-w / 2, -w / 2, w, w); }), bw = Math.min(W * 1.1, sp.w * 1.35); ctx.drawImage(g.c, -bw / 2, -size * .95, bw, size * 1.9); }
  if (s === 'FIGHT!' && !REDUCED_MOTION && Settings.flashes) bigSparks(ctx, k, sp.w * .36, size, A);
  const sc = lerp(1.7, 1, e) * (1 + hold * .04), sx = 1 + (1 - out) * .35; ctx.scale(sc * sx, sc);
  if (inn < 1 && !REDUCED_MOTION) for (let i = 1; i < 4; i++) { ctx.globalAlpha = A * inn * .18; put(ctx, sp, -sp.w / 2 - i * 16 * (1 - e), -sp.h / 2); put(ctx, sp, -sp.w / 2 + i * 16 * (1 - e), -sp.h / 2); }
  ctx.globalAlpha = A * clamp(Math.min(inn * 2, out * 1.5), 0, 1); put(ctx, sp, -sp.w / 2, -sp.h / 2); ctx.restore();
}
