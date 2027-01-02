# From perf (src3d/assets.js, actor.js, index.js, far.js, meter.js)

## 1. src3d/materials.js: do not compute threads nobody can see (sys_perf MUST 4). index.js already drives it: it sets `RIG.uDetOn.value` every frame if that uniform exists
Three texture reads and the bump block per pixel run in normal fights, where a thread is smaller than a pixel. Exact change:
- in `RIG`: add `uDetOn: { value: 1 }` (it goes into every material by itself through `...RIG`)
- in `HEAD_F`, first line of uniforms: add `uniform float uDetOn;`
- replace `vec3 dw = triW(); gDet = tri(vRest * uDetK.x, dw) - .5; diffuseColor.rgb *= 1. + gDet * uDetK.z * 1.6;`
  with `gDet = 0.; if (uDetOn > 0.) { vec3 dw = triW(); gDet = (tri(vRest * uDetK.x, dw) - .5) * uDetOn; gSlope *= uDetOn; diffuseColor.rgb *= 1. + gDet * uDetK.z * 1.6; }`
- in the normal block replace the opening `{ vec2 dh = ` with `if (uDetOn > 0.) { vec2 dh = `
Musie has no baked maps, so for him the tile is the look: keep uDetOn out when `!tx` (`uDetOn: { value: 1 }` own object for those materials).

## 2. src3d/skin.js: the normal map has two channels now (RG), Z must be worked out
After `vec3 mapN = texture2D(normalMap, vNormalMapUv).xyz * 2. - 1.;` add `mapN.z = sqrt(max(0., 1. - dot(mapN.xy, mapN.xy)));`. Until then `packed()` in actor.js inserts it. If you change that line, keep the `mapN.z`.

## 3. Stage pictures (tools/forge/stagekit.py / stages.py, whoever packs the layers): crop the empty margins
Every layer of Paris is a full 2400 x 994 picture: 9 layers = 115 MB on a desktop chip, 41 MB on a phone, the biggest single cost of a fight after the fighters' maps. Most cut layers are empty over half their width. The loader already understands `crop`; pack each cut layer cropped to its opaque box (plus 8 px), and join the small ones. Aim: at most 60 MB a stage on a desktop.

## 4. For every builder
- New moving or glowing meshes on a fighter: `castShadow = false` unless they stand clear of his outline. His whole shadow is one hull made at load (src3d/far.js); a mesh that is part of the model gets into it by itself.
- `node tests/perf.js budget` counts draws, triangles and memory and fails over the limit; `?perf=1` in the address shows the same numbers and the real frame times on a phone.

5. src3d/shots.js owner: `puffGeo()` uses `IcosahedronGeometry(1, 12)` x 26 instances = 88k triangles, more than both fighters' distance models together. Measured in muse v muse, city, phone: 227k triangles a frame without it, 378k with it. `IcosahedronGeometry(1, 4)` is 13k; please try 4 to 6 and compare a picture. (On phones thrown things are already left out of the floor mirror, in index.js.)
6. Everybody: during a fight only its two fighters keep their maps (actor.js keep/warm). Code that wants a third fighter in the middle of a fight must go through `model(id)` or `G3.loaded`, never hold on to `g.maps`.
