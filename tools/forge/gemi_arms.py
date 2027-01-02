"""Gemi's arms: his left is a machine (pauldron, cracked shell, steel bracer, metal hand), his right is bare with an arm band, a steel bracer and a studded fingerless glove."""
from gemini import *
from gemini import _inside
from scipy.ndimage import map_coordinates
LONG = 1.35                                                                    # the steel fingers are longer than the bones: src3d/gemi.js sets the two outer joints this much further out
def parts(x): return left(x) + right(x)
def band(f, lo, hi, off, mat, bone, col, th=.004, name='band', tris=300, seg=48, rows=7, lseg=0):
    """A ring round a limb whose two edges run free: lo, hi = metres along, as fn(degrees) or numbers; off = metres off the skin from lo to hi."""
    g = lambda q, u: q(u) if callable(q) else q; lseg = lseg or max(22, seg // 2); n = len(off); sl = .0032; R = [(-sl, 0, off[0] - th)] + [(0, i / (n - 1), q) for i, q in enumerate(off)] + [(sl, 1, off[-1] - th)]      # (metres past the edge, share of the width, height): the edges slope, so they keep their light from afar
    def make(nm, sg, sub):
        Z = [tuple(a + (b - a) * k / sub for a, b in zip(R[i], R[i + 1])) for i in range(len(R) - 1) for k in range(sub)] + [R[-1]]
        def at(w, t): a, b, h = Z[int(round(t * (len(Z) - 1)))]; u = w / D2R; return f.at(u, g(lo, u) * (1 - b) + g(hi, u) * b + a, h)[0]
        o = ring_sheet(nm, sg, len(Z), at); k = sum((q.normal.dot(V(q.center) - f.a - f.d * (V(q.center) - f.a).dot(f.d)) > 0) for q in o.data.polygons)
        if k < len(o.data.polygons) / 2: o.data.flip_normals()
        return o
    o = make(name, lseg * 4, 4); m_ = len(o.data.vertices) // (lseg * 4); rw = np.zeros((m_, lseg * 4)); rw[4], rw[m_ - 5] = 1, 1; o.data.attributes.new('rimw', 'FLOAT', 'POINT').data.foreach_set('value', rw.ravel()); o.data.set_sharp_from_angle(angle=34 * D2R); paint(o, mat, col if callable(col) else None, (1, 1, 1) if callable(col) else (C[col] if col in C else hexc(col))); l = make(name, lseg, 1); paint(l, mat); return pair(rigid(l, bone), rigid(o, bone))
def key(pts): return lambda u: float(np.interp((u - pts[0][0]) % 360, [p[0] - pts[0][0] for p in pts] + [360], [p[1] for p in pts] + [pts[0][1]]))
def bracer(x, L, P):
    """Polished forearm guard with the cuff that laps over it, the elbow fin and the ring at the wrist: both arms wear one."""
    M = x.M; f = x.limb['farm.' + L]; b = 'farm.' + L; n = f.L; sheen = lambda p, nn: mixc(mixc('#8491A4', '#6E6399', min(1, max(0, .25 + 1.2 * fbm(p, 15)))), '#3A476E', min(1, max(0, .28 + .9 * fbm(p + V((3, 0, 0)), 11)))); steel = lambda p, nn: mixc('#7C8694', '#5A5670', min(1, max(0, .25 + fbm(p, 13))))
    edge = key([(-180, .134), (-142, .126), (-92, .122), (-60, .112), (0, .100), (90, .112), (150, .134)]) if L == 'R' else key([(-180, .112), (-162, .150), (-120, .128), (-60, .112), (0, .100), (80, .100), (126, .108)])
    back = key([(-180, .060), (-130, .068), (-92, .046), (0, .020), (70, .034), (110, .052), (150, .062)])                                     # open in the bend of the elbow
    P.append(band(f, lambda u: edge(u) - .012, n * .855, [.0165, .0150, .0125, .0110], M['iris'], b, sheen, .004, 'bracer', 560, 48, 9)); P.append(band(f, back, edge, [.0205, .0215, .0205, .0190], M['iris'], b, steel, .0045, 'cuff', 640, 48, 9))
    P.append(band(f, lambda u: back(u) + .001, lambda u: back(u) + .016, [.0030, .0170], M['under'], b, 'under', .002, 'lining', 130, 40, 3, lseg=18))
    P.append(band(f, n * .845, n * .965, [.0150, .0205, .0215, .0195, .0150], M['paint'], b, '#67618A', .0135, 'ring', 380, 40, 8)); P.append(band(f, n * .885, n * .925, [.0222, .0226, .0222], M['paint'], b, '#47426A', .003, 'ring', 200, 40, 3, lseg=18)); L == 'L' and P.append(band(f, n * .93, n * 1.0, [.0120, .0085], M['under'], b, 'under', .009, 'ring2', 120, 32, 3, lseg=18))
    P.append(band(f, n * .90, n * .992, [.0165, .0110, .0042], M['under'], b, '#1C1F29', .003, 'lining', 150, 36, 4, lseg=16))
    P.append(plate(Spike(f), [(-.016, .136), (.016, .136), (.028, .112), (.029, .078), (.018, .054), (-.018, .054), (-.029, .078), (-.028, .112)], M['iris'], b, steel, .006, .0205, .0026, .008, back=True, edge=.6, name='fin'))
class Spike(On):
    """The back of the forearm, running on past the elbow and lifting off it: u across, v along."""
    def __init__(s, f): s.f = f
    def p(s, u, v): w = max(v, .030); q = s.f.p(-90 + u / s.f.k[0], w); return q + s.f.d * (v - w) - s.f.dir(-90) * (.25 * max(0, .030 - v))      # closes round the elbow
    def out(s, u, v): return s.f.out(-90, v)
def left(x):
    M = x.M; P = []; add = P.append; u, f = x.limb['uarm.L'], x.limb['farm.L']; neb, vio = nebula('#293A68', '#45437C', .65, 11, 1), nebula('#5C4E88', '#2F3C66', .55, 13, 4); U, FA = 'uarm.L', 'farm.L'
    add(sleeve(u, -.020, u.L, .004, M['under'], U, 'under', 32, 12, .003, 'core', tris=260))
    lo = key([(-180, .125), (-90, .070), (0, .066), (65, .086), (112, .096), (150, .135)]); hi = key([(-180, .222), (-90, .205), (0, .214), (40, .216), (90, .208), (130, .224)])
    add(band(u, lo, hi, [.0085, .0150, .0170, .0160, .0125, .0070], M['paint'], U, neb, .005, 'shell', 620, 48, 12))
    add(plate(u, [(36, .088), (33, .104), (25, .140), (24, .160), (34, .200), (18, .214), (0, .206), (-20, .150), (-22, .088)], M['paint'], U, vio, .007, .0165, .003, name='shellp')); add(plate(u, [(130, .176), (122, .206), (130, .226), (155, .240), (200, .228), (205, .190), (160, .176)], M['paint'], U, vio, .006, .0135, .003, name='shellp'))
    for l in ([(84, .112), (86, .130), (96, .133), (104, .158), (97, .176), (90, .180), (90, .208)], [(98, .126), (97, .099), (110, .098), (122, .114), (135, .134), (150, .150)], [(112, .156), (118, .158), (126, .183), (111, .212), (112, .224)], [(72, .094), (84, .090)], [(-60, .100), (-80, .130), (-70, .150), (-90, .185)], [(-80, .130), (-105, .145)]): add(rod(u, l, M['glow'], U, .0011, 'strip', .0168, 5, name='crack'))
    e = x.at('elbow'); o = sphere('joint', .043, e, 24, 16); paint(o, M['under'], color=C['under']); o['tris'] = 300; add(rigid(o, FA))
    for i in range(3): add(sleeve(u, u.L - .052 + i * .020, u.L - .038 + i * .020, .0085 + .001 * (i % 2), M['under'], U, 'strap', 28, 3, .004, 'ribs', tris=110))
    for i in range(9): a = 20 + i * 20; add(plate(u, [(a - 7, u.L - .046), (a + 7, u.L - .046), (a + 7, u.L - .004), (a - 7, u.L - .004)], M['steel'], U, 'gun', .006, .010, .002, edge=.3, name='ribs2'))
    bracer(x, 'L', P)
    Lf = f.L; o = tube('armcore', [f.a + f.d * (Lf * t) for t in (0, .25, .6, .88, .96, 1.02, 1.07)], [.030, .032, .028, .0235, .0235, .021, .010], 10); paint(o, M['under'], color=C['under']); o['tris'] = 99999; o['nocull'] = 1; o['texel'] = .4; outward(o); add(rigid(o, FA))
    # pauldron: a dome over the shoulder, its silver rim and its star read off the picture
    cb = 'clav.L'; I = x.D[cb].inverted(); ce = V(x.D[cb] @ x.at('shoulder')) + V((.022, -.010, .020)); dome = Dome(I @ ce, I.to_3x3() @ V((.36, -.55, .66)), .098); dv = lambda px: [dome.pixel(x, *q) for q in px]
    dom2 = Dome(dome.c + I.to_3x3() @ V((.004, -.006, .000)), dome.n, .1135); q_ = Matrix.Rotation(-33 * D2R, 3, 'Z'); dom2.n, dom2.X, dom2.Y = (q_ @ a for a in (dome.n, dome.X, dome.Y))             # read off the picture, then turned a little to the front: in the game his shoulder stays further back
    rim_ = dv([(1496, 300), (1464, 322), (1457, 362), (1484, 390), (1515, 383), (1553, 393), (1578, 379), (1606, 388)]); back = [(r * math.cos(a * D2R), r * math.sin(a * D2R)) for a, r in ((-8, 112), (14, 120), (38, 122), (62, 112), (84, 100), (106, 86))]; rim_ = [(-50, 56)] + rim_[1:] + back
    face = [(u_ * .835, v_ * .835) for u_, v_ in rim_]; add(plate(dom2, rim_, M['paint'], cb, neb, .0085, .0, .003, .012, back=True, edge=0, name='pauldron', lstep=.030)); add(rim(dom2, [(u_ * .965, v_ * .965) for u_, v_ in rim_], .0100, .0075, M['iris'], cb, lift=.0085, lstep=.024)); add(plate(dom2, face, M['paint'], cb, neb, .0060, .0085, .003, .008, edge=.15, name='paulplate', lstep=.024))
    under = Dome(dom2.c, dom2.n, .1030); add(plate(under, [(118 * math.cos(a * D2R), 118 * math.sin(a * D2R)) for a in range(0, 360, 24)], M['paint'], cb, nebula('#2A3A68', '#3A3A6E', .6, 11, 2), .004, .0, .002, .012, edge=.1, name='paulunder', lstep=.030))      # the padded plate under it closes the side towards the neck
    add(plate(dom2, dv([(1529, 307), (1542, 318), (1569, 323), (1563, 335), (1568, 357), (1555, 343), (1540, 336), (1518, 340), (1534, 327)]), M['glow'], cb, '#58D8F0', .002, .0158, .0006, .006, edge=0, name='pstar')); add(plate(dom2, dv([(1526, 303), (1543, 316), (1573, 321), (1566, 335), (1570, 362), (1554, 346), (1540, 339), (1513, 342), (1531, 327)]), M['under'], cb, 'under', .0026, .0146, .0008, .006, edge=0, name='pstar2'))
    add(plate(dom2, dv([(1466, 353), (1485, 349), (1498, 354), (1502, 372), (1486, 376)]), M['paint'], cb, '#3E5E94', .0025, .0148, .001, edge=.4, name='paulplate2')); add(rod(dom2, dv([(1470, 360), (1484, 375)]), M['glow'], cb, .0022, 'strip', .0182, 5, name='crack')); add(rod(dom2, dv([(1496, 328), (1505, 325), (1512, 321)]), M['glow'], cb, .0009, 'strip', .0162, 5, name='crack')); add(rod(dom2, dv([(1475, 330), (1478, 326), (1490, 324), (1492, 328), (1480, 332), (1475, 330)]), M['under'], cb, .0014, 'under', .0162, 5, name='slot'))
    o = sphere('joint', .080, V(x.D[cb].inverted() @ x.D[cb] @ x.at('shoulder')) + V((.002, .010, -.004)), 28, 18); paint(o, M['under'], lambda p, n: mixc('#39435A', '#191D28', float(smoothstep(-.2, .5, math.sin(p.z * 420))))); o['tris'] = 300; add(rigid(o, cb))      # ribbed joint: fills the shoulder plate, seen from behind
    # metal hand: a steel and violet palm, three steel segments per finger on dark joints
    J = x.J; W0, H0 = x.at('wrist'), x.at('hand'); ax = (H0 - W0).normalized(); fg = [[V(q) for q in k[::-1]] for k in x.F]; kn = [k[0] for k in fg[1:]]; wd = (kn[0] - kn[3]); wd = (wd - ax * wd.dot(ax)).normalized(); nn = wd.cross(ax).normalized(); mid = sum(kn, V((0, 0, 0))) / 4; Lp = (mid - W0).dot(ax)
    def palm(w, t): c_ = W0.lerp(mid, t) if t < 1 else mid; hw, hn = np.interp(t, [0, .18, .6, 1], [.026, .030, .0415, .0435]), np.interp(t, [0, .18, .6, 1], [.0215, .0205, .0190, .0125]); a, b_ = math.cos(w), math.sin(w); q = lambda v, e_: (abs(v) ** e_) * (1 if v > 0 else -1); return c_ + wd * q(a, .75) * hw + nn * q(b_, .75) * hn
    o = ring_sheet('palm', 28, 12, lambda w, t: palm(w, -.10 + 1.12 * t)); fill_ends(o); paint(o, M['iris'], lambda p, n: mixc('#4A5278', '#262E4E', min(1, max(0, .5 + fbm(p, 26))))); o['tris'] = 320; o['texel'] = 1.5; outward(o); add(rigid(o, 'hand.L'))
    for i in range(3): o = ring_sheet('ribs', 24, 2, lambda w, t, i=i: W0 + (palm(w, .02 + i * .06 + .035 * t) - W0) * 1.0 + (palm(w, .02 + i * .06) - W0.lerp(mid, .02 + i * .06)) * .07); solidify(o, .002, 0); paint(o, M['under'], color=C['strap']); o['tris'] = 90; add(rigid(outward(o) or o, 'hand.L'))
    th = fg[0]; o = tube('thumbbase', [W0.lerp(mid, .30) + wd * .016, th[0].lerp(W0, .25), th[0], th[1]], [.0145, .0165, .0150, .0125], 12); paint(o, M['iris'], color=hexc('#39436A')); o['tris'] = 110; add(rigid(o, 'f00.L'))
    def loft(nm, rings): k = len(rings[0]); m = len(rings); o = from_data(nm, [q for g_ in rings for q in g_], [(a * k + b, a * k + (b + 1) % k, (a + 1) * k + (b + 1) % k, (a + 1) * k + b) for a in range(m - 1) for b in range(k)] + [tuple(range(k))[::-1], tuple((m - 1) * k + b for b in range(k))]); outward(o); o.data.set_sharp_from_angle(angle=24 * D2R); return o
    def pin(nm, c_, h_, r_, l_, mat, cl, bn, n_): e_ = h_.orthogonal().normalized(); g_ = h_.cross(e_); o = loft(nm, [[c_ + h_ * (l_ * q) + e_ * (r_ * math.cos(2 * math.pi * k / n_)) + g_ * (r_ * math.sin(2 * math.pi * k / n_)) for k in range(n_)] for q in (-1, 1)]); paint(o, mat, color=hexc(cl)); o['tris'] = 99999; add(rigid(o, bn))
    for i, p in enumerate(fg):                                                  # squared steel segments with flat tops and cut corners, a dark hinge drum between them, its bright pin showing on both sides
        r = (.0112, .0100, .0102, .0098, .0088)[i]; hx = (p[1] - p[0]).cross(p[3] - p[1]); hx = hx.normalized() if hx.length > 2e-5 else wd; hx = hx if i == 0 or abs(hx.dot(wd)) > .6 else wd
        for j in range(3):
            a, b_ = p[j], p[j + 1]; d = (b_ - a).normalized(); bn = f'f{i}{j}.L'; h_ = (hx - d * hx.dot(d)).normalized(); tp = h_.cross(d); tp = tp if tp.dot(nn if nn.x > 0 else -nn) > 0 else -tp; L_ = (b_ - a).length * LONG * ((.90, .90, 1.50)[j] if i else (.92, .92, 1.45)[j]); q_ = r * (1 - .07 * j)
            S_ = ((.10, .62, .62, .0), (.17, 1.02, .96, 0), (.30, 1.08, 1.04, 0), (.70, 1.00, .96, 0), (.78, .86, .82, 0), (1., .80, .74, 0)) if j < 2 else ((.07, .62, .62, 0), (.13, 1.0, .96, 0), (.45, 1.04, 1.0, 0), (.78, .82, .74, -.10), (.96, .58, .42, -.26), (1., .44, .26, -.34))
            o = loft('finger', [[a + d * (L_ * t) + h_ * (q_ * w_ * u_) + tp * (q_ * (v_ * hh + dz)) for u_, v_ in ((1, -.50), (1, .50), (.62, .92), (-.62, .92), (-1, .50), (-1, -.50), (-.58, -.88), (.58, -.88))] for t, w_, hh, dz in S_]); paint(o, M['steel'], color=hexc(('#C6D0DD', '#D2DBE7', '#DCE4EE')[j])); o['tris'] = 99999; o['texel'] = 1.5; add(rigid(o, bn))
            pin('ball', a, h_, q_ * .80, q_ * .90, M['under'], '#14161C', bn, 10); pin('pinn', a, h_, q_ * .40, q_ * 1.10, M['steel'], '#AEB8C6', bn, 7)
    n = nn if (nn.x < 0) else -nn; q = W0.lerp(mid, .60) + n * .0195; add(star(Flat(q, ax.cross(n), ax), 0, 0, .026, M['star'], 'hand.L', lift=.001, h=.004, name='palm'))
    return P
def fill_ends(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); return o
class Dome(On):
    """A ball cap: u, v are degrees away from its pole."""
    def __init__(s, c, n, r): s.c, s.n, s.R = V(c), V(n).normalized(), r; s.Y = (V((0, 0, 1)) - s.n * s.n.z).normalized(); s.X = s.Y.cross(s.n); s.k = (r * D2R, r * D2R)
    def out(s, u, v): a = math.hypot(u, v) * D2R; d = s.X * (u / max(math.hypot(u, v), 1e-9)) + s.Y * (v / max(math.hypot(u, v), 1e-9)); return s.n * math.cos(a) + d * math.sin(a)
    def pixel(s, x, px, py, bone='clav.L'):
        """(u, v) of the place that lies under a pixel of the picture."""
        I = x.D[bone].inverted(); o, d = RP.ray(px, py); o = I @ o; d = (I.to_3x3() @ d).normalized(); q = o - s.c; b = q.dot(d); D = b * b - q.length_squared + s.R ** 2; p = (q + d * (-b - math.sqrt(max(D, 0)))).normalized(); a = math.degrees(math.acos(max(-1, min(1, p.dot(s.n))))); x_, y_ = p.dot(s.X), p.dot(s.Y); h = math.hypot(x_, y_) + 1e-9; return (a * x_ / h, a * y_ / h)
    def p(s, u, v): return s.c + s.out(u, v) * s.R
def upper(u, skin, weigh, M):
    """The bare upper arm from the shoulder down to the band: closed all round. Where his body has skin it is that skin; under the arm and inside the vest, where the body runs on into the chest, the outline of the full arm below runs up and closes in a round end."""
    b = bvh_of(skin); A = np.arange(72) * 5. - 180; T = np.linspace(-.072, .146, 56); R = np.array([[(lambda h: h[3] if h[0] is not None else np.nan)(b.ray_cast(u.a + u.d * float(t), u.dir(float(a)), .088)) for a in A] for t in T]); ok = ~np.isnan(R); F_ = R.copy()
    for i in range(len(T) - 2, -1, -1): m = np.isnan(F_[i]); F_[i, m] = F_[i + 1, m]
    F_ = np.where(np.isnan(F_), .055, F_); tp = 1 - .30 * smoothstep(.10, -.02, T); dome = np.sqrt(np.clip(1 - (np.minimum(T, 0) / .074) ** 2, .02, 1)); F_ = np.where(ok, F_, F_ * (tp * dome)[:, None]); k = gaussian_filter(ok.astype(float), (2.0, 2.0), mode=('nearest', 'wrap')); S = gaussian_filter(F_, (2.2, 2.4), mode=('nearest', 'wrap')); k = smoothstep(.55, .98, k); F_ = np.minimum(F_ * k + S * (1 - k), np.where(ok, F_ + .0005, 9))
    def make(nm, na, nt, sub):
        ai, ti = np.arange(na) * 72 / na, np.linspace(0, len(T) - 1, nt); G_ = gaussian_filter(F_, sub, mode=('nearest', 'wrap')) if sub else F_; V_ = map_coordinates(np.c_[G_, G_[:, :1]], np.meshgrid(ti, ai, indexing='ij'), order=1); tt = np.interp(ti, np.arange(len(T)), T)
        vs = [u.a + u.d * float(tt[i]) + u.dir(float(-180 + 360 * q / na)) * float(V_[i, q]) for i in range(nt) for q in range(na)] + [u.a + u.d * (float(tt[0]) - .004)]; e = len(vs) - 1
        o = from_data(nm, vs, [(i * na + q, i * na + (q + 1) % na, (i + 1) * na + (q + 1) % na, (i + 1) * na + q) for i in range(nt - 1) for q in range(na)] + [(e, (q + 1) % na, q) for q in range(na)]); k = sum((p.normal.dot(V(p.center) - u.a - u.d * (V(p.center) - u.a).dot(u.d)) > 0) for p in o.data.polygons); k < len(o.data.polygons) / 2 and o.data.flip_normals()
        weigh(o, 3); nm_, W = weights_of(o); nm_ = list(nm_); W = np.asarray(W).copy(); ca, ua = nm_.index('clav.R'), nm_.index('uarm.R')
        for q, n_ in enumerate(nm_):
            if n_ not in ('clav.R', 'uarm.R', 'farm.R'): W[:, ca] += W[:, q] * .5; W[:, ua] += W[:, q] * .5; W[:, q] = 0
        set_weights(o, nm_, W, smooth=2); paint(o, M['skin'], color=C['skin']); return o
    lo = make('upperarm', 26, 13, .6); h = make('upperarm', 72, 56, 0); lo['texel'] = 1.5; return pair(lo, h)
def right(x):
    M = x.M; P = []; add = P.append; U, FA, H = 'uarm.R', 'farm.R', 'hand.R'; u, f = x.limb[U], x.limb[FA]; c, n = x.ARMHOLE; c, n = V((-c.x, c.y, c.z)), V((-n.x, n.y, n.z)); wr = x.at('wrist', -1); ax = (x.at('hand', -1) - wr).normalized()
    hi = load_body('male', 2); brawn(hi, .010, .007, .010, .006, .004); delete_faces(hi, lambda q, m, k: q.x < -.12 and (q - c).dot(n) > -.010 and q.z > .6 and (q.z > 1.27 or x.armness(q) > .36) and (q - wr).dot(ax) < -.003); trim(hi, c + n * .001, n, .17); hi.name = 'arm'; copy_weights(x.body, hi, 1); nm_, W_ = weights_of(hi); nm_ = list(nm_); cl_ = 'clav.R'; cl_ in nm_ or (nm_.append(cl_), W_ := np.c_[W_, np.zeros(len(W_))]); a_ = W_[:, nm_.index(U)]; k_ = a_ * .55 * smoothstep(.120, .005, (co(hi) - np.array(u.a)) @ np.array(u.d)); W_[:, nm_.index(U)] -= k_; W_[:, nm_.index(cl_)] += k_; set_weights(hi, nm_, W_)
    add(upper(u, hi, lambda q, h: copy_weights(hi, q, h), M)); delete_faces(hi, lambda q, m, k: (q - u.a).dot(u.d) > .128); paint(hi, M['skin'], color=C['skin']); hi['tris'] = 760; hi['texel'] = 1.5; add(hi)
    lo = key([(-180, .144), (-90, .138), (0, .132), (72, .136), (116, .142)])
    for a0, a1, of, cl, t, nm in ((-.014, .018, [.0140, .0165, .0140], 'strap', .021, 'band'), (-.005, .009, [.0196, .0202, .0196], '#4A3670', .004, 'band2')): add(band(u, lambda q: lo(q) + a0, lambda q: lo(q) + a1, of, M['leather'], U, cl, t, nm, 230, 40, 4))
    bracer(x, 'R', P); I1 = [(-85, .234), (-97, .188), (-131, .182), (-176, .222)]; add(plate(f, I1, M['paint'], FA, '#3A3A8A', .0025, .0150, .001, edge=.1, name='inlay2')); add(rod(f, [I1[0], I1[1], I1[2], I1[3]], M['glow'], FA, .0010, '#9C8CF0', .0180, 5, name='crack')); add(rod(f, [(-78, .216), (-91, .193), (-93, .152), (-82, .160), (-64, .201)], M['glow'], FA, .0009, 'strip', .0170, 5, name='crack'))
    # glove: palm and the first finger segments in black, tips bare
    F = [[V((-q[0], q[1], q[2])) for q in fg] for fg in x.F]; g = load_body('male', 1); brawn(g, .010, .007, .010, .006, .004); keep = lambda q: q.x < -.28 and (q - wr).dot(ax) > -.034 and q.z < wr.z + .08; delete_faces(g, lambda q, m, k: keep(q)); g.name = 'fingers'
    # F[i] runs from the finger tip (0) to the knuckle (3). The glove ends on the first segment, just before its far joint (the thumb: on the second); all beyond is bare
    cuts = [(F[i][2].lerp(F[i][3], .12), (F[i][2] - F[i][3]).normalized(), f'f{i}0.R') if i else (F[0][2].lerp(F[0][1], .34), (F[0][1] - F[0][2]).normalized(), 'f01.R') for i in range(5)]
    def seg(q, a, b): d = b - a; return (q - a - d * max(0, min(1, (q - a).dot(d) / d.length_squared))).length
    def past(q): i = min(range(5), key=lambda i: min(seg(q, F[i][j], F[i][j + 1]) for j in range(3))); return (q - cuts[i][0]).dot(cuts[i][1])
    gl = dup(g, 'glove'); delete_faces(g, lambda q, m, k: past(q) > -.009); delete_faces(gl, lambda q, m, k: past(q) < .006); [trim(gl, c_, -d_, .021) for c_, d_, _ in cuts]; weld(gl, .0006); copy_weights(x.body, g, 0); copy_weights(x.body, gl, 1); displace(gl, lambda p, n: .0030 + .0040 * float(smoothstep(.034, .0, (p - wr).dot(ax)))); bg = bvh_of(gl)
    for i, (c_, d_, b_) in enumerate(cuts):                                     # a rolled hem round every finger: one clean line where leather ends and skin begins
        e_ = d_.cross(V((0, 0, 1))).normalized(); h_ = e_.cross(d_).normalized(); c0 = c_ - d_ * .0022; N = 12; ds = [e_ * math.cos(2 * math.pi * q / N) + h_ * math.sin(2 * math.pi * q / N) for q in range(N)]
        r = np.array([(lambda h: h[3] if h[0] is not None and h[3] < .019 else np.nan)(bg.ray_cast(c0, d, .03)) for d in ds]); r = np.where(np.isnan(r), np.nanmedian(r) if (~np.isnan(r)).any() else .0125, r); r = gaussian_filter(r, 1.1, mode='wrap'); pt = [c0 + d * (q + .0004) for d, q in zip(ds, r)]
        o = tube('hem', pt + pt[:1], .0026, 5, False, flat=(1.3, .9), up=tuple(d_)); weld(o, .0004); outward(o); paint(o, M['leather'], color=hexc('#2A2C34')); o['tris'] = 99999; o['nocull'] = 1; add(rigid(o, b_))
    solidify(gl, .002, -1); paint(g, M['skin'], color=C['skin']); paint(gl, M['leather'], color=C['strap']); g['tris'] = 1900; gl['tris'] = 1900; g['texel'] = gl['texel'] = 1.5; P += [g, gl]
    kn = [F[i][3] for i in range(1, 5)]; pn = (kn[0] - kn[3]).cross(ax).normalized(); pn = pn if pn.x < 0 else -pn; bg = bvh_of(gl)
    for k in kn: h_ = bg.ray_cast(k + pn * .06, -pn, .1); q = h_[0] if h_[0] is not None else k + pn * .012; o = sphere('stud', .0098, q, 12, 8, (1, 1, 1)); paint(o, M['steel'], color=C['silver']); o['tris'] = 110; add(rigid(o, H))
    return P
