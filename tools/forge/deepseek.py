"""Seekdeep, the Abyssal Titan: a giant muscular humpback whale in battered steel. Built from the owner's picture (work3d/tkref/seekdeep).
sd_kit: tools and the frame, sd_body: the shape of the skin, sd_skin: its relief, colours and weights, sd_head: eyes, teeth, lids, barnacles, sd_feet: feet, sd_arms: gauntlets, hands, chains, sd_gear: harness, belt, rope, trousers, leg armour."""
import os; os.environ.setdefault('SDLEG', '.6')   # THE ONE leg factor: length of thigh and shin against the old skeleton. 1 = legs as they were (then set k: 1.08 again in BUILD.deepseek, src3d/actor.js)
import sd_kit, sd_skin as K, sd_body as B, importlib
from sd_kit import *
PREVIEW_ONLY = ''; FINE = float(os.environ.get('FINE', .0045)); HIDE_TRIS = 20400
class Kit: pass
def materials():
    M = {'hide': material('main_hide', (1, 1, 1), .42), 'glow': material('eye_glow', (1, 1, 1)), 'steel': material('steel_metal', (1, 1, 1), .38, 1.)}; bake.SURFACES['main_hide'] = dict(noise=[], dip=.45, wear=.15); return M
def drop(o): set_co(o, co(o) - (0, 0, DROP)); return o
def hide(x):
    P, Q = B.mesh(FINE); hi = K.sculpt(quick('hide_hi', P, Q)); delete_faces(hi, lambda c, n, f: not (abs(c.x) > .42 and (V((abs(c.x), c.y, c.z)) - V(JT['wrist'])).dot(V(tuple(B.FA))) > -.01) and c.z > .84 or c.y > .2 or c.y > .07 and abs(c.x) < .2); tuck(hi); col = K.look(co(hi), normals(hi))[0]; x.hi = hi
    low = dup(hi, 'hide'); p = co(low); k = ss(.01, .05, B.skull(p))[:, None]; sm = dup(low); mod(sm, 'SMOOTH', factor=.5, iterations=int(10 * (.0055 / FINE) ** 2)); set_co(low, p + (co(sm) - p) * k); bpy.data.objects.remove(sm)     # away from the head the game mesh follows the big forms only, the relief is in the picture of the normals
    mod(low, 'TRIANGULATE'); p = co(low); hd = B.skull(p); t = B.along(p); ez = np.linalg.norm(B.half(p) - B.EYE, axis=1); imp = np.clip(ss(.05, .0, hd) * (t < .7) * .45 + ss(.085, .03, ez) * .45 + .30 * (p[:, 1] > .48) * (p[:, 2] > 1.38) + .35 * (p[:, 2] > 1.60) + .30 * (np.abs(p[:, 0]) > .20) * (p[:, 2] > 1.16), 0, 1); g = low.vertex_groups.new(name='w'); [g.add([int(i)], float(1 - .9 * v), 'REPLACE') for i, v in enumerate(imp)]
    mod(low, 'DECIMATE', ratio=HIDE_TRIS / len(low.data.polygons), vertex_group='w', vertex_group_factor=1.); flaps(low); n0 = len(low.data.polygons); delete_faces(low, lambda c, n, f: (lambda q, t: t < .05 or t > .82 or B.skull(q)[0] > (-.0155 if t < .30 else -.0125) or B.hollow(q)[0] > .016)(np.array([c]), (c.y - B.Y0) / B.HL)); print('behind the lining', n0 - len(low.data.polygons)); low['tris'] = HIDE_TRIS + 500; low['nocull'] = 1; tint(hi, x.M['hide'], col); tint(low, x.M['hide'], (1, 1, 1)); low['hi'] = hi.name; K.weights(low, J, x.rig); print('hide', len(hi.data.polygons), '->', len(low.data.polygons))
    fc = np.empty(len(low.data.polygons) * 3); low.data.polygons.foreach_get('center', fc); fc = fc.reshape(-1, 3); h = B.skull(fc); tx = np.select([(h < .02) & (h > -.02), h < -.02, fc[:, 1] > .2, fc[:, 1] < .0], [2.6, .5, .9, 1.4], 1.); low.data.attributes.new('texel', 'FLOAT', 'FACE').data.foreach_set('value', tx); hi.hide_render = True; drop(hi); drop(low); return [low]
def tuck(o):
    """The root of the tail runs on into the seat of the trousers and ends inside them: when he lies and the tail bends away there is skin behind the gap."""
    import sd_gear as G; p = co(o); m = (p[:, 1] > .05) & (p[:, 1] < .18) & (p[:, 2] < .88) & (np.abs(p[:, 0]) < .22); q = p[m]; k = ss(.175, .105, q[:, 1]) * ss(.875, .835, q[:, 2]); f = lambda a: G.pants_f(a - (0, 0, DROP))
    for _ in range(6): d = f(q); g = np.stack([f(q + np.eye(3)[i] * .003) - d for i in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); q = q - g * (np.maximum(d + .012, 0) * k * .5)[:, None]
    p[m] = q; set_co(o, p)
def flaps(o):
    """Takes out triangles that lie back to back on the same three points (left by thinning); they have no direction and cannot be laid flat."""
    import bmesh; b = bmesh.new(); b.from_mesh(o.data); seen = {}; [seen.setdefault(tuple(sorted(v.index for v in f.verts)), []).append(f) for f in b.faces]; bad = [f for q in seen.values() if len(q) > 1 for f in q]; print('flaps', len(bad)); bmesh.ops.delete(b, geom=bad, context='FACES'); bmesh.ops.delete(b, geom=[v for v in b.verts if not v.link_faces], context='VERTS'); b.to_mesh(o.data); b.free()
def context():
    reset(); x = Kit(); x.J = J; x.hand = big_fingers(); x.F = [[tuple(low(c)) for c in f] for f in x.hand[0]]; x.M = materials(); e = low(B.EYE); d = lambda *p: low(p); br = (B.EYE[0], B.EYE[1] - .005, B.EYE[2] + .032)
    x.belt = [dict(name='belt' + s, parent='hips', pts=[d(k * .045, -.215, .905), d(k * .060, -.235, .795), d(k * .062, -.235, .675)]) for s, k in (('L', 1), ('R', -1))]
    x.rig = build_rig(J, fingers=x.F, chains=[dict(name='tail', parent='hips', pts=[d(*p) for p in B.TAIL]), dict(name='jaw', parent='head', pts=[d(0, B.Y0 + .84 * B.HL, B.AZ - .035), d(0, B.Y0 + .84 * B.HL, B.AZ - .005)]), dict(name='belly', parent='spine', pts=[d(0, -.02, 1.03), d(0, -.20, 1.02)])] + x.belt
        + [dict(name='clavh.' + s, parent='clav.' + s, pts=[tuple(np.array(J['shoulder']) * (k, 1, 1)), tuple(np.array(J['shoulder']) * (k, 1, 1) + (0, 0, .05))]) for s, k in (('L', 1), ('R', -1))]      # the skin half way between body and upper arm hangs on these; src3d/seek.js moves them
        + eye_bones({n + s: (k * p[0], p[1], p[2]) for s, k in (('L', 1), ('R', -1)) for n, p in (('eye', e), ('lid', e), ('brow', low(br)))}))
    for n in ('jaw', 'belly', 'clavh.L', 'clavh.R'): x.rig.data.bones[n + '0'].name = n                # no number: a bone with a number the game does not know would hang like cloth
    return x
def hide_paint(pos, C, R, px):
    P = pos + (0, 0, DROP)
    for _ in range(2): P = P - NRM(P) * np.clip(B.field(P, True)['skin'], -.03, .03)[:, None]     # the game mesh is coarse: paint what lies on the true skin under it
    c, r, h = K.look(P, C * 0 + NRM(P), px); return c, r, h
def NRM(P): d = B.field(P, True)['skin']; g = np.stack([B.field(P + np.eye(3)[i] * .003, True)['skin'] - d for i in range(3)], 1); return g / np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9)
def post(C, N_, O, pos, part, px, names):
    """Battered steel (dents, grime, scratches, a little rust), worked leather and glove hide; then the marks of the armour kit."""
    import plates; pos = pos * (-1, 1, 1) if MIR[0] else pos; C = C.copy(); O = O.copy(); H0 = np.zeros(part.shape, np.float32); me = (part >= 0) & (O[..., 2] > .5)
    if me.any():
        P = pos[me].astype(float); c = C[me].astype(float); a, b, f = fog(P, 22, 41), fog(P, 70, 43), fog(P, 260, 45, 2); g = ss(.05, .75, -a + .5 * b); c = c * (1.02 + .28 * a + .22 * b + .10 * f)[:, None]; c = K.mix(c, np.array(hexc('#2C3034')), g * .62); ru = ss(.45, .85, fog(P, 34, 47)) * g; c = K.mix(c, np.array(hexc('#4B382B')), ru * .55); d = ss(.50, .80, vnoise(P, 120, 49)) * ss(-.1, .5, a); h = -.0006 * d + .00016 * b; c *= (1 - .25 * d)[:, None]
        for s, (v, w) in enumerate((((1., .25, .1), (0., .2, 1.)), ((.2, .3, 1.), (1., .1, 0.)), ((.1, 1., .4), (.3, 0., 1.)))): q = P @ np.array(v) * 260 + 2.5 * vnoise(P, 9, 60 + s); l = np.abs(q - np.round(q)) * (1 + 3 * ss(-.2, .5, vnoise(P, 30, 64 + s))); k = ss(.10, .02, l) * ss(.30, .62, vnoise(P, 42, 68 + s)); c = K.mix(c, np.array(hexc('#C4CACE')), k * .50); h -= .00006 * k
        C[me] = np.clip(c, .01, .75); O[me, 1] = np.clip(.43 + .16 * g + .06 * b - .05 * f + .12 * ru, .24, .8); H0[me] = h; O[me, 2] = .74 + .30 * np.clip(-a, 0, 1)                       # worn, dusty steel: half of its light is plain colour, so it stays light grey in a dark arena
    le = np.isin(part, [i for i, n in enumerate(names) if n in ('undersleeve', 'armstrap', 'strapband', 'legsleeve', 'legstrap', 'belt', 'hipguard', 'palm', 'knuckle')])
    if le.any(): P = pos[le].astype(float); a, b = fog(P, 40, 51), fog(P, 160, 53); w = np.minimum(np.abs(vnoise(P, 130, 55)), np.abs(vnoise(P, 75, 56))); cr = ss(.07, .0, w); C[le] = np.clip(C[le] * (1 + .28 * a + .22 * b - .45 * cr)[:, None], .004, .6); O[le, 1] = np.clip(O[le, 1] + .07 * b + .1 * cr, .2, .95); H0[le] = -.00020 * cr + .00005 * b
    M = dict(plates.MARKS); E = {k: [] for k in M}; plates.MARKS.update(E); C, O, H = plates.post(C, N_, O, pos, part, px, names); H = H + H0; keep, plates.PAINT = plates.PAINT, {}          # first his own paint, then wear and seams on the armour only, then the shine of the lamps on everything
    hard = np.where(np.isin(part, [i for i, n in enumerate(names) if n in SOFT]), -1, part); plates.MARKS.update({k: v for k, v in M.items() if k != 'spill'}); C, O, h = plates.post(C, N_, O, pos, hard, px, names); H = H + h; plates.MARKS.update(E); plates.MARKS['spill'] = M['spill']; C, O, _ = plates.post(C, N_, O, pos, part, px, names); plates.MARKS.update(M); plates.PAINT = keep; return C, O, H
SOFT = ('hide', 'trousers', 'foot', 'roperound', 'ropetail', 'knot', 'binding', 'tassel', 'palm', 'undersleeve', 'legsleeve')
def build(out, prev=None):
    import plates; x = context(); parts = []; only = PREVIEW_ONLY; bake.POST = post; plates.PAINT['hide'] = hide_paint
    if only in ('', 'all', 'body', 'head'): parts += hide(x)
    for m in ('sd_head', 'sd_feet', 'sd_arms', 'sd_gear'):
        if only in ('', 'all', m[3:]) or (only == 'body' and m in ('sd_head', 'sd_feet')):
            try: parts += importlib.import_module(m).build(x)
            except ModuleNotFoundError as e: print('no module yet', m, e) if only else exec('raise')
    if PREVIEW_ONLY: return finish(parts, x.rig, out)
    budget(parts, 47000); flip_x(parts, mark_state()); MIR[0] = True; bake.atlas = shut(bake.atlas); return finish(parts, x.rig, out)                       # from here on he is the mirror image: in a fight the camera looks at a fighter's right side, and that is where the picture's side has to be
MIR = [False]
def shut(atlas):
    """The mouth is painted a little open and then closed: the calm face in the game holds the jaw two degrees open."""
    def f(parts, out):
        r = atlas(parts, out); a = 3.1 * D2R; c, s = math.cos(a), math.sin(a); py, pz = low((0, B.Y0 + .84 * B.HL, B.AZ - .035))[1:]
        for o in parts:
            g = o.vertex_groups.get('jaw')
            if g is None: continue
            w = np.array([next((e.weight for e in v.groups if e.group == g.index), 0.) for v in o.data.vertices]); p = co(o); w = w * ss(.52, .36, (p[:, 1] - B.Y0) / B.HL); y, z = p[:, 1] - py, p[:, 2] - pz; q = p.copy(); q[:, 1] = py + c * y + s * z; q[:, 2] = pz + c * z - s * y; set_co(o, p + (q - p) * w[:, None])
        return r
    return f
