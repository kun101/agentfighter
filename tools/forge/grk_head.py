"""Grokium's head: an egg-shaped glossy helmet with a raised side shell, round layered ear lenses, a steel chin edge, two crossed wind blades on the visor,
and the ribbed neck with its steel cables. Coordinates on the egg: th = degrees from the front (+ his left), t = 0 crown .. 1 chin."""
from grk_tools import *
TOP, CHIN = 1.808, 1.474; H = TOP - CHIN; CY = -.014
_t = np.array([0, .04, .09, .21, .33, .43, .58, .70, .82, .905, .96, 1.])
def _prof(v, m): f = PchipInterpolator(np.sqrt(_t), np.array(v) * m); return lambda t: f(np.sqrt(np.clip(t, 0, 1)))
WID = _prof([0, .41, .606, .86, .975, 1, .975, .885, .745, .605, .48, .37], .127); FRO = _prof([0, .37, .55, .79, .925, .985, 1, .970, .90, .815, .75, .69], .150); BAK = _prof([0, .38, .57, .83, .96, 1, .95, .84, .69, .60, .55, .5], .143)
def egg(th, t, lift=0.):
    """Points on the helmet (arrays)."""
    a = np.asarray(th, float) * D2R; t = np.asarray(t, float); q = lambda a, t: np.stack([WID(t) * np.sin(a), CY - np.where(np.cos(a) > 0, FRO(t), BAK(t)) * np.cos(a), TOP - H * t + 0 * a], -1)
    P = q(a, t)
    if np.any(lift): e = 1e-3; t2 = np.clip(t, 2e-3, 1 - e); n = np.cross(q(a + e, t2) - q(a - e, t2), q(a, t2 - e) - q(a, t2 + e)); n /= np.maximum(np.linalg.norm(n, axis=-1, keepdims=True), 1e-12); P = P + n * np.asarray(lift)[..., None]
    return P
def rim(th): a = np.abs((np.asarray(th, float) + 180) % 360 - 180); return PchipInterpolator([0, 20, 32, 52, 74, 96, 130, 180], [1, 1, .950, .855, .765, .705, .715, .745])(a)
def face(x, z, lift=0.):
    """A point of the visor seen from the front: x metres across, z metres up."""
    t = np.clip((TOP - z) / H, 1e-4, 1); return egg(np.degrees(np.arcsin(np.clip(x / np.maximum(WID(t), 1e-4), -.999, .999))), t, lift)
def turn(o, want):
    m = (normals(o) * (co(o) - np.array(want))).sum(1).mean(); m < 0 and o.data.flip_normals(); return o
def helmet(x):
    M = x.M; parts = []; C0 = (0, CY, TOP - H * .5)
    def add(o, m, c=None, bone='head'): rigid(o, bone); c is not None and dye(o, m, c); parts.append(o); return o
    # the shell: one clean egg, no maps, so the reflections stay sharp
    nu, nv = 56, 27; th = np.arange(nu) * 360 / nu; v = np.linspace(0, 1, nv) ** 1.25; T = rim(th)[None] * v[:, None]; P = egg(np.broadcast_to(th, T.shape), T); o = weld(turn(grid('shell', P, True), C0), .0004); o.data.shade_smooth(); add(o, M['shell'], 'shell')
    # side shells: a raised sheet with a rounded edge, pointed above, running down to the chin
    fr = PchipInterpolator([.165, .19, .24, .30, .42, .55, .66, .78, .88, .95, 1.], [101, 92, 83, 75, 65, 58, 52, 43, 32, 21, 12]); bk = PchipInterpolator([.165, .19, .24, .32, .45, .60, 1.], [105, 114, 123, 132, 140, 144, 147])
    for s in (1, -1):
        n, m = 18, 20; U, W_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, m)); t = .165 + W_ * .7; A = 90 * np.ones_like(t)
        for _ in range(12): A = fr(t) + (bk(t) - fr(t)) * U; t = .165 + (rim(A) - .002 - .165) * W_ ** 1.15
        edge = np.minimum(np.minimum(U, 1 - U) * np.maximum(bk(t) - fr(t), 1) / 360 * 2 * math.pi * .12, W_ * .16); h = .0036 * np.sqrt(np.clip(1 - (1 - np.clip(edge / .0040, 0, 1)) ** 2, 0, 1)) - .0004; U2 = np.r_[0, .03, .07, .13, np.linspace(.2, .8, n - 8), .87, .93, .97, 1][None]; U2 = np.broadcast_to(U2, U.shape); A = fr(t) + (bk(t) - fr(t)) * U2; edge = np.minimum(np.minimum(U2, 1 - U2) * np.maximum(bk(t) - fr(t), 1) * D2R * .125, W_ * .16); h = .0036 * np.sqrt(np.clip(1 - (1 - np.clip(edge / .0040, 0, 1)) ** 2, 0, 1)) - .0004
        q = add(turn(grid('side', egg(s * A, t, h)), C0), M['shell'], 'shell'); k = np.exp(-(edge.ravel() / .0030) ** 2)[:, None]; tint(q, np.array(c_('shell')) * (1 - k) + np.array(c_('#59656E')) * k); q['nocull'] = 1
        for L_ in ((52, .70, 15, .975), (26, .80, 10, .992)) if 0 else ((47, .735, 17, .972),):           # a fine line in the lower visor
            u = np.linspace(0, 1, 14); aa, tt = s * (L_[0] + (L_[2] - L_[0]) * u), L_[1] + (L_[3] - L_[1]) * u; E = egg(aa, tt, .0007 + 0 * u); d = np.gradient(E, axis=0); nn = egg(aa, tt, .01 + 0 * u) - E; w = np.cross(d, nn); w /= np.linalg.norm(w, axis=1, keepdims=True); q = add(turn(grid('line', np.stack([E - w * .0006, E + w * .0006])), C0), M['shell'], '#39434A')
    # chin edge and lower rim: dark steel, broader and flat under the chin
    def band(n, prof):
        a = np.arange(n) * 360 / n; t = rim(a); k = np.exp(-(((a + 180) % 360 - 180) / 26) ** 2)[:, None]; E, F_ = egg(a, t), egg(a, t - .03); up = F_ - E; up /= np.linalg.norm(up, axis=1, keepdims=True); e2 = egg(a, t, np.ones(n) * .01) - E; out_ = e2 / np.linalg.norm(e2, axis=1, keepdims=True)
        return np.stack([E + out_ * (p[0] + k * p[2]) + up * (p[1] + k * p[3]) for p in prof])
    lo = [(.0002, .0110, 0, .012), (.0034, .0100, .0004, .0115), (.0042, .0010, .001, 0), (.0016, -.0052, .001, -.004), (-.0100, -.0045, -.004, -.0025)]
    hi = [(.0002, .0112, 0, .012), (.0022, .0112, 0, .012), (.0034, .0104, .0004, .0117), (.0036, .0080, .0004, .0110), (.0026, .0074, 0, .0100), (.0026, .0062, 0, .0088), (.0038, .0056, .0008, .0080), (.0044, .0030, .001, .0030), (.0042, .0006, .001, -.0004), (.0032, -.0030, .001, -.0025), (.0014, -.0052, .001, -.004), (-.0030, -.0058, 0, -.0042), (-.0100, -.0050, -.004, -.0025)]
    def rg(n, p): B = band(n, p); return turn(grid('rim', B, True), C0)
    o = add(rg(60, lo), M['steel'], '#69747E'); h = dye(rg(300, hi), M['steel'], '#69747E', .08, 60); late(o, h); o['texel'] = 1.6; o['nocull'] = 1
    # the dark inside, up to the neck
    a = np.arange(28) * 360 / 28; E = egg(a, rim(a)) * [.93, .93, 1] + [0, CY * .07, .002]; N_ = np.stack([.050 * np.sin(a * D2R), .016 - .050 * np.cos(a * D2R), 0 * a + 1.512], -1); o = grid('throat', np.stack([E, E * .45 + N_ * .55 + [0, 0, .010], N_]), True); (normals(o)[:, 2].mean() > 0) and o.data.flip_normals(); add(o, M['rub'], 'rub'); o['nocull'] = 1
    # ear discs: stacked steel rings round a lens of ice light
    for s in (1, -1):
        p = egg(s * 97., .505); n = V((s, -.10, .03)).normalized(); m = Matrix.Translation(V(p) - n * .004) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        lo = [(.050, -.008), (.0515, .0075), (.0480, .0125), (.0425, .0130), (.0400, .0185), (.0345, .0195), (.0318, .0150)]
        hi = [(.050, -.008), (.0510, .0010), (.0520, .0035), (.0520, .0080), (.0508, .0098), (.0492, .0100), (.0486, .0088), (.0478, .0088), (.0474, .0122), (.0462, .0134), (.0438, .0136), (.0430, .0120), (.0422, .0120), (.0418, .0172), (.0404, .0190), (.0384, .0198), (.0366, .0194), (.0360, .0180), (.0352, .0180), (.0346, .0192), (.0334, .0190), (.0322, .0160), (.0318, .0140)]
        o = turned('ear', lo, 30, m); h = turned('ear_hi', hi, 150, m); r = np.linalg.norm((co(h) - np.array(V(p))) - np.outer((co(h) - np.array(V(p))) @ np.array(n), np.array(n)), axis=1); dye(h, M['steel'], '#6C757D', .10, 50); k = np.where((np.abs(r - .0482) < .0009) | (np.abs(r - .0426) < .0009) | (np.abs(r - .0356) < .0009), .12, 1) * np.where(r > .0475, .55, np.where(r > .0425, .42, 1.15)); tint(h, np.array(c_('#6C757D')) * k[:, None]); add(o, M['steel'], '#6C757D'); late(o, h); o['texel'] = 1.8; o['nocull'] = 1
        R = [0, .012, .020, .0262, .0300, .0322]; cols = [(.20, .55, .90), (.28, .66, .95), (.50, .84, 1.), (.80, .97, 1.), (.92, 1, 1), (.35, .62, .68)]; seg = 28; an = np.arange(seg) * 2 * math.pi / seg; P = np.stack([np.stack([r * np.cos(an), r * np.sin(an), 0 * an + .0152 + .0062 * math.sqrt(1 - (r / .034) ** 2)], -1) for r in R]); m3 = np.array(m); o = grid('lens', P @ m3[:3, :3].T + m3[:3, 3], True); ((normals(o) @ np.array(n)).mean() < 0) and o.data.flip_normals(); paint(o, M['glow']); tint(o, np.repeat(np.array(cols), seg, 0) * .62); weld(o, 1e-5); add(o, M['glow'])
    parts += blades(x) + neck(x); return parts
# two equal wind blades crossing like two sword cuts: mirror images, both whole, sagging towards the chin, thin points, widest near the middle
MID = TOP - H * .545; HALF = (.078, .081); SAG = .017; WIDE = .0104
def blade(s, n, cols, grow=0., lift=.0012):
    """Points [n, cols] of one blade on the visor. s: which way it falls; grow: metres wider all round, for the light around it."""
    u = np.linspace(-1, 1, n); a, b = np.array([-s * HALF[0], HALF[1]]), np.array([s * HALF[0], -HALF[1]]); d = (b - a) / np.linalg.norm(b - a); nn = np.array([-d[1], d[0]]); nn = nn if nn[1] < 0 else -nn
    e = 1 + grow / .11; c = (a + b) / 2 + np.outer(u * e, (b - a) / 2) + np.outer(SAG * (1 - u ** 2) - SAG * .42, nn); w = WIDE * np.clip(1 - np.abs(u) ** 1.7, 0, 1) ** .95 + grow * np.sqrt(np.clip(1 - u ** 8, 0, 1)); q = np.linspace(-1, 1, cols); Q = c[:, None] + (w[:, None] * q)[..., None] * nn + (WIDE * .35 * np.clip(1 - u ** 2, 0, 1))[:, None, None] * nn * (np.abs(q) * q)[None, :, None] * .5
    return face(Q[..., 0], MID + Q[..., 1], np.ones(Q.shape[:2]) * lift), q
def blades(x):
    M = x.M; out = []
    for s, lf in ((1, .0011), (-1, .0015)):
        P, q = blade(s, 27, 5, 0., lf); o = grid('blade', P); (normals(o)[:, 1].mean() > 0) and o.data.flip_normals(); paint(o, M['glow']); k = np.abs(np.tile(q, 27)); hot, ice = np.array([.93, 1., 1.]), np.array([.60, .90, .96]); tint(o, hot + (ice - hot) * (k ** 2)[:, None]); rigid(o, 'head'); out.append(o)
        for g, lv in ((.0120, .0007 if s > 0 else .0009),):
            P, q = blade(s, 27, 11, g, lv); o = grid('haze', P); (normals(o)[:, 1].mean() > 0) and o.data.flip_normals(); paint(o, M['halo']); u = np.abs(np.repeat(np.linspace(-1, 1, 27), 11)); k = np.clip(1 - np.abs(np.tile(q, 27)), 0, 1) ** 2. * np.clip(1 - u ** 4, 0, 1); tint(o, k[:, None] * np.array(c_('halo')) * .8); rigid(o, 'head'); o['halo'] = 1; out.append(o)
    return out
def neck(x):
    M = x.M; J = x.J; parts = []
    o = ribs([(0, .032, 1.375), (0, .026, 1.43), (0, .012, 1.520)], [.060, .054, .052], M['rub'], [('chest', 0), ('neck', .3), ('head', 1)], '#0E1011', .0115, .0030, 20, 7, name='ribneck'); parts.append(o)
    for s in (1, -1):                                                          # steel cables, sleeved at both ends
        P = [V((s * .052, -.050, 1.505)), V((s * .046, -.066, 1.455)), V((s * .036, -.074, 1.405)), V((s * .026, -.088, 1.372))]; o = ribs(P, [.0068, .0068, .0068, .0068], M['steel'], [('head', 0), ('neck', .5), ('chest', 1)], '#6A737A', .021, .0013, 7, 9, name='cable'); parts.append(o)
        q = spline(P, 21); d = (q[12] - q[10]).normalized(); parts.append(rigid(dye(turned('ferrule', [(.0062, -.011), (.0094, -.009), (.0094, .009), (.0062, .011)], 10, Matrix.Translation(q[11]) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()), M['steel'], '#565E64'), 'neck'))
    return parts
def build(x): return helmet(x)
