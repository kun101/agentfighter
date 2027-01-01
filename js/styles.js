'use strict';
// ---------- Fighting styles ----------
// One real martial art per fighter: its own stance, rhythm, walk, guard and attacks (pose overrides). Frame data per style lives in moves.js.
// Pose angles: limbs [upper, lower] from straight down, positive = toward the facing direction. hf / hb hook the front / back arm,
// zf / zb swing the front / back leg out to the side, rot turns the body head over heels, turn spins it into the strike, flip completes a somersault.
const S_ = P; // shorthand

const STYLES = {
};                                                           // js/styles/<style>.js fills this in, one file per martial art
