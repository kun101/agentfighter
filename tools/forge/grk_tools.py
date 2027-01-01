"""Small tools for Grokium's modules: turned and woven grids, cloth that is pulled tight or calmed, colours, and the coat's rest shape."""
from core import *
import core, plates
import scipy.sparse as sps, scipy.spatial as sl
from scipy.interpolate import PchipInterpolator
from plates import Round, Pipe, Ray, Flat, Ball, over, plate, hull, loft, sleeve, bolt, light, lamp, groove, panel as inlay, mark, merge, ribs, pair, rgb, mixc
# ---------------------------------------------------------------- colours, sampled from the picture
HEX = dict(shell='#07090B', steel='#8E979E', dark='#3B4146', silver='#D5DBDE', gun='#565D63', brass='#6E5836', coat='#202429', lining='#3E4145', grey='#B5B3B0', pipe='#A9ADB0', gi='#1B1D20', band='#2B2D31', pants='#1F2226', lea='#202226', rub='#121416', belt='#B4B0A9', boot='#1E1F21', sole='#3A3733', ice='#DDFBFF', halo='#7FD8E6')
C = {k: hexc(v) for k, v in HEX.items()}
def c_(q): return C[q] if isinstance(q, str) and q in C else rgb(q)
def dye(o, mat, c='grey', var=.0, s=18, seed=0):
    """Paints a part in one colour with soft clouds of lighter and darker."""
    c = np.array(c_(c)); paint(o, mat)
    if var: tint(o, np.clip(1 + var * 2 * nz(co(o), s, seed, 3), .3, 2)[:, None] * c)
    else: tint(o, np.tile(c, (len(o.data.vertices), 1)))
    return o
def late(lo, hi):
    """hi becomes the full-detail twin of lo, which keeps its own triangle count."""
    hi.hide_render = True; hi.hide_set(True); hi.name = 'hi_' + lo.name; lo['hi'] = hi.name; return lo

def grid(name, P, shut=False, out=None):
    """Mesh from points [rows, cols, 3]. shut joins the last column to the first; out = a point the faces look away from."""
    r, c = P.shape[:2]; i, j = np.meshgrid(np.arange(c if shut else c - 1), np.arange(r - 1)); a, b = j * c + i, j * c + (i + 1) % c; o = core._mesh(name, P.reshape(-1, 3), np.stack([a, b, b + c, a + c], -1).reshape(-1, 4))
    if out is not None and ((co(o) - np.array(tuple(out))) * normals(o)).sum(1).mean() < 0: o.data.flip_normals()
    return o
def turned(name, prof, seg, m, loop=False, squash=(1, 1)):
    """Lathe work: prof = [(radius, height), ...] round the Z axis of matrix m. loop closes the profile."""
    q = np.array(list(prof) + ([prof[0]] if loop else [])); a = np.arange(seg) * 2 * math.pi / seg; P = np.stack([q[:, :1] * np.cos(a) * squash[0], q[:, :1] * np.sin(a) * squash[1], np.repeat(q[:, 1:], seg, 1)], -1); m = np.array(m); mid = q.mean(0)
    i, j = np.meshgrid(np.arange(seg), np.arange(len(q) - 1)); t, b = j * seg + i, j * seg + (i + 1) % seg; o = core._mesh(name, P.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3], np.stack([t, b, b + seg, t + seg], -1).reshape(-1, 4)); c = P.reshape(-1, 3); r = np.hypot(c[:, 0], c[:, 1]); n = normals(o) @ m[:3, :3]
    away = (c[:, 0] * n[:, 0] + c[:, 1] * n[:, 1]) / np.maximum(r, 1e-9) * ((r - mid[0]) if loop else 1) + n[:, 2] * ((c[:, 2] - mid[1]) if loop else .5)
    if away.sum() < 0: o.data.flip_normals()
    return o
def nz(P, k, seed=0., octv=1):
    """Smooth noise, -1..1, for many points."""
    return np.array([noise.fractal(V(p), 1., 2., octv) if octv > 1 else noise.noise(V(p)) for p in (np.asarray(P).reshape(-1, 3) * k + seed * 7.31).tolist()])
def tint(o, c):
    """Linear vertex colour from an array (n,) or (n, 3)."""
    c = np.asarray(c, dtype=float); a = np.ones((len(o.data.vertices), 4)); a[:, :3] = c if c.ndim == 2 else c[:, None]; o.data.color_attributes['Col'].data.foreach_set('color', a.ravel()); return o
def links(o):
    """Averaging matrix: each vertex to the mean of its neighbours, along the edge only where the cloth ends, so smoothing never shortens it."""
    e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); n = len(o.data.vertices); le = np.empty(len(o.data.loops), dtype=int); o.data.loops.foreach_get('edge_index', le); rim = np.bincount(le, minlength=len(e)) == 1; on = np.zeros(n, bool); on[e[rim].ravel()] = True; i, j = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; ok = np.r_[rim, rim] | ~on[i]; A = sps.coo_matrix((np.ones(ok.sum()), (i[ok], j[ok])), (n, n)).tocsr(); return sps.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
def stretch(o, body, gap, rounds=14, hold=None):
    """Pulls cloth taut over the body: it bridges hollows (between the chest muscles, under the ribs) as woven cloth does. gap(P) = least distance to the skin."""
    A = links(o); k = skin_of(body); P = co(o); P0 = P.copy(); H = np.zeros(len(P)) if hold is None else hold(P); g = gap(P)
    for _ in range(rounds):
        for _ in range(4): P = P + (A @ P - P) * .6 * (1 - H)[:, None]
        q, n = k.near(P); d = ((P - q) * n).sum(1); P += n * np.maximum(g - d, 0)[:, None]
    set_co(o, P); return o
def calm(o, pts, r, rounds=40):
    """Cloth stiffened by what is sewn on it: folds die out within r of the points."""
    P = co(o); d = sl.cKDTree(core._arr(pts)).query(P)[0]; k = smoothstep(r * 1.9, r, d)[:, None]; A = links(o)
    for _ in range(rounds): P = P + (A @ P - P) * .6 * k
    set_co(o, P); return o
def lip(o, loop, c, k=.74, up=.03):
    """Turns an open end inwards so nobody looks into an empty sleeve or leg: a ring of faces from the edge towards the axis point c, `up` metres inside. up is a vector."""
    bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); T = sl.cKDTree(core._arr(loop)); E = [e for e in bm.edges if e.is_boundary and T.query(tuple(e.verts[0].co))[0] < .004 and T.query(tuple(e.verts[1].co))[0] < .004]
    for q in (k ** .5, k): r = bmesh.ops.extrude_edge_only(bm, edges=E); F = [f for f in r['geom'] if isinstance(f, bmesh.types.BMFace)]; E = [e for e in r['geom'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]; [setattr(v, 'co', V(c) + (v.co - V(c)) * k ** .5 + V(up) * .5) for v in {v for e in E for v in e.verts}]; [f.normal_update() for f in F]; [f.normal_flip() for f in F if f.normal.dot(V(up)) > 0]
    bm.to_mesh(o.data); bm.free(); o.data.update(); o.data.shade_smooth(); return o
def untangle(o, body, lim=.0):
    """Irons out cloth that the simulation turned inside out (its outside facing the skin)."""
    A = links(o); k = skin_of(body); N0 = 0
    for _ in range(5):
        P = co(o); bad = ((k.near(P)[1] * normals(o)).sum(1) < lim).astype(float); N0 = N0 or int(bad.sum())
        if not bad.any(): break
        for _ in range(5): bad = np.maximum(bad, np.minimum(1, (A @ bad) * 3))
        for _ in range(25): P = P + (A @ P - P) * .6 * bad[:, None]
        set_co(o, P)
    print('untangled', o.name, N0, '->', int(((k.near(co(o))[1] * normals(o)).sum(1) < lim).sum())); return o
def sweep(parts, least=1e-10):
    """Drops triangles without area: the atlas cannot flatten them."""
    for o in parts:
        bm = bmesh.new(); bm.from_mesh(o.data); g = [f for f in bm.faces if not f.calc_area() > least]
        if g: print('swept', o.name, len(g)); bmesh.ops.delete(bm, geom=g, context='FACES'); bm.to_mesh(o.data); o.data.update()
        bm.free()
def spread(o, pts, r, rounds=60):
    """Blends bone weights widely near points, so an armpit opens like a gusset and not like a tear."""
    nm, W = weights_of(o); d = sl.cKDTree(core._arr(pts)).query(co(o))[0]; k = smoothstep(r * 1.9, r, d)[:, None]; A = links(o)
    for _ in range(rounds): W = W + (A @ W - W) * .6 * k
    return set_weights(o, nm, W)
def zone(o, mat, pick):
    """Another material on the faces of the full-detail twin where pick(centres, normals) is true."""
    def run(q):
        me = q.data; n = len(me.polygons); c = np.empty(n * 3); m = np.empty(n * 3); me.polygons.foreach_get('center', c); me.polygons.foreach_get('normal', m); ix = np.empty(n, dtype=np.int32); me.polygons.foreach_get('material_index', ix); me.materials.append(mat); ix[pick(c.reshape(-1, 3), m.reshape(-1, 3))] = len(me.materials) - 1; me.polygons.foreach_set('material_index', ix)
    return later(o, run)
def clip(l, lo, hi): return [p for p in l if lo < p[2] < hi]
# ---------------------------------------------------------------- cloth and leather laid on a turned surface
def curve(pts, n):
    """n even points on a smooth line through pts (any dimension)."""
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0) * ((.0028, 1) if P.shape[1] == 2 else 1), axis=1))]; t = np.linspace(0, d[-1], n); return np.stack([PchipInterpolator(d, P[:, k])(t) for k in range(P.shape[1])], 1)
def lay_on(on, A, B, n, cross, lift, name='laid', late_=None):
    """A strip between two edges A and B, lists of (u, v) on the surface `on`. cross = places across 0..1, lift(t along, s across) -> metres above. Returns the mesh; row = along, column = across."""
    a, b = curve(A, n), curve(B, n); s = np.asarray(cross); T = np.linspace(0, 1, n); P = np.zeros((n, len(s), 3))
    for i in range(n):
        for j, q in enumerate(s): uv = a[i] * (1 - q) + b[i] * q; P[i, j] = on.at(uv[0], uv[1], lift(T[i], q))[0]
    o = grid(name, P); mid = on.at(*((a[n // 2] + b[n // 2]) / 2))[1]; f = o.data.polygons[(n // 2) * (len(s) - 1) + len(s) // 2]; (f.normal.dot(mid) < 0) and o.data.flip_normals(); return o
def across(n, edge=.06): return np.r_[0, edge, np.linspace(edge, 1 - edge, max(n - 2, 2))[1:-1], 1 - edge, 1]
def rim_lift(h, sink=.003, e=.06): return lambda t, q: h - (h + sink) * (1 - min(1, min(q, 1 - q) / e)) ** 2
def cloth_strip(on, A, B, mat, col, h=.004, n=16, m=5, name='strip', fine=None, e=.06, sink=.003, var=.05, wave=None):
    """Two meshes of one strip: a plain one for the game and a fine one for the maps. fine(t, q) -> extra height in the fine one; col may be a function of (t, q) arrays."""
    L = rim_lift(h, sink, e); W = wave or (lambda t, q: 0.); lo = lay_on(on, A, B, n, across(m, e), lambda t, q: L(t, q) + W(t, q), name); mf = max(33, m * 6); nf = max(60, n * 4); cr = across(mf, .02); hi = lay_on(on, A, B, nf, cr, lambda t, q: L(t, q) + W(t, q) + (fine(t, q) if fine else 0) * min(1, min(q, 1 - q) / e), name)
    for o, k, c in ((lo, n, across(m, e)), (hi, nf, cr)):
        T, Q = np.meshgrid(np.linspace(0, 1, k), c, indexing='ij'); paint(o, mat); b = col(T.ravel(), Q.ravel()) if callable(col) else np.array(c_(col))[None]; tint(o, b * np.clip(1 + var * 2 * nz(co(o), 22, 1, 3), .4, 1.8)[:, None])
    lo['tris'] = 2 * (n - 1) * (len(across(m, e)) - 1); return late(lo, hi)
def like(src, *obs, sm=1):
    for o in obs: weights_like(src, o, sm)
    return obs
class Dome(plates.On):
    """A shoulder cap as seen by its lames: u = degrees over the top (0 up, 90 out, 180 down), v = degrees round to the front (+) or back (-). radii: across, front-back, up."""
    def __init__(s, c, radii, side=1, tilt=0.): s.c = V(c); s.R = radii; s.s = side; s.t = tilt; m = sum(radii) / 3 * D2R; s.k = (m, m)
    def dirn(s, u, v): a, b = (u + s.t) * D2R, v * D2R; return V((s.s * math.sin(a) * math.cos(b), -math.sin(b), math.cos(a) * math.cos(b)))
    def p(s, u, v): d = s.dirn(u, v); return s.c + V((d.x * s.R[0], d.y * s.R[1], d.z * s.R[2]))
    def out(s, u, v): return s.dirn(u, v)
def cordon(o, pts, mat, r=.002, col='pipe', k=1.):
    """Piping in one colour, sunk between two dark grooves."""
    core.contact(o, pts, 2 * r + .0012, .45, .0025); X = np.sin(np.linspace(-1, 1, 11) * math.pi / 2) * r; return core.strip(o, pts, X, lambda s, x: np.sqrt(np.maximum(r * r - x * x, 0)) - .0002, mat, lambda s, x: np.interp(abs(x) / r, [0, .7, 1], [1, .95, .6]), name='pipe', color=tuple(np.array(c_(col)) * k))
