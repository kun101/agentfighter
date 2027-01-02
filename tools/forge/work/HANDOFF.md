# Where the work stands (2 January 2027, paused by the owner until next week)

The branch holds the new fighters, stages, effects, camera, menus and sounds. `main` and the playable link still hold the older version (commit 27d3c57).

## Done
- All six fighters rebuilt from the owner's pictures (notes per fighter: CLAWDIUS.md, GEMI.md, GROKIUM.md, JIPITY.md, MUSIE.md, SEEKDEEP.md).
- All nine stages rebuilt with the stage kit (STAGEKIT.md). Runway finished; plaza finished except one layer: the strings of the balloons in `plaza()` are newer than the picture in the game (`only=bal` renders just that layer).
- Hit effects, supers, projectiles, camera, results and menus, sounds, speed, each with a review.

## Open, in this order
1. See-through holes (tool: holes.js, usage in its first lines). Clawdius is closed; no real holes among the worst cases looked at on Jipity and Musie. Still open: Grokium (between coat, collar and neck, the worst one), Gemi (right upper arm at the back, under the left shoulder plate, neck), Seekdeep (left shoulder in the win pose, root of the tail from below, yellow band on the hip leather when lying).
   The unfinished repairs are commit 7253866 (draft). Its grok.js is a small test bake, its seek.js had a shader that did not compile (the last edit puts a line break before `if (uLie`, not tested). Everything from it except the two stages was taken back.
2. Two stage reviews: city, library, observatory, plaza, launchpad; then trench, paris, runway, core. Known weak points: far rocks in the trench, brown launch pad, dark crowd faces in the city.
3. Requests nobody has taken yet: requests/perf.md (1, 3, 5: Musie's puff has 88k triangles; `tests/perf.js budget` fails for Musie against Musie on the lowest tier), stage_core.md, stage_observatory.md, stage_runway.md, stage_launchpad.md, camera_review.md (smaller K.O. burst, Jipity's eyes in the win close-up, Musie and the city end wall).
4. Last overall review. Size: about 15.6 MB for the one-file game, the link takes 16.7 MB at most.
5. All tests: tests/moves.js 14, determinism.js 120 --browsers chromium, replay.js, sim.js 21600 1, flow.js, three.js, perf.js budget; undef.js, shake.js dry, menus3.js, bal.sh (every fighter 39 to 59 %). Balance matters most for Jipity (body 10 % smaller, shorter jab) and for throws (js/fighter.js updateThrow: the victim is let go at the release, so both end further apart).
6. README fighter table, cache number in sw.js, `npm run build:3d`, `npm run build`, main, playable link.

Never checked: a real phone, a real graphics chip, and nobody has listened to the sounds.

## Rules that stay
Names and personalities of the six; Musie keeps exactly this shape and the Bum Rush super; no real logos, Tekken characters or real people; no 2D version.
The tools here expect to lie in /home/user/work3d beside the repo, with Blender's Python in work3d/v. heavy.sh is the queue for heavy programs.
