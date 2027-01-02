# Requests from the audio builder
1. **tests/audio.js** (spec asks for it, `tests/` is not on my list): copy `/home/user/work3d/audio_samples/audio_test.js` to `tests/audio.js` and add ` && node tests/audio.js` to `test` in package.json. Passes today (about 2.5 minutes). `--samples <folder>` writes the WAVs again.
2. **sw.js**: `sfxbank` is added to CORE. Whoever ships the build should bump `CACHE` once for everybody's changes; I left it alone.
3. **js/rig.js / fighter.js walk owners**: footstep sounds follow your walk cycles through `plants()` in `js/audio.js` (cycle length from `walkCycle`, foot-down moments per mode: box, step, suri, waddle, arm, run x1.7, all from `f.t`). If you change when a foot lands, change that function or tell me.
4. Anyone adding a sound call in the rules: use `Sound.hit / block / armour / fall / wall / land(fighter, ...)`, not `Sound.play('heavy')`. Whooshes, cloth, steps, breath and settling come by themselves from `Sound.watch`.
