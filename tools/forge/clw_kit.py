"""Clawdius, the shared kit: colours, materials, cloth made on grids, metal pieces made on grids, stitches. Every piece is a cheap game mesh with its own full-detail twin.
Grids are arrays (rows, cols, 3) in metres, so each point keeps its place along and across the cloth."""
from core import *
from core import _mesh, _unit, _arr
import plates as PL
from plates import vnoise, Round, Ray, Ball, Flat
from types import SimpleNamespace
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d
from scipy.interpolate import PchipInterpolator
pi = math.pi
# ---------------------------------------------------------------- colours sampled from the picture
HEX = dict(coal='#352D26', coalw='#7C644A', soot='#1E1B18', scarf='#3C3228', mask='#2B231D', rust='#853E24', rustd='#552616', rustl='#A65833', coat='#4E2C1E', coatl='#633A27', char='#241A15', black='#232120', brown='#5A3422', brownl='#8A5A3A', leather='#3A2C24', rope='#8A6B45', ropel='#B8966A',
    copper='#87523A', copperd='#4E2A1B', copperl='#D9A07A', bronze='#846A55', bronzel='#B49A84', bronzed='#37291F', brass='#A07A4A', steel='#7C756E', skin='#8A583C', skind='#3E2216', nail='#A87A5E', trous='#302821', trousw='#5E4E3E', dirt='#4A3B2E')
C = {k: np.array(hexc(v)) for k, v in HEX.items()}
def mixa(a, b, t): a = C[a] if isinstance(a, str) else np.asarray(a); b = C[b] if isinstance(b, str) else np.asarray(b); t = np.asarray(t, float)[..., None]; return a * (1 - t) + b * t
def fb(P, s, octv=3, seed=0, gain=.55):
    """Smooth noise -1..1 (about) for points of any shape."""
    S = np.shape(P)[:-1]; p = np.asarray(P, float).reshape(-1, 3) * s + 50.; out = np.zeros(len(p)); a = 1.; t = 0.
    for i in range(octv): out += a * (2 * vnoise(p * 2 ** i + 7.3 * i, seed + i) - 1); t += a * a; a *= gain
    return (out / math.sqrt(t) * 1.5).reshape(S)
def materials():
    W = (1, 1, 1); M = dict(dark=material('dark_canvas', W, .86), soft=material('wrap_linen', W, .88), rust=material('main_linen', W, .86), hide=material('hide_leather', W, .55), rope=material('rope_rope', W, .85), copper=material('copper_metal', W, .46, 1), bronze=material('trim_metal', W, .38, 1),
        skin=material('face_flesh', W, .50), eye=material('face_eye', W, .07), hair=material('face_hair', C['soot'] * .6, .6)); S = bake.SURFACES; r = bake.recipe
    S['dark_canvas'] = dict(r('dark_canvas'), tint=.07, wear=.75, dip=.45, dirt=.5); S['wrap_linen'] = dict(r('wrap_linen'), tint=.08, wear=.7, dip=.5, dirt=.3); S['main_linen'] = dict(r('main_linen'), tint=.10, wear=.8, dip=.48, dirt=.7)
    S['hide_leather'] = dict(r('hide_leather'), wear=1.1, dip=.5, dirt=.35); S['copper_metal'] = dict(r('copper_metal'), noise=[(90, .10, .10, .16), (22, .05, .16, .20), (6, 0, .14, .16)], wear=.9, dip=.6, scratch=.10); S['trim_metal'] = dict(r('trim_metal'), wear=.9, dip=.65, scratch=.10)
    S['face_flesh'] = dict(noise=[(260, .05, .05, .06), (60, .02, .06, .08), (9, 0, .06, .06)], dip=.25); S['face_hair'] = S['face_eye'] = dict(noise=[], dip=0); return M
# ---------------------------------------------------------------- grids
def quads(rows, cols, closed):
    i, j = np.meshgrid(np.arange(cols if closed else cols - 1), np.arange(rows - 1)); k = (i + 1) % cols; return np.stack([j * cols + i, j * cols + k, (j + 1) * cols + k, (j + 1) * cols + i], -1).reshape(-1, 4)
def gridded(name, P, closed=False): r, c = P.shape[:2]; return _mesh(name, P.reshape(-1, 3), quads(r, c, closed))
def gnorm(P, closed=False):
    Q = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if closed else P; n = _unit(np.cross(np.gradient(Q, axis=1), np.gradient(Q, axis=0))); return n[:, 1:-1] if closed else n
def regrid(A, rows, cols, closed=False, order=3):
    """Smooth resampling of a grid of points."""
    r, c = A.shape[:2]; pad = 4 if closed else 0; A = np.concatenate([A[:, -pad:], A, A[:, :pad]], 1) if pad else A; u = np.arange(cols) / cols * c + pad if closed else np.linspace(0, c - 1, cols); q = np.stack(np.meshgrid(np.linspace(0, r - 1, rows), u, indexing='ij'))
    return np.stack([map_coordinates(A[..., k], q, order=order, mode='nearest') for k in range(A.shape[2])], -1)
def keys(K, rows, cols, ease=1):
    """A surface through a small table of key points (spline both ways, no overshoot)."""
    K = np.asarray(K, float); r, c = K.shape[:2]; A = PchipInterpolator(np.arange(r), K, axis=0)(np.linspace(0, r - 1, rows)); A = PchipInterpolator(np.arange(c), A, axis=1)(np.linspace(0, c - 1, cols)); return np.stack([gaussian_filter(A[..., k], (rows / r * .22, cols / c * .22), mode='nearest') for k in range(3)], -1) if ease else A
def metric(P):
    """Distances in metres along the rows (S, down) and along the columns (U, across), from the middle of the grid's first row and column."""
    d = np.linalg.norm(np.diff(P, axis=0), axis=2); S = np.vstack([np.zeros(P.shape[1]), np.cumsum(d, 0)]); d = np.linalg.norm(np.diff(P, axis=1), axis=2); U = np.hstack([np.zeros((P.shape[0], 1)), np.cumsum(d, 1)]); return S, U
def setcol(o, mat, col):
    """Linear colours per vertex (n, 3) or one colour."""
    paint(o, mat); n = len(o.data.vertices); c = np.ones((n, 4)); c[:, :3] = np.clip(np.broadcast_to(C[col] if isinstance(col, str) else col, (n, 3)), 0, 1); o.data.color_attributes['Col'].data.foreach_set('color', c.astype(np.float32).ravel()); return o
def setpair(lo, hi): hi.name = 'hi_' + lo.name; hi.hide_render = True; hi.hide_set(True); lo['hi'] = hi.name; return lo
from scipy.ndimage import binary_opening, label
def sheet_of(name, P, col, mat, lo=(12, 12), closed=False, t=.003, hole=None, tris=None, out=None, inner=.5, soft=.45, texel=1.):
    """Cloth from a grid. col = colours (rows, cols, 3). lo = rows and columns of the game mesh, or tris with a hole mask (one bool per face: cut away). t = thickness, out = a point the outside looks away from (or a direction function), inner = how dark the inside is."""
    r, c = P.shape[:2]; col = np.broadcast_to(C[col] if isinstance(col, str) else col, (r, c, 3))
    def dress(o, colour):
        n = len(o.data.vertices); m = normals(o)
        if out is not None:
            d = out(co(o)) if callable(out) else co(o) - np.array(out)
            if (m * d).sum() < 0: o.data.flip_normals()
        if t: solidify(o, t, 0.)
        q = (1, 1, 1) if colour is None else np.vstack([colour, colour * inner]) if t else colour; return setcol(o, mat, q)
    hi = gridded(name, P, closed); colour = col.reshape(-1, 3).copy()
    if hole is not None:
        keep = binary_opening(np.pad(~np.asarray(hole, bool), 1, mode='edge'), np.ones((2, 2)))[1:-1, 1:-1]; lb, nl = label(keep); hole = lb != 1 + np.argmax(np.bincount(lb.ravel())[1:])     # one clean piece: no loose specks, no corners that only touch
        bm = bmesh.new(); bm.from_mesh(hi.data); bm.faces.ensure_lookup_table(); l = bm.verts.layers.int.new('ix'); [v.__setitem__(l, v.index) for v in bm.verts]; bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(hole.reshape(-1))], context='FACES'); ix = np.array([v[l] for v in bm.verts]); bm.verts.layers.int.remove(l); bm.to_mesh(hi.data); bm.free(); hi.data.shade_smooth(); colour = colour[ix]
    if hole is not None: low = dup(hi, name); k = (tris or 800) / (2. if t else 1.) / 2 / len(low.data.polygons); decimate(low, min(1, k * 1.)); dress(low, None)
    else: R = np.stack([gaussian_filter1d(gaussian_filter1d(P[..., k], r / lo[0] * soft, axis=0, mode='nearest'), c / lo[1] * soft, axis=1, mode='wrap' if closed else 'nearest') for k in range(3)], -1) if soft else P; R[0], R[-1] = gaussian_filter1d(P[0], c / lo[1] * soft, axis=0, mode='wrap' if closed else 'nearest'), gaussian_filter1d(P[-1], c / lo[1] * soft, axis=0, mode='wrap' if closed else 'nearest'); low = dress(gridded(name, regrid(R, *lo, closed, 1), closed), None)
    dress(hi, colour); low['tris'] = tris or 99999; low['texel'] = texel; return setpair(low, hi)
def tube_of(name, pts, ra, rb, mat, N=None, lo=(12, 8), hi=(200, 40), closed=False, k=2., fn=None, col=(1, 1, 1), cap=True, texel=1., twist=0.):
    """A rope, band, blade or roll along points: half-widths ra (along N) and rb (across), k > 2 squares the section, k = 1 makes it a diamond. fn(s metres, phi, t 0..1) -> (height, colour (…,3) or tone) adds detail to the twin."""
    def make(n, m, det):
        P = _arr(spline(pts, n)) if not closed else _loop(pts, n); T = _unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else _unit(np.gradient(P, axis=0)); t = np.arange(n) / n if closed else np.linspace(0, 1, n)
        nn = N(t, P) if callable(N) else np.broadcast_to(np.array(N if N is not None else (0, 0, 1), float), (n, 3)); nn = _unit(nn - T * (nn * T).sum(1, keepdims=True)); B = np.cross(T, nn); a, b = [(f(t) if callable(f) else np.interp(t, np.linspace(0, 1, len(f)), f) if hasattr(f, '__len__') else np.full(n, f))[:, None] for f in (ra, rb)]
        ph = np.arange(m) / m * 2 * pi; F = ph[None] + twist * t[:, None]; c, s = np.cos(F), np.sin(F); e = 2 / k; c, s = np.sign(c) * abs(c) ** e, np.sign(s) * abs(s) ** e; off = nn[:, None] * (a * c)[..., None] + B[:, None] * (b * s)[..., None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; colr = np.broadcast_to(C[col] if isinstance(col, str) else np.asarray(col, float), (n, m, 3))
        if det and fn:
            h, tone = fn(np.broadcast_to(L[:, None], (n, m)), F, np.broadcast_to(t[:, None], (n, m))); nr = _unit(nn[:, None] * (c / np.maximum(a, 1e-4))[..., None] + B[:, None] * (s / np.maximum(b, 1e-4))[..., None]); off = off + nr * h[..., None]; tone = np.asarray(tone); colr = colr * (tone[..., None] if tone.ndim == 2 else tone)
        Q = P[:, None] + off; f = quads(n, m, True)
        if closed: f = np.concatenate([f, np.stack([(n - 1) * m + np.arange(m), (n - 1) * m + (np.arange(m) + 1) % m, (np.arange(m) + 1) % m, np.arange(m)], 1)])
        Q = Q.reshape(-1, 3); cc = colr.reshape(-1, 3)
        if cap and not closed: q0, q1 = len(Q), len(Q) + 1; Q = np.vstack([Q, P[:1], P[-1:]]); cc = np.vstack([cc, cc[:1], cc[-1:]]); i = np.arange(m); j = (i + 1) % m; f = np.vstack([f, np.stack([np.full(m, q0), j, i, i], 1), np.stack([np.full(m, q1), (n - 1) * m + i, (n - 1) * m + j, (n - 1) * m + j], 1)])
        v = [tuple(dict.fromkeys(x)) for x in f.tolist()] if cap and not closed else None; o = from_data(name, [tuple(x) for x in Q], v) if v else _mesh(name, Q, f); ax = np.repeat(P, m, 0); g = normals(o)[:n * m]; (g * (Q[:n * m] - ax)).sum() < 0 and o.data.flip_normals(); return setcol(o, mat, cc)
    l, h = make(*lo, False), make(*hi, True); l['tris'] = 99999; l['texel'] = texel; return setpair(l, h)
def _loop(pts, n):
    P = _arr(pts); P = P[:-1] if np.linalg.norm(P[0] - P[-1]) < 1e-5 else P; m = len(P); Q = np.vstack([P[-3:], P, P[:3]]); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]; f = PchipInterpolator(d, Q, axis=0); q = f(np.linspace(d[3], d[3 + m], 400, endpoint=False)); q = gaussian_filter1d(q, 2, axis=0, mode='wrap'); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.vstack([q, q[:1]]), axis=0), axis=1))]; x = np.arange(n) / n * s[-1]; q = np.vstack([q, q[:1]]); return np.stack([np.interp(x, s, q[:, i]) for i in range(3)], 1)
def capsules(name, A, B, r, mat, col, m=6):
    """Many little stitches at once: capsules from A[i] to B[i]."""
    A, B = np.atleast_2d(A), np.atleast_2d(B); n = len(A); T = _unit(B - A); u = np.where(abs(T[:, 2:]) < .9, (0., 0., 1.), (1., 0., 0.)); X = _unit(np.cross(T, u)); Y = np.cross(T, X); tt = np.array([-.02, .12, .5, .88, 1.02]); rr = np.array([.25, .85, 1., .85, .25]); ph = np.arange(m) / m * 2 * pi; r = np.broadcast_to(r, n)
    P = A[:, None, None] + (B - A)[:, None, None] * tt[None, :, None, None] + (X[:, None, None] * np.cos(ph)[None, None, :, None] + Y[:, None, None] * np.sin(ph)[None, None, :, None]) * (rr[None, :, None, None] * r[:, None, None, None]); f = quads(5, m, True); F = (f[None] + (np.arange(n) * 5 * m)[:, None, None]).reshape(-1, 4); o = _mesh(name, P.reshape(-1, 3), F); g = normals(o); ctr = (A[:, None] + (B - A)[:, None] * tt[None, :, None]).repeat(m, 1).reshape(-1, 3)
    (g * (co(o) - ctr)).sum() < 0 and o.data.flip_normals(); return setcol(o, mat, np.repeat(np.broadcast_to(C[col] if isinstance(col, str) else col, (n, 3)), 5 * m, 0))
def at(P, r, c):
    """Points of a grid at fractional row and column (0..1 each)."""
    r, c = np.broadcast_arrays(np.asarray(r, float), np.asarray(c, float)); q = [np.clip(np.asarray(r, float), 0, 1) * (P.shape[0] - 1), np.clip(np.asarray(c, float), 0, 1) * (P.shape[1] - 1)]; return np.stack([map_coordinates(P[..., k], [np.atleast_1d(x) for x in q], order=1, mode='nearest').reshape(r.shape) for k in range(P.shape[2])], -1)
def stitches(P, N, rc, mat, col, pitch=.009, length=.0055, r=.0009, slant=0., across=False, jitter=.25, seed=1, lift=.0006):
    """Hand stitches along a line of (row, col) fractions on a grid."""
    rn = np.random.RandomState(seed); rc = np.array(rc, float); q = np.stack([np.interp(np.linspace(0, 1, 600), np.linspace(0, 1, len(rc)), rc[:, i]) for i in (0, 1)], 1); X = at(P, q[:, 0], q[:, 1]); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(X, axis=0), axis=1))]; n = int(s[-1] / pitch); x = (np.arange(n) + .5 + rn.uniform(-jitter, jitter, n)) * pitch
    g = lambda x: np.stack([np.interp(x, s, X[:, i]) for i in range(3)], 1); nn = at(N, *[np.interp(x, s, q[:, i]) for i in (0, 1)]); T = _unit(g(x + .002) - g(x - .002)); S = np.cross(nn, T); c = g(x) + nn * lift; d = (S if across else T) * length / 2 + (T if across else S) * (slant * length / 2 + rn.uniform(-.0006, .0006, n)[:, None]); return capsules('stitch', c - d - nn * .0004, c + d - nn * .0004, r * rn.uniform(.8, 1.15, n), mat, col)
def groove(x, w): return np.exp(-(x / w) ** 2)
def ridgef(x): return 1 - abs(((x) % 1) * 2 - 1)                              # triangle wave 0..1..0
def pleats(x, sharp=.7): return abs(np.sin(pi * x)) ** sharp                   # rounded pleats with sharp valleys
def torn_mask(P, S, L, edge, seed=0, freq=26., amp=.07, holes=0., hz=.1):
    """Which faces of a hanging grid are torn away: below a ragged edge at distance `edge` from the top (array per column or number), long teeth plus small frays, and holes near the edge."""
    U = metric(P)[1]; x = U - U.mean(1, keepdims=True); q = np.stack([x * freq, np.zeros_like(x), np.zeros_like(x) + seed * 3.7], -1); a = fb(q, 1., 2, seed); tooth = np.abs(((x * freq * .55 + .35 * a + seed * .37) % 1) * 2 - 1) ** 1.3; e = edge - amp * (.75 * tooth + .35 * (a + .6) * .5) - .010 * abs(fb(q * 6, 1., 2, seed + 9)); M = S > e
    if holes: h = fb(np.stack([x * 24, S * 15, x * 0 + seed], -1), 1., 2, seed + 4); M |= (h > 1.15 - holes) & (S > edge - amp - hz) & (S < e - .012)
    return (M[:-1, :-1] & M[1:, 1:]) | (M[1:, :-1] & M[:-1, 1:])
def rigid_all(b, *os): [rigid(o, b) for o in os]; return list(os)
def blend(o, a, b, k):
    """Weights between two bones: k(points) = share of b."""
    w = np.clip(k(co(o)), 0, 1); return set_weights(o, [a, b], np.stack([1 - w, w], 1))
# ---------------------------------------------------------------- metal
def armour(name, S, hu, hv, mat, bone, fn=None, lo=(7, 7), hi=None, th=.004, width=None, col='copper', texel=1.3, step=.0016):
    """A forged plate on a grid: S(u, v) -> points, u across -1..1 and v down 0..1 on the plate; width(v) 0..1 narrows it. hu, hv = its size in metres. fn(x, y, d, P) -> (height, colour): x, y metres from the middle / the top, d = metres from the nearest edge. The edge is turned down by th."""
    hi = hi or (int(hv / step), int(hu / step)); w = width or (lambda v: np.ones_like(v))
    def make(r, c, det):
        v = np.linspace(0, 1, r); u = np.linspace(-1, 1, c); Uu, Vv = np.meshgrid(u, v); W = w(Vv); P = S(Uu * W, Vv); N = gnorm(P); x = Uu * W * hu / 2; y = Vv * hv; yy = np.linspace(0, 1, 200); e = np.stack([w(yy) * hu / 2, yy * hv], 1); e = np.vstack([e, e * (-1, 1), np.c_[np.linspace(-1, 1, 60) * w(np.array([0.]))[0] * hu / 2, np.zeros(60)], np.c_[np.linspace(-1, 1, 60) * w(np.array([1.]))[0] * hu / 2, np.full(60, hv)]]); d = cKDTree(e).query(np.stack([x, y], -1))[0]; h, k = (fn(x, y, d, P) if fn else (np.zeros(x.shape), np.broadcast_to(C[col], x.shape + (3,))))
        flip = SIDE(S); N = N * flip; P = P + N * (h if det else np.maximum(gaussian_filter(h, .6), 0))[..., None]
        Q = np.pad(P, ((1, 1), (1, 1), (0, 0)), 'edge'); M = np.pad(N, ((1, 1), (1, 1), (0, 0)), 'edge'); m = np.ones(Q.shape[:2], bool); m[1:-1, 1:-1] = False; Q[m] -= M[m] * th; K = np.pad(k, ((1, 1), (1, 1), (0, 0)), 'edge'); o = gridded(name, Q); i = Q.shape[0] // 2 * Q.shape[1] + Q.shape[1] // 2; (normals(o) * M.reshape(-1, 3)).sum() < 0 and o.data.flip_normals(); return setcol(o, mat, K.reshape(-1, 3))
    l, h = make(*lo, False), make(*hi, True); l['tris'] = 99999; l['texel'] = texel; l['nocull'] = 1; rigid(l, bone); return setpair(l, h)
_SIDE = {}
def SIDE(S):
    """+1 when the grid normal of S points outwards: S.out(u, v) gives the outward direction, or else S is taken to be right."""
    if not hasattr(S, 'out'): return 1
    u, v = np.meshgrid(np.linspace(-.5, .5, 5), np.linspace(.2, .8, 5)); return 1 if (gnorm(S(u, v)) * S.out(u, v)).sum() > 0 else -1
class On:
    """Turns a surface of plates.py (u, v) -> point into an array function for armour(): u = u0 + du * x, v = v0 + dv * y, lift metres above it."""
    def __init__(s, q, u0, du, v0, dv, lift=.006, bow=None): s.q, s.a, s.l, s.bow = q, (u0, du, v0, dv), lift, bow
    def _u(s, u, v): a = s.a; uu = a[0] + a[1] * u; vv = a[2] + a[3] * v; return (uu + (s.bow(u, v)[0] if s.bow else 0), vv + (s.bow(u, v)[1] if s.bow else 0))
    def __call__(s, u, v):
        uu, vv = s._u(u, v); L = s.l(u, v) if callable(s.l) else np.full(np.shape(u), s.l); return np.array([tuple(s.q.p(a, b) + s.q.out(a, b) * l) for a, b, l in zip(uu.ravel(), vv.ravel(), L.ravel())]).reshape(*np.shape(u), 3)
    def out(s, u, v): uu, vv = s._u(u, v); return np.array([tuple(s.q.out(a, b)) for a, b in zip(uu.ravel(), vv.ravel())]).reshape(*np.shape(u), 3)
def rivets(P, N, r, mat, bone=None, col='copperl', h=.55):
    """Domed rivet heads as extras: points, normals."""
    out = []
    for p, n in zip(np.atleast_2d(P), np.atleast_2d(N)): out.append(setcol(PL._lathe('rivet', V(p), V(n), [(r, -.001), (r, r * .15), (r * .86, r * h * .7), (r * .5, r * h), (0, r * h * 1.08)], 14, mat, (1, 1, 1)), mat, col))
    return join('rivets', out) if len(out) > 1 else out[0]
def hammered(P, s=.011, d=.0007, seed=0):
    """The dents of a hammer: shallow overlapping bowls about s apart. Returns a height <= 0."""
    p = P.reshape(-1, 3); lo = p.min(0) - s; n = max(8, int(np.prod(np.minimum((p.max(0) - lo) / s + 1, 60)) * .35)); n = min(n, 6000); rn = np.random.RandomState(seed); q = p[rn.randint(0, len(p), min(len(p), max(12, int(len(p) ** .5 * .0 + area_of(P) / s ** 2 * 1.3))))]; D = cKDTree(q).query(p)[0]; return (-d * np.clip(1 - (D / (s * .75)) ** 2, 0, 1)).reshape(P.shape[:-1])
def area_of(P): a = np.linalg.norm(np.cross(np.diff(P, axis=0)[:, :-1], np.diff(P, axis=1)[:-1]), axis=2); return float(a.sum())
def patina(P, d=None, seed=0, base='copper', dk='copperd', lt='copperl', rim=.004, k=1.):
    """Burnt, rusted metal: dark patches, warm worn places, bright edges (d = distance from the edge)."""
    a = fb(P, 28, 4, seed); b = fb(P, 9, 3, seed + 5); c = mixa(base, dk, np.clip(.30 + .55 * a + .35 * b, 0, .92) * k); c = mixa(c, lt, np.clip(.55 * fb(P, 16, 3, seed + 11) - .18, 0, .55)); c = c * (1 + .18 * fb(P, 120, 2, seed + 3))[..., None]
    if d is not None: e = np.exp(-(d / rim) ** 2) * np.clip(.65 + .6 * fb(P, 60, 2, seed + 7), 0, 1); c = mixa(c, lt, .85 * e)
    return np.clip(c, .008, .95)
__all__ = [n for n in list(globals()) if not n.startswith('__')]
