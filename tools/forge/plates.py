"""Hard armour for every fighter: bevelled plates, facets, bolts, ring joints, pistons, ribbed joints, glowing lines, and seams and panels that are painted
into the maps. Each piece is a cheap game mesh with its own full-detail twin (o['hi']). Short guide: "Hard armour" in /home/user/work3d/BUILDERS.md.
Colours are '#RRGGBB', linear (r, g, b) or fn(point, normal). Surfaces map (u, v) to the body; lengths are metres."""
from core import *
from mathutils.geometry import delaunay_2d_cdt
from scipy.ndimage import gaussian_filter
from scipy.interpolate import LinearNDInterpolator
def rgb(c): return hexc(c) if isinstance(c, str) else tuple(c)
def mixc(a, b, t): a, b = rgb(a), rgb(b); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def _paint(o, mat, col): paint(o, mat, col if callable(col) else None, (1, 1, 1) if callable(col) else rgb(col)); return o
def _turn(o, want):
    """Makes an open piece look along `want` (a vector)."""
    n = sum((f.normal * f.area for f in o.data.polygons), V((0, 0, 0))); n.dot(V(want)) < 0 and o.data.flip_normals(); return o
def pair(lo, hi):
    """Gives a game mesh its own full-detail twin, to be baked onto it."""
    hi.name = 'hi_' + lo.name; hi.hide_render = True; hi.hide_set(True); lo['hi'] = hi.name; lo['tris'] = sum(len(f.vertices) - 2 for f in lo.data.polygons); lo['nocull'] = 1; return lo
# ---------------------------------------------------------------- surfaces to lay armour on. at(u, v, lift) -> point, normal. k = metres per unit of u and of v
class On:
    k = (1., 1.); e = .004
    def at(s, u, v, lift=0.):
        p = s.p(u, v); du, dv = s.e / s.k[0], s.e / s.k[1]; n = (s.p(u + du, v) - s.p(u - du, v)).cross(s.p(u, v + dv) - s.p(u, v - dv)); n = n.normalized() if n.length > 1e-12 else s.out(u, v)
        if n.dot(s.out(u, v)) < 0: n = -n
        return p + n * lift, n
class Round(On):
    """Round a limb or the trunk: u = degrees, v = metres from a towards b. Limbs (side 1 left, -1 right): 0 outside, 90 front, 180 inside, -90 back. Trunk (front0=True): 0 front, 90 his left, 180 back, and v is the real height when z0 = a.z."""
    def __init__(s, bvh, a, b, side=1, front0=False, lo=-.03, hi=.03, soft=(2.2, 1.6), nu=96, nv=64, reach=.2, rmin=.02, z0=0., rmax=9.):
        s.a = V(a); s.d = (V(b) - s.a); s.L = s.d.length; s.d.normalize(); f = V((0, -1, 0)); f = (f - s.d * f.dot(s.d)).normalized(); r = s.d.cross(f); r = r if r.x * side > 0 else -r; s.X, s.Y = (f, r) if front0 else (r, f); s.v0 = lo; s.v1 = s.L + hi; s.nu, s.nv, s.z0 = nu, nv, z0
        R = np.full((nv, nu), np.nan)
        for j, v in enumerate(np.linspace(s.v0, s.v1, nv)):
            for i in range(nu): h = bvh.ray_cast(s.a + s.d * v, s.dir(360 * i / nu), reach); R[j, i] = h[3] if h[0] is not None and h[3] > rmin else np.nan
        bad = np.isnan(R); idx = np.argwhere(~bad)
        if bad.any(): q = idx * (s.L / nv, 1.2 / nu); T = cKDTree(np.concatenate([q + (0, d * 1.2) for d in (-1, 0, 1)])); d, i = T.query(np.argwhere(bad) * (s.L / nv, 1.2 / nu), 6); vals = np.tile(R[~bad], 3)[i]; w = 1 / (d + 1e-3); R[bad] = (vals * w).sum(1) / w.sum(1)
        s.R = gaussian_filter(np.minimum(R, rmax), (soft[1], soft[0]), mode=('nearest', 'wrap')); s.k = (math.pi / 180 * float(s.R.mean()), 1.)
    def dir(s, u): a = u * D2R; return s.X * math.cos(a) + s.Y * math.sin(a)
    def r(s, u, v): x = (u % 360) / 360 * s.nu; y = min(max((v - s.z0 - s.v0) / (s.v1 - s.v0), 0), 1) * (s.nv - 1); i, j = int(x) % s.nu, min(int(y), s.nv - 2); fx, fy = x - int(x), y - j; A = s.R; k = (i + 1) % s.nu; return (A[j, i] * (1 - fx) + A[j, k] * fx) * (1 - fy) + (A[j + 1, i] * (1 - fx) + A[j + 1, k] * fx) * fy
    def p(s, u, v): return s.a + s.d * (v - s.z0) + s.dir(u) * s.r(u, v)
    def out(s, u, v): return s.dir(u)
class Pipe(On):
    """A clean cone round the line a to b, when the limb underneath should not show: r = one radius or a list from a to b; oval = front-back squeeze. u, v as in Round."""
    def __init__(s, a, b, r, side=1, oval=1.): s.a, b = V(a), V(b); s.d = b - s.a; s.L = s.d.length; s.d.normalize(); f = V((0, -1, 0)); s.Y = (f - s.d * f.dot(s.d)).normalized(); x = s.d.cross(s.Y); s.X = x if x.x * side > 0 else -x; s.r = list(r) if hasattr(r, '__len__') else [r, r]; s.o = oval; s.k = (math.pi / 180 * sum(s.r) / len(s.r), 1.)
    def dir(s, u): a = u * D2R; return s.X * math.cos(a) + s.Y * math.sin(a) * s.o
    def p(s, u, v): return s.a + s.d * v + s.dir(u) * float(np.interp(v / s.L, np.linspace(0, 1, len(s.r)), s.r))
    def out(s, u, v): return s.dir(u)
class Ray(On):
    """Seen straight on, as in a picture: u, v are metres across and up. view: front (x, z), back (x, z), left / right (y, z), top (x, y), yoke = over the shoulders (x, degrees: 0 front, 90 top, 180 back, round the line y 0, z zc)."""
    def __init__(s, bvh, view, zc=1.24): s.b = bvh; s.w = view; s.zc = zc; s.k = (1., .13 * D2R) if view == 'yoke' else (1., 1.)
    def ray(s, u, v):
        if s.w == 'yoke': a = v * D2R; d = V((0, -math.cos(a), math.sin(a))); return V((u, 0, s.zc)) + d * .6, -d
        if s.w == 'top': return V((u, v, 2.2)), V((0, 0, -1))
        d = dict(front=V((0, 1, 0)), back=V((0, -1, 0)), left=V((-1, 0, 0)), right=V((1, 0, 0)))[s.w]; return (V((u, 0, v)) if s.w in ('front', 'back') else V((0, u, v))) - d * .6, d
    def p(s, u, v):
        o, d = s.ray(u, v); h = s.b.ray_cast(o, d, 1.6 if s.w == 'top' else .75)
        if h[0] is None: q = s.b.find_nearest(o + d * .5)[0]; return o + d * (q - o).dot(d)
        return h[0]
    def out(s, u, v): return -s.ray(u, v)[1]
class Flat(On):
    """A free plane: origin, X to the right, Y up, looking along X x Y. dome(u, v) -> height lets it bulge."""
    def __init__(s, o, x, y, dome=None): s.o, s.x = V(o), V(x).normalized(); y = V(y); s.y = (y - s.x * y.dot(s.x)).normalized(); s.n = s.x.cross(s.y); s.f = dome
    def p(s, u, v): return s.o + s.x * u + s.y * v + s.n * (s.f(u, v) if s.f else 0.)
    def out(s, u, v): return s.n
class Ball(On):
    """An egg for caps of shoulders, knees and toes: centre c, `pole` points out of the cap, `up` is the direction of v; radii = (along u, along v, along the pole). u, v are degrees away from the pole."""
    def __init__(s, c, pole, up, radii): s.c = V(c); s.n = V(pole).normalized(); u = V(up); s.y = (u - s.n * u.dot(s.n)).normalized(); s.x = s.y.cross(s.n); s.R = radii; s.k = (radii[0] * D2R, radii[1] * D2R)
    def p(s, u, v): r = math.hypot(u, v); a = min(r, 175) * D2R; w = math.sin(a) / r if r > 1e-6 else D2R; return s.c + s.x * (u * w * s.R[0]) + s.y * (v * w * s.R[1]) + s.n * (math.cos(a) * s.R[2])
    def out(s, u, v): r = math.hypot(u, v); a = min(r, 175) * D2R; w = math.sin(a) / r if r > 1e-6 else D2R; return (s.x * (u * w) + s.y * (v * w) + s.n * math.cos(a)).normalized()
class Flip(On):
    """The same surface for the other half of the body: u is mirrored (front, back, trunk, top)."""
    def __init__(s, on): s.q = on; s.k = on.k
    def p(s, u, v): return s.q.p(-u, v)
    def out(s, u, v): return s.q.out(-u, v)
class Over(On):
    """The top of a finished piece, in the (u, v) it was cut with: lines, bolts and smaller plates laid on over(plate) sit exactly on it."""
    def __init__(s, on, o): s.q = on; s.k = on.k; h = bpy.data.objects.get(o.get('hi', '')) or o; s.b = bvh_of(h)
    def p(s, u, v):
        p, n = s.q.at(u, v); h = s.b.ray_cast(p + n * .09, -n, .12); return h[0] if h[0] is not None else p
    def out(s, u, v): return s.q.out(u, v)
_LAID = {}
def over(o): return Over(_LAID[o.name], o)
# ---------------------------------------------------------------- marks: seams, rubbed edges, inlaid panels and light spill, painted into the maps at full sharpness. They cost no triangles at all
MARKS = dict(fill=[], groove=[], worn=[], spill=[]); PAINT = {}
def mark(kind, pts, r, col, k=1., rough=.5, metal=0., d=0.): MARKS[kind].append((np.array([tuple(p) for p in pts], np.float32), r, rgb(col), k, rough, metal, d))
def vnoise(p, seed=0):
    """Smooth value noise 0..1, one octave, for arrays of points."""
    i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0.
    def h(a): x = (a[:, 0] * 73856093) ^ (a[:, 1] * 19349663) ^ (a[:, 2] * 83492791) ^ (seed * 2654435761); x = (x ^ (x >> 13)) * 1274126177 & 0x7fffffff; return ((x ^ (x >> 16)) & 0xffff) / 65535.
    for c in range(8): o = np.array((c & 1, c >> 1 & 1, c >> 2)); w = np.where(o, f, 1 - f).prod(1); out = out + w * h(i + o)
    return out
def post(C, N_, O, pos, part, px, names):
    """bake.POST for armoured fighters: first PAINT['part name'] = fn(p, colour, rough, texel) -> colour, rough, height, then all marks. bake.POST = plates.post"""
    H = np.zeros(part.shape, np.float32); C = C.copy(); O = O.copy()
    for n in dict.fromkeys(names):
        if n in PAINT:
            m = np.isin(part, [i for i, k in enumerate(names) if k == n])
            if m.any(): c, r, h = PAINT[n](pos[m].astype(float), C[m].astype(float), O[m][:, 1].astype(float), px[m].astype(float)); C[m] = c; O[m, 1] = r; H[m] = h
    on = part >= 0; P, X = pos[on], px[on]; c, o, h = C[on].astype(np.float32), O[on].astype(np.float32), H[on]
    for kind in ('fill', 'groove', 'worn', 'spill'):
        L = MARKS[kind]
        if not L: continue
        T = cKDTree(np.concatenate([l[0] for l in L])); ix = np.repeat(np.arange(len(L)), [len(l[0]) for l in L]); R, K, rg, mt, dp = (np.array([l[i] for l in L], np.float32) for i in (1, 3, 4, 5, 6)); col = np.array([l[2] for l in L], np.float32)
        d, j = T.query(P, distance_upper_bound=float(R.max()) * (3 if kind == 'spill' else 1) + .0022, workers=2); i = np.flatnonzero(np.isfinite(d)); d = d[i]; j = ix[j[i]]; r = R[j]; aa = np.clip(X[i] * .55, 1e-4, .0012)
        if kind == 'spill': a = np.exp(-(d / r) ** 1.3) * K[j]; c[i] = c[i] * (1 - .5 * a[:, None]) + col[j] * a[:, None] * .5; continue
        a = np.clip((r + aa - d) / (2 * aa), 0, 1) * np.minimum(1, r / aa * .8 + .2)
        if kind == 'worn': a = np.clip((r * 1.5 - d) / r, 0, 1) * np.clip(.35 + 1.5 * (vnoise(P[i] * 70, 3) * .6 + vnoise(P[i] * 330, 5) * .4 - .22), 0, 1.15) * K[j]; a = np.clip(a, 0, 1); c[i] = c[i] * (1 - a[:, None]) + col[j] * a[:, None]; o[i, 1] = o[i, 1] * (1 - a * .4) + .30 * a * .4; o[i, 2] = np.maximum(o[i, 2], a * .7); continue
        b = a[:, None] * K[j][:, None]; c[i] = c[i] * (1 - b) + col[j] * b; o[i, 1] = o[i, 1] * (1 - b[:, 0]) + rg[j] * b[:, 0]; o[i, 2] = o[i, 2] * (1 - b[:, 0]) + mt[j] * b[:, 0]; h[i] -= dp[j] * np.clip((r + .0006 - d) / .0012, 0, 1)
        if kind == 'groove': e = np.clip(1 - np.abs(d - r - .0009) / .0009, 0, 1) * .22 * K[j]; c[i] = c[i] * (1 + e[:, None]); o[i, 1] -= e * .2
    C[on] = c; O[on] = o; H[on] = h; return C, O, H
def _walk(on, pts, step, closed=False, smooth=False):
    """(u, v) points to points on the surface, `step` metres apart."""
    k = np.array(on.k); q = np.array(list(pts) + ([pts[0]] if closed else []), float) * k
    if smooth: q = np.array([(p.x, p.y) for p in spline([(a, b, 0) for a, b in q], max(8, len(q) * 8))])
    q = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / step) + 1), endpoint=False) for a, b in zip(q[:-1], q[1:])] + [q[-1:]]); return q / k
def groove(on, pts, w=.0016, d=.0008, col='#050607', closed=False, smooth=False, lift=0., k=.92, rough=.7):
    """A panel seam along (u, v) points, pressed into whatever lies there. on = over(plate) to draw on a finished plate. No triangles."""
    mark('groove', [on.at(u, v, lift)[0] for u, v in _walk(on, pts, .0009, closed, smooth)], w / 2, col, k, rough, 0., d)
def panel(on, outline, col, rough=.4, metal=0., d=.0006, rim=None, lift=0., pitch=.0011):
    """A field of another colour and finish set into a plate (slots, windows, inlays, painted zones). d < 0 stands proud. No triangles."""
    k = np.array(on.k); Q = np.array(outline, float) * k; lo, hi = Q.min(0), Q.max(0); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], pitch), np.arange(lo[1], hi[1], pitch)), -1).reshape(-1, 2); g = g[_inside(g, Q)]
    if len(g):                                                                  # where the surface is wider than its average the dots are set closer, so the field has no holes
        q = g[::max(1, len(g) // 60)] / k; e = .002 / k; wide = max(1., max(max((on.p(u + e[0], v) - on.p(u, v)).length, (on.p(u, v + e[1]) - on.p(u, v)).length) for u, v in q) / .002)
        if wide > 1.04: p2 = pitch / min(wide, 3.); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], p2), np.arange(lo[1], hi[1], p2)), -1).reshape(-1, 2); g = g[_inside(g, Q)]
        mark('fill', [on.at(u, v, lift)[0] for u, v in g / k], pitch * .80, col, 1., rough, metal, d)
    if rim: mark('worn', [on.at(u, v, lift)[0] for u, v in _walk(on, outline, .0011, True)], .0009, rim, .9)
# ---------------------------------------------------------------- plates
def _inset(Q, d):
    a, b, c = np.roll(Q, 1, 0), Q, np.roll(Q, -1, 0); t0, t1 = b - a, c - b; t0 = t0 / (np.linalg.norm(t0, axis=1, keepdims=True) + 1e-12); t1 = t1 / (np.linalg.norm(t1, axis=1, keepdims=True) + 1e-12); n0, n1 = np.stack([-t0[:, 1], t0[:, 0]], 1), np.stack([-t1[:, 1], t1[:, 0]], 1); m = n0 + n1; L = np.maximum((m * m).sum(1, keepdims=True) / 2, .35); return Q + m / L * d
def _far(P, A, B): d = B - A; t = np.clip(((P[:, None] - A) * d).sum(2) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.linalg.norm(P[:, None] - A - t[..., None] * d, axis=2).min(1)
def _inside(P, Q):
    x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(Q, np.roll(Q, -1, 0)): c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-15) + x0)
    return c
def _cutline(Q, step):
    R = []
    for a, b in zip(Q, np.roll(Q, -1, 0)): m = max(1, int(math.ceil(np.linalg.norm(b - a) / step - .25))); R += [a + (b - a) * i / m for i in range(m)]
    return np.array(R)
def _slab(name, on, Q, k, step, rings, top, back, H, folds, lift):
    """rings = [(inset, height)] from the foot of the edge to the top; then the top is filled with points `step` apart."""
    R = _cutline(Q, step); n = len(R); P, F = [], []; f = H or (lambda q: np.zeros(len(q)))
    def put(q, h, sh=1.): P.extend(on.at(*(x / k), lift + h + y * sh)[0] for x, y in zip(q, f(q)))
    for j, (d, h) in enumerate(rings): put(_inset(R, d) if d else R, h, 0 if j == 0 and not back else 1)
    r3 = _inset(R, top); lo, hi = Q.min(0), Q.max(0); g = np.stack(np.meshgrid(np.arange(lo[0] + step * .5, hi[0], step), np.arange(lo[1] + step * .5, hi[1], step)), -1).reshape(-1, 2); cr, ce = [], []
    for l in folds:                                                            # crests: their points and edges go into the fill, so a facet stays crisp
        q = np.array([x[:2] for x in l], float) * k; q = np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm(b - a) / step) + 1), endpoint=False) for a, b in zip(q[:-1], q[1:])] + [q[-1:]]); ok = _inside(q, r3) & (_far(q, r3, np.roll(r3, -1, 0)) > step * .12); ix = [None] * len(q)
        for i in np.flatnonzero(ok): ix[i] = n + len(cr); cr.append(q[i])
        ce += [(a, b) for a, b in zip(ix[:-1], ix[1:]) if a is not None and b is not None]
    if len(g): g = g[_inside(g, r3) & (_far(g, r3, np.roll(r3, -1, 0)) > step * .5)]
    if len(g) and cr: g = g[cKDTree(np.array(cr)).query(g)[0] > step * .5]
    pts = np.concatenate([r3] + ([np.array(cr)] if cr else []) + ([g] if len(g) else [])); out = delaunay_2d_cdt([V(q) for q in pts], [(i, (i + 1) % n) for i in range(n)] + ce, [], 1, 1e-7); I = np.array([tuple(q) for q in out[0]]); src = {o: i for i, l in enumerate(out[3]) for o in l}; base = [src.get(i, 0) for i in range(n)]
    c0 = len(P); put(I, rings[-1][1]); m = len(rings)
    for j in range(m - 1): a, b = j * n, (j + 1) * n; F += [(a + i, a + (i + 1) % n, b + (i + 1) % n, b + i) for i in range(n)]
    a = (m - 1) * n; F += [(a + i, a + (i + 1) % n, c0 + base[(i + 1) % n], c0 + base[i]) for i in range(n)]; T = [tuple(c0 + i for i in t) for t in out[2]]; F += T
    if back: c1 = len(P); put(I, 0); F += [tuple(c1 + i - c0 for i in t[::-1]) for t in T] + [(i, c1 + base[i], c1 + base[(i + 1) % n], (i + 1) % n) for i in range(n)]
    o = from_data(name, P, [t for t in F if len(set(t)) > 2]); ar = 0
    for t in T[::max(1, len(T) // 40)]: a, b, c = (V(P[i]) for i in t); u, v = (I[t[0] - c0] + I[t[1] - c0] + I[t[2] - c0]) / 3 / k; ar += (b - a).cross(c - a).dot(on.at(u, v)[1])
    if ar < 0: o.data.flip_normals()
    return o
def rounded_corners(Q, r, n=4):
    """Rounds the corners of an outline (in the units of the surface times k, so usually metres)."""
    Q = np.array(Q, float); out = []
    for a, b, c in zip(np.roll(Q, 1, 0), Q, np.roll(Q, -1, 0)):
        u, v = a - b, c - b; lu, lv = np.linalg.norm(u), np.linalg.norm(v); d = min(r, lu * .45, lv * .45); p, q = b + u / lu * d, b + v / lv * d; out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in np.linspace(0, 1, n)]
    return [tuple(x) for x in out]
def plate(on, outline, mat, bone, col='#888888', th=.006, lift=.003, bev=.0025, crest=(), shape=None, edge=.35, rim='#B9C2C4', back=False, sink=.005, step=.006, lstep=.030, name='plate', soft=0.):
    """One hard plate: outline = corners in the (u, v) of `on`, any order of turning. th thickness, lift = gap under it, bev = width of the cut edge, crest = [[(u, v, height), ...], ...] facet ridges, shape(u, v) -> extra height (domes), soft = corner radius, edge = how far the cut edge is worn towards `rim`, back=True closes it behind (plates that stand free)."""
    k = np.array(on.k); Q = np.array(outline, float) * k
    if soft: Q = np.array(rounded_corners(Q, soft))
    x, y = Q[:, 0], Q[:, 1]
    if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() < 0: Q = Q[::-1]
    H = None
    if crest: R = _cutline(Q, step * 1.5); C = np.concatenate([np.concatenate([np.linspace(a, b, 9) for a, b in zip(np.array(l, float)[:-1], np.array(l, float)[1:])]) for l in crest]); ip = LinearNDInterpolator(np.concatenate([R, C[:, :2] * k]), np.concatenate([np.zeros(len(R)), C[:, 2]])); H = lambda q: np.nan_to_num(ip(q))
    if shape: H0 = H; H = lambda q: np.array([shape(*(p / k)) for p in q]) + (H0(q) if H0 else 0)
    foot = -sink if not back else 0; c = [(bev * (1 - math.cos(a)), th - bev + bev * math.sin(a)) for a in (0, .5, 1., math.pi / 2)]
    hi = _slab(name, on, Q, k, step, [(0, foot)] + c, bev * 1.35, back, H, crest, lift); lo = _slab(name, on, Q, k, lstep, [(0, foot), (bev * .45, th - bev * .18)], bev * 1.1, back, H, crest, lift); hi.data.set_sharp_from_angle(angle=28 * D2R)
    for o in (hi, lo): _paint(o, mat, col)
    if edge: q = _cutline(_inset(_cutline(Q, step), bev * .3), .0012); h = H(q) if H else np.zeros(len(q)); mark('worn', [on.at(*(x / k), lift + th - bev * .3 + y)[0] for x, y in zip(q, h)], bev * .55, rim, edge)
    for l in crest if edge else (): q = np.concatenate([np.linspace(u, v, 40) for u, v in zip(np.array(l, float)[:-1, :2], np.array(l, float)[1:, :2])]) * k; q = q[_inside(q, Q)]; len(q) and mark('worn', [on.at(*(x / k), lift + th + y)[0] for x, y in zip(q, H(q))], .0008, rim, edge * .6)
    pair(lo, hi); rigid(lo, bone); _LAID[lo.name] = on; return lo
def hull(pts, mat, bone, col='#3A4040', bev=.0025, edge=.35, rim='#B9C2C4', name='hull'):
    """A faceted solid: the convex shape round a handful of points. Knee guards, clasps, buckles, blocks. 12 to 60 triangles."""
    bm = bmesh.new(); [bm.verts.new(V(p)) for p in pts]; bmesh.ops.convex_hull(bm, input=bm.verts[:]); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bmesh.ops.dissolve_limit(bm, angle_limit=3 * D2R, verts=bm.verts[:], edges=bm.edges[:]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:]); me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    lo = link(bpy.data.objects.new(name, me)); hi = dup(lo); P = co(lo); E = [tuple(e.vertices) for e in lo.data.edges]; bevel(hi, bev, 3, 12); [o.data.shade_smooth() for o in (lo, hi)]; hi.data.set_sharp_from_angle(angle=30 * D2R)
    for o in (hi, lo): _paint(o, mat, col)
    edge and mark('worn', np.concatenate([np.linspace(P[a], P[b], max(2, int(np.linalg.norm(P[a] - P[b]) / .0012))) for a, b in E]), bev * .7, rim, edge); pair(lo, hi); return rigid(lo, bone)
def loft(rows, mat, bone, col='#3A4040', bev=.0025, closed=True, cap=True, edge=.35, rim='#B9C2C4', name='loft'):
    """A hard shell through cross sections: rows = lists of the same number of points, one list per section. The edges between rows and columns stay facets."""
    n = len(rows[0]); m = len(rows); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m - 1) for i in range(n if closed else n - 1)]
    if cap and closed: F += [tuple(range(n))[::-1], tuple(range((m - 1) * n, m * n))]
    lo = from_data(name, [p for r in rows for p in r], F); closed and face_out(lo); hi = dup(lo); P = co(lo); fn = [f.normal.copy() for f in lo.data.polygons]; ef = {}
    for f in lo.data.polygons: [ef.setdefault(tuple(sorted(k)), []).append(fn[f.index]) for k in f.edge_keys]
    bevel(hi, bev, 3, 12); hi.data.set_sharp_from_angle(angle=30 * D2R); [(_paint(o, mat, col)) for o in (hi, lo)]; L = [np.linspace(P[a], P[b], max(2, int(np.linalg.norm(P[a] - P[b]) / .0012))) for (a, b), q in ef.items() if len(q) == 1 or q[0].dot(q[1]) < .93]
    edge and L and mark('worn', np.concatenate(L), bev * .7, rim, edge); pair(lo, hi); return rigid(lo, bone)
def sleeve(on, v0, v1, off, mat, bone, col='#888888', th=.004, u0=None, u1=None, seg=16, rows=3, lips=(), lip=.0016, edge=.35, rim='#B9C2C4', name='sleeve'):
    """A hard ring or half shell round a limb from v0 to v1. off = metres off the limb, or a list of them; u0, u1 = only that part of the circle; lips = [v, ...] raised bands in the full detail."""
    of = (lambda t: float(np.interp(t, np.linspace(0, 1, len(off)), off))) if hasattr(off, '__len__') else (lambda t: off); full = u0 is None; a0, a1 = (0, 360) if full else (u0, u1)
    def make(sg, rw, fancy):
        def P(a, t): v = v0 + (v1 - v0) * t; e = sum(lip * math.exp(-((v - l) / .0022) ** 4) for l in lips) if fancy else 0; r = min(1, min(t, 1 - t) * abs(v1 - v0) / .002) if fancy else 1; return on.at(a, v, of(t) + e - .0018 * (1 - r) ** 2)[0]
        o = ring_sheet(name, sg, rw, lambda w, t: P(w / D2R, t)) if full else sheet(name, sg, rw, lambda s, t: P(a0 + (a1 - a0) * s, t)); m = len(o.data.polygons) // 2; f = o.data.polygons[m]; c = f.center; ax = on.a + on.d * (c - on.a).dot(on.d)
        if f.normal.dot(c - ax) < 0: o.data.flip_normals()
        solidify(o, th, -1); return _paint(o, mat, col)
    lo, hi = make(seg, rows, False), make(seg * 3 if full else max(8, seg * 3), max(8, int(abs(v1 - v0) / (.0022 if lips else .006))), True); hi.data.set_sharp_from_angle(angle=40 * D2R)
    if edge: [mark('worn', [on.at(a, v, of(t))[0] for a in np.linspace(a0, a1, int(abs(a1 - a0) * on.k[0] / .0012) + 2)], .0011, rim, edge) for v, t in ((v0, 0), (v1, 1))]; [mark('worn', [on.at(a, v0 + (v1 - v0) * t, of(t))[0] for t in np.linspace(0, 1, int(abs(v1 - v0) / .0012) + 2)], .0011, rim, edge) for a in (() if full else (a0, a1))]
    pair(lo, hi); return rigid(lo, bone)
def _lathe(name, c, n, prof, seg, mat, col, up=(0, 0, 1)):
    """Turns a profile [(radius, height), ...] round the axis n at c."""
    n = V(n).normalized(); x = n.cross(V(up)); x = x.normalized() if x.length > 1e-3 else n.cross(V((1, 0, 0))).normalized(); y = n.cross(x); vs, F = [], []
    for r, h in prof: vs += [V(c) + n * h + (x * math.cos(2 * math.pi * i / seg) + y * math.sin(2 * math.pi * i / seg)) * max(r, 1e-5) for i in range(seg)]
    F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]; o = weld(from_data(name, vs, F), 2e-5); _turn(o, n) if prof[-1][0] < 1e-4 or prof[0][0] < 1e-4 else None; return _paint(o, mat, col)
def ring_joint(c, n, R, bone, mats, cols=('#8F7446', '#0C0E0F', '#9AA3A6'), h=.010, name='joint', seg=14):
    """The round hinge of shoulders, elbows, knees and ankles: brass ring, dark gap, inner brass ring, steel heart with a screw. mats = (ring, dark, steel), n = the way it looks, h = how far it stands out."""
    a, b, d = mats; A, B, D_ = cols; q = lambda p: [(r * R, z * h) for r, z in p]; lo = _lathe(name, c, n, q([(1, -.8), (1, .6), (.86, 1), (.62, .9), (.36, .55), (0, .62)]), seg, a, A)
    ps = [_lathe('r', c, n, q(p), 48, m, k) for p, m, k in (([(1, -.8), (1, .55), (.97, .82), (.91, 1), (.83, 1), (.79, .9), (.78, .2)], a, A), ([(.79, .25), (.66, .25)], b, B), ([(.67, .1), (.67, .75), (.64, .88), (.56, .88), (.53, .78), (.52, .1)], a, mixc(A, '#000000', .25)), ([(.53, .2), (.42, .2)], b, B), ([(.43, .05), (.43, .6), (.38, .74), (.20, .74), (.17, .55), (0, .55)], d, D_))]
    hi = join('hi', ps); hi.data.set_sharp_from_angle(angle=32 * D2R); pair(lo, hi); return rigid(lo, bone)
def bolt(on, u, v, r, mat, bone=None, col='#A8B0B2', h=.0022, host=None, hole=True):
    """A screw head with a dark ring round it. host = the plate it sits on: then it lives in the maps only and costs nothing; without a host it is a real dome of 20 triangles."""
    p, n = on.at(u, v); hi = _lathe('bolt', p, n, [(r, -.001), (r, h * .7), (r * .8, h), (r * .42, h), (r * .36, h * .45), (0, h * .45)], 20, mat, col); hi.data.set_sharp_from_angle(angle=35 * D2R); hole and mark('groove', [p + (n.orthogonal().normalized() * math.cos(a) + n.cross(n.orthogonal().normalized()) * math.sin(a)) * r * 1.12 for a in np.linspace(0, 6.3, 40)], .0009, '#050607', .9, .7, 0, .0005)
    if host: extra(host, hi); return None
    lo = _lathe('bolt', p, n, [(r, -.001), (r * .9, h), (0, h * .8)], 7, mat, col); pair(lo, hi); return rigid(lo, bone)
def piston(a, b, r, bones, mats, cols=('#8F7446', '#B4BCBE'), name='piston', part=.55, seg=7):
    """A hydraulic ram from a to b: a ringed sleeve (moves with bones[0]) and a bright rod (moves with bones[1]). Returns two parts."""
    a, b = V(a), V(b); d = b - a; L = d.length; n = d.normalized(); S = L * part; out = []
    for c, lo, hi, k in ((0, [(0, 0), (r, 0), (r, S), (0, S)], [(0, 0), (r * .8, 0), (r, .0015), (r, S * .12), (r * .86, S * .14), (r * .86, S * .2), (r, S * .22), (r, S * .74), (r * 1.14, S * .77), (r * 1.14, S * .9), (r, S * .93), (r * .9, S), (0, S)], 0), (1, [(r * .58, S * .9), (r * .58, L), (0, L)], [(r * .58, S * .9), (r * .58, L * .9), (r * .8, L * .92), (r * .8, L * .99), (r * .6, L), (0, L)], 1)):
        l, h = _lathe(name, a, n, lo, seg, mats[k], cols[k]), _lathe(name, a, n, hi, 28, mats[k], cols[k]); h.data.set_sharp_from_angle(angle=32 * D2R); [face_out(x) for x in (l, h)]; pair(l, h); out.append(rigid(l, bones[k]))
    return out
def ribs(pts, r, mat, bones, col='#121516', pitch=.011, d=.0028, seg=12, rows=None, flat=None, name='ribs'):
    """A ribbed rubber joint or hose along points. r = radius or list; bones = one name, or [(name, t), ...]: weights glide from one bone to the next along the length t 0..1."""
    P = [V(p) for p in pts]; L = sum((b - a).length for a, b in zip(P[:-1], P[1:])); R = lambda t: float(np.interp(t, np.linspace(0, 1, len(r)), r)) if hasattr(r, '__len__') else r
    def make(n, sg, wave): T = np.linspace(0, 1, n); q = spline(P, n); rr = [R(t) - (d * (.5 + .5 * math.cos(2 * math.pi * t * L / pitch)) ** 2 if wave else d * .25) for t in T]; return _paint(tube(name, q, rr, sg, False, flat), mat, col)
    lo, hi = make(rows or max(3, int(L / .022) + 1), seg, 0), make(max(12, int(L / .0016)), 30, 1)
    for o in (lo, hi): c = co(o); m = ((c - c.mean(0)) * normals(o)).sum(); m < 0 and o.data.flip_normals()
    pair(lo, hi)
    if isinstance(bones, str): return rigid(lo, bones)
    c = co(lo); D_ = np.array(P[-1] - P[0]); t = np.clip(((c - np.array(P[0])) @ D_) / (D_ @ D_), 0, 1); return set_weights(lo, [b for b, _ in bones], np.stack([np.interp(t, [x for _, x in bones], [float(i == j) for j in range(len(bones))]) for i in range(len(bones))], 1))
def light(on, pts, mat, bone, w=.0028, col='#35F0A0', hot='#D8FFEE', closed=False, smooth=False, lift=.0006, step=.012, spill=.012, channel=True, name='lit'):
    """A glowing line laid into a surface: a flat ribbon, white-hot in the middle, 4 triangles per `step`, with a dark channel and a green shine on the metal beside it (both in the maps)."""
    k = np.array(on.k); q = _walk(on, pts, step, closed, smooth) * k; q = q[:-1] if closed else q; n = len(q); a, c = (np.roll(q, 1, 0), np.roll(q, -1, 0)) if closed else (np.vstack([q[:1] * 2 - q[1:2], q[:-1]]), np.vstack([q[1:], q[-1:] * 2 - q[-2:-1]])); t0, t1 = q - a, c - q; t0 /= np.linalg.norm(t0, axis=1, keepdims=True) + 1e-12; t1 /= np.linalg.norm(t1, axis=1, keepdims=True) + 1e-12
    m = np.stack([-t0[:, 1], t0[:, 0]], 1) + np.stack([-t1[:, 1], t1[:, 0]], 1); m = m / np.maximum((m * m).sum(1, keepdims=True) / 2, .5); P = [on.at(*((x + y * s * w / 2) / k), lift + (.0004 if s == 0 else 0))[0] for x, y in zip(q, m) for s in (-1, 0, 1)]
    F = [(i * 3 + j, i * 3 + j + 1, ((i + 1) % n) * 3 + j + 1, ((i + 1) % n) * 3 + j) for i in range(n if closed else n - 1) for j in (0, 1)]; o = from_data(name, P, F); u, v = q[n // 2] / k
    if sum(f.normal.dot(on.at(u, v)[1]) for f in o.data.polygons[max(0, n - 3):n + 3]) < 0: o.data.flip_normals()
    paint(o, mat); A = np.ones((len(P), 4)); A[:, :3] = [rgb(hot) if i % 3 == 1 else rgb(col) for i in range(len(P))]; o.data.color_attributes['Col'].data.foreach_set('color', A.ravel()); pp = [on.at(a, b, 0)[0] for a, b in _walk(on, pts, .0016, closed, smooth)]
    if channel: mark('groove', pp, w / 2 + .0012, '#04100B', .95, .5, 0., .0006)
    if spill: mark('spill', pp, spill, col, .55)
    o['tris'] = len(F) * 2; return rigid(o, bone)
def lamp(on, outline, mat, bone, col='#35F0A0', hot='#D8FFEE', lift=.001, spill=.014, name='lit'):
    """A small glowing window: outline in (u, v), bright heart, darker rim."""
    k = np.array(on.k); Q = np.array(outline, float) * k; c = Q.mean(0); n = len(Q); P = [on.at(*(x / k), lift)[0] for x in Q] + [on.at(*((c + (x - c) * .62) / k), lift + .0008)[0] for x in Q] + [on.at(*(c / k), lift + .001)[0]]; F = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n) for i in range(n)]; o = _turn(from_data(name, P, F), on.at(*(c / k))[1])
    paint(o, mat); A = np.ones((len(P), 4)); A[:, :3] = [rgb(col) if i < n else mixc(col, hot, .55) if i < 2 * n else rgb(hot) for i in range(len(P))]; o.data.color_attributes['Col'].data.foreach_set('color', A.ravel()); pp = [on.at(a, b, 0)[0] for a, b in _walk(on, outline, .0014, True)]; mark('groove', pp, .0014, '#07120E', .95, .5, 0, .0006); spill and mark('spill', pp, spill, col, .55); o['tris'] = 3 * n; return rigid(o, bone)
def merge(parts):
    """Pieces with the same material and the same name become one part (their twins and extras too): fewer things to bake, the same triangles."""
    G = {}; out = []
    for o in parts: G.setdefault((o.data.materials[0].name, o.name.split('.')[0], bool(o.get('hi')), tuple(round(float(o.get(k, 0)), 2) for k in ('texel', 'tight', 'nocull', 'uvkeep', 'hinge'))), []).append(o)
    for (m, n, h, _), g in G.items():
        if len(g) == 1: out.append(g[0]); continue
        t = sum(int(o.get('tris') or len(o.data.polygons) * 2) for o in g); ex = [x for o in g for x in o.get('ex', '').split('|') if x]; tw = [bpy.data.objects[o['hi']] for o in g] if h else None
        if tw: [x.hide_set(False) for x in tw]; q = join('hi_' + n, tw); q.hide_render = True; q.hide_set(True)
        o = join(n, g); o['tris'] = t
        if tw: o['hi'] = q.name
        if ex: o['ex'] = '|'.join(ex)
        out.append(o)
    return out
