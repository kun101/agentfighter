# Tech Fighter: Battle of the Bots

A fast fighting game starring six chatbot parodies: real-time 3D fighters and arenas, fought on a 2D plane. It runs in any modern browser on phones, tablets and computers, works offline, and fits in one file.

The fighters are sculpted, skinned 3D models, and each arena is a path-traced set split into depth layers. Sound effects and music are synthesized while you play; the announcer and the fighters' shouts are recorded clips. The game is 3D only and needs WebGL 2, which current versions of Chrome, Edge, Firefox and Safari have; without it the page says what to do.

## Play

- **One file:** open `dist/TechFighter.html`. It needs no internet connection.
- **On a phone:** host this folder on any static web host with HTTPS, open the address, then use "Add to Home Screen". It then opens full screen and works offline.
- **From source:** open `index.html`, or run `npm run serve` and visit http://127.0.0.1:8765.

Phones work both ways up. Upright, the fight sits above a control deck. Sideways, the fight fills the screen with the controls over it.

## Controls

| Action | Touch | Keyboard (player 1) | Player 2 on the same keyboard | Gamepad |
|---|---|---|---|---|
| Move, jump, crouch | Stick | WASD (or arrows with one player) | Arrows | D-pad or left stick |
| Light punch / heavy punch | Punch / Heavy | U / I | Numpad 4 / 5 | X / Y |
| Light kick / heavy kick | Kick / Big kick | J / K | Numpad 1 / 2 | A / B |
| Special | Special | L | Numpad 6 | RB |
| Super | Super | O | Numpad 0 | RT |
| Guard | Guard | G | Numpad 3 | LB or LT |
| Throw | Press Guard, slide to Punch | G + U | Numpad 3 + 4 | Guard + X |
| Signature move | Press Guard, slide to Special | G + J | Numpad 3 + 1 | Guard + A |
| Overclock | Overclock | G + O | Numpad 3 + 0 | Guard + RT |
| Pause | Pause button | Esc or Enter | | Start |

Player 2 can use `[ ] ; ' \ . /` on keyboards without a number pad, or a gamepad.

**Specials:** Special alone, with forward, or with back. The motions work too and hit harder.

## How fights work

- **Strings.** Each fighter has set strings, listed with their frame data type on the fighter's How to play page. Auto-combo (on by default for touch) plays them by tapping Punch.
- **Highs, mids, lows.** Highs miss a crouching opponent, mids must be guarded standing, lows crouching. Guard with the button or by holding away.
- **Turns.** Every move is safe or unsafe when guarded. Guard something unsafe and your fastest attack lands for a punish.
- **Launch and juggle.** Down with Heavy launches. Keep them up, spin them once with forward and Big kick, and finish at the wall. Damage scales down as a combo grows.
- **Getting around.** Dash, run, backdash, hop, and slip past a straight attack.
- **Perfect Guard.** Press Guard just before a hit lands: no damage and you move first.
- **Throws** beat guarding. Press an attack right away to break one.
- **Meter.** Three bars. One bar makes a special EX, all three are a Super.
- **Grey health.** Damage taken while guarding or through armour comes back if you land hits.
- **Overclock**, once a round: eight seconds of extra damage, and grey health returns.
- **Last Stand.** Under a quarter health, one Super is free.
- **Signature moves and resources.** Jipity stores tokens, Gemi builds heat, Grokium goes wild. Each fighter plays by a rule nobody else has.

Training shows frame data and hitboxes, and the dummy can guard, jump, attack or repeat what you record. The last eight matches are kept as replays.

## Roster

Six fighters, one fighting-game archetype each, with their own body, stance, personality, frame data and CPU behaviour.

| Fighter | Archetype | Body & style |
|---|---|---|
| **Clawdius**: The Thoughtful Spark | Shoto / all-rounder | hooded mystic with an orange asterisk halo, glowing eyes in a dark hood, orange scarf, cream cloak, gold bead belt; open-palm karate, glowing document blasts |
| **Jipity**: The Know-It-All | Zoner / keep-away | fuzzy yellow plush triangle in round glasses and a bow tie, black limbs, white fists, yellow sneakers; long pokes, token streams, teleport |
| **Gemi**: The Twin Star | Rushdown / speedster | head of multicoloured fire, a rainbow star burning on the chest, white war vest, spiked pauldrons and gauntlets; fast taekwondo kicks |
| **Grokium**: The Unfiltered | Brawler / mixups | street ninja with a glossy black ball head and orbit ring, white scarf, striped pants, high-tops; haymakers, big boot, overhead knee |
| **SeekDeep**: The Leviathan | Grappler / big body | blue whale karateka in a torn gi, purple belt and red gloves; heavy karate, whale spirit blast, Deep Dive Slam |
| **Musie**: The Cuddly Colossus | Unorthodox / big body | one huge blush-pink plush with a smooth oval face, bead eyes, a small smile, mitten paws and stubby legs; paw bops and bum attacks |

## Modes

- **Learn to fight:** ten short lessons.
- **Gauntlet:** one health bar, endless fights, and a choice of three upgrades after every win.
- **Daily run:** a Gauntlet with the same fights and upgrades for everyone that day.
- **Arcade:** five fighters, then A.G.I.
- **Versus:** the CPU, or a second player on the same device.
- **Training** and **Replays.**

Every match pays XP and credits. Credits buy skins, and beating Arcade or going deep in Gauntlet unlocks more. There are 18 feats. Progress is saved in the browser on that device only. There are no ads, purchases or accounts.

## Development

```
npm test                 # everything below except balance, difficulty and perf
node tests/moves.js      # frame data of every move, and a search for combos over the damage limit
node tests/determinism.js 240 --browsers chromium   # same inputs give the same fight, with rewinds, at any screen size
node tests/replay.js     # saved matches play back exactly
node tests/flow.js       # menus, modes, touch, tutorial and two players in a real browser
npm run test:balance     # larger win-rate sample per fighter
npm run test:difficulty  # win rate of a button masher against each CPU level
npm run test:perf        # frame pacing on a phone-sized screen with a 4x slower CPU
node tests/three.js      # the 3D picture: intro, hit, super, K.O., win, every menu, losing the graphics chip, no WebGL
npm run build:3d         # bundles src3d/ into js/three3d.js
npm run build            # writes dist/TechFighter.html
```

The browser tests need Playwright: `npm install`, then `npx playwright install chromium`. GitHub runs the tests on every push, with the determinism check in Chromium, Firefox and WebKit.

`js/`: `util`, `sim` (rules clock, random numbers, save and restore), `skins` (palettes), `fonts`, `voice` (embedded fonts and announcer clips), `audio`, `input`, `progress` (saves, levels, feats, Gauntlet upgrades), `rig` (poses and joint positions), `styles` (move animation), `characters`, `effects`, `moves` (frame data, strings and launchers), `fighter` (state machine and hits), `ai`, `stages` (arena names), `ui` (menu layer and HUD), `touch`, `fight` (match and tutorial), `menus`, `main` (loop, layout, adaptive quality).

`src3d/`: the 3D renderer. `index` (scene, lights, cameras), `actor` (retargets the 2D poses onto each skeleton, cloth and ears on springs), `materials` (fur, satin, rubber, skin), `stage`, `vfx`, `post`. It only draws; rules, hitboxes and timing stay in `js/`.

`tools/forge/`: Blender (bpy) scripts that build the fighters (`make.py <name>`) and render the arenas (`stages.py <name>`). Their output is in `js/data/`.

If a device can't hold 60 fps the game lowers its drawing resolution and effects within a few seconds, and undoes that if it didn't help. Below about 20 fps it goes further: fewer pixels, then no shadows. Opening the page with `?draw=0` runs the rules and menus without painting, which the browser tests use.

## Credits

- Base meshes: [Blender Studio Human Base Meshes](https://www.blender.org/download/demo-files/) (CC0).
- Arena props, skies and surfaces: [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com) (CC0).
- Renderer: [three.js](https://threejs.org) (MIT).
- Announcer and fighter voices: generated with ElevenLabs.
- Fonts: Anton by Vernon Adams and Barlow Condensed by Jeremy Tribby, both under the SIL Open Font License 1.1.

## Disclaimer

A non-commercial fan parody. The fighters are original caricatures inspired by popular AI assistants. Those names and brands belong to their owners. This project is not affiliated with or endorsed by any of them.

## License

Copyright (C) 2026 kun101

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License, version 3, as published by the Free Software Foundation. It is distributed WITHOUT ANY WARRANTY. See [LICENSE](LICENSE) for the full text.

The license covers this project's code and original artwork. It grants no rights to the third-party names and brands mentioned in the Disclaimer.
