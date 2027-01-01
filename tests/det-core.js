// Shared by Node and real browsers: plays seeded matches from random but valid inputs and fingerprints every frame.
// detRun(api, from, to, o) -> { hashes, errors, frames }. o.rewind: save, run on 8 frames, load, and check the replay matches.
function detRun(api, from, to, o) {
  o = o || {}; const { FightScene, ROSTER, RuleRng, packInput, saveSim, loadSim, hashSim, Game } = api, hashes = [], errors = []; let frames = 0;
  const BT = ['lp', 'hp', 'lk', 'hk', 'sp', 'gd', 'su'], DIRS = [5, 5, 5, 6, 6, 6, 4, 4, 2, 1, 3, 8, 9, 7];
  for (let n = from; n < to; n++) {
    const r = new RuleRng(n * 7919 + 13), a = ROSTER[n % 6], b = ROSTER[Math.floor(n / 6) % 6]; let end = null, h = 2166136261;
    const g = new FightScene(a, b, 'library', { mode: 'versus', headless: true, two: true, seed: n + 1, rounds: 1, timer: 30, quick: true, onEnd: i => { end = i; } }); Game.scene = g;
    const st = [0, 1].map(() => ({ dir: 5, dt: 0, hold: {} }));
    const word = i => { // hold a direction for a while, press and release buttons like a person mashing
      const s = st[i], press = {}; if (--s.dt <= 0) { s.dir = r.pick(DIRS); s.dt = r.int(2, 18); }
      for (const q of BT) { if (s.hold[q]) { if (r.chance(.25)) s.hold[q] = false; } else if (r.chance(q === 'su' ? .01 : q === 'gd' ? .03 : .045)) { s.hold[q] = true; press[q] = true; } }
      return packInput({ dir: s.dir, press, hold: s.hold, assist: n % 2 === i }, g.fighters[i].facing);
    };
    const live = () => { if (g.slow > 0) { g.slow--; if (g.slow > 56 ? g.slow % 4 : g.slow % 2) { g.camera(); return false; } } return true; }; // the same K.O. slow motion the game uses
    let back = null, tape = [], left = 0;
    for (let f = 0; f < 4000 && !end; f++) {
      if (!live()) continue;
      const w = [word(0), word(1)];
      const dice = r.chance(.01); if (o.rewind && left === 0 && dice) { back = saveSim(g); tape = []; left = 8; }
      g.simStep(w); frames++; const q = end ? 0 : hashSim(g); h = Math.imul(h ^ q, 16777619) >>> 0;
      if (left > 0) { tape.push([w, q]); if (--left === 0 && !end) { const now = saveSim(g); loadSim(g, back); for (let i = 0; i < tape.length; i++) { if (i) while (!live()); g.simStep(tape[i][0]); const z = hashSim(g); if (z !== tape[i][1]) { errors.push('match ' + n + ' frame ' + (f - 7 + i) + ' differs after a rewind'); break; } } loadSim(g, now); } }
    }
    hashes.push(h);
  }
  return { hashes, errors, frames };
}
if (typeof module !== 'undefined') module.exports = { detRun };
