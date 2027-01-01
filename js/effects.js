'use strict';
// ---------- Projectiles & particle effects ----------
class Projectile {
  constructor(o) {
    Object.assign(this, {
      x: 0, y: 0, vx: 0, vy: 0, w: 40, h: 40, dmg: 60, hits: 1, life: 240, t: 0, type: 'orb', owner: null,
      hs: 18, bs: 14, hit: 8, push: 7, chip: 0.25, rehit: 0, interval: 8, dead: false, kd: false,
      beam: false, delay: 0, gravity: 0, hitList: 0, special: true, y0: 0, isSuper: false,
    }, o);
    this.y0 = this.y;
    this.dir = this.vx < 0 ? -1 : 1;
  }
  get active() { return this.delay <= 0 && !this.dead; }
  box() {
    if (this.beam) {
      const o = this.owner, len = Math.min(this.t * 70, 900);
      const x0 = o.x + o.facing * 40;
      return { x: o.facing > 0 ? x0 : x0 - len, y: this.y - this.h / 2, w: len, h: this.h };
    }
    return { x: this.x - this.w / 2, y: this.y - this.h / 2, w: this.w, h: this.h };
  }
  update(g) {
    if (this.delay > 0) { this.delay--; return; }
    this.t++;
    if (this.rehit > 0) this.rehit--;
    if (this.beam) {
      const o = this.owner;
      this.x = o.x; this.y = o.y - 118 * o.def.scale;
      if (this.t > this.life || o.state !== 'attack') this.dead = true;
      if (this.t % 3 === 0) g.addPart({ type: 'spark', x: o.x + o.facing * rand(60, 600), y: this.y + rand(-30, 30), vx: o.facing * rand(4, 10), vy: rand(-2, 2), life: 14, col: this.col || '#fff', size: 3 });
      return;
    }
    this.vy += this.gravity;
    this.x += this.vx; this.y += this.vy;
    if (--this.life <= 0) this.dead = true;
    if (this.x < -120 || this.x > STAGE_W + 120 || Math.abs(this.x - this.owner.x) > SIM.SEP + 60) this.dead = true;
    if (this.gravity && this.y >= GROUND - 10) {
      this.dead = true;
      g.addPart({ type: 'ring', x: this.x, y: GROUND - 6, life: 18, col: this.col || '#fff', size: 30 });
      for (let i = 0; i < 6; i++) g.addPart({ type: 'spark', x: this.x, y: GROUND - 8, vx: rand(-5, 5), vy: rand(-6, -1), life: 16, col: this.col || '#fff', size: 3 });
    }
    // trail particles
    if (this.t % 3 === 0 && this.type !== 'tsunami') g.addPart({ type: 'dot', x: this.x - this.dir * this.w * 0.4, y: this.y + rand(-8, 8), vx: -this.vx * 0.15, vy: rand(-.5, .5), life: 16, col: this.col || '#fff', size: rand(3, 6) });
  }
}

// ---------- particles ----------
function updatePart(p) {
  p.t = (p.t || 0) + 1;
  p.x += p.vx || 0; p.y += p.vy || 0;
  if (p.grav) p.vy += p.grav;
  if (p.drag) { p.vx *= p.drag; p.vy *= p.drag; }
  return p.t < p.life;
}
// what belongs on the glass in front of the 3D world: swipes, damage numbers and callouts. Everything else is drawn in 3D
function drawPart(ctx, p) {
  const k = p.t / p.life, a = 1 - k;
  ctx.save();
  switch (p.type) {
    case 'cut': {
      // thin flash line through the point of impact
      ctx.translate(p.x, p.y); ctx.rotate(p.rot); const L = p.size * (1 + Ease.outCubic(k) * 1.4), w = p.w * (1 - k);
      ctx.fillStyle = p.col; ctx.beginPath(); ctx.moveTo(-L, 0); ctx.lineTo(0, -w); ctx.lineTo(L, 0); ctx.lineTo(0, w); ctx.fill(); break;
    }
    case 'swoosh': {
      const f = p.f, q = p.face, x0 = f.x + p.a.x * q, y0 = f.y + p.a.y, x1 = f.x + p.b.x * q, y1 = f.y + p.b.y;
      const dx = x1 - x0, dy = y1 - y0, L = Math.hypot(dx, dy) || 1, nx = -dy / L, ny = dx / L, side = ny > 0 ? -1 : 1, bow = L * .32 * side, w = p.w * (1 - k);
      const mx = (x0 + x1) / 2 + nx * bow, my = (y0 + y1) / 2 + ny * bow;
      const s0 = Math.min(.85, k * 1.1), xs = lerp(x0, x1, s0), ys = lerp(y0, y1, s0);
      const arc = o => { ctx.beginPath(); ctx.moveTo(xs, ys); ctx.quadraticCurveTo(mx + nx * o * side, my + ny * o * side, x1 + dx / L * 14, y1 + dy / L * 14); ctx.quadraticCurveTo(mx - nx * o * .7 * side, my - ny * o * .7 * side, xs, ys); ctx.fill(); };
      ctx.globalAlpha = Math.min(1, a * 1.7); ctx.fillStyle = p.col; arc(w * 1.7); ctx.fillStyle = '#fff'; arc(w * .85); break;
    }
    case 'num': {
      const pop = k < .14 ? lerp(1.9, 1, k / .14) : 1; ctx.globalAlpha = Math.min(1, a * 3);
      ctx.translate(p.x, p.y); ctx.scale(pop, pop); disp(ctx, p.text, 0, 0, p.size, p.col, { align: 'center', sw: p.size * .24 }); break;
    }
    case 'text': {
      ctx.globalAlpha = Math.min(1, a * 3);
      const sc = k < .15 ? Ease.outBack(k / .15) : 1;
      ctx.translate(p.x, p.y - k * 20); ctx.scale(sc, sc);
      disp(ctx, p.text, 0, 0, p.size || 26, p.col || '#fff', { align: 'center' }); break;
    }
  }
  ctx.restore();
}
