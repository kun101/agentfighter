'use strict';
// ---------- Keyboard + gamepad + touch input → logical buttons ----------
const Input = (() => {
  const KEYMAP = {
    ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right',
    KeyU: 'lp', KeyZ: 'lp', KeyI: 'hp', KeyX: 'hp', KeyJ: 'lk', KeyC: 'lk', KeyK: 'hk', KeyV: 'hk',
    KeyL: 'sp', KeyB: 'sp', KeyO: 'su', ShiftLeft: 'sp', ShiftRight: 'sp', KeyG: 'gd', KeyN: 'gd', Semicolon: 'gd',
    Enter: 'start', NumpadEnter: 'start', KeyP: 'start', Escape: 'back', Backspace: 'back', Space: 'confirm',
    KeyF: 'fullscreen', KeyH: 'hitbox', KeyM: 'mute', KeyR: 'reset',
  };
  const PADMAP = { 0: ['lk', 'padA'], 1: ['hk', 'padB'], 2: ['lp'], 3: ['hp'], 4: ['gd'], 5: ['sp'], 6: ['gd'], 7: ['su'], 8: ['back'], 9: ['start'], 12: ['up'], 13: ['down'], 14: ['left'], 15: ['right'] };
  // two people on one keyboard: player one keeps WASD and the letters, player two gets the arrows and the number pad (or the keys beside Enter)
  const KEYS2 = { ArrowUp: 'up', ArrowDown: 'down', ArrowLeft: 'left', ArrowRight: 'right', Numpad4: 'lp', Numpad5: 'hp', Numpad1: 'lk', Numpad2: 'hk', Numpad6: 'sp', Numpad3: 'gd', Numpad0: 'su', NumpadAdd: 'su',
    BracketLeft: 'lp', BracketRight: 'hp', Semicolon: 'lk', Quote: 'hk', Backslash: 'sp', Period: 'gd', Slash: 'su' };
  const side = [new Set(), new Set()], sidePrev = [new Set(), new Set()]; let split = false;
  const tapCodes = new Set();
  const FIGHT = ['lp', 'hp', 'lk', 'hk', 'sp', 'gd', 'su'];
  const keysDown = new Set();
  const touchDown = new Set(); // logical buttons held on the on-screen pad
  const tapped = new Set();
  let held = new Set(), prev = new Set(), pressed = new Set();
  let padConnected = false, lastDevice = 'keyboard';
  const repeat = { x: 0, y: 0, tx: 0, ty: 0 };

  if (typeof window !== 'undefined') {
    window.addEventListener('keydown', e => {
      const b = split && KEYS2[e.code] || KEYMAP[e.code];
      if (b) {
        if (!e.repeat) { tapped.add(b); tapCodes.add(e.code); }
        keysDown.add(e.code);
        lastDevice = 'keyboard';
        if (e.code !== 'F11' && !(e.ctrlKey || e.metaKey)) e.preventDefault();
      }
      if (typeof Sound !== 'undefined') Sound.init();
    });
    // browsers only let audio start from a real gesture; which event counts differs per platform
    for (const ev of ['pointerdown', 'pointerup', 'touchend', 'click']) window.addEventListener(ev, e => {
      if (typeof Sound !== 'undefined') Sound.init();
      if (e.pointerType) lastDevice = e.pointerType === 'mouse' ? (lastDevice === 'touch' ? 'keyboard' : lastDevice) : 'touch';
    }, { passive: true });
    window.addEventListener('keyup', e => {
      keysDown.delete(e.code);
    });
    window.addEventListener('blur', () => { keysDown.clear(); touchDown.clear(); });
    window.addEventListener('gamepadconnected', () => { padConnected = true; });
  }

  function poll() {
    prev = held;
    held = new Set(); const heldAll = held;
    const nx = [new Set(), new Set()];
    for (const c of [...keysDown, ...tapCodes]) { const two = split && KEYS2[c], b = two || KEYMAP[c] || c; if (keysDown.has(c)) held.add(b); if (split) nx[two ? 1 : 0].add(b); }
    tapCodes.clear();
    for (const b of touchDown) { held.add(b); nx[0].add(b); }
    // gamepads
    let pads = [];
    try { pads = (navigator.getGamepads && navigator.getGamepads()) || []; } catch (e) { pads = []; }
    const live = [...pads].filter(p => p && p.connected);
    for (const p of live) {
      const me = nx[live.length > 1 ? Math.min(1, live.indexOf(p)) : 1], held = { add(b) { heldAll.add(b); me.add(b); } }; // one pad: it belongs to player two

      padConnected = true;
      p.buttons.forEach((btn, i) => {
        if ((btn.pressed || btn.value > 0.5) && PADMAP[i]) { PADMAP[i].forEach(b => held.add(b)); lastDevice = 'gamepad'; }
      });
      const ax = p.axes[0] || 0, ay = p.axes[1] || 0;
      if (ax < -0.5) held.add('left');
      if (ax > 0.5) held.add('right');
      if (ay < -0.5) held.add('up');
      if (ay > 0.5) held.add('down');
      if (Math.abs(ax) > .5 || Math.abs(ay) > .5) lastDevice = 'gamepad';
    }
    // a key tapped and released between two frames still counts as held for this frame
    for (const b of tapped) held.add(b);
    for (const i of [0, 1]) { sidePrev[i] = side[i]; side[i] = nx[i]; }
    pressed = new Set();
    for (const b of held) if (!prev.has(b)) pressed.add(b);
    for (const b of tapped) pressed.add(b);
    tapped.clear();
    // menu repeat
    const x = (held.has('right') ? 1 : 0) - (held.has('left') ? 1 : 0);
    const y = (held.has('down') ? 1 : 0) - (held.has('up') ? 1 : 0);
    repeat.x = 0; repeat.y = 0;
    if (x !== 0) { if (pressed.has('left') || pressed.has('right')) { repeat.x = x; repeat.tx = 0; } else if (++repeat.tx > 16 && repeat.tx % 5 === 0) repeat.x = x; } else repeat.tx = 0;
    if (y !== 0) { if (pressed.has('up') || pressed.has('down')) { repeat.y = y; repeat.ty = 0; } else if (++repeat.ty > 16 && repeat.ty % 5 === 0) repeat.y = y; } else repeat.ty = 0;
  }

  return {
    poll,
    held: b => held.has(b),
    pressed: b => pressed.has(b),
    any: () => pressed.size > 0,
    menuX: () => repeat.x,
    menuY: () => repeat.y,
    confirm: () => pressed.has('start') || pressed.has('confirm') || pressed.has('lp') || pressed.has('lk') || pressed.has('padA'),
    back: () => pressed.has('back') || pressed.has('padB'),
    get device() { return lastDevice; },
    get padConnected() { return padConnected; },
    // on-screen pad
    touch(b, down) { lastDevice = 'touch'; if (down) { if (!touchDown.has(b)) tapped.add(b); touchDown.add(b); } else touchDown.delete(b); },
    // the stick sets all four directions at once so diagonals never pass through neutral
    stick(dirs) { for (const d of ['up', 'down', 'left', 'right']) { if (dirs.includes(d)) touchDown.add(d); else touchDown.delete(d); } },
    releaseTouch() { touchDown.clear(); },
    tap(b) { tapped.add(b); },
    // simulate (used by tests)
    _inject(b, down) { if (down) { keysDown.add(b); tapped.add(b); } else keysDown.delete(b); },
    // give each player their own controls (or merge everything again)
    split(on) { split = !!on; side[0] = new Set(); side[1] = new Set(); },
    get isSplit() { return split; },
    // raw fighting state: who = -1 everything together, 0 or 1 one side of a shared machine
    fightState(who) {
      const h = who >= 0 ? side[who] : held, was = b => who >= 0 ? sidePrev[who].has(b) : !pressed.has(b);
      return { up: h.has('up'), down: h.has('down'), left: h.has('left'), right: h.has('right'), press: Object.fromEntries(FIGHT.map(b => [b, who >= 0 ? h.has(b) && !was(b) : pressed.has(b)])), hold: Object.fromEntries(FIGHT.map(b => [b, h.has(b)])) };
    },
  };
})();
