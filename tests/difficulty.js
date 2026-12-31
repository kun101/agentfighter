// Win rate of a button-mashing novice against each CPU level.
// Usage: node tests/difficulty.js [matches] [assist]
'use strict';
const { api, ctx } = require('./load');
// Novice policy: holds random directions, mashes buttons, sometimes blocks, occasionally does a special via SP.
function novice(sc, f, st, skill) {
  if (st.t-- <= 0) { st.t = 8 + Math.floor(Math.random() * 25); const r = Math.random();
    st.dir = r < .35 ? 6 : r < .5 ? 4 : r < .6 ? 1 : r < .7 ? 2 : r < .78 ? 9 : r < .82 ? 8 : 5; }
  const press = {};
  if (Math.random() < 0.09) press[['lp','hp','lk','hk'][Math.floor(Math.random()*4)]] = true;
  if (Math.random() < 0.012 * skill) press.sp = true;
  // basic blocking reflex for skilled novices
  let dir = st.dir;
  const o = f.opp;
  if (skill > 1 && o.state === 'attack' && Math.random() < 0.35) dir = 4;
  return { dir, press, hold: {}, assist: ASSIST };
}
const levels = [0, 1, 2, 3];
const N = +process.argv[2] || 30, ASSIST = process.argv[3] === 'assist';
for (const skill of [1, 2]) {
  const line = [];
  for (const lv of levels) {
    let wins = 0, rounds = 0;
    for (let i = 0; i < N; i++) {
      const a = api.ROSTER[i % 6], b = api.ROSTER[(i * 3 + 1) % 6];
      let ended = null;
      const sc = new api.FightScene(a, b, b.stage, { mode: 'versus', headless: true, level: lv, onEnd: info => { ended = info; } });
      const st = { t: 0, dir: 5 };
      sc.humanIntent = f => novice(sc, f, st, skill);
      for (let k = 0; k < 60 * 400 && !ended; k++) sc.update();
      if (ended && ended.result === 'win') wins++;
      rounds += sc.fighters[0].wins;
    }
    line.push(`${['EASY','NORMAL','HARD','BRUTAL'][lv]} ${Math.round(100*wins/N)}% (rounds won ${(rounds/N).toFixed(2)})`);
  }
  console.log(`novice skill ${skill}: ` + line.join(' | '));
}
