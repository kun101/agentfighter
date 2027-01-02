"""Clawdius' trunk: crossed vest of rust linen with a black leather side, charcoal shirt sleeves, the wide strap, and the plates on both shoulders."""
from clw_kit import *
AP, AN = np.array((.166, .010, 1.325)), _unit(np.array((.93, 0, .33)))          # the armhole: a plane
def bodyshell(K, keep, off, name, sub=2):
    """Cloth grown from the body: the mesh, the body's weights on it, and where each point sat on the skin."""
    o = shell(K.body, keep, off, name, sub); f = shell(K.body, keep, lambda c: 0., 'flat', sub); copy_weights(K.body, f, 2); w = weights_of(f); q = co(f).copy(); bpy.data.objects.remove(f); return o, w, q
def move(nm, W, take, into, k):
    if into not in nm: nm = nm + [into]; W = np.hstack([W, np.zeros((len(W), 1))])
    for j, n in enumerate(nm):
        if n != into and n.startswith(take): m = W[:, j] * k; W[:, j] -= m; W[:, nm.index(into)] += m
    return nm, W
def edges_of(o): e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def hollow(o, soft=8, deep=.0022):
    """-1 in the bottom of a fold, +1 on a ridge."""
    e = edges_of(o); P = co(o); S = P.copy(); d = np.bincount(e.ravel(), minlength=len(P))[:, None] + 1
    for _ in range(soft): S = (S + np.stack([np.bincount(e[:, 0], S[e[:, 1], i], len(P)) + np.bincount(e[:, 1], S[e[:, 0], i], len(P)) for i in range(3)], 1)) / d
    return np.clip(((P - S) * normals(o)).sum(1) / deep, -1, 1)
def soothe(o, k, rounds=20):
    e = edges_of(o); P = co(o); d = np.maximum(np.bincount(e.ravel(), minlength=len(P)), 1)[:, None]
    for _ in range(rounds): S = np.stack([np.bincount(e[:, 0], P[e[:, 1], i], len(P)) + np.bincount(e[:, 1], P[e[:, 0], i], len(P)) for i in range(3)], 1) / d; P = P + (S - P) * .6 * k[:, None]
    set_co(o, P); return o
def untangle(o, body, rounds=14):
    for _ in range(3):
        b, n = skin_of(body).near(co(o)); bad = (normals(o) * n).sum(1) < .12
        if not bad.any(): break
        k = np.clip(1.6 - cKDTree(co(o)[bad]).query(co(o))[0] / .012, 0, 1); soothe(o, k, rounds)
    return o
def lip(o, loop, c, k=.72, up=(0, 0, .02)):
    """Turns an open end inwards, so nobody looks into an empty sleeve or leg."""
    bm = bmesh.new(); bm.from_mesh(o.data); T = cKDTree(_arr(loop)); E = [e for e in bm.edges if e.is_boundary and T.query(tuple(e.verts[0].co))[0] < .004 and T.query(tuple(e.verts[1].co))[0] < .004]
    for _ in range(2):
        r = bmesh.ops.extrude_edge_only(bm, edges=E); E = [e for e in r['geom'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
        for v in {v for e in E for v in e.verts}: v.co = V(c) + (v.co - V(c)) * k ** .5 + V(up) * .5
    bm.to_mesh(o.data); bm.free(); o.data.update(); o.data.shade_smooth(); return o
def worn_cloth(o, mat, base, light, seed=0, deep=.0022, amount=1.):
    """Colour of a garment: dark in the folds, rubbed on the ridges, uneven all over."""
    hl = hollow(o, deep=deep); P = co(o); k = np.clip(.55 * np.maximum(hl, 0) + .28 * fb(P, 20, 3, seed) + .12, 0, .8) * amount; c = mixa(base, light, k) * (1 + .50 * np.minimum(hl, 0))[:, None] * (1 + .10 * fb(P, 7, 2, seed + 1))[:, None]; return c, hl
# ---------------------------------------------------------------- vest
def rim_(o, where, n=30):
    """Small loose pieces go, and the open edge is drawn out into a smooth line."""
    bm = bmesh.new(); bm.from_mesh(o.data); seen, parts_ = set(), []
    for f in bm.faces:
        if f in seen: continue
        st, g = [f], []; seen.add(f)
        while st:
            x = st.pop(); g.append(x)
            for e in x.edges:
                for y in e.link_faces:
                    if y not in seen: seen.add(y); st.append(y)
        parts_.append(g)
    big = max(map(len, parts_)); bmesh.ops.delete(bm, geom=[f for g in parts_ if len(g) < big * .2 for f in g], context='FACES')
    for _ in range(3): bmesh.ops.delete(bm, geom=[f for f in bm.faces if where(f.calc_center_median()) and sum(e.is_boundary for e in f.edges) >= 2], context='FACES')
    nb = {v: [e.other_vert(v) for e in v.link_edges if e.is_boundary] for v in bm.verts if v.is_boundary and where(v.co)}
    for _ in range(n):
        new = {v: v.co * .4 + (w[0].co + w[1].co) * .3 for v, w in nb.items() if len(w) == 2}
        for v, c in new.items(): v.co = c
    near = {x for v in nb for e in v.link_edges for x in (e.other_vert(v),) if x not in nb and not x.is_boundary}
    for _ in range(6):
        for v in near: v.co = v.co * .5 + sum((e.other_vert(v).co for e in v.link_edges), V()) / len(v.link_edges) * .5
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o
def vest(K):
    M, body, J = K.M, K.body, K.J
    A0, A1 = V((.185, .012, 1.335)), V((.298, .012, 1.085))
    def onarm(c): q = V((abs(c.x), c.y, c.z)); d = A1 - A0; t = (q - A0).dot(d) / d.length_squared; return t > .22 and (q - A0 - d * t).length < .064
    def keep(c, n, f): x = abs(c.x); return .96 < c.z < 1.455 and not onarm(c) and (x - AP[0]) * AN[0] + (c.z - AP[2]) * AN[2] < .012 and (c.z > 1.19 or x < .205) and c.z < 1.46
    o, (nm, W), F = bodyshell(K, keep, lambda c: .0125, 'vest', 2); nm, W = move(nm, W, ('thigh', 'shin'), 'hips', 1.); nm, W = move(nm, W, ('farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'), 'chest', 1.); nm, W = move(nm, W, ('uarm',), 'chest', 1.); nm, W = move(nm, W, ('clav',), 'chest', .7); nm, W = move(nm, W, ('spine', 'chest'), 'hips', smoothstep(1.065, 1.0, F[:, 2])); set_weights(o, nm, W, smooth=2)
    smooth_mod(o, .5, 34); push_out(o, body, .010)
    for s in (1, -1): trim(o, AP * (s, 1, 1), -AN * (s, 1, 1), .17)
    under = lambda z: np.interp(z, [1.150, 1.175, 1.200, 1.235, 1.270], [.250, .222, .209, .198, .189]); delete_faces(o, lambda q, m, f: not (1.15 < q.z < 1.270 and abs(q.x) > float(under(q.z)))); rim_(o, lambda c: abs(c.x) > .13 and 1.14 < c.z < 1.30)      # the low end of the armhole: his flank stays, the underside of the arm goes
    trim(o, (0, 0, .985), (0, 0, 1)); cr = []
    for a, b in (((-.105, 1.32), (-.075, 1.13)), ((-.125, 1.26), (-.095, 1.10)), ((-.04, 1.17), (.045, 1.115)), ((-.06, 1.135), (.03, 1.10)), ((-.02, 1.30), (.03, 1.20)), ((.11, 1.20), (.10, 1.10))): cr.append((lay(o, [a, ((a[0] + b[0]) / 2 + .008, (a[1] + b[1]) / 2), b]), .010, .006))
    for a, b in (((-.10, 1.32), (-.03, 1.18)), ((.10, 1.33), (.02, 1.17)), ((-.12, 1.16), (-.02, 1.12)), ((.12, 1.14), (.03, 1.12)), ((0, 1.36), (.01, 1.22))): cr.append((lay(o, [a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .01), b], 'back'), .012, .006))
    creases(o, cr, .010, .006, seed=4); push_out(o, body, .006)
    c, hl = worn_cloth(o, M['rust'], 'rust', 'rustl', 5); P = co(o); x, y, z = P.T; lc = mixa('black', C['leather'] * 1.6, np.clip(.30 * np.maximum(hl, 0) + .25 * fb(P, 26, 3, 9), 0, .7)); side = (x > np.interp(z, [1.0, 1.2, 1.33], [.050, .058, .075])) * (y < .088 + .02 * np.sin(z * 9)); c = np.where(side[:, None], lc, c)
    vz = 1.262 + .0 * x; xr = np.interp(z, [1.262, 1.42], [-.012, .030]); xl = np.interp(z, [1.262, 1.42], [-.012, -.060]); v = (z > vz) * (x < xr) * (x > xl) * (y < .0); c = np.where(v[:, None], C['soot'], c); c = c * (1 - .30 * smoothstep(1.13, 1.05, z))[:, None]; setcol(o, M['rust'], c)
    K.vestbvh = bvh_of(o); ex_ = o
    for q in ([(-.002, 1.40), (.002, 1.2), (0, 1.0)], [(-.135, 1.315), (-.06, 1.292), (0, 1.286), (.06, 1.292), (.135, 1.315)]): g = line(o, lay(o, q, 'back')); seam(o, g, .0022, .0042); [topstitch(o, shift(o, g, k * .0042), M['rope'], .0, 1, tone=.45) for k in (1, -1)]
    bandA = [(.052, 1.43), (.022, 1.345), (-.030, 1.240), (-.072, 1.150), (-.098, 1.04), (-.100, .995)]; bandB = [(-.070, 1.425), (-.046, 1.345), (-.012, 1.262), (.014, 1.205)]
    K.lapels = (bandB, bandA)
    for s in (1, -1):                                                          # bound armholes: a broad quilted band
        E = min((e for e in edges(o)), key=lambda e: (sum(e, V()) / len(e) - V(AP * (s, 1, 1))).length); cc = sum((V(p) for p in E), V()) / len(E); l = shift(o, E, .0135, tuple(AP * (-.2 * s, 1, .97))); tape(o, l, M['rust'], .030, .0046, 0, dark=.5, color=tuple(C['rust'] * .80)); lip(o, E, cc, .80, (-.02 * s, 0, -.004))
    sl = [(float(np.interp(z, [1.0, 1.2, 1.33], [.050, .058, .075])), z) for z in np.linspace(1.0, 1.36, 20)]; l = line(o, lay(o, sl)); pipe(o, l, M['hide'], .0018); g = line(o, lay(o, [(.035, 1.0), (.045, 1.1), (.040, 1.19)], 'left')); seam(o, g); topstitch(o, g, M['hide'], .004, 2)
    o['tris'] = 3000; o['texel'] = 1.15; o['nocull'] = 1; return o
def armweight(K):
    bn, bW = weights_of(K.body); bt = cKDTree(co(K.body)); bw = bW[:, [i for i, n in enumerate(bn) if n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'))]].sum(1); return lambda c: bw[bt.query(tuple(c), 24)[1]].mean()
def undershirt(K):
    """Dark shirt in the armpits: nobody looks between vest and sleeve when he lifts an arm."""
    a, b = V(K.J['shoulder']), V(K.J['elbow']); armw = armweight(K)
    def keep(c, n, f): x = abs(c.x); t = (V((x, c.y, c.z)) - a).dot(b - a) / (b - a).length_squared; d = (V((x, c.y, c.z)) - a - (b - a) * t).length; return x > (.150 if c.y < -.02 or c.y > .05 else .135) and 1.08 < c.z < 1.40 and t < .72 and (t < .45 or armw(c) < .90)
    o, (nm, W), F = bodyshell(K, keep, lambda c: .0010, 'undershirt', 1); nm, W = move(nm, W, ('farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'), 'chest', 1.); set_weights(o, nm, W, smooth=2); P = co(o); setcol(o, K.M['dark'], mixa(C['trous'] * .55, C['trous'] * .95, np.clip(.4 + .5 * fb(P, 30, 3, 3), 0, 1))); o['tris'] = 420; o['texel'] = .5; o['nocull'] = 1; return o
def trunk(K):
    """A closed dark shirt under the vest from belt to neck, carried by the chest like the vest: whatever an armhole opens up, there is his body behind it. Cut from the body's own sections without the arms."""
    Q, arm = co(K.body), None; bn, bW = weights_of(K.body); arm = bW[:, [i for i, n in enumerate(bn) if n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'))]].sum(1); ok = (arm < .55) & (abs(Q[:, 0]) < .195) & (Q[:, 2] > .94) & (Q[:, 2] < 1.50); Q = Q[ok]
    zs = np.linspace(.985, 1.452, 48); n = 120; A = np.arange(n) / n * 2 * pi; R = []; c0 = np.array((0., .012))
    for z in zs:
        q = Q[abs(Q[:, 2] - z) < .014]; d = q[:, :2] - c0; U = np.stack([np.sin(A), -np.cos(A)], 1); sup = (d @ U.T).max(0)                       # support in every direction: the taut outline, no hollow where the arm was
        D_ = np.cos(A[:, None] - A[None]); R.append(np.where(D_ > .15, sup[None] / np.maximum(D_, .15), 9).min(1))
    R = np.array(R); ab = np.arctan2(Q[:, 0] - c0[0], -(Q[:, 1] - c0[1])); rb = np.hypot(Q[:, 0] - c0[0], Q[:, 1] - c0[1]); T3 = cKDTree(np.stack([np.sin(ab) * .15, -np.cos(ab) * .15, Q[:, 2]], 1)); dd, kk = T3.query(np.stack([np.broadcast_to(np.sin(A) * .15, R.shape), np.broadcast_to(-np.cos(A) * .15, R.shape), np.broadcast_to(zs[:, None], R.shape)], -1), 6)
    skin_ = np.where(dd < .012, rb[kk], -1).max(-1); R = np.minimum(R, np.where(skin_ > 0, skin_ - .006, 9)); R = np.minimum(gaussian_filter(R, (3.5, 2.), mode=('nearest', 'wrap')), R + .002 + .03 * (skin_ < 0)); R = gaussian_filter(R, (1.2, 1.), mode=('nearest', 'wrap')); P = np.stack([c0[0] + np.sin(A) * R, c0[1] - np.cos(A) * R, zs[:, None] + 0 * R], -1)
    d_ = cKDTree(Q); BN = normals(K.body)[ok]                                               # never outside his own skin
    for _ in range(3): k = d_.query(P.reshape(-1, 3))[1].reshape(P.shape[:2]); h = ((P - Q[k]) * BN[k]).sum(-1); near = np.linalg.norm(P - Q[k], axis=-1) < .03; P = P - BN[k] * (np.maximum(h + .004, 0) * near)[..., None]
    c = np.array((c0[0], c0[1], 0)); cap = lambda row, f, dz: (row - c * (1, 1, 0) - (0, 0, row[0, 2])) * (f, f, 0) + (c[0], c[1], row[0, 2] + dz); P = np.concatenate([[cap(P[0], .08, 0), cap(P[0], .6, -.001)], P, [cap(P[-1], .6, .012), cap(P[-1], .08, .016)]])
    col = mixa(C['trous'] * .50, C['trous'] * .90, np.clip(.4 + .5 * fb(P, 26, 3, 3), 0, 1)); o = sheet_of('trunk', P, col, K.M['dark'], (16, 22), True, t=0, out=lambda p: np.c_[p[:, :2] - c0, 0 * p[:, 2]], soft=.2, texel=.45)
    def fix(x): copy_weights(K.body, x, 3); m, W = weights_of(x); W = np.asarray(W).copy(); m, W = move(m, W, ('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'), 'chest', 1.); m, W = move(m, W, ('clav',), 'chest', .7); m, W = move(m, W, ('thigh', 'shin'), 'hips', 1.); set_weights(x, m, W, smooth=2)
    fix(o); h = bpy.data.objects.get(o.get('hi', '')); h and fix(h); o['tris'] = 99999; o['nocull'] = 1; print('trunk', len(o.data.polygons), co(o).min(0).round(3), co(o).max(0).round(3)); return o
def neckcore(K):
    """A closed dark neck from the shirt up into the hood: bent forward, one looked between scarf and vest through where his neck should be."""
    Q = co(K.body); zs = np.array([1.415, 1.440, 1.465, 1.490, 1.515, 1.540, 1.560]); ce = []; rr = []
    for z in zs:
        q = Q[(abs(Q[:, 2] - z) < .008) & (abs(Q[:, 0]) < .075)]; bk = q[abs(q[:, 0]) < .02][:, 1].max() - .007; w = min(.056, np.percentile(abs(q[:, 0]), 92) - .006); ce.append((0, bk - w, z)); rr.append(w)                       # back edge just under the skin of the nape
    ce, rr = np.array(ce), np.array(rr); print('neck core', rr.round(3), ce[:, 1].round(3)); T = np.r_[zs[0] - .012, zs, zs[-1] + .012]; ce = np.vstack([ce[:1], ce, ce[-1:]]); rr = np.r_[rr[0] * .3, rr, rr[-1] * .3]; t2 = np.linspace(0, len(T) - 1, 40); f = lambda v: np.interp(t2, np.arange(len(T)), v); A = np.arange(40) / 40 * 2 * pi; R = f(rr)[:, None]
    P = np.stack([np.sin(A) * R, f(ce[:, 1])[:, None] - np.cos(A) * R, f(T)[:, None] + 0 * A], -1); o = sheet_of('neckcore', P, np.broadcast_to(C['trous'] * .7, P.shape), K.M['dark'], (8, 11), True, t=0, out=lambda p: np.c_[p[:, 0], p[:, 1] - ce[:, 1].mean(), 0 * p[:, 2]], soft=.05, texel=.3)
    def fix(x): z = co(x)[:, 2]; a, b = smoothstep(1.425, 1.465, z), smoothstep(1.490, 1.540, z); set_weights(x, ['chest', 'neck', 'head'], np.stack([1 - a, a * (1 - b), a * b], 1))
    fix(o); h = bpy.data.objects.get(o.get('hi', '')); h and fix(h); o['tris'] = 99999; o['nocull'] = 1; return o
def armcore(K):
    """A plain arm inside the sleeve and the wraps, in stiff pieces with round ends that turn in one another like ball joints: behind a sleeve that gapes at the armpit, or a wrist bent hard, there is an arm and not the sky."""
    Q = co(K.body); out = []; sh, el, wr = [np.array(K.J[k], float) for k in ('shoulder', 'elbow', 'wrist')]; pal = wr + (wr - el) / np.linalg.norm(wr - el) * .034
    def sec(a, b, t, k):                                                       # middle and free radius of the arm's own section there
        c = a + (b - a) * t; d = (b - a) / np.linalg.norm(b - a); q = Q[Q[:, 0] > .10] - c; h = q @ d; f = q - h[:, None] * d; x = np.linalg.norm(f, axis=1); m = (abs(h) < .010) & (x < .062)
        if m.sum() < 12: return c, .026
        o_ = (f[m].max(0) + f[m].min(0)) / 2; o_ -= d * (o_ @ d); return c + o_, float(np.percentile(np.linalg.norm(f[m] - o_, axis=1), 6)) * k
    for nm, bone, a, b, ts, k in (('root', 'clav', sh * (.42, 1, 1) - (0, 0, .020), sh, (0, .55, 1), 1.), ('upper', 'uarm', sh, el, (0, .35, .7, 1), .84), ('fore', 'farm', el, wr, (0, .3, .7, 1), .86), ('palm', 'hand', wr, pal, (0, .5, 1), .80)):
        se = [sec(a, b, min(t, .97), k) for t in ts]; rr = np.clip([x[1] for x in se], .020, .056); ce = np.array([x[0] for x in se]); nm == 'root' and (rr.__setitem__(slice(None), (.045, .052, .050)), ce.__setitem__(slice(None), [a + (b - a) * t for t in ts])); nm == 'upper' and (rr.__setitem__(0, .052), ce.__setitem__(0, sh), rr.__setitem__(1, .045), ce.__setitem__(1, ce[0] * .5 + ce[2] * .5)); d = (b - a) / np.linalg.norm(b - a); print('arm core', nm, rr.round(3)); T = np.r_[[-rr[0] * .95, -rr[0] * .6], np.array(ts) * np.linalg.norm(b - a), [np.linalg.norm(b - a) + rr[-1] * .6, np.linalg.norm(b - a) + rr[-1] * .95]]; ce = np.concatenate([ce[:1], ce[:1], ce, ce[-1:], ce[-1:]]); RR = np.r_[[rr[0] * .30, rr[0] * .80], rr, [rr[-1] * .80, rr[-1] * .30]]
        for s in (1, -1):
            A = np.arange(28) / 28 * 2 * pi; u = _unit(np.cross(d, (0, 1, 0))); v = np.cross(d, u); t2 = np.linspace(0, len(T) - 1, 40); Tt, Rt = np.interp(t2, np.arange(len(T)), T), np.interp(t2, np.arange(len(T)), RR); Ct = np.stack([np.interp(t2, np.arange(len(T)), ce[:, q]) for q in range(3)], 1); Ct = a + (Ct - a) - ((Ct - a) @ d)[:, None] * d; P = (Ct + d * Tt[:, None])[:, None] + (u * np.cos(A)[None, :, None] + v * np.sin(A)[None, :, None]) * Rt[:, None, None]; P = P * (s, 1, 1); ax = a * (s, 1, 1)
            o = sheet_of('armcore', P, np.broadcast_to(C['trous'] * .75 if nm in ('upper', 'root') else C['leather'] * .8, P.shape), K.M['dark'], (len(T), 7), True, t=0, out=lambda p, ax=ax, d=d * (s, 1, 1): p - ax - ((p - ax) @ d)[:, None] * d, soft=.05, texel=.35); rigid(o, bone + ('.L' if s > 0 else '.R')); h = bpy.data.objects.get(o.get('hi', '')); h and rigid(h, bone + ('.L' if s > 0 else '.R')); o['tris'] = 99999; o['nocull'] = 1; out.append(o)
    return out
def lapels(K, o):
    """The two broad bands that cross on his chest, folded double and stitched along both edges."""
    fr = Ray(bvh_of(o), 'front'); out = []
    for q, w, h, sd, nm in ((K.lapels[0], .0235, .0030, 1, 'lapelin'), (K.lapels[1], .0270, .0062, 2, 'lapel')):
        R, Q = 300, 80; c = _arr(spline([V((a, 0, b)) for a, b in q], R))[:, [0, 2]]; T = _unit(np.gradient(c, axis=0)); S_ = np.stack([-T[:, 1], T[:, 0]], 1); S_ *= np.sign(S_[R // 2, 0]); u = np.linspace(-1, 1, Q)[None]; X = c[:, :1] + S_[:, :1] * u * w; Z = c[:, 1:] + S_[:, 1:] * u * w
        Y = np.zeros((R, Q)); g = [(i, j) for i in range(0, R, 6) for j in range(0, Q, 6)]; y = np.array([[fr.p(X[i, j], Z[i, j]).y for j in range(0, Q, 6)] for i in range(0, R, 6)]); y = np.minimum(y, gaussian_filter(y, (1.5, 1.5), mode='nearest')); ri, qi = np.broadcast_arrays(np.arange(R)[:, None] / 6, np.arange(Q)[None] / 6); Y = map_coordinates(y, [np.minimum(ri, y.shape[0] - 1), np.minimum(qi, y.shape[1] - 1)], order=1, mode='nearest'); Y = gaussian_filter(Y, 3, mode='nearest')
        P3 = np.stack([X, Y, Z], -1); au = abs(u); n = fb(P3, 26, 3, sd); pip = np.exp(-((au - .84) / .055) ** 2); mid = np.exp(-((u - .12) / .035) ** 2); st = groove(au - .68, .03) * (np.sin(np.arange(R)[:, None] * 1.25) > -.2); H = h * (1 - smoothstep(.95, 1., au) * .9) + .0016 * pip - .0012 * mid - .0008 * st + .0010 * n; P = np.stack([X, Y - H, Z], -1)
        col = mixa(C['rustd'] * 1.05, C['rustl'] * .95, np.clip(.24 + .30 * n + .55 * pip - .6 * mid, 0, 1)) * (1 - .45 * st)[..., None] * (1 - .3 * smoothstep(1.13, 1.04, Z))[..., None]; b = sheet_of(nm, P, col, K.M['rust'], (16, 5), t=0, out=lambda p: np.array((0, -1, 0)) + 0 * p, soft=.2, texel=1.3); copy_weights(o, b); b['nocull'] = 1; out.append(b)
    return out
# ---------------------------------------------------------------- sleeves
def sleeves(K):
    M, body, J = K.M, K.body, K.J; el, wr, sh = V(J['elbow']), V(J['wrist']), V(J['shoulder'])
    def along(c): q = V((abs(c[0]), c[1], c[2])); return (q - el).dot(wr - el) / (wr - el).length_squared
    def keep(c, n, f): x = abs(c.x); return (x - AP[0]) * AN[0] + (c.z - AP[2]) * AN[2] > -.030 and x > .135 and along(c) < .30 and (c.z > 1.215 or armw(c) > .42)
    armw = armweight(K)                                                        # under the armpit the bones tell arm from flank
    def off(c): a = along(c); return .010 + .013 * float(smoothstep(-.9, -.5, a)) * float(smoothstep(.20, .02, a))
    o, (nm, W), F = bodyshell(K, keep, off, 'sleeve', 2); nm, W = move(nm, W, ('hand', 'f0', 'f1', 'f2', 'f3', 'f4'), 'farm.L', 0.)
    simulate(o, body, frames=30, pin=lambda c: 1. if (abs(c.x) - AP[0]) * AN[0] + (c.z - AP[2]) * AN[2] < .02 or along(c) > .20 else 0, grow=.10, gravity=.7, bend=.3, stiff=15); push_out(o, body, .005); set_weights(o, nm, W, smooth=2); folds(o, J, 'elbow', 'gi', body=body, k=1.5); L = []; rn = np.random.RandomState(8)
    for s in (1, -1):
        for i, (t0, a0, t1, a1) in enumerate(((.25, 60, .62, 10), (.35, -30, .75, 30), (.45, 110, .85, 60), (.60, 20, .95, 80), (.55, 170, .9, 130), (.70, -60, 1.0, -10), (.3, -100, .7, -150))):
            ax = (el - sh); pts = []
            for k in np.linspace(0, 1, 9): t = t0 + (t1 - t0) * k; a = (a0 + (a1 - a0) * k) * D2R; c = sh + ax * t; d = V((math.cos(a), -math.sin(a), .35 * math.cos(a))).normalized(); h = bvh_of(o).ray_cast(V((c.x + d.x * .2, c.y + d.y * .2, c.z + d.z * .2)), -d, .25) if s > 0 and i >= 0 else (None,); h[0] is not None and pts.append(h[0])
            if s > 0 and len(pts) > 4: L.append((pts, rn.uniform(.009, .013), rn.uniform(.005, .008)))
    creases(o, L + [([V((-p.x, p.y, p.z)) for p in q[::-1]], w, d) for q, w, d in L], .010, .006, seed=6); untangle(o, body); push_out(o, body, .004)
    c, hl = worn_cloth(o, M['dark'], C['trous'] * .9, 'trousw', 21, amount=.75); setcol(o, M['dark'], c); wrinkle(o, .0007, .018); o['tris'] = 3000; o['texel'] = 1.1; o['nocull'] = 1; return o
# ---------------------------------------------------------------- the strap over his right shoulder
SP, SN = np.array((-.037, 0, 1.194)), _unit(np.array((.27, 0, .250)))
def leatherband(rb, tone, edge=1., seed=0):
    def fn(S, F, t):
        x = np.sin(F); e = np.clip((abs(x) - .78) / .2, 0, 1); n = fb(np.stack([S * 30, x * .8, np.cos(F) * .3], -1), 1., 4, seed); g = groove(abs(x) - .74, .045); h = .0012 * smoothstep(.76, .86, abs(x)) - .0011 * g + .0005 * n; k = np.clip(.25 + .5 * n + .55 * edge * smoothstep(.80, .96, abs(x)), 0, 1); return h, mixa(C[tone] * .55 if isinstance(tone, str) else tone * .55, C[tone] * 1.5 if isinstance(tone, str) else tone * 1.5, k) * (1 - .5 * g)[..., None]
    return fn
def overshoulder(over, P, N):
    """The strap's ring lies in one plane and so slips under the arm at the back. From the middle of the back it is led over the top of the shoulder instead, on a second plane through the same two points."""
    a = P[np.argmin(abs(P[:, 2] - 1.215) + 9 * (P[:, 1] < 0))]; c = P[np.argmin(abs(P[:, 2] - 1.375) + 9 * (P[:, 1] > 0))]; t = np.array((-.098, 0., 1.47)); nn = _unit(np.cross(a - t, c - t)); l = taut(over, (a + c + t) / 3, nn, .0035)
    def arc(Q, M_, i, j, want):
        n = len(Q); f = [(i + k) % n for k in range((j - i) % n + 1)]; b = [(i - k) % n for k in range((i - j) % n + 1)]; q = max((f, b), key=lambda I: want(Q[I])); return Q[q], M_[q]
    near = lambda Q, x: int(np.argmin(np.linalg.norm(Q - x, axis=1))); P1, N1 = arc(P, N, near(P, c), near(P, a), lambda Q: -Q[:, 2].min()); P2, N2 = arc(l.P, l.N, near(l.P, a), near(l.P, c), lambda Q: Q[:, 2].max())
    Q, M_ = np.vstack([P1[:-1], P2[:-1]]), np.vstack([N1[:-1], N2[:-1]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.roll(Q, -1, 0) - Q, axis=1))]; u = np.arange(len(P)) / len(P) * d[-1]; I = lambda X: np.stack([np.interp(u, d, np.r_[X[:, k], X[:1, k]]) for k in range(3)], 1); sg = .010 / (d[-1] / len(P))
    Q, M_ = gaussian_filter1d(I(Q), sg, axis=0, mode='wrap'), _unit(gaussian_filter1d(I(M_), sg * 1.5, axis=0, mode='wrap')); print('strap over the shoulder', len(Q), Q.min(0).round(3), Q.max(0).round(3)); return Q, M_
def strapring(K, over):
    M = K.M; l = taut(over, SP, SN, .0035); P, N = overshoulder(over, l.P, l.N); T = cKDTree(P); nrm = lambda t, Q: N[T.query(Q)[1]]; out = []
    o = tube_of('strap', P, .0032, .0225, M['hide'], nrm, (34, 4), (620, 60), True, 5., leatherband(.0225, 'leather', .8, 3), texel=1.25); out.append(rigid(o, 'chest'))
    fr = P[:, 1] < 0; i0 = int(np.argmin(np.where(fr, np.linalg.norm(P - (-.150, P[:, 1].min() * .5, 1.390), axis=1) + 9 * ~fr, 9))); i1 = int(np.argmin(np.where(fr, abs(P[:, 2] - 1.245) + abs(P[:, 0] + .085), 9))); st = 1 if (i1 - i0) % len(P) < (i0 - i1) % len(P) else -1; n = (i1 - i0) * st % len(P); ix = [(i0 + st * k) % len(P) for k in range(n + 1)]; Q = P[ix] + N[ix] * .0062; Nq = N[ix]; K.strapQ = Q
    tp = lambda t: .0285 * np.interp(t, [0, .86, .95, 1.], [1, 1, .62, .06]); o = tube_of('strapend', Q, .0036, tp, M['hide'], lambda t, X: Nq[cKDTree(Q).query(X)[1]], (14, 4), (300, 70), False, 5., leatherband(.0285, C['leather'] * 1.25, 1., 5), texel=1.4); out.append(rigid(o, 'chest'))
    for t in (.24, .55, .80):                                                   # brass-edged loops round both layers
        i = int(t * (len(Q) - 1)); c, nn = Q[i], Nq[i]; d = _unit(Q[min(i + 2, len(Q) - 1)] - Q[max(i - 2, 0)]); b = np.cross(nn, d); w, h = .0335, .0085 if t < .7 else .005
        lo = PL.hull([c + b * x * w + d * y * h + nn * z for x in (-1, 1) for y in (-1, 1) for z in (-.006, .0062)], M['bronze'], 'chest', HEX['brass'], .0016, .5, '#D9B27A', 'loop'); inl = PL.hull([c + b * x * (w - .005) + d * y * (h - .0028) + nn * z for x in (-1, 1) for y in (-1, 1) for z in (.002, .0066)], M['hide'], 'chest', HEX['leather'], .0010, 0, name='inl'); q = bpy.data.objects[inl['hi']]; bpy.data.objects.remove(inl)
        if t < .7: extra(lo, q)
        out.append(lo)
    i = int(np.argmin(np.where(fr, np.linalg.norm(P - (-.030, P[:, 1].min(), 1.188), axis=1), 9))); c, nn = P[i] + N[i] * .003, N[i]; lo = PL._lathe('stud', V(c), V(nn), [(.0145, -.002), (.0135, .0045), (.007, .0095), (0, .0105)], 9, M['bronze'], (1, 1, 1)); hi = PL._lathe('stud', V(c), V(nn), [(.0145, -.002), (.0148, .0025), (.0125, .0045), (.0115, .0040), (.0100, .0070), (.006, .0100), (0, .0110)], 60, M['bronze'], (1, 1, 1)); subsurf(hi, 2); p = co(hi); rel = np.linalg.norm(p - c, axis=1); set_co(hi, p + normals(hi) * (.0018 * fb(p, 260, 2, 3) * (rel < .012))[:, None]); [setcol(o, M['bronze'], 'bronzel') for o in (lo, hi)]; out.append(setpair(rigid(lo, 'chest'), hi)); lo['tris'] = 99999; lo['nocull'] = 1; return out
def armstrap(K, sleeve, s, t=.60, w=.0125):
    a, b = K.at('shoulder', s), K.at('elbow', s); c = a.lerp(b, t); l = taut(sleeve, c, b - a, .0015, .13); T = cKDTree(l.P); o = tube_of('armstrap', l.P, .0026, w, K.M['hide'], lambda q, X: l.N[T.query(X)[1]], (16, 4), (300, 40), True, 5., leatherband(w, 'brown', .9, 7)); copy_weights(sleeve, o, 1); return o
# ---------------------------------------------------------------- shoulder plates
def scrolls(x, y, cx, cy, k=1., flip=1):
    """Engraved tendrils round (cx, cy): distance field of a few spirals, metres."""
    L = []
    for ox, oy, r, a0, turns, sg in ((0, 0, .0085, 0, 1.9, 1), (.017, -.006, .0058, 2.4, 1.6, -1), (.031, -.010, .0040, .6, 1.4, 1), (-.013, .006, .0042, 3., 1.4, -1)): q = np.linspace(0, 1, 90); rr = r * (1 - .86 * q); an = a0 + sg * q * turns * 2 * pi; L.append(np.stack([cx + k * flip * (ox + rr * np.cos(an)), cy + k * (oy + rr * np.sin(an))], 1))
    q = np.linspace(0, 1, 60); L.append(np.stack([cx + k * flip * (-.018 + .062 * q), cy + k * (.010 - .018 * q + .007 * np.sin(q * 9))], 1)); return cKDTree(np.vstack(L)).query(np.stack([x, y], -1))[0]
class Shell:
    """Half a tube round an axis: u from his back (-1) over the outside to the front (1), v along the arm."""
    def __init__(s, c, d, H, R, flare, span, side=1, back=.8, dip=0.): s.c, s.d = np.array(c) * (side, 1, 1), _unit(np.array(d)) * (side, 1, 1); s.H, s.R, s.fl, s.sp, s.b, s.dip = H, R, flare, span * D2R, back, dip; f = np.array((0, -1., 0)); o = np.cross(s.d, f); s.o = _unit(o * np.sign(o[0] * side + 1e-9)); s.f = f
    def dirs(s, u): a = np.where(u < 0, u * s.b, u) * s.sp; return np.cos(a)[..., None] * s.o + np.sin(a)[..., None] * s.f
    def __call__(s, u, v): D = s.dirs(u); vv = v + s.dip * abs(u) ** 2.2; return s.c + s.d * ((vv - .5) * s.H)[..., None] + D * (s.R + s.fl * v ** 2)[..., None]
    def out(s, u, v): return s.dirs(u)
def bronzeplate(seed, sc=(), rim=.0075, base='bronze', leather=False):
    def fn(x, y, d, P):
        r = np.clip(1 - abs(d - rim * .5) / (rim * .5), 0, 1) ** .6; g = groove(d - rim * 1.22, .0011); g2 = groove(d - rim * 1.95, .0008); h = .0034 * r - .0009 * g - .0006 * g2 + hammered(P, .014, .0006, seed); n = fb(P, 30, 4, seed); c = mixa(base, 'bronzed', np.clip(.25 + .6 * n, 0, .85)); c = mixa(c, 'bronzel', np.clip(.75 * r + .5 * np.clip(fb(P, 13, 2, seed + 3), 0, 1) - .1, 0, .9)); c = c * (1 - .65 * g - .5 * g2)[..., None]
        for cx, cy, k, f in sc: q = scrolls(x, y, cx, cy, k, f); e = np.exp(-(q / .0011) ** 2); m = np.exp(-(np.maximum(q - .0016, 0) / .0022) ** 2); h = h + .0013 * e - .0007 * m * (1 - e); c = mixa(mixa(c, C['bronzed'] * .6, .65 * m * (1 - e)), 'bronzel', .8 * e)
        scr = np.clip(fb(np.stack([x * 260 + y * 90, y * 24, 0 * x], -1), 1, 2, seed) - 1.05, 0, 1); return h, mixa(c, 'bronzel', scr)
    return fn
def steel(K):
    """Four plates on his left shoulder, two small ones on the right."""
    M = K.M; out = []; P = [((.166, .006, 1.349), (.80, 0, -.60), .100, .093, .010, 80, 'clav.L'), ((.212, .008, 1.316), (.64, 0, -.77), .090, .0900, .010, 78, 'uarm.L'), ((.240, .010, 1.271), (.52, 0, -.85), .080, .0845, .009, 76, 'uarm.L'), ((.258, .011, 1.224), (.45, 0, -.89), .073, .0790, .008, 74, 'uarm.L')]
    for i, (c, d, H, R, fl, sp, b) in enumerate(P):
        S = Shell(c, d, H, R, fl, sp, 1, .85); hu = 2 * sp * D2R * R * .95; f = hu / 2; sc = [(f * .62, H * .56, .80 if i else .55, 1)] + ([(f * .05, H * .60, .75, -1), (-f * .60, H * .58, .75, -1)] if i else []); o = armour('pauldron', S, hu, H, M['bronze'], b, bronzeplate(40 + i, sc), (6, 13), None, .0055, None, texel=1.6, step=.0015); out.append(o)
    S = Shell((.158, .004, 1.349), (.80, 0, -.60), .090, .085, .006, 62, -1, .9); out.append(armour('spauld', S, 2 * 62 * D2R * .08, .088, M['bronze'], 'clav.R', bronzeplate(50, [(-.045, .05, .6, 1)], .006, C['bronze'] * .8), (5, 9), None, .005, texel=1.4)); S = Shell((.230, .006, 1.265), (.46, 0, -.88), .125, .0800, -.0125, 42, -1, 1.)
    out.append(armour('spauld', S, 2 * 42 * D2R * .078, .125, M['bronze'], 'uarm.R', bronzeplate(51, (), .006, C['bronze'] * .7), (6, 6), None, .005, lambda v: np.interp(v, [0, .7, 1], [1, 1, .86]), texel=1.3)); return out
def parts(K):
    v = vest(K); s = sleeves(K); K.over = [bvh_of(v), bvh_of(s)]; K.sleeve = s; lp = lapels(K, v); out = [v, s, undershirt(K), trunk(K), neckcore(K)] + armcore(K) + lp; out += strapring(K, [v] + lp); out += [armstrap(K, s, 1, .66), armstrap(K, s, -1, .56)]; return out
