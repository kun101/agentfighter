# Requests from style_capoeira

## src3d/actor.js (body)
1. The foot lock pulls a foot that is already in the air. A kicking leg in its chamber (knee up, shin hanging: `G.k < .5`) still counts as `plant`, so `lock()` holds the ankle near its old floor spot, and when `k` passes .5 it jumps (measured 1.19 m in one frame on an 8-frame push kick). Fix: fade the pull with height, e.g. in the leg loop work out the unlocked height first and call `lock` only when the foot is under ~.28 m, or set `this.ft[side].on = 0` above that. My poses get round it with `ur: 8` on the key where the foot leaves the floor; other styles with fast kicks have the same snap.
