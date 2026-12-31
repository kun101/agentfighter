'use strict';
// ---------- On-screen fight controls ----------
// A floating stick (it appears under your thumb) and a cluster of round buttons. One handler tracks every finger
// by hit-testing, so a thumb can roll from one button to the next without lifting, as on a real arcade panel.
// Landscape: overlaid on the lower corners. Portrait: laid out on a control deck under the picture.
const Touch = (() => {
  if (typeof document === 'undefined' || !document.body) return { show() {}, hide() {}, layout() {}, update() {}, get visible() { return false; } };
  const root = document.getElementById('pad');
  // positions are in units of button size, measured from the bottom-right corner of the cluster (x left, y up)
  const BTN = [
    { b: 'lp', label: 'Punch', x: 1.75, y: .62, r: .62, icon: 'punch' },
    { b: 'lk', label: 'Kick', x: .6, y: 1.05, r: .54, icon: 'kick' },
    { b: 'hp', label: 'Heavy', x: 1.45, y: 1.88, r: .54, icon: 'heavy' },
    { b: 'sp', label: 'Special', x: 2.68, y: 1.62, r: .54, icon: 'special' },
    { b: 'gd', label: 'Guard', x: 2.98, y: .48, r: .5, icon: 'guard' },
    { b: 'su', label: 'Super', x: .56, y: 2.3, r: .54, icon: 'super' },
  ];
  const ICON = {
    punch: '<path d="M5 11V8.6a1.7 1.7 0 0 1 3.4 0V8a1.7 1.7 0 0 1 3.4 0v.3a1.7 1.7 0 0 1 3.4 0v.7a1.6 1.6 0 0 1 3.2.2V14c0 3.3-2.2 5.5-5.6 5.5h-1.6C7.600 19.500 5 17.300 5 14z"/>',
    kick: '<path d="M7 3.500h5.500l-.4 7.200c2 1.700 5.600 2.300 7 4 .8 1 .7 3.800.7 3.800H5.800z"/>',
    heavy: '<path d="M12 1.800l2.300 5.300 5.300-2.200-2 5.400 5 2.600-5.400 2 1.400 5.600-5-2.700L10.600 22l-1.500-5.200-5.800.8 3.200-4.800-4.300-3.700 5.700-.5-.3-5.700z"/>',
    special: '<path d="M13.500 1.500L4.500 13.500h6L9 22.500l10-13h-6.500z"/>',
    guard: '<path d="M12 2l8 3v6.500c0 5-3.400 8.700-8 10.500-4.600-1.800-8-5.500-8-10.500V5z"/>',
    super: '<path d="M12 1.500l3 7 7.500.6-5.700 5 1.800 7.400L12 17.500l-6.600 4 1.800-7.400-5.700-5 7.500-.6z"/>',
  };
  root.innerHTML = '<div class="stick" aria-hidden="true"><i class="nub"></i><b class="u"></b><b class="d"></b><b class="l"></b><b class="r"></b></div>' +
    BTN.map(b => `<div class="pb pb-${b.b}" data-b="${b.b}"><svg viewBox="0 0 24 24">${ICON[b.icon]}</svg><span>${b.label}</span></div>`).join('');
  const stick = root.querySelector('.stick'), nub = root.querySelector('.nub');
  const els = BTN.map(b => root.querySelector('.pb-' + b.b));
  let geo = [], home = { x: 0, y: 0 }, R = 60, S = 80, shown = false, superOn = null;
  const fingers = new Map(); // pointerId -> {kind:'stick'|'btn', b}
  let sx = 0, sy = 0, lastDirs = '';

  function layout(v) {
    const small = Math.min(v.vw, v.vh), k = [.86, 1, 1.16][Settings.padSize] || 1;
    S = v.portrait ? clamp(v.vw * .176, 58, 104) * Math.min(k, 1.04) : clamp(small * .192, 56, 100) * k; // button unit
    R = S * .78;
    const pad = v.portrait ? 18 : 16;
    const right = v.vw - v.sr - pad, bottom = v.vh - v.sb - pad;
    // portrait: centre the controls in the deck, where thumbs rest
    const deckTop = v.gameBottom, cy = v.portrait ? clamp(deckTop + (v.vh - v.sb - deckTop) * .5 + S * 1.45, 0, bottom) : bottom;
    geo = BTN.map(b => ({ b: b.b, x: right - b.x * S, y: cy - b.y * S, r: b.r * S * .94 }));
    geo.forEach((g, i) => { const e = els[i]; e.style.width = e.style.height = g.r * 2 + 'px'; e.style.transform = `translate(${g.x - g.r}px,${g.y - g.r}px)`; });
    home = { x: v.sl + pad + R * 1.18, y: v.portrait ? cy - S * 1.35 : bottom - R * 1.12 };
    stick.style.width = stick.style.height = R * 2 + 'px';
    place(home.x, home.y);
    root.style.setProperty('--pad-a', v.portrait ? 1 : Settings.padAlpha);
    root.classList.toggle('portrait', v.portrait);
  }
  function place(x, y) { sx = x; sy = y; stick.style.transform = `translate(${x - R}px,${y - R}px)`; }
  function steer(x, y) {
    let dx = x - sx, dy = y - sy; const d = Math.hypot(dx, dy);
    if (d > R * 1.25) { place(x - dx / d * R * 1.25, y - dy / d * R * 1.25); dx = x - sx; dy = y - sy; } // the stick follows a wandering thumb
    const c = Math.min(d, R * .62) / (d || 1);
    nub.style.transform = `translate(${dx * c}px,${dy * c}px)`;
    let dirs = [];
    if (d > R * .26) {
      // wide left/right zones, narrower up, so walking never turns into an accidental jump
      const a = Math.atan2(-dy, dx) / D2R, up = a > 0, q = Math.abs(a), side = q < 90 ? 'right' : 'left', off = q < 90 ? q : 180 - q;
      if (up) dirs = off < 36 ? [side] : off < 68 ? [side, 'up'] : ['up'];
      else dirs = off < 26 ? [side] : off < 64 ? [side, 'down'] : ['down'];
    }
    const k = dirs.join();
    if (k !== lastDirs) {
      lastDirs = k; Input.stick(dirs);
      for (const [c2, d2] of [['u', 'up'], ['d', 'down'], ['l', 'left'], ['r', 'right']]) stick.classList.toggle('on-' + c2, dirs.includes(d2));
    }
  }
  function hit(x, y) {
    let best = null, bd = 1e9;
    for (const g of geo) { if (g.b === 'su' && !superOn) continue; const d = Math.hypot(x - g.x, y - g.y) / g.r; if (d < 1.32 && d < bd) { bd = d; best = g.b; } }
    return best;
  }
  function setBtn(f, b) {
    if (f.b === b) return;
    if (f.b && ![...fingers.values()].some(o => o !== f && o.b === f.b)) { Input.touch(f.b, false); els[BTN.findIndex(q => q.b === f.b)].classList.remove('on'); }
    f.b = b;
    if (b) { Input.touch(b, true); els[BTN.findIndex(q => q.b === b)].classList.add('on'); buzz(8); }
  }
  root.addEventListener('pointerdown', e => {
    e.preventDefault();
    try { root.setPointerCapture(e.pointerId); } catch (err) { /* synthetic events */ }
    const b = hit(e.clientX, e.clientY);
    if (b) { const f = { kind: 'btn', b: null }; fingers.set(e.pointerId, f); setBtn(f, b); return; }
    if (e.clientX < innerWidth * .5 && ![...fingers.values()].some(f => f.kind === 'stick')) {
      fingers.set(e.pointerId, { kind: 'stick' });
      place(clamp(e.clientX, R * .8, innerWidth * .5), clamp(e.clientY, R, innerHeight - R * .7));
      stick.classList.add('live'); steer(e.clientX, e.clientY);
    } else if (!Touch.fighting) Input.tap('confirm'); // tap anywhere to skip an intro
  });
  root.addEventListener('pointermove', e => {
    const f = fingers.get(e.pointerId); if (!f) return;
    if (f.kind === 'stick') steer(e.clientX, e.clientY); else setBtn(f, hit(e.clientX, e.clientY));
  });
  const end = e => {
    const f = fingers.get(e.pointerId); if (!f) return;
    if (f.kind === 'stick') { nub.style.transform = ''; stick.classList.remove('live'); lastDirs = 'x'; steer(sx, sy); place(home.x, home.y); if (!Touch.fighting) Input.tap('confirm'); }
    else setBtn(f, null);
    fingers.delete(e.pointerId);
  };
  for (const n of ['pointerup', 'pointercancel', 'lostpointercapture']) root.addEventListener(n, end);
  // iOS: stop the magnifier, double-tap zoom and page bounce while fighting
  for (const n of ['touchstart', 'touchmove', 'contextmenu', 'gesturestart']) root.addEventListener(n, e => e.preventDefault(), { passive: false });

  return {
    fighting: false,
    get visible() { return shown; },
    layout,
    show() { if (shown) return; shown = true; root.hidden = false; superOn = null; },
    hide() { if (!shown) return; shown = false; root.hidden = true; for (const f of fingers.values()) if (f.kind === 'btn') setBtn(f, null); fingers.clear(); Input.releaseTouch(); nub.style.transform = ''; lastDirs = ''; },
    // called every frame of a fight: the Super button only exists while it can be used
    update(f) {
      const on = f.meter >= f.mods.superCost;
      if (on !== superOn) { superOn = on; els[5].classList.toggle('ready', on); }
    },
    // the tutorial points at a control
    hint(b) { els.forEach((e, i) => e.classList.toggle('hint', BTN[i].b === b)); stick.classList.toggle('hint', b === 'stick'); },
  };
})();
function buzz(ms) { if (Settings.haptics && typeof navigator !== 'undefined' && navigator.vibrate && Input.device === 'touch') try { navigator.vibrate(ms); } catch (e) { /* unsupported */ } }
