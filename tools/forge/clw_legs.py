"""Clawdius below the waist: wide waxed trousers tucked in at the knee, strapped leggings, knee caps, shin guards, instep plates and heavy boots."""
from clw_kit import *
from clw_torso import bodyshell, move, soothe, untangle, lip, worn_cloth, hollow, leatherband
def trousers(K):
    M, body, J = K.M, K.body, K.J
    o, (nm, W), F = bodyshell(K, lambda c, n, f: .385 < c.z < 1.03 and abs(c.x) < .28, lambda c: .010 + (.022 + .012 * float(smoothstep(.66, .80, c.z))) * float(smoothstep(.95, .74, c.z)) * float(smoothstep(.50, .60, c.z)), 'trousers', 2); side = F[:, 0]
    simulate(o, body, frames=44, pin=lambda c: 1. if c.z > .965 else float(smoothstep(.545, .505, c.z)), grow=.09, gravity=.9, bend=.35, stiff=14); push_out(o, body, .006)
    P = co(o); q, n = skin_of(body).near(P); k = np.exp(-(P[:, 0] / .050) ** 4) * smoothstep(.66, .74, P[:, 2]) * smoothstep(.90, .86, P[:, 2]); set_co(o, P + (q + n * .010 - P) * (k * .9)[:, None]); soothe(o, k, 12)
    k = np.clip((side + .006) / .012, 0, 1); ix = nm.index
    for b in ('thigh', 'shin', 'foot', 'toe'):
        if b + '.L' in nm and b + '.R' in nm: a, c = ix(b + '.L'), ix(b + '.R'); t = W[:, a] + W[:, c]; W[:, a], W[:, c] = t * k, t * (1 - k)
    P = co(o); nm, W = move(nm, W, ('spine', 'chest', 'clav', 'uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'), 'hips', 1.); nm, W = move(nm, W, ('thigh', 'shin'), 'hips', np.maximum(smoothstep(.885, .955, P[:, 2]), .55 * np.exp(-(side / .03) ** 2) * smoothstep(.68, .78, P[:, 2]))); set_weights(o, nm, W, smooth=3); trim(o, (0, 0, .410), (0, 0, 1)); trim(o, (0, 0, 1.012), (0, 0, -1))
    soothe(o, smoothstep(.50, .56, co(o)[:, 2]) * smoothstep(1.0, .95, co(o)[:, 2]), 42); push_out(o, body, .008); soothe(o, smoothstep(.50, .56, co(o)[:, 2]) * .6, 8)     # heavy cloth: no crumple from the drape is left, only the shape
    L = []; rn = np.random.RandomState(5); sk = bvh_of(o)
    def run(s, t0, a0, t1, a1, bow=0., n=15):
        th, kn = K.at('hip', s), K.at('knee', s); pts = []
        for k in np.linspace(0, 1, n): c = th.lerp(kn, t0 + (t1 - t0) * k); a = (a0 + (a1 - a0) * k + bow * math.sin(pi * k)) * D2R; dr = V((s * math.cos(a), -math.sin(a), 0)); h = sk.ray_cast(c + dr * .22, -dr, .22); h[0] is not None and pts.append(h[0])
        return pts
    # a = 0 outside, 90 front, 180 inside. Long folds from the hip and the crotch down to the knee; short ones where the cloth is gathered above the shin guard
    for s in (1, -1):
        for t0, a0, t1, a1, bow, w, d in ((.10, 150, .86, 62, 10, .020, .0095), (.20, 172, .97, 112, 8, .019, .0090), (.02, 78, .74, 12, -6, .021, .0080), (.06, 20, .84, -38, 0, .021, .0085), (.10, -60, .90, -98, 0, .021, .0085), (.28, 205, .92, 236, 0, .020, .0085),
                                          (.80, 168, .93, 48, 14, .0150, .0100), (.90, 30, .97, -70, 0, .0150, .0095), (.93, 150, 1.01, 40, 10, .0130, .0085), (.84, 250, .97, 196, 0, .0150, .0090)):
            j = rn.uniform(-7, 7); p = run(s, t0 + rn.uniform(-.02, .02), a0 + j, t1, a1 + j, bow); len(p) > 5 and L.append((p, w, d * (1.5 if t0 >= .8 else 1.3)))
    fine = []
    for s in (1, -1):
        for i in range(12): t0 = rn.uniform(.10, .60); a0 = rn.uniform(-90, 270); p = run(s, t0, a0, t0 + rn.uniform(.25, .42), a0 - rn.uniform(10, 45)); len(p) > 5 and fine.append((p, rn.uniform(.006, .010), rn.uniform(.0014, .0024)))
    creases(o, L, .016, .009, .45, seed=3, wobble=.12); soothe(o, .5 * smoothstep(.50, .56, co(o)[:, 2]), 4); untangle(o, body); P = co(o)
    ax = np.c_[np.sign(P[:, 0]) * np.interp(P[:, 2], [.085, .47], [.17, .138]), np.interp(P[:, 2], [.085, .47], [.052, -.002])]; d = P[:, :2] - ax; r = np.linalg.norm(d, axis=1); k = smoothstep(.535, .495, P[:, 2]); a = np.arctan2(d[:, 1], d[:, 0]); q, n = skin_of(body).near(np.c_[ax + d * .6, P[:, 2]]); tr = np.linalg.norm(q[:, :2] - ax, axis=1) + .0085 + .0025 * abs(np.sin(a * 9 + 1.5 * np.sin(a * 3))) ** .8; P[:, :2] = ax + d * (1 + k * (tr / np.maximum(r, .01) - 1))[:, None]; set_co(o, P); soothe(o, k * .4, 3); push_out(o, body, .005)
    for e in [e for e in edges(o) if e[0][2] < .5]: lip(o, e, sum((V(p) for p in e), V()) / len(e), .80, (0, 0, .018))
    creases(o, fine, .008, .002, .6, hi=True, seed=9, wobble=.2)
    c, hl = worn_cloth(o, M['dark'], C['trous'] * .88, C['trousw'] * .80, 31, deep=.0030, amount=.8); P = co(o); x, y, z = P.T; fr = smoothstep(.03, -.05, y); knee = np.exp(-((z - .56) / .09) ** 2) * fr; up = np.exp(-((z - .76) / .10) ** 2) * fr
    b1 = np.clip(fb(P * (1, 1, .7), 9, 3, 8) * .9 + .15, 0, 1); b2 = np.clip(.5 + .8 * fb(P, 42, 3, 12), 0, 1); c = mixa(c, C['brown'] * .95, np.clip((.22 + .95 * knee + .45 * up) * b1 * b2 * 1.45, 0, .80))                                  # worn through to brown on the knee and the thigh
    sc = np.clip(fb(np.stack([x * 34 + z * 12, z * 10, y * 34], -1), 1, 3, 4) - .62, 0, 1) * (.25 + knee + .8 * up); c = mixa(c, C['brownl'] * .9, np.clip(1.1 * sc, 0, .32)); sp = np.clip(fb(P, 90, 2, 14) - .9, 0, 1) * (.3 + knee + up); c = mixa(c, C['trousw'] * 1.25, np.clip(sp, 0, .5)); du = smoothstep(.60, .46, z) * np.clip(.4 + .7 * fb(P, 14, 3, 6), 0, 1); c = mixa(c, 'dirt', .35 * du); setcol(o, M['dark'], c)
    for s in (1, -1):
        for w in ('outseam', 'inseam'):
            try: q = [p for p in seamline(o, J, w, s) if .44 < p[2] < .95]; seam(o, q); topstitch(o, q, M['rope'], .004, 1, tone=.5) if w == 'outseam' else None
            except Exception as e: print('seam', w, e)
    wrinkle(o, .0002, .007); o['tris'] = 6000; o['texel'] = .95; return [o]
# ---------------------------------------------------------------- lower leg
LEN = .385
def leggings(K):
    """Dark cloth round the calf, wound with leather straps that hold the shin guard."""
    out = []; M = K.M
    for s in (1, -1):
        q = K.shin[s]; n, m = 250, 230; v = np.linspace(.030, .325, n); u = np.arange(m) * 360 / m; Uu, Vv = np.meshgrid(u, v); R0 = np.array([[q.r(a, b) for a in u[::5]] for b in v[::5]]); R0 = regrid(R0[..., None], n, m, True)[..., 0]; a = Uu * D2R; wr = pleats(Vv * 62 + .9 * np.sin(a * 2 + s) + .5 * np.sin(a * 5), .8); H = .0085 + .0026 * (wr - .5) * np.clip(.6 + .8 * np.sin(a + Vv * 20), 0, 1.3) + .004 * smoothstep(.055, .035, Vv); col = mixa('soot', C['coalw'] * .6, np.clip(.15 + .5 * wr * .6 + .25 * fb(np.stack([np.cos(a), np.sin(a), Vv * 12], -1), 2.5, 3, 4), 0, 1))
        for c, w, tl in ((.052, .010, .010), (.108, .0125, -.006), (.160, .010, .008), (.212, .0105, -.007), (.268, .009, .006)):
            d = Vv - c - tl * np.cos(a); k = smoothstep(w + .0012, w - .0008, abs(d)); e = groove(abs(d) - w * .78, .0011); st = fb(np.stack([np.cos(a) * 3, np.sin(a) * 3, d * 60], -1), 1.2, 3, int(c * 1000)); H = H * (1 - k) + (.0135 + .0008 * smoothstep(w * .7, w * .9, abs(d)) - .0008 * e) * k; lc = mixa(C['brown'] * .55, C['brownl'] * .9, np.clip(.35 + .4 * st + .5 * smoothstep(w * .7, w, abs(d)), 0, 1)) * (1 - .5 * e)[..., None]; col = mixa(col, lc, k); col = col * (1 - .5 * np.exp(-((abs(d) - w - .0015) / .0018) ** 2) * (1 - k))[..., None]
        D = (np.cos(a)[..., None] * np.array(q.X) + np.sin(a)[..., None] * np.array(q.Y)); P = np.array(q.a) + np.array(q.d) * Vv[..., None] + D * (R0 + H)[..., None]; o = sheet_of('legging', P, col, M['hide'], (9, 14), True, t=0, out=lambda p, q=q: p - (np.array(q.a) + np.array(q.d) * ((p - np.array(q.a)) @ np.array(q.d))[:, None]), soft=.25); copy_weights(K.body, o); out.append(o)
    return out
def linesdist(x, y, L): return cKDTree(np.vstack([np.stack([np.interp(np.linspace(0, 1, 260), np.linspace(0, 1, len(l)), [p[i] for p in l]) for i in (0, 1)], 1) for l in L])).query(np.stack([x, y], -1))[0]
def copperplate(seed, rim=.0070, lines=(), dent=.0013, keel=0., facet=0.):
    def fn(x, y, d, P):
        r = np.clip(1 - abs(d - rim * .5) / (rim * .5), 0, 1) ** .55; g = groove(d - rim * 1.2, .0012); h = .0036 * r - .0008 * g + hammered(P, .016, dent, seed); h += facet * np.clip(d - rim * 1.3, 0, .034); c = patina(P, None, seed) * (.80, .88, .94); c = mixa(c, 'copperl', np.clip(.70 * r * np.clip(.65 + .6 * fb(P, 50, 2, seed), 0, 1) + (.35 * np.exp(-(abs(x) / .003) ** 2) if keel else 0), 0, .9)) * (1 - .6 * g)[..., None]
        if lines: q = linesdist(x, y, lines); a = np.exp(-(q / .0021) ** 2); b = np.exp(-((q - .0042) / .0014) ** 2); h += .0021 * a - .0006 * b; c = mixa(c, 'copperl', .6 * a) * (1 - .45 * b)[..., None]
        return h, c
    return fn
def chains(J): return [dict(name='shincap' + 'LR'[s < 0], parent='thigh.' + 'LR'[s < 0], pts=[(J['knee'][0] * s, J['knee'][1], J['knee'][2]), (J['knee'][0] * s, J['knee'][1], J['knee'][2] + .03)]) for s in (1, -1)]
def steel(K):
    M = K.M; out = []; K.shin = getattr(K, 'shin', None) or shins(K); out += leggings(K)
    for s in (1, -1):
        L = 'LR'[s < 0]; q = K.shin[s]; kn = K.at('knee', s); pole = np.array((.10 * s, -1, .04)); B = Ball(kn + V((0, .010, .004)), pole, (0, 0, 1), (.108, .114, .116)); tx = lambda u, v, B=B: np.array([tuple(B.p(a * 42, b)) for a, b in zip(np.ravel(u), (46 - 90 * np.ravel(v)))]).reshape(*np.shape(u), 3)
        class Cap:
            def __call__(z, u, v, B=B): return tx(u, v) * 1. + z.out(u, v) * (.006 * (1 - np.minimum(abs(u), 1)) * np.sin(np.clip(v, 0, 1) * pi))[..., None]
            def out(z, u, v, B=B): return np.array([tuple(B.out(a * 42, b)) for a, b in zip(np.ravel(u), (46 - 90 * np.ravel(v)))]).reshape(*np.shape(u), 3)
        o = armour('kneecap', Cap(), .142, .172, M['copper'], 'shincap' + L + '0', copperplate(60 + s, .0088, (), .0012, 0, .30), (9, 8), None, .006, lambda v: np.interp(v, [0, .24, .62, 1.], [.30, 1., .97, .34]), texel=1.5); rp = [Cap()(np.array([[a]]), np.array([[b]]))[0, 0] for a, b in ((.70, .34), (-.70, .34), (.62, .62), (-.62, .62))]; rn_ = [Cap().out(np.array([[a]]), np.array([[b]]))[0, 0] for a, b in ((.70, .34), (-.70, .34), (.62, .62), (-.62, .62))]; extra(o, rivets(rp, rn_, .0062, M['copper'])); out.append(o)
        # shin guard: keel in the middle, sides wrapped half round the calf, raised lines
        v0, v1 = .052, .318; lift = lambda u, v: .0165 + .013 * np.exp(-(abs(u) / .30)) + .006 * smoothstep(.10, 0, v) + .005 * smoothstep(.93, 1, v); S = On(q, 90, 82, v0, v1 - v0, lift, lambda u, v: (0, -.016 * (1 - np.minimum(abs(u), 1) ** 1.3) * (v < .2) * (1 - v / .2) + .010 * (1 - abs(u)) * np.clip((v - .8) / .2, 0, 1))); wf = lambda v: np.interp(v, [0, .10, .55, .9, 1], [.92, 1., .88, .80, .84]); hu, hv = .185, v1 - v0
        ln = [[(k * a_, b_) for a_, b_ in l] for k in (1, -1) for l in ([(.032, .004), (.032, .055), (.062, .085), (.058, .165), (.056, .258)], [(.032, .055), (.020, .120), (.024, .262)])]; o = armour('shinguard', S, hu, hv, M['copper'], 'shin.' + L, copperplate(70 + s, .0068, ln, .0009, 1), (9, 11), None, .005, wf, texel=1.35); out.append(o)
        pr = [(k * .72, t) for k in (1, -1) for t in (.55, .84)]; f = S; P_ = [f(np.array([[a]]), np.array([[b]]))[0, 0] for a, b in pr]; N_ = [f.out(np.array([[a]]), np.array([[b]]))[0, 0] for a, b in pr]; extra(o, rivets(P_, N_, .0040, M['copper']))
        for k in (1, -1):                                                      # side buckles
            for t in (.20, .44, .70):
                e = wf(np.array(t)) * k; p = f(np.array([[e * .99]]), np.array([[t]]))[0, 0]; n = f.out(np.array([[e]]), np.array([[t]]))[0, 0]; d = np.array(q.d); b = np.cross(n, d); b /= np.linalg.norm(b); o = PL.hull([p + n * z + b * x + d * y for x in (-.009, .009) for y in (-.0085, .0085) for z in (-.008, .0055)], M['hide'], 'shin.' + L, HEX['leather'], .0015, .4, HEX['brownl'], 'sidebuckle'); out.append(o)
    return out
def shins(K): return {s: Round(K.bvh, K.at('knee', s), K.at('ankle', s), s, reach=.15, rmax=.075, soft=(2.5, 2)) for s in (1, -1)}
# ---------------------------------------------------------------- boots
def boots(K):
    M, body, J = K.M, K.body, K.J; out = []; b = dup(body, 'boot'); b.vertex_groups.clear(); delete_faces(b, lambda c, n, f: c.z < .225); P, N = co(b), normals(b); set_co(b, P + N * .009); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(b.data); bm.free(); remesh(b, .0055); smooth_mod(b, .6, 16); P = co(b); N = normals(b); toe = smoothstep(-.04, -.11, P[:, 1]); P = P + N * (.006 * toe + .003)[:, None]; P[:, 2] += .018 * smoothstep(.13, .0, P[:, 2]) + .010 * toe * smoothstep(0, .05, P[:, 2]); set_co(b, P); smooth_mod(b, .5, 4)
    for s in (1, -1):
        L = 'LR'[s < 0]; o = dup(b, 'boot'); delete_faces(o, lambda c, n, f: c.x * s > 0 and c.z > .012); trim(o, (0, 0, .016), (0, 0, 1)); trim(o, (0, 0, .190), (0, 0, -1)); subsurf(o, 1); Q = co(o); cy = Q[:, 1]; ax = s * np.interp(cy, [-.12, .05], [.213, .170]); bv = bvh_of(o); top = lambda x, y: bv.ray_cast(V((s * x, y, .3)), V((0, 0, -1)), .4)[0]; mid = lambda y: float(np.interp(y, [-.12, .05], [.213, .170])); sd = {k: [h[0] for h in (bv.ray_cast(V((s * (.18 + k * .2), y, z)), V((-s * k, 0, 0)), .3) for y, z in pts) if h[0] is not None] for k, pts in ((1, [(-.062, .035), (-.052, .06), (-.040, .085)]), (-1, [(-.062, .035), (-.052, .06), (-.040, .085)]))}
        low = dup(o, 'bootlow'); n = fb(Q, 24, 4, 3); hl = hollow(o, 6, .0015); z = Q[:, 2]; c = mixa(C['leather'] * .55, C['brownl'] * .72, np.clip(.22 + .40 * n + .35 * smoothstep(-.05, -.12, cy) + .3 * np.maximum(hl, 0), 0, 1)); c = mixa(c, 'dirt', .5 * smoothstep(.050, .018, z) * np.clip(.5 + .7 * fb(Q, 30, 3, 9), 0, 1)); setcol(o, M['hide'], c)
        yv = [top(mid(-.030), -.030), top(mid(-.056), -.056)]; A = [p for p in yv if p]; wing = lambda k: [p for p in (top(mid(-.056) , -.056), top(mid(-.066) + k * .018, -.066), top(mid(-.082) + k * .034, -.082), top(mid(-.090) + k * .044, -.090)) if p]; seam(o, spline(A, 20), .0016, .0032); [(seam(o, spline(wing(k), 30), .0018, .0034), topstitch(o, spline(wing(k), 30), M['rope'], .0035, 1, tone=.5)) for k in (1, -1) if len(wing(k)) > 2]
        for k in (1, -1):
            pts = [h[0] for h in (bv.ray_cast(V((s * (.172 + k * .15), y, z)), V((-s * k, 0, 0)), .3) for y, z in ((-.012, .026), (.004, .055), (.022, .082), (.042, .112))) if h[0] is not None]; len(pts) > 2 and (seam(o, spline(pts, 30), .0016, .003), topstitch(o, spline(pts, 30), M['rope'], .0035, 1, tone=.5))
        wrinkle(o, .0007, .016); o['tris'] = 1000; o['texel'] = 1.2; o['nocull'] = 1; copy_weights(body, o); nm, W = weights_of(o); nm, W = move(nm, W, ('thigh', 'shin'), 'foot.' + L, smoothstep(.13, .09, co(o)[:, 2])); set_weights(o, nm, W); bpy.data.objects.remove(low); out.append(o)
        # the sole: a welt, a rubber slab and lugs
        E = co(o); E = E[E[:, 2] < .030][:, :2]; c0 = np.array((s * .192, -.030)); th = np.linspace(0, 2 * pi, 181)[:-1]; from scipy.spatial import ConvexHull; E = E[ConvexHull(E).vertices]; Dr = np.stack([np.cos(th), np.sin(th)], 1); E2 = np.vstack([np.linspace(a, b_, 30) for a, b_ in zip(E, np.roll(E, -1, 0))]) - c0; an = np.arctan2(E2[:, 1], E2[:, 0]); i = np.argsort(an); rr = np.interp(th, np.r_[an[i] % (2 * pi)][np.argsort(an[i] % (2 * pi))], np.hypot(*E2.T)[i][np.argsort(an[i] % (2 * pi))], period=2 * pi); rr = gaussian_filter1d(rr, 2, mode='wrap') + .0035
        def slab(n_, prof, det):
            t = np.arange(n_) / n_ * 2 * pi; r = np.interp(t, th, rr, period=2 * pi); y = c0[1] + np.sin(t) * r; arch = np.exp(-((y - .012) / .016) ** 4); Z, R_ = [], []
            for dz, dr in prof:
                lug = (np.sin(np.cumsum(np.r_[0, np.hypot(np.diff(np.cos(t) * r), np.diff(np.sin(t) * r))]) * 2 * pi / .0165) > .45) * (dz < .0105) if det else 0; R_.append(r + dr - .0045 * lug); Z.append(np.maximum(dz, .0062 * arch * (dz < .008)))
            R_, Z = np.array(R_), np.array(Z); P = np.stack([c0[0] + np.cos(t) * R_, c0[1] + np.sin(t) * R_, Z], -1); return np.concatenate([P, np.broadcast_to(np.array((c0[0], c0[1], prof[-1][0])), (1, n_, 3))]) if 0 else np.concatenate([np.broadcast_to(np.array((c0[0], c0[1], .002)), (1, n_, 3)), P])
        lo = gridded('sole', slab(26, ((.0, -.002), (.019, 0), (.0225, -.007)), 0), True); hi = gridded('sole', slab(900, ((0, -.0035), (.0008, -.0012), (.003, 0), (.0100, 0), (.0104, -.0002), (.0125, 0), (.0165, .0002), (.0185, 0), (.0200, -.0018), (.0215, -.0030), (.0225, -.0085)), 1), True)
        for q_, det in ((lo, 0), (hi, 1)): (normals(q_)[:, :2] * (co(q_)[:, :2] - c0)).sum() < 0 and q_.data.flip_normals(); p = co(q_); setcol(q_, M['hide'], mixa(C['leather'] * .6, C['dirt'] * 1.3, np.clip(.45 + .5 * fb(p, 40, 3, 2), 0, 1)) if det else (1, 1, 1))
        lo['tris'] = 99999; lo['nocull'] = 1; copy_weights(body, lo, 1); nm, W = weights_of(lo); nm, W = move(nm, W, ('thigh', 'shin'), 'foot.' + L, 1.); set_weights(lo, nm, W); out.append(setpair(lo, hi)); hi.data.set_sharp_from_angle(angle=40 * D2R)
        # instep plate: a curved band over the arch of the foot
        bv = bvh_of(o); a, b_ = np.array((s * .176, .012, .060)), np.array((s * .190, -.040, .030)); f = _unit(b_ - a); up = _unit(np.cross(np.cross(f, (0, 0, 1.)), f)); sd_ = np.cross(f, up); sd_ = sd_ * np.sign(sd_[0] * s)
        class Ins:
            def dirs(z, u): q = u * 82 * D2R; return np.cos(q)[..., None] * up + np.sin(q)[..., None] * sd_
            def __call__(z, u, v):
                D = z.dirs(u); C0 = a + (b_ - a) * v[..., None] - up * .006; rr_ = np.array([(lambda h: h[3] if h[0] is not None else .04)(bv.ray_cast(V(c_) + V(d_) * .12, -V(d_), .12)) for c_, d_ in zip(C0.reshape(-1, 3)[::1], D.reshape(-1, 3))]).reshape(u.shape); rr_ = gaussian_filter(.12 - rr_, (u.shape[0] * .12, u.shape[1] * .07), mode='nearest'); return C0 + D * (rr_ + .0050 + .003 * np.exp(-v / .08) + .002 * np.exp(-(1 - v) / .08))[..., None]
            def out(z, u, v): return z.dirs(u)
        p = armour('instep', Ins(), .135, .060, M['copper'], 'foot.' + L, copperplate(80 + s, .0060, [[(-.05, .047), (.05, .047)]], .0009), (5, 9), (40, 90), .0045, None, texel=1.4); I = Ins(); uv = [(.80, .72), (-.80, .72), (.80, .3), (-.80, .3)]; extra(p, rivets([I(np.array([[x]] * 1), np.array([[y]]))[0, 0] for x, y in uv[:2]], [I.out(np.array([[x]]), np.array([[y]]))[0, 0] for x, y in uv[:2]], .0045, M['copper'])); out.append(p)
    bpy.data.objects.remove(b); return out
