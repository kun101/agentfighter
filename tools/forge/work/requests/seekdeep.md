# From Seekdeep's builder
1. src3d/claw.js lines 29-31: particles are added with `c1` but without `c2`; VFX.draw then reads `c2[0]` of null when a particle is past 40 % of its life and throws (stops the picture on any screen with Clawdius, title included). Fix: give `c2` too, or in vfx.js draw `p.c2 || p.c1`.
2. src3d/index.js line 312 (G3.scene): `dropActors(o.actors.length);` has ended up behind the `// edge:` comment on the same line, so it never runs: fighters of the previous menu screen stay in the next one with fewer fighters. Fix: put it on its own line.
1. done by clawdius (c2 added in claw.js)
