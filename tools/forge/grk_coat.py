"""Grokium's upper half: crossed kimono over chest tiles, the fitted black coat with its high collar, grey lapels and torn skirt, the layered guard on his left shoulder
and the bands, plates and ribbons of the sleeves. (phi, z) = degrees from the front (+ his left), metres up; (phi, s) below the waist, s = metres of cloth down."""
from grk_tools import *
from grok import WAIST, LEN
EDGE = PchipInterpolator([1.02, 1.05, 1.09, 1.15, 1.23, 1.35, 1.375, 1.40, 1.425, 1.45], [51, 47, 40, 32, 31, 35, 42, 60, 80, 86])                                         # where the coat is open, degrees each side of the front
LAP = [(52, 1.022), (45, 1.06), (36, 1.12), (31.5, 1.18), (31, 1.24), (32.5, 1.30), (36.5, 1.372)]                                       # the fold of the lapel
def upper(x):
    """The coat above the waist: a shell of the body, pulled tight, with slack in the sleeves, draped once and then folded by hand."""
    b, J = x.body, x.J; a0, el, wr = V(J['shoulder']), V(J['elbow']), V(J['wrist']); ax = np.array((el - a0).normalized()); fx = (wr - el).normalized()
    nm, Wb = weights_of(b); arm = np.array([n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4')) for n in nm]); aw = Wb[:, arm].sum(1); T = sl.cKDTree(co(b)); END = .045
    def past(c): return (V((abs(c[0]), c[1], c[2])) - el).dot(fx)
    keep = lambda c, n, f: .99 < c.z < 1.435 and (abs(c.x) < .2 or c.z > .98) and not (abs(c.x) > .215 and past(c) > END + .03)
    jk, flat = shell(b, keep, lambda c: .014, 'coat', 2), shell(b, keep, lambda c: 0., 'flat', 2); ar = aw[T.query(co(flat))[1]]; copy_weights(b, flat, 6); set_weights(jk, *weights_of(flat)); bpy.data.objects.remove(flat); P = co(jk); ps = np.array([past(c) for c in P])
    fix = lambda P: np.maximum.reduce([smoothstep(1.395, 1.42, P[:, 2]), smoothstep(1.03, 1.02, P[:, 2]) * (1 - ar), smoothstep(END - .01, END + .01, ps) * (ar > .5)])
    stretch(jk, b, lambda P: .017 - .003 * ar, 40, fix); P = co(jk); sh = smoothstep(.25, .7, ar) * smoothstep(END + .02, END - .03, ps); set_co(jk, P + normals(jk) * (.009 * sh)[:, None]); pit = [(s * u, y, z) for s in (1, -1) for u, z in ((.178, 1.235), (.195, 1.20), (.172, 1.20)) for y in np.linspace(-.05, .07, 7)]; calm(jk, pit, .040, 50); push_out(jk, b, .006)
    simulate(jk, b, frames=28, pin=lambda c: 1. if c.z > 1.39 or (c.z < 1.05 and abs(c.x) < .2) or (abs(c.x) > .215 and past(c) > END - .012) else .35 if abs(c.x) < .17 else 0, grow=.07, gravity=.5, bend=.25, stiff=16); [q.modifiers.remove(q.modifiers['col']) for q in (b,) if 'col' in q.modifiers]
    untangle(jk, b); push_out(jk, b, .012); calm(jk, pit, .036, 50); push_out(jk, b, .006)
    folds(jk, J, 'elbow armpit', 'ripstop', body=b, gap=.008); calm(jk, pit, .020, 20)
    # a clean turned surface of the closed coat, to lay lapels and seams on
    t = dup(jk, 'torso'); P = co(t); w = nz(P, 1) * 0; bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if abs(f.calc_center_median().x) > .20], context='FACES'); bm.to_mesh(t.data); bm.free(); x.chestline = Round(bvh_of(t), (0, 0, 1.01), (0, 0, 1.42), front0=True, z0=1.01, lo=0, hi=0, reach=.3, soft=(2.6, 2.6)); bpy.data.objects.remove(t)
    # cut: waist, sleeve ends, the open front
    trim(jk, (0, 0, WAIST - .010), (0, 0, 1), .21) if 0 else None; me = jk.data; bm = bmesh.new(); bm.from_mesh(me)
    def cut(pick, c, n): g = [f for f in bm.faces if pick(f.calc_center_median())]; g += list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}); bmesh.ops.bisect_plane(bm, geom=g, plane_co=V(c), plane_no=V(n), clear_outer=True, dist=.0003)
    cut(lambda c: abs(c.x) < .205 and c.z < 1.12, (0, 0, WAIST - .012), (0, 0, -1)); cut(lambda c: True, (0, 0, 1.425), (0, 0, 1))
    for s in (1, -1): q = el + fx * END; cut(lambda c: c.x * s > .205 and past(c) > END - .06, (q.x * s, q.y, q.z), (fx.x * s, fx.y, fx.z))
    LL = {s: bm.verts.layers.float.new('cut%d' % s) for s in (1, -1)}
    for s in (1, -1):                                                              # bend the opening straight, cut, bend it back
        e = {v: EDGE(min(max(v.co.z, 1.0), 1.45)) for v in bm.verts}; pol = {v: (math.degrees(math.atan2(v.co.x, -v.co.y)), math.hypot(v.co.x, v.co.y), v.co.z) for v in bm.verts}; old = {}
        for v in bm.verts:
            if v.co.y < .02 and abs(v.co.x) < .2: old[v] = 1; a, r, z = pol[v]; v.co = V(((a * s - e[v]) * .0026, -r, z)) 
        L = bm.verts.layers.float['cut%d' % s]; [v.__setitem__(L, 1.) for v in old]; g = [f for f in bm.faces if all(v in old for v in f.verts) and -.12 < f.calc_center_median().x < .05]; g += list({q for f in g for q in f.edges}) + list({v for f in g for v in f.verts})
        bmesh.ops.bisect_plane(bm, geom=g, plane_co=V((0, 0, 0)), plane_no=V((-1, 0, 0)), clear_outer=False, dist=.0002)
        for v in bm.verts:
            if v[L] > .99: z = v.co.z; a = (v.co.x / .0026 + EDGE(min(max(z, 1.0), 1.45))) * s * D2R; r = -v.co.y; v.co = V((math.sin(a) * r, -math.cos(a) * r, z))
    [bm.verts.layers.float.remove(bm.verts.layers.float['cut%d' % s]) for s in (1, -1)]
    def inside(f): c = f.calc_center_median(); a = math.degrees(math.atan2(c.x, -c.y)); return c.y < .02 and abs(c.x) < .2 and abs(a) < EDGE(min(max(c.z, 1.0), 1.45)) - .05
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if inside(f)], context='FACES'); bm.to_mesh(me); bm.free(); me.update(); me.shade_smooth()
    spread(jk, pit, .055); spread(jk, [(q * u, y, z) for q in (1, -1) for u, z in ((.135, 1.395), (.160, 1.380), (.185, 1.36)) for y in (-.055, -.02, .02, .055)], .045); nw, W = weights_of(jk); P = co(jk); a = np.abs(np.degrees(np.arctan2(P[:, 0], -P[:, 1]))); k = np.where((np.abs(P[:, 0]) < .2) & (P[:, 1] < .03), np.maximum(smoothstep(52, 84, a), smoothstep(.128, .162, np.abs(P[:, 0])) * smoothstep(1.20, 1.27, P[:, 2])), 1.); m = [i for i, n in enumerate(nw) if n.startswith(('clav', 'uarm', 'farm'))]; lost = (W[:, m] * (1 - k)[:, None]).sum(1); W[:, m] *= k[:, None]; W[:, nw.index('chest')] += lost; W = arm_only(x, P, nw, W, normals(jk)); set_weights(jk, nw, W); spread(jk, [(s * .184, y, z) for s in (1, -1) for z in (1.10, 1.14, 1.18) for y in np.linspace(-.05, .07, 7)], .022); dye(jk, x.M['coat'], 'coat', .10, 9); jk['tris'] = 5600; jk['texel'] = 1.25
    P = co(jk); a = np.degrees(np.arctan2(P[:, 0], -P[:, 1])); r = np.hypot(P[:, 0], P[:, 1]); nw, W = weights_of(jk); held = W[:, [i for i, n in enumerate(nw) if n.startswith(('uarm', 'farm'))]].sum(1); hold = 1 - smoothstep(.15, .5, held) * smoothstep(1.33, 1.28, P[:, 2]); tr = (np.abs(P[:, 0]) < .20) & (P[:, 2] < 1.41) & (P[:, 2] > 1.02)
    for i in np.flatnonzero(tr):
        R = x.chestline.r(a[i], P[i, 2]); flat_ = float(smoothstep(82, 64, abs(a[i]))) * .35 + .6; flat_ *= hold[i]; w = R - .002; r2 = r[i] + (min(r[i], w) - r[i]) * flat_ if r[i] > w else r[i] + (w - r[i]) * .6 * flat_; P[i, 0] *= r2 / r[i]; P[i, 1] *= r2 / r[i]
    set_co(jk, P)
    x.coat = jk; x.sleeve = {s: Round(bvh_of(jk), (s * a0.x, a0.y, a0.z), (s * el.x, el.y, el.z), s, lo=.03, hi=.02, reach=.12, soft=(1.5, 1.5)) for s in (1, -1)}; return [jk]
def kimono(x):
    M, on = x.M, x.trunk; parts = []; fl = lambda p, z: on.at(p, z, .009)[0]
    # the body of the kimono: a smooth front that disappears under the coat; the neck opening shows the chest tiles
    ph = np.linspace(-84, 84, 29); top_ = lambda p: min(1.298 + abs(p) * .0021, 1.428); wd = lambda z: min(84, float(EDGE(min(max(z, 1.02), 1.45))) + 28, 84 if z < 1.24 else max(64, 84 - (z - 1.24) * 400)); half = lambda v: wd(.985 + .36 * v); P = np.array([[fl(p * half(v) / 84, .985 + (top_(p * half(v) / 84) - .985) * v) for p in ph] for v in np.linspace(0, 1, 24)]); o = grid('gi', P); (normals(o)[:, 1].mean() > 0) and o.data.flip_normals(); dye(o, M['gi'], 'gi', .12, 14); weights_like(x.body, o, 3); no_arms(o)
    l = [[(s * (.02 + .010 * i), -.1, 1.25 - .05 * i), (s * (.045 + .012 * i), -.1, 1.14 - .03 * i), (s * (.055 + .010 * i), -.1, 1.06)] for i in range(2) for s in (1, -1)]; creases(o, [([on.at(math.degrees(math.atan2(p[0], .11)), p[2], .009)[0] for p in spline(q, 9)], .008, .004) for q in l], .008, .004); o['tris'] = 620; fan = [[(28 - 5 * i + 20 * t * (i / 7 - .4), 1.27 - .03 * i - (.20 - .02 * i) * t) for t in np.linspace(0, 1, 9)] for i in range(7)] + [[(-44 + 3 * i + 14 * t, 1.16 - .02 * i - .11 * t) for t in np.linspace(0, 1, 7)] for i in range(3)]; creases(o, [([on.at(a, z, .009)[0] for a, z in l_], .0065, .0055) for l_ in fan], .0065, .0055, hi=True, seed=8); wrinkle(o, .0009, .03, stretch=(.7, .7, 1.6)); parts.append(o)
    # broad ribbed edge bands: his left one lies on top, as in the picture
    hi_, lo_ = [(80, 1.440), (52, 1.400), (20, 1.348), (3, 1.303), (-12, 1.250), (-28, 1.160), (-39, 1.095), (-47, 1.02)], [(66, 1.400), (50, 1.365), (33, 1.318), (20, 1.276), (6, 1.215), (-7, 1.140), (-17, 1.08), (-27, 1.02)]
    rib = lambda t, q: .0016 * abs(math.sin(q * math.pi * 5)) ** .6 - .0011 + .0006 * math.sin(t * 90 + q * 9); tone = lambda T, Q: np.array(c_('band')) * (.55 + .75 * np.abs(np.sin(Q * math.pi * 5)) ** .5)[:, None]
    for s, h, n in ((-1, .0065, 12), (1, .0115, 22)):
        f = lambda l: [(a * s, z) for a, z in l]; A, B = f(hi_), f(lo_)
        if s < 0: A, B = A[:4] + [(-6, 1.262)], B[:4] + [(8, 1.232)]
        o = cloth_strip(on, A, B, M['gi'], tone, h + .006, n, 4, 'band', rib, e=.10, sink=.0); weights_like(x.body, o, 3); no_arms(o); o['texel'] = 1.5; parts.append(o)
    # chest tiles in the opening: dark rubber below, rounded black armour on it
    P = np.array([[on.at(p, z, .001)[0] for p in np.linspace(-62, 62, 15)] for z in np.linspace(1.30, 1.43, 8)]); o = grid('undersuit', P); (normals(o)[:, 1].mean() > 0) and o.data.flip_normals(); dye(o, M['rub'], 'rub'); weights_like(x.body, o, 2); no_arms(o); parts.append(o)
    F = Ray(x.form, 'front'); T = [[(0, 1.345), (.016, 1.368), (.015, 1.392), (0, 1.398), (-.015, 1.392), (-.016, 1.368)], [(.019, 1.366), (.018, 1.393), (.032, 1.408), (.046, 1.402), (.044, 1.385)], [(.005, 1.402), (.019, 1.397), (.031, 1.411), (.024, 1.424), (.005, 1.422)], [(.036, 1.411), (.050, 1.405), (.064, 1.412), (.058, 1.430), (.030, 1.428)]]
    for i, q in enumerate(T):
        for s in ((1,) if i == 0 else (1, -1)): o = plate(F, [(a * s, z) for a, z in q], M['gun'], 'chest', '#23272A', .0065, .0010, .0030, soft=.004, edge=.5, rim='#8C979C', lstep=.02, name='tile'); o['texel'] = 1.6; parts.append(o)
    return parts
def lapels(x):
    M, on = x.M, x.chestline; parts = []; grey = np.array(c_('grey'))
    for s in (1, -1):
        f = lambda l: [(a * s, z) for a, z in l]; wd = lambda w: [(a + w, z) for a, z in LAP[:4]]
        # lapel: hangs from a pointed corner on the chest and narrows into the piping that runs down to the tails
        O = [(55, 1.022), (48.3, 1.06), (40.0, 1.12), (37.5, 1.18), (43, 1.235), (50, 1.285), (60.5, 1.348)]
        def lift(t, q): r = smoothstep(0, .16, q); return -.010 + .019 * math.sqrt(max(r * (2 - r), 0)) + .003 * math.sin(math.pi * q) * t - .0045 * smoothstep(.93, 1, q)
        cl = np.array([0, .05, .14, .4, .7, .94, 1]); lo = lay_on(on, f(LAP), f(O), 15, cl, lift, 'lapel'); ch = np.r_[0, .02, .05, .1, np.linspace(.15, .90, 24), .92, .935, .95, .965, .98, 1]
        def fine(t, q): d = min((1 - q) * (.012 + .07 * t), (1 - t) * .34); return lift(t, q) - .0009 * math.exp(-((d - .0075) / .0011) ** 2) + .0005 * math.sin(t * 30 + q * 6)
        hi = lay_on(on, f(LAP), f(O), 120, ch, fine, 'lapel')
        for o, n, c in ((lo, 15, cl), (hi, 120, ch)): Tt, Q = np.meshgrid(np.linspace(0, 1, n), c, indexing='ij'); d = np.minimum((1 - Q) * (.012 + .07 * Tt), (1 - Tt) * .34).ravel(); paint(o, M['grey']); k = .62 + .12 * nz(co(o), 16, s, 3) + .35 * (d < .006) - .50 * np.exp(-((d - .0078) / .0012) ** 2); tint(o, np.clip(k, .2, 1.2)[:, None] * grey)
        late(lo, hi); weights_like(x.coat, lo, 1); no_arms(lo); lo['tris'] = 168; lo['texel'] = 1.5; parts.append(lo)
        p, n = on.at(s * 50.5, 1.325, .0095); parts.append(rigid(stud(M, p, n, .0085), 'chest'))
        # the collar leaf, rolled out from the neck to a point over the shoulder
        I = [(.070, -.088, 1.345), (.083, -.068, 1.392), (.090, -.040, 1.445), (.086, -.004, 1.500)]; R = [(.080, -.106, 1.354), (.102, -.090, 1.398), (.118, -.062, 1.462), (.117, -.012, 1.540)]; O = [(.088, -.110, 1.352), (.136, -.092, 1.385), (.184, -.060, 1.432), (.150, .006, 1.522)]
        def leaf(n, m, fn):
            a, b, c = curve(I, n), curve(R, n), curve(O, n); U = np.linspace(0, 1, m); T = np.linspace(0, 1, n); tip = np.interp(T, [0, .30, .64, 1], [0, .55, 1, 0]); P = np.zeros((n, m, 3)); k = 1 / 3
            oc = np.array([np.interp(T, [0, .62, 1], [O[0][j], O[2][j], O[3][j]]) for j in range(3)]).T + np.stack([0 * T, -.006 * np.sin(math.pi * T), 0 * T], 1)
            for j, u in enumerate(U): w = (1 - u) ** 2, 2 * u * (1 - u), u * u; P[:, j] = a * w[0] + (b * 2 - (a + oc) / 2) * w[1] + oc * w[2]
            P[:, :, 0] *= s; return grid('leaf', P), T, U, oc
        def dist(T, U, oc): TT, UU = np.meshgrid(T, U, indexing='ij'); W = np.interp(T, [0, .62, 1], [.02, .115, .05]); return np.where(UU > .5, np.minimum((1 - UU) * W[:, None] * 1.3, 9), 9).ravel()
        lo, *q = leaf(11, 8, None); hi, *qh = leaf(90, 64, None); top = V((s * .3, -.5, 1.62))
        for o, g in ((lo, q), (hi, qh)):
            d = dist(*g); paint(o, M['grey']); ((normals(o) * (np.array(top) - co(o))).sum(1).mean() < 0) and o.data.flip_normals(); k = .62 + .14 * nz(co(o), 15, s + 3, 3) + .35 * (d < .006) - .50 * np.exp(-((d - .0080) / .0012) ** 2); tint(o, np.clip(k, .2, 1.2)[:, None] * grey)
        late(lo, hi); mod(lo, 'SOLIDIFY', thickness=.0035, offset=-1); rigid(lo, 'chest'); lo['tris'] = 2 * 70 * 2 + 64; lo['texel'] = 1.5; parts.append(lo)
    return parts
def stud(M, p, n, r):
    o = plates._lathe('stud', p, n, [(r, -.002), (r, .0015), (r * .80, .0034), (r * .55, .0028), (0, .0036)], 12, M['steel'], '#AEB6BA'); h = plates._lathe('stud', p, n, [(r, -.002), (r, .0014), (r * .9, .0030), (r * .76, .0034), (r * .66, .0026), (r * .58, .0024), (r * .50, .0032), (r * .2, .0036), (r * .18, .0024), (0, .0024)], 40, M['steel'], '#AEB6BA'); k = np.linalg.norm(co(h) - np.array(p), axis=1) / r; tint(h, np.array(c_('#AEB6BA')) * np.where((k > .55) & (k < .72), .15, 1)[:, None]); return late(o, h)
def collar(x):
    """The stand: high behind the helmet, flaring, grey-black outside and dark grey inside, its rim piped."""
    M = x.M; parts = []; n = 33; ph = np.linspace(38, 322, n); a = ph * D2R; side = np.abs(np.sin(a)); back = np.clip(-np.cos(a), 0, 1); f = smoothstep(38, 80, np.minimum(ph, 360 - ph))
    bot = np.stack([np.sin(a) * (.100 + .012 * side), .022 - np.cos(a) * .088, 1.418 - .030 * np.clip(np.cos(a), 0, 1) + .010 * back], 1); top = np.stack([np.sin(a) * (.128 + .034 * side * f), .018 - np.cos(a) * (.085 + .060 * back + .03 * (1 - back)), 1.505 + .030 * f + .006 * back], 1)
    def make(rows, off, lift=0.):
        V_ = np.linspace(0, 1, rows); P = np.zeros((rows, n, 3))
        for j, v in enumerate(V_): c = bot * (1 - v) + top * v; r = c[:, :2] - [0, .02]; r /= np.linalg.norm(r, axis=1, keepdims=True); c[:, :2] += r * (off - .010 * math.sin(math.pi * v) * .6); P[j] = c
        return P
    A, B = make(6, .0045), make(6, 0.); o = grid('stand', np.concatenate([A, B[::-1]])); c = np.array((0, .02, 1.47)); d = (co(o) - c)[:, :2]; m = ((normals(o)[:, :2] * d).sum(1)[:n * 5]).mean(); m < 0 and o.data.flip_normals(); dye(o, M['coat'], 'coat', .1, 12); col = np.tile(np.array(c_('coat')), (len(o.data.vertices), 1)); col[n * 6:] = c_('#34373A'); col[n * 5:n * 7] = c_('pipe'); tint(o, col); w = (co(o)[:, 2] - 1.42) / .12; set_weights(o, ['chest', 'neck'], np.stack([1 - .22 * np.clip(w, 0, 1), .22 * np.clip(w, 0, 1)], 1)); o['nocull'] = 1; parts.append(o)
    P = [V(p) for p in (make(2, .002)[1] + [0, 0, .001])]; q = tube('rim', P, .0036, 6, False); hq = tube('rim', P, .0036, 12, False); [dye(k, M['grey'], 'pipe') for k in (q, hq)]; late(q, hq); set_weights(q, ['chest', 'neck'], np.tile([.78, .22], (len(q.data.vertices), 1))); parts.append(q); return parts
# ---------------------------------------------------------------- the skirt of the coat
def hem_len(ph, seed):
    """How long the cloth is at phi (0..180, same for both halves): long points in front, ragged and split behind."""
    a = np.abs(ph); base = PchipInterpolator([50, 54, 62, 72, 84, 105, 128, 150, 168, 180], [.86, .84, .74, .58, .50, .53, .58, .64, .60, .52])(a); j = nz(np.c_[a * .055, 0 * a, 0 * a], 1, seed, 3) * .055 + nz(np.c_[a * .35, 0 * a, 0 * a], 1, seed + 2, 2) * .018
    for c, w, d in ((70, 1.4, .10), (93, 1.2, .09), (118, 1.6, .13), (141, 1.2, .10), (163, 1.5, .12)): j -= d * np.exp(-((a - c - seed * 1.7) / w) ** 2)
    return base + j * smoothstep(55, 64, a)
def skirt(x):
    M, sk = x.M, x.sk; parts = []
    for s in (1, -1):
        sd = 1 if s > 0 else 4
        def surf(cols, rows, lift, fine):
            A = np.r_[50, 50.4, 52.0, 52.5, np.linspace(55, 180, cols - 4)] if not fine else np.r_[50 + np.linspace(0, 1, 9) * 2.5, np.linspace(53, 180, cols - 9)]; wd = [0, .0012, .0095, .0105] if not fine else list(np.linspace(0, .0125, 9)); L = hem_len(A, sd); Vv = np.linspace(0, 1, rows) ** .92; P = np.zeros((rows, cols, 3)); S_ = np.zeros((rows, cols))
            for i, a0 in enumerate(A):
                for j, v in enumerate(Vv):
                    q = v * L[i]; a = a0 if i >= len(wd) else 50 + wd[i] / (sk.r(s * 50, q) * D2R); f = smoothstep(.03, .35, q); w = .011 * f * math.sin(a * .155 + 1.2 * math.sin(q * 5 + sd) + sd) + .006 * f * math.sin(a * .34 + q * 7 + sd) + (.0022 * f * nzz(a * .4, q * 9, sd) if fine else 0)
                    edge = min(1., (1 - v) * L[i] / .02, (a - 49.9) / 2.5) if lift < 0 else 1.; split = 1.5 * smoothstep(.12, .5, q) * max(0, (a - 150) / 30); P[j, i] = sk.at(s * (a - split), q, w + lift * edge + (.0035 if lift >= 0 else .0035)); S_[j, i] = q
            return P, A, L, S_
        for lift, mat, c in ((0., M['coat'], 'coat'), (-.0045, M['lining'], 'lining')):
            lo = hi = None
            for fine, cols, rows in ((False, 46, 15), (True, 190, 70)):
                P, A, L, S_ = surf(cols, rows, lift, fine); o = grid('tail', P); out = P.reshape(-1, 3) - [0, .0, 0]; n = normals(o); m = (n[:, 0] * out[:, 0] + n[:, 1] * out[:, 1]).mean(); (m * (1 if lift >= 0 else -1) < 0) and o.data.flip_normals(); paint(o, mat); AA = np.tile(A, rows); d = np.tile(np.r_[[0, .0012, .0095, .0105] if not fine else np.linspace(0, .0125, 9), np.full(cols - (9 if fine else 4), .03)], rows); hemd = (np.tile(L, rows) - S_.ravel()); base = np.array(c_(c))[None] * np.clip(1 + .20 * nz(co(o), 9, sd, 3) + .10 * nz(co(o), 40, sd, 2), .4, 1.8)[:, None]
                if lift >= 0:
                    k = ((d < .0092) if fine else (d < .0099)).astype(float); g_ = np.exp(-((d - .0098) / .0008) ** 2) if fine else 0 * d; pipe_ = np.array(c_('pipe'))[None] * np.clip(.86 + .2 * nz(co(o), 30, sd, 3), .3, 1.2)[:, None]; base = base * (1 - k)[:, None] + pipe_ * k[:, None]; base *= (1 - .7 * g_)[:, None]
                    if s > 0 and fine: q = np.abs((AA - 66) * .0030 - (S_.ravel() - .52) * .42); k = ((q < .009) & (hemd > .004) & (S_.ravel() > .36)).astype(float); base = base * (1 - k)[:, None] + pipe_ * .85 * k[:, None]
                wr = np.exp(-(hemd / .012) ** 2); base = base * (1 + .9 * wr)[:, None]; tint(o, np.clip(base, 0, 1)); hl = lambda c_2, n_2, f_2: True
                lo, hi = (o, hi) if not fine else (lo, o)
            H = [(99, .41, .010), (122, .49, .009), (139, .47, .012)]                     # holes the years have torn
            for o in (lo, hi):
                def solid(c, n, f): a = math.degrees(math.atan2(c.x * s, -(c.y - sk.t.a.y))); q = (WAIST - c.z) / .985; return not any(((a - h[0] - sd * 2) * .0045) ** 2 * (1 + .3 * math.sin(q * 90)) + ((q - h[1]) * .55) ** 2 < (h[2]) ** 2 for h in H)
                delete_faces(o, solid); bm = bmesh.new(); bm.from_mesh(o.data)        # torn, not cut: the rim of each hole is pulled to a ragged oval
                for v in [v for v in bm.verts if v.is_boundary]:
                    a = math.degrees(math.atan2(v.co.x * s, -(v.co.y - sk.t.a.y))); q = (WAIST - v.co.z) / .985
                    for h in H:
                        da, dq = (a - h[0] - sd * 2) * .0045, (q - h[1]) * .55; m = math.hypot(da, dq) / h[2]
                        if 0 < m < 2.3: t = math.atan2(dq, da); g = (1.15 + .35 * math.sin(3 * t + h[0]) + .18 * math.sin(7 * t + h[0])) / m; v.co += V(sk.at(s * (h[0] + sd * 2 + da * g / .0045), h[1] + dq * g / .55, 0)) - V(sk.at(s * a, q, 0)); break
                bm.to_mesh(o.data); bm.free()
            late(lo, hi); ch = [x.ch[k + ('L' if s > 0 else 'R')] for k in ('cf', 'cs', 'cb')]; base = body_weights_for(x.body, lo); nm, W = base; [W.__setitem__((slice(None), j), 0) for j, n in enumerate(nm) if n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4', 'thigh', 'shin', 'foot', 'toe'))]; k = W.sum(1) < .05; W[k, nm.index('hips')] = 1; W /= W.sum(1, keepdims=True); W[:, :] *= 1
            multi_chain(lo, ch, (nm, W), lambda p: float(smoothstep(WAIST - .005, WAIST - .11, p.z))); lo['nocull'] = 1; lo['texel'] = 1.0 if lift >= 0 else .7; lo['tris'] = 2 * 45 * 14; parts.append(lo)
    return parts
def nzz(a, b, c): return noise.fractal(V((a, b, c)), 1., 2., 3)
def dress(x):
    """What is sewn and strapped on the coat: seams, the strap over his left chest, armhole straps, sleeve bands and plates, the small guard under the right lapel, the left hip belt."""
    M, jk, on = x.M, x.coat, x.chestline; parts = []; J = x.J
    # piped seams
    for s in (1, -1):
        l = [on.at(s * a, z, .001)[0] for a, z in curve([(66, 1.262), (55, 1.215), (62, 1.15), (78, 1.085), (88, 1.03)], 24)]; seam(jk, l); cordon(jk, l, M['grey'], .0021, 'pipe', .75); seam(jk, [on.at(s * a, z, .001)[0] for a, z in curve([(96, 1.20), (98, 1.10), (100, 1.03)], 14)])
    seam(jk, [on.at(180, z, .001)[0] for z in np.linspace(1.03, 1.40, 24)]); l = [on.at(a, 1.285 - .012 * math.cos((a - 180) * D2R * 2), .001)[0] for a in np.linspace(112, 248, 30)]; seam(jk, l); cordon(jk, l, M['grey'], .0021, 'pipe', .75)
    w = lambda p: 1.; wrinkle(jk, .0011, .020, stretch=(1, 1, .8))
    # light strap across the left chest, worn
    def worn(T, Q): return np.array(c_('grey'))[None] * (np.clip(.78 - .9 * (nz(np.c_[T * 9, Q * 3, 0 * T], 1, 5, 2) > .32) * .6, .2, 1))[:, None]
    A, B = [(44.5, 1.262), (58, 1.256), (76, 1.246)], [(44, 1.290), (57, 1.283), (76, 1.272)]; o = cloth_strip(on, A, B, M['grey'], worn, .0085, 7, 3, 'strap', e=.05); weights_like(jk, o, 1); no_arms(o); o['texel'] = 1.4; parts.append(o)
    for s in (1, -1):
        S = x.sleeve[s]; f = lambda u: u
        # grey band round the sleeve
        ring = lambda v0, v1, h, n: np.stack([[S.at(360 * i / 22, v0 + (v1 - v0) * t, h * (1 if 0 < t < 1 else 0) - .001)[0] for i in range(22)] for t in (0, .08, .5, .92, 1)])
        v0, v1 = (.190, .215) if s > 0 else (.166, .192); hb = bvh_of(jk); axd = V(S.d)
        def rad(u, v):                                                        # how far out the finished cloth really lies here
            p = V(S.at(u, v, 0)[0]); a = V(S.a) + axd * (p - V(S.a)).dot(axd); d = (p - a).normalized(); h = hb.ray_cast(a + d * .16, -d, .15); return a, d, ((h[0] - a).length if h[0] else (p - a).length)
        Rr = np.array([max(rad(360 * i / 44, v)[2] for v in np.linspace(v0 - .006, v1 + .006, 5)) for i in range(44)]); Rr = np.maximum.reduce([np.roll(Rr, j) for j in (-1, 0, 1)]); Rr = np.clip(Rr, None, np.median(Rr) * 1.22); Rr = (np.roll(Rr, 1) + Rr * 2 + np.roll(Rr, -1)) / 4
        def rg(i, v, l): a, d, _ = rad(360 * i / 22, v); return a + d * (Rr[i * 2] + l)
        o = turn_out(grid('cuffband', np.stack([[rg(i, v0 + (v1 - v0) * t, l) for i in range(22)] for t, l in ((0, -.006), (.04, .0035), (.5, .0042), (.96, .0035), (1, -.006))]), True), S); paint(o, M['grey']); tint(o, np.clip(.72 + .2 * nz(co(o), 30, s, 3), .3, 1)[:, None] * np.array(c_('grey'))); weights_like(jk, o, 1); nm_, W_ = weights_of(o); ua = nm_.index('uarm.' + 'RL'[s > 0]); keep = [i for i, n in enumerate(nm_) if n.startswith(('uarm', 'farm'))]; W2 = np.zeros_like(W_); W2[:, keep] = W_[:, keep]; W2[:, ua] += 1 - W2.sum(1); set_weights(o, nm_, W2); o['texel'] = 1.3; parts.append(o)
        # dark strap round the armhole
        # steel plate: left one on two leather layers, right one smaller
        if s > 0: c, w_, h_, u = .156, .054, .040, 66
        else: c, w_, h_, u = .088, .046, .036, 70
        k = S.k[0]; ol = lambda gx, gy, n=1.: [(u + sx * (w_ / 2 + gx) / k, c + sy * (h_ / 2 + gy)) for sx, sy in ((-1, -.62), (-.78, -1), (.78, -1), (1, -.62), (1, .62), (.78, 1), (-.78, 1), (-1, .62))]
        o = plate(S, ol(.012, .011), M['lea'], 'uarm.' + 'RL'[s > 0], 'lea', .007, .002, .003, soft=.006, edge=.5, rim='#7B858B', name='armpad') if 0 else plate(S, ol(.012, .011), M['lea'], 'uarm.' + 'RL'[s > 0], HEX['lea'], .007, .002, .003, soft=.006, edge=.5, rim='#7B858B', name='armpad'); parts.append(o)
        q = plate(S, ol(0, 0), M['silver'], 'uarm.' + 'RL'[s > 0], '#98A4AC', .0075, .0085, .0035, crest=[[(u - w_ * .28 / k, c - h_ * .2, .003), (u + w_ * .28 / k, c - h_ * .2, .003)], [(u - w_ * .28 / k, c + h_ * .2, .003), (u + w_ * .28 / k, c + h_ * .2, .003)]], edge=.5, rim='#E8EEF0', name='armsteel'); q['texel'] = 1.4; parts.append(q)
    return parts
def arm_only(x, P, nw, W, N):
    """From a hand's breadth below the shoulder the sleeve belongs to the arm alone, so that it never drags the side of the coat along."""
    for s in (1, -1):
        faces_in = smoothstep(.25, -.15, N[:, 0] * s); inner = np.maximum(smoothstep(.190, .205, P[:, 0] * s), faces_in * smoothstep(.160, .172, P[:, 0] * s))
        j = lambda k: np.array((x.J[k][0] * s, x.J[k][1], x.J[k][2])); a = j('shoulder'); d = j('elbow') - a; d /= np.linalg.norm(d); v = (P - a) @ d; r = np.linalg.norm(P - a - np.outer(v, d), axis=1); t = smoothstep(.085, .150, v) * inner * smoothstep(.135, .110, r)
        ar = [i for i, n in enumerate(nw) if n.startswith(('uarm', 'farm')) and n.endswith('.' + 'RL'[s > 0])]; no = [i for i in range(len(nw)) if i not in ar]; lost = (W[:, no] * t[:, None]).sum(1); W[:, no] *= (1 - t)[:, None]; W[:, nw.index('uarm.' + 'RL'[s > 0])] += lost
        t = smoothstep(1.225, 1.165, P[:, 2]) * (1 - inner) * (P[:, 0] * s > 0); was = W[:, ar].sum(1); print('note side of the coat held by the arm', round(float((was * (t > .5)).max()), 2), int(((was > .05) & (t > .5)).sum())); lost = was * t; W[:, ar] *= (1 - t)[:, None]; n0 = W[:, no].sum(1); W[:, no] *= (1 + lost / np.maximum(n0, 1e-3))[:, None]; W[:, nw.index('chest')] += np.maximum(0, 1 - W.sum(1))
    return W
def turn_out(o, S):
    c = co(o); ax = np.array(S.a) + np.outer((c - np.array(S.a)) @ np.array(S.d), np.array(S.d)); ((normals(o) * (c - ax)).sum(1).mean() < 0) and o.data.flip_normals(); return o
def pauldron(x):
    """Layered leather and steel on his left shoulder: a pointed front plate and a steel-edged arch on the shoulder, and a polished cup that moves with the arm, closed by a small brass clasp."""
    M = x.M; J = x.J; D = Dome((.168, .006, 1.322), (.104, .104, .106), 1); S = x.sleeve[1]; parts = []; lea = '#2C3035'
    def add(o, w=None, t=1.4):
        o['texel'] = t; w and set_weights(o, [n for n, _ in w], np.tile([k for _, k in w], (len(o.data.vertices), 1))); parts.append(o); return o
    # the cup: a half sleeve of hard leather from the shoulder joint to the middle of the upper arm, with a raised hem
    C = plates.Pipe(S.a, S.a + S.d * .16, [.072, .0885, .0905, .085, .0775], 1, 1.02); k = C.k[0]
    for (v0, v1, a0, a1), th, lf, c, m, rim in (((-.030, .128, -88, 138), .007, .0, lea, 'lea', '#8C979C'), ((.098, .126, -89, 139), .004, .0068, '#30353A', 'lea', '#B9C4C9')):
        ol = [(a, v0) for a in np.linspace(a0 + 26, a1 - 26, 9)] + [(a1 - 6, v0 + (v1 - v0) * .35), (a1, v1 - .012)] + [(a, v1 + .006 * math.cos(a * D2R)) for a in np.linspace(a1 - 8, a0 + 8, 11)] + [(a0, v1 - .012), (a0 + 6, v0 + (v1 - v0) * .35)]; add(plate(C, ol, M[m], 'uarm.L', c, th, lf, .003, lstep=.030, edge=.7, rim=rim, name='cup', back=m == 'lea' and lf == 0))
    cu = over(parts[0]); groove(cu, [(a, .088) for a in np.linspace(-78, 128, 12)], .0018, .0009); groove(cu, [(a, .012 + .010 * math.cos(a * D2R)) for a in np.linspace(-60, 108, 12)], .0016, .0008)
    # the arch over the shoulder: a steel rim showing all round a leather band
    def band(g): u0, u1, v0, v1 = 8 + g, 52 - g, -78 + g * 1.4, 80 - g * 1.4; return [(u0, v) for v in np.linspace(v0 + 6, v1 - 6, 11)] + [(u0 + 5, v1), (u1 - 5, v1)] + [(u1, v) for v in np.linspace(v1 - 6, v0 + 6, 11)] + [(u1 - 5, v0), (u0 + 5, v0)]
    W_ = [('clav.L', .62), ('uarm.L', .38)]
    add(plate(D, band(0), M['silver'], 'clav.L', '#8F999E', .006, .0135, .0026, lstep=.032, edge=.7, rim='#F0F4F4', name='arch', back=True), W_); add(plate(D, band(5.0), M['lea'], 'clav.L', lea, .004, .0190, .0022, lstep=.034, edge=.5, rim='#AEB9BE', name='arch'), W_); a = over(parts[-1]); groove(a, [(30, v) for v in np.linspace(-62, 64, 12)], .0018, .0009)
    # the front plate: a shield that ends in a point below the collar bone, the same over the back
    sh = [(-26, 16), (-6, 6), (16, 4), (27, 12), (31, 50), (29, 84), (18, 92), (9, 108), (-10, 110), (-22, 94), (-30, 68), (-33, 40)]; bk = [(-26, -8), (-4, -4), (16, -6), (26, -14), (28, -54), (20, -76), (2, -84), (-20, -70), (-28, -40)]; W_ = [('clav.L', .7), ('chest', .3)]
    for shp, pt in ((sh, 1), (bk, 0)):
        c_m = np.mean(shp, 0); q = lambda g: [tuple(c_m + (np.array(p) - c_m) * (1 - g / max(np.linalg.norm(np.array(p) - c_m), 1))) for p in shp]
        add(plate(D, q(0), M['silver'], 'clav.L', '#8F999E', .006, .0215, .0026, lstep=.032, edge=.7, rim='#F0F4F4', name='shield', back=True), W_); add(plate(D, q(5.2), M['lea'], 'clav.L', lea, .0042, .0268, .0024, lstep=.034, edge=.5, rim='#AEB9BE', name='shield'), W_)
        if pt: a = over(parts[-1]); groove(a, [(-9 + 11 * math.cos(t), 48 + 15 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 21)][:-1], .0020, .0010, closed=True); groove(a, q(10) + q(10)[:1], .0012, .0006)
    # brass clasp at the lower front corner of the cup
    z = lambda l: [(112 + a / k, .112 + v) for a, v in l]; add(plate(C, z([(-.013, -.024), (.010, -.026), (.013, .012), (.004, .026), (-.012, .024), (-.005, .008)]), M['steel'], 'uarm.L', HEX['brass'], .006, .0110, .0020, soft=.003, edge=.7, rim='#C9AE7E', name='clasp', back=True), None, 1.6); inlay(over(parts[-1]), z([(-.005, -.016), (.004, -.017), (.005, .002), (-.001, .004)]), '#1C160C', .6, d=.0016)
    # leather strap below the cup, round the arm and through the armpit
    ring = np.stack([[S.at(360 * i / 24, v + .012 * math.cos((360 * i / 24) * D2R), h)[0] for i in range(24)] for v, h in ((.070, -.002), (.072, .0045), (.092, .0045), (.094, -.002))]); o = turn_out(grid('armstrap', ring, True), S); dye(o, M['lea'], 'lea', .1); weights_like(x.coat, o, 1); parts.append(o)
    return parts
def ribbon3(x, name, w0, w1, n=18, ragged=True, twist=.5, col='belt', stitched=False, seed=0, base=None, up=(0, 0, 1)):
    """A torn strip of cloth along a string of bones: two-sided, light, with a swallow-tail end; the full-detail one carries weave folds and worn stitches."""
    bones, pts = x.ch[name]; pts = [V(p) for p in pts]; L = sum((b - a).length for a, b in zip(pts, pts[1:])); M = x.M
    def make(n, m, fine):
        C_ = np.array([tuple(p) for p in spline(pts, n)]); d = np.gradient(C_, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); s0 = np.cross(d, np.array((0, -1., .15))); s0 /= np.linalg.norm(s0, axis=1, keepdims=True); t0 = np.cross(s0, d); T = np.linspace(0, 1, n); q = np.linspace(-1, 1, m); a = twist * np.sin(T * 5 + seed) * smoothstep(0, .3, T); S_ = s0 * np.cos(a)[:, None] + t0 * np.sin(a)[:, None]; N = np.cross(d, S_); W = (w0 + (w1 - w0) * T) * smoothstep(-.12, .10, T) * (1 + .10 * np.sin(T * 9 + seed))
        ends = np.zeros((n, m)); ends[-1] = 1; P = C_[:, None] + S_[:, None] * (W[:, None] * q)[..., None] + N[:, None] * (W[:, None] * (.22 * np.sin(q * 2.6 + T[:, None] * 7 + seed)))[..., None]
        if ragged: k = smoothstep(1 - .035 / L * 1.6, 1, T)[:, None]; cut_ = (.052 * (1 - np.abs(q)) ** 1.1 + .007 * np.sin(q * 9 + seed) - .016)[None]; P -= d[:, None] * (k * cut_)[..., None]
        if fine: P += N[:, None] * ((.0009 * np.sin(q * 5.5 + np.sin(T * 9)[:, None] * 1.8) + .0003 * np.sin(q * 21 + np.sin(T * 12)[:, None] * 1.5) + .0008 * np.array([[nzz(t * 14, r * 3, seed) for r in q] for t in T])))[..., None]
        return P, T, q
    out = []; (P, T, q), (H, Th, qh) = make(n, 5, False), make(150, 41, True)
    def shade(T, q):
        TT, Q = np.meshgrid(T, q, indexing='ij'); k = .80 + .09 * np.sin(Q * 5.5 + 1.8 * np.sin(TT * 9)) + .03 * np.sin(Q * 21 + 1.5 * np.sin(TT * 12)) - .22 * np.exp(-((np.abs(Q) - .86) / .03) ** 2); g = np.array([[nzz(t * 10, r * 2.2, seed + 9) for r in q] for t in T]); k = k + .22 * g
        if stitched:
            m1 = np.array([[nzz(t * 46, r * 4.2, seed + 4) for r in q] for t in T]); z = smoothstep(.62, .70, TT) * smoothstep(.985, .96, TT) * smoothstep(.85, .6, np.abs(Q)); k = k * (1 - .80 * z * (np.abs(m1) < .055)) + .12 * z * (m1 > .25)
        return np.clip(k, .12, 1.1).ravel()
    def two(P, T, q, th, nm):
        f = grid(nm, P); b = grid(nm, P); nb = normals(f).reshape(P.shape); e = np.minimum(1, np.minimum(np.abs(np.abs(q)[None] - 1) * 9, ((1 - T) * 30)[:, None]))[..., None]; set_co(b, (P - nb * th * e).reshape(-1, 3)); b.data.flip_normals(); k = shade(T, q)
        for o in (f, b): paint(o, M['belt']); tint(o, k[:, None] * np.array(c_(col)))
        return f, b
    f, b = two(P, T, q, .004, name); hf, hb = two(H, Th, qh, .004, name)
    for o, h in ((f, hf), (b, hb)): late(o, h); chain_weights(o, bones, pts, base); o['nocull'] = 1; o['tris'] = 2 * (n - 1) * 4; o['texel'] = 1.15; out.append(o)
    return out
def build(x):
    parts = upper(x) + kimono(x) + lapels(x) + collar(x) + skirt(x) + dress(x) + pauldron(x); S = x.sleeve[1]
    parts += ribbon3(x, 'armA', .017, .024, 12, seed=1, base='uarm.L', col='grey') + ribbon3(x, 'armB', .012, .017, 10, seed=2, base='uarm.L', col='grey')
    return parts
