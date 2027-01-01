"""Gemi: a mountain of muscle with a bonfire for a head. Bare bronze torso, the four-point star burning on his chest,
white karate trousers, bare feet, and a belt that carries every colour. Nothing human above the collarbones: the neck burns away into a fire collar."""
from core import *
from scipy.spatial import cKDTree
RB = ['#FF2D55', '#FF8A1F', '#FFD92E', '#35D67C', '#22B8E8', '#3F6BFF', '#9A4DFF', '#FF3FA0']
# ---------------------------------------------------------------- the physique: a heavyweight who kicks. Everything here works on whole arrays, so the finest body mesh takes seconds
def grow(o):
    """Turns the lean base body into Gemi: wide boulder shoulders and lats over a hard waist, thick arms and thighs. Scales limbs about their bones, so the muscles of the base survive."""
    P, N = co(o), normals(o); ss = smoothstep; x, y, z = abs(P[:, 0]), P[:, 1], P[:, 2]; X = np.stack([x, y, z], 1); arm = ss(.2, .27, x) * ss(.86, .95, z); g = lambda c, r: np.exp(-((X - np.array(c)) ** 2).sum(1) / r ** 2); leg = ss(.14, .32, z) * ss(.98, .84, z); front_, back = ss(.0, -.6, N[:, 1]), ss(-.1, .6, N[:, 1])
    ch = ss(1.06, 1.24, z) * ss(1.45, 1.36, z) * (1 - arm); nk = ss(1.38, 1.44, z) * ss(1.56, 1.47, z); trap = np.exp(-((z - 1.405) / .05) ** 2) * ss(.03, .07, x) * ss(.22, .12, x) * ss(.1, .6, N[:, 2]) * ss(-.03, .03, y)
    a = .013 * ch * (1 + .35 * back) + .016 * arm + .017 * leg + .018 * g((.205, .01, 1.30), .075) + .024 * trap + .008 * g((.085, -.10, 1.285), .07) * front_ + .010 * g((.235, -.02, 1.21), .055) + .010 * g((.245, .05, 1.20), .06) + .010 * g((.318, 0, 1.02), .06) + .010 * nk + .002
    P = P + N * a[:, None]; x = abs(P[:, 0]); z = P[:, 2]; w = .040 * ss(.02, .17, x) * np.maximum(ss(1.06, 1.28, z), ss(.215, .26, x) * ss(.70, .76, z)); P[:, 0] += np.copysign(w, P[:, 0])
    x = abs(P[:, 0]); P[:, 2] += .020 * np.exp(-((z - 1.185) / .045) ** 2) * ss(-.02, -.08, P[:, 1]) * ss(.24, .17, x); set_co(o, P); smooth_mod(o, .3, 2); return o
def sculpt(o, J, seed=4):
    """Carves the anatomy into a fine body mesh: muscle bellies first, then the cuts between them, then tendons. Left and right differ by a few millimetres."""
    rng = np.random.default_rng(seed); ss = smoothstep; A, E, W = (np.array(J[k], float) for k in ('shoulder', 'elbow', 'wrist'))
    def frame(s):
        m = np.array([s, 1, 1.]); a, e, w = A * m, E * m, W * m
        def L(t, ang, lo=0):                                                   # a spot on the arm: share along the bone, angle round it (0 outside, 90 front, 180 inside, -90 back)
            p, q = (e, w) if lo else (a, e); u = (q - p) / np.linalg.norm(q - p); f = np.array([0, -1., 0]); f = f - u * f.dot(u); f /= np.linalg.norm(f); r = np.cross(u, f) * s; r = r * np.sign(r[0] * s); th = np.radians(ang); d = r * np.cos(th) + f * np.sin(th); return p + (q - p) * t, d
        return L
    def run(items, soft=1):
        """items: ('pad', spot, toward, half length, half width, height, squareness) or ('cut', spots, width, height). Spots: ('F'|'B', x, z) seen from front or back, ('S', angle, z) on the flank (0 = side, 90 = front), ('U'|'L', t, angle) on the arm."""
        k = Skin(o); P = k.p; N = k.n.copy(); e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); dg = np.bincount(e.ravel(), minlength=len(P))[:, None] + 1
        for _ in range(6): Q = N.copy(); [np.add.at(Q, e[:, i], N[e[:, 1 - i]]) for i in (0, 1)]; N = Q / np.maximum(np.linalg.norm(Q, axis=1, keepdims=True), 1e-9)
        D = np.zeros(len(P)); tr = cKDTree(P)
        def spot(s, q):
            f = q[0]
            if f in 'FB':                                                      # seen from front or back; a spot that misses the body slides inwards until it meets it
                g = -1 if f == 'F' else 1; X = q[1]
                while X > -.02:
                    h = k.b.ray_cast((s * X, 2 * g, q[2]), (0, -g, 0), 4)
                    if h[0] is not None and h[1].y * g > .12: return np.array(h[0]), N[tr.query(np.array(h[0]))[1]]
                    X -= .004
            if f == 'S': O, d = np.array([0, 0, q[2]]), np.array([s * np.cos(np.radians(q[1])), -np.sin(np.radians(q[1])), 0])
            else: O, d = frame(s)(q[1], q[2], f == 'L')                        # from the bone outwards
            h = k.b.ray_cast(O.tolist(), d.tolist(), .26 if f == 'S' else .11); h = h if h[0] is not None else k.b.find_nearest((O + d * .065).tolist()); return np.array(h[0]), N[tr.query(np.array(h[0]))[1]]
        for s in (1, -1):
            for it in items:
                j = (lambda q: q) if s > 0 else (lambda q: (q[0], q[1] + rng.normal() * .0018, q[2] + rng.normal() * .0018) if q[0] in 'FB' else (q[0], q[1] + rng.normal() * 1.2, q[2] + rng.normal() * .0018) if q[0] == 'S' else (q[0], q[1] + rng.normal() * .008, q[2] + rng.normal() * 2))
                if s < 0 and all(q[0] in 'FB' and q[1] == 0 for q in ([it[1]] if it[0] == 'pad' else it[1])): continue      # the midline is cut once
                if it[0] == 'pad':
                    _, c, t, a, b, h = it[:6]; sq = it[6] if len(it) > 6 else 2.5; c, n = spot(s, j(c)); u = spot(s, t)[0] - c; u = u - n * u.dot(n); u /= np.linalg.norm(u); v = np.cross(n, u); ix = np.array(tr.query_ball_point(c, max(a, b) * 1.5)); d = P[ix] - c; q = ((abs(d @ u) / a) ** sq + (abs(d @ v) / b) ** sq) ** (1 / sq); f = ss(1.25, .25, q) * ss(-.1, .5, N[ix] @ n); D[ix] += h * f
                else:
                    _, pts, w, h = it[:4]; fl = it[4] if len(it) > 4 else .15; q = [spot(s, j(p))[0] for p in pts]; l = [V(p) for p in q]; l = spline(l, max(12, int(sum((l[i + 1] - l[i]).length for i in range(len(l) - 1)) / .003))) if len(l) > 2 else [l[0].lerp(l[1], t) for t in np.linspace(0, 1, 24)]
                    l = np.array([tuple(p) for p in l]); l = np.array([tuple(k.b.find_nearest(p)[0]) for p in l.tolist()]); nl = N[tr.query(l)[1]]; kt = cKDTree(l); d, i = kt.query(P, distance_upper_bound=w * 2.6); m = np.where(d < w * 2.5)[0]; t = i[m] / (len(l) - 1); q = np.clip(np.minimum(t, 1 - t) / max(fl, 1e-3), 0, 1); D[m] += h * np.exp(-(d[m] / w) ** 2) * (.25 + .75 * q * q * (3 - 2 * q)) * ss(-.1, .5, (N[m] * nl[i[m]]).sum(1))
        for _ in range(soft): Q = D.copy(); np.add.at(Q, e[:, 0], D[e[:, 1]]); np.add.at(Q, e[:, 1], D[e[:, 0]]); D = Q / dg[:, 0]
        set_co(o, P + N * D[:, None])
    F, B, S, U, L = (lambda *a, c=c: (c, *a) for c in 'FBSUL'); mm = .001
    pad, cut = (lambda *a: ('pad', *a)), (lambda *a: ('cut', *a))
    run([                                                                      # ---- bellies
        pad(F(.040, 1.160), F(.040, 1.0), .021, .031, 9 * mm, 3.5), pad(F(.039, 1.110), F(.039, 1.0), .022, .030, 9 * mm, 3.5), pad(F(.037, 1.058), F(.037, 1.0), .023, .029, 8 * mm, 3.5), pad(F(.032, 1.000), F(.032, .9), .028, .026, 5 * mm, 3),
        pad(F(.110, 1.345), F(.20, 1.30), .085, .034, 6 * mm), pad(F(.105, 1.255), F(.21, 1.29), .085, .050, 8 * mm, 3),                    # upper and lower chest
        pad(B(.060, 1.400), B(.16, 1.43), .070, .032, 10 * mm), pad(B(.050, 1.300), B(.07, 1.20), .070, .030, 9 * mm), pad(B(.135, 1.290), B(.22, 1.33), .054, .036, 13 * mm), pad(B(.165, 1.245), B(.25, 1.29), .045, .024, 11 * mm), pad(B(.130, 1.165), B(.07, 1.06), .085, .045, 12 * mm), pad(B(.034, 1.060), B(.034, .9), .110, .024, 11 * mm),
        pad(U(.20, 62), U(.45, 20), .066, .034, 8 * mm), pad(U(.22, 0), U(.5, 0), .070, .036, 8 * mm), pad(U(.20, -60), U(.45, -15), .066, .036, 9 * mm),
        pad(U(.62, 88), U(.95, 88), .070, .036, 10 * mm), pad(U(.55, -48), U(.9, -60), .074, .028, 9 * mm), pad(U(.55, -118), U(.9, -110), .082, .030, 8 * mm), pad(U(.72, 18), U(.95, 40), .050, .018, 5 * mm),
        pad(L(.10, 50, ), L(.5, 62), .085, .028, 9 * mm), pad(L(.20, 130), L(.6, 120), .080, .034, 7 * mm), pad(L(.22, -20), L(.6, -5), .080, .024, 6 * mm), pad(L(.22, -75), L(.6, -60), .075, .024, 5 * mm),
    ], 2)
    run([                                                                      # ---- the cuts between them
        cut([F(0, 1.370), F(0, 1.30), F(0, 1.215)], .008, -5 * mm), cut([F(.006, 1.198), F(.055, 1.184), F(.115, 1.190), F(.165, 1.222), F(.200, 1.268)], .012, -7.5 * mm), cut([F(.02, 1.335), F(.09, 1.322), F(.165, 1.322)], .009, -3.2 * mm), cut([F(.135, 1.388), F(.175, 1.350), F(.212, 1.300), F(.228, 1.262)], .009, -8 * mm),
        cut([F(.018, 1.386), F(.075, 1.400), F(.150, 1.404), F(.195, 1.398)], .0085, 7 * mm), cut([F(.030, 1.366), F(.085, 1.378), F(.150, 1.380)], .010, -4 * mm), cut([F(.050, 1.416), F(.085, 1.422), F(.120, 1.424)], .014, -7 * mm, .3), cut([F(.016, 1.386), F(.040, 1.425), F(.062, 1.475)], .010, 8 * mm, .2), cut([F(.0, 1.392), F(.0, 1.400)], .012, -8 * mm, .1), cut([F(.030, 1.470), F(.018, 1.425), F(.006, 1.398)], .008, -4 * mm),
        cut([F(0, 1.190), F(0, 1.10), F(0, 1.005)], .0075, -8 * mm), cut([F(.073, 1.185), F(.080, 1.13), F(.077, 1.07), F(.064, .99)], .0095, -8 * mm), *[cut([F(.004, z), F(.038, z + .001), F(.074, z + .006)], .0065, -6.5 * mm) for z in (1.135, 1.084, 1.031)],
        cut([F(.010, 1.184), F(.050, 1.166), F(.088, 1.128), F(.108, 1.085)], .011, 4 * mm), cut([F(.145, 1.05), F(.118, 1.01), F(.085, .965)], .012, -5 * mm),
        cut([B(0, 1.370), B(0, 1.20), B(0, 1.0)], .011, -7.5 * mm), cut([B(.008, 1.110), B(.055, 1.215), B(.105, 1.300), B(.145, 1.352)], .010, -8 * mm), cut([B(.088, 1.350), B(.082, 1.29), B(.088, 1.225)], .010, -9 * mm), cut([B(.092, 1.345), B(.15, 1.352), B(.205, 1.362)], .009, 7 * mm), cut([B(.095, 1.225), B(.150, 1.262), B(.205, 1.300)], .008, -8 * mm), cut([B(.110, 1.215), B(.170, 1.215), B(.215, 1.245)], .008, -6 * mm),
        cut([B(.062, 1.18), B(.058, 1.10), B(.056, 1.02)], .010, -8 * mm), cut([B(.180, 1.175), B(.135, 1.095), B(.085, 1.030)], .010, -8 * mm),
        cut([U(-.02, 28), U(.20, 30), U(.46, 8)], .0075, -6 * mm), cut([U(-.02, -32), U(.20, -32), U(.46, -8)], .0075, -6 * mm), cut([U(.04, 88), U(.24, 72), U(.44, 38), U(.50, 8)], .0085, -6 * mm), cut([U(.08, -84), U(.30, -66), U(.46, -28), U(.50, 8)], .0085, -6 * mm),
        cut([U(.46, 30), U(.70, 30), U(.96, 42)], .0075, -5.5 * mm), cut([U(.48, -8), U(.72, -6), U(.95, -18)], .007, -4.5 * mm), cut([U(.35, 168), U(.65, 155), U(.92, 140)], .008, -5.5 * mm), cut([U(.30, -88), U(.55, -84), U(.70, -84)], .0075, -5 * mm), cut([U(.56, -38), U(.78, -62), U(.82, -84), U(.78, -106), U(.58, -128)], .007, -4.5 * mm),
        cut([L(.02, 88), L(.20, 92), L(.50, 84)], .0075, -5 * mm), cut([L(.02, 16), L(.25, 22), L(.60, 34)], .0065, -4.5 * mm), cut([L(.06, -42), L(.30, -32), L(.66, -12)], .006, -4 * mm), cut([L(.06, -100), L(.35, -92), L(.75, -80)], .006, -4 * mm),
    ], 2)
    fin = []                                                                   # ---- serratus fingers, oblique slips, striations, tendons
    for i, z in enumerate((1.216, 1.184, 1.152, 1.122)): a = 22 - 2 * i; fin += [cut([S(a - 14, z + .016), S(a, z + .002), S(a + 13, z - .016)], .0095, 8 * mm, .3), cut([S(a - 14, z), S(a, z - .015), S(a + 15, z - .033)], .0045, -5 * mm, .3)]
    for i, z in enumerate((1.095, 1.066, 1.038)): fin += [cut([S(-4, z + .026), S(14, z + .006), S(36, z - .016)], .0055, -3 * mm, .3)]
    for i in range(8): z = 1.215 + .018 * i; fin.append(cut([F(.030 + .003 * (i % 2), z + .012 * (i > 4)), F(.10, .5 * z + .645), F(.170, 1.275 + .006 * i)], .0032, -1.3 * mm, .3))
    for a in (40, 16, -8, -32, -56): fin.append(cut([U(.02, a), U(.14, a * .9), U(.30, a * .6)], .0035, -1. * mm, .3))
    for a, b in ((-26, 2), (-48, -20), (-70, -44)): fin.append(cut([L(.30, a), L(.60, (a + b) / 2), L(.92, b)], .0035, 2.4 * mm, .25))
    for a in (82, 98, 116): fin.append(cut([L(.62, a), L(.80, a), L(1.0, a)], .0032, 2.6 * mm, .25))
    for z in (1.345, 1.325, 1.305): fin.append(cut([B(.022, z - .02), B(.055, z), B(.085, z + .012)], .0035, -1.4 * mm, .3))
    fin += [pad(F(0, 1.030), F(0, .9), .010, .007, -7 * mm, 2), pad(F(.122, 1.232), F(.2, 1.232), .012, .012, 1.6 * mm, 2), pad(F(.122, 1.232), F(.2, 1.232), .005, .005, 4 * mm, 2)]
    run(fin, 1); return o
# ---------------------------------------------------------------- the neck: the human head comes off under the jaw, a stub goes up into the fire
def behead(o):
    """Cuts head and jaw off along a slanted plane and grows a plain neck stub to z 1.56 out of the cut."""
    c, n = V((0, -.095, 1.416)), V((0, -.5, 1)).normalized(); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-5, plane_co=c, plane_no=n, clear_outer=True); bm.edges.ensure_lookup_table(); rim = [e for e in bm.edges if e.is_boundary]; nx = {}
    for e in rim: a, b = e.verts; nx.setdefault(a, []).append(b); nx.setdefault(b, []).append(a)
    loops = []; left = set(nx)
    while left:
        l = [left.pop()]
        while True:
            q = [v for v in nx[l[-1]] if v in left]
            if not q: break
            left.discard(q[0]); l.append(q[0])
        loops.append(l)
    l = max(loops, key=len); R = 22; prev = l; m = len(l); P0 = [v.co.copy() for v in l]; T = []
    for p in P0: a = math.atan2(p.y + .012, p.x); T.append(V((math.cos(a) * .070, -.012 + math.sin(a) * (.072 if p.y < -.012 else .078), 1.56)))
    for r in range(1, R + 1):
        t = r / R; e = t * t * (3 - 2 * t); cur = [bm.verts.new((p.x + (q.x - p.x) * e, p.y + (q.y - p.y) * e, p.z + (q.z - p.z) * t)) for p, q in zip(P0, T)]
        for i in range(m): bm.faces.new((prev[i], prev[(i + 1) % m], cur[(i + 1) % m], cur[i]))
        prev = cur
    bm.faces.new(prev); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.update(); o.data.shade_smooth()
    P = co(o); k = np.exp(-((P[:, 2] - 1.43 - .5 * (P[:, 1] + .095).clip(0)) / .022) ** 2) * (np.hypot(P[:, 0], P[:, 1] + .012) < .115); e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); dg = np.bincount(e.ravel(), minlength=len(P))[:, None]     # the join is rubbed smooth
    for _ in range(25): Q = np.zeros_like(P); np.add.at(Q, e[:, 0], P[e[:, 1]]); np.add.at(Q, e[:, 1], P[e[:, 0]]); P = P + (Q / dg - P) * (.6 * k)[:, None]
    set_co(o, P); return o
# ---------------------------------------------------------------- the head of fire
HC = V((0, -.022, 1.665))                                                      # middle of the head
def fire_head(parts, paint_glow):
    """Everything above the neck. face_flame: the fierce mask, a closed skull of fire. mane_flame: crown, mane, fire collar and beard of licks (src3d may hide it once it draws the blaze as a volume). ember_glow: what burns inside the eyes and the mouth.
    Vertex colour of the flame materials is data for the shader: r = how far towards a tip, g = place on the rainbow (0 red, .125 orange, .25 yellow ... 1 red), b = how freely it moves."""
    FM, MM, GM = material('face_flame', (1, 1, 1), 1), material('mane_flame', (1, 1, 1), 1), material('ember_glow', (1, 1, 1), 1, 0, (1, 1, 1)); ss = smoothstep; g2 = lambda x, z, cx, cz, rx, rz: np.exp(-((x - cx) / rx) ** 2 - ((z - cz) / rz) ** 2)
    def data(o, mat, A): paint(o, mat); a = np.ones((len(o.data.vertices), 4)); a[:, :3] = A; o.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); parts.append(o); return o
    def put(o, mat, h, g, b): return data(o, mat, np.stack([np.clip(h, 0, 1), np.clip((np.asarray(g) + 1) / 2, 0, 1), np.clip(b, 0, 1)], 1))
    fb = lambda P, s, o=3: np.array([noise.fractal(V(p * s), 1., 2., o) for p in P])
    # the mask: a plain skull, then brow, sockets, cheek blades and a snarl pressed into it
    Z = [-.170, -.140, -.085, -.02, .05, .11, .155, .185]; WX = [.050, .080, .108, .124, .130, .120, .088, .012]; FY = [.082, .112, .132, .138, .138, .124, .090, .012]; BY = [.070, .100, .122, .134, .138, .128, .092, .012]; cub = lambda Y, z: np.interp(z, zz, np.convolve(np.pad(np.interp(zz, Z, Y), 20, 'edge'), np.hanning(41) / np.hanning(41).sum(), 'valid')); zz = np.linspace(Z[0], Z[-1], 400)
    na, nz = 300, 210; aa = np.linspace(0, 2 * np.pi, na, endpoint=False); vz = np.linspace(Z[0], Z[-1], nz); AA, VZ = np.meshgrid(aa, vz); sx, cy = np.sin(AA), np.cos(AA)
    X, Y = sx * cub(WX, VZ), np.where(cy > 0, -cy * cub(FY, VZ), -cy * cub(BY, VZ)); ax = abs(X); fr = ss(.05, .55, cy)
    def seg(x0, z0, x1, z1): t = np.clip(((ax - x0) * (x1 - x0) + (VZ - z0) * (z1 - z0)) / ((x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1); return np.hypot(ax - x0 - t * (x1 - x0), VZ - z0 - t * (z1 - z0)), t
    db, tb = seg(.006, .010, .118, .076); brow = np.exp(-(db / (.013 + .005 * tb)) ** 2) * (1 - .45 * tb); ds, _ = seg(.040, -.004, .088, .024); sock = ss(.034, .010, ds) * (VZ < .012 + .62 * ax); dc, tc = seg(.046, -.050, .124, .012); cheek = np.exp(-(dc / .017) ** 2); dh, _ = seg(.066, -.088, .112, -.030); holl = np.exp(-(dh / .020) ** 2)
    top, bot = mouth_edge(ax); mo = np.minimum(top - VZ, VZ - bot); lips = np.exp(-(mo / .010) ** 2) * (ax < .074); gouge = np.exp(-((ax - .010 - .10 * (VZ - .03).clip(0)) / .0045) ** 2) * ss(.005, .03, VZ) * ss(.10, .06, VZ); ridge = np.exp(-(ax / .011) ** 2) * ss(-.055, -.02, VZ) * ss(.045, .0, VZ)
    rg = np.stack([X, Y, VZ], 2).reshape(-1, 3); st = fb(rg * [1, 1, .28], 42).reshape(nz, na); flow = fb(rg * [1, 1, .22] + 5, 90, 2).reshape(nz, na)                                                             # streaks that run up the head
    D = fr * (.018 * brow - .026 * sock + .015 * cheek - .014 * holl + .007 * lips - .030 * ss(-.002, .010, mo) - .006 * gouge + .012 * ridge) + st * (.004 + .008 * (1 - fr)) + flow * .0018
    r = np.hypot(X, Y) + 1e-6; X2, Y2 = X + X / r * D * .55, Y + Y / r * D - .45 * D * fr; P = np.stack([X2, Y2, VZ], 2).reshape(-1, 3) + np.array(HC)
    F = np.array([(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nz - 1) for j in range(na)]); hot = (ss(-.004, .002, mo) * fr > .5) | ((sock * fr) > .30); hf = hot.ravel()[F].mean(1) > .5
    tone = np.clip(.10 + .55 * brow + .45 * cheek + .25 * ridge + .3 * lips + st * .30 + flow * .35 - .55 * gouge - .35 * holl, 0, 1); back = ss(.25, -.75, cy); up = ss(.06, .18, VZ); hue = (.005 + .225 * tone) * (1 - back) - back * (.10 + .30 * ss(-.15, .17, VZ) + .10 * st) + up * .06 * (1 - back)
    h = .10 + .20 * back + .22 * up + .45 * ss(-.135, -.170, VZ); b = .10 + .55 * back + .35 * up + .4 * ss(-.12, -.16, VZ); dd = np.maximum(ss(.0, .014, mo) * fr, ss(.25, .95, sock * fr)).ravel()
    from core import _mesh as _mesh_
    def piece(name, mask): f = F[mask]; u, i = np.unique(f, return_inverse=True); return _mesh_(name, P[u], i.reshape(-1, 4)), u
    o, u = piece('face', ~hf); W0 = lambda P: head_weights(P); put(o, FM, h.ravel()[u], hue.ravel()[u], b.ravel()[u]); set_weights(o, *W0(P[u])); decimate(o, 3200 / (len(o.data.polygons) * 2))
    C = lambda c: np.array(hexc(c)); ramp = lambda t, K: np.stack([np.interp(t, [k for k, _ in K], [C(c)[i] for _, c in K]) for i in range(3)], 1)
    o, u = piece('pit', hf); zl = VZ.ravel()[u]; furnace = np.exp(-((zl + .100) / .014) ** 2 - (X.ravel()[u] / .040) ** 2) * ss(.3, .9, dd[u]); col = ramp(np.clip(dd[u] + .10 * st.ravel()[u], 0, 1), [(0, '#FF8A1F'), (.12, '#FF5A14'), (.35, '#C22A10'), (.7, '#6A100C'), (1, '#3C080A')]) + furnace[:, None] * C('#FF6A1E') * .8; paint_glow(o, GM, col); set_weights(o, *W0(P[u])); decimate(o, 1100 / (len(o.data.polygons) * 2)); parts.append(o)
    kd = cKDTree(P[:, [0, 2]] + (P[:, 1:2] > -.03) * 9)
    def on(x, z, lift): i = kd.query((x, z + HC.z))[1]; return V((x, P[i, 1] - lift, z + HC.z))
    # eyes: slanted almonds, white-hot to a gold rim, each trailing a lick of fire off its outer corner
    for s in (1, -1):
        nu, nv, vs, fs, cs = 20, 8, [], [], []; c0, dr = np.array((.060, .010)), np.array((math.cos(.50), math.sin(.50))); nr = np.array((-dr[1], dr[0]))
        for i in range(nu + 1):
            q = i / nu * 2 - 1; w = .0102 * (1 - abs(q) ** 2.1) ** .75 * (1.15 - .25 * q)
            for j in range(nv + 1): v = j / nv * 2 - 1; x, z = c0 + dr * q * .032 + nr * (w * (v * (.55 if v > 0 else 1.) ) + .0015 * q * q); y = -.115 - .010 * (1 - q * q) + .018 * (q + 1) ** 1.3 * .5 - .004 * (1 - v * v); vs.append((s * x, y, HC.z + z)); k = min(1, abs(q) ** 3 + abs(v) ** 2.5); cs.append(C('#FFF6DC') * (1 - k) * 1.5 + C('#FFB324') * k * 1.15)
        for i in range(nu):
            for j in range(nv): a = i * (nv + 1) + j; fs.append((a, a + 1, a + nv + 2, a + nv + 1))
        o = from_data('eye', vs, fs)
        if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
        paint_glow(o, GM, np.array(cs)); rigid(o, 'eyeL0' if s > 0 else 'eyeR0'); parts.append(o)
    def tongue(Q, r, hu, h0=.10, dh=.12, n=14, sg=7, flat=(1, .48), bone='head', prof=(.75, 1., .86, .52, .20, .0), b0=.35, name='mane', mat=MM):
        sp = spline(Q, n); tt = np.linspace(0, 1, n); o = tube(name, sp, [max(.0006, q * r) for q in np.interp(tt, [0, .14, .34, .62, .86, 1], prof)], sg, flat=flat); t = np.append(np.repeat(tt, sg), []); t = t[:len(o.data.vertices)]; p = co(o); w = fb(p, 16, 2); nr_ = normals(o); set_co(o, p + nr_ * (w * r * .30 * np.sin(np.pi * np.clip(t * 1.1, 0, 1)))[:, None]); rigid(o, bone); put(o, mat, h0 + (1 - h0) * t, hu - dh * t + w * .03, b0 + (1 - b0) * t); return sp
    U, Bk = V((0, 0, 1)), V((0, 1, 0)); rd = random.Random(11)
    # brows: two hard blades of fire that crash down to the middle and flick out past the temples. They ride on their own bones
    for s in (1, -1):
        q = [on(s * x, z, l) for x, z, l in ((.003, .002, -.003), (.030, .022, -.001), (.070, .047, .002), (.104, .070, .004))]; q += [V((s * .140, -.060, HC.z + .112)), V((s * .158, -.018, HC.z + .168))]; tongue(q, .0135, .235, .05, .16, 22, 8, (1, .9), 'browL0' if s > 0 else 'browR0', (.7, 1.1, 1.15, .85, .4, 0), .1, 'brow', FM)
        q = [on(s * .086, .020, .002), V((s * .118, -.105, HC.z + .046)), V((s * .142, -.060, HC.z + .078)), V((s * .150, -.018, HC.z + .125))]; tongue(q, .0062, .27, .05, .15, 12, 6, (1, .8), 'head', (.6, 1, .8, .5, .25, 0), .2, 'trail', FM)
    # fangs: four licks of hot fire in the snarl
    for s in (1, -1):
        for x, up_, L in ((.036, 1, .027), (.024, 0, .021)): t_, b_ = mouth_edge(np.array([x])); z0 = float(t_[0] if up_ else b_[0]); d = -1 if up_ else 1; y = on(s * x, z0 + .012 * -d, 0).y; a = V((s * x, y + .010, HC.z + z0 - d * .006)); o = tube('fang', [a, a + V((-s * .001, -.006, d * L * .55)), a + V((-s * .004, -.004, d * L))], [.0075, .0050, .0004], 7); p = co(o); k = np.clip((p[:, 2] - a.z) / (d * L), 0, 1)[:, None]; paint_glow(o, GM, C('#FF9A2A') * (1 - k) + C('#FFF0C0') * k * 1.2); rigid(o, 'mouth0'); parts.append(o)
    # the crown: nine big licks, each its own colour, leaning back and crossing at the tips; every one throws off a smaller lick
    CR = [(.0, .27, .050, .13), (.55, .36, .052, .24), (-.55, .33, .052, .03), (1.10, .34, .050, .36), (-1.10, .40, .052, -.10), (1.75, .44, .056, .50), (-1.75, .38, .056, -.22), (2.55, .42, .060, .64), (-2.55, .46, .060, -.34)]
    for i, (a, L, r_, hu) in enumerate(CR):
        o_ = V((math.sin(a), -math.cos(a), 0)); sd = V((math.cos(a), math.sin(a), 0)) * (1 if a >= 0 else -1); f = abs(a) / 2.6; c = HC + V((o_.x * .088, o_.y * .088 + .012, .085 - .03 * f)); ou = .6 + .4 * rd.random(); Q = [c - o_ * .030 - U * .05, c + o_ * .034 + U * L * .18, c + o_ * .050 * ou + U * L * .42 + sd * L * .08 + Bk * L * .07, c + o_ * .004 + U * L * .74 - sd * L * .07 + Bk * L * .20, c - o_ * .018 * ou + U * L * 1.08 + sd * L * .05 + Bk * L * .42]; sp = tongue(Q, r_, hu, .12)
        if i % 2: b0 = sp[8 + i % 3]; w = sd * (1 if i % 4 == 1 else -1); k = L * (.38 + .12 * rd.random()); tongue([b0, b0 + w * k * .26 + U * k * .30 + o_ * .012, b0 + w * k * .38 + U * k * .72 + o_ * .018, b0 + w * k * .30 + U * k * 1.15 + Bk * .03], r_ * .42, hu - .06, .35, .08, 12, 7)
    for a, L in ((0, .42), (2.1, .36), (-2.1, .38)): o_ = V((math.sin(a) * .034, -math.cos(a) * .034 + .03, .10)); tongue([HC + o_, HC + o_ * 1.3 + U * L * .35, HC + o_ * .9 + U * L * .7 + Bk * .04, HC + o_ * 1.2 + U * L + Bk * .12], .050, .27 - .04 * a, .05, .20, 18, 8, (1, .9))
    def veil(name, n, z0, r0, hi_, flare, hue, seg=8, rows=7, skew=.5, h0=.10, b0=.04, bone='head', y0=HC.y, arc=None, seed=1, root=1, root_hue=.03):
        """A skirt of fire round the head: one thin sheet whose top edge breaks into n licks. z0, r0, hi_, flare, hue: functions of the angle (0 front, pi back)."""
        r_ = np.random.default_rng(seed); lo, hi2 = arc or (0, 2 * np.pi); ed = np.cumsum(r_.uniform(.7, 1.3, n)); ed = np.r_[0, ed] / ed[-1]; am = r_.uniform(.62, 1.15, n); ph = r_.uniform(.35, .65, n); m = n * seg + (arc is not None); vs, H, G, fs = [], [], [], []
        for i in range(m):
            k = min(i // seg, n - 1); f = i / seg - k; a0 = lo + (ed[k] + (ed[k + 1] - ed[k]) * f) * (hi2 - lo); w = (ed[k + 1] - ed[k]) * (hi2 - lo); pk = (f / ph[k] if f < ph[k] else (1 - f) / (1 - ph[k])); ht = hi_(a0) * (.30 + .70 * am[k] * pk ** 1.35); fade = 1 if arc is None else min(1, min(i, m - 1 - i) / seg + .02); ht *= fade
            for j in range(rows + 1):
                v = j / rows; c = a0 + w * ((ph[k] - f) * .55 * v ** 1.5 + skew * (v ** 2 - .35 * v) * (1 if k % 2 else .4)); t = V((c * 5, v * 2, seed)); q = r0(a0) + flare(a0) * (v ** 1.6) - .014 * root * (1 - v) ** 4 + .008 * noise.noise(t); z = z0(a0) + ht * v + .022 * noise.noise(V((math.cos(a0) * 2.6, math.sin(a0) * 2.6, seed * 3.))) * (1 - v) * root; vs.append((math.sin(c) * q, y0 - math.cos(c) * q * 1.04 + .10 * ht * v * v, z)); H.append(h0 + (1 - h0) * v ** 1.1); G.append((lambda e: hue(a0) * (1 - e) + (root_hue + round(hue(a0) - root_hue)) * e)(max(0, 1 - v * 2.6) * root) - .10 * v + .04 * noise.noise(t * 2))
        R_ = rows + 1
        for i in range(m if arc is None else m - 1):
            for j in range(rows): p, q = i * R_ + j, ((i + 1) % m) * R_ + j; fs.append((p, q, q + 1, p + 1))
        o = from_data(name, vs, fs); rigid(o, bone); H = np.array(H); put(o, MM, H, np.array(G), b0 + .30 * H); return o
    bk = lambda a: .5 - .5 * math.cos(a); side = lambda a: abs(math.sin(a))                                                                  # 0 front, 1 back; 1 at the ears
    wheel = lambda k, off: (lambda a: off + k * (a / (2 * math.pi)))
    # the hairline and the mane: skirts of fire that climb the skull and sweep back
    veil('mane', 11, lambda a: HC.z + .070 - .045 * bk(a), lambda a: .130, lambda a: .15 + .06 * bk(a), lambda a: .004, wheel(-1, .16), seed=3, skew=.8)
    veil('mane', 9, lambda a: HC.z - .035 - .03 * bk(a), lambda a: .128, lambda a: .25 + .10 * bk(a), lambda a: .035, lambda a: -.02 - .34 * math.sin((a - .95) / 4.38 * math.pi), arc=(.95, 5.33), seed=5, rows=8)
    veil('mane', 8, lambda a: HC.z - .115 - .02 * bk(a), lambda a: .108, lambda a: .20 + .08 * bk(a), lambda a: .055, lambda a: .10 - .30 * math.sin((a - 1.15) / 3.98 * math.pi), arc=(1.15, 5.13), seed=8)
    # under the mask: a ruff of licks, low in front so the snarl stays free, high at the jaw line; below it the fire collar that eats the neck
    veil('beard', 21, lambda a: 1.478 + .012 * bk(a), lambda a: .062, lambda a: .050 + .085 * side(a) ** 1.5 + .05 * bk(a), lambda a: .054 + .020 * side(a), lambda a: .16 - .14 * bk(a) + .05 * math.sin(a * 5), seed=13, h0=.15, y0=-.014, root=.3, seg=6, rows=7)
    veil('collar', 17, lambda a: 1.415 + .034 * bk(a), lambda a: .050 + .010 * bk(a), lambda a: .125 + .02 * bk(a), lambda a: .064, lambda a: .10 + .10 * math.sin(a * 3 + 1), seg=6, rows=7, seed=21, h0=.12, bone='neck', y0=-.008, root=0)
def mouth_edge(ax):
    """Upper and lower edge of the snarl at distance ax from the middle, heights from the middle of the head: a jagged grin with raised corners."""
    k = np.clip(ax / .066, 0, 1); zig = lambda f, p: abs(((ax * f + p) % 1) * 2 - 1); op = 1 - k ** 3; top = -.083 + .026 * k ** 1.6 + .006 * op * (zig(58, .2) - .5); bot = -.083 + .026 * k ** 1.6 - .046 * op + .007 * op * (zig(72, .6) - .5) * 1.2; return np.where(ax > .066, -9, top), np.where(ax > .066, 9, bot)
def head_weights(P):
    """The mask hangs on the head; what surrounds the mouth follows the mouth bone a little, the brow region its brow bone."""
    q = P - np.array(HC); x, z = q[:, 0], q[:, 2]; fr = smoothstep(-.02, -.07, q[:, 1]); m = np.exp(-(x / .070) ** 4 - ((z + .095) / .034) ** 4) * fr; b = np.exp(-((z - .010 - .55 * abs(x)) / .026) ** 2) * fr * smoothstep(.13, .10, abs(x)) * .8 * (1 - m); l = smoothstep(-.012, .012, x); return ['head', 'mouth0', 'browL0', 'browR0'], np.stack([1 - m - b, m, b * l, b * (1 - l)], 1)
# ---------------------------------------------------------------- skin: painted in two layers, broad tones on the sculpt and fine ones on the finished atlas
SKIN = {k: np.array(hexc(c)) for k, c in dict(mid='#B5704A', tan='#C98A5E', fold='#7A3B26', joint='#A4553F', palm='#C98F70', ember='#F0641E').items()}
def skin_paint(o, J, mat):
    """Broad skin tones, set straight on the fine mesh: tan on the ridges, red-brown in the folds, red at the joints, the neck glowing where it goes up in flames. No painted light."""
    P, N = co(o), normals(o); e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); dg = np.bincount(e.ravel(), minlength=len(P))[:, None]; S = P.copy(); cav = []; ss = smoothstep; x, z = abs(P[:, 0]), P[:, 2]
    for i in range(60):
        Q = np.zeros_like(S); np.add.at(Q, e[:, 0], S[e[:, 1]]); np.add.at(Q, e[:, 1], S[e[:, 0]]); S = Q / dg
        if i in (7, 59): cav.append(((P - S) * N).sum(1))
    c1, c2 = np.clip(cav[0] / .0007, -1, 1), np.clip(cav[1] / .0035, -1, 1); dip, top = np.clip(-c1 * .5 - c2 * .7, 0, 1)[:, None], np.clip(c1 * .35 + c2 * .6, 0, 1)[:, None]; K = SKIN; C = np.repeat(K['mid'][None], len(P), 0)
    C += (K['tan'] - K['mid']) * top * .8; C += (K['fold'] - C) * dip * .72; X = np.stack([x, P[:, 1], z], 1); red = np.zeros(len(P))
    for p, r in ((J['elbow'], .042), (J['hand'], .055), (J['ball'], .05), (J['ankle'], .05), ((.122, -.17, 1.232), .013)): d = np.linalg.norm(X - np.array(p), axis=1); red = np.maximum(red, np.exp(-(d / r) ** 2) * (.55 if r > .02 else .95))
    C += (K['joint'] - C) * red[:, None]; w, h = np.array(J['wrist']), np.array(J['hand']); hand = ss(-.02, .03, (X - w) @ (h - w) / np.linalg.norm(h - w)) * (x > .3) * (z < .90); inn = ss(.1, .7, -N[:, 0] * np.sign(P[:, 0])); pal = np.maximum(hand * inn, (z < .03) * ss(-.2, -.8, N[:, 2]))[:, None]; C += (K['palm'] - C) * pal * .75
    nk = (ss(1.402, 1.462, z - .28 * (P[:, 1] + .095).clip(0) + .008 * np.sin(np.arctan2(P[:, 0], P[:, 1]) * 9)) * (np.hypot(P[:, 0], P[:, 1] + .01) < .12))[:, None]; C += (K['ember'] - C) * nk; paint(o, mat); a = np.ones((len(P), 4)); a[:, :3] = C / SKIN['mid']; o.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); return o
def veins(o, J, seed=3):
    """Vein lines on the finished arms and the low belly, as dense points with a width and a height each: [(points, half width, height)]."""
    k = Skin(o); rng = np.random.default_rng(seed); out = []; tr = cKDTree(k.p)
    def arm(s, lo, pts, w, h):
        m = np.array([s, 1, 1.]); a, b = (np.array(J[q], float) * m for q in (('elbow', 'wrist') if lo else ('shoulder', 'elbow'))); u = (b - a) / np.linalg.norm(b - a); f = np.array([0, -1., 0]); f -= u * f.dot(u); f /= np.linalg.norm(f); r = np.cross(u, f); r *= np.sign(r[0] * s); q = spline([V((t, g, 0)) for t, g in pts], 60); L = []; ph = rng.uniform(0, 6, 3)
        for i, c in enumerate(q):
            g = np.radians(c[1] + 3.5 * math.sin(i * .33 + ph[0]) + 2.2 * math.sin(i * .8 + ph[1])); d = r * math.cos(g) + f * math.sin(g); p = a + (b - a) * c[0]; hit = k.b.ray_cast((p + d * .12).tolist(), (-d).tolist(), .2)
            if hit[0]: L.append(tuple(hit[0]))
        add(L, w, h)
    def add(L, w, h):
        L = np.array(L); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = int(d[-1] / .0008) + 2; x = np.linspace(0, d[-1], n); t = x / d[-1]; out.append((np.stack([np.interp(x, d, L[:, i]) for i in range(3)], 1), w * (1 - .45 * t), h * np.minimum(1, np.minimum(t, 1 - t) / .12) * (.75 + .25 * np.sin(x * 260 + seed))))
    mm = .001
    for s in (1, -1):
        j = lambda *p: [(t + rng.normal() * .015, g + rng.normal() * 3) for t, g in p]
        arm(s, 0, j((.16, 52), (.34, 62), (.55, 72), (.78, 66), (1.0, 58)), 2.6 * mm, 1.5 * mm); arm(s, 0, j((.60, 74), (.74, 96), (.90, 110)), 1.8 * mm, 1. * mm)
        arm(s, 1, j((.0, 74), (.18, 62), (.38, 46), (.62, 34), (.92, 28)), 2.5 * mm, 1.6 * mm); arm(s, 1, j((.02, 104), (.22, 112), (.45, 100), (.70, 88), (.95, 70)), 2.3 * mm, 1.4 * mm); arm(s, 1, j((.20, 62), (.32, 82), (.48, 98)), 1.7 * mm, 1. * mm); arm(s, 1, j((.38, 46), (.50, 18), (.66, 2), (.90, -8)), 1.9 * mm, 1.2 * mm); arm(s, 1, j((.50, 18), (.60, 26), (.74, 52), (.84, 66)), 1.5 * mm, .9 * mm); arm(s, 1, j((.30, -30), (.50, -22), (.72, -2)), 1.5 * mm, .9 * mm)
        for xs in ([(.060, 1.055), (.066, 1.030), (.058, 1.000), (.050, .965)], [(.066, 1.030), (.082, 1.010), (.088, .980)]): add([tuple(k.b.ray_cast((s * p.x, -1, p.y), (0, 1, 0), 3)[0]) for p in spline([V((a + rng.normal() * .003, b, 0)) for a, b in xs], 20)], 1.9 * mm, 1.1 * mm)
    return out
def skin_post(vein, J):
    """bake.POST for the skin: mottling, veins, sweat. Works at full atlas sharpness; leaves every other part alone."""
    VP = np.concatenate([v[0] for v in vein]); VW = np.concatenate([v[1] for v in vein]); VH = np.concatenate([v[2] for v in vein]); tree = cKDTree(VP); rng = np.random.default_rng(9); B = np.array([.5, .5, .5])
    def grid(p, mm_, sd): # smooth value noise in space, mean 0, spread about 1
        r = np.random.default_rng(sd).normal(size=(32, 32, 32)).astype(np.float32); q = p / mm_; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); o = 0
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): o = o + r[(i[:, 0] + a) % 32, (i[:, 1] + b) % 32, (i[:, 2] + c) % 32] * np.abs(1 - a - f[:, 0]) * np.abs(1 - b - f[:, 1]) * np.abs(1 - c - f[:, 2])
        return o * 1.6
    def post(C, N, O, pos, part, px, names):
        H = np.zeros(part.shape, np.float32); ids = [i for i, n in enumerate(names) if n == 'skin']; m = np.isin(part, ids)
        if not m.any(): return C, O, H
        p = pos[m].astype(np.float32); c = C[m]; x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]; ss = smoothstep; d, i = tree.query(p, distance_upper_bound=.012); ok = d < .012; i = np.where(ok, i, 0); w = VW[i]; v = np.where(ok, np.exp(-(d / w) ** 2), 0); h = VH[i] * v; near = np.where(ok, np.exp(-(d / (w * 2.4)) ** 2), 0)
        big, mid, fine = grid(p, .060, 1), grid(p, .016, 2), grid(p, .0055, 3); tone = 1 + .050 * big + .035 * mid + .030 * fine; c = c * tone[:, None]; c = c * (1 + np.array([.05, -.05, -.06]) * (mid * .7 + big * .5).clip(-1.5, 1.5)[:, None]); g = c.mean(1, keepdims=True); c = c + (np.array([.80, .98, 1.16]) * g - c) * (.30 * near)[:, None]
        arm = ss(.215, .26, x); lum = (c @ [.3, .5, .2]); dark = np.clip(1.15 - lum / .20, 0, 1)                                   # folds were painted darker: that is where sweat gathers
        zone = np.exp(-((z - 1.18) / .17) ** 2) * (1 - arm) * (x < .2); wet = ss(.45, .95, dark * .75 + zone * .45 + .16 * big + .10 * mid); rough = .50 - .05 * ss(1.28, 1.38, z) + .025 * mid + .03 * fine; rough = rough + (.33 - rough) * wet * .75
        bd = np.zeros(len(p)); sel = np.flatnonzero(zone > .35); q = p[rng.choice(sel, min(len(sel), 170), replace=False)] if len(sel) else p[:1]; rb = rng.uniform(.0014, .0026, len(q)); dd, j = cKDTree(q).query(p, distance_upper_bound=.004); k = dd < rb[np.minimum(j, len(q) - 1)]; bd[k] = np.sqrt(1 - (dd[k] / rb[j[k]]) ** 2); h = h + bd * .0007; rough = np.where(k, .24, rough); nk = ss(1.43, 1.47, z - .28 * (y + .095).clip(0)) * (1 - arm); rough = rough + (.9 - rough) * nk
        C[m] = np.clip(c, 0, 1); O[m, 1] = np.clip(rough, .2, .9); O[m, 2] = 0; H[m] = h + .00012 * fine * (1 - nk); return C, O, H
    return post
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = grow(load_body('male'))
    for k in ('shoulder', 'elbow', 'wrist', 'hand'): J[k] = (J[k][0] + .040, *J[k][1:])
    F = finger_joints(body, J); C = HC
    M = {'skin': material('main_skin', tuple(SKIN['mid']), .48), 'gi': material('gi_gi', hexc('#F3EFF8'), .84), 'belt': material('star_satin', (1, 1, 1), .5), 'gold': material('gold_metal', hexc('#F0B838'), .22, 1), 'star': material('star_crystal', (1, 1, 1), .1, .1)}
    tb = [dict(name=f'tab{n}', parent='hips', pts=[(x * .015, -.205, .945), (x * .060, -.235, .85), (x * .085, -.240, .72), (x * .095, -.235, .59), (x * .10, -.23, .47)]) for n, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=tb + eye_bones({'eyeL': (.060, -.14, 1.675), 'eyeR': (-.060, -.14, 1.675), 'browL': (.055, -.16, 1.705), 'browR': (-.055, -.16, 1.705), 'mouth': (0, -.14, 1.570)})); auto_weights(body, rig, lambda b: not b.startswith(('tab', 'eye', 'brow', 'mouth'))); parts = []
    rb = [V(hexc(c)) for c in RB]
    def spec(a): t = (a / (2 * math.pi) * 8) % 8; i = int(t); f = t - i; return rb[i].lerp(rb[(i + 1) % 8], f)
    # ---- the body: sculpted on the fine mesh, which stays behind as the source of the maps; the game mesh is cut down from it
    hi = load_body('male', 2); hi.name = 'hi_skin'; grow(hi); behead(hi); sculpt(hi, J); skin_paint(hi, J, M['skin']); delete_faces(hi, lambda c, n, f: c.z > .915 or c.z < .22 or (abs(c.x) > .30 and c.z > .6)); mod(hi, 'TRIANGULATE')
    skin = dup(hi, 'skin'); decimate(skin, 12000 / len(skin.data.polygons)); copy_weights(body, skin, 1); skin['hi'] = hi.name; skin['tris'] = 12000; skin['texel'] = 1.7; hi.hide_render = True; hi.hide_set(True); P = np.empty(len(skin.data.polygons) * 3); skin.data.polygons.foreach_get('center', P); P = P.reshape(-1, 3); at = skin.data.attributes.new('texel', 'FLOAT', 'FACE'); at.data.foreach_set('value', np.where(P[:, 2] < .03, .2, np.where(P[:, 2] < .25, .5, np.where((P[:, 1] > .05) & (P[:, 2] > .9), .8, 1.))).astype(np.float32)); parts.append(skin); bs = bvh_of(skin); bake.POST = skin_post(veins(hi, J), J)
    # ---- the star, set flat into the chest
    R0, N, SC = .088, 48, V((0, 0, 1.285)); vs, fs = [], []; rings = 8
    def rad(a): c, s = abs(math.cos(a)), abs(math.sin(a)); return R0 * (1 + .22 * s ** 6) / (c ** .60 + s ** .60) ** (1 / .60)
    yb = min(front(bs, x, SC.z + z)[0].y for x in (-.035, 0, .035) for z in (-.03, 0, .03))
    for k in range(rings + 1):
        r = k / rings
        for i in range(N): a = 2 * math.pi * i / N; x, z = rad(a) * r * math.cos(a), SC.z + rad(a) * r * math.sin(a); q = front(bs, x, z)[0]; w = float(smoothstep(.95, .3, r)); vs.append(V((x, q.y * (1 - w) + min(q.y, yb) * w - .004 - .010 * (1 - r) * (.55 + .45 * abs(math.cos(a * 2)) ** 4), z)))
    for k in range(rings):
        for i in range(N): fs.append((k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i))
    o = face_out(weld(from_data('star', vs, fs, False), .0002))
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    o.data.shade_flat(); copy_weights(body, o, 0, lambda nm, W, P: (['chest'], np.ones((len(P), 1))))
    def sc(p, n): x, z = p.x, p.z - SC.z; a = math.atan2(z, x); r = math.hypot(x, z) / max(.01, rad(a)); return tuple(spec(a + .5).lerp(V((1, 1, 1)), .04 + .75 * max(0, 1 - r * 2.2) ** 1.5))
    paint(o, M['star'], sc); parts.append(o); m = rings * N; o = tube('srim', [vs[m + i % N] + V((0, -.001, 0)) for i in range(N + 1)], .0030, 6, False); rigid(o, 'chest'); paint(o, M['gold']); parts.append(o)
    # ---- white karate trousers, flames licking up from the hems
    pants = shell(body, lambda c, n, f: .20 < c.z < .985 and abs(c.x) < .28, lambda c: .012 + .034 * float(smoothstep(.95, .6, c.z)) + .012 * float(smoothstep(.5, .22, c.z)), 'pants', 2); sd = co(pants)[:, 0].copy(); simulate(pants, body, frames=34, pin=lambda c: 1. if c.z > .945 else 0, grow=.11, gravity=.7); push_out(pants, body, .005); copy_weights(body, pants); split_legs(pants, side=sd); subsurf(pants, 1); solidify(pants, .006, 1)
    def flick(p): a = math.atan2(p.y, abs(p.x) - .155); return .255 + .070 * abs(math.sin(a * 3.5 + .6)) ** 2.2 + .035 * abs(math.sin(a * 8 + 1)) + .02 * fbm(p, 9)
    def gic(p, n):
        h = flick(p) - p.z; c = V((1, 1, 1)) * (1 + .06 * fbm(p, 9)); k = float(smoothstep(-.003, .004, h)); return tuple(c.lerp(spec(.30 + (p.z - .20) * -14 + math.atan2(p.y, p.x) * .6) * .95, k))
    paint(pants, M['gi'], gic); parts.append(pants)
    # ---- the belt: two turns, a square knot and long ends, every colour in order round the waist
    def bc(p, n, off=0): a = math.atan2(p.y + .02, p.x) + off; t = (a / (2 * math.pi) * 16 + (p.z - .95) * 9) % 8; i = int(t); f = t - i; return tuple(rb[i] * (1.0 if f > .07 else .25))
    for z, of in ((.985, .020), (.940, .023)):
        sa = sash('belt', body, z, .046, of, t=.004, folds=1, cy=-.02, seg=240); copy_weights(body, sa); paint(sa, M['belt'], lambda p, n, of=of: bc(p, n, of * 60)); parts.append(sa)
        for e in (-.021, .021): vv = co(sa); q = [V(c) for c in vv[(0 if e < 0 else len(vv) - 240):(240 if e < 0 else None)]]; o = tube('pipe', [c + V((c.x, c.y + .02, 0)).normalized() * .003 for c in q[::3]] + [q[0] + V((q[0].x, q[0].y + .02, 0)).normalized() * .003], .0036, 8, False); copy_weights(body, o); paint(o, M['gold']); parts.append(o)
    kp = front(bvh_of(parts[-1]), 0, .962, 0)[0]; ky = min(c[1] for c in co(sa)) - .012
    for s in (1, -1): o = tube('knot', spline([V((s * .050, ky + .012, .985)), V((s * .020, ky - .016, .978)), V((-s * .014, ky - .020, .948)), V((-s * .040, ky + .004, .932))], 24), .021, 14, flat=(1, .62)); rigid(o, 'hips'); paint(o, M['belt'], lambda p, n, s=s: tuple(rb[int((p.x * s * 30 + 2 + (s < 0) * 3) % 8)])); parts.append(o)
    for ch in tb:
        P = [V(p) + V((0, ky - .205 * -1 - .006, 0)) for p in ch['pts']]; sp = spline(P, 120); sg = 1 if ch['name'] == 'tabL' else -1
        def tf(u, v): i = int(round(v * 119)); x = (u - .5) * 2; return sp[i] + V((x * .030, -.006 * math.cos(x * 2 + v * 5), -.018 * (1 - abs(x)) * (v > .97)))
        o = sheet('end', 7, 120, tf); S = Surf(o, 7, 120); solidify(o, .007, 0); bn = [f"{ch['name']}{i}" for i in range(4)]; chain_weights(o, bn, P, 'hips'); paint(o, M['belt'], lambda p, n, sg=sg: (lambda t: tuple(rb[int(t) % 8] * (1. if t % 1 > .08 else .25)))((1 - p.z) * 15 + (0 if sg > 0 else 4))); parts.append(o)
        for lf in (.0052, -.0052):
            for q in (S.band('e', 0, .10, 0, 1, lf, 3, 60), S.band('e', .90, 1, 0, 1, lf, 3, 60)): weights_like(o, q); paint(q, M['gold']); parts.append(q)
    # ---- gold: one band on each arm, a cuff at each wrist and ankle
    for s in (1, -1):
        L = 'LR'[s < 0]
        for a, b, t, r, h, bone in (('shoulder', 'elbow', .60, .0, .030, 'uarm.'), ('elbow', 'wrist', .90, .0, .034, 'farm.'), ('knee', 'ankle', .86, .0, .030, 'shin.')):
            A0, B0 = V(J[a]), V(J[b]); A0.x *= s; B0.x *= s; d = (B0 - A0).normalized(); c = A0.lerp(B0, t); rr = []; sd = d.cross(V((0, 1, 0))).normalized(); up = sd.cross(d)
            for i in range(40): w = 2 * math.pi * i / 40; dr = sd * math.cos(w) + up * math.sin(w); ht = bs.ray_cast(c, dr, .12); rr.append((ht[0] - c).length if ht[0] else .05)
            mx = [max(rr[i - 1], rr[i], rr[(i + 1) % 40]) + .004 for i in range(40)]; mx = [(mx[i - 2] + mx[i - 1] + mx[i] + mx[(i + 1) % 40] + mx[(i + 2) % 40]) / 5 + .002 for i in range(40)]
            o = ring_sheet('band', 40, 7, lambda w, v: (lambda i: c + d * ((v - .5) * h) + (sd * math.cos(w) + up * math.sin(w)) * (mx[i] + .005 * math.sin(v * math.pi)))(int(round(w / (2 * math.pi) * 40)) % 40)); face_out(o); solidify(o, .005, 1); rigid(o, bone + L); paint(o, M['gold']); parts.append(o)
    # ---- the blaze
    def paint_glow(o, mat, c): paint(o, mat); a = np.ones((len(o.data.vertices), 4)); a[:, :3] = np.clip(c, 0, 2) / 2.2; o.data.color_attributes['Col'].data.foreach_set('color', a.ravel())     # the game shows glow at 2.2 times its painted colour
    fire_head(parts, paint_glow); FIRE_ = ('face', 'pit', 'eye', 'mane', 'brow', 'trail', 'fang', 'beard', 'collar', 'star')
    for n in FIRE_: print('fire', n, sum(len(p.data.polygons) * (2 if len(p.data.polygons[0].vertices) == 4 else 1) for p in parts if p.name.split('.')[0] == n), end=' ')
    for p in parts: p['tris'] = p.get('tris') or {'pants': 7000, 'belt': 700, 'end': 500, 'pipe': 260, 'knot': 440, 'band': 320, 'e': 170, 'srim': 300}.get(p.name.split('.')[0], 0)
    budget([p for p in parts if p.name.split('.')[0] not in FIRE_], 28000); print('biggest', sorted(((len(p.data.polygons), p.name) for p in parts), reverse=True)[:16]); bake_ao(parts, 40, .3, skip=('glow', 'flame', 'void', 'star', 'spk'))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
