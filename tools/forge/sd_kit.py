"""Seekdeep's tool box: distance fields, a mesher for them, and the frame (joints) everything is built on. Blender space: he faces -Y, +X is his left, z up, metres.
He is modelled exactly as in the picture (big gauntlet, pipe and eye crack on his left, +X). The game shows a fighter's right side to the camera, so deepseek.py mirrors him at the very end."""
from core import *
from scipy.ndimage import gaussian_filter1d
# ---------------------------------------------------------------- numpy helpers, all on arrays of points
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k / 4
def smax(a, b, k): return -smin(-a, -b, k)
def bell(x, s): return np.exp(-(x / s) ** 2)
def ell(P, c, r, e=2.):
    """Distance to a rounded box / ellipsoid: e = 2 round, 3 boxy."""
    q = np.abs((P - np.array(c)) / np.array(r)) + 1e-6; n = (q ** e).sum(1) ** (1 / e); g = np.sqrt((((n[:, None] ** (1 - e)) * q ** (e - 1) / np.array(r)) ** 2).sum(1)); return (n - 1) / np.maximum(g, 1e-6)
def cap(P, a, b, ra, rb):
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip((P - a) @ d / (d @ d), 0, 1); return np.linalg.norm(P - a - t[:, None] * d, axis=1) - (ra + (rb - ra) * t)
def vnoise(P, sc, seed=0):
    """Smooth value noise, about -1..1, blotches 1/sc metres wide."""
    q = P * sc + seed * 17.13 + 100; i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); out = 0.
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                h = ((i[:, 0] + dx) * 73856093) ^ ((i[:, 1] + dy) * 19349663) ^ ((i[:, 2] + dz) * 83492791) ^ (seed * 7919 + 1013); h = ((h ^ (h >> 13)) * 1274126177) & 0x7fffffff; h = (h ^ (h >> 16)) & 0xffff
                out = out + h / 32767.5 * (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
    return out - 1
def fog(P, sc, seed=0, oct=3): return sum(vnoise(P, sc * 2.03 ** k, seed + k) * .5 ** k for k in range(oct)) * 1.2
def net(D, org, h):
    """Surface nets: a grid of distances -> (points, quads) of its zero surface, facing out."""
    S = D < 0; n = np.array(D.shape); c = np.zeros(n - 1, np.int8)
    for o in np.ndindex(2, 2, 2): c += S[tuple(slice(o[k], n[k] - 1 + o[k]) for k in range(3))]
    A = np.argwhere((c > 0) & (c < 8)); ix = np.full(n - 1, -1, np.int64); ix[tuple(A.T)] = np.arange(len(A)); acc = np.zeros((len(A), 3)); cnt = np.zeros(len(A))
    for ax in range(3):
        for u in (0, 1):
            for v in (0, 1):
                o = np.insert([u, v], ax, 0); p = A + o; q = p.copy(); q[:, ax] += 1; a, b = D[tuple(p.T)], D[tuple(q.T)]; m = (a < 0) != (b < 0); t = a[m] / (a[m] - b[m]); w = p[m].astype(float); w[:, ax] += t; acc[m] += w; cnt[m] += 1
    F = []
    for ax in range(3):
        s0, s1 = [slice(1, -1)] * 3, [slice(1, -1)] * 3; s0[ax] = slice(0, -1); s1[ax] = slice(1, None); a, b = S[tuple(s0)], S[tuple(s1)]; u, v = (ax + 1) % 3, (ax + 2) % 3
        for sg, m in ((1, a & ~b), (-1, ~a & b)):
            e = np.argwhere(m) + 1; e[:, ax] -= 1; q = []
            for du, dv in ((1, 1), (0, 1), (0, 0), (1, 0)): w = e.copy(); w[:, u] -= du; w[:, v] -= dv; q.append(ix[tuple(w.T)])
            F.append(np.stack(q if sg > 0 else q[::-1], 1))
    return org + acc / cnt[:, None] * h, np.concatenate(F)
def quick(name, P, F):
    """Mesh from arrays, without the slow python lists."""
    me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', np.asarray(P, np.float32).ravel()); k = F.shape[1]; me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F), dtype=np.int32) * k); me.update(calc_edges=True); me.validate(); me.shade_smooth(); return link(bpy.data.objects.new(name, me))
def tint(o, mat, c):
    """paint() with a whole array of linear colours."""
    o.data.materials.clear(); o.data.materials.append(mat); [o.data.color_attributes.remove(a) for a in list(o.data.color_attributes)]; at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); q = np.ones((len(o.data.vertices), 4)); q[:, :3] = c; at.data.foreach_set('color', q.ravel()); return o
def graph(o): e = np.empty(len(o.data.edges) * 2, dtype=np.int64); o.data.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def relax(o, w, n=6, f=.5):
    """Smooths only where w (0..1 per point) says so."""
    e = graph(o); P = co(o); m = len(P); deg = np.maximum(np.bincount(e.ravel(), minlength=m), 1)[:, None]; w = np.broadcast_to(w, (m,))[:, None]
    for _ in range(n): S = np.stack([np.bincount(e[:, 0], P[e[:, 1], i], m) + np.bincount(e[:, 1], P[e[:, 0], i], m) for i in range(3)], 1) / deg; P = P + (S - P) * f * w
    set_co(o, P); return o
def swing(P): return np.arctan2(P[:, 0], -(P[:, 1] + .03))                      # angle round the body, 0 in front
def clean(o):
    """Takes out pairs of triangles that lie back to back on the same three points (the reducer leaves some): the unwrapper cannot lay them flat."""
    t = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', t); _, inv, n = np.unique(np.sort(t.reshape(-1, 3), 1), axis=0, return_inverse=True, return_counts=True); bad = set(np.flatnonzero(n[inv.ravel()] > 1).tolist())
    if bad: bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update(); print('back to back', o.name, len(bad))
# ---------------------------------------------------------------- the frame: shoulders 6 cm further out, arms 15 degrees off the body, hips and feet wider
SP = np.array((.185, .012, 1.335)); TURN = 15 * D2R
LEG = float(os.environ.get('SDLEG', 1.))                                       # length of the legs between hip and ankle, 1 = the old rest pose
DROP = .8 * (1 - LEG)                                                          # how much lower everything above the hips then sits
def reframe(p, arm=0.):
    """One joint of the human sculpt -> his frame (standard height: the legs are shortened later by legz)."""
    q = np.array(p, float); s = -1. if q[0] < 0 else 1.; q[0] *= s; a = TURN * arm; d = q - SP; c, n = math.cos(a), math.sin(a); o = np.array((SP[0] + d[0] * c - d[2] * n + .060 * arm, q[1], SP[2] + d[2] * c + d[0] * n))
    o[0] += float(np.interp(o[2], [0, .085, .47, .885, 1.0, 1.15], [.075, .075, .062, .030, .020, 0])) * float(ss(.0, .07, o[0])) * (1 - arm); f = float(ss(.15, .07, o[2])) * (1 - arm); o[0] += (q[0] - .17) * .30 * f; o[1] += (q[1] - .052) * .16 * f; o[0] *= s; return o
JT = {k: reframe(v, 1. if k in ('shoulder', 'elbow', 'wrist', 'hand') else 0.) for k, v in J_MALE.items()}      # at standard height: the upper body is designed here
def low(p): return (float(p[0]), float(p[1]), float(p[2]) - DROP)                # a point of the trunk, arms or head, standard height -> final height
def _joints():
    J = {k: low(v) for k, v in JT.items()}; h, k, a = JT['hip'], JT['knee'], JT['ankle']; k1 = h + (k - h) * LEG; a1 = k1 + (a - k) * LEG; d = a1 - a; d[2] = 0    # shorter bones, the same directions
    J['hip'] = low(h); J['knee'] = low(k1); J['ankle'] = (float(a1[0]), float(a1[1]), float(a1[2] - DROP)); [J.__setitem__(n, tuple(float(c) for c in JT[n] + d)) for n in ('ball', 'toe')]; return J
J = _joints()                                                                  # final joints, what the rig is built from
def outw(o):
    """Turns a closed piece right side out."""
    me = o.data; me.calc_loop_triangles(); P = co(o); t = np.array([tuple(q.vertices) for q in me.loop_triangles]); P = P - P.mean(0); v = np.einsum('ij,ij->i', P[t[:, 0]], np.cross(P[t[:, 1]], P[t[:, 2]])).sum(); v < 0 and me.flip_normals(); return o
# ---------------------------------------------------------------- marks follow the pieces they were drawn on
def mark_state(): import plates as A; return {k: len(v) for k, v in A.MARKS.items()}
def move_marks(st, fn):
    import plates as A
    for k, L in A.MARKS.items(): L[st.get(k, 0):] = [(np.asarray(fn(l[0].astype(float)), np.float32),) + l[1:] for l in L[st.get(k, 0):]]
def twins(o):
    """The full-detail twin and the extras of a part."""
    return [bpy.data.objects[n] for n in [o.get('hi', '')] + o.get('ex', '').split('|') if n and n in bpy.data.objects]
def shift_z(parts, st, dz):
    for o in parts: [set_co(q, co(q) + (0, 0, dz)) for q in [o] + twins(o)]
    move_marks(st, lambda p: p + (0, 0, dz)); return parts
SWAP = lambda n: n[:-2] + ('.R' if n[-1] == 'L' else '.L') if n[-2:] in ('.L', '.R') else {'beltL0': 'beltR0', 'beltR0': 'beltL0', 'beltL1': 'beltR1', 'beltR1': 'beltL1', 'eyeL0': 'eyeR0', 'eyeR0': 'eyeL0', 'lidL0': 'lidR0', 'lidR0': 'lidL0', 'browL0': 'browR0', 'browR0': 'browL0'}.get(n, n)
def flip_x(parts, st=None):
    """Turns pieces into their mirror image: shape, twins, extras, bones and marks."""
    for o in parts:
        for q in [o] + twins(o): set_co(q, co(q) * (-1, 1, 1)); q.data.flip_normals()
        names = [g.name for g in o.vertex_groups]
        for i, g in enumerate(o.vertex_groups): g.name = '_%d' % i
        for i, g in enumerate(o.vertex_groups): g.name = SWAP(names[i])
    move_marks(st or {}, lambda p: p * (-1, 1, 1)); return parts
# ---------------------------------------------------------------- his big hands: same bone names, knuckles 4.4 cm apart (left hand, standard height)
def big_fingers():
    w, e = np.array(JT['wrist']), np.array(JT['elbow']); ax = np.array(JT['hand']) - w; ax /= np.linalg.norm(ax); K0, K3 = np.array((.602, -.129, .875)), np.array((.609, -.066, .858)); ac = K0 - K3; ac -= ax * (ac @ ax); ac /= np.linalg.norm(ac); pn = np.cross(ac, ax); pn = pn if pn[0] < 0 else -pn; F = []
    def run(p, d, n, L): out = [p]; [(out.append(out[-1] + (d * math.cos(a) + n * math.sin(a)) * l)) for l, a in zip(L, (.05, .16, .28))]; return out[::-1]
    td = ax * .52 + ac * .50 + pn * .70; td /= np.linalg.norm(td); tn = pn - td * (pn @ td); tn /= np.linalg.norm(tn); F.append(run(w + ax * .044 + ac * .070 + pn * .034, td, tn, (.054, .050, .046)))
    for o, a, k in ((.120, .078, 1.16), (.126, .026, 1.20), (.122, -.026, 1.16), (.112, -.076, 1.04)): F.append(run(w + ax * o + ac * a, ax, pn, [q * k for q in (.056, .042, .034)]))
    return F, ax, ac, pn
