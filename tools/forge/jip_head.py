"""Jipity's head: an invented face on the female CC0 sculpt (no real person), black and silver hair swept over her right side, cornrows with strips of light and hanging braids on her left,
android seams and an open jaw panel. Lengths are those of the sculpt; the head is not scaled."""
from gpt import *
from hair import Cards, strand_paint, unit, vnoise
S = 1.
# ---------------------------------------------------------------- the face
EC = np.array((.0330, -.1196, 1.5345)); EB = 1.21; ER = .01620                       # centre of the eye ball, how much larger the eyes are than the sculpt's, radius of the finished ball
# every row pushes a soft ball of the sculpt, both sides alike: centre, reach, push, in mm (x outward)
FACE = [((0, -140, 1434), (34, 26, 13), (0, 0, 3.0)), ((0, -155, 1466), (26, 16, 10), (0, 0, 1.4)), ((56, -100, 1513), (14, 18, 9), (2.8, -2.6, 1.0)), ((48, -99, 1480), (17, 25, 14), (-2.9, 1.3, 0)), ((62, -60, 1452), (16, 28, 16), (-4.2, 0, 0)), ((40, -96, 1438), (14, 22, 10), (-4.0, 0, .8)),   # cheekbone, hollow cheek, jaw corner, jaw line
    ((10, -142, 1434), (11, 14, 10), (-2.4, -2.2, -1.2)), ((16, -148, 1497), (8, 10, 8), (-4.8, 0, .7)), ((0, -166, 1501), (7, 10, 7), (0, -1.0, 1.4)), ((9, -158, 1498), (6, 8, 7), (-1.4, 0, .3)), ((8, -150, 1520), (6, 12, 16), (-1.5, 0, 0)),             # chin, nose wings, tip, bridge
    ((8, -158, 1472.5), (13, 9, 4.5), (0, 1.9, -1.2)), ((0, -156, 1461), (15, 9, 5), (0, 1.7, 1.4)), ((0, -148, 1449), (14, 10, 4), (0, 1.2, 0)), ((26, -140, 1467), (6, 8, 4.5), (-1.3, .5, 1.1)),                 # lips, the crease under them, corners
    ((30, -136, 1552), (18, 12, 6), (0, -.8, -1.0)), ((46, -124, 1541), (9, 12, 6), (0, -.5, .4)), ((32, -134, 1543.5), (17, 9, 4.2), (0, -1.3, -7.6)), ((33, -133, 1527.0), (16, 8, 3.4), (0, -.2, 2.3))]                                                                                                 # brow bone, outer corner of the eye
def warp(P):
    P = np.asarray(P, float).reshape(-1, 3); s = np.where(P[:, 0] > 0, 1., -1.); q = P.copy(); q[:, 0] = np.abs(q[:, 0]); d = q - EC; r = np.linalg.norm(d, axis=1); m = q + d * (EB - 1) * np.exp(-(r / .0230) ** 4)[:, None]
    m[:, 2] += (.0024 * smoothstep(.022, .050, q[:, 0]) - .0008 * smoothstep(.026, .014, q[:, 0])) * np.exp(-(r / .024) ** 4)
    for c, k, p in FACE: m += np.exp(-(((q - np.array(c) / 1e3) / (np.array(k) / 1e3)) ** 2).sum(1))[:, None] * np.array(p) / 1e3
    m[:, 0] = q[:, 0] + (m[:, 0] - q[:, 0]) * np.minimum(1, q[:, 0] / .006); f = smoothstep(-.02, -.07, P[:, 1]) * smoothstep(1.405, 1.43, P[:, 2]); m[:, 0] *= (1 - .035 * f * smoothstep(1.56, 1.52, P[:, 2])) * (1 - .118 * f * smoothstep(1.505, 1.445, P[:, 2])) * (1 - .07 * f * np.exp(-(((P[:, 2] - 1.467) / .012) ** 2)) * smoothstep(.040, .028, q[:, 0])); m[:, 2] += .0035 * f * smoothstep(1.462, 1.432, P[:, 2]); m[:, 0] *= s; L = smoothstep(-.004, .004, P[:, 0]); m[:, 2] += .0007 * L * np.exp(-(((q - np.array((.026, -.142, 1.467))) / .010) ** 2).sum(1)); return m
def base(P): P = np.array(P, float).reshape(-1, 3); P[:, 2] += np.interp(P[:, 2], (1.43, 1.467, 1.50, 1.535), (.033, .0355, .040, .0403)); return P      # to the measures the unwrap was written in
def fog(p, k, o=3, seed=0): return sum(vnoise(p * k * 2 ** i, seed + i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o)) - .5
def soft(p, c, r): return np.exp(-(((p - np.array(c)) / np.array(r)) ** 2).sum(1))
def drawn(p, px, hairs, w):
    """Single hairs on the skin: hairs = [points], w half width. Returns cover 0..1 and how far along its hair each texel lies."""
    Q, T = [], []
    for h in hairs: h = np.asarray(h); n = max(2, int(np.linalg.norm(np.diff(h, axis=0), axis=1).sum() / .0002)); t = np.linspace(0, 1, n); s = np.linspace(0, 1, len(h)); Q.append(np.stack([np.interp(t, s, h[:, i]) for i in range(3)], 1)); T.append(t)
    Q, T = np.concatenate(Q), np.concatenate(T); a = np.zeros(len(p)); t = np.zeros(len(p)); lo, hi = Q.min(0) - .002, Q.max(0) + .002; i = np.flatnonzero(((p > lo) & (p < hi)).all(1))
    if len(i): d, j = cKDTree(Q).query(p[i], distance_upper_bound=.0025); ok = np.isfinite(d); i, d, j = i[ok], d[ok], j[ok]; ww = w * np.interp(T[j], [0, .15, .6, 1], [.7, 1, .9, .25]); e = np.maximum(px[i] * .55, 1e-5); a[i] = np.clip((ww + e - d) / (2 * e), 0, 1) * np.minimum(1, ww / e + .25); t[i] = T[j]
    return a, t
def lap(u, n=.0008):
    """Says how much of an unwrap lies on top of itself: two places that share a texel get each other's paint."""
    k = np.random.default_rng(1); own = {}; bad = tot = 0
    for i, (a, b, c) in enumerate(u):
        A = abs(((b - a) * np.conj(c - a)).imag) / 2
        for r, s in k.random((max(1, int(A / n / n * 2)), 2)):
            if r + s > 1: r, s = 1 - r, 1 - s
            z = a + (b - a) * r + (c - a) * s; q = (int(z.real // n), int(z.imag // n)); j = own.setdefault(q, i); tot += 1; bad += j != i and not len({*u[j].round(7)} & {*u[i].round(7)})
    print('lying on itself: %.1f %%' % (100 * bad / max(1, tot)))
def flat_uv(o):
    """Unwraps the head in six pieces: face, lower lip with chin (or the two lips would be flattened over each other), two ears, throat, and nape with the back of the head, cut where nobody looks. Each starts as a wrap round a cylinder and is then evened out until every triangle is close to its real size."""
    me = o.data; P = co(o); B = base(P); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); t = t.reshape(-1, 3); c = B[t].mean(1); ax = np.abs(c[:, 0])
    ch = np.where((ax > .0762) & (c[:, 2] > 1.524) & (c[:, 2] < 1.588) & (c[:, 1] > -.056) & (c[:, 1] < 0), np.where(c[:, 0] > 0, 1, 2), np.where(c[:, 2] < 1.452 + .8 * np.maximum(0, c[:, 1] + .098), 3, 0)); far = (ch == 0) & (c[:, 1] > -.018) & (ax > .05); ch[far] = 3; ch[(ch == 3) & (c[:, 1] < -.030)] = 4; ch[(ch == 0) & (c[:, 2] < 1.5022) & (ax < .0285) & (c[:, 1] < -.09)] = 5
    Q = B[t]; a = np.arctan2(Q[..., 0], -(Q[..., 1] + .045)); m = np.arctan2(c[:, 0], -(c[:, 1] + .045))[:, None]; a = m + (a - m + np.pi) % (2 * np.pi) - np.pi; u = a * .080 + 1j * Q[..., 2]; e = (ch == 1) | (ch == 2); u[e] = (Q[..., 1] * np.where(c[:, 0] > 0, 1, -1)[:, None] + 1j * Q[..., 2])[e]
    a = np.arctan2(Q[..., 0], Q[..., 1] + .045); w = ch == 3; u[w] = (-a * .080 + 1j * Q[..., 2])[w]                        # the nape is unrolled from behind, in one piece
    key = np.stack([t.ravel(), np.repeat(ch, 3)], 1); ids = np.unique(key, axis=0, return_inverse=True)[1].reshape(-1, 3)
    X = np.zeros((len(t), 3), complex); e1, e2 = P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]; l = np.maximum(np.linalg.norm(e1, axis=1), 1e-9); X[:, 1] = l; X[:, 2] = (e1 * e2).sum(1) / l + 1j * np.linalg.norm(np.cross(e1, e2), axis=1) / l
    F = bake._Flat(X, ids); z = np.zeros(F.n, complex); z[F.C.ravel()] = u.ravel() * S; z = F.run(z, 250); hi, lo = F.stretch(z); u = z[F.C]
    for k in range(6): w = ch == k; u[w] = u[w] - u[w].real.mean() + k
    print('face unwrap: stretch %.2f typical, %.2f for 95 %%, folded over %d of %d' % (np.median(hi), np.percentile(np.maximum(hi, 1 / np.maximum(np.abs(lo), .01)), 95), (lo < 0).sum(), len(t))); lap(u); a = np.empty(u.size * 2); a[::2], a[1::2] = u.real.ravel(), u.imag.ravel(); [me.uv_layers.remove(q) for q in list(me.uv_layers)]; y = me.uv_layers.new(name='UV'); y.data.foreach_set('uv', a)
def paint_keep(o, mat): o.data.materials.clear(); o.data.materials.append(mat); return o
def solid2(o):
    """Shows an open sheet from both sides: the game draws front faces only."""
    b = bmesh.new(); b.from_mesh(o.data); g = bmesh.ops.duplicate(b, geom=b.faces[:] + b.edges[:] + b.verts[:])['geom']; f = [x for x in g if isinstance(x, bmesh.types.BMFace)]; bmesh.ops.reverse_faces(b, faces=f); b.to_mesh(o.data); b.free(); o.data.update(); return o
# ---------------------------------------------------------------- the scalp: u = degrees round the skull (0 front, 90 her left), v = degrees up
SC = np.array((0, -.045, 1.555)); EDGE = np.array([(-180, -42), (-90, -24), (-60, 4), (-30, 27), (0, 31), (12, 30), (25, 26), (38, 20), (50, 13), (60, 4), (67, -6), (73, -19), (80, -19), (86, -12), (100, -12), (112, -20), (125, -34), (180, -42)], float)
class Scalp(On):
    def __init__(s, b): s.b = b; s.k = (.085 * D2R, .095 * D2R); s.e = .003
    def out(s, u, v): u, v = u * D2R, v * D2R; return V((math.sin(u) * math.cos(v), -math.cos(u) * math.cos(v), math.sin(v)))
    def p(s, u, v): d = s.out(u, v); h = s.b.ray_cast(V(SC) + d * .4, -d, .5); return h[0] if h[0] is not None else V(SC) + d * .09
def polar(P): d = unit(np.asarray(P, float) - SC); return np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1)))
def over_edge(P): a, e = polar(P); return e - np.interp(a, EDGE[:, 0], EDGE[:, 1]) - 2.5 * (vnoise(np.stack([a * .22, a * 0, a * 0], 1), 3) - .5)
# ---------------------------------------------------------------- hair on her right: guide lines from the parting to the tips, front to back, then round the nape
GUIDE = np.array([[(.021, -.126, 1.600), (-.002, -.156, 1.611), (-.034, -.162, 1.581), (-.062, -.154, 1.525), (-.077, -.141, 1.460), (-.071, -.134, 1.382)],
    [(.025, -.106, 1.622), (-.014, -.128, 1.643), (-.066, -.137, 1.611), (-.094, -.123, 1.540), (-.102, -.113, 1.466), (-.093, -.112, 1.400)],
    [(.026, -.060, 1.637), (-.016, -.064, 1.659), (-.074, -.062, 1.627), (-.106, -.054, 1.550), (-.112, -.051, 1.474), (-.101, -.058, 1.414)],
    [(.022, -.005, 1.635), (-.014, .004, 1.657), (-.066, .014, 1.618), (-.092, .018, 1.545), (-.091, .016, 1.478), (-.079, .010, 1.426)],
    [(.018, .026, 1.614), (-.004, .042, 1.626), (-.034, .060, 1.590), (-.050, .066, 1.530), (-.050, .057, 1.474), (-.042, .050, 1.430)],
    [(.024, .028, 1.604), (.030, .048, 1.604), (.038, .062, 1.574), (.043, .063, 1.525), (.042, .054, 1.475), (.037, .049, 1.438)]])
def _cr(G, t): n = len(G); t = min(max(t, 0), n - 1 - 1e-9); i = int(t); f = t - i; g = lambda k: G[min(max(k, 0), n - 1)] if 0 <= k < n else (2 * G[0] - G[1] if k < 0 else 2 * G[-1] - G[-2]); a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)
def strand(t, v, lift=0.):
    """A point of the hair's outer form: t 0..1 from the front lock to the nape, v 0 parting .. 1 tip. v > 1 runs on."""
    c = np.array([_cr(GUIDE[:, k], t * 5) for k in range(6)]); w = min(v, 1) * 5; p = _cr(c, w)
    if v > 1: p = p + (c[5] - c[4]) * (v - 1) * 5 * .8
    if lift: a = (_cr(np.array([_cr(GUIDE[:, k], min(t + .02, 1) * 5) for k in range(6)]), w) - _cr(np.array([_cr(GUIDE[:, k], max(t - .02, 0) * 5) for k in range(6)]), w)); b = _cr(c, min(w + .1, 5)) - _cr(c, max(w - .1, 0)); n = np.cross(a, b); n = n / max(np.linalg.norm(n), 1e-9); o = p - np.array((0, -.04, 1.54)); n = n if n @ o > 0 else -n; p = p + n * lift
    return p
def hang(t, v):
    """Weights of a hair point: the lengths below the ear swing on three short chains."""
    f = float(smoothstep(.50, .95, v)) * .9; f2 = float(smoothstep(.78, 1.05, v)); i, k = (0, t / .45) if t < .45 else (1, min((t - .45) / .45, 1)); w = {'head': 1 - f}
    for n, m in (('ABC'[i], 1 - k), ('ABC'[min(i + 1, 2)], k)): w[f'hair{n}0'] = w.get(f'hair{n}0', 0) + f * m * (1 - f2); w[f'hair{n}1'] = w.get(f'hair{n}1', 0) + f * m * f2
    return w
BRAIDS = (('braidA', [(.050, -.024, 1.626), (.086, -.004, 1.585), (.097, .004, 1.520), (.100, .004, 1.450), (.108, .000, 1.392)]), ('braidB', [(.064, -.024, 1.607), (.088, -.002, 1.570), (.094, .012, 1.510), (.095, .016, 1.440), (.100, .016, 1.384)]),
    ('braidC', [(.031, -.030, 1.643), (.067, .010, 1.625), (.081, .034, 1.560), (.082, .042, 1.480), (.085, .040, 1.400)]), ('braidD', [(.072, -.026, 1.586), (.089, -.010, 1.550), (.090, -.004, 1.500), (.089, -.005, 1.455), (.091, -.009, 1.405)]))
def chains(x):
    out = [dict(name=n, parent='head', pts=[V(p) for p in l]) for n, l in BRAIDS]; out += [dict(name='hair' + n, parent='head', pts=[V(strand(t, v)) for v in (.50, .78, 1.03)]) for n, t in (('A', .02), ('B', .42), ('C', .85))]
    return out + eye_bones({f'{n}{s}': (k * EC[0], EC[1], EC[2] + dz) for n, dz in (('lid', 0), ('brow', .020)) for s, k in (('L', 1), ('R', -1))})
HAIRC = [hexc('#0C0D0F'), hexc('#4E5758'), hexc('#8FA39D')]
def silver(p, v):
    """How silver a hair is, 0 root .. 1: along its length, later behind the head, never on the combed-back side."""
    return smoothstep(.22, .90, v) ** 1.2 * (.10 + .90 * np.maximum(smoothstep(.03, -.075, p[:, 1]), .8 * smoothstep(-.030, -.085, p[:, 0]) * smoothstep(.055, .0, p[:, 1]))) * smoothstep(.030, .012, p[:, 0])
def hair_paint(p, c, r, px):
    """Black at the parting, bright silver at the tips, in one even run; a few locks stay dark."""
    v, sd = c[:, 1], c[:, 2]; W1 = np.ones(3); a, r2, h = strand_paint(c.copy(), W1, W1, W1); a = a / np.maximum(a.mean(), .2); k = np.clip(.52 + .48 * a, .62, 1.22); g = silver(p, v) * (1 - .72 * smoothstep(.17, .10, sd)); g = g[:, None]
    lo, hi = np.array(hexc('#0C0E10')), np.array(hexc('#C9D2D6')) * 1.08; return np.clip((lo * (1 - g) + hi * g) * k, 0, .95), np.clip(r2 - .12, .3, .8), h
def under_paint(p, c, r, px): v = c[:, 1]; n = vnoise(p * np.array((60, 900, 45)), 5) * .6 + vnoise(p * np.array((60, 2200, 60)), 7) * .4; g = (.55 * silver(p, v) * (1 - .8 * smoothstep(.60, .84, v)))[:, None]; return (np.array(hexc('#121416')) * (1 - g) + np.array(hexc('#AEBAB5')) * g) * (.65 + .7 * n)[:, None], .50 - .1 * n, n * 1.5e-4
def lambda_crown(p, c, r, px): n = vnoise(p * np.array((60, 1000, 60)), 5) * .6 + vnoise(p * np.array((60, 2400, 60)), 7) * .4; return c * (.5 + 1.1 * n)[:, None], .48 - .1 * n, n * 2e-4
def braid_paint(p, c, r, px): n = vnoise(p * np.array((1100, 1100, 300)), 3); return c * (.62 + .75 * n)[:, None], .58 - .12 * n, n * 1.5e-4
# ---------------------------------------------------------------- skin
class Skin_:
    """The whole skin of head and neck, painted per texel. Picklable, so the quick viewer can use it."""
    def __init__(s, brows, lids): s.brows, s.lids = brows, lids
    def __call__(s, p, c, r, px):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0]); k = 1 + .5 * fog(p, 40, 3, 1); mul = np.ones_like(c); h = np.zeros(len(p)); x, y, z = q[:, 0] * 1e3, p[:, 1], p[:, 2]; face = smoothstep(-.03, -.08, y) * smoothstep(1.405, 1.43, z); left = p[:, 0] > 0; flat = np.zeros((len(p), 4))
        def zone(col, a): nonlocal mul; a = np.clip(a, 0, 1)[:, None]; mul = mul * (1 - a + a * np.array(col))
        def over(col, a): nonlocal flat; a = np.clip(a, 0, 1)[:, None]; C_ = np.array(hexc(col) if isinstance(col, str) else col); flat[:, :3] = flat[:, :3] * (1 - a) + C_ * a; flat[:, 3:] = flat[:, 3:] * (1 - a) + a
        nose = soft(q, (0, -.167, 1.501), (.012, .016, .010)); cheek = soft(q, (.046, -.124, 1.503), (.021, .03, .016)); ear = smoothstep(.0725, .077, q[:, 0]) * smoothstep(1.478, 1.484, z) * smoothstep(1.540, 1.532, z)
        zone((1.08, .78, .74), .42 * cheek * k); zone((1.08, .80, .76), .34 * nose * k); zone((1.06, .74, .68), .55 * ear * k); zone((.55, .36, .32), .55 * ear * smoothstep(.083, .0765, q[:, 0]) * smoothstep(-.030, -.036, y)); zone((.94, .88, .88), .45 * smoothstep(1.445, 1.425, z))
        # a sculpted face: soft shade under the cheekbone, beside the nose, under the lip; smoky lids
        zone((.84, .70, .66), .20 * soft(q, (.052, -.10, 1.484), (.016, .03, .011))); zone((.84, .72, .70), .32 * soft(q, (.013, -.145, 1.520), (.006, .02, .018))); zone((.80, .66, .64), .35 * soft(q, (0, -.147, 1.4505), (.014, .012, .0035)))
        zone((.26, .18, .19), .90 * soft(q, (.037, -.133, 1.5455), (.019, .02, .0066)) * (.6 + .4 * smoothstep(.020, .040, q[:, 0]))); zone((.40, .29, .30), .75 * soft(q, (.051, -.122, 1.541), (.010, .02, .0075))); zone((.52, .38, .38), .55 * soft(q, (.036, -.134, 1.5255), (.015, .02, .0035)))
        # lips
        n = .5 * fog(p, 350, 2, 4) + .5 * fog(p, 120, 2, 9); zc = z - .0006 * left * smoothstep(.015, .03, q[:, 0]) - .0006 * smoothstep(.015, .024, q[:, 0]); top = np.interp(x, [0, 1.8, 5.8, 12.3, 18.5, 22.3, 23.7], [1475.4, 1475.7, 1477.0, 1474.8, 1471., 1468.3, 1467.6]) / 1e3; bot = np.interp(x, [0, 7, 12.3, 17.5, 22.3, 23.7], [1456.6, 1457.1, 1459.0, 1462.4, 1466.2, 1467.1]) / 1e3; e = .0005 + n * .0005
        lip = smoothstep(-e, e + .0005, top - zc) * smoothstep(-e, e + .0005, zc - bot) * smoothstep(-.126, -.134, y) * (x < 24.2); low = zc < 1.4668; zone((.70, .31, .32), .84 * lip); zone((1.13, 1.12, 1.12), lip * low); seam = np.exp(-((zc - 1.4668) / .0010) ** 2) * smoothstep(-.126, -.134, y) * smoothstep(.0255, .0225, q[:, 0]); zone((.34, .18, .18), .85 * seam)
        nos = smoothstep(.0085, .002, np.linalg.norm((q - np.array((.0078, -.152, 1.4945))) * np.array((1, .6, 1.5)), axis=1)); zone((.42, .26, .25), .9 * nos)
        # liner: a dark line on the upper lid that ends in a wing, a thin one below
        rim = np.zeros(len(p))
        for P_, w_, a_ in s.lids: d, j = cKDTree(P_).query(p, distance_upper_bound=.012); ok = np.isfinite(d); w = np.zeros(len(p)); w[ok] = w_[j[ok]]; a = np.where(ok & (w > 0), np.clip((w + .00035 - np.where(ok, d, 1)) / .0006 + .5, 0, 1), 0) * a_; over('#060506', a); rim = np.maximum(rim, a)
        # brows
        ba = np.zeros(len(p)); bt = ba.copy()
        for lines, mid in s.brows: dd, j = cKDTree(mid[:, :3]).query(p, distance_upper_bound=.010); ok = np.isfinite(dd); g = np.zeros(len(p)); g[ok] = smoothstep(1.12, .62, dd[ok] / mid[j[ok], 3]) * mid[j[ok], 4]; zone((.09, .07, .07), .96 * g * (.75 + .4 * vnoise(p * np.array((500, 500, 1400)), 77))); a, t = drawn(p, px, lines, .00024); ba = np.maximum(ba, a); bt = np.maximum(bt, t * a)
        # pores, moles of tone
        mo = fog(p, 210, 3, 65); zone((.94, .84, .81), np.clip(.05 + .7 * mo, 0, .35) * (1 - lip)); cr = np.abs(np.sin(x * 2.4 + 2.2 * fog(p, 260, 2, 71) + (zc - 1.4668) * 1e3 * .12 * x * .2)) ** .5; h -= 7e-5 * (1 - cr) * lip; zone((.84, .78, .78), .4 * (1 - cr) * lip); h += 5e-5 * fog(p, 420, 2, 63) * (1 - lip)
        # the synthetic side of her: pale shell before the ear, and at her left jaw an open edge in emerald enamel and bone white
        side = left * smoothstep(.040, .052, p[:, 0]); pale = side * smoothstep(-.086, -.074, y) * smoothstep(-.050, -.056, y) * smoothstep(1.462, 1.474, z) * smoothstep(1.548, 1.530, z) * (1 - ear) * (1 - smoothstep(.0655, .0685, p[:, 0]) * smoothstep(-.079, -.074, y) * smoothstep(1.462, 1.468, z)); over('#B9BDB4', .62 * pale)
        ln = np.interp(y, (-.134, -.126, -.116, -.103, -.090, -.080, -.073, -.066, -.060), (1.424, 1.441, 1.4515, 1.4570, 1.4670, 1.4780, 1.4870, 1.5010, 1.5110)) + .0035 * (np.floor(y * 95) % 2) * smoothstep(-.120, -.112, y); dn = ln - z; on = left * smoothstep(.016, .020, p[:, 0]) * smoothstep(-.050, -.056, y) * smoothstep(-.1335, -.130, y) * (1 - smoothstep(.0655, .0685, p[:, 0]) * smoothstep(-.079, -.074, y) * smoothstep(1.462, 1.468, z))
        wd = np.interp(y, (-.13, -.10, -.085, -.07), (.0050, .0115, .0105, .0055)); green = on * smoothstep(0, .0006, dn) * smoothstep(wd + .0006, wd, dn); bone = on * smoothstep(wd, wd + .0006, dn); over('#CDD2C8', bone); over('#1E9565', green); line = on * np.maximum(np.exp(-(dn / .0007) ** 2), np.exp(-((dn - wd) / .0007) ** 2)); over('#0A0F0D', .95 * line); h -= 4e-4 * line; metal = np.maximum(green, bone)
        # clipped and combed hair on the scalp, drawn as streaks that run back
        a, e_ = polar(p); o = over_edge(p); den = smoothstep(-3., 3., o); tt = np.stack([a * .05, (e_ + a * .18) * 1.5, a * 0], 1); sk = vnoise(tt * np.array((1, 1.9, 1)), 51) * .6 + vnoise(tt * np.array((2.2, 4.2, 1)), 53) * .4; den = den * (1 - ear); cov = np.clip(den * 1.7 - .55 * sk, 0, 1) * smoothstep(0, .12, den); cov = np.clip(cov * 1.6, 0, .97)
        tint = smoothstep(4, -14, e_) * smoothstep(60, 72, a) * smoothstep(100, 86, a); hc = np.array(hexc('#0D0E10')) * (.5 + 1.5 * sk)[:, None]; hc = hc * (1 - .6 * tint[:, None]) + np.array(hexc('#1E6E5C')) * .6 * tint[:, None]; h += 1.6e-4 * cov * sk + 1.2e-4 * ba
        c = c * mul; c = c * (1 - flat[:, 3:]) + flat[:, :3]; c = c * (1 - .92 * ba[:, None]) + np.array(hexc('#1B1413')) * (.75 + .5 * bt)[:, None] * .92 * ba[:, None]; c = c * (1 - cov[:, None]) + hc * cov[:, None]
        r = .50 - .06 * nose - .20 * lip - .08 * soft(q, (.036, -.133, 1.545), (.017, .02, .007)) + .14 * fog(p, 130, 3, 91); r = np.where(metal > .5, .28, r); r = r * (1 - cov) + .52 * cov; return c, r, h
def eye_paint(p, c, r, px):
    """For the quick pictures; the game draws its own living eye."""
    s = np.where(p[:, 0] > 0, 1., -1.); o = unit(p - EC * np.stack([s, s * 0 + 1, s * 0 + 1], 1)); x, y = o[:, 0], o[:, 2] + .03; rr = np.hypot(x, y); I = .50; a = px / ER; iris = smoothstep(I + .02 + a, I - .02 - a, rr) * (o[:, 1] < 0); rho = rr / I; th = np.arctan2(y, x); fib = .7 + .3 * np.sin(th * 23 + 2.5 * np.sin(th * 5)); ir = (np.array(hexc('#7DF0B4')) * (1 - smoothstep(.34, .75, rho))[:, None] + np.array(hexc('#18A062')) * smoothstep(.34, .75, rho)[:, None]) * fib[:, None]; ir = ir * (1 - .9 * smoothstep(.80, 1., rho))[:, None] * smoothstep(.30, .36, rho)[:, None]
    hl = smoothstep(.12, .09, np.hypot(x + .12, y - .16)); el = np.degrees(np.arcsin(np.clip(o[:, 2], -1, 1))); c = (np.array(hexc('#D5D2CE')) * (1 - iris[:, None]) + ir * iris[:, None]) * (.45 + .55 * smoothstep(20, 2, el))[:, None]; return c * (1 - hl[:, None]) + hl[:, None], .1 + 0 * r, 0 * r
def eye_parts(x, HB):
    """Balls, lashes, the wet line, and where the lids end."""
    M = x.M; parts = []; lids = []
    for s in (1, -1):
        L = 'LR'[s < 0]; c = EC * np.array((s, 1, 1)); Q = V((0, -1, -.03)).normalized().to_track_quat('Z', 'Y').to_matrix(); ring = [1e-3, 8, 16, 24, 30, 42, 60, 90]; bulge = lambda a: 1 + .050 * float(smoothstep(30, 8, a))
        o = from_data('eye', [V(c) + Q @ V((math.sin(a * D2R) * math.cos(t), math.sin(a * D2R) * math.sin(t), math.cos(a * D2R))) * (ER * bulge(a)) for a in ring for t in np.linspace(0, 2 * math.pi, 21)[:-1]], [(j * 20 + i, j * 20 + (i + 1) % 20, (j + 1) * 20 + (i + 1) % 20, (j + 1) * 20 + i) for j in range(len(ring) - 1) for i in range(20)]); weld(o, .00005)
        if (normals(o) * (co(o) - c)).sum() < 0: o.data.flip_normals()
        rigid(o, 'head'); paint(o, M['ball']); o['texel'] = 8; o['tight'] = o['nocull'] = 1; o['tris'] = len(o.data.polygons) * 2; parts.append(o); up, dn = [], []
        pt = lambda az, el, r: V(c) + V((math.sin(az * D2R) * math.cos(el * D2R) * s, -math.cos(az * D2R) * math.cos(el * D2R), math.sin(el * D2R))) * r
        for az in np.linspace(-62, 66, 27):
            hits = lambda el: HB.ray_cast(pt(az, el, ER + .0001), (pt(az, el, 1) - V(c)).normalized(), .010)[0] is not None; e0 = -2; eu = next((e for e in np.arange(e0, 45, .5) if hits(e)), None); ed = next((e for e in np.arange(e0, -45, -.5) if hits(e)), None)
            if eu is not None and eu > e0: up.append((az, eu))
            if ed is not None and ed < e0: dn.append((az, ed))
        print('lids', L, [(round(a), round(float(e))) for a, e in up[::5]], [(round(a), round(float(e))) for a, e in dn[::5]]); sm = lambda a: np.convolve(np.pad(a, 2, 'edge'), np.ones(5) / 5, 'valid'); ua, ue = np.array(up).T; ue = sm(ue); da, de = np.array(dn).T; de = sm(de); fc = lambda q: np.array(HB.find_nearest(q)[0])
        A = np.linspace(ua[0], ua[-1], 60); U_ = [fc(pt(a, np.interp(a, ua, ue) + 2, ER + .0012)) for a in A]; t = np.linspace(0, 1, 60); wg = [fc(V(U_[-1]) + (V((s * .0105, .006, .0050)) * q)) for q in np.linspace(.05, 1, 24)]; lids.append((np.array(U_ + wg), np.concatenate([(.0009 + .0021 * smoothstep(0, .9, t)), np.linspace(.0029, .0004, 24)]), 1.))
        A = np.linspace(da[0], da[-1], 50); D_ = [fc(pt(a, np.interp(a, da, de) - 3, ER + .0010)) for a in A]; lids.append((np.array(D_), .0005 + .0011 * smoothstep(.1, 1, np.linspace(0, 1, 50)), .85))
        rr = random.Random(5 + s); vs, fs = [], []; rl = ER + .0014; A = np.linspace(ua[0], ua[-1], 15)
        for a, b in zip(A[:-1], A[1:]): ea, eb = np.interp(a, ua, ue), np.interp(b, ua, ue); k = len(vs); vs += [pt(a, ea - .8, rl - .0008), pt(b, eb - .8, rl - .0008), pt(b, eb + 2.6, rl + .0012), pt(a, ea + 2.6, rl + .0012)]; fs.append((k, k + 1, k + 2, k + 3))
        n = 24
        for i in range(n): t = (i + .5) / n; az = ua[0] + 6 + (ua[-1] - ua[0] - 6) * t; el = float(np.interp(az, ua, ue)); ln = (.0030 + .0040 * t ** .7 + .0020 * t) * rr.uniform(.85, 1.1); tip = az + 4 + 20 * (t - .25) + rr.uniform(-3, 3); w = 1.5; k = len(vs); mz = (az + tip) / 2; vs += [pt(az - w, el + .5, rl), pt(az + w, el + .5, rl), pt(mz + w * .6, el - 3, rl + ln * .62), pt(mz - w * .6, el - 3, rl + ln * .62), pt(tip, el + 8, rl + ln)]; fs += [(k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)]
        lu = from_data('lash', vs, fs); solid2(lu); set_weights(lu, [f'lid{L}0', 'head'], np.tile((.68, .32), (len(lu.data.vertices), 1))); paint(lu, M['lash']); lu['nocull'] = 1; parts.append(lu)
        vs = []; B = np.linspace(da[0], da[-1], 15)
        for a in B: e = float(np.interp(a, da, de)); vs += [pt(a, e + 3.0, ER + .0001), pt(a, e - 1.5, ER + .0009)]
        o = face_out(from_data('tear', vs, [(i * 2, i * 2 + 1, i * 2 + 3, i * 2 + 2) for i in range(14)]))
        if (normals(o) * (co(o) - c)).sum() < 0: o.data.flip_normals()
        rigid(o, 'head'); paint(o, M['eye'], color=hexc('#B98578')); parts.append(o); o = sphere('tear', .0028, pt(-62, -6, ER - .0004), 8, 6, (1, .8, .75)); rigid(o, 'head'); paint(o, M['eye'], color=hexc('#A9655C')); parts.append(o)
    return parts, lids
def brow_lines(HB):
    rb = random.Random(23); out = []; fc = lambda x, z: np.array(front(HB, x, z)[0]); X = [10.5, 18, 28, 38, 47, 57]; Z = [1544.0, 1547.6, 1552.6, 1557.6, 1558.8, 1553.0]; hw = [2.9, 3.7, 3.5, 2.9, 2.0, .5]; T = np.linspace(0, 1, 6); at = lambda t, a=0.: (np.interp(t, T, X) / 1e3, np.interp(t, T, Z) / 1e3 + a * np.interp(t, T, hw) / 1e3)
    for s in (1, -1):
        mid = np.array([(*fc(s * at(t)[0], at(t)[1]), np.interp(t, T, hw) / 1e3 * 1.15, smoothstep(-.02, .08, t) * smoothstep(1.02, .85, t)) for t in np.linspace(0, 1, 60)]); hairs = []
        for i in range(330):
            t = rb.random() ** .92 * .97; a = rb.uniform(-1, .8); x0, z0 = at(t, a); x1, z1 = at(min(t + .05, 1), a); dr = np.array((x1 - x0, z1 - z0)); dr /= max(np.linalg.norm(dr), 1e-9); u = (np.interp(t, [0, .1, .3, 1], [60, 38, 18, 2]) - 14 * a * (t > .15) + rb.uniform(-7, 7)) * D2R; d = np.array((dr[0] * math.cos(u) - dr[1] * math.sin(u), dr[1] * math.cos(u) + dr[0] * math.sin(u))); ln = rb.uniform(.0045, .0075) * np.interp(t, [0, .2, .8, 1], [.75, 1, .9, .5]); hairs.append([fc(s * (x0 + d[0] * ln * v), z0 + d[1] * ln * v) for v in (0, .35, .7, 1)])
        out.append((hairs, mid))
    return out
def skin_part(x, HB_out=None):
    """Full sculpt with the finished face as the twin, a thinned cage as the game mesh."""
    hi, lo = load_body('female', 3), load_body('female', 1)
    for o in (hi, lo): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 1.392 or abs(v.co.x) > .100], context='VERTS'); bm.to_mesh(o.data); bm.free(); set_co(o, warp(co(o))); o.data.update()
    hi.name = 'hi_skin'; hi.hide_render = True; HB = bvh_of(hi); lo.name = 'skin'; P = co(lo); bl = {i for i, c in enumerate(P) if abs(c[0]) > .0735 and 1.477 < c[2] < 1.542 and -.064 < c[1] < -.012}; sk = dup(lo, 'skull'); bm = bmesh.new(); bm.from_mesh(sk.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bl], context='VERTS'); bm.to_mesh(sk.data); bm.free(); skull = bvh_of(sk); bpy.data.objects.remove(sk); bpy.context.view_layer.update()
    views = [V((math.sin(a * D2R) * math.cos(t * D2R), -math.cos(a * D2R) * math.cos(t * D2R), math.sin(t * D2R))) for a in (-70, -35, 0, 35, 70) for t in (-30, 0, 30)]; inside = lambda c, n: sum(HB.ray_cast(V(c + n * .0004), d, .2)[0] is None for d in views if d.dot(V(n)) > -.05) < 1
    bm = bmesh.new(); bm.from_mesh(lo.data); bm.verts.ensure_lookup_table(); kill = []; az, el = polar(P); ov = el - np.interp(az, EDGE[:, 0], EDGE[:, 1])
    for f in bm.faces:
        i = [v.index for v in f.verts]; c, n = P[i].mean(0), np.array(f.normal); e = c - EC * np.array((1 if c[0] > 0 else -1, 1, 1)); r = np.linalg.norm(e)
        if (r < .0215 or r < .034 and e[1] > -.004) and e.dot(n) / r < -.30 and abs(c[0]) < .06 and c[1] < -.085 and 1.505 < c[2] < 1.56: kill.append(f)
        elif c[1] < -.045 and abs(c[0]) < .045 and 1.425 < c[2] < 1.505 and all(inside(p, n) for p in (c, *(P[i] * .8 + c * .2))): kill.append(f)
        elif c[0] < -.004 and ov[i].min() > 14 and c[2] > 1.50: kill.append(f)                                 # under the long hair
    print('head: faces', len(bm.faces), 'hidden', len(kill)); bmesh.ops.delete(bm, geom=kill, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(lo.data); bm.free(); lo.data.shade_smooth()
    g = lo.vertex_groups.new(name='keep'); q = co(lo); q[:, 0] = np.abs(q[:, 0]); ky = np.clip(soft(q, EC + np.array((0, -.010, 0)), (.022, .02, .016)) * 1.6 + soft(q, (0, -.152, 1.467), (.030, .02, .014)) * 1.3 + .9 * soft(q, (.008, -.155, 1.499), (.016, .02, .012)) + .28 + .15 * (q[:, 1] < -.05) + .25 * (q[:, 0] > .074), 0, 1)
    for i, k in enumerate(ky): g.add([i], float(1 - k * .97), 'REPLACE')
    mod(lo, 'TRIANGULATE', quad_method='BEAUTY'); n1 = len(lo.data.polygons); mod(lo, 'DECIMATE', ratio=min(1, 6400 / n1), vertex_group='keep', vertex_group_factor=2.5); print('thinned', n1, '->', len(lo.data.polygons)); lo.vertex_groups.clear()
    copy_weights(x.body, lo, 1); nm, W = weights_of(lo); P = co(lo); zl = np.clip(1.424 + (P[:, 1] + .13) * .42, 1.424, 1.466); hw = smoothstep(zl - .034, zl, P[:, 2])[:, None]; W = W / np.maximum(W.sum(1, keepdims=True), 1e-9) * (1 - hw) + hw * (np.array(nm) == 'head'); add = {}
    for s, L in ((1, 'L'), (-1, 'R')):
        e = P - EC * np.array((s, 1, 1)); r = np.linalg.norm(e, axis=1); el = np.degrees(np.arctan2(e[:, 2], np.hypot(e[:, 0], e[:, 1]))); az = np.degrees(np.arctan2(e[:, 0] * s, -e[:, 1])); rim = 14 - 12 * (az / 62) ** 2
        add['lid%s0' % L] = .68 * smoothstep(32, 17, el - (rim - 14) * .6) * smoothstep(rim - 9, rim - 4, el) * smoothstep(.0213, .0183, r) * smoothstep(74, 56, np.abs(az)) * (e[:, 1] < 0); add['brow%s0' % L] = .36 * np.exp(-((P[:, 2] - 1.555) / .0085) ** 2) * smoothstep(.004, .016, P[:, 0] * s) * smoothstep(.066, .052, P[:, 0] * s) * smoothstep(-.09, -.11, P[:, 1])
    A = np.stack(list(add.values()), 1); W = np.hstack([W * (1 - A.sum(1, keepdims=True)), A]); set_weights(lo, nm + list(add), W, top=4); flat_uv(lo); [paint(o, x.M['skin'], color=C['skin']) for o in (hi, lo)]; lo['hi'] = hi.name; lo['uvkeep'] = lo['tight'] = lo['nocull'] = 1; lo['texel'] = 13; lo['tris'] = len(lo.data.polygons); return lo, HB, skull
# ---------------------------------------------------------------- braids
def braid(name, P, N, R, mat, wts, flat=False, pitch=.0125, tipcol=True, rings=(), step=.008):
    """A plait along the points P: three strands that overlap like a herringbone. flat: the lower half is sunk in the scalp. R = radius along it."""
    P = np.array([tuple(p) for p in P]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; N = np.array([tuple(n) for n in N])
    def make(ns, na, fancy, nm):
        vs, cs = [], []; A = np.linspace(-115, 115, na) if flat else np.linspace(0, 360, na + 1)[:-1]; ss = np.linspace(0, L[-1], ns)
        for s_ in ss:
            p = np.array([np.interp(s_, L, P[:, k]) for k in range(3)]); d = unit(np.array([np.interp(min(s_ + .004, L[-1]), L, P[:, k]) - np.interp(max(s_ - .004, 0), L, P[:, k]) for k in range(3)])); n = np.array([np.interp(s_, L, N[:, k]) for k in range(3)]); n = unit(n - d * (n @ d)); b = np.cross(d, n); r = float(np.interp(s_ / L[-1], np.linspace(0, 1, len(R)), R)); q = s_ / L[-1]; ring = any(abs(s_ - a) < .0024 for a in rings)
            for a in A:
                t = a * D2R; w = math.sin(t); ph = s_ / pitch + (.5 if w > 0 else 0) + abs(w) * .42; k = abs(math.sin(math.pi * ph)) ** .6; f = (.80 + .30 * k) if fancy else (.95 + (.07 if not flat else 0) * math.sin(2 * math.pi * s_ / pitch)); f = 1.14 if ring else f; vs.append(p + (n * math.cos(t) * .85 + b * w * 1.1) * r * f); col = np.array(hexc('#101214')) * (.35 + 1.5 * k ** 2) + np.array(hexc('#5C6869')) * .35 * max(0, k - .7) / .3
                if tipcol: g = float(smoothstep(.45, .95, q)); col = col * (1 - .75 * g) + np.array(hexc('#1F7C5E')) * (.3 + .9 * k) * .75 * g
                if ring: col = np.array(hexc('#A9B5A4'))
                cs.append(col)
        m = len(A); F = [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for i in range(ns - 1) for j in range(m - 1 if flat else m)]; o = from_data(nm, vs, F); paint(o, mat); c = np.ones((len(vs), 4)); c[:, :3] = cs; o.data.color_attributes['Col'].data.foreach_set('color', c.ravel()); i = len(vs) // 2; nr = normals(o)[i]; cc = np.array(vs[i]) - np.array([np.interp(ss[i // m], L, P[:, k]) for k in range(3)]); nr @ cc < 0 and o.data.flip_normals(); return o, np.repeat(ss, m)
    n = max(4, int(L[-1] / step)); lo, sl = make(n, 5 if flat else 6, 0, name); hi, sh = make(int(L[-1] / .0009), 26 if flat else 34, 1, name + 'h'); pair(lo, hi)
    for o, s_ in ((lo, sl), (hi, sh)): W = [wts(a) for a in s_]; nm = sorted({k for w in W for k in w}); set_weights(o, nm, np.array([[w.get(k, 0) for k in nm] for w in W]))
    lo['tris'] = len(lo.data.polygons) * 2; lo['nocull'] = 1; return lo
ROWS = [[(16, 36), (40, 60), (80, 72), (115, 66)], [(28, 30), (48, 48), (80, 58), (112, 50)], [(40, 21), (56, 36), (82, 45), (108, 36)], [(51, 14), (64, 25), (84, 32), (104, 22)], [(60, 5), (70, 14), (86, 19), (100, 9)]]          # from the temple up and back to the crown
def parts(x):
    M = x.M; M['ball'] = material('face_eye', (1, 1, 1), .07); bake.RAW = tuple({*bake.RAW, 'eye'}); P = []; skin, HB, skull = skin_part(x); P.append(skin); sc = Scalp(skull); eyes, lids = eye_parts(x, HB); P += eyes; PAINT['skin'] = Skin_(brow_lines(HB), lids); PAINT['eye'] = eye_paint
    # seams of the android: forehead, cheek to ear on her left, a short one on her right cheek
    fr = Ray(HB, 'front'); [groove(fr, [(a + (c - a) * i / 40, b + (d - b) * i / 40) for (a, b), (c, d) in zip(np.array(l) / 1e3, np.array(l)[1:] / 1e3) for i in range(41)], .0012, .0007, '#1A1210', k=.95) for l in ([(22, 1601), (23, 1597), (32, 1587), (28, 1574), (30, 1561)], [(35, 1512), (36, 1508.5), (39, 1508), (52, 1512), (54, 1517), (64, 1527), (70, 1533)], [(-49, 1504), (-51.5, 1508), (-55, 1511)])]
    g = np.linspace(-.022, .022, 11); o = from_data('plug', warp([(a, np.interp(abs(a), (0, .010, .015, .022), (-.1535, -.1525, -.150, -.144)) + y, z) for z, y in ((1.4700, .0045), (1.4668, .0030), (1.4630, .0045)) for a in g]), [(j * 11 + i, j * 11 + i + 1, (j + 1) * 11 + i + 1, (j + 1) * 11 + i) for j in range(2) for i in range(10)]); normals(o)[:, 1].mean() > 0 and o.data.flip_normals(); rigid(o, 'head'); paint(o, M['skin'], color=(.10, .045, .045)); P.append(o)
    # ---- cornrows and the strips of light between them
    for i, l in enumerate(ROWS):
        q = plates._walk(sc, l, .006, smooth=True); pn = [sc.at(u, v, .0016) for u, v in q]; P.append(braid('row', [a for a, _ in pn], [b for _, b in pn], [.0014, .0058, .0072, .0072, .0066, .0030], M['hair'], lambda s: {'head': 1.}, flat=True, tipcol=False, step=.0105))
        if i < 4:
            m = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(l, ROWS[i + 1])]; w = plates._walk(sc, m, .004, smooth=True); n = len(w); a, b = ((.22, .44), (.20, .46), (.18, .44), (.20, .50))[i]; w = w[int(a * n):int(b * n)]; z = [(u, v + 1.2 * max(0., 1 - k / 3.)) for k, (u, v) in enumerate(w[::2])]; P.append(light(sc, z, M['glow'], 'head', w=.0042, lift=.0098, step=.012, spill=.0045, channel=False)); u, v = z[-1]; k_ = sc.k; P.append(lamp(sc, [(u + .0032 * math.cos(t) / k_[0], v + .0032 * math.sin(t) / k_[1]) for t in np.linspace(0, 6.283, 7)[:-1]], M['glow'], 'head', lift=.0104, spill=.005))
    PAINT['row'] = PAINT['plait'] = braid_paint
    for (n, l), rg in zip(BRAIDS, ((.085, .170, .215), (.060, .140, .200), (.110, .190, .235), (.070, .130, .165))):
        q = spline([V(p) for p in l], 40); c = [V((p.x, p.y, 0)) - V((0, -.02, 0)) for p in q]; seg = sum((V(a) - V(b)).length for a, b in zip(l, l[1:])) / 4
        def wt(s, n=n, seg=seg): t = s / seg - .5; i = int(math.floor(t)); f = float(smoothstep(.1, .9, t - i)); w = {}; [w.__setitem__(b, w.get(b, 0) + k) for b, k in (('head' if i < 0 else f'{n}{min(i, 3)}', 1 - f), (f'{n}{min(i + 1, 3)}', f))]; return w
        P.append(braid('plait', q, c, [.0030, .0074, .0076, .0070, .0060, .0052, .0012], M['hair'], wt, rings=rg, step=.0095))
    # ---- the long hair: an under layer, three layers of locks, loose strands
    nt, nv = 33, 15; vs, cs, ws = [], [], []; rr = random.Random(7)
    for lay in (0,):
        r2 = random.Random(3)
        for i in range(nt):
            t = i / (nt - 1); e = .80 + .09 * (i % 2); u_ = t * .94; pass
            for j in range(nv): v = e * j / (nv - 1); vs.append(strand(u_, v, -.0050)); cs.append((.5, v, .5, 1)); ws.append(hang(u_, v))
    F = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nt - 1) for j in range(nv - 1)]; o = from_data('under', vs[:nt * nv], F); k = np.array(vs[12 * nv + 7]) - np.array((0, -.04, 1.54)); flip = normals(o)[12 * nv + 7] @ k < 0; bpy.data.objects.remove(o); n = nt * nv; F = [f[::-1] for f in F] if flip else F; o = from_data('under', vs, F); nmw = lambda W: sorted({k for w in W for k in w}); nm = nmw(ws); set_weights(o, nm, np.array([[w.get(k, 0) for k in nm] for w in ws])); paint(o, M['hair']); o.data.color_attributes['Col'].data.foreach_set('color', np.array(cs, float).ravel()); o['tris'] = len(o.data.polygons) * 2; o['nocull'] = 1; PAINT['under'] = under_paint; P.append(o)
    K = Cards(True); W = []
    def lock(t, v1, w, lift, n, seed, drift=0., roof=.20, tip=.3, lay='lock', wave=0., v0=0.):
        ph = rr.uniform(0, 6.3); vv = v0 + (v1 - v0) * np.linspace(0, 1, n + 2) ** 1.45; up = lambda v: lift * (float(smoothstep(-.10, .20, v)) * (1 - (1 - tip) * float(smoothstep(.34, 1., v)))) - .0035 * float(smoothstep(.07, .0, v))
        tt = [min(max(t + drift * (v - v0) + wave * math.sin(ph + 4.2 * v) * v, 0), 1) for v in vv]; Q = np.array([strand(a, v, up(v)) for a, v in zip(tt, vv)]); N = np.array([unit(strand(a, v, .004) - strand(a, v, -.004)) for a, v in zip(tt, vv)]); K.add(lay, Q, N, w, roof=roof, seed=seed, shape=((0, .14, .45, .75, .92, 1), (.62, .95, 1, .72, .30, .01)), roll=rr.uniform(-.12, .12))
        for v in vv: W.extend([hang(t, v)] * 3)
    tone = lambda: rr.uniform(.45, .98)
    for k in range(34): t = (k + .5) / 34 * .95; lock(t, rr.uniform(.90, 1.0) + (.10 if t < .1 else 0), rr.uniform(.020, .026), rr.uniform(.0020, .0035), 14, tone(), rr.uniform(-.015, .015), roof=.16, lay='base')
    for k in range(40): t = ((k + rr.random()) / 40) ** 1.15 * .93; lock(t, rr.uniform(.92, 1.06) + (.08 if t < .12 else 0), rr.uniform(.012, .018), rr.uniform(.0060, .0095), 15, tone() if k % 4 else .11, rr.uniform(-.03, .03), roof=.22, tip=.45, lay='mid', wave=.010)
    for k in range(34): t = rr.random() ** 1.25 * .90; lock(t, rr.uniform(.96, 1.14), rr.uniform(.006, .010), rr.uniform(.0095, .0140), 15, tone() if k % 5 else .11, rr.uniform(-.05, .05), roof=.24, tip=.55, lay='top', wave=.016)
    for k in range(22): t = rr.random() ** 1.3 * .88; lock(t, rr.uniform(1.0, 1.2), rr.uniform(.0022, .004), rr.uniform(.0120, .0175), 12, tone(), rr.uniform(-.08, .08), roof=.1, tip=.8, lay='loose', wave=.02)
    lock(.0, 1.17, .014, .004, 14, .8); lock(.02, 1.10, .012, .007, 14, .6, .02)
    sk = bvh_of(skin)
    def free(pts, w, seed, n=8, roof=.18, shape=None):                                  # locks with their own line: dark spikes over the brow, hair combed back from the parting
        Q = np.array([tuple(p) for p in spline([V(p) for p in pts], n)]); N = np.array([unit(q - np.array((0, -.05, 1.54))) for q in Q]); K.add('free', Q, N, w, roof=roof, seed=seed, shape=shape); W.extend([{'head': 1.}] * (3 * len(Q)))
    for a, w in (([(-.002, -.143, 1.606), (-.014, -.150, 1.592), (-.022, -.151, 1.570), (-.026, -.148, 1.549)], .0085), ([(-.010, -.143, 1.606), (-.024, -.149, 1.590), (-.033, -.147, 1.569), (-.037, -.142, 1.551)], .0085), ([(-.018, -.142, 1.606), (-.036, -.147, 1.588), (-.047, -.143, 1.566), (-.053, -.136, 1.540)], .010), ([(.004, -.142, 1.607), (-.012, -.153, 1.594), (-.028, -.157, 1.572), (-.042, -.151, 1.540), (-.050, -.143, 1.512)], .0075), ([(-.006, -.143, 1.609), (-.026, -.156, 1.593), (-.044, -.157, 1.562), (-.056, -.149, 1.520), (-.060, -.141, 1.488)], .009)): free(a, w, .05 if w != .009 else .6, 9)
    cv, m_ = [], 6
    for k in range(21):
        y = -.126 + .162 * k / 20; h = skull.ray_cast(V((.022, y, 1.9)), V((0, 0, -1)), .8); p = V(h[0]) if h[0] is not None else V((.022, y, 1.60)); fx = .030
        for s_ in np.linspace(0, 1, m_): u = p + V((fx * s_ * 1.5, .050 * s_, .0)); d = (u - V(SC)).normalized(); hh = skull.ray_cast(V(SC) + d * .4, -d, .5); cv.append(tuple(hh[0] + hh[1] * (.0022 * (1 - s_ ** 2.2) + .0008) + V((-.004 * (1 - s_), 0, 0))))
    for k in range(30):
        y = -.128 + .160 * ((k * 11) % 30 + rr.random()) / 30; h = skull.ray_cast(V((.022, y, 1.9)), V((0, 0, -1)), .8)
        if h[0] is None: continue
        L_, H_, Q = rr.uniform(.9, 1.2), rr.uniform(.0060, .0120), []
        for s_ in np.linspace(0, 1, 9): u = h[0] + V((.042 * s_ * L_, .052 * s_ * L_, 0)); d = (u - V(SC)).normalized(); hh = skull.ray_cast(V(SC) + d * .4, -d, .5); Q.append(tuple(hh[0] + hh[1] * (H_ * math.sin(math.pi * min(1, .10 + .9 * s_)) ** .7 - .001) + V((-.003 * (1 - s_), 0, 0))))
        Q = np.array(Q); K.add('left', Q, np.array([unit(q - np.array(SC)) for q in Q]), rr.uniform(.011, .016), roof=.22, seed=rr.uniform(.45, .95), shape=((0, .15, .6, 1), (.6, 1, .8, .05))); W.extend([{'head': 1.}] * 27)
    o = from_data('crown', cv, [(k * m_ + q, k * m_ + q + 1, (k + 1) * m_ + q + 1, (k + 1) * m_ + q) for k in range(20) for q in range(m_ - 1)])
    if normals(o)[:, 2].mean() < 0: o.data.flip_normals()
    rigid(o, 'head'); paint(o, M['hair'], color=hexc('#121416')); o['tris'] = 200; o['nocull'] = 1; PAINT['crown'] = lambda_crown; P.append(o)
    o = K.mesh('hair'); nm = nmw(W); set_weights(o, nm, np.array([[w.get(k, 0) for k in nm] for w in W])); paint_keep(o, M['hair']); o['tris'] = 99999; o['noao'] = 1; o['uvkeep'] = 0; o['tight'] = 1; o['texel'] = 1.1; PAINT['hair'] = hair_paint; P.append(o); return P
