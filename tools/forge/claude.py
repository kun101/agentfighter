"""Clawdius: hooded mystic. Silhouette = asterisk halo + hood + cloak. 60% cream wool, 30% near-black indigo, 10% burning orange and gold.
One function per garment; each gets the shared kit K (body, joints J, materials M, chains) and returns its parts."""
from core import *
from core import _mesh, _unit, _arr
from types import SimpleNamespace
from scipy.ndimage import map_coordinates, uniform_filter
from scipy.interpolate import PchipInterpolator

# ---------------------------------------------------------------- helpers for cloth made on a grid: P is (rows, cols, 3), so every vertex keeps its (u, v)
def quads(rows, cols, closed):
    i, j = np.meshgrid(np.arange(cols if closed else cols - 1), np.arange(rows - 1)); k = (i + 1) % cols; return np.stack([j * cols + i, j * cols + k, (j + 1) * cols + k, (j + 1) * cols + i], -1).reshape(-1, 4)
def gridded(name, P, closed=False): r, c = P.shape[:2]; return _mesh(name, P.reshape(-1, 3), quads(r, c, closed))
def grid_normals(P, closed=False):
    Q = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if closed else P; a = np.gradient(Q, axis=1); b = np.gradient(Q, axis=0); n = _unit(np.cross(a, b)); return n[:, 1:-1] if closed else n
def regrid(A, rows, cols, closed=False, order=3):
    """Smooth resampling of a grid of points or weights."""
    r, c = A.shape[:2]; pad = 4 if closed else 0; A = np.concatenate([A[:, -pad:], A, A[:, :pad]], 1) if pad else A; u = np.arange(cols) / cols * c + pad if closed else np.linspace(0, c - 1, cols); q = np.stack(np.meshgrid(np.linspace(0, r - 1, rows), u, indexing='ij'))
    return np.stack([map_coordinates(A[..., k], q, order=order, mode='nearest') for k in range(A.shape[2])], -1)
def hum(P, s, octv=3, seed=0.): return np.array([noise.fractal((x * s + seed, y * s, z * s), 1., 2., octv) for x, y, z in P.reshape(-1, 3).tolist()]).reshape(P.shape[:-1])
def press(P, N, lines, steep=.35):
    """Presses folds into a grid along 3D lines [(points, width, depth)]: a ridge with a valley on each side, one flank steeper, tapering out. Where folds meet the stronger wins."""
    X, n = P.reshape(-1, 3), N.reshape(-1, 3); D, K = np.zeros(len(X)), np.zeros(len(X))
    for i, (pts, w, d) in enumerate(lines):
        q = _arr(spline(pts, 60)); T = _unit(np.gradient(q, axis=0)); dist, j = cKDTree(q).query(X, distance_upper_bound=w * 4); m = np.where(dist < w * 4)[0]
        if not len(m): continue
        j = j[m]; e = X[m] - q[j]; B = np.cross(n[m], T[j]); s = (e * B).sum(1); over = (e * T[j]).sum(1); t = j / 59.; a = w * (1 - .35 * t) * (1 + .18 * np.sin(t * 9 + i)); s = s * np.where((s > 0) == (i % 2 == 0), 1 + steep, 1 - .4 * steep)
        h = d * np.sin(math.pi * np.clip(t * .94 + .05, 0, 1)) ** .65 * np.exp(-(over / .02) ** 2) * (np.exp(-abs(s / a) ** 1.5) - .5 * np.exp(-((abs(s) - 1.7 * a) / (.9 * a)) ** 2)); k = h * h + 1e-12; D[m] += h * k; K[m] += k
    return P + N * (D / np.maximum(K, 1e-12)).reshape(P.shape[:2])[..., None]
def thick(name, P, closed, t, offset=0.):
    """Grid cloth with real thickness. Vertex k of the outer face has its twin on the inner face at k + n."""
    o = gridded(name, P, closed); n = len(o.data.vertices); solidify(o, t, offset); q = co(o); assert len(q) == 2 * n
    if ((q[:n] - q[n:]) * grid_normals(P, closed).reshape(-1, 3)).sum() < 0: print('!! inner face first', name)
    return o, n
def tint(o, mat, C): paint(o, mat); at = o.data.color_attributes['Col']; at.data.foreach_set('color', np.c_[C.reshape(-1, 3), np.ones(len(C.reshape(-1, 3)))].astype(np.float32).ravel()); return o
def ratio(a, b): return np.array(a) / np.array(b)                               # vertex colour that turns material colour b into colour a
def loft(name, P, N, ra, rb, m, closed=False, fn=None, k=2.):
    """Tube along P with half-widths ra (along N) and rb (across). fn(s, phi, turn) -> (height, tone) adds detail; k > 2 squares the section. Returns the object and its tone."""
    P = np.asarray(P, float); n = len(P); T = _unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else _unit(np.gradient(P, axis=0)); N = _unit(N - T * (N * T).sum(1, keepdims=True)); B = np.cross(T, N); ph = np.arange(m) / m * 2 * math.pi
    c, s = np.cos(ph), np.sin(ph); e = 2 / k; c, s = np.sign(c) * abs(c) ** e, np.sign(s) * abs(s) ** e; ra, rb = np.broadcast_to(ra, n)[:, None], np.broadcast_to(rb, n)[:, None]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; off = N[:, None] * (ra * c)[..., None] + B[:, None] * (rb * s)[..., None]; h, tone = np.zeros((n, m)), np.ones((n, m))
    if fn: S, F = np.meshgrid(L, ph, indexing='ij'); h, tone = fn(S, F, np.arange(n)[:, None] / (n if closed else n - 1)); nr = _unit(N[:, None] * (c / ra)[..., None] + B[:, None] * (s / rb)[..., None]); off = off + nr * h[..., None]
    Q = P[:, None] + off; f = quads(n, m, True); f = np.concatenate([f, np.stack([(n - 1) * m + np.arange(m), (n - 1) * m + (np.arange(m) + 1) % m, (np.arange(m) + 1) % m, np.arange(m)], 1)]) if closed else f; o = _mesh(name, Q.reshape(-1, 3), f)
    if not closed: bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
    return face_out(o), np.broadcast_to(tone, (n, m)).reshape(-1)
def detailed(low, hi): hi.hide_render = True; hi.hide_set(True); low['hi'] = hi.name; return low   # gives a game part its own hand-made full-detail twin
def part_texel(o, n, out, inn):
    """Atlas share of the outer and the inner face of a thick() cloth."""
    me = o.data; v = np.empty(len(me.loops), dtype=int); me.loops.foreach_get('vertex_index', v); s = np.empty(len(me.polygons), dtype=int); me.polygons.foreach_get('loop_start', s); k = np.empty(len(me.polygons), dtype=int); me.polygons.foreach_get('loop_total', k); inside = np.add.reduceat((v >= n).astype(float), s) / k > .6
    a = me.attributes.new('texel', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.where(inside, inn, out).astype(np.float32))
def grey(t): return np.repeat(np.asarray(t, float).reshape(-1, 1), 3, 1)

# ---------------------------------------------------------------- the shared kit
CREAM, ORANGE = '#DACBAF', '#D9561D'
def start():
    """Body, joints, materials, bones. A shoto build: athletic, slightly longer legs than the sculpt, broad shoulders."""
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .016, .012, .008); F = finger_joints(body, J)
    M = {
        'main': material('main_wool', hexc(CREAM), .88), 'accent': material('accent_knit', hexc(ORANGE), .84), 'satin': material('embroid_satin', hexc(ORANGE), .50), 'thread': material('thread_satin', hexc('#E8B65C'), .46), 'cream2': material('thread_gi', hexc('#E6D9BE'), .8), 'dark': material('dark_canvas', hexc('#2B2838'), .74),
        'suit': material('suit_gi', hexc('#2A2230'), .80), 'sash': material('sash_satin', hexc('#47303F'), .46), 'seamth': material('thread_twill', hexc('#6A6284'), .55), 'hide': material('hide_leather', hexc('#2A2425'), .50), 'gold': material('gold_metal', hexc('#E9BC62'), .26, 1), 'petal': material('petal_enamel', hexc('#F97C22'), .20, .1), 'face': material('face_leather', hexc('#141119'), .56),
        'wrap': material('wrap_linen', hexc('#C6B592'), .92), 'glow': material('glow', (1, 1, 1), 1, 0, hexc('#FFE9C9')), 'core': material('core_glow', hexc('#FF8A33'), 1, 0, hexc('#FF7A22')),
    }
    bake.SURFACES['main_wool'] = dict(bake.recipe('main_wool'), wear=.3, dip=.42, dirt=.7); bake.SURFACES['accent_knit'] = dict(noise=[(60, .1, .10, .10), (8, 0, .12, .10)], wear=.35, dip=.5); bake.SURFACES['face_leather'] = dict(noise=[(140, .10, .14, .22), (22, .1, .16, .20)], wear=.9, dip=.5, scratch=.10)
    # bones: the cloak hangs on three chains so it swings in sections; scarf tail, front fall, tassel, eyes
    cz = [1.36, 1.1, .84, .58, .34]; capes = [dict(name=n, parent='chest', pts=[(x * (1 + (sp - 1) * (i / 4)), .115 + .035 * i, z) for i, z in enumerate(cz)]) for n, x, sp in (('capeL', .13, 1.9), ('capeC', 0, 1), ('capeR', -.13, 1.9))]
    tail = dict(name='scarf', parent='chest', pts=[(.05, .1, 1.44), (.08, .2, 1.36), (.1, .28, 1.22), (.12, .33, 1.05), (.13, .36, .9)]); front = dict(name='knot', parent='chest', pts=[(.055, -.16, 1.37), (.065, -.18, 1.26), (.07, -.185, 1.13)]); tas = dict(name='tassel', parent='hips', pts=[(.12, -.135, .965), (.135, -.15, .87), (.14, -.15, .76)])
    rig = build_rig(J, fingers=F, chains=capes + [tail, front, tas] + eye_bones({'eyeL': (.050, -.168, 1.6), 'eyeR': (-.050, -.168, 1.6)})); auto_weights(body, rig, lambda b: not b.startswith(('cape', 'scarf', 'knot', 'tassel', 'eye')))
    return SimpleNamespace(J=J, body=body, M=M, rig=rig, capes=capes, tail=tail, front=front, tas=tas, trims=[])

# ---------------------------------------------------------------- trousers, jacket, sash, beads, tassel
def grown(body, keep, off, name, sub=2):
    """Cloth grown from the body like shell(), plus what it knows from the skin it grew on: its leg (x before draping) and its bone weights. So loose cloth that crosses the middle still follows its own limb."""
    o = shell(body, keep, off, name, sub); f = shell(body, keep, lambda c: 0., 'flat', sub); copy_weights(body, f, 2); w = weights_of(f); q = co(f).copy(); bpy.data.objects.remove(f); return o, w, q
def merge(nm, W, take, into, k):
    """Moves the share k (one number per vertex) of all bones whose name starts with one of `take` to the bone `into`."""
    if into not in nm: nm = nm + [into]; W = np.hstack([W, np.zeros((len(W), 1))])
    for j, n in enumerate(nm):
        if n != into and n.startswith(take): m = W[:, j] * k; W[:, j] -= m; W[:, nm.index(into)] += m
    return nm, W
def soothe(o, k, rounds=20):
    """Lets folds die out where k (one number per vertex) is 1."""
    e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); P = co(o); d = np.maximum(np.bincount(e.ravel(), minlength=len(P)), 1)[:, None]
    for _ in range(rounds): S = np.stack([np.bincount(e[:, 0], P[e[:, 1], i], len(P)) + np.bincount(e[:, 1], P[e[:, 0], i], len(P)) for i in range(3)], 1) / d; P = P + (S - P) * .6 * k[:, None]
    set_co(o, P); return o
def hollow(o, soft=8, deep=.0022):
    """How far each vertex lies in a fold (-1) or on a ridge (+1): darkens valleys and wears ridges, so folds read in flat light too."""
    e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); P = co(o); S = P.copy(); d = np.bincount(e.ravel(), minlength=len(P))[:, None] + 1
    for _ in range(soft): S = (S + np.stack([np.bincount(e[:, 0], S[e[:, 1], i], len(P)) + np.bincount(e[:, 1], S[e[:, 0], i], len(P)) for i in range(3)], 1)) / d
    return np.clip(((P - S) * normals(o)).sum(1) / deep, -1, 1)
def lip(o, loop, c, k=.72, up=(0, 0, .02)):
    """Turns an open end inwards, so nobody looks into an empty sleeve or leg."""
    bm = bmesh.new(); bm.from_mesh(o.data); T = cKDTree(_arr(loop)); E = [e for e in bm.edges if e.is_boundary and T.query(tuple(e.verts[0].co))[0] < .004 and T.query(tuple(e.verts[1].co))[0] < .004]
    for _ in range(2):
        r = bmesh.ops.extrude_edge_only(bm, edges=E); E = [e for e in r['geom'] if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]
        for v in {v for e in E for v in e.verts}: v.co = V(c) + (v.co - V(c)) * k ** .5 + V(up) * .5
    bm.to_mesh(o.data); bm.free(); o.data.update(); o.data.shade_smooth(); return o
def untangle(o, body, rounds=14):
    """Cloth folded back on itself shows its inside as a hole in the game: such spots are smoothed until they face outwards again."""
    for _ in range(3):
        b, n = skin_of(body).near(co(o)); bad = (normals(o) * n).sum(1) < .12
        if not bad.any(): break
        k = np.clip(1.6 - cKDTree(co(o)[bad]).query(co(o))[0] / .012, 0, 1); soothe(o, k, rounds)
    return o
def span(l, lo, hi): return [p for p in l if lo < p[2] < hi]

def pants(K):
    """Wide kung fu trousers of heavy cotton: pleats out of the sash, full legs, gathered over the shin wraps."""
    M, body, J = K.M, K.body, K.J
    o, (nm, W), F = grown(body, lambda c, n, f: .19 < c.z < 1.03 and abs(c.x) < .26, lambda c: .011 + .042 * float(smoothstep(.95, .68, c.z)) * float(smoothstep(.20, .33, c.z)), 'pants'); side = F[:, 0]
    simulate(o, body, frames=46, pin=lambda c: 1. if c.z > .965 else float(smoothstep(.262, .238, c.z)), grow=.13, gravity=.8, bend=.35, stiff=14); push_out(o, body, .005)
    P = co(o); q, n = skin_of(body).near(P); k = np.exp(-(P[:, 0] / .050) ** 4) * smoothstep(.66, .74, P[:, 2]) * smoothstep(.90, .86, P[:, 2]); set_co(o, P + (q + n * .010 - P) * (k * .9)[:, None]); soothe(o, k, 12)      # the gusset lies flat between the thighs
    k = np.clip((side + .006) / .012, 0, 1); ix = nm.index                      # one trouser leg, one leg
    for b in ('thigh', 'shin', 'foot', 'toe'):
        if b + '.L' in nm and b + '.R' in nm: a, c = ix(b + '.L'), ix(b + '.R'); t = W[:, a] + W[:, c]; W[:, a], W[:, c] = t * k, t * (1 - k)
    P = co(o); nm, W = merge(nm, W, ('spine', 'chest', 'uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'), 'hips', 1.); nm, W = merge(nm, W, ('thigh', 'shin'), 'hips', np.maximum(smoothstep(.885, .955, P[:, 2]), .55 * np.exp(-(side / .03) ** 2) * smoothstep(.68, .78, P[:, 2]))); set_weights(o, nm, W, smooth=3)   # what the sash holds stays with the hips
    trim(o, (0, 0, .226), (0, 0, 1)); trim(o, (0, 0, 1.012), (0, 0, -1))
    L = []; rn = np.random.RandomState(5)                                        # pleats falling out of the sash, different left and right
    for s in (1, -1):
        for i in range(9):
            a = (-84 + 21 * i + rn.uniform(-5, 5)) * D2R; x0, y0 = .012 + .30 * math.cos(a), -.01 + .30 * math.sin(a); h = skin_of(o).cast(np.array([(s * x0, y0, z) for z in np.linspace(.955, .955 - rn.uniform(.09, .17), 7)]), np.array([(-s * math.cos(a), -math.sin(a), 0)] * 7)); H = h[0][h[2]]
            if len(H) > 3: L.append(([V(p) for p in H], rn.uniform(.008, .012), rn.uniform(.006, .009)))
    creases(o, L, .010, .008, seed=3); folds(o, J, 'crotch knee ankle thigh', 'gi', body=body, k=1.1, at=.50)
    soothe(o, smoothstep(.300, .262, co(o)[:, 2]), 50); untangle(o, body); P = co(o); k = smoothstep(.276, .246, P[:, 2]); ax = np.c_[np.sign(P[:, 0]) * np.interp(P[:, 2], [.085, .47], [.17, .138]), np.interp(P[:, 2], [.085, .47], [.052, -.002])]; d = P[:, :2] - ax; a = np.arctan2(d[:, 1], d[:, 0]); r = np.linalg.norm(d, axis=1); q, n = skin_of(body).near(np.c_[ax + d * .6, P[:, 2]]); tr = np.linalg.norm(q[:, :2] - ax, axis=1) + .0235; tr = tr + .0022 * abs(np.sin(a * 11 + 1.5 * np.sin(a * 3))) ** .8 * smoothstep(.228, .250, P[:, 2]); P[:, :2] = ax + d * (1 + k * (tr / np.maximum(r, .01) - 1))[:, None]; set_co(o, P); soothe(o, k * .5, 3)   # gathered band, clear of the wrap
    push_out(o, body, .004); E = [e for e in edges(o) if e[0][2] < .24]
    for e in E: c = sum((V(p) for p in e), V()) / len(e); lip(o, e, c, .74, (0, 0, .022))
    hl = hollow(o); P = co(o); knee = np.exp(-((P[:, 2] - .485) / .075) ** 2) * smoothstep(-.02, -.07, P[:, 1]) ; seat = np.exp(-((P[:, 2] - .82) / .07) ** 2) * smoothstep(.05, .10, P[:, 1]); worn = np.clip(.75 * knee + .5 * seat + .35 * np.maximum(hl, 0), 0, 1)[:, None]
    C = (.97 + .10 * hum(P, 7) + .05 * hum(P, 40, 2))[:, None] * (1 + .42 * np.minimum(hl, 0))[:, None]; C = C * (1 - worn) + C * worn * ratio(hexc('#45405A'), hexc('#2B2838')); dust = (smoothstep(.40, .24, P[:, 2]) * np.clip(.35 + .9 * hum(P, 16), 0, 1) * .30)[:, None]; C = C * (1 - dust) + dust * ratio(hexc('#6E6250'), hexc('#2B2838')); tint(o, M['dark'], C)
    for s in (1, -1):
        topstitch(o, span(seamline(o, J, 'outseam', s), .295, .95), M['seamth'], .0055, 2, (0, -1, 0)); seam(o, span(seamline(o, J, 'inseam', s), .27, .82))
        kn = [p for p in ring(o, (s * J['hip'][0], J['hip'][1], J['hip'][2]), (s * J['knee'][0], J['knee'][1], J['knee'][2]), .80) if p[1] < .03]; topstitch(o, kn, M['seamth'], .005, 1, (0, 0, 1)); kn = [p for p in ring(o, (s * J['knee'][0], J['knee'][1], J['knee'][2]), (s * J['ankle'][0], J['ankle'][1], J['ankle'][2]), .22) if p[1] < .03]; topstitch(o, kn, M['seamth'], .005, 1, (0, 0, -1))   # double knee
        for e in E:
            if e[0][0] * s > 0: hem(o, e, .020, .0016, 2, M['seamth'])
    seam(o, lay(o, [(0, .80), (0, .945)])); topstitch(o, lay(o, [(0, .80), (0, .945)], 'back'), M['seamth']); wrinkle(o, .0008, .020)
    o['tris'] = 5600; o['texel'] = 1.; return [o]

def jacket(K):
    """Fitted kung fu jacket under the mantle: wrapped left over right, piped edge, knotted cloth buttons, sleeves tucked into the forearm wraps."""
    M, body, J = K.M, K.body, K.J; el, wr = V(J['elbow']), V(J['wrist']); end = el.lerp(wr, .37); ax = (wr - el).normalized()
    def along(c): q = V((abs(c[0]), c[1], c[2])); return (q - el).dot(ax) / (wr - el).length
    def off(c): arm = float(smoothstep(.19, .25, abs(c.x))); return .009 + arm * .017 * float(smoothstep(.34, .22, along(c))) - arm * .005 * float(smoothstep(.28, .36, along(c)))
    o, (nm, W), F = grown(body, lambda c, n, f: .92 < c.z < 1.47 and (abs(c.x) < .2 or c.z > .97) and not (abs(c.x) > .22 and along(c) > .46), off, 'jacket', 1); nm, W = merge(nm, W, ('thigh', 'shin'), 'hips', 1.); nm, W = merge(nm, W, ('spine', 'chest'), 'hips', smoothstep(1.065, 1.0, F[:, 2]))
    simulate(o, body, frames=34, pin=lambda c: 1. if c.z > 1.41 or c.z < 1.0 and abs(c.x) < .2 or (abs(c.x) > .22 and along(c) > .33) else 0, grow=.11, gravity=.8, bend=.35, stiff=15); push_out(o, body, .005); set_weights(o, nm, W, smooth=2)
    for s in (1, -1): trim(o, (s * end.x, end.y, end.z), (-s * ax.x, -ax.y, -ax.z), .11)
    subsurf(o, 1); folds(o, J, 'elbow armpit', 'gi', body=body, k=1.3); untangle(o, body); knots = [(-.088, 1.108), (-.105, 1.058)]
    edge = lay(o, [(p.x, p.z) for p in spline([V((x, 0, z)) for x, z in ((.030, 1.42), (-.020, 1.30), (-.062, 1.18), (-.092, 1.09), (-.112, .985))], 40)])
    for x, z in knots: p = lay(o, [(x, z), (x + .001, z)])[0]; tension(o, p, p + V((.05, 0, .012)), n=3, L=.08, w=.007, d=.0045, seed=int(z * 1000))
    creases(o, [(lay(o, [(x0, 1.02 + .02 * i), (x0 + .05, 1.035 + .022 * i), (x0 + .10, 1.028 + .022 * i)], v), .008, .005) for i, (x0, v) in enumerate(((-.06, 'front'), (.0, 'front'), (-.10, 'back'), (.0, 'back'), (-.05, 'back')))], .008, .005); push_out(o, body, .004)
    hl = hollow(o); P = co(o); tint(o, M['suit'], ((.97 + .10 * hum(P, 9)) * (1 + .40 * np.minimum(hl, 0)) * (1 + .45 * np.maximum(hl, 0)))[:, None] * np.ones(3))
    l = line(o, edge); welt(o, l, .020, .0026, (1, 0, 0), M['seamth']); g = shift(o, l, .0045, (1, 0, 0)); tape(o, g, M['sash'], .011, .0030, dark=.6); pipe(o, shift(o, l, -.0005, (1, 0, 0)), M['satin'], .0019, .006)
    for x, z in knots:                                                         # frog fastening: a looped cord each side and a knotted ball in the middle
        for sg in (1, -1):
            q = _arr(lay(o, [(x + sg * (.003 + .036 * t), z + .0046 * math.sin(t * math.pi) ** .7 * w) for w, T in ((1, np.linspace(0, 1, 9)), (-1, np.linspace(1, 0, 9))) for t in T], step=.0015)); q[:, 1] = np.minimum(q[:, 1], uniform_filter(q[:, 1], 9)) - .0036; c, t = loft('frog', q, [(0, -1, 0)] * len(q), .0019, .0021, 10, False, lambda s, f, u: (.0003 * np.cos(2 * f + s * 1250), .74 + .26 * np.cos(2 * f + s * 1250))); tint(c, M['thread'], np.r_[grey(t), np.ones((len(c.data.vertices) - len(t), 3))]); extra(o, c)
        p = lay(o, [(x, z), (x + .001, z)])[0]; b = sphere('ball', 1, seg=20, rings=14); xform(b, lambda c: p + V((c.x * .0070, c.y * .0052 - .0038, c.z * .0070))); paint(b, M['thread'], lambda p, n: [.72 + .34 * abs(math.sin(p.x * 620 + p.z * 380))] * 3); extra(o, b)
    for s in (1, -1): seam(o, span(seamline(o, J, 'side', s), 1.0, 1.24)); seam(o, seamline(o, J, 'sleeve', s)); topstitch(o, seamline(o, J, 'armhole', s), M['seamth'], .005, 1, (s, 0, 0))
    topstitch(o, span(seamline(o, J, 'back'), 1.0, 1.4), M['seamth']); wrinkle(o, .0008, .018); o['tris'] = 3600; o['texel'] = .9; return [o]

def limbs(K):
    M, body, J = K.M, K.body, K.J
    gloves = hand_mesh(body, J, wrist=.0); paint(gloves, M['hide'])
    boots = boot('boots', body, J, .19); copy_weights(body, boots); paint(boots, M['hide']); so = sole_of('sole', boots); copy_weights(body, so); paint(so, M['hide'], color=(.5, .5, .5))
    sh = []
    for s in (1, -1):
        w = wraps('shin', body, J, .60, .97, 6, s, .050, .0155); copy_weights(body, w); paint(w, M['wrap'], lambda p, n: [.92 + .1 * fbm(p, 60)] * 3); sh.append(w)
        w = wraps('fore', body, J, .3, .97, 7, s, .034, .006, ('elbow', 'wrist')); copy_weights(body, w); paint(w, M['wrap'], lambda p, n: [.92 + .1 * fbm(p, 60)] * 3); sh.append(w)
        for k, zz in ((.24, .012), (.99, .0)):
            a, b = V(J['elbow']), V(J['wrist']); c = a.lerp(b, k); c.x *= s; d = (b - a).normalized(); d.x *= s
            r = torus('cuff', .052 if k < .5 else .041, .0075, seg=32, ring=10); r.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(r, 'farm.' + ('L' if s > 0 else 'R')); paint(r, M['gold']); sh.append(r)
    return [gloves, boots, so] + sh

WC = np.array((0, -.012))                                                      # middle of the waist
def sash_at(K, over):
    """The silk sash as a surface: three turns wound round the waist, each overlapping the one above, with gathers running into each other."""
    zs = np.linspace(.925, 1.045, 7); A = np.linspace(-math.pi, math.pi, 361); R = []
    for z in zs: l = taut(over, (0, WC[1], z), (0, 0, 1), 0, .195); d = l.P[:, :2] - WC; a = np.arctan2(d[:, 1], d[:, 0]); i = np.argsort(a); R.append(np.interp(A, np.r_[a[i][-1:] - 2 * math.pi, a[i], a[i][:1] + 2 * math.pi], np.r_[np.hypot(*d.T)[i][-1:], np.hypot(*d.T)[i], np.hypot(*d.T)[i][:1]]))
    R = np.array(R); R = (R + np.maximum(np.roll(R, 1, 0), R) + np.maximum(np.roll(R, -1, 0), R)) / 3
    def at(a, v, det=1., lift=0.):
        one = np.ndim(a) == 0; a = (np.atleast_1d(np.asarray(a, float)) + math.pi) % (2 * math.pi) - math.pi; z = .986 + (v - .5) * (.092 + .006 * np.sin(2 * a + .7)) + .010 * np.sin(a) - .004 * np.cos(a * 2); r = map_coordinates(R, [np.clip((z - zs[0]) / (zs[1] - zs[0]), 0, 6), (a + math.pi) / (2 * math.pi) * 360], order=1, mode='nearest')
        q = v * 2.7 + .42 * np.sin(a + 2.2) + .20 * np.sin(2 * a + .5); f = q % 1; lay_ = .0052 * (1 - f) ** .8 * smoothstep(0, .05, f); g = (abs(np.sin(math.pi * (q * 3.1 + .5 * np.sin(3 * a + 1) + .25 * np.sin(7 * a)))) ** .7 * (.55 + .45 * np.sin(2 * a + q * 2.3)) + .6 * abs(np.sin(math.pi * (q * 5.3 + 1.1 * np.sin(2 * a + 2)))) * (.5 - .5 * np.sin(2 * a + q * 2.3))); h = det * (lay_ + .0024 * g) + (1 - det) * .0045; e = np.minimum(v, 1 - v); r = r + .0035 + h - .009 * np.exp(-(e / .05) ** 1.5) + lift
        tone = (.50 + .50 * smoothstep(0, .16, f)) * (.62 + .46 * g); return np.stack([WC[0] + np.cos(a) * r, WC[1] + np.sin(a) * r, z], -1)[0 if one else slice(None)], tone
    return at
def belted(o): return rigid(o, 'hips')
def waist(K, over):
    M, tas = K.M, K.tas; out = []; at = sash_at(K, over); g = lambda n, m, det: at(*np.meshgrid(np.arange(n) / n * 2 * math.pi, np.linspace(0, 1, m)), det)
    lo, hi = gridded('sash', g(72, 9, 0.)[0], True), gridded('sash_hi', g(900, 150, 1.)[0], True); tn = g(900, 150, 1.)[1]; [o.data.flip_normals() for o in (lo, hi) if (normals(o)[:, :2] * (co(o)[:, :2] - WC)).sum() < 0]; tint(hi, M['sash'], grey(tn)); paint(lo, M['sash']); belted(lo); lo['texel'] = 1.4; lo['nocull'] = 1; out.append(detailed(lo, hi))
    # a string of 26 turned brass beads, lying on the sash and sagging to his left front; two big ones carry the asterisk
    sv = lambda a: .40 - .17 * np.cos(a + .55); A = np.linspace(0, 2 * math.pi, 1441); S = at(A, sv(A), 0., .0125)[0]; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))]; N = 26; sz = np.array([.0165 if i % 13 else .0225 for i in range(N)]); gap = (L[-1] - 2 * sz.sum() * .94) / N; pos = np.cumsum(np.r_[0, (sz[:-1] + sz[1:]) * .94 + gap]); a0 = np.interp(pos, L, A); tx = lambda a: _unit(at(a + .01, sv(a + .01), 0., .0125)[0] - at(a - .01, sv(a - .01), 0., .0125)[0]); print('beads: gap', round(gap * 1000, 1), 'mm'); B0, B1 = [], []; rn = np.random.RandomState(3)
    for i in range(N):
        a = a0[i]; r = sz[i]; c = at(a, sv(a), 0., .0125 + (r - .0165) * .7)[0]; t = tx(a); n = _unit(np.array((math.cos(a), math.sin(a), 0)) - t * (math.cos(a) * t[0] + math.sin(a) * t[1])); b = np.cross(t, n); big = i % 13 == 0
        def bead(rows, cols, det):
            u = np.linspace(.14, .86, rows) * math.pi; f = np.arange(cols) / cols * 2 * math.pi; U, Fi = np.meshgrid(u, f, indexing='ij'); rad = np.full(U.shape, r * 1.0); tn = np.ones(U.shape)
            if det:
                g = sum(np.exp(-((U - m) / .035) ** 2) for m in (.72, math.pi - .72)); rad = rad - .0010 * g; tn = tn - .55 * g; cup = smoothstep(.62, .45, np.minimum(U, math.pi - U)); tn = tn * (1 - .55 * cup)
                for _ in range(4): d0 = np.hypot(U - rn.uniform(.9, 2.2), ((Fi - rn.uniform(0, 6.28) + math.pi) % (2 * math.pi) - math.pi)); w = rn.uniform(.10, .22); rad = rad - .0007 * np.exp(-(d0 / w) ** 2); tn = tn - .22 * np.exp(-(d0 / w) ** 2)
                if big: x, y = np.cos(U), np.sin(U) * np.sin(Fi); ph = np.arctan2(y, x); q = np.hypot(x, y); dd = abs((ph / (2 * math.pi) * 11) % 1 - .5) * 2; ray = smoothstep(.45, .75, dd * (1 - .25 * q)) * smoothstep(.60, .54, q) * smoothstep(.10, .16, q) * (np.cos(Fi) > 0); rad = rad - .0016 * ray; tn = tn * (1 - .72 * ray)
                tn = tn * (.90 + .14 * np.sin(Fi * 2 + i) * np.sin(U * 3 + i))
            P = c + (np.cos(U) * .92 * rad)[..., None] * t + (np.sin(U) * rad)[..., None] * (np.cos(Fi)[..., None] * n + np.sin(Fi)[..., None] * b); o = gridded('bead', P, True); n_ = len(o.data.vertices); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); tint(face_out(o), M['gold'], np.clip(tn, .18, 1.2).reshape(-1, 1) * np.array((1, .97 + .0 * i, .92))); return o
        B0.append(bead(5, 10, 0)); B1.append(bead(30, 48, 1))
    lo, hi = join('beads', B0), join('beads_hi', B1); belted(lo); lo['nocull'] = 1; lo['tight'] = 1; lo['texel'] = 1.3; lo['tris'] = 99999; out.append(detailed(lo, hi))
    st = S[:-1:24] - _unit(np.c_[S[:-1:24, :2] - WC, np.zeros(60)]) * .002; nr = _unit(np.c_[st[:, :2] - WC, np.zeros(60)]); o, _ = loft('string', st, nr, .0030, .0030, 4, True); paint(o, M['accent'], color=(.45, .35, .35)); belted(o); out.append(o)
    # tassel: a cord from a gold ring on the string, a turned cap, a bound neck and a skirt of twisted threads
    T = [V(p) for p in tas['pts']]; i = int(np.argmin(np.linalg.norm(S - np.array(T[0]), axis=1))); p0 = V(S[i]); d = (T[1] - p0).normalized(); O = p0 + V((math.cos(A[i]), math.sin(A[i]), 0)) * .016; C = spline([O, O.lerp(T[1], .5) + V((.004, -.006, 0)), T[1] + V((0, 0, .012))], 9); lo, _ = loft('cord', C, [(0, 1, 0)] * 9, .0036, .0036, 6); c2 = spline(C, 90); hi, t = loft('cord_hi', c2, [(0, 1, 0)] * 90, .0036, .0036, 20, False, lambda s, f, u: (.0009 * np.cos(2 * f + s * 700), .70 + .30 * np.cos(2 * f + s * 700))); paint(lo, M['accent']); tint(hi, M['accent'], np.r_[grey(t), np.ones((len(hi.data.vertices) - len(t), 3))]); chain_weights(lo, ['tassel0', 'tassel1'], T, 'hips'); lo['nocull'] = 1; out.append(detailed(lo, hi))
    o = torus('ring', .0165, .0028, p0, (math.pi / 2, 0, A[i]), 14, 5); belted(o); paint(o, M['gold']); out.append(o)
    c = T[1]; ax = [c + V((0, 0, z)) for z in (.016, .013, .004, -.006, -.012, -.014, -.022, -.030, -.034)]; rr = [.004, .009, .0145, .0155, .0135, .0105, .0108, .0125, .0110]; lo, _ = loft('cap', ax, [(1, 0, 0)] * 9, rr, rr, 12); z = np.linspace(.016, -.034, 90); r_ = PchipInterpolator(np.linspace(0, .05, 9), np.interp(np.linspace(0, .05, 9), np.cumsum(np.r_[0, [.003, .009, .010, .006, .002, .008, .008, .004]]), rr))(.016 - z); hi, t = loft('cap_hi', [c + V((0, 0, q)) for q in z], [(1, 0, 0)] * 90, r_, r_, 40, False, lambda s, f, u: (-.0009 * np.exp(-((s % .0052 - .0026) / .0006) ** 2), 1 - .6 * np.exp(-((s % .0052 - .0026) / .0008) ** 2))); paint(lo, M['gold']); tint(hi, M['gold'], np.r_[grey(t), np.ones((len(hi.data.vertices) - len(t), 3))]); rigid(lo, 'tassel1'); lo['nocull'] = 1; out.append(detailed(lo, hi))
    f0, f1 = [], []; o = tube('core', [c + V((0, 0, -.026)), c + V((0, 0, -.06)), c + V((0, 0, -.112))], [.011, .0135, .0145], 9); paint(o, M['accent'], color=(.4, .4, .4)); f0.append(o); q = dup(o); f1.append(q)
    for i in range(18):
        a = i * 2 * math.pi / 18 + rn.uniform(-.1, .1); e = V((math.cos(a), math.sin(a), 0)); ln = rn.uniform(.098, .114); sw = V((rn.uniform(-.003, .003), rn.uniform(-.003, .003), 0)); q = [c + e * .0095 + V((0, 0, -.024)), c + e * .0138 + V((0, 0, -.045)), c + e * .0162 + sw * .5 + V((0, 0, -.075)), c + e * .0185 + sw + V((0, 0, -ln - .006))]; w = [.0028, .0036, .0036, .0022]; tone = rn.uniform(.72, 1.05)
        t0, _ = loft('th', q, [(0, 1, 0)] * 4, w, w, 4); n = 60; wn = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, 4), w); t1, t = loft('th_hi', spline(q, n), [(0, 1, 0)] * n, wn, wn, 12, False, lambda s, f, u: (.0007 * np.cos(2 * f + s * 620), .72 + .28 * np.cos(2 * f + s * 620))); paint(t0, M['accent']); tint(t1, M['accent'], np.r_[grey(t * tone), np.ones((len(t1.data.vertices) - len(t), 3))]); f0.append(t0); f1.append(t1)
    lo = join('skirt', f0); rigid(lo, 'tassel1'); lo['nocull'] = 1; lo['tris'] = 99999; out.append(detailed(lo, join('skirt_hi', f1))); return out

# ---------------------------------------------------------------- mantle: heavy wool poncho over the shoulders, pointed front and back
def mantle(K):
    M, body = K.M, K.body; co_, ro = 176, 52
    def mant(a, v):
        ca, sa = math.cos(a), math.sin(a); r0x, r0y = .085, .09; L = .30 + .1 * (abs(sa) ** 3); w = v ** .85
        x = ca * (r0x + w * .27); y = .015 + sa * (r0y + w * .135); z = 1.455 - w * (L * (.62 + .38 * abs(sa))) - .05 * w * abs(ca)
        return (x, y, z + .03 * (1 - w))
    o = ring_sheet('mantle', co_, ro, mant); push_out(o, body, .012)
    simulate(o, body, frames=46, pin=lambda c: 1. if c.z > 1.445 else 0, grow=.012, gravity=1.1, bend=4., stiff=18, thick=.010); push_out(o, body, .011); smooth_mod(o, .5, 6)
    copy_weights(body, o, 12, lambda nm, W, P: (nm, W * np.array([[.2 if n.startswith(('farm', 'hand', 'f')) else getattr(K, 'arm', .35) if n.startswith('uarm') else 1. for n in nm]])))
    nm, W = weights_of(o); P = regrid(co(o).reshape(ro, co_, 3), 120, 480, True); W = regrid(W.reshape(ro, co_, -1), 120, 480, True, 1); bpy.data.objects.remove(o)
    if (grid_normals(P, True) * (P - P.mean((0, 1)))).sum() < 0: P, W = P[:, ::-1], W[:, ::-1]
    # heavy falls: they fan out from the shoulder points and the collar, uneven, sharp on the ridge and round in the valley, only ever away from the body
    a = np.arctan2(P[..., 1] - .015, P[..., 0]); v = np.linspace(0, 1, 120)[:, None]; r = np.hypot(P[..., 0], P[..., 1]); rn = np.random.RandomState(11); kn = np.r_[0, np.cumsum(.65 + .7 * rn.rand(13))]; kn = kn / kn[-1]; am = .6 + .65 * rn.rand(13); am = np.r_[am, am[0]]; u = ((a + math.pi) / (2 * math.pi) + .012 * np.sin(v * 4 + a * 3)) % 1; ph = np.interp(u, kn, np.arange(14)); A = np.interp(ph, np.arange(14), am)
    f1, f2 = abs(np.cos(math.pi * ph)) ** .62, abs(np.cos(math.pi * (2 * ph + .31))) ** .7; f1, f2 = 1 - f1, 1 - f2; H = .035 * A * f1 * smoothstep(.22, 1., v) ** 1.15 + .010 * A * f2 * smoothstep(.45, 1., v); P = P + np.stack([np.cos(a), np.sin(a), 0 * a], -1) * H[..., None]
    G = lambda d, v: V(P[int(v * 119), int(np.argmin(abs((a[int(v * 119)] - math.radians(d) + math.pi) % (2 * math.pi) - math.pi)))]); L = []
    for m in (lambda d: d, lambda d: 180 - d):
        q = 0 if m(0) == 0 else .02; L += [([G(m(-20), .26), G(m(-52), .36 + q), G(m(-84), .40 + q)], .013, .009), ([G(m(-14), .36), G(m(-44), .50), G(m(-70), .57 + q)], .014, .009), ([G(m(-8), .30), G(m(-16), .50), G(m(-22 - 100 * q), .72)], .012, .009), ([G(m(6), .34), G(m(10), .55), G(m(8), .76)], .013, .010), ([G(m(24), .30), G(m(40), .48), G(m(62), .58)], .015, .009), ([G(m(-34), .22), G(m(-58), .25), G(m(-80), .27)], .009, .006)]
    P = press(P, grid_normals(P, True), L); N = grid_normals(P, True); o, n = thick('mantle', P, True, .007); set_weights(o, nm, np.tile(W.reshape(n, -1).clip(0), (2, 1)))
    V_ = np.repeat(np.linspace(0, 1, 120), 480); C = grey(.95 + .10 * hum(P, 9)); tint(o, M['main'], np.concatenate([C, np.where(V_[:, None] > .955, ratio(hexc(ORANGE), hexc(CREAM)) * .8, .70)])); o['tris'] = 5000; part_texel(o, n, 2.2, .35)
    K.trims.append(dict(part='mantle', P=P, N=N, closed=True, hem=.021, cord=.765, teeth=34, v=(.925, .812), span=(0, 1), seams=[(0, .08, .74), (.5, .08, .74)])); wrinkle(o, .0009, .03); return [o]

# ---------------------------------------------------------------- embroidery, hems and thread: painted at full atlas sharpness by bake.POST, in the cloth's own (u, v)
def embroidery(K):
    sat, gold, cream, dark = [np.array(hexc(h)) for h in (ORANGE, '#E8B65C', '#EADFC8', '#5B4A33')]
    def post(C, Nm, O, pos, part, px, names):
        H = np.zeros(part.shape); ix = lambda a, k, ax: np.roll(a, k, ax); ok = part >= 0
        gc = (ix(pos, -1, 1) - ix(pos, 1, 1)) * ((ix(part, -1, 1) == part) & (ix(part, 1, 1) == part))[..., None]; gr = (ix(pos, 1, 0) - ix(pos, -1, 0)) * ((ix(part, -1, 0) == part) & (ix(part, 1, 0) == part))[..., None]; out = np.cross(gc, gr); out /= np.maximum(np.linalg.norm(out, axis=2, keepdims=True), 1e-12)   # which way the cloth faces
        for t in K.trims:
            m = ok & np.isin(part, [i for i, n in enumerate(names) if n == t['part']])
            if not m.any(): print('!! no texels for', t['part']); continue
            P, N, cl = t['P'], t['N'], t['closed']; R_, C_ = P.shape[:2]; Q = np.concatenate([P[:, -1:], P, P[:, :1]], 1) if cl else P; Pu = np.gradient(Q, axis=1); Pu = (Pu[:, 1:-1] if cl else Pu).reshape(-1, 3); Pv = np.gradient(P, axis=0).reshape(-1, 3)
            X = pos[m]; k = cKDTree(P.reshape(-1, 3)).query(X)[1]; d = X - P.reshape(-1, 3)[k]; a, b = Pu[k], Pv[k]; aa, ab, bb, da, db = [(x * y).sum(1) for x, y in ((a, a), (a, b), (b, b), (d, a), (d, b))]; D = np.maximum(aa * bb - ab * ab, 1e-16); nu, nv = C_ if cl else C_ - 1, R_ - 1
            u = (k % C_ + np.clip((bb * da - ab * db) / D, -2, 2)) / nu; v = (k // C_ + np.clip((aa * db - ab * da) / D, -2, 2)) / nv; mu, mv = np.sqrt(aa) * nu, np.sqrt(bb) * nv; Lu = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1).mean(); Lv = np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).mean()
            fo = np.zeros(part.shape); fo[m] = np.sign((out[m] * N.reshape(-1, 3)[k]).sum(1)); fo = uniform_filter(fo, 5); face = fo[m] > 0; p = np.maximum(px[m], .0006); c, rg, h = C[m].copy(), O[..., 1][m].copy(), np.zeros(len(X)); lum = c.max(1); sh = np.clip(lum / max(np.median(lum[face]), 1e-3), .35, 1.15)
            def put(al, col, rough=None, up=0., keep=1.):
                nonlocal c, rg, h; al = np.clip(al, 0, 1) * face; c = c * (1 - al[:, None]) + (np.asarray(col) * (1 + (sh - 1) * keep)[:, None]) * al[:, None]; h = h + up * al
                if rough is not None: rg = rg * (1 - al) + rough * al
            def dim(al, k): nonlocal c; c = c * (1 - np.clip(al, 0, 1) * face * (1 - k))[:, None]
            edge = lambda d: .5 - d / p                                         # coverage of a shape from its signed distance (negative inside)
            line_ = lambda d, w: edge(abs(d) - w)
            def dash(d, s, n, tone=cream, L=.66, w=.0011): f = abs(s * n % 1 - .5) * 2; ln = np.clip((L - f) * 4, 0, 1); dim(line_(d, w + .0009) * .8, .62); put(line_(d, w) * ln, tone, .5, .0007)
            def groove(d, w=.0011): dim(line_(d, w + .002) * .5, .7); dim(line_(d, w), .42); h[:] -= .0011 * np.exp(-(d / (w * 1.3)) ** 2) * face
            nU, nV = int(Lu / .0100), int(Lv / .0100); e = (1 - v) * mv
            if t.get('teeth'):
                (u0, u1), (v0, v1), T = t['span'], t['v'], t['teeth']; z = (u - u0) / (u1 - u0) * T; q = np.floor(z); x = (z - q - .5) * (u1 - u0) / T * mu; y = (v0 - v) * mv; hh = (v0 - v1) * mv; wb = .41 * (u1 - u0) / T * mu; sd = np.maximum(-y, (abs(x) * hh + (y - hh) * wb) / np.hypot(hh, wb)); sd = np.where((z > 0) & (z < T), sd, 1.)
                dim(edge(sd - .0030), .58); th = .5 + .5 * np.cos(2 * math.pi * (y * np.where(q % 2 == 0, 1, .8) + x * np.where(q % 2 == 0, .35, -.35)) / .0034); fine = np.clip((.0022 - p) / .001, 0, 1); inner = np.clip(1 + sd / .010, 0, 1)
                put(edge(sd), sat * (.90 + .16 * th * fine)[:, None] * (1 - .22 * (1 - inner))[:, None], .46 + .10 * (1 - th) * fine, .0011); h = h + .0005 * th * fine * np.clip(edge(sd), 0, 1) * face; put(line_(sd + .0011, .0011), sat * 1.18, .5, .0005); put(line_(sd - .0012, .0008) * .9, gold, .42, .0006)
                w2 = (abs(abs(x) - .5 * (u1 - u0) / T * mu) + abs(y - hh * .84)) / 1.414; w2 = np.where((z > .2) & (z < T - .2), w2, 1.); dim(edge(w2 - .0062), .66); put(edge(w2 - .0044), gold, .42, .0009)                          # a gold lozenge over every gap
                s = (v - t['cord']) * mv; on = (z > -.02 * T) & (z < T * 1.02); s = np.where(on, s, 1.); dim(line_(s, .0056), .60); tw = .5 + .5 * np.cos(2 * math.pi * (u * nU * .9 + s / .008)); put(line_(s, .0034), sat * (.80 + .32 * tw)[:, None], .5, .0019); put(line_(abs(s) - .0078, .0008) * .8, gold, .42, .0004)
            if t.get('hem'):
                w = t['hem']; dim(edge(e - w - .0022), .55); put(edge(e - w), sat * (.97 + .06 * np.cos(u * nU * 2 * math.pi))[:, None], .52, .0015); dash(e - .0052, u, nU, gold); dash(e - w + .0042, u, nU, gold)
            if t.get('sides'):
                for s in (u * mu, (1 - u) * mu): w = t['sides']; dim(edge(s - w - .0020), .55); put(edge(s - w), sat, .52, .0014); dash(s - w + .0042, v, nV, gold)
            if t.get('rim'): s = v * mv; dash(s - .016, u, nU, w=.0013); dim(line_(s - .030, .0088), .60); put(line_(s - .030, .0068), sat * (.96 + .08 * np.cos(u * nU * 2 * math.pi))[:, None], .5, .0016); dash(s - .030 + .0045, u, nU, gold); dash(s - .030 - .0045, u, nU, gold); groove(s - .046); dash(s - .052, u, nU, w=.0013)
            for us, a0, a1 in t.get('seams', ()):
                s = (((u - us + .5) % 1) - .5) * mu; s = np.where((v > a0) & (v < a1), s, 1.); groove(s); dash(s - .0062, v, nV, w=.0013); dash(s + .0062, v, nV, w=.0013)
            C[m] = c; r = O[..., 1]; r[m] = rg; O[..., 1] = r; H[m] = h
        return C, O, H
    return post

# ---------------------------------------------------------------- cloak: box pleats out of a yoke, worn hem
def cloak(K, pants):
    M, body = K.M, K.body; c0, r0 = 112, 120; C2, R2 = 288, 320
    def cape(u, v):
        x = (u - .5) * 2; q = (u * 5) % 1; pl = float(smoothstep(.0, .22, q) * smoothstep(1., .78, q)); k = float(smoothstep(.05, .14, v)) * (1 - .35 * v); return (x * (.165 + .17 * v) + .010 * k * math.sin(q * 2 * math.pi), .112 + .06 * v + .02 * (1 - x * x) + (.026 * pl - .006) * k, 1.37 - 1.05 * v)
    o = sheet('cloak', c0, r0, cape); simulate(o, body, frames=34, pin=lambda c: 1. if c.z > 1.345 else 0, grow=.03, gravity=.9, bend=1.1, stiff=15, colliders=[pants])
    P = regrid(co(o).reshape(r0, c0, 3), R2, C2); bpy.data.objects.remove(o); U, V_ = np.meshgrid(np.linspace(0, 1, C2), np.linspace(0, 1, R2))
    rn = np.random.RandomState(4); e = smoothstep(.95, 1, V_); hem_ = np.interp(U, np.linspace(0, 1, 60), .010 * (rn.rand(60) - .5))                     # a travelled hem: uneven, with a few nicks
    for x, d, w in ((.09, .011, .006), (.23, .007, .004), (.38, .012, .007), (.57, .006, .004), (.71, .010, .005), (.90, .008, .005)): hem_ = hem_ + d * np.exp(-abs((U - x) / w) ** 1.4)
    P[..., 2] += hem_ * e; N = grid_normals(P); flip = N[..., 1].mean() < 0
    if flip: P, N, U = P[:, ::-1], grid_normals(P[:, ::-1]), U[:, ::-1]
    o, n = thick('cloak', P, False, .007); ch = [([f"{c['name']}{i}" for i in range(4)], c['pts']) for c in K.capes]; multi_chain(o, ch, (['chest'], np.ones((len(o.data.vertices), 1))), lambda c: float(smoothstep(1.36, 1.24, c.z)))
    dust = smoothstep(.62, .32, P[..., 2]) * (.45 + .6 * np.clip(.5 + hum(P, 11), 0, 1)); C = (.95 + .10 * hum(P, 8))[..., None] * (1 - .45 * dust[..., None] * (1 - ratio(hexc('#8F7C5E'), hexc(CREAM)))); bind = ratio(hexc(ORANGE), hexc(CREAM)); edge = ((V_ > .975) | (U < .022) | (U > .978))[..., None]; 
    tint(o, M['main'], np.concatenate([C.reshape(-1, 3), (np.where(edge, bind * C * .85, C * .74)).reshape(-1, 3)])); o['tris'] = 4400; part_texel(o, n, 1.5, .4); o['uvsize'] = 1
    K.trims.append(dict(part='cloak', P=P, N=N, closed=False, hem=.020, sides=.0135, cord=.848, teeth=13, v=(.946, .870), span=(.05, .95), seams=[(q / 5, .02, .30) for q in range(1, 5)]))   # pleats are sewn down at the top
    wrinkle(o, .0010, .035); return [o]

# ---------------------------------------------------------------- hood: a deep cowl with weight, and the carved dark mask inside it
HC = V((0, -.012, 1.6))
def hood_at(a, v, inner=0.):
    """Polar grid round the head: v = 0 is the face opening (a soft teardrop, peak at a = 90 degrees), v = 1 the back of the skull."""
    ca, sa = math.cos(a), math.sin(a); up, lo = max(0, sa), max(0, -sa); th0 = .64 + .12 * sa + .10 * up ** 6 + .10 * up ** 14 - inner; th = th0 + (math.pi - th0) * v; d = V((math.sin(th) * ca, -math.cos(th), math.sin(th) * sa))
    r = V((d.x * .160, d.y * .178, d.z * .197)); k = max(0, d.y) * max(0, d.z + .15); r += V((0, .078 * k, .040 * k)); e = (1 - v) ** 4
    r.y -= e * (.050 + .082 * up ** 1.5 + .004 * lo) ; r.x *= 1 - .05 * e - .10 * lo * e; r.z += .012 * e * up - .008 * e * lo; low = max(0, -d.z - .4); r.x *= 1 + .55 * low; r.y *= 1 + .3 * low   # brow hangs forward, cheeks are cut back so the mask shows from the side
    return HC + r
def hood(K):
    M, body = K.M, K.body; c0, r0 = 120, 54; C2, R2 = 360, 168
    P = regrid(np.array([[tuple(hood_at(2 * math.pi * i / c0, .991 * j / (r0 - 1))) for i in range(c0)] for j in range(r0)]), R2, C2, True)
    if (grid_normals(P, True) * (P - np.array(HC))).sum() < 0: P = P[:, ::-1]
    G = lambda a, v: V(P[min(R2 - 1, int(v * (R2 - 1))), (int(round(a / 360 * C2)) if P[0, 1, 2] > P[0, 0, 2] else -int(round(a / 360 * C2))) % C2]); L = []
    for sd in (0, 1):                                                          # his left, then his right, a little different
        m = (lambda a: a) if sd == 0 else (lambda a: 180 - a); j = .012 * sd
        L += [([G(m(-60), .18 + j), G(m(-34), .165), G(m(-4), .18), G(m(30), .23), G(m(52), .30 + j)], .015, .0085), ([G(m(-64), .27), G(m(-40), .29 - j), G(m(-12), .35), G(m(14), .45), G(m(30), .57 + j)], .020, .0125), ([G(m(-66), .37 + j), G(m(-48), .44), G(m(-26), .55), G(m(-8), .68)], .019, .0110),
              ([G(m(84), .22), G(m(62), .30), G(m(44), .42), G(m(38), .56)], .017, .0080), ([G(m(-30), .24), G(m(-16), .29), G(m(2), .37 - j)], .010, .0060), ([G(m(66), .44), G(m(40), .52), G(m(16), .62), G(m(4), .74)], .018, .0080),
              ([G(m(-44), .20), G(m(-54), .32), G(m(-57), .44)], .010, .0060), ([G(m(-50), .24 + j), G(m(-62), .36), G(m(-67), .50)], .009, .0050), ([G(m(-38), .52), G(m(-52), .62), G(m(-64), .74)], .012, .0065)]
    L += [([G(192, .56), G(228, .63), G(268, .66), G(310, .62), G(346, .56)], .015, .010), ([G(198, .44), G(232, .50), G(272, .53), G(306, .51), G(338, .45)], .013, .010), ([G(112, .66), G(150, .74), G(200, .78)], .013, .007)]   # sagging swags at the nape
    V_ = np.repeat(np.linspace(0, 1, R2), C2).reshape(R2, C2); N = grid_normals(P, True); k = smoothstep(.06, .30, V_); P = P + N * (k * (.010 * hum(P, 6.5, 1, 3.) + .005 * hum(P, 13, 2, 7.)))[..., None]; P = press(P, grid_normals(P, True), [(q, w, d * 1.15) for q, w, d in L]); N = grid_normals(P, True); P = P + N * (.0018 * hum(P, 30) * smoothstep(.05, .2, V_))[..., None]
    o, n = thick('hood', P, True, .009, -1.)
    def hw(q):
        copy_weights(body, q, 0); nm, W = weights_of(q); k = np.array([float(smoothstep(1.42, 1.5, c[2])) for c in co(q)])[:, None]
        if 'head' not in nm: nm = nm + ['head']; W = np.hstack([W, np.zeros((len(W), 1))])
        W = W * (1 - k); W[:, nm.index('head')] += k[:, 0]; return set_weights(q, nm, W)
    hw(o)
    C = grey(.95 + .10 * hum(P, 10)); cream = hexc(CREAM); d = np.repeat(np.linspace(0, .5, R2), C2)[:, None]; deep = smoothstep(.016, .07, d); lin = np.where(d < .012, ratio(hexc(ORANGE), cream) * .8, ratio(hexc('#2A2130'), cream) * (1 - deep) + ratio(hexc('#15121B'), cream) * deep)   # dark lining: the face is a shape in the dark
    tint(o, M['main'], np.concatenate([C, lin])); o['tris'] = 5600; part_texel(o, n, 3., .6)
    top = int(np.argmax(P[0, :, 2])); K.trims.append(dict(part='hood', P=P, N=N, closed=True, rim=1, seams=[(top / C2, .10, .985), ((top / C2 + .5) % 1, .45, .985)])); wrinkle(o, .0008, .022)   # hem, stripe and the seam from brow to nape
    # the rim: a padded roll of orange cloth, whip-stitched on
    q = P[0]; nr = _unit(q - q.mean(0)); q = q - nr * .0045; B = np.array([0, -1., 0]); rp = regrid(q[None].repeat(2, 0), 2, 88, True, 1)[0]; rim, _ = loft('rim', rp, _unit(rp - rp.mean(0)), .0075, .0115, 6, True); big = regrid(q[None].repeat(2, 0), 2, 900, True)[0]; hi, t = loft('rim_hi', big, _unit(big - big.mean(0)), .0075, .0115, 24, True, lambda s, f, u: (.0007 * abs(np.cos(s * math.pi / .019 + f * .35 + 1.4 * np.sin(s * 31))) ** .5 + .0002 * np.sin(f * 24), .78 + .24 * abs(np.cos(s * math.pi / .019 + f * .35 + 1.4 * np.sin(s * 31))) ** .5))
    tint(hi, M['satin'], grey(t)); paint(rim, M['satin']); hw(rim); rim['texel'] = 1.6
    c, nr = P[-1].mean(0), _unit(N[-3].mean(0)); knob, _ = loft('knob', [c - nr * .004, c + nr * .004, c + nr * .0075, c + nr * .0085], [(1, 0, 0)] * 4, [.013, .0135, .010, .003], [.013, .0135, .010, .003], 14); paint(knob, M['satin']); rigid(knob, 'head'); return [o, detailed(rim, hi), knob]   # covered button where the seams of the crown meet

def mask_y(x, z):
    """Front of the mask (smaller y = further out): an abstract carved face without mouth or nostrils. Brow, sockets, bridge, cheek planes, chin."""
    g = lambda d, w: np.exp(-(d / w) ** 2); ax = abs(x); y = -.176 + .070 * (ax / .118) ** 2.6 + .050 * np.clip((z - 1.655) / .09, 0, 2) ** 2 + .055 * np.clip((1.545 - z) / .055, 0, 2) ** 2
    zb = 1.617 + .30 * (ax - .012); y = y - .0135 * np.exp(-np.clip((z - zb) / .016, -9, 9) ** 2 * np.where(z > zb, .45, 2.4)) * smoothstep(.112, .082, ax)                     # brow: soft above, undercut below
    ze = 1.597 + .20 * (ax - .045); y = y + .0155 * g(z - ze, .0165) * g(ax - .047, .036); y = y - .019 * g(x, .0105) * smoothstep(1.552, 1.572, z) * smoothstep(1.650, 1.612, z) * (.72 + .28 * smoothstep(1.61, 1.566, z))
    zc = 1.5625 + .30 * (ax - .05); y = y - .0085 * np.exp(-((z - zc) / .012) ** 2 * np.where(z < zc, 2.2, .7)) * smoothstep(.016, .036, ax) * smoothstep(.110, .085, ax)               # cheekbone blades
    y = y - .006 * g(x, .030) * g(z - 1.528, .020) + .0035 * g(ax - .040, .012) * g(z - 1.532, .022); return y
def mask(K):
    M = K.M
    def grid(nr, na):
        r, a = np.meshgrid(np.linspace(0, 1, nr), np.arange(na) / na * 2 * math.pi, indexing='ij'); x = r * .119 * np.cos(a); z = 1.612 + r * np.where(np.sin(a) > 0, .150, .112) * np.sin(a); y = mask_y(x, z) + .030 * np.clip((r - .86) / .14, 0, 1) ** 2; return np.stack([x, y, z], -1)[:, ::-1]
    def ring_of(r): return [V((r * .119 * math.cos(a), mask_y(r * .119 * math.cos(a), 1.612 + r * (.150 if math.sin(a) > 0 else .112) * math.sin(a)), 1.612 + r * (.150 if math.sin(a) > 0 else .112) * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 60)]
    low, hi = weld(gridded('face', grid(21, 48), True), .0004), weld(gridded('face_hi', grid(170, 420), True), .00005); body_ = hexc('#141119')
    def col(P):
        x, y, z = P.T; ax = abs(x); ex = (ax - .046) / .040; ez = (z - 1.602 - .30 * (ax - .046)) / .013; d = np.maximum(np.hypot(ex, ez) - .8, 0); g = np.exp(-(d / 1.05) ** 1.3); up = 1 + .6 * smoothstep(1.600, 1.625, z)                          # ember light of the eyes, spilled on the sockets and the underside of the brow
        c = np.array([1, 1, 1.])[None] * (.75 + .5 * smoothstep(-.165, -.195, y))[:, None]; return c + (g * up * .9)[:, None] * ratio(hexc('#5E260C'), body_)
    lines = [([V((s * x, 0, z)) for x, z in q], w, d) for s in (1, -1) for q, w, d in (([(.030, 1.553), (.047, 1.537), (.052, 1.506)], .0022, -.0013), ([(.098, 1.573), (.084, 1.548), (.066, 1.522)], .0020, -.0012), ([(.012, 1.652), (.050, 1.662), (.098, 1.690)], .0030, .0012))]
    for o in (low, hi):
        P = co(o); cv = np.ones(len(P))
        if o is hi:
            for q, w, d in lines:
                t = _arr(spline([V((p.x, mask_y(p.x, p.z), p.z)) for p in q], 50)); k = cKDTree(t).query(P)[0]; j = cKDTree(t).query(P)[1] / 49.; h = np.exp(-(k / w) ** 2) * smoothstep(0, .3, j) * smoothstep(1, .7, j); P[:, 1] -= d * h; cv -= (.5 if d < 0 else -.3) * h
            set_co(o, P)
        tint(o, M['face'], col(co(o)) * cv[:, None]); rigid(o, 'head')
        if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    low['texel'] = 3.; low['tight'] = 1; low['nocull'] = 1; out = [detailed(low, hi)]
    for s in (1, -1):                                                         # eyes: the same slanted almonds, now with a hot core, a burning edge and a heavy upper lid
        e = sphere('eye', 1, seg=28, rings=14); q = co(e); r = np.hypot(q[:, 0], q[:, 2]); f = lambda a, b: (.046 + a * .038, 1.5985 + min(b, .34 + .2 * a) * .0215 * (1 + .45 * a) + .024 * a)
        xz = np.array([f(a, b) for a, b in q[:, [0, 2]]]); y = mask_y(xz[:, 0], xz[:, 1]); y = np.minimum(y, -.160 + .25 * np.maximum(xz[:, 0] - .046, 0)) - .0015 + q[:, 1] * .0035; set_co(e, np.c_[s * xz[:, 0], y, xz[:, 1]]); s < 0 and e.data.flip_normals()
        k = lambda a, b: smoothstep(a, b, r)[:, None]; core, mid, rimc = np.array(hexc('#FFF1D8')), np.array(hexc('#FFB650')) * .62, np.array(hexc('#FF6A1A')) * .50; c = core * (1 - k(.42, .74)) + mid * (k(.42, .74) - k(.78, .97)) + rimc * k(.78, .97); tint(e, M['glow'], c); rigid(e, 'eyeL0' if s > 0 else 'eyeR0'); out.append(e)
        pts = []
        for a in np.linspace(-1.06, 1.06, 13): x, z = f(a, math.sqrt(max(0, 1 - min(1, a * a)))); pts.append((s * x, float(min(mask_y(x, z), -.160 + .25 * max(x - .046, 0))) - .0030, z + .0012))
        w = np.interp(np.linspace(0, 1, 13), [0, .2, .7, 1], [.0008, .0030, .0032, .0008]); lid, _ = loft('lid', pts, [(0, 0, 1)] * 13, w, w * 1.15, 6); paint(lid, M['face'], color=(.8, .8, .8)); rigid(lid, 'head'); lid['nocull'] = 1; out.append(lid)
    return out

# ---------------------------------------------------------------- halo: eleven cloisonne petals in gold settings, each with a molten seam
def halo(K):
    M = K.M; hc = V((0, .185, 1.655)); out = []; gold = []; ghi = []; En = [np.array(hexc(h)) / np.array(hexc('#F97C22')) for h in ('#7A1E08', '#D9481A', '#F7922E', '#FFD27A')]; prof = ([.115, .135, .2, .262, .29, .33, .36, .385, .405], [.011, .019, .0275, .0348, .0348, .0285, .017, .0085, .0015]); shape = PchipInterpolator(*prof)
    for i in range(11):
        a = math.pi / 2 + (i - 5) * 2 * math.pi / 11; d = V((math.cos(a), 0, math.sin(a))); side = V((-d.z, 0, d.x)); r0, r1 = .115, .36 - .02 * (i % 2); R = lambda t: r0 + t * (r1 + .045 - r0); wd = lambda r: max(.0008, float(shape(r + .02 * (i % 2) * smoothstep(.14, .3, r)))); at = lambda r, x, y: hc + d * r + V((0, .19 * (r - r0) + y, 0)) + side * x
        ts = [0, .06, .2, .38, .50, .60, .72, .84, .93, 1.]
        for face, xs in ((-1, [-1, -.62, -.16, 0, .16, .62, 1]), (1, [-1, 0, 1])):  # enamel lies in a shallow bowl with a raised mid-rib, front and back
            vs, col = [], []
            for t in ts:
                r = R(t); w = wd(r) * .92; u = np.clip((r - r0) / (r1 + .045 - r0), 0, 1); c = np.array([np.interp(u, [0, .45, .80, .97], [e[q] for e in En]) for q in range(3)])
                for x in xs: h = .0042 * (1 - abs(x)) ** .5 * min(1, 5 * (1 - t)) + .0035 * max(0, 1 - abs(x) / .17) * smoothstep(1, .8, t); vs.append(at(r, x * w, face * (.0035 + h))); col.append(c * (.72 if abs(x) == 1 else .82 if abs(x) == .16 else 1.08 if x == 0 else 1))
            m = len(xs); o = from_data('petal', vs, [(j * m + k, j * m + k + 1, (j + 1) * m + k + 1, (j + 1) * m + k) for j in range(len(ts) - 1) for k in range(m - 1)])
            if normals(o)[:, 1].mean() * face < 0: o.data.flip_normals()
            tint(o, M['petal'], np.array(col)); rigid(o, 'head'); out.append(o)
        tt = np.r_[np.linspace(0, .5, 5), np.linspace(.62, .98, 5)]; loop = [at(R(t), wd(R(t)), 0) for t in tt] + [at(R(1) + .004, 0, 0)] + [at(R(t), -wd(R(t)), 0) for t in tt[::-1]]; nr = [_unit(np.array(p) - np.array(at(R(.5), 0, 0))) for p in loop]
        g, _ = loft('setting', loop, nr, .0028, .0064, 4, True); paint(g, M['gold']); gold.append(g)
        b = regrid(np.array([tuple(p) for p in loop])[None].repeat(2, 0), 2, 260, True, 1)[0]; g, t = loft('setting_hi', b, [_unit(p - np.array(at(R(.5), 0, 0))) for p in b], .0026, .0062, 16, True, lambda s, f, u: (.0005 * abs(np.cos(s * math.pi / .0055)) * (abs(np.cos(f)) > .8), .72 + .28 * abs(np.cos(s * math.pi / .0055)))); tint(g, M['gold'], grey(t)); ghi.append(g)
        for sink in (gold, ghi): c, _ = loft('collet', [at(r, 0, 0) for r in (.099, .106, .116, .124)], [(0, 1, 0)] * 4, [.010, .012, .0115, .0075], [.011, .0145, .0165, .0135], 6 if sink is gold else 20, k=3.); paint(c, M['gold']); sink.append(c)
        s = tube('seam', [at(r0 + .03, 0, -.0115), at((r0 + r1) / 2, 0, -.0125), at(r1 - .01, 0, -.0095)], [.0020, .0040, .0012], 6); rigid(s, 'head'); paint(s, M['core']); out.append(s)
    A = np.linspace(0, 2 * math.pi, 41)[:-1]; ring_ = lambda A: [tuple(hc + V((math.cos(a) * .098, 0, math.sin(a) * .098))) for a in A]; h, _ = loft('hub', ring_(A), [(math.cos(a), 0, math.sin(a)) for a in A], .0075, .0100, 6, True, k=2.6); paint(h, M['gold']); gold.append(h)
    A = np.linspace(0, 2 * math.pi, 721)[:-1]; h, t = loft('hub_hi', ring_(A), [(math.cos(a), 0, math.sin(a)) for a in A], .0075, .0100, 28, True, lambda s, f, u: (-.0011 * (abs(np.sin(s * math.pi / .0077 + f * 2)) < .32) * (abs(np.sin(f)) < .75) - .0012 * np.exp(-((abs(np.sin(f)) - .86) / .05) ** 2), 1 - .5 * (abs(np.sin(s * math.pi / .0077 + f * 2)) < .32) * (abs(np.sin(f)) < .75)), k=2.6); tint(h, M['gold'], grey(t)); ghi.append(h)
    o = join('setting', gold); rigid(o, 'head'); o['nocull'] = 1; return out + [detailed(o, join('setting_hi', ghi))]

# ---------------------------------------------------------------- scarf: two fat knitted loops, a front fall and a long tail behind
RIB, ROW = .0080, .0068
def knit(s, w, k=1.):
    """Ribbed knitting: s along the piece, w across it in metres. Height and brightness."""
    r = abs(np.cos(math.pi * w / RIB)); v = .5 + .5 * np.cos(2 * math.pi * (s / ROW + abs((w / RIB) % 1 - .5) * 1.3)); return k * (.0019 * r ** .7 + .0008 * v * r), .46 + .40 * r ** .8 + .20 * v * r
def scarf(K, over):
    M, body = K.M, K.body; out = []; bv = bvh_of(over); wn = lambda nm, W, P: (['chest', 'neck'], np.c_[np.full(len(P), .6), np.full(len(P), .4)])
    for k, (z, rx, ry, ra, rb, t, ph) in enumerate(((1.474, .124, .124, .034, .040, .017, .7), (1.424, .144, .142, .033, .039, .020, 3.6))):
        def path(n): a = np.arange(n) / n * 2 * math.pi; q = np.stack([np.cos(a) * rx, np.sin(a) * ry, z + t * np.sin(a + ph) - .024 * np.maximum(0, -np.sin(a)) - .010 * np.maximum(0, np.cos(a + 1.1 + k * 2)) ** 3], 1); nr = np.stack([np.cos(a), np.sin(a), np.full(n, .25 - .35 * k)], 1); g = 1 + .10 * np.sin(a * 3 + k * 2) + .06 * np.sin(a * 7 + 1 + k); return a, q, nr, g
        def fold(s, f, u, det=True, per=2 * math.pi * .037):
            a = u * 2 * math.pi; tw = 1.1 * np.sin(a + .8 * k) + .5 * np.sin(2 * a + k) + .35 * np.sin(5 * a + 2 * k); q = abs(np.cos(1.5 * f + tw * (1 + 0 * f) + .9 * k)) ** .75; q = q * np.ones_like(f); h = .0135 * (q - .62) + .0035 * np.sin(4 * f + 3 * a); tn = .70 + .30 * smoothstep(.05, .5, q)
            if det: w = f * per; kh, kt = knit(s, w * round(per / RIB) * RIB / per); h = h + kh; tn = tn * kt * 1.12
            return h, tn
        a, q, nr, g = path(66); lo, _ = loft('loop', q, nr, ra * g, rb * g, 16, True, lambda s, f, u: fold(s, f, u, False)); a, q, nr, g = path(600); hi, tn = loft('loop_hi', q, nr, ra * g, rb * g, 168, True, fold); tint(hi, M['accent'], grey(tn)); paint(lo, M['accent']); copy_weights(body, lo, 0, wn); lo['texel'] = 2.4; lo['nocull'] = 1; out.append(detailed(lo, hi))
    def fall(name, chain, w0, w1, front):
        C = np.array([tuple(p) for p in spline(([(.048, -.128, 1.425)] if front else [(.04, .07, 1.455)]) + chain['pts'], 40)]); sg = -1 if front else 1
        for i, c in enumerate(C):                                               # lies on the cloth below it, never inside
            h = [bv.ray_cast(V((c[0] + x, sg * 2, c[2])), V((0, -sg, 0)), 4)[0] for x in (-.04, 0, .04)]; h = [p.y for p in h if p]
            if h and front: C[i, 1] = min(c[1], min(h) - .010)
            if not front: C[i, 1] = min(c[1], .185 + .19 * max(0, (1.655 - c[2]) / .96 - .115) - .022 + 3 * max(0, 1.24 - c[2]))   # the tail hangs under the lowest petals
        for _ in range(8): C[1:-1] = (C[1:-1] * 2 + C[:-2] + C[2:]) / 4
        L = np.linalg.norm(np.diff(C, axis=0), axis=1).sum(); last = f"{chain['name']}{len(chain['pts']) - 2}"; bones = [f"{chain['name']}{i}" for i in range(len(chain['pts']) - 1)]
        def res(n): t = np.linspace(0, 1, n); q = np.stack([np.interp(t, np.linspace(0, 1, 40), C[:, i]) for i in range(3)], 1); w = w0 + (w1 - w0) * smoothstep(0, .7, t); return q, [(0, sg, .0)] * n, np.interp(t, [0, .12, 1], [.013, .009, .0068]), w
        def fn(det):
            def f(s, ph, u):
                x = np.sin(ph); q = np.sign(np.cos(ph)); gather = smoothstep(.75, 0, u); h = q * (.0075 * np.sin(x * 6.5 + 1.2 * np.sin(u * 4) + sg) * (.35 + .65 * gather) + .004 * np.sin(x * 3 - u * 7)); tn = .80 + .2 * smoothstep(-.005, .004, h * q)
                if det:
                    w = x * (w0 + (w1 - w0) * smoothstep(0, .7, u)); kh, kt = knit(s, w); e = smoothstep(L - .026, L - .022, s); kh2 = .0022 * abs(np.cos(math.pi * s / .0065)) ** .7; h = h + (kh * (1 - e) + kh2 * e) * (abs(x) < .97); tn = tn * (kt * (1 - e) + (.5 + .45 * abs(np.cos(math.pi * s / .0065))) * e) * 1.12
                return h, tn
            return f
        q, n_, ra, rb = res(30); lo, _ = loft(name, q, n_, ra, rb, 14, False, fn(False), 3.); q, n_, ra, rb = res(int(L / .0017)); hi, tn = loft(name + '_hi', q, n_, ra, rb, 220, False, fn(True), 3.); tint(hi, M['accent'], grey(tn)); paint(lo, M['accent']); chain_weights(lo, bones, chain['pts'], 'chest'); lo['texel'] = 2.4; lo['nocull'] = 1; out.append(detailed(lo, hi))
        P = co(lo); e = V(C[-1]); d = (V(C[-1]) - V(C[-4])).normalized(); f0, f1 = [], []; rn = np.random.RandomState(7 + front)
        for i in range(12):                                                     # twisted fringe knotted into the last row
            x = -1 + 2 * (i + .5) / 12; a = e + V((x * w1 * .95, 0, 0)); a = V(P[np.argmin(((P - np.array(a)) ** 2).sum(1))]) * .35 + a * .65 - d * .006; ln = .050 + .020 * rn.rand(); q = [a, a + d * .012 + V((0, 0, -.002)), a + d * ln * .5 + V((.004 * rn.randn(), .004 * rn.randn(), 0)), a + d * ln + V((.006 * rn.randn(), .006 * rn.randn(), 0))]; tone = .78 + .3 * rn.rand()
            t0, _ = loft('fr', spline(q, 5), [(0, 1, 0)] * 5, [.0045, .0034, .0040, .0036, .0016], [.0045, .0034, .0040, .0036, .0016], 5); t1, t = loft('fr_hi', spline(q, 50), [(0, 1, 0)] * 50, np.interp(np.linspace(0, 1, 50), np.linspace(0, 1, 5), [.0045, .0034, .0040, .0036, .0016]), np.interp(np.linspace(0, 1, 50), np.linspace(0, 1, 5), [.0045, .0034, .0040, .0036, .0016]), 14, False, lambda s, f, u: (.0008 * np.cos(2 * f + s * 520), .74 + .26 * np.cos(2 * f + s * 520)))
            paint(t0, M['accent']); paint(t1, M['accent'], color=(1, 1, 1)); tint(t1, M['accent'], np.r_[grey(t * tone), np.ones((len(t1.data.vertices) - len(t), 3))]); f0.append(t0); f1.append(t1)
        lo = join('fringe', f0); rigid(lo, last); lo['nocull'] = 1; out.append(detailed(lo, join('fringe_hi', f1)))
    fall('fallF', K.front, .034, .056, 1); fall('fallB', K.tail, .040, .070, 0); return out

def build(out, prev=None):
    K = start(); legs = pants(K); body_ = jacket(K) + limbs(K); cape = cloak(K, legs[0]); shawl = mantle(K); belt = waist(K, [legs[0], body_[0]])
    parts = legs + body_ + belt + shawl + cape + scarf(K, shawl[0]) + hood(K) + mask(K) + halo(K)
    budget(parts, 43500); bake.POST = embroidery(K); bake_ao(parts, 40, .3)
    if prev: preview(prev, prev_views, res=(620, 900), samples=16)
    return finish(parts, K.rig, out)
prev_views = ((28, 1.0, 4.2, None), (36, 1.58, 1.75, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None))
