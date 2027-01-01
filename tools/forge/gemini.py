"""Gemi, the Celestial Intellect: an athletic taekwondo fighter in worn blue and violet star armour, his left arm a machine, his right arm bare,
a black karate belt and two ribbons of star dust. This file makes the body, the rig, the colours and the tools every piece of armour is cut with;
gemi_head, gemi_torso, gemi_arms and gemi_legs make the pieces. How to build one of them alone: /home/user/work3d/GEMI.md"""
from core import *
import types, importlib, gemi_pose as RP
from mathutils.geometry import delaunay_2d_cdt
from scipy.ndimage import gaussian_filter
MODULES = ('head', 'torso', 'arms', 'legs'); SHARE = dict(head=15000, torso=7200, arms=13300, legs=15400)                 # triangles each module may use in the game
# ---------------------------------------------------------------- colours, sampled from the picture
HEX = dict(blue='#2F4A8E', violet='#7C62BC', dark='#372C60', abs='#232E48', under='#1A1E27', silver='#C4D2DE', steel='#7D8796', gun='#3A414E', star='#9DEEFB', pink='#E9B6F2', strip='#5FE3FF', navy='#2C3552', rust='#6A4A30', belt='#24262B', strap='#22242B',
    pouch='#3C2B39', boot='#2B2C33', sole='#3A3B40', skin='#CD9F86', lip='#AE665C', hair='#191A1F', hairblue='#2E7BD6', hairviolet='#8C5CE0', iris='#81ACCD', irishot='#8FE4FF', lid='#3A2434', rib0='#4FC3F2', rib1='#A88BEA')
class Colours(dict):
    def __missing__(s, k): return hexc(k)                                      # '#RRGGBB' works wherever a name does
C = Colours({k: hexc(v) for k, v in HEX.items()})
def mixc(a, b, t): a, b = ((hexc(q) if q[0] == '#' else C[q]) if isinstance(q, str) else q for q in (a, b)); return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
def materials():
    """Every look he is made of. Colour comes from the vertex paint (most bases are white), so one material carries many colours and the game draws few pieces."""
    W = (1, 1, 1); M = dict(paint=material('main_enamel', W, .25), steel=material('trim_metal', W, .30, 1), iris=material('accent_metal', W, .20, 1), under=material('dark_rubber', W, .52), leather=material('gear_leather', W, .58), pants=material('pants_leather', W, .84),
        belt=material('belt_canvas', W, .78), skin=material('face_flesh', W, .47), hair=material('face_hair', W, .42), eye=material('face_glass', W, .07), glow=material('line_glow', W, 1, 0, W), star=material('star_glow', W, 1, 0, W), aura=material('ribbon_aura', W, .4))
    M['sole'], M['boot'] = M['under'], M['leather']; S = bake.SURFACES; r = bake.recipe
    S['main_enamel'] = dict(r('main_enamel'), scan=None, noise=[(30, 0, .05, .05), (6, 0, .08, .06)], wear=.25, dip=.35, scratch=.04)
    S['trim_metal'] = dict(r('trim_metal'), scan=None, noise=[(30, 0, .05, .08)], wear=.4, dip=.5); S['accent_metal'] = dict(r('accent_metal'), scan=None, noise=[(30, 0, .05, .08), (6, 0, .08, .08)], wear=.3, dip=.45, scratch=.10)
    S['pants_leather'] = dict(r('pants_leather'), scan=None, noise=[(50, 0, .07, .06), (8, 0, .10, .06)], wear=.5, dip=.55, dirt=.35); S['gear_leather'] = dict(r('gear_leather'), scan=None, noise=[(40, 0, .06, .08)], wear=.7, dirt=.3)
    for k in ('belt_canvas', 'dark_rubber'): S[k] = dict(r(k), scan=None, noise=[(40, 0, .06, .07)])                       # grain and weave come from the game's own tiles: the maps only hold shapes
    S['face_glass'] = dict(noise=[], dip=0); S['face_flesh'] = dict(noise=[(60, .02, .04, .06), (7, 0, .05, .06)], dip=.10); S['face_hair'] = dict(noise=[], dip=.25)
    bake.RAW = tuple({*bake.RAW, 'aura'}); return M                          # aura: see-through ribbons, shaded in src3d/gemi.js, never baked
# ---------------------------------------------------------------- surfaces that armour is laid on. at(u, v) -> point and normal; k = metres per unit of u and of v
class On:
    k = (1., 1.); e = .004
    def at(s, u, v, lift=0.):
        p = s.p(u, v); du, dv = s.e / s.k[0], s.e / s.k[1]; n = (s.p(u + du, v) - s.p(u - du, v)).cross(s.p(u, v + dv) - s.p(u, v - dv)); n = n.normalized() if n.length > 1e-12 else s.out(u, v)
        if n.dot(s.out(u, v)) < 0: n = -n
        return p + n * lift, n
class Round(On):
    """Round a limb or the trunk. u = degrees, v = metres from a towards b. Limbs: 0 outside, 90 front, 180 inside, -90 back. Trunk (front0): 0 front, 90 his left, 180 back, and v is the real height z."""
    def __init__(s, bvh, a, b, side=1, front0=False, lo=-.03, hi=.03, soft=(2.2, 1.6), nu=96, nv=64, reach=.2, rmin=.02, z0=0.):
        s.a = V(a); s.d = (V(b) - s.a); s.L = s.d.length; s.d.normalize(); f = V((0, -1, 0)); f = (f - s.d * f.dot(s.d)).normalized(); r = s.d.cross(f); r = r if r.x * side > 0 else -r; s.X, s.Y = (f, r) if front0 else (r, f); s.v0 = lo; s.v1 = s.L + hi; s.nu, s.nv, s.z0 = nu, nv, z0
        R = np.full((nv, nu), np.nan)
        for j, v in enumerate(np.linspace(s.v0, s.v1, nv)):
            for i in range(nu): h = bvh.ray_cast(s.a + s.d * v, s.dir(360 * i / nu), reach); R[j, i] = h[3] if h[0] is not None and h[3] > rmin else np.nan
        bad = np.isnan(R); idx = np.argwhere(~bad)
        if bad.any(): q = idx * (s.L / nv, 1.2 / nu); T = cKDTree(np.concatenate([q + (0, d * 1.2) for d in (-1, 0, 1)])); d, i = T.query(np.argwhere(bad) * (s.L / nv, 1.2 / nu), 6); vals = np.tile(R[~bad], 3)[i]; w = 1 / (d + 1e-3); R[bad] = (vals * w).sum(1) / w.sum(1)
        s.R = gaussian_filter(R, (soft[1], soft[0]), mode=('nearest', 'wrap')); s.k = (math.pi / 180 * float(s.R.mean()), 1.)
    def dir(s, u): a = u * D2R; return s.X * math.cos(a) + s.Y * math.sin(a)
    def r(s, u, v): x = (u % 360) / 360 * s.nu; y = min(max((v - s.z0 - s.v0) / (s.v1 - s.v0), 0), 1) * (s.nv - 1); i, j = int(x) % s.nu, min(int(y), s.nv - 2); fx, fy = x - int(x), y - j; A = s.R; k = (i + 1) % s.nu; return (A[j, i] * (1 - fx) + A[j, k] * fx) * (1 - fy) + (A[j + 1, i] * (1 - fx) + A[j + 1, k] * fx) * fy
    def p(s, u, v): return s.a + s.d * (v - s.z0) + s.dir(u) * s.r(u, v)
    def out(s, u, v): return s.dir(u)
class Ray(On):
    """Seen straight on, as in the picture: u, v are metres across and up. view: front (x, z), back (x, z), left / right (y, z), yoke = over the shoulders (x, degrees: 0 front, 90 top, 180 back, round the line y 0, z 1.26)."""
    def __init__(s, bvh, view): s.b = bvh; s.w = view; s.k = (1., .13 * D2R) if view == 'yoke' else (1., 1.)
    def ray(s, u, v):
        if s.w == 'yoke': a = v * D2R; d = V((0, -math.cos(a), math.sin(a))); return V((u, 0, 1.26)) + d * .6, -d
        d = dict(front=V((0, 1, 0)), back=V((0, -1, 0)), left=V((-1, 0, 0)), right=V((1, 0, 0)))[s.w]; return (V((u, 0, v)) if s.w in ('front', 'back') else V((0, u, v))) - d * .6, d
    def p(s, u, v):
        o, d = s.ray(u, v); h = s.b.ray_cast(o, d, .75)
        if h[0] is None: q = s.b.find_nearest(o + d * .5)[0]; return o + d * (q - o).dot(d)
        return h[0]
    def out(s, u, v): return -s.ray(u, v)[1]
class Flat(On):
    """A free plane for loose plates: origin, X to the right, Y up; the plate looks along X x Y. dome(u, v) -> height lets it bulge."""
    def __init__(s, o, x, y, dome=None): s.o, s.x = V(o), V(x).normalized(); y = V(y); s.y = (y - s.x * y.dot(s.x)).normalized(); s.n = s.x.cross(s.y); s.f = dome
    def p(s, u, v): return s.o + s.x * u + s.y * v + s.n * (s.f(u, v) if s.f else 0.)
    def out(s, u, v): return s.n
class Flip(On):
    """The same surface for the other side of the body: mirrors u (front, back, trunk)."""
    def __init__(s, on): s.q = on; s.k = on.k
    def p(s, u, v): return s.q.p(-u, v)
    def out(s, u, v): return s.q.out(-u, v)
class Pic(On):
    """As in the picture: u, v are pixels of it. The line of sight meets `surf` (BVH at rest) as if it had moved with `bone` into the drawn stance; so outlines can be read off the picture."""
    def __init__(s, x, bone, surf): s.i = x.D[bone].inverted(); s.r = s.i.to_3x3(); s.b = surf; s.k = (1 / 772., 1 / 772.); s.e = .003
    def ray(s, u, v): o, d = RP.ray(u, v); return s.i @ o, (s.r @ d).normalized()
    def p(s, u, v):
        o, d = s.ray(u, v); h = s.b.ray_cast(o, d)
        if h[0] is None: q = s.b.find_nearest(o + d * ((s.b.find_nearest(o + d * 4.2)[0]) - o).dot(d))[0]; return q
        return h[0]
    def out(s, u, v): return -s.ray(u, v)[1]
# ---------------------------------------------------------------- cutting plates
def _inset(Q, d):
    a, b, c = np.roll(Q, 1, 0), Q, np.roll(Q, -1, 0); t0, t1 = b - a, c - b; t0 /= np.linalg.norm(t0, axis=1, keepdims=True) + 1e-12; t1 /= np.linalg.norm(t1, axis=1, keepdims=True) + 1e-12; n0, n1 = np.stack([-t0[:, 1], t0[:, 0]], 1), np.stack([-t1[:, 1], t1[:, 0]], 1); m = n0 + n1; L = np.maximum((m * m).sum(1, keepdims=True) / 2, .35); return Q + m / L * d
def _seg(P, A, B): d = B - A; t = np.clip(((P[:, None] - A) * d).sum(2) / np.maximum((d * d).sum(1), 1e-12), 0, 1); return np.linalg.norm(P[:, None] - A - t[..., None] * d, axis=2).min(1)
def nebula(a, b=None, k=.55, s=14, seed=0):
    """Cloudy star-nebula paint: colour a with soft clouds of b (or of a itself, lighter and darker)."""
    a = C[a] if isinstance(a, str) else a; b = (C[b] if isinstance(b, str) else b) if b else None
    def fn(p, n=None): f = fbm(p + V((seed, 0, 0)), s, 4); q = a if b is None else mixc(a, b, min(1, max(0, .25 + f * 1.6)) * k); g = 1 + .35 * fbm(p + V((0, seed + 9, 0)), s * 2.2, 3); return tuple(x * g for x in q)
    return fn
def plate(on, outline, mat, bone, col='blue', th=.007, lift=.003, bev=.003, step=.010, shape=None, edge=.35, back=False, sink=.005, tris=None, name='plate', rim='silver', grow=0., lstep=.030):
    """One hard plate, rigid on one bone: outline = corners in the (u, v) of `on`, any order. th thickness, lift gap under it, bev width of the cut edge, shape(u, v) -> extra height (facets, domes).
    col: name, rgb or fn(p, n); edge = how far the cut edge is worn towards `rim` (0 none); back=True closes it behind (for plates that stand free). Full detail is as fine as `step`; the game gets `tris` triangles.
    The game mesh is built by hand too, from the same outline in big steps (lstep), so its edges stay clean; give `tris` to have the full one reduced instead."""
    k = np.array(on.k); Q = np.array(outline, float) * k; x, y = Q[:, 0], Q[:, 1]
    if (x * np.roll(y, -1) - y * np.roll(x, -1)).sum() < 0: Q = Q[::-1]
    f = shape or (lambda u, v: 0.); lo, hi = Q.min(0), Q.max(0)
    def mesh(step, name, full):
        R = []; P, W = [], []
        for a, b in zip(Q, np.roll(Q, -1, 0)): m = max(1, int(math.ceil(np.linalg.norm(b - a) / step - (0 if full else .25)))); R += [a + (b - a) * i / m for i in range(m)]
        R = np.array(R); R = _inset(R, -grow) if grow else R; n = len(R); r2, r3 = _inset(R, bev), _inset(R, bev * (1.35 if full else 1.02)); g = np.stack(np.meshgrid(np.arange(lo[0] + step / 2, hi[0], step), np.arange(lo[1] + step / 2, hi[1], step)), -1).reshape(-1, 2)
        if len(g): g = g[_inside(g, r3) & (_seg(g, r3, np.roll(r3, -1, 0)) > step * (.45 if full else .6))]
        out = delaunay_2d_cdt([V(q) for q in np.concatenate([r3, g])], [(i, (i + 1) % n) for i in range(n)], [], 1, 1e-6); I = np.array([tuple(q) for q in out[0]]); src = {o: i for i, l in enumerate(out[3]) for o in l}; base = [src.get(i, 0) for i in range(n)]
        def put(q, h, w, sh=True): u, v = q / k; P.append(on.at(u, v, lift + h + (f(u, v) if sh else 0))[0]); W.append(w)
        for q in R: put(q, -sink if not back else 0, 0, back)
        for q in R: put(q, th - bev * .7, .6)
        for q in r2 if full else []: put(q, th, 1)
        c0 = len(P); [put(q, th, 0) for q in I]; F = []; l = 2 if full else 1
        for a in range(l): F += [(a * n + i, a * n + (i + 1) % n, (a + 1) * n + (i + 1) % n, (a + 1) * n + i) for i in range(n)]
        F += [(l * n + i, l * n + (i + 1) % n, c0 + base[(i + 1) % n], c0 + base[i]) for i in range(n)]; top = [tuple(c0 + i for i in t) for t in out[2]]; F += top
        if back: c1 = len(P); [put(q, 0, 0) for q in I]; F += [tuple(c1 + i - c0 for i in t[::-1]) for t in top]; F += [(i, c1 + base[i], c1 + base[(i + 1) % n], (i + 1) % n) for i in range(n)]
        o = from_data(name, P, [t for t in F if len(set(t)) > 2]); t0 = top[len(top) // 2]; u, v = (I[t0[0] - c0] + I[t0[1] - c0] + I[t0[2] - c0]) / 3 / k
        if (P[t0[1]] - P[t0[0]]).cross(P[t0[2]] - P[t0[0]]).dot(on.at(u, v)[1]) < 0: o.data.flip_normals()
        return o, W
    o, W = mesh(step, name, True); o.data.set_sharp_from_angle(angle=28 * D2R); c = C[col] if isinstance(col, str) else col; paint(o, mat, c if callable(c) else None, (1, 1, 1) if callable(c) else c)
    if edge: at = o.data.color_attributes['Col']; a = np.empty(len(W) * 4); at.data.foreach_get('color', a); a = a.reshape(-1, 4); w = np.array(W)[:, None] * edge * (.35 if mat.name.startswith('main') else .6); a[:, :3] = a[:, :3] * (1 - w) + np.array(C[rim] if isinstance(rim, str) else rim) * w; at.data.foreach_set('color', a.ravel())
    at = o.data.attributes.new('rimw', 'FLOAT', 'POINT'); at.data.foreach_set('value', np.array(W, float))                     # where the cut edge runs: gemi_paint.py chips the paint off there
    if tris or bake.raw(o): o['tris'] = int(tris or len(o.data.polygons) * 2); return rigid(o, bone)
    q = mesh(max(lstep, step), name, False)[0]; paint(q, mat); return pair(rigid(q, bone), rigid(o, bone))
def rim(on, outline, w, h, mat, bone, col='#C6D0DC', lift=0., name='rim', lstep=.030):
    """A clean steel moulding that runs round a closed outline of (u, v): w half width, h height. Its own mesh, so the edge stays straight at any size."""
    k = np.array(on.k); Q = np.array(outline, float) * k; L = [(-1., -.5), (-.55, 1.), (.55, 1.), (1., -.5)]; H = [(-1., -.5), (-1., .25), (-.90, .72), (-.62, .98), (0., 1.04), (.62, .98), (.90, .72), (1., .25), (1., -.5)]
    def mesh(nm, step, pr):
        R = []; [R.extend(a + (b - a) * i / m for i in range(m)) for a, b in zip(Q, np.roll(Q, -1, 0)) for m in (max(1, int(math.ceil(np.linalg.norm(b - a) / step - .25))),)]; n = len(R); A = [on.at(*(q / k), lift) for q in R]; P = []
        for i in range(n):
            p, nr = A[i]; a, b = (p - A[i - 1][0]).normalized(), (A[(i + 1) % n][0] - p).normalized(); t = (a + b).normalized(); s = t.cross(nr).normalized(); m = min(1.5, 1 / max(.5, abs(a.cross(nr).normalized().dot(s)))); P += [p + s * (x * w * m) + nr * (y * h) for x, y in pr]
        c = len(pr); o = from_data(nm, P, [(i * c + j, i * c + (j + 1) % c, (i + 1) % n * c + (j + 1) % c, (i + 1) % n * c + j) for i in range(n) for j in range(c)]); f = o.data.polygons[1 if c < 6 else 4]
        if f.normal.dot(A[0][1]) < 0: o.data.flip_normals()
        return o
    lo, hi = mesh(name, lstep, L), mesh(name, .006, H); hi.data.set_sharp_from_angle(angle=40 * D2R); paint(hi, mat, color=C[col]); paint(lo, mat); return pair(rigid(lo, bone), rigid(hi, bone))
def pair(lo, hi):
    """lo = the clean game mesh, hi = the full one it takes its maps from."""
    hi.name = 'hi_' + lo.name; hi.hide_render = True; hi.hide_set(True); lo['hi'] = hi.name; lo['tris'] = 99999; lo['nocull'] = 1; return lo
def _inside(P, Q):
    x, y = P[:, 0], P[:, 1]; c = np.zeros(len(P), bool)
    for (x0, y0), (x1, y1) in zip(Q, np.roll(Q, -1, 0)): c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / (y1 - y0 + 1e-15) + x0)
    return c
def rod(on, pts, mat, bone, r=.003, col='strip', lift=.002, seg=6, smooth=False, name='rod', flat=None, tris=None):
    """A wire, pipe or glowing line along (u, v) points of a surface."""
    k = np.array(on.k); Q = np.array(pts, float); q = [on.at(u, v, lift)[0] for u, v in np.concatenate([np.linspace(a, b, max(2, int(np.linalg.norm((b - a) * k) / .012) + 1), endpoint=False) for a, b in zip(Q[:-1], Q[1:])] + [Q[-1:]])]
    o = tube(name, spline(q, len(q) * 2) if smooth else q, r, seg, flat=flat); paint(o, mat, color=C[col] if isinstance(col, str) else col); o['tris'] = tris or len(q) * seg * 2; return rigid(o, bone)
def star4(R=.07, r=.30, n=10, tall=1.15):
    """Outline of the four-pointed star (corners, curved sides), (x, y) round 0."""
    out = []
    for q in range(4):
        for i in range(n): a = math.pi / 2 * (q + i / n); c, s = abs(math.cos(a)), abs(math.sin(a)); e = .52; l = R / (c ** e + s ** e) ** (1 / e); l = max(l, R * .18); out.append((math.cos(a) * l, math.sin(a) * l * tall))
    return out
def star(on, u, v, R, mat, bone, top='pink', low='star', lift=.004, h=.010, heart=(1, 1, 1), name='star', tall=1.15):
    """A faceted glowing star: ridges from the heart to the four points, flat shaded."""
    S = star4(R, n=8, tall=tall); k = np.array(on.k); n = len(S); P, K = [], []; ang = [math.atan2(y, x) for x, y in S]
    for t, hh in ((1., 0.), (.55, .5), (.22, .85)):
        for (x, y), a in zip(S, ang): P.append(on.at(u + x * t / k[0], v + y * t / k[1], lift + h * hh * (.35 + .65 * abs(math.cos(2 * a)) ** 2))[0]); q = mixc(low, top, float(smoothstep(-.10 * R, .10 * R, y * t))); K.append(mixc(q, heart, (1 - t) ** 2 * .9))
    P.append(on.at(u, v, lift + h)[0]); K.append(heart); F = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(2) for i in range(n)] + [(2 * n + i, 2 * n + (i + 1) % n, 3 * n) for i in range(n)]
    o = from_data(name, P, F, False); nrm = on.at(u, v)[1]
    if sum(f.normal.dot(nrm) for f in o.data.polygons) < 0: o.data.flip_normals()
    paint(o, mat); a = np.ones((len(P), 4)); a[:, :3] = K; o.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); return rigid(o, bone)
def sleeve(on, v0, v1, off, mat, bone, col='blue', seg=40, rows=8, th=.005, name='sleeve', u0=None, u1=None, tris=None):
    """A hard ring or half shell round a limb from v0 to v1. off: metres off the skin, or a list of them from v0 to v1. u0, u1: only that part of the circle."""
    of = (lambda t: float(np.interp(t, np.linspace(0, 1, len(off)), off))) if hasattr(off, '__len__') else (lambda t: off); P = lambda a, t: on.at(a, v0 + (v1 - v0) * t, of(t))[0]
    o = ring_sheet(name, seg, rows, lambda w, t: P(w / D2R, t)) if u0 is None else sheet(name, seg, rows, lambda s, t: P(u0 + (u1 - u0) * s, t)); m = len(o.data.polygons) // 2; f = o.data.polygons[m]
    if f.normal.dot(V(f.center) - on.a - on.d * (V(f.center) - on.a).dot(on.d)) < 0: o.data.flip_normals()
    solidify(o, th, -1); o.data.set_sharp_from_angle(angle=40 * D2R); c = C[col] if isinstance(col, str) else col; paint(o, mat, c if callable(c) else None, (1, 1, 1) if callable(c) else c); o['tris'] = tris or int(seg * rows * 1.4); return rigid(o, bone)
def bolt(on, u, v, r, mat, bone, col='silver', lift=.006, name='bolt'):
    p, n = on.at(u, v, lift); o = cyl(name, r, r * .9, seg=10, bev=r * .25); o.data.transform(Matrix.Translation(p) @ n.to_track_quat('Z', 'Y').to_matrix().to_4x4()); paint(o, mat, color=C[col] if isinstance(col, str) else col); o['tris'] = 60; return rigid(o, bone)
def merge(parts):
    """Pieces of one module with the same material and the same name become one part: fewer objects to bake, the same triangles."""
    G = {}; out = []
    for o in parts: G.setdefault((o.data.materials[0].name, o.name.split('.')[0], tuple(round(float(o.get(k, 0)), 2) for k in ('texel', 'tight', 'nocull', 'uvkeep')) if not o.name.startswith('locks') else id(o), bool(o.get('hi'))), []).append(o)
    for (m, n, _, h), g in G.items():
        if h and len(g) > 1:
            tw = [bpy.data.objects[o['hi']] for o in g]; [(q.hide_set(False), setattr(q, 'hide_render', False)) for q in tw]; q = join('tw', tw); o = join(n, g); out.append(pair(o, q)); continue
        t = sum(int(o.get('tris') or len(o.data.polygons) * 2) for o in g) if any(o.get('tris') for o in g) else 0
        o = join(n, g) if len(g) > 1 else g[0]
        if t: o['tris'] = t
        out.append(o)
    return out
# ---------------------------------------------------------------- the man himself
NECK = (V((0, .02, 1.408)), V((0, -.30, 1)).normalized())                       # seams everybody keeps to: the undersuit of the torso ends here, the head module goes on above it
ARMHOLE = (V((.160, .01, 1.33)), V((.995, 0, .08)).normalized())                 # mirrored for his right: torso inside, arm outside (both overlap 1 cm)
BELT = .985                                                                    # middle of the belt, 6 cm high; torso ends at .945, trousers start at 1.005
def context():
    """Everything the four modules share. See GEMI.md."""
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .010, .007, .010, .006, .004); F = finger_joints(body, J); mods = [importlib.import_module('gemi_' + m) for m in MODULES]
    x = types.SimpleNamespace(J=J, F=F, body=body, M=materials(), C=C, NECK=NECK, ARMHOLE=ARMHOLE, BELT=BELT, mods=dict(zip(MODULES, mods))); ch = [c for m in mods if hasattr(m, 'chains') for c in m.chains(J)]; own = tuple(c['name'] for c in ch); x.chains = {c['name']: c for c in ch}
    x.rig = build_rig(J, fingers=F, chains=ch); auto_weights(body, x.rig, lambda b: not b.startswith(own)); x.bvh = bvh_of(body)
    x.D = RP.solve(x); nm, W = weights_of(body); arm = W[:, [i for i, n in enumerate(nm) if n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'))]].sum(1); t = dup(body, 'form'); bm = bmesh.new(); bm.from_mesh(t.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if arm[v.index] > .6 or v.co.z < .80 or v.co.z > 1.47], context='VERTS'); bm.to_mesh(t.data); bm.free(); smooth_mod(t, .5, 14); x.form = bvh_of(t); bpy.data.objects.remove(t)
    x.trunk = Round(x.form, (0, 0, .88), (0, 0, 1.40), front0=True, lo=0, hi=0, soft=(2.6, 2.), nv=72, reach=.26, rmin=.06, z0=.88)
    x.front, x.back, x.left, x.right, x.yoke = (Ray(x.form, k) for k in ('front', 'back', 'left', 'right', 'yoke'))
    x.at = lambda k, s=1: V((J[k][0] * s, J[k][1], J[k][2])); x.limb = {}
    for s, L in ((1, 'L'), (-1, 'R')):
        for n, a, b in (('uarm', 'shoulder', 'elbow'), ('farm', 'elbow', 'wrist'), ('thigh', 'hip', 'knee'), ('shin', 'knee', 'ankle')): x.limb[f'{n}.{L}'] = Round(x.bvh, x.at(a, s), x.at(b, s), s, reach=.13 if n != 'uarm' else .075)
        x.limb['uarm.' + L].R = np.minimum(x.limb['uarm.' + L].R, .062)                                                  # at the shoulder the rays meet chest and neck: a round arm goes on there
    armv = cKDTree(co(body)); x.armness = lambda c: float(arm[armv.query(tuple(c))[1]]); return x
def build(out, prev=None):
    only = [m for m in os.environ.get('ONLY', '').split(',') if m] or MODULES; x = context(); parts = []
    for m in only:
        t = sum(1 for _ in parts); new = merge(x.mods[m].parts(x)); [o.__setitem__('mod', m) for o in new]; parts += new; print('module', m, 'parts', len(new), 'full detail', sum(len(o.data.polygons) for o in new))
    for m in only:                                                             # every module lives within its own share, so nobody can eat the triangles of the others
        g = [o for o in parts if o['mod'] == m]; own = [o for o in g if 0 < o.get('tris', 0) < 90000]; fix = sum(len(o.data.polygons) * 2 if not o.get('hi') else sum(len(p.vertices) - 2 for p in o.data.polygons) for o in g if o not in own); k = (SHARE[m] - fix) / max(1, sum(o['tris'] for o in own)); print('share', m, 'handmade', fix, 'scale', round(k, 2)); print(m, 'asked', sum(o['tris'] for o in own) + fix, end=': ')
        for o in own: o['tris'] = int(o['tris'] * min(1, k)) if o['tris'] > 60 else o['tris']
        budget(g, SHARE[m])
    for o in parts:
        if 'sharp_edge' in o.data.attributes: o.data.attributes.remove(o.data.attributes['sharp_edge'])                    # the crisp edges are in the maps, the game mesh is smooth
    bake_ao(parts, 32, .28, skip=('glow', 'aura'))
    if prev: preview(prev, ((20, 1.0, 4.2, None), (-30, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    import gemi_paint; bake.POST = gemi_paint.painter(parts, x); return finish(parts, x.rig, out)
