"""Gemi's head: a young sharp face fitted to the picture (facefit.py), glowing ice-blue eyes, layered black hair with blue and violet tips traced lock by lock
from the picture, black undersuit collar inside a raised blue-violet collar."""
from gemini import *
import gemi_pose as RP
from scipy.interpolate import RBFInterpolator
FIT = RP.FACE; CT = np.array(FIT['ctr']); SC = FIT['scale']; LIFT = .025                                  # the head sits a little higher than the sculpt's: a longer neck, as drawn
UP = np.array((0, 0, LIFT)); EYE = np.array((.0385, -.1150, 1.5757)) + UP; ER = .0215; CR = np.array((0, -.045, 1.615)) + UP                                # eye ball (centre, radius), middle of the cranium
def warp(P):
    """Sculpt -> Gemi: scaled, then the landmarks of the picture pull the soft parts, all fading out down the neck."""
    global _F
    P = np.asarray(P, float).reshape(-1, 3)
    if '_F' not in globals():
        a, b = [], []
        for k, (p, q) in FIT['marks'].items():
            p, q = np.array(p), np.array(q); d = q - (CT + (p - CT) * SC)
            for s in ((1, -1) if p[0] else (1,)): a.append(p * (s, 1, 1)); b.append(d * (s, 1, 1))
        for p in ((0, -.13, 1.64), (.05, -.11, 1.63), (.07, -.05, 1.60), (.072, -.03, 1.55), (.066, -.04, 1.50), (0, .05, 1.60), (0, -.05, 1.69), (.05, .03, 1.52), (0, -.085, 1.452), (.03, -.07, 1.455)):
            for s in (1, -1): a.append(np.array(p) * (s, 1, 1)); b.append(np.zeros(3))
        _F = RBFInterpolator(np.array(a) + np.random.default_rng(1).normal(0, 1e-6, (len(a), 3)), np.array(b), kernel='linear', smoothing=.002)
    w = smoothstep(1.415, 1.475, P[:, 2] + .25 * np.minimum(0, P[:, 1] + .02) * 0)[:, None]; x = abs(P[:, 0])
    jaw = smoothstep(1.535, 1.49, P[:, 2]) * smoothstep(.030, .062, x) * smoothstep(-.005, -.05, P[:, 1]); cheek = np.exp(-((P[:, 2] - 1.535) / .022) ** 2 - ((P[:, 1] + .09) / .03) ** 2) * smoothstep(.03, .055, x)
    d = _F(P); chin = smoothstep(1.492, 1.462, P[:, 2]) * smoothstep(.004, .030, x) * smoothstep(-.03, -.09, P[:, 1]) * smoothstep(1.425, 1.447, P[:, 2]); d[:, 0] -= np.sign(P[:, 0]) * (.0125 * jaw + .0045 * cheek + .0100 * chin); d[:, 2] += .002 * jaw
    return pout(P + ((P - CT) * (SC - 1) + d + UP) * w)
MZ = np.array(FIT['marks']['mc'][1])[2] + LIFT; MW, MH = .87, .80
def pout(Q):
    """A smaller mouth, a shorter chin."""
    Q = np.array(Q, float); f = smoothstep(-.085, -.110, Q[:, 1]); g = np.exp(-((Q[:, 2] - MZ) / .0125) ** 4) * smoothstep(.040, .024, abs(Q[:, 0])) * f; Q[:, 0] -= Q[:, 0] * (1 - MW) * g; Q[:, 2] -= (Q[:, 2] - MZ) * (1 - MH) * g
    z0 = MZ - .012; k = np.clip(z0 - Q[:, 2], 0, .040); Q[:, 2] += .17 * k * smoothstep(-.030, -.075, Q[:, 1]) * smoothstep(1.435, 1.462, Q[:, 2]); return Q
def chains(J): return eye_bones({f'{n}{s}': (k * EYE[0], EYE[1], EYE[2] + dz) for n, dz in (('lid', 0), ('brow', .022)) for s, k in (('L', 1), ('R', -1))})     # bones lidL0 lidR0 browL0 browR0
# ---- hair traced from the picture: (pixels of ref_full.png from root to tip), widest pixels, standoff in mm, colour of the tip
B_, V_, P_ = 'hairblue', 'hairviolet', '#8E46C6'; CY = '#4FA8D8'
TRACE = [
 ([(1391,134),(1375,108),(1350,97),(1320,101),(1298,104),(1286,98),(1284,82)], 21, 9, V_), ([(1391,135),(1370,115),(1335,112),(1300,125),(1270,136),(1256,131),(1249,124)], 26, 11, P_), ([(1391,136),(1365,122),(1330,126),(1295,145),(1262,165),(1244,169),(1231,162)], 27, 14, P_),
 ([(1390,137),(1360,130),(1320,145),(1285,172),(1255,193),(1240,201),(1225,198)], 26, 15, V_), ([(1390,138),(1355,135),(1320,155),(1290,185),(1262,208),(1250,218),(1235,223)], 24, 13, V_), ([(1388,137),(1350,138),(1315,158),(1295,173),(1278,182),(1261,182)], 19, 22, B_),
 ([(1389,139),(1355,142),(1325,163),(1305,187),(1290,200),(1273,203)], 19, 20, B_), ([(1330,165),(1300,188),(1280,208),(1265,228),(1258,238),(1245,245)], 17, 8, V_), ([(1320,185),(1295,208),(1280,228),(1272,250),(1268,264),(1260,270)], 16, 6, V_),
 ([(1310,205),(1298,225),(1288,248),(1284,270),(1282,285),(1273,292)], 15, 4, B_), ([(1312,215),(1301,240),(1297,262),(1296,285),(1297,300)], 13, 3, B_), ([(1385,140),(1345,154),(1318,180),(1304,210),(1300,235),(1304,255),(1316,269)], 16, 12, CY),
 ([(1370,145),(1335,162),(1308,188),(1295,215),(1289,238),(1292,256),(1298,268)], 15, 8, B_), ([(1390,140),(1370,145),(1345,163),(1320,188),(1300,197)], 17, 15, CY), ([(1391,140),(1372,148),(1355,172),(1342,197),(1328,212),(1316,225)], 14, 13, B_),
 ([(1392,141),(1376,151),(1364,176),(1352,199),(1338,210)], 19, 12, 'hair'), ([(1392,141),(1380,154),(1370,180),(1361,203),(1349,217)], 15, 10, 'hair'), ([(1393,142),(1387,158),(1381,180),(1378,205),(1370,225),(1361,240),(1350,252)], 14, 15, B_), ([(1392,142),(1383,158),(1375,182),(1369,206),(1360,224),(1347,236)], 12, 11, V_),
 ([(1394,142),(1396,160),(1394,185),(1388,207),(1374,224),(1360,239)], 14, 15, V_), ([(1394,143),(1399,160),(1400,185),(1397,202),(1387,215)], 9, 12, V_), ([(1396,143),(1403,170),(1404,195),(1398,210),(1390,218)], 2.6, 9, 'hair'),
 ([(1394,140),(1405,160),(1412,180),(1413,200),(1410,213)], 12, 12, B_), ([(1394,138),(1410,155),(1420,185),(1423,215),(1420,240),(1416,258),(1413,270)], 15, 12, B_), ([(1394,138),(1415,150),(1428,180),(1432,215),(1428,240),(1421,255),(1423,272)], 17, 14, P_),
 ([(1394,136),(1418,145),(1433,175),(1438,210),(1434,236),(1436,249),(1445,257)], 17, 12, P_), ([(1395,135),(1420,140),(1435,165),(1441,200),(1440,224),(1448,240)], 15, 10, B_), ([(1395,133),(1418,135),(1435,160),(1443,190),(1448,210),(1459,220)], 15, 10, B_),
 ([(1395,130),(1412,128),(1425,148),(1437,172),(1449,190),(1466,187)], 21, 14, P_), ([(1394,126),(1408,120),(1420,130),(1432,145),(1445,151),(1455,143)], 19, 12, P_), ([(1392,118),(1402,107),(1415,115),(1428,124)], 13, 10, B_), ([(1425,140),(1438,155),(1445,167),(1449,184)], 8, 8, B_),
 ([(1390,122),(1387,102),(1375,86),(1353,79),(1334,69)], 14, 16, CY), ([(1386,117),(1391,104),(1402,103),(1413,112)], 9, 12, CY)]
def parts(x):
    M = x.M; P = []; add = P.append; c, n = x.NECK; c = c + V((0, 0, .012)); Dh = RP.head_matrix(LIFT); Mi = Dh.inverted()
    hi = load_body('male', 2); delete_faces(hi, lambda q, m, f: (q - c).dot(n) > -.012 and abs(q.x) < .11 and (q.z > 1.455 or abs(q.x) < .060)); copy_weights(x.body, hi, 1); nm, W = weights_of(hi); p0 = co(hi); hd = smoothstep(1.43, 1.475, p0[:, 2] + .35 * np.maximum(0, p0[:, 1]))[:, None]
    if 'head' not in nm: nm.append('head'); W = np.c_[W, np.zeros(len(W))]
    W *= 1 - hd; W[:, nm.index('head')] += hd[:, 0];
    for b_ in ('jaw', 'jaw0'):                                                   # a small jaw: it opens less than others'
        if b_ in nm: W[:, nm.index('head')] += W[:, nm.index(b_)] * .35; W[:, nm.index(b_)] *= .65
    set_weights(hi, nm, W, smooth=2); set_co(hi, warp(p0)); hi.name = 'face'; fb = bvh_of(hi)
    lids = [V(EYE * (s, 1, 1)) for s in (1, -1)]; mk = {k: np.array(v[1]) + UP for k, v in FIT['marks'].items()}
    def skin(p, nn):
        X, z, y = abs(p.x), p.z, p.y; k = C['skin']; zr = z
        if abs(z - MZ) < .014 and X < .034: X, z = X / MW, MZ + (z - MZ) / MH
        u = (X - .0068) / .0222; up_ = mk['mc'][2] + (mk['tl'][2] + .0018 - mk['mc'][2]) * max(0, 1 - max(0, u) ** 1.7); lo_ = mk['mc'][2] + (mk['ll'][2] - .0006 - mk['mc'][2]) * max(0, 1 - (X / .029) ** 2.2)
        if y < -.12 and X < .030: k = mixc(k, 'lip', 1. * float(smoothstep(up_ + .0010, up_ - .0010, z) * smoothstep(lo_ - .0014, lo_ + .0014, z)))
        if y < -.10: e = math.hypot((X - .0385) / .0245, (z - EYE[2] - .0045) / .0105); k = mixc(k, '#6E4048', .55 * float(smoothstep(1.25, .75, e)) * float(smoothstep(-.006, .004, z - EYE[2])))
        k = mixc(k, '#B5694F', .22 * math.exp(-((X - .050) / .02) ** 2 - ((z - LIFT - 1.540) / .018) ** 2)); return k
    paint(hi, M['skin'], skin); hi['tris'] = 3000; hi['texel'] = 3.2; hi['tight'] = hi['nocull'] = 1; add(hi)
    for s, e in zip((1, -1), lids):
        L = 'LR'[s < 0]; o = sphere('eye', ER, e, 24, 16); delete_faces(o, lambda q, m, f: q.y < e.y - ER * .35); paint(o, M['eye'], color=hexc('#9FB4CE')); o['tris'] = 110; o['nocull'] = 1; add(rigid(o, 'head'))
        # the living eye: a cap in front of the ball, unlit, every ring its own colour
        ic = (s * .0005, .0012); rs = [0, .0008, .0017, .0021, .0034, .0048, .0060, .0066, .0076, .0100, .0140, .0182]; N = 20; vs, cs = [], []
        for r in rs:
            for i in range(N):
                a = 2 * math.pi * (i + .5) / N; k = float(smoothstep(.007, .012, r)); X, Z = r * math.cos(a) + ic[0] * (1 - k), r * math.sin(a) + ic[1] * (1 - k); vs.append(V((e.x + X, e.y - math.sqrt(ER * ER - X * X - Z * Z) - .0005 + 1.1 * max(0, -Z - .0064) + .7 * max(0, abs(X) - .0135), e.z + Z)))
                up = math.sin(a); g = r / .0066; c_ = (.010, .05, .12) if r < .0019 else mixc(mixc('#1E9BEA', '#7FE6FF', float(smoothstep(.35, -.7, up)) * .8 + .2), '#D8FAFF', .55 * math.exp(-((g - .60) / .2) ** 2) * float(smoothstep(.6, -.6, up))) if r < .0061 else mixc('#1F5FB0', '#3E8FD8', .5) if r < .0068 else mixc('#A9BCE0', '#6E68A8', float(smoothstep(.009, .018, r)) * .8)
                if r >= .0068: c_ = mixc(c_, '#1E1E3A', .75 * float(smoothstep(.1, .7, up * r / .008)))
                cs.append((*(q * .55 for q in c_), 1))
        o = from_data('iris', vs, [(j * N + i, j * N + (i + 1) % N, (j + 1) * N + (i + 1) % N, (j + 1) * N + i) for j in range(len(rs) - 1) for i in range(N)]); weld(o, .0002); paint(o, M['glow']); T = cKDTree(np.array(vs)); ix = T.query(co(o))[1]; o.data.color_attributes['Col'].data.foreach_set('color', np.array(cs)[ix].ravel()); sum((f.normal.y for f in o.data.polygons)) > 0 and o.data.flip_normals(); o['tris'] = 99999; add(rigid(o, 'head'))
        # upper lid: hidden behind the skin, turns down over the eye when he blinks; heavy dark lash line on its edge
        o = sheet('lid', 15, 6, lambda u, v: e + V((math.sin((u - .5) * 2.0) * math.cos(.43 + .87 * v), -math.cos((u - .5) * 2.0) * math.cos(.43 + .87 * v), math.sin(.43 + .87 * v))) * (ER + .0014)); solidify(o, .0009, 1); paint(o, M['skin'], lambda p, nn: mixc('#1B1218', mixc(C['skin'], '#6E4048', .35), float(smoothstep(.0100, .0112, p.z - e.z)))); o['tris'] = 260; o['nocull'] = 1; add(rigid(o, f'lid{L}0'))
        lash = [(-.0182, -.0048), (-.0130, .0016), (-.006, .0058), (.002, .0074), (.010, .0068), (.0165, .0044), (.0240, .0058)]; q = [front(fb, e.x + X * s, e.z + Z, .0006)[0] for X, Z in [(a.x, a.y) for a in spline([V((*l, 0)) for l in lash], 12)]]; o = tube('lash', q, list(np.interp(np.linspace(0, 1, 12), [0, .2, .55, .85, 1], [.0005, .0012, .0017, .0022, .0003])), 5, flat=(1.1, .8), up=(0, -1, 0)); paint(o, M['hair'], color=hexc('#141015')); o['tris'] = 99999; add(rigid(o, 'head'))
        lash = [(-.0165, -.0056), (-.008, -.0083), (.003, -.0084), (.012, -.0052), (.018, .0005)]; q = [front(fb, e.x + X * s, e.z + Z, .0002)[0] for X, Z in [(a.x, a.y) for a in spline([V((*l, 0)) for l in lash], 8)]]; o = tube('lash', q, list(np.interp(np.linspace(0, 1, 8), [0, .4, .8, 1], [.0003, .0005, .0010, .0003])), 4, flat=(1, .6), up=(0, -1, 0)); paint(o, M['hair'], color=hexc('#3A2030')); o['tris'] = 99999; add(rigid(o, 'head'))
        q = [front(fb, a.x * s, a.z, .0010)[0] for a in spline([V(mk['bi'] + (-.0030, 0, -.0048)), V(mk['bi'] * .5 + mk['bm'] * .5 + (0, 0, -.0022)), V(mk['bm'] + (0, 0, -.0008)), V(mk['bm'] * .4 + mk['bo'] * .6 + (0, 0, .0006)), V(mk['bo'] + (.004, 0, -.0015))], 18)]; o = tube('brow', q, list(np.interp(np.linspace(0, 1, 18), [0, .08, .3, .62, 1], [.0034, .0050, .0054, .0044, .0008])), 8, flat=(1, .24), up=(0, -1, 0)); paint(o, M['hair'], color=hexc('#101014')); set_weights(o, [f'brow{L}0', 'head'], np.tile((.22, .78), (len(o.data.vertices), 1))); o['tris'] = 150; o['texel'] = 2; add(o)
    # ---- hair: a dark cap, the traced locks, and combed locks over the back of the head that the picture does not show
    sk = dup(hi, 'skull'); smooth_mod(sk, .5, 10); delete_faces(sk, lambda q, m, f: q.z > 1.47 and not (abs(q.x) > .066 and q.z < 1.64 and q.y > -.075)); sb = bvh_of(sk); bpy.data.objects.remove(sk); HC = V(CR)
    cap = dup(hi, 'cap'); delete_faces(cap, lambda q, m, f: hairline(q, HC) > 0); displace(cap, lambda p, nn: .006); solidify(cap, .003, -1); rigid(cap, 'head'); paint(cap, M['hair'], color=hexc('#0E0F13')); cap['tris'] = 620; cap['texel'] = .5; del cap['tight']; add(cap)
    R = random.Random(5); G = [[[], [], [], 0] for _ in range(8)], [[[], [], [], 0] for _ in range(8)]; num = [0]
    def lock(Q, w, tip, up=None, flat=.22, shine=0., late=0.):
        """One lock through the points Q: a lens that narrows to a point. Few triangles for the game, and the same lock with single strands for the maps."""
        g = num[0] % 8; num[0] += 1; L = sum((b - a).length for a, b in zip(Q[:-1], Q[1:])); tc = hexc(tip) if tip[0] == '#' else C[tip]; sd = R.random() * 99; rn = np.random.default_rng(num[0]); K = 18; stq = rn.random((3, K + 1)); part = rn.uniform(-.5, .5, 3)
        for fine, (vs, fs, cs, nv) in ((0, G[0][g]), (1, G[1][g])):
            ns = 34 if fine else max(7, min(11, int(L / .014))); ring = 26 if fine else 4; sp = spline(Q, ns + 1); base = len(vs); up0 = None; d0 = (sp[1] - sp[0]).normalized(); n0 = (sp[0] - HC).normalized(); sg = 1. if d0.cross(n0).cross(d0).dot(n0) > 0 else -1.
            for i, p in enumerate(sp):
                t = i / ns; d = (sp[min(i + 1, ns)] - sp[max(i - 1, 0)]).normalized(); nr = (p - HC).normalized(); S = d.cross(nr)
                if up0 is not None: S = (up0 - d * up0.dot(d)).normalized() + S * (.35 if S.dot(up0) > 0 else 0)
                S.normalize(); up0 = S; N_ = S.cross(d).normalized() * sg; h = w * float(np.interp(t, [0, .10, .35, .62, .85, 1], [.22, .74, 1, .88, .46, .015]))
                for j in range(ring):
                    if fine: a = math.pi * 2 * j / ring; u = math.cos(a); v = math.sin(a); v = (abs(v) ** .8) * (1 if v > 0 else -.55)
                    else: u, v = ((-1, 0), (0, .96), (1, 0), (0, -.55))[j]
                    f_ = (u + 1) / 2; k = f_ * K; i0 = int(min(k, K - 1)); fr = k - i0; s0, s1, s2 = (stq[q][i0] * (1 - fr) + stq[q][i0 + 1] * fr for q in range(3)); gr = 0.
                    if fine and v > 0: gr = -.07 * (1 - abs(math.sin(f_ * math.pi * 3.5 + part[0] * 3 + t * part[1] * 4))) ** 3 - .02 * s0
                    vs.append(p + S * (u * h) + N_ * ((v + gr - .25 * u * u) * h * flat * 2))
                    if fine:
                        vt = tip in (V_, P_); m = float(smoothstep(.80 + .16 * (s1 - .5), 1.04, t)) * .52 if vt else float(smoothstep(.52 + late + .26 * (s1 - .5), .92 + late * .5, t)); c0 = mixc('#0D0E13', '#23252F', .6 * max(0, s0 - .5) + .06 * shine); c1 = mixc(tc, '#8FB4E8', .30 * max(0, s2 - .55) * 2 * float(smoothstep(.5, .9, t)) + .45 * float(smoothstep(.80, 1., abs(u))) * float(smoothstep(.45, .8, t))); c1 = mixc(c1, '#14161F', .45 * max(0, .5 - s0) * 2)
                        k_ = mixc(c0, c1, m * (.92 if tip != 'hair' else .12)); r_ = p - HC; el_ = math.degrees(math.atan2(r_.z, math.hypot(r_.x, r_.y))); sh = math.exp(-((el_ - 42 - 5 * (s1 - .5)) / 4.2) ** 2) * (.42 + .46 * s0) * float(smoothstep(.02, .10, t)) * (1 - .6 * m); k_ = mixc(k_, '#A3ADD6', min(.85, sh)) if v > 0 else tuple(q * .55 for q in k_); cs.append((*k_, 1))
                    else: cs.append((1, 1, 1, 1))
            fs += [(base + i * ring + j, base + i * ring + (j + 1) % ring, base + (i + 1) * ring + (j + 1) % ring, base + (i + 1) * ring + j) for i in range(ns) for j in range(ring)] + [tuple(base + j for j in range(ring))[::-1], tuple(base + ns * ring + j for j in range(ring))]
    def place(px, lift):
        """Picture pixels -> points beside the skull at rest: where the line of sight first comes as close to the head as the lock stands off it."""
        out = []; m = len(px) - 1
        for i, (X, Y) in enumerate(px):
            o, d = RP.ray(X, Y); o = Mi @ o; d = (Mi.to_3x3() @ d).normalized(); want = lift * float(np.interp(i / m, [0, .25, 1], [.45, 1, .9])); c0 = (HC - o).dot(d); best = None
            for s in np.linspace(c0 - .16, c0 + .09, 126):
                p = o + d * s; q, nq, _, r = sb.find_nearest(p); r = r if (p - q).dot(p - HC) > 0 else -r
                if r <= want: best = (0, p); break
                if best is None or r < best[0]: best = (r, p)
            out.append(best[1])
        D = [(p - RP_eye).length for p in out]; E = list(D)
        for _ in range(2): E = [E[0]] + [max(min(D[i], .25 * E[i - 1] + .5 * E[i] + .25 * E[i + 1]), D[i] - .012) if i < m else E[i] for i in range(1, m + 1)]
        return [RP_eye + (p - RP_eye) * (e / l) for p, e, l in zip(out, E, D)]
    RP_eye = Mi @ RP.ray(0, 0)[0]
    for i_, (px, w, lift, tip) in enumerate(TRACE):
        if px[-1][0] < 1262 or px[-1][0] > 1444 or px[-1][1] < 90: m_ = np.array(px[len(px) // 2], float); px = [tuple(np.array(q_, float) + (np.array(q_, float) - m_) * .17 * max(0, (j_ / (len(px) - 1) - .5) * 2) ** 1.5) for j_, q_ in enumerate(px)]          # the outer locks sweep out further: no round helmet                                              # every drawn lock: one body and slimmer ones beside it that part from it towards the tip
        q = np.array(px, float); d = np.gradient(q, axis=0); pr = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(np.linalg.norm(d, axis=1, keepdims=True), 1e-6); tt = np.linspace(0, 1, len(q))[:, None]; fr = .05 if 1290 < px[-1][0] < 1395 and px[-1][1] > 190 else 0.; sh = .9 if 1340 < px[len(px) // 2][0] < 1400 and px[-1][1] > 190 else .3
        lock(place(px, lift / 1e3 + .004), w * (.00088 if w > 13 else .00086), tip, shine=sh, late=fr)
        if min(q_[1] for q_ in px) < 113:                                       # what stands up on the crown goes on behind and before the drawn lock, so he has no crest from the side
            b_ = place(px, lift / 1e3 + .002)
            for dy, dz in ((.030, .004), (.058, .013), (-.024, .005), (-.050, .016)):
                dp = R.uniform(.014, .042); jy = R.uniform(-.014, .020); lock([p_ + V((R.uniform(-.006, .006), dy * (.35 + .65 * min(1, t_ * 1.6)) + jy * t_ ** 2, -dz * min(1, t_ * 1.6) - .002 - dp * t_ ** 2)) for p_, t_ in zip(b_, np.linspace(0, 1, len(b_)))], w * .00066, tip if dy > 0 else R.choice((B_, V_)), shine=.2)
        for k in ((-1, 1) if w > 20 else (R.choice((-1, 1)),) if w > 15 else ()):
            f = R.uniform(.80, .93); z = np.stack([np.interp(np.linspace(0, f, len(q)), tt[:, 0], (q + pr * k * w * (.38 + .10 * np.sin(tt * 3)))[:, i]) for i in (0, 1)], 1); lock(place([tuple(v) for v in z], lift / 1e3 + R.uniform(-.0015, .0025)), w * R.uniform(.54, .66) * 1e-3, tip if R.random() < .6 else R.choice((B_, V_)), shine=sh, late=fr)
    def sph(az, el, h): a, e = az * D2R, el * D2R; d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); q = sb.ray_cast(HC + d * .3, -d, .3); return (q[0] if q[0] is not None else HC + d * .1) + d * h
    def comb(a0, e0, a1, e1, h, fl, w, tip, late=.02): lock([sph(a0 + (a1 - a0) * t, e0 + (e1 - e0) * t, (h + .003) * float(np.interp(t, [0, .3, 1], [-.1, 1, .8])) + fl * (1.9 if num[0] % 4 == 1 else 1) * max(0, t - .55) ** 2 * 3.2) for t in np.linspace(0, 1, 6)], w * 1.17, tip, shine=.2, late=late)
    tips = [V_, 'hair', P_, B_, 'hair', V_]; J_ = lambda v: R.uniform(-v, v)
    for i in range(8): a = 78 + i * 26; comb(150 + (a - 180) * .25, 74, a + J_(4), 2 + J_(7), .011, .014, .0250, tips[i % 6])
    for i in range(8): a = 88 + i * 24; comb(a * .5 + 90 + J_(4), 44, a + J_(4), -24 + J_(6), .008, .016, .0230, tips[(i + 2) % 6])
    for i in range(9): a = 100 + i * 20; comb(a + J_(4), 4, a + J_(5), -56 + J_(6), .005, .018, .0205, tips[(i + 4) % 6])
    for s, a0 in ((1, 62), (-1, 70)):                                          # over the temples and ears, under the traced locks
        for i in range(4): comb(s * (30 + i * 18), 50, s * (a0 + i * 14), -6 - 5 * (i % 3), .006, .006, .0215, tips[(i + (s > 0)) % 6])
        for i in range(3): comb(s * (58 + i * 11), 44, s * (68 + i * 11), -34 + 5 * (i % 2), .006, .004, .0160, tips[(i + 1) % 6], .05)
        for i in range(3): comb(s * (70 + i * 19), 42, s * (a0 + 14 + i * 18), -26 - 4 * (i % 2), .005, .010, .0175, tips[(i + 3) % 6])
    for a, e, h_ in ((128, 52, .020), (162, 46, .024), (196, 48, .024), (232, 50, .020), (180, 22, .016), (140, 20, .015), (220, 20, .015)): comb(170, 86, a, e - 22, h_, .030, .0270, tips[(a // 3) % 6], .2)
    for a, e in ((110, 62), (165, 58), (215, 60), (255, 55)): comb(150, 84, a, e - 30, .016, .020, .012, tips[a % 6])
    for g in range(8):
        o, h = (from_data(nm_, *G[k][g][:2]) for k, nm_ in ((0, 'locks'), (1, 'hi_locks')))
        for q, k in ((o, 0), (h, 1)): paint(q, M['hair']); q.data.color_attributes['Col'].data.foreach_set('color', np.array(G[k][g][2]).ravel()); outward(q); rigid(q, 'head')
        nv, rv = normals(h), co(h) - np.array(HC + V((0, .01, -.03))); rv /= np.maximum(np.linalg.norm(rv, axis=1, keepdims=True), 1e-9); k = .55 * smoothstep(-.1, .5, (nv * rv).sum(1))[:, None]; nv = nv * (1 - k) + rv * k; nv /= np.linalg.norm(nv, axis=1, keepdims=True); h.data.normals_split_custom_set_from_vertices(nv.tolist())                 # the light sees one head of hair, not thirty ribbons
        h.name = f'hi_locks{g}'; h.hide_render = True; h.hide_set(True); o['hi'] = h.name; o['tris'] = 99999; o['nocull'] = 1; o['texel'] = 1.05; add(o)
    # ---- collars
    nb = Round(bvh_of(hi), (0, .035, 1.36), (0, .012, 1.485), front0=True, lo=0, hi=0, reach=.11, rmin=.03, soft=(3, 2)); w1 = lambda a: abs(((a + 180) % 360) - 180); top = lambda a: .118 - .052 * max(0, 1 - w1(a) / 34) + .006 * float(smoothstep(60, 140, w1(a)))
    o = ring_sheet('neck', 96, 15, lambda a, t: nb.at(a / D2R, .020 + (top(a / D2R) - .020) * t, .0055 + .0035 * t + .0016 * (t > .93) + .0008 * math.sin(t * 40) * (w1(a / D2R) > 30))[0]); face_out(o)
    lw = ring_sheet('neck', 36, 7, lambda a, t: nb.at(a / D2R, .020 + (top(a / D2R) - .020) * min(1, t * 1.2), -.007 if t > .99 else .0055 + .0035 * min(1, t * 1.2) + .0012 * (t > .8))[0]); face_out(lw); copy_weights(x.body, lw); paint(lw, M['under'])
    solidify(o, .003, -1); copy_weights(x.body, o); paint(o, M['under'], color=C['under']); add(pair(lw, o))
    for s in (1, -1): add(rod(nb, [(9 * s, .018), (8 * s, .062)], M['steel'], 'neck', .0013, 'silver', .0075, 5, name='seam', tris=40))
    def col(a, t): w = a * D2R; b = abs(a - 180); r = .072 + .017 * t ** 1.5 + .008 * float(smoothstep(70, 0, b)); hh = .096 - .010 * float(smoothstep(40, 0, b)) - .012 * float(smoothstep(90, 140, b)); return V((math.sin(w) * r * 1.06, .020 - math.cos(w) * r, 1.382 - .010 * float(smoothstep(80, 140, b)) + t * hh))
    A = 138; o, lw = (sheet('collar', a_, b_, lambda u, t: col(180 + (u - .5) * 2 * A, t)) for a_, b_ in ((60, 14), (19, 4))); [(solidify(q, .007, 0), rigid(q, 'chest')) for q in (o, lw)]; paint(lw, M['paint']); paint(o, M['paint'], nebula('blue', 'violet', .7, 14)); add(pair(lw, o))
    for lo, r_, m_, cl in ((1.0, .0042, 'paint', '#8E80C8'), (.90, .0018, 'steel', 'silver')): o = tube('collarrim', [col(180 - A, t) + (col(180 - A, t) - V((0, .02, 1.43))).normalized() * .0 for t in np.linspace(0, lo, 8)[:-1]] + [col(180 + (u - .5) * 2 * A * (1 if lo == 1 else .95), lo) * 1 + V((0, 0, 0)) for u in np.linspace(0, 1, 40)] + [col(180 + A, t) for t in np.linspace(lo, 0, 8)[1:]], r_, 6); paint(o, M[m_], color=hexc(cl) if cl[0] == '#' else C[cl]); o['tris'] = 420; add(rigid(o, 'chest')) if lo == 1 else None
    return P
def hairline(q, H):
    """Over 0 where the scalp carries hair."""
    d = q - H; az = abs(math.degrees(math.atan2(d.x, -d.y))); el = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))); return el - float(np.interp(az, [0, 30, 50, 62, 75, 100, 125, 180], [22, 21, 10, -4, -14, -12, -38, -52]))
