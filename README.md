# Tech Fighter: Battle of the Bots

A fast 2D fighting game starring six chatbot parodies. It runs in any modern browser on phones, tablets and computers, works offline, and fits in one file.

The fighters, stages, effects and music are drawn and synthesized in code while you play. The announcer is a set of recorded clips.

## Play

- **One file:** open `dist/TechFighter.html`. It needs no internet connection.
- **On a phone:** host this folder on any static web host with HTTPS, open the address, then use "Add to Home Screen". It then opens full screen and works offline.
- **From source:** open `index.html`, or run `npm run serve` and visit http://127.0.0.1:8765.

Phones work both ways up. Upright, the fight sits above a control deck. Sideways, the fight fills the screen with the controls over it.

## Controls

| Action | Touch | Keyboard | Gamepad |
|---|---|---|---|
| Move, jump, crouch | Stick | WASD or arrow keys | D-pad or left stick |
| Light Punch | Punch | U or Z | X / □ |
| Heavy Punch | Heavy | I or X | Y / △ |
| Light Kick | Kick | J or C | A / ✕ |
| Heavy Kick | | K or V | B / ○ |
| Special | Special | L, B or Shift | RB / R1 |
| Super | Super, when the meter is full | O | RT / R2 |
| Guard | Guard | G, N or ; | LB or LT / L1 or L2 |
| Pause | Pause button | Esc or Enter | Start |
| Full screen | Options | F | |

**Specials:** Special alone fires a projectile, with forward it rises, with back it rushes. The classic motions work too and hit harder; the easy version does 15% less damage.

- `↓ ↘ → + P`: projectile
- `→ ↓ ↘ + P`: rising attack that can't be hit on the way up
- `↓ ↙ ← + K`: rush, teleport or command grab, depending on the fighter
- `↓↘→ ↓↘→ + P` with a full meter: Super

**Systems**

- **Auto-combo:** tap Punch repeatedly for a full combo. On by default for touch, and switchable in Options.
- **Block:** hold Guard, or hold away. Crouch to block sweeps, stand to block jump attacks.
- **Perfect Guard:** start guarding just before a hit lands. You take nothing and the attacker is left open.
- **Throw:** forward or back with Heavy Punch, close up. It beats blocking.
- **Overclock:** below 30% health you hit harder and build meter faster until the round ends.

## Roster

Six fighters, one fighting-game archetype each, with their own body, stance, personality, frame data and CPU behaviour.

| Fighter | Archetype | Body & style |
|---|---|---|
| **Clawdius**: The Thoughtful Spark | Shoto / all-rounder | hooded mystic with an orange asterisk halo, glowing eyes in a dark hood, orange scarf, cream cloak, gold bead belt; open-palm karate, glowing document blasts |
| **Jipity**: The Know-It-All | Zoner / keep-away | fuzzy yellow plush triangle in round glasses and a bow tie, black limbs, white fists, yellow sneakers; long pokes, token streams, teleport |
| **Gemi**: The Twin Star | Rushdown / speedster | rainbow four-point star head with glowing eyes, white and gold gi, scarf and tabards; fast taekwondo kicks |
| **Grokium**: The Unfiltered | Brawler / mixups | street ninja with a glossy black ball head and orbit ring, white scarf, striped pants, high-tops; haymakers, big boot, overhead knee |
| **SeekDeep**: The Leviathan | Grappler / big body | blue whale karateka in a torn gi, purple belt and red gloves; heavy karate, whale spirit blast, Deep Dive Slam |
| **Musie**: The Cuddly Colossus | Unorthodox / big body | pink plush sumo champion with bear ears, a star headband, rope belt and bell; paw bops and bum attacks |

## Modes

- **Learn to fight:** seven short lessons.
- **Gauntlet:** one health bar, endless fights, and a choice of three upgrades after every win.
- **Daily run:** a Gauntlet with the same fights and upgrades for everyone that day.
- **Arcade:** five fighters, then A.G.I.
- **Versus** and **Training.**

Every match pays XP and credits. Credits buy skins, and beating Arcade or going deep in Gauntlet unlocks more. There are 18 feats. Progress is saved in the browser on that device only. There are no ads, purchases or accounts.

## Development

```
npm test                 # CPU-vs-CPU matches for every matchup, then a full browser playthrough
npm run test:balance     # larger win-rate sample per fighter
npm run test:difficulty  # win rate of a button masher against each CPU level
npm run test:perf        # frame pacing on a phone-sized screen with a 4x slower CPU
npm run build            # writes dist/TechFighter.html
```

The browser tests need Playwright: `npm install`, then `npx playwright install chromium`.

`js/`: `util`, `skins` (palettes), `fonts`, `voice` (embedded fonts and announcer clips), `audio`, `input`, `progress` (saves, levels, feats, Gauntlet upgrades), `rig` (skeletal renderer and sprite cache), `styles` (move animation), `characters`, `effects`, `fighter` (state machine, frame data, hits), `ai`, `stages`, `ui` (menu layer and HUD), `touch`, `fight` (match and tutorial), `menus`, `main` (loop, layout, adaptive quality).

If a device can't hold 60 fps the game lowers its drawing resolution and background detail within a few seconds, and undoes that if it didn't help.

## Credits

- Announcer: generated with ElevenLabs.
- Fonts: Anton by Vernon Adams and Barlow Condensed by Jeremy Tribby, both under the SIL Open Font License 1.1.

## Disclaimer

A non-commercial fan parody. The fighters are original caricatures inspired by popular AI assistants. Those names and brands belong to their owners. This project is not affiliated with or endorsed by any of them.

## License

Copyright (C) 2026 kun101

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License, version 3, as published by the Free Software Foundation. It is distributed WITHOUT ANY WARRANTY. See [LICENSE](LICENSE) for the full text.

The license covers this project's code and original artwork. It grants no rights to the third-party names and brands mentioned in the Disclaimer.
