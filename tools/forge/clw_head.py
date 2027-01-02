"""Clawdius from the shoulders up: pointed hood, shadowed frowning face, mask, heavy scarf with its hanging end, halo of forged blades."""
from clw_kit import *
EYE = np.array((.0337, -.1222, 1.5725)); ER = .0128                            # eyeball of the sculpt
BACK = V((0, .175, 1.592))                                                     # middle of the halo
TAIL = [(.080, -.158, 1.375), (.084, -.166, 1.30), (.088, -.166, 1.215), (.092, -.168, 1.125)]
def chains(): return [dict(name='scarf', parent='chest', pts=TAIL)] + eye_bones({f'{n}{s}': (k * EYE[0], EYE[1], EYE[2] + dz) for n, dz in (('lid', 0), ('brow', .020)) for s, k in (('L', 1), ('R', -1))})
# ---------------------------------------------------------------- face
PUSH = [((14, -152, 1589), (11, 14, 6.5), (-1.5, -4.0, -5.5)), ((0, -160, 1589), (8, 12, 9), (0, -3.0, -3.0)), ((30, -142, 1590), (12, 14, 6), (0, -3.2, -3.0)), ((49, -122, 1597), (14, 16, 8), (0, -2.0, 1.0)), ((31, -136, 1581), (13, 12, 3.4), (0, -1.0, -3.9)), ((34, -136, 1564.5), (13, 12, 4), (0, -.6, 2.3)), ((36, -132, 1548), (16, 16, 9), (0, -2.0, 1.5)), ((0, -150, 1560), (9, 12, 16), (0, -1.6, 0)), ((6, -160, 1596), (2.2, 9, 9), (.9, 1.6, 0))]   # mm: centre, reach, push - brows drawn down and together
def face(P):
    P = np.asarray(P, float).reshape(-1, 3); s = np.where(P[:, 0] > 0, 1., -1.); q = P.copy(); q[:, 0] = abs(q[:, 0]); m = q.copy()
    for c, k, p in PUSH: m += np.exp(-(((q - np.array(c) / 1e3) / (np.array(k) / 1e3)) ** 2).sum(1))[:, None] * np.array(p) / 1e3
    m[:, 0] = (q[:, 0] + (m[:, 0] - q[:, 0]) * np.minimum(1, q[:, 0] / .006)) * s; return m
def head(K):
    M = K.M; out = []; hi = load_body('male', 3); delete_faces(hi, lambda q, m, f: q.z > 1.36 and abs(q.x) < .11); set_co(hi, face(co(hi))); K.face = bvh_of(hi); q = dup(hi, 'soft'); decimate(q, .2); smooth_mod(q, .5, 12); K.soft = bvh_of(q); bpy.data.objects.remove(q)
    delete_faces(hi, lambda q, m, f: q.z > 1.528 and q.y < -.045 and q.z < 1.668); P = co(hi); nk = smoothstep(1.574, 1.562, P[:, 2]) * smoothstep(1.44, 1.47, P[:, 2]) * smoothstep(.05, .01, abs(P[:, 0])) * smoothstep(-.125, -.140, P[:, 1]); P[:, 1] += .010 * nk; set_co(hi, P); N = normals(hi); X = abs(P[:, 0]); z = P[:, 2]; sg = np.sign(P[:, 0])
    c = mixa('skin', C['skin'] * (1.25, .95, .85), np.clip(.35 + .5 * fb(P, 40, 3, 2), 0, 1)) * .74; ez = z - EYE[2]; ex = X - EYE[0]
    def g(cx, cz, wx, wz): return np.exp(-((X - cx) / wx) ** 2 - ((z - cz) / wz) ** 2)
    shade = .80 * g(.034, 1.582, .022, .0055) + .55 * g(.034, 1.561, .020, .006) + .70 * g(.013, 1.574, .007, .010) + .45 * g(.055, 1.572, .012, .014); shade += .75 * smoothstep(.052, .078, X) + .55 * smoothstep(1.606, 1.640, z); wr = .8 * np.exp(-((X - .0062 - .0016 * np.sin((z - 1.59) * 260)) / .0011) ** 2) * smoothstep(1.577, 1.584, z) * smoothstep(1.612, 1.600, z) + .55 * np.exp(-((z - 1.6125 - .0016 * np.sin(P[:, 0] * 90)) / .0011) ** 2) * smoothstep(.040, .02, X) + .45 * np.exp(-((z - 1.6225 - .0014 * np.sin(P[:, 0] * 80 + 1)) / .0011) ** 2) * smoothstep(.036, .015, X)
    c = mixa(c, 'skind', np.clip(shade + wr, 0, .96)); set_co(hi, P - N * (wr * .0011)[:, None])
    lid = np.exp(-((X - EYE[0]) / .0135) ** 4) * smoothstep(EYE[2] - .0005, EYE[2] + .0015, z) * smoothstep(EYE[2] + .0125, EYE[2] + .0065, z) * (P[:, 1] < -.118); brow = np.exp(-((X - .030) / .022) ** 4) * np.exp(-((z - 1.592) / .008) ** 2) * .7; L = P[:, 0] > 0; W = np.stack([lid * L, lid * ~L, brow * L, brow * ~L], 1); W = np.c_[W, np.clip(1 - W.sum(1), 0, 1)]
    setcol(hi, M['skin'], c); hi.name = 'face'; set_weights(hi, ['lidL0', 'lidR0', 'browL0', 'browR0', 'head'], W, smooth=2); hi['tris'] = 2200; hi['texel'] = 3.2; hi['nocull'] = hi['tight'] = 1; out.append(hi)
    fb_ = bvh_of(hi); rn = np.random.RandomState(4); A, B = [], []
    for s in (1, -1):                                                          # eyeball, then the brow: short hairs laid along the ridge
        ec = V((EYE[0] * s, EYE[1], EYE[2])); o = sphere('eye', ER * 1.01, ec, 28, 20); pts = co(o); a = np.hypot(pts[:, 0] - ec.x - .001 * -s, pts[:, 2] - ec.z) / ER; k = np.where((a < .17)[:, None], C['soot'] * .2, np.where((a < .52)[:, None], np.array(hexc('#FFB52E')), np.where((a < .58)[:, None], np.array(hexc('#5A2A08')), np.array(hexc('#B8A48E'))))); k = np.where((pts[:, 1] > ec.y - .003)[:, None], .3, k); setcol(o, M['eye'], k); o['tris'] = 300; o['texel'] = 2; o['nocull'] = 1; out.append(rigid(o, 'head'))
        for i in range(330):
            t = rn.uniform(0, 1); x = .0105 + .050 * t; z0 = float(np.interp(t, [0, .25, .65, 1], [1.5815, 1.5855, 1.5945, 1.5925])) + rn.normal(0, 1) * float(np.interp(t, [0, .3, 1], [.0026, .0025, .0009])); d = np.array((rn.uniform(.6, 1.), 0, rn.uniform(.15, .55) * (1 - t) + .05 - .3 * t)); d /= np.linalg.norm(d); l = rn.uniform(.005, .0085); h = [front(fb_, s * (x + d[0] * l * j), z0 + d[2] * l * j, .0004 + .0006 * j) for j in (0, 1)]; A.append(h[0][0]); B.append(h[1][0])
    br = capsules('brows', _arr(A), _arr(B), .00042, M['hair'], C['soot'] * .35, 4); extra(hi, br); return out
# ---------------------------------------------------------------- mask
def mask(K):
    M = K.M; az = np.linspace(-118, 118, 240) * D2R; top = 1.5535 - .004 * smoothstep(.15, .9, abs(az)) + .0110 * np.exp(-(az / .15) ** 2) - .004 * smoothstep(1.0, 1.7, abs(az)); v = np.linspace(0, 1, 170); Z = top[None] + (1.425 - top[None]) * v[:, None]; A = np.broadcast_to(az, Z.shape); R = np.zeros(Z.shape)
    for i in range(0, 170, 3):
        for j in range(0, 240, 3): h = K.soft.ray_cast(V((math.sin(A[i, j]) * .25, -.035 - math.cos(A[i, j]) * .25, Z[i, j])), V((-math.sin(A[i, j]), math.cos(A[i, j]), 0)), .25); R[i, j] = .25 - h[3] if h[0] is not None else 0
    R = R[::3, ::3]; R[R < .03] = .05; R = gaussian_filter(np.maximum(R, gaussian_filter(R, 2)), (1.6, 1.8), mode='nearest'); R = regrid(R[..., None], 170, 240)[..., 0] + .0042; R = R + .0035 * np.exp(-(A / .22) ** 2) * np.exp(-((Z - 1.55) / .022) ** 2); x = A * .09; y = (v[:, None] - 0) * .12 + 0 * x
    f = lambda c0, w, a, dip, x0=0, sx=.06: a * np.exp(-(((y - c0 - dip * (x / .1) ** 2) / w) ** 2)) * np.exp(-((x - x0) / sx) ** 4)
    H = f(.010, .0032, .0022, .018) + f(.019, .0036, .0026, .010, .01) + f(.031, .004, .0015, -.020, -.03, .05) + f(.046, .005, .0018, .030, .035, .05) + f(.058, .005, .0020, .045, -.03, .05) + f(.074, .005, .0022, .055, .0, .08) + .0026 * smoothstep(.006, .001, y) + .0006 * fb(np.stack([x * .5, y * 2, x * 0], -1), 60, 3); R = R + H
    P = np.stack([np.sin(A) * R, -.035 - np.cos(A) * R, Z], -1); t = np.clip((H - .0006) / .0025, 0, 1); col = mixa(C['mask'] * .62, C['mask'] * 1.5, t) * (1 + .10 * fb(P, 30, 3, 8))[..., None]; o = sheet_of('mask', P, col, M['soft'], (16, 26), t=.0025, out=(0, -.02, 1.5), texel=1.7); blend(o, 'head', 'neck', lambda p: smoothstep(1.465, 1.425, p[:, 2])); return [o]
# ---------------------------------------------------------------- hood
HK = [[(0, -.170, 1.634), (.035, -.165, 1.612), (.069, -.151, 1.574), (.096, -.133, 1.529), (.111, -.116, 1.486), (.084, -.096, 1.440)], [(0, -.136, 1.690), (.049, -.130, 1.668), (.091, -.112, 1.618), (.114, -.094, 1.556), (.125, -.080, 1.494), (.110, -.060, 1.428)],
    [(0, -.055, 1.734), (.056, -.050, 1.710), (.101, -.040, 1.648), (.119, -.028, 1.572), (.128, -.016, 1.494), (.128, 0, 1.418)], [(0, .048, 1.724), (.056, .050, 1.696), (.096, .052, 1.630), (.108, .058, 1.560), (.116, .064, 1.490), (.118, .070, 1.414)], [(0, .116, 1.668), (.030, .122, 1.640), (.046, .128, 1.588), (.052, .130, 1.530), (.054, .128, 1.474), (.052, .122, 1.412)], [(0, .122, 1.660), (0, .134, 1.630), (0, .141, 1.580), (0, .142, 1.526), (0, .139, 1.470), (0, .132, 1.410)]]
def cutrow(o, r, rows, cols):
    """Opens the game mesh along row r of its grid (both skins), so front and back get their own flat piece of the picture instead of one squeezed dome."""
    bm = bmesh.new(); bm.from_mesh(o.data); n = rows * cols; f = lambda v: v.index % n // cols == r; E = [e for e in bm.edges if f(e.verts[0]) and f(e.verts[1]) and len(e.link_faces) == 2]; bmesh.ops.split_edges(bm, edges=E); bm.to_mesh(o.data); bm.free(); o.data.update(); print('hood cut', r, len(E)); return o
def hood(K):
    M = K.M; A = np.array(HK); B = A[:, ::-1] * (-1, 1, 1); A = np.concatenate([B, A[:, 1:]], 1); R, Q = 240, 380; P = keys(A, R, Q); N = gnorm(P); N *= np.sign((N * (P - np.array((0, -.02, 1.56)))).sum()); S, U = metric(P); u = np.linspace(-1, 1, Q)[None] + 0 * S; s = S; au = abs(u)
    sway = fb(P * (1, .6, .5), 9, 2, 3); q = s * 30 + 1.1 * sway + .8 * np.sin(au * 5)                                             # long soft folds that run down beside the face
    fold = (.5 + .5 * np.sin(q)) ** 1.6 * smoothstep(.34, .62, au) * smoothstep(.006, .035, s) * (.6 + .4 * np.sign(u) * fb(P, 7, 1, 9)); low = (.5 + .5 * np.sin(s * 62 + 2 * sway)) ** 1.5 * smoothstep(.74, .96, au); crown = fb(P * (1, 1, .6), 16, 2, 6) * smoothstep(.5, .1, au)
    nape = pleats(P[..., 2] * 27 + .9 * sway + 2.4 * abs(P[..., 0]) * 9, .8) * smoothstep(1.585, 1.50, P[..., 2]) * smoothstep(.0, .09, P[..., 1]); H = .0075 * nape + .0058 * fold + .0050 * low + .0014 * crown; rim = smoothstep(.0155, .0125, s); rough = fb(np.stack([u * 1.6, s * 2, 0 * s], -1), 34, 3, 2); H += .0022 * rim * (1 + .35 * rough) - .0022 * groove(s - .0152, .0014) + .0012 * np.sin(u * 260) * np.exp(-s / .010) * smoothstep(.1, .2, au)
    side = .30; cs = groove(U - U[:, Q // 2:Q // 2 + 1], .0016); cr = groove(abs(U - U[:, Q // 2:Q // 2 + 1]) - .0042, .0022); ss = sum(groove(U - at(U[..., None], np.linspace(0, 1, R), .5 + k * side / 2)[..., 0][:, None], .0015) for k in (1, -1)) * (s < .135); sr = sum(groove(abs(U - at(U[..., None], np.linspace(0, 1, R), .5 + k * side / 2)[..., 0][:, None]) - .0038, .0022) for k in (1, -1)) * (s < .14); H += -.0016 * cs + .0011 * cr - .0016 * ss + .0011 * sr; r0 = int(np.argmin(np.where(np.arange(R) < R // 5, 9, abs(P[:, Q // 2, 1] - .040))) / (R - 1) * 16 + .5); ie = min(R - 1, int(r0 / 16 * (R - 1) + .5)); ds = S - S[ie:ie + 1]; es = groove(ds, .0017); er = groove(abs(ds) - .0046, .0024); H += -.0018 * es + .0013 * er; cs = np.maximum(cs, es); cr = np.maximum(cr, er)        # a seam over the crown from ear to ear: front and back are cut separately
    P = P + N * H[..., None]; P[0] += np.stack([0 * u[0], .0012 * rough[0], .0022 * rough[0]], -1); ridge = np.clip((H - gaussian_filter(H, 9)) / .0016, -1, 1)
    worn = np.clip(.30 * np.maximum(ridge, 0) * (1 + smoothstep(.02, .1, P[..., 1])) + .18 * smoothstep(.02, .1, P[..., 1]) * np.clip(.5 + fb(P, 13, 3, 31), 0, 1) + .55 * np.exp(-s / .010) * (.6 + .6 * rough) + .30 * smoothstep(.45, .8, au) * np.maximum(sway, 0) + .35 * (cr + sr) * np.clip(.4 + fb(P, 70, 2, 4), 0, 1) + .16 * fb(P, 22, 3, 12), 0, .8); col = mixa('coal', 'coalw', worn) * (1 + .42 * np.minimum(ridge, 0))[..., None] * (1 - .35 * cs - .35 * ss)[..., None]; col = mixa(col, 'soot', .35 * smoothstep(1.47, 1.42, P[..., 2]))
    o = sheet_of('hood', P, col, M['dark'], (17, 34), t=.0045, out=(0, -.02, 1.56), inner=.42, texel=1.45); o['nocull'] = 1; K.hoodP = P; cutrow(o, r0, 17, 34)
    N2 = gnorm(P); N2 *= np.sign((N2 * (P - np.array((0, -.02, 1.56)))).sum()); ex = []; rn = np.random.RandomState(7); tr = .0145 / S[-1].mean()
    for a, b, sd in ((.03, .30, 1), (.68, .97, 2)): ex.append(stitches(P, N2, [(tr * .7, a), (tr * .7, b)], M['rope'], C['coalw'] * .85, .0075, .0115, .0009, .45, True, .35, sd))       # the rim is sewn by hand, over and over
    ex.append(stitches(P, N2, [(tr * .7, .30), (tr * .7, .68)], M['rope'], C['coalw'] * .85, .0070, .0110, .0009, .5, True, .4, 5))
    for k in (1, -1):
        c0 = .5 + k * side / 2; ex.append(stitches(P, N2, [(.03, c0), (.34, c0)], M['rope'], C['coalw'] * 1.3, .0080, .0070, .0007, .5, True, .5, 11 + k)); ex.append(stitches(P, N2, [(.02, .5 + k * .011), (.95, .5 + k * .011)], M['rope'], C['coalw'] * 1.05, .0052, .0036, .0005, 0, False, .1, 3))
    ex.append(stitches(P, N2, [((ie + 6) / (R - 1), .05), ((ie + 6) / (R - 1), .95)], M['rope'], C['coalw'] * 1.15, .0062, .0044, .0006, 0, False, .2, 13)); ex.append(stitches(P, N2, [(ie / (R - 1) + .02, .5), (.93, .5)], M['rope'], C['coalw'] * 1.25, .0095, .0085, .0007, .4, True, .4, 15))
    F0, F1 = [], []
    for i in range(420): c0 = rn.uniform(.02, .98); p = at(P, 0., c0); d = np.array((rn.normal(0, .5), rn.uniform(-.4, .2), rn.uniform(-1, .25))); F0.append(p); F1.append(p + d * rn.uniform(.002, .006))
    ex.append(capsules('fray', np.array(F0), np.array(F1), .00035, M['rope'], C['coalw'] * .95, 4)); extra(o, *ex)
    gap = np.linalg.norm(P[-1, :Q // 2] - P[-1, ::-1][:Q // 2], axis=1); print('hood: the two halves at the back are apart by', gap.round(4)[::20]); kr = [int(np.argmin(abs(S[-1].mean() - S.mean(1) - w_))) for w_ in (.020, .010, .003)]      # a strip sewn in behind that seam, so nobody looks through it
    ins = lambda X, r_: X - N2[r_] * .0060; L_, R_ = [ins(P[r_], r_)[:Q // 2] for r_ in kr], [ins(P[r_], r_)[::-1][:Q // 2] for r_ in kr]; G = gaussian_filter1d(np.stack(L_ + R_[::-1], 1), 5, axis=0, mode='nearest'); b = sheet_of('hoodback', G, np.broadcast_to(C['coal'] * .55, G.shape), M['dark'], (12, 6), t=0, out=(0, -.02, 1.56), soft=.1, texel=.5); b['nocull'] = 1
    for q in (o, b): W = smoothstep(1.500, 1.435, co(q)[:, 2]); set_weights(q, ['head', 'neck'], np.stack([1 - W, W], 1))
    return [o, b]
# ---------------------------------------------------------------- scarf: four heavy turns and the end that hangs down his left chest
def turn(K, name, rx, ryf, ryb, zf, zs, zb, dx, r, h, ske=0., ph=0., seed=0, amp=1., lo=(40, 9), base='chest', over=None):
    """One turn of the scarf: an oval round the neck that droops in front. r, h = half thickness and half height of the roll."""
    th = np.linspace(0, 2 * pi, 73)[:-1]; c, s = np.cos(th), np.sin(th); pts = []                                                   # 0 front, 90 his left
    for a, ca, sa in zip(th, c, s):
        z = (zf if ca > 0 else zb) * abs(ca) ** 1.5 + zs * (1 - abs(ca) ** 1.5) + ske * sa; x = dx * max(ca, 0) + rx * sa; y = .012 - (ryf if ca > 0 else ryb) * ca; d = V((sa, -ca, 0))
        if over: h_ = max([.30 - q[3] for q in (b.ray_cast(V((0, .012, z + dz)) + d * .30, -d, .30) for b in over for dz in (-.6 * h, 0)) if q[0] is not None] + [0]); l = math.hypot(x, y - .012); k = max(1., min((h_ + r * .8) / l, 1.25)); x, y = x * k, .012 + (y - .012) * k
        pts.append((x, y, z))
    pts = gaussian_filter1d(np.array(pts), 2.2, axis=0, mode='wrap')
    def N(t, P): a = np.arctan2(P[:, 0] - dx * .3, -(P[:, 1] - .012)); return np.stack([np.sin(a), -np.cos(a), .55 * np.ones_like(a)], 1)
    def fn(S, F, t):
        a = t * 2 * pi; w = F / pi + .30 * np.sin(a + ph) + .16 * np.sin(2 * a + ph * 2) ; p = pleats(w * 2.4 + .5, .7); p2 = pleats(w * 5.2 + 1.3 * np.sin(a + 1 + ph), .9); pinch = .55 + .45 * np.sin(a * 1. + ph + 2.1); n = fb(np.stack([np.cos(a) * 3, np.sin(a) * 3, F * 1.1], -1), 1.6, 3, seed); h_ = amp * (r * .55 * (p - .6) * (1 - .35 * pinch) + r * .12 * (p2 - .5) + r * .10 * n); return h_, mixa(C['scarf'] * .42, C['scarf'] * 1.28, np.clip(.25 + .75 * p * (.75 + .25 * p2) + .18 * n, 0, 1))
    def rb(t): a = t * 2 * pi; return h * (1 + .22 * np.sin(a + ph) + .12 * np.cos(2 * a + ph))
    o = tube_of(name, pts, r, rb, K.M['soft'], N, lo, (620, 110), True, 2.3, fn, texel=1.25); return o
def scarf(K, over):
    out = []; T = [('scarf0', .158, .158, .118, 1.372, 1.432, 1.440, -.026, .022, .046, .036, .4, 1, 1., (40, 9), 'chest', over), ('scarf1', .138, .150, .105, 1.412, 1.450, 1.452, -.012, .022, .040, .034, 2.0, 2, 1., (40, 9), 'chest', over), ('scarf2', .112, .128, .098, 1.438, 1.462, 1.470, .000, .019, .031, .014, 3.6, 3, 1., (34, 8), 'neck', None), ('scarf3', .088, .108, .088, 1.452, 1.476, 1.480, 0, .016, .024, .008, 5.0, 4, 1., (26, 7), 'neck', None)]
    for a in T: o = turn(K, *a[:13], a[13], a[14], a[15], a[16]); blend(o, 'chest', 'neck', lambda p, b=a[15]: (.15 if b == 'chest' else .6) + 0 * p[:, 0]); out.append(o)
    R, Q = 220, 110; v = np.linspace(0, 1, R)[:, None]; u = np.linspace(-1, 1, Q)[None]; X0 = np.array(TAIL); ax = PchipInterpolator(np.linspace(0, 1, 4), X0)(v[:, 0]); wd = .047 + .006 * np.sin(v * 5 + 1) + .006 * v; x = ax[:, :1] + u * wd; fr = Ray(over[0], 'front'); Z = ax[:, 2:3] + 0 * u - .012 * np.sin(u * 2) * v; Y = np.zeros((R, Q))
    cy = np.array([[fr.p(a, b).y for a in np.linspace(.02, .15, 14)] for b in np.linspace(1.08, 1.40, 20)]); cy = gaussian_filter(cy, 1.5); Y = map_coordinates(cy, [(Z - 1.08) / .32 * 19, (x - .02) / .13 * 13], order=1, mode='nearest') - .010
    w = u * 1.55 + .30 * np.sin(v * 4) + .3; p = pleats(w, .6); p2 = pleats(u * 4.1 + .8 * np.sin(v * 3), .9); H = .0110 * (p - .3) + .0016 * p2 + .0012 * fb(np.stack([u * .05 + 0 * v, 0 * u + 0 * v, v * .25 + 0 * u], -1), 40, 3); H *= 1 - .3 * smoothstep(.8, 1, v); P = np.stack(np.broadcast_arrays(x, Y - H - .002, Z), -1); S, U = metric(P); Ln = S[-1].mean(); col = mixa(C['scarf'] * .45, C['scarf'] * 1.35, np.clip(.28 + .55 * p * (.7 + .3 * p2) + .22 * fb(P, 40, 3), 0, 1)) * (1 - .35 * smoothstep(.75, 1, v) * np.clip(.5 + fb(P, 30, 2, 5), 0, 1))[..., None]
    hole = torn_mask(P, S, None, Ln - .004, 3, 40, .035, .0) ; o = sheet_of('scarfend', P, col, K.M['soft'], hole=hole, tris=620, t=.006, out=lambda p: np.array((0, -1, 0)) + 0 * p, texel=1.2); chain_weights(o, ['scarf0', 'scarf1', 'scarf2'], TAIL, 'chest'); o['nocull'] = 1; out.append(o); return out
# ---------------------------------------------------------------- halo
BLADES = [(114, .470, 1), (78, .452, 1), (46, .466, 1), (13, .474, 1), (-16, .462, 1), (148, .458, 1), (178, .472, 1), (209, .470, 1), (96, .330, 0), (131, .335, 0), (62, .325, 0), (29.5, .340, 0), (-1.5, .325, 0), (163, .340, 0), (193.5, .345, 0)]
def halo(K):
    """A forged ring of riveted pieces, eight heavy blades and six spikes, one rigid thing on the upper back."""
    M = K.M; out = []; RR = .170; rn = np.random.RandomState(12); cy = BACK.y; ctr = np.array(BACK); pt = lambda a, r, y=0.: ctr + np.array((math.cos(a * D2R) * r, y, math.sin(a * D2R) * r)); Y = (0, -1, 0); ex = []
    arc = [pt(a, RR + .002 * math.sin(a * .3)) for a in np.linspace(-30, 226, 40)]; blocks = sorted(b[0] for b in BLADES)
    def ring(S, F, t):
        a = -30 + 256 * t; d = np.min(np.abs(a[..., None] - np.array(blocks)), -1); P3 = np.stack([np.cos(a * D2R) * RR + np.cos(F) * .015, np.sin(F) * .02, np.sin(a * D2R) * RR], -1); cut_ = groove(d - 4.6, .55); return -.0025 * cut_ + .0007 * fb(P3, 70, 3, 2) + .0022 * smoothstep(4.6, 4.2, d), patina(P3 + ctr, None, 3) * (1 - .6 * cut_)[..., None]
    o = tube_of('ring', arc, .0105, .0165, M['copper'], Y, (34, 6), (1100, 48), False, 4., ring, texel=1.2); out.append(o)
    o = tube_of('ringin', [pt(a, RR - .001, -.0115) for a in np.linspace(-28, 224, 30)], .0055, .0065, M['hide'], Y, (30, 4), (700, 20), False, 3., lambda S, F, t: (.0009 * fb(np.stack([S * 30, F, 0 * S], -1), 1, 2), mixa('brown', 'black', np.clip(.4 + .5 * fb(np.stack([S * 20, F, 0 * S], -1), 1, 3, 4), 0, 1)))); out.append(o)
    for i, (a, L, big) in enumerate(BLADES):
        d = np.array((math.cos(a * D2R), 0, math.sin(a * D2R))); s = np.array((-d[2], 0, d[0])); r0 = RR - (.034 if big else .024); w = .0365 if big else .0175; th = .0145 if big else .0095; flip = rn.choice((-1, 1)) if big else 1; lean = rn.uniform(-.016, .004); n = 9 if big else 6
        tip = .84 if big else .30; T = [0, .10, .17, .26, .6, tip, .93, 1.] if big else [0, .12, .2, .35, .7, 1.]; wd = [.72, 1.0, .98, .86, .96, 1.06, .50, .02] if big else [.8, 1., .9, .75, .42, .02]
        f = lambda tt, T=T, q=wd, k=w: k * np.interp(tt, T, q); ft = lambda tt, T=T, big=big, k=th: k * np.interp(tt, [0, .1, .2, tip if big else .5, 1], [1, 1, .95, .85 if big else .6, .05]); pts = [ctr + d * (r0 + (L - r0) * t) + s * (flip * w * .62 * max(0, (t - tip) / (1 - tip)) ** 1.1 if big else 0) + np.array((0, lean * t, 0)) for t in np.linspace(0, 1, 60)]
        def fn(S, F, t, i=i, a=a, w=w, big=big):
            P3 = np.stack([S * d[0] + np.sin(F) * w * s[0], np.cos(F) * .012, S * d[2] + np.sin(F) * w * s[2]], -1) + ctr + d * r0; e = abs(np.cos(F)); rg = groove(abs(np.sin(F)), .09); ed = np.exp(-((1 - abs(np.sin(F))) / .05)); nick = np.clip(fb(np.stack([S * 90, np.sign(np.sin(F)), 0 * S + i], -1), 1, 2, 7) - .55, 0, 1) * ed
            h = -.0005 * np.clip(fb(P3, 38, 2, 20 + i), 0, 1) + .00018 * fb(P3, 150, 2, i) - .0009 * nick; c = patina(P3, None, 30 + i, k=1.); c = mixa(c, 'copperl', np.clip(.75 * ed + .55 * rg * np.clip(.5 + fb(P3, 60, 2, 3), 0, 1), 0, .9)); c = mixa(c, 'soot', .55 * smoothstep(.10, .0, t)); return h, c
        o = tube_of('blade' if big else 'spike', pts, ft, f, M['copper'], Y, (8 if big else 5, 4), (260 if big else 160, 64), False, 1.12, fn, texel=1.25); _steps(o, T, pts, f, ft, d, s); out.append(o)
        c0 = pt(a, RR); hw = (.0210 if big else .0110); hh = .0145; cl = []; clamp_ = PL.hull([c0 + s * x * hw + d * z * hh + np.array((0, y, 0)) for x in (-1, 1) for z in (-1, 1) for y in (-.0135, .0125)], M['copper'], 'chest', '#4A2818', .003, .5, HEX['copperl'], 'clamp'); out.append(clamp_)
        N_ = (0, -1, 0); ex.append(rivets([c0 + s * k * hw * .55 + np.array((0, -.0135, 0)) for k in ((-1, 1) if big else (0,))], [N_] * (2 if big else 1), .0042, M['copper'])); extra(clamp_, ex[-1])
    st = []
    for a in (-25, 5.5, 21, 38, 54, 70, 87, 104, 122.5, 139.5, 155.5, 170.5, 186, 201.5, 218):                                                           # straps that bind the pieces
        c0, d = pt(a, RR), np.array((math.cos(a * D2R), 0, math.sin(a * D2R))); s = np.array((-d[2], 0, d[0])); lp = [c0 + d * .0195 * math.cos(q) + np.array((0, -.0150 * math.sin(q), 0)) for q in np.linspace(0, 2 * pi, 13)[:-1]]; o = tube_of('bind', lp, .0016, .0062, M['hide'], lambda t, P, c0=c0: P - c0, (7, 4), (60, 16), True, 4, lambda S, F, t: (0 * S, .8 + .2 * np.sin(F)), col='brown'); st.append(o)
    out += st
    # what carries it: a riveted plate between the shoulder blades and two forged arms that run up to the ends of the ring, with a cross bar
    rb = Ray(K.over[0], 'back'); yb = lambda x, z: rb.p(x, z).y; S = lambda u, v: np.stack([u * .062, np.array([yb(a * .062, 1.395 - .150 * b) for a, b in zip(u.ravel(), v.ravel())]).reshape(u.shape) + .006 + .010 * (1 - np.minimum(abs(u), 1) ** 2), 1.395 - .150 * v], -1)
    class Back:
        def __call__(z, u, v): P = S(u, v); P[..., 1] = gaussian_filter(P[..., 1], tuple(.08 * q for q in P.shape[:2]), mode='nearest'); return P
        def out(z, u, v): return np.stack([.35 * u, 0 * u + 1, 0 * u], -1)
    def face_(x, y, d, P): r = np.clip(1 - abs(d - .0035) / .0035, 0, 1) ** .55; g = groove(d - .0085, .0012); return .0032 * r - .0008 * g + hammered(P, .016, .0012, 91), mixa(patina(P, None, 91) * .85, 'copperl', .6 * r) * (1 - .6 * g)[..., None]
    pl = armour('mount', Back(), .124, .150, M['copper'], 'chest', face_, (7, 7), (110, 90), .006, lambda v: np.interp(v, [0, .18, .6, 1.], [.62, 1., .86, .20]), texel=1.3); P_ = [(u, v) for u in (-.62, .62) for v in (.24, .56)] + [(0, .84)]; B_ = Back(); extra(pl, rivets([B_(np.array([[a]]), np.array([[b]]))[0, 0] + (0, .003, 0) for a, b in P_], [(0, 1, 0)] * 5, .0052, M['copper'])); out.append(pl)
    forged = lambda S_, F, t: (.0006 * fb(np.stack([S_ * 40, np.cos(F), np.sin(F)], -1), 1, 3, 5), patina(np.stack([S_, .02 * np.cos(F), .02 * np.sin(F)], -1), None, 92) * .9)
    for s in (1, -1):
        y0 = yb(.03 * s, 1.36) + .012; e = pt(-26 if s > 0 else 206, RR); arm = [(.022 * s, y0, 1.325), (.040 * s, y0 + .006, 1.372), (.075 * s, cy - .004, 1.425), (.118 * s, cy, 1.470), (e[0], cy, e[2])]; out.append(tube_of('mountarm', arm, .0075, [.016, .015, .012, .011, .013], M['copper'], (0, 1, 0), (9, 6), (160, 48), False, 4, forged, texel=1.2)); extra(out[-1], rivets([np.array(arm[0]) + (0, .007, .012), np.array(arm[1]) + (0, .007, -.006), np.array(e) + (0, .009, 0)], [(0, 1, 0)] * 3, .0050, M['copper']))
    out.append(tube_of('mountbar', [(-.088, cy - .002, 1.437), (0, cy + .004, 1.447), (.088, cy - .002, 1.437)], .0055, .0095, M['copper'], (0, 1, 0), (7, 6), (120, 40), False, 4, forged, texel=1.2))
    return rigid_all('chest', *out)
def _steps(o, T, pts, f, ft, d, s):
    """Puts the rows of a blade's game mesh where its outline turns, so shoulders and tip stay crisp."""
    n = len(T); m = 4; P = co(o)
    if len(P) < n * m: return
    pp = np.array([np.array(p) for p in pts]); tt = np.linspace(0, 1, len(pp)); c = np.stack([np.interp(T, tt, pp[:, i]) for i in range(3)], 1); a, b = ft(np.array(T)), f(np.array(T)); old = P[:n * m].reshape(n, m, 3); ctr_ = old.mean(1)
    for j in range(n):
        q = old[j] - ctr_[j]; na = np.linalg.norm(q @ np.array((0, 1, 0))) ; y = q[:, 1]; x = q @ s; y = np.sign(y) * (abs(y) > abs(y).max() * .5); x = np.sign(x) * (abs(x) > abs(x).max() * .5); P[j * m:j * m + m] = c[j] + np.array((0, 1, 0)) * (y * a[j])[:, None] + s * (x * b[j])[:, None]
    P[n * m], P[n * m + 1] = c[0], c[-1]; set_co(o, P)
