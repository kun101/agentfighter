"""Jipity's trunk: black undersuit, emerald breastplate with her own sign, brass harness, rib and abdomen plates, neck, armoured back. Outlines are (degrees round the trunk, height):
0 front, + her left, 180 back. Her right flank shows a hand's breadth of skin above the belt, as in the picture."""
from gpt import *
class Gap:
    """Skin inside the gap at her waist, the black of the suit round it, so the edge is exactly as drawn."""
    def __init__(s, T, poly): s.a, s.d, s.X, s.Y = (np.array(tuple(v)) for v in (T.a, T.d, T.X, T.Y)); s.k = np.array(T.k); s.z0 = T.z0; s.q = poly
    def __call__(s, p, c, r, px):
        d = p - s.a; h = d @ s.d; q = d - h[:, None] * s.d; uv = np.stack([np.degrees(np.arctan2(q @ s.Y, q @ s.X)) * s.k[0], (h + s.z0) * s.k[1]], 1); i = plates._inside(uv, s.q); far = plates._far(uv, s.q, np.roll(s.q, -1, 0)); sh = .55 + .45 * smoothstep(0, .016, far); n = vnoise(p * 300, 3); k = (sh * (.95 + .08 * n))[:, None] * np.array((1., .95, .93)); return np.where(i[:, None], c * k, np.array(C['suit'])), np.where(i, r, .5), 0 * r
def sides(l, s): return [(u * s, z) for u, z in l]
def sign(R=.055, w=.57, gap=.10):
    """Her sign: a hexagon woven from three straight hollow bars along every second side, each over one neighbour and under the other, round a small square chip. Returns strokes [(x, y), ...] in metres."""
    U = [(np.array((math.cos(a), math.sin(a))), np.array((-math.sin(a), math.cos(a)))) for a in (math.radians(90), math.radians(210), math.radians(330))]; ap = .866; out = []
    def depth(p, i): return min([ap - p @ n for n in (np.array((math.cos(b), math.sin(b))) for b in np.radians(np.arange(30, 390, 60)))] + [p @ U[i][0] - (ap - w)])   # > 0 inside bar i
    for i, (n, t) in enumerate(U):
        c = [n * ap + t * .5, n * ap - t * .5, n * (ap - w) - t * (.5 + w * .577), n * (ap - w) + t * (.5 + w * .577)]
        for a, b in zip(c, c[1:] + c[:1]):
            T = np.linspace(0, 1, 121); run = []
            for q in T:
                k = depth(a + (b - a) * q, (i + 1) % 3) < -gap if depth(a + (b - a) * q, (i + 1) % 3) > -9 else True
                if k: run.append(q)
                if (not k or q == 1) and run: len(run) > 6 and out.append([a + (b - a) * run[0], a + (b - a) * run[-1]]); run = []
    return [[tuple(p * R) for p in l] for l in out]
def draw_sign(on, u0, v0, R, mat, bone, w, spill=.02, lift=.0012, chip=.14):
    """The glowing sign laid on a plate round (u0, v0)."""
    k = on.k; P = [light(on, [(u0 + x / k[0], v0 + y / k[1]) for x, y in l], mat, bone, w=w, lift=lift, step=.03, spill=spill, col='#7CFFCB', hot='#F2FFFA', name='sign') for l in sign(R)]; c = R * chip
    P.append(lamp(on, [(u0 + x * c / k[0], v0 + y * c / k[1]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], mat, bone, lift=lift, spill=spill, col='#9CFFD8', hot='#FFFFFF', name='sign')); return P
def parts(x):
    M, J, T, H, FR, BK = x.M, x.J, x.trunk, x.chest, x.front, x.back; P = []; G = HEX; add = lambda o: (P.extend(o) if isinstance(o, list) else P.append(o), o)[1] if o is not None else None; mt = (M['metal'], M['rubber'], M['metal'])
    def PL(on, l, col, **k): return add(plate(on, l, k.pop('mat', M['paint']), k.pop('bone', 'chest'), G.get(col, col), **k))
    # ---- undersuit: black, in panels; it also carries the root of each arm
    wr = lambda c: abs(c.x) < .150 or c.z > 1.225
    o = shell(x.body, lambda c, n, f: .86 < c.z < 1.40 and wr(c) and abs(c.x) < .215, lambda c: .0035, 'suit', 0); copy_weights(x.body, o, 1)
    for s in (1, -1): a, b = x.at('shoulder', s), x.at('elbow', s); cut(o, a.lerp(b, .22), (a - b).normalized(), r=.12)
    trim(o, V((0, 0, .885)), V((0, 0, 1))); GAP = [(-56, 1.004), (-59, 1.044), (-68, 1.080), (-82, 1.090), (-100, 1.086), (-112, 1.060), (-114, .980), (-56, .980)]
    bare = np.array(GAP) * np.array(T.k)
    def ingap(c): d = c - T.a; h = d.dot(T.d); q = d - T.d * h; return plates._inside(np.array([[math.degrees(math.atan2(q.dot(T.Y), q.dot(T.X))) * T.k[0], h + T.z0]]), bare)[0]
    sk = dup(x.body, 'waist'); delete_faces(sk, lambda c, n, f: .955 < c.z < 1.130 and c.x < -.02 and abs(c.x) < .165); paint(sk, M['skin'], color=C['skin']); copy_weights(x.body, sk, 1); no_arms(sk, 'spine'); sh_ = dup(sk, 'waisth'); subsurf(sh_, 2); pair(sk, sh_); sk['tris'] = len(sk.data.polygons) * 2; sk['nocull'] = 1; PAINT['waist'] = Gap(T, bare); add(sk)
    hi = dup(o, 'suith'); subsurf(hi, 1); delete_faces(hi, lambda c, n, f: not ingap(c)); [paint(q, M['rubber'], None, C['suit']) for q in (hi, o)]; decimate(o, .30); VC = [ingap(V(c)) for c in co(o)]; BM = bmesh.new(); BM.from_mesh(o.data); bmesh.ops.delete(BM, geom=[f for f in BM.faces if any(VC[v.index] for v in f.verts) or ingap(f.calc_center_median())], context='FACES'); BM.to_mesh(o.data); BM.free(); pair(o, hi); o['tris'] = 2100; o['nocull'] = 0; plates._LAID[o.name] = T; W = over(o); add(o)
    for s in (1, -1):                                                          # the edge of the gap, and the ribs of the flanks
        for z in np.arange(.995, 1.115, .0125) if s > 0 else (): groove(W, sides([(44, z), (70, z + .012), (100, z + .016), (140, z + .012)], s), .0030, .0016, smooth=True)
        for l in ([(20, 1.33), (52, 1.30), (78, 1.27), (100, 1.28)], [(64, 1.345), (78, 1.30), (88, 1.24)], [(90, 1.36), (100, 1.30), (110, 1.25)], [(140, 1.33), (118, 1.28), (112, 1.24)]): groove(W, sides(l, s), .0026, .0014, smooth=True)
    gp = [T.at(u, z, .0050)[0] for u, z in [(-114, .975), (-112, 1.060), (-100, 1.086), (-82, 1.090), (-68, 1.080), (-59, 1.044), (-56, 1.004), (-56, .975)]]; o = tube('gaprim', spline(gp, 22), .0042, 6, flat=(1.5, 1)); face_out(o); copy_weights(x.body, o, 1); no_arms(o, 'spine'); paint(o, M['rubber'], color=C['black']); add(o)
    # ---- breastplate: one smooth shell, black sides set into it
    BP = [(0, 1.318), (13, 1.318), (21, 1.334), (40, 1.341), (50, 1.322), (66, 1.276), (82, 1.232), (82, 1.192), (62, 1.164), (37, 1.153), (19, 1.161), (13, 1.176), (0, 1.176)]; BP = BP + [(-u, z) for u, z in BP[::-1] if u]
    b = PL(H, BP, 'green', th=.011, lift=.006, bev=.0035, lstep=.021, edge=.12, rim='#5E9C80', name='breast'); B = over(b)
    for s in (1, -1):
        bl = sides([(66, 1.275), (37, 1.244), (34.5, 1.20), (36, 1.1545), (62, 1.165), (81.5, 1.193), (81.5, 1.232)], s); panel(B, bl, G['black'], rough=.20, d=.0002, pitch=.0011); groove(B, [bl[0], bl[1], bl[2], bl[3]], .0024, .0010)
        groove(B, sides([(28, 1.312), (36, 1.295), (39, 1.298), (33, 1.315)], s), .0016, .0007, closed=True); groove(B, sides([(30, 1.311), (37.5, 1.2965)], s), .0034, .0016)
    groove(B, [(0, 1.177), (0, 1.209)], .0026, .001); mark('worn', [B.at(.55, z, 0)[0] for z in np.linspace(1.177, 1.209, 40)], .0007, '#328F68', .8)
    P.extend(draw_sign(B, 0, 1.257, .057, M['glow'], 'chest', .0098, spill=.018))
    # ---- collar: gunmetal wings and a brass-edged clasp
    for s in (1, -1):
        PL(FR, [(s * .020, 1.344), (s * .060, 1.358), (s * .088, 1.366), (s * .092, 1.352), (s * .070, 1.338), (s * .045, 1.332), (s * .020, 1.328)], 'gun', mat=M['satin'], th=.010, lift=.010, crest=[[(s * .03, 1.338, .003), (s * .08, 1.355, .003)]], name='collar')
        PL(FR, [(s * .013, 1.352), (s * .023, 1.354), (s * .027, 1.338), (s * .016, 1.309), (s * .008, 1.309), (s * .014, 1.332)], 'brass', mat=M['metal'], th=.015, lift=.010, bev=.002, edge=.5, rim='#AD9B75', name='clasp')
    PL(FR, [(-.013, 1.350), (.013, 1.350), (.0145, 1.332), (.008, 1.312), (-.008, 1.312), (-.0145, 1.332)], 'gun', mat=M['metal'], th=.013, lift=.011, bev=.003, name='clasp')
    # ---- brass harness plates, strap clips, the emerald straps over the shoulders
    Y = x.yoke
    for s in (1, -1):
        L = 'LR'[s < 0]
        h1 = PL(FR, [(s * .138, 1.345), (s * .096, 1.344), (s * .082, 1.333), (s * .099, 1.313), (s * .121, 1.290), (s * .140, 1.306)], 'brass', mat=M['metal'], th=.010, lift=.008, bev=.003, crest=[[(s * .135, 1.338, .002), (s * .104, 1.318, .004)]], edge=.5, rim='#B3A17B', name='harness')
        PL(H, sides([(61, 1.302), (70, 1.316), (80, 1.283), (70, 1.268)], s), 'brass', mat=M['metal'], th=.010, lift=.008, edge=.5, rim='#B3A17B', name='harness'); q = PL(H, sides([(70.5, 1.265), (80, 1.280), (93, 1.222), (85, 1.216)], s), 'bronze', mat=M['metal'], th=.009, lift=.008, edge=.5, rim='#9C8861', name='harness')
        add(bolt(over(q), s * 87, 1.226, .0042, M['metal'], host=q, col=G['brass'])); groove(over(h1), [(s * .104, 1.332), (s * .112, 1.328), (s * .118, 1.320)], .0018, .0008)
        st = PL(Y, [(s * .095, 56), (s * .132, 56), (s * .131, 75), (s * .130, 100), (s * .122, 142), (s * .084, 142), (s * .088, 95), (s * .087, 70)], 'green', th=.008, lift=.014, bev=.0025, step=.008, lstep=.026, name='strap', edge=.3, rim='#66A88B'); add(bolt(over(st), s * .114, 68, .0040, M['metal'], host=st, col=G['steel']))
        cl = PL(Y, [(s * .092, 47), (s * .135, 47), (s * .135, 60), (s * .092, 60)], 'brass', mat=M['metal'], th=.019, lift=.010, bev=.004, edge=.6, rim='#B3A17B', name='clip'); panel(over(cl), [(s * .102, 51), (s * .125, 51), (s * .125, 56), (s * .102, 56)], G['coal'], d=.002, rim='#B3A17B')
        PL(Y, [(s * .080, 139), (s * .128, 139), (s * .131, 150), (s * .080, 150)], 'brass', mat=M['metal'], th=.019, lift=.010, bev=.004, edge=.6, rim='#B3A17B', name='clip')
        # ring joints in front of both armpits
        c, n = H.at(s * 70, 1.335, .010); c = V((s * .137, -.060, 1.322)); add(ring_joint(c, (s * .42, -1, .12), .0255, 'clav.' + L, mt, h=.013, seg=16)); c = V((s * .137, .070, 1.318)); add(ring_joint(c, (s * .35, 1, .1), .022, 'clav.' + L, mt, h=.010, seg=12))
    # ---- under the bust: dark frame with an emerald keystone, rib plates with lights
    FRM = [(0, 1.150), (9, 1.153), (15, 1.148), (31, 1.131), (38.5, 1.1545), (20, 1.1625), (12, 1.1815), (0, 1.1815)]; FRM = FRM + [(-u, z) for u, z in FRM[::-1] if u]; PL(H, FRM, 'gund', mat=M['satin'], th=.015, lift=.005, bev=.003, edge=.4, lstep=.02, name='frame')
    PL(H, [(-8.5, 1.1835), (8.5, 1.1835), (9.5, 1.176), (5.2, 1.1535), (-5.2, 1.1535), (-9.5, 1.176)], 'lime', th=.010, lift=.016, bev=.003, edge=.6, rim='#C9B98C', name='keystone')
    for s in (1, -1):
        r = PL(H, sides([(39.5, 1.1535), (33, 1.131), (41, 1.112), (62, 1.124), (88, 1.140), (92, 1.186), (82, 1.190), (62, 1.162)], s), 'green', th=.011, lift=.005, bev=.003, lstep=.022, name='rib', edge=.3, rim='#66A88B'); R = over(r)
        add(lamp(R, sides([(46, 1.131), (58, 1.1365), (57, 1.1465), (45, 1.1410)], s), M['glow'], 'chest', spill=.022, lift=.0014)); add(lamp(R, sides([(68, 1.158), (73, 1.163), (74, 1.171), (69, 1.166)], s), M['glow'], 'chest', col='#1FC98A', hot='#9CF5CF', spill=.008)); groove(R, sides([(42, 1.150), (62, 1.157), (80, 1.184)], s), .0012, .0006); groove(R, sides([(78, 1.135), (80, 1.160), (88, 1.187)], s), .0016, .0008)
        PL(H, sides([(90, 1.226), (95, 1.188), (128, 1.192), (130, 1.232), (106, 1.240)], s), 'gund', mat=M['satin'], th=.009, lift=.005, name='lat'); PL(H, sides([(94, 1.184), (91, 1.142), (126, 1.146), (128, 1.188)], s), 'deep', th=.009, lift=.005, name='lat')
        # flanks: black plates that step down to the belt, one thin light between them
        a = PL(T, sides([(40, 1.108), (62, 1.120), (90, 1.134), (98, 1.100), (78, 1.090), (58, 1.082), (46, 1.060), (42, 1.083)], s), 'black', mat=M['satin'], bone='spine', th=.008, lift=.005, lstep=.022, name='flank'); add(light(over(a), sides([(51, 1.106), (61, 1.088)], s), M['glow'], 'spine', w=.0036)); groove(over(a), sides([(64, 1.119), (76, 1.092)], s), .0016, .0008)
        PL(T, sides([(43, 1.078), (50, 1.061), (56, 1.040), (57, .975), (41, .975), (39, 1.030)], s), 'black', mat=M['satin'], bone='spine', th=.010, lift=.005, lstep=.024, crest=[[(s * 46, 1.060, .002), (s * 48, .985, .002)]], name='flank')
        q = PL(T, sides([(39, 1.060), (46, 1.078), (50, 1.060), (44, 1.045)], s), 'gun', mat=M['metal'], bone='spine', th=.013, lift=.006, name='flank')
    # ---- abdomen: three emerald panels, a centre line, brass eyes
    AB = [(0, 1.122), (4, 1.124), (14, 1.143), (30, 1.128), (33, 1.103), (37, 1.085), (35, 1.050), (36, .965), (0, .965)]; AB = AB + [(-u, z) for u, z in AB[::-1] if u]; a = PL(T, AB, 'green', bone='spine', th=.009, lift=.005, bev=.003, lstep=.020, name='abs', edge=.25, rim='#5E9C80'); A = over(a)
    groove(A, [(0, 1.124), (0, 1.040)], .0044, .0016); groove(A, [(0, 1.036), (0, .965)], .0016, .0007); groove(A, [(1.6 * math.cos(t), 1.038 + .0032 * math.sin(t)) for t in np.linspace(0, 6.28, 12)], .0018, .0008)
    for s in (1, -1):
        groove(A, sides([(27, 1.131), (27, 1.100), (13, 1.065), (12, 1.052)], s), .0018, .0009); groove(A, sides([(36, 1.083), (31, 1.083), (27, 1.072), (26, .965)], s), .0016, .0008); groove(A, sides([(4, 1.0615), (12, 1.052), (17, 1.040)], s), .0014, .0006); mark('worn', [A.at(s * (.9), z)[0] for z in np.linspace(1.042, 1.122, 80)], .0006, '#3A9A72', .5)
        q = PL(T, sides([(27, 1.122), (36, 1.126), (40, 1.108), (35, 1.094), (28, 1.101)], s), 'bronze', mat=M['metal'], bone='spine', th=.013, lift=.006, bev=.003, edge=.5, rim='#A08D69', name='eye'); c, n = over(q).at(s * 32.5, 1.1115, -.001); add(ring_joint(c, n, .0082, 'spine', mt, h=.004, seg=10, name='eye'))
        q = PL(T, sides([(29, 1.040), (36, 1.046), (41, 1.030), (40, 1.008), (34, 1.000), (29, 1.006)], s), 'lime', bone='spine', th=.011, lift=.006, bev=.0025, edge=.4, rim='#66A88B', name='hipplate'); add(bolt(over(q), s * 35, 1.022, .0036, M['metal'], host=q, col=G['brass']))
    # ---- back: spine, shoulder blades, harness, lights
    bk = lambda l, s: [(s * (180 - u), z) for u, z in l]
    for s in (1, -1):
        q = PL(H, bk([(7, 1.330), (30, 1.348), (58, 1.330), (64, 1.290), (44, 1.238), (8, 1.262)], s), 'green', th=.011, lift=.007, lstep=.024, name='blade', edge=.25, rim='#66A88B', shape=lambda u, v: .004 * math.exp(-((180 - abs(u) - 34) / 14) ** 2 - ((v - 1.30) / .03) ** 2)); Q = over(q); groove(Q, bk([(12, 1.325), (38, 1.300), (40, 1.245)], s)); add(light(Q, bk([(46, 1.318), (52, 1.296), (44, 1.262)], s), M['glow'], 'chest', w=.0034))
        PL(H, bk([(8, 1.254), (43, 1.230), (52, 1.196), (38, 1.168), (8, 1.182)], s), 'gund', mat=M['satin'], th=.009, lift=.006, lstep=.026, name='blade'); q = PL(H, bk([(8, 1.174), (38, 1.160), (52, 1.186), (52, 1.146), (36, 1.108), (8, 1.120)], s), 'green', th=.009, lift=.006, lstep=.026, name='blade', edge=.25, rim='#66A88B'); add(lamp(over(q), bk([(20, 1.143), (28, 1.140), (28, 1.149), (20, 1.152)], s), M['glow'], 'chest', spill=.012))
        PL(T, bk([(8, 1.112), (36, 1.100), (54, 1.136), (56, 1.090), (34, 1.040), (8, 1.050)], s), 'black', mat=M['satin'], bone='spine', th=.008, lift=.005, lstep=.026, name='blade'); PL(T, bk([(8, 1.042), (33, 1.032), (52, 1.070), (50, .96), (8, .96)], s), 'deep', bone='spine', th=.008, lift=.005, lstep=.028, name='blade')
    for i, z in enumerate(np.linspace(.985, 1.345, 10)): h = .36 / 9 * .44; q = PL(H if z > 1.1 else T, [(174.5, z - h), (185.5, z - h), (186.5, z + h * .3), (183, z + h), (177, z + h), (173.5, z + h * .3)], 'gun', mat=M['metal'], bone='spine' if z < 1.15 else 'chest', th=.016, lift=.007, bev=.003, crest=[[(180, z - h * .8, .004), (180, z + h * .8, .004)]], edge=.5, name='spines'); i % 3 == 1 and add(lamp(over(q), [(179, z - .003), (181, z - .003), (181, z + .004), (179, z + .004)], M['glow'], 'spine' if z < 1.15 else 'chest', spill=.006))
    # ---- neck: black segments, emerald side plates, a high collar behind
    NK = Round(x.bvh, (0, .005, 1.345), (0, -.030, 1.447), front0=True, lo=-.02, hi=.0, nu=72, nv=24, reach=.12, rmin=.03, rmax=.068, soft=(1.5, 1.2)); x.neck = NK
    def make(sg, rw, wave): o = ring_sheet('neck', sg, rw, lambda a, t: NK.at(a / D2R, -.016 + .118 * t, .0045 + .006 * (1 - t) ** 3 - (.0016 * (.5 + .5 * math.cos(2 * math.pi * t * 7)) ** 3 if wave else .0006))[0]); ((co(o) - co(o).mean(0)) * normals(o)).sum() < 0 and o.data.flip_normals(); return paint(o, M['rubber'], color=C['black'])
    lo, hi = make(20, 7, 0), make(72, 70, 1); pair(lo, hi); copy_weights(x.body, lo, 2); no_arms(lo); lo['tris'] = 260; add(lo)
    for i, (v0, v1, w0, w1) in enumerate(((.004, .027, 24, 30), (.030, .051, 30, 35), (.054, .073, 35, 40))): q = PL(NK, [(-w0, v0), (w0, v0), (w1, v1), (-w1, v1)], 'black', mat=M['satin'], bone='neck' if i else 'chest', th=.005, lift=.004, bev=.0018, lstep=.02, edge=.35, name='throat'); groove(over(q), [(-w0 * .55, v0), (-w1 * .5, v1)]); groove(over(q), [(w0 * .55, v0), (w1 * .5, v1)])
    for s in (1, -1):
        q = PL(NK, [(s * u, v) for u, v in ((32, .000), (56, -.004), (78, .030), (86, .078), (72, .086), (52, .066), (41, .034))], 'green', bone='neck', th=.006, lift=.006, bev=.002, lstep=.02, edge=.45, rim='#86B8A0', name='neckplate'); groove(over(q), [(s * 47, .004), (s * 56, .040), (s * 70, .078)], .0026, .0012, G['coal']); add(light(over(q), [(s * 60, .012), (s * 72, .042), (s * 78, .072)], M['glow'], 'neck', w=.0026, spill=.008))
        PL(NK, [(s * u, v) for u, v in ((82, -.006), (172, -.006), (172, .050), (128, .050), (96, .030))], 'black', mat=M['satin'], bone='chest', th=.006, lift=.014, back=True, bev=.002, lstep=.026, name='highcollar', edge=.5)
    return [p for p in P if p]
