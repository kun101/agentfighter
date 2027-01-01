'use strict';
// ---------- Screen state and the arenas ----------
// px: physical pixels per unit, scale: css pixels per unit, lite: fewer pixels and effects, ins*: safe areas
const Render = { px: 1, scale: 1, lite: false, portrait: false, insL: 0, insR: 0, insT: 0 };
// the sets are built in src3d/stage.js from js/data/stage_*.js
const STAGES = {
  library: { name: 'The Constitution Library' },
  city: { name: 'Neon Token City' },
  observatory: { name: 'Twin Star Observatory' },
  launchpad: { name: 'Red Planet Launchpad' },
  plaza: { name: 'Infinite Feed Plaza' },
  runway: { name: 'Cloud Nine Runway' },
  trench: { name: 'The Abyssal Server Trench' },
  paris: { name: 'Café du Mistral, Paris' },
  core: { name: 'The Singularity Core' },
};
