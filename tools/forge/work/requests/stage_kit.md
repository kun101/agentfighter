# Requests from stage_kit

1. Owner of src3d/index.js: I added two one-line calls outside the floor area and need them kept: `stage.react(g, ..., G3.tier, vfx)` in `G3.fight` and `stage.react(null, df, G3.tier)` in `G3.scene`. Without them nobody cheers and no wall breaks. They only read the match, never write it.
2. Audio: the spectators' excitement (0..1) is readable on the stage object (`G3.debug().stage.crowd.share()`, see class Crowd in src3d/stage.js). A murmur that follows it would finish the effect. Nothing is hooked up yet.
3. Set builders: one file each, `tools/forge/st_<key>.py`. See STAGEKIT.md.
