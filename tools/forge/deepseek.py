"""SeekDeep: a sumo grand champion who happens to be a whale. One fused body of fat over muscle, a scarred blue hide, a pleated pale throat and belly,
a mouth that opens, violet mawashi under a champion's white rope, red gloves.
How it is made: the human sculpt (arms and legs), a barrel trunk, a whale's head and a tail are distance fields, blended into one skin (`Whale.field`).
The same fields give the skin weights and tell the painter (`hide_paint`) where lips, pleats and the pale belly are."""
from core import *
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
def group_weights(o, names, W, top=4, smooth=0): return set_weights(o, names, W, top, smooth)
# ---------------------------------------------------------------- the frame: wider, with the limbs held off the fat body
SP = np.array((.185, .012, 1.335)); TURN = 15 * D2R
def arm_mask(P): x, z = np.abs(P[:, 0]), P[:, 2]; b = np.where(z < 1.2, .19 + (1.2 - z) * .24, .19 - (z - 1.2) * .22); return ss(b - .02, b + .035, x) * ss(.60, .64, z)
def reframe(P, arm=None):
    """Human sculpt -> sumo frame: shoulders 6 cm out and the arms 15 degrees further from the body, hips and feet wider, broad feet. All the animation reads is the direction of each bone at rest, and that moves along."""
    P = np.asarray(P, float).reshape(-1, 3); s = np.where(P[:, 0] < 0, -1., 1.); q = P.copy(); q[:, 0] *= s; m = arm_mask(P) if arm is None else np.full(len(P), float(arm)); a = TURN * m; d = q - SP; c, n = np.cos(a), np.sin(a)
    A = np.stack([SP[0] + d[:, 0] * c - d[:, 2] * n + .060 * m, q[:, 1], SP[2] + d[:, 2] * c + d[:, 0] * n], 1); z, x = q[:, 2], q[:, 0]
    sh = np.interp(z, [0, .085, .47, .885, 1.0, 1.15], [.075, .075, .062, .030, .020, 0]) * ss(.0, .07, x) * (1 - m); A[:, 0] += sh; ft = ss(.15, .07, z) * (1 - m); A[:, 0] += (x - .17) * .30 * ft; A[:, 1] += (q[:, 1] - .052) * .16 * ft
    A[:, 0] *= s; return A
TZ = [.70, .76, .84, .90, .97, 1.05, 1.13, 1.21, 1.29, 1.36, 1.42, 1.48, 1.56, 1.66]
TX = [.02, .12, .218, .270, .314, .340, .334, .314, .296, .272, .258, .246, .22, .12]
TF = [.02, .08, .168, .235, .342, .412, .408, .372, .334, .312, .312, .315, .28, .12]
TB = [.02, .10, .178, .200, .205, .206, .206, .210, .220, .232, .245, .250, .22, .12]
MOUTH = ([0, .08, .16, .24, .31, .45], [1.604, 1.613, 1.630, 1.612, 1.574, 1.52])            # height of the bite along the jaw
GAPE = ([0, .10, .19, .25, .30, .315, .34], [.017, .019, .015, .009, .003, -.004, -.03])     # half the gap between the lips
BX = np.linspace(0, .5, 501); BZ, BG = [np.convolve(np.pad(np.interp(BX, *t), 25, 'reflect' if t is MOUTH else 'edge'), np.ones(51) / 51, 'valid') for t in (MOUTH, GAPE)]
EYE = V((.158, -.262, 1.692)); EYAW = 36 * D2R; ER = .0285
class Whale:
    def __init__(s, body):
        """body: the untouched sculpt at a fine level."""
        P, N = co(body), normals(body); x, z = np.abs(P[:, 0]), P[:, 2]; m = arm_mask(P); leg = ss(.98, .86, z) * (1 - m); R = reframe(P); e = reframe(P + N * .002) - R; e /= np.linalg.norm(e, axis=1, keepdims=True); d = np.linalg.norm(P * [[1, 0, 0]] * np.sign(P[:, :1]) + P * [[0, 1, 1]] - SP, axis=1)
        s.bulk = m * np.interp(d, [0, .06, .14, .22, .27, .34, .42, .49, .60], [.066, .068, .052, .038, .026, .038, .028, .012, .004]) + leg * np.interp(z, [0, .05, .10, .20, .33, .42, .47, .54, .68, .80, .90], [.003, .006, .020, .034, .050, .040, .032, .042, .064, .066, .044]) + (1 - m) * (1 - leg) * .012
        s.P, s.N, s.tree = R, e, cKDTree(R); s.arm, s.leg = m, leg
        f = np.array((math.sin(EYAW), -math.cos(EYAW), 0)); t = np.linspace(-.06, .10, 400); d = s.skull(np.array(EYE) + t[:, None] * f)[0]; k = t[np.argmax(d > -.004)]; EYE[:] = V(np.array(EYE) + f * k); print('eye', tuple(EYE), 'moved', k)      # the ball sits with a third of it out of the face
    def human(s, P):
        d, i = s.tree.query(P, 4, workers=2); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); h = ((P[:, None] - s.P[i]) * s.N[i]).sum(2); h = (h * w).sum(1); far = d[:, 0] > .05; h = np.where(far, np.sign(h) * d[:, 0], h); return h - (s.bulk[i] * w).sum(1), (s.arm[i] * w).sum(1), (s.leg[i] * w).sum(1)
    @staticmethod
    def trunk(P):
        x, y, z = np.abs(P[:, 0]), P[:, 1] - .005, P[:, 2]; zz = np.linspace(TZ[0], TZ[-1], 240); k = np.ones(21) / 21; g = lambda t: np.interp(z, zz, np.convolve(np.pad(np.interp(zz, TZ, t), 10, 'edge'), k, 'valid')); a, b = g(TX), np.where(y < 0, g(TF), g(TB)); e = 2.25
        q0, q1 = x / a + 1e-6, np.abs(y) / b + 1e-6; n = (q0 ** e + q1 ** e) ** (1 / e); G = n ** (1 - e) * np.hypot(q0 ** (e - 1) / a, q1 ** (e - 1) / b); d = (n - 1) / np.maximum(G, 1e-6) * .9; d = np.maximum(d, np.maximum(TZ[0] - z, z - TZ[-1]))
        Q = np.stack([x, P[:, 1], z], 1); pec = ell(Q, (.135, -.222, 1.285), (.125, .100, .085), 2.2); d = smin(d, pec, .035); d = smin(d, ell(Q, (.115, .110, .905), (.135, .145, .115), 2.1), .04)                     # breast pads, buttocks
        return smin(d, ell(Q, (.13, .085, 1.33), (.14, .115, .12), 2.1), .05)                                                                                                       # the slab of the shoulder blades
    @staticmethod
    def along(P): return np.abs(P[:, 0]) + .5 * np.maximum(0, P[:, 1] + .25)
    def skull(s, P):
        """The head without mouth and eye holes, and its two halves."""
        Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); up = smin(ell(Q, (0, .020, 1.695), (.246, .290, .195), 2.3), ell(Q, (0, -.195, 1.662), (.206, .248, .098), 2.3), .15)
        b0, b1, b2 = (.088, -.386, 1.700), (.178, -.330, 1.737), (.214, -.165, 1.768); br = smin(cap(Q, b0, b1, .020, .037), cap(Q, b1, b2, .037, .020), .02); up = smin(up, br, .038)                       # the scowling ridge over the eyes
        up = smin(up, ell(Q, (.160, -.225, 1.640), (.066, .085, .026), 2), .05)                                                                                                       # cheek
        lo = smin(ell(Q, (0, -.145, 1.550), (.262, .300, .100), 2.45), ell(Q, (0, -.060, 1.470), (.246, .290, .120), 2.2), .09); return smin(up, lo, .028), up, lo                       # jaw and the fat of the throat
    @staticmethod
    def tailc():
        return np.array([tuple(p) for p in spline([V(p) for p in TAIL], 51)]), np.interp(np.linspace(0, 1, 51), [0, .2, .45, .75, 1], [.130, .118, .092, .056, .040])
    def tail(s, P):
        out = np.full(len(P), .5); m = P[:, 1] > .05; Q = P[m] * [1.22, 1, 1]; C, R = s.tailc(); d = None
        for i in range(50): e = cap(Q, C[i], C[i + 1], R[i], R[i + 1]); d = e if d is None else np.minimum(d, e)
        # flukes: a broad swept T across the end of the tail
        f = C[-1] - C[-5]; f /= np.linalg.norm(f); up = np.array((0, f[2], -f[1])); q = P[m] - C[-1]; x = np.abs(q[:, 0]); t = np.clip(x / .315, 0, 1); w = q @ f; h = q @ up + .05 * t ** 2 - .012 * np.sin(t * 5)
        L = -.075 + .205 * t ** 1.45; T = .050 + .050 * ss(0, .22, t) + .045 * t ** 2.2 - .018 * np.sin(np.clip(t * 1.1, 0, 1) * math.pi) + .006 * np.sin(x * 62) * ss(.05, .2, t); mid, hf = (L + T) / 2, np.maximum((T - L) / 2, .004)
        c = (w - mid) / hf; th = np.maximum((.017 - .010 * t) * np.sqrt(np.clip(1 - np.abs(c) ** 2.4, 0, 1)), .0045); o = np.maximum(np.maximum(np.abs(w - mid) - hf, 0), np.maximum(x - .315, 0)); fl = np.where(o > 0, np.hypot(o, np.maximum(np.abs(h) - .0045, 0)) - .001, np.abs(h) - th) * .9
        out[m] = smin(d / 1.12, fl, .035); return out
    @staticmethod
    def fin(P):
        q = P - [0, .075, 1.872]; x, w, h = np.abs(q[:, 0]), q[:, 1], q[:, 2]; t = np.clip(h / .155, 0, 1); L = -.095 + .215 * t ** 1.5; T = .085 - .034 * np.sin(t * math.pi) + .052 * t ** 2.5 - .010 * bell(h - .060, .006) - .007 * bell(h - .094, .005); mid, hf = (L + T) / 2, np.maximum((T - L) / 2, .004)
        c = (w - mid) / hf; th = np.maximum((.026 - .018 * t) * np.sqrt(np.clip(1 - np.abs(c) ** 2.2, 0, 1)), .0045); o = np.maximum(np.maximum(np.abs(w - mid) - hf, 0), np.maximum(h - .155, 0)); d = np.where(o > 0, np.hypot(o, np.maximum(x - .0045, 0)) - .001, x - th) * .9; return np.where(h < -.05, .2, d)
    @staticmethod
    def bite(P): a = Whale.along(P); return np.interp(a, BX, BZ), np.interp(a, BX, BG), a
    def field(s, P, full=False):
        hu, arm, leg = s.human(P); tr = s.trunk(P); hd, up, lo = s.skull(P); tl = s.tail(P); b = smin(hu, tr, .05); b = smin(b, tl, .075); b = smin(b, hd, .085); b = smin(b, s.fin(P), .045)
        if full: return dict(hu=hu, arm=arm, leg=leg, tr=tr, hd=hd, tl=tl, skin=b)
        zm, g, a = s.bite(P); dz = P[:, 2] - zm; dep = -hd; near = np.exp(-(np.maximum(0, dep) / .03) ** 2) * ss(.34, .28, a) * (P[:, 1] < -.03)
        b = b - .0065 * bell(np.abs(dz) - np.maximum(g, 0) - .013, .011) * near * np.where(dz > 0, 1.15, 1.)                                                              # rolled lips, the upper one heavier
        G = np.where(g > 0, g + np.where(dz > 0, .010, .016) * ss(.030, .055, dep) * ss(.30, .22, a), g); cav = np.maximum(np.abs(dz) - G, dep - .135); cav = np.where(P[:, 1] > -.02, .1, cav); b = smax(b, -cav, .010)
        Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - np.array(EYE); f = np.array((math.sin(EYAW), -math.cos(EYAW), 0)); r = np.array((math.cos(EYAW), math.sin(EYAW), 0)); u = Q[:, 2] - .34 * (Q @ r); sk = (np.sqrt(((Q @ r) / .037) ** 2 + (u / .0225) ** 2 + ((Q @ f) / .060) ** 2) - 1) * .025; sk = np.minimum(sk, np.linalg.norm(Q, axis=1) - ER - .0055); return smax(b, -sk, .007)   # eye holes
    def mesh(s, h=.0045):
        """The fused skin: fine blocks only where a coarse look says the surface runs."""
        lo, hi = np.array((0, -.47, -.03)), np.array((.78, .76, 2.08)); k = 5; H = h * k; nc = np.ceil((hi - lo) / H).astype(int); g = np.stack(np.meshgrid(*[np.arange(n + 1) for n in nc], indexing='ij'), -1).reshape(-1, 3); Dc = s.field(lo + g * H).reshape(nc + 1)
        full = np.repeat(np.repeat(np.repeat(Dc[:-1, :-1, :-1], k, 0), k, 1), k, 2).astype(np.float32); mn = Dc[:-1, :-1, :-1].copy(); mx = mn.copy()
        for o in np.ndindex(2, 2, 2): q = Dc[tuple(slice(o[i], nc[i] + o[i]) for i in range(3))]; mn = np.minimum(mn, q); mx = np.maximum(mx, q)
        c = lo + (np.argwhere(mn < 9) + .5) * H; z = np.argwhere((mn < .035) & (mx > -.035)); off = np.stack(np.meshgrid(*[np.arange(k)] * 3, indexing='ij'), -1).reshape(-1, 3); q = (z[:, None] * k + off).reshape(-1, 3)
        for i in range(0, len(q), 400000): b = q[i:i + 400000]; full[tuple(b.T)] = s.field(lo + b * h)
        full = np.concatenate([full[:0:-1], full], 0); P, F = net(full, np.array((-(len(full) // 2) * h, lo[1], lo[2])), h); print('skin', len(P), 'points from', len(q), 'samples'); return P, F
TAIL = [(0, .12, .98), (0, .27, .93), (0, .42, .96), (0, .55, 1.08), (0, .63, 1.25), (0, .66, 1.42)]
JAW, BELLY = 'jaw', 'belly'; HIDE_TRIS = 22000
JOINTS = {k: tuple(float(c) for c in reframe(v, 1. if k in ('shoulder', 'elbow', 'wrist', 'hand') else 0.)[0]) for k, v in J_MALE.items()}
# ---------------------------------------------------------------- sculpting on the fused skin
def graph(o): e = np.empty(len(o.data.edges) * 2, dtype=np.int64); o.data.edges.foreach_get('vertices', e); return e.reshape(-1, 2)
def relax(o, w, n=6, f=.5):
    """Smooths only where w (0..1 per point) says so."""
    e = graph(o); P = co(o); m = len(P); deg = np.maximum(np.bincount(e.ravel(), minlength=m), 1)[:, None]; w = np.broadcast_to(w, (m,))[:, None]
    for _ in range(n): S = np.stack([np.bincount(e[:, 0], P[e[:, 1], i], m) + np.bincount(e[:, 1], P[e[:, 0], i], m) for i in range(3)], 1) / deg; P = P + (S - P) * f * w
    set_co(o, P); return o
def swing(P): return np.arctan2(P[:, 0], -(P[:, 1] + .03))                      # angle round the body, 0 in front
PITCH = 150 * D2R / 26                                                         # 26 throat grooves over the front 150 degrees
def pleats(P):
    """(0 on a ridge .. 1 in the bottom of a groove, wide; the same, narrow; how deep they run here). One set of lines from the lower lip down the throat and chest to just above the navel."""
    a = swing(P); z = P[:, 2]; u = a / PITCH + .5 + .16 * vnoise(P, 4.2, 3) + .05 * vnoise(P, 13, 4); i = np.round(u); d = np.abs(u - i); r = (np.sin(i * 127.1 + 3.3) * 43758.55) % 1.; zm, g, al = Whale.bite(P)
    k = ss(.030, .065, zm - z) * ss(0, .07, z - 1.045 - .13 * r ** 2 - .05 * np.abs(a) ** 2 - .25 * (r > .86)) * ss(1.34, 1.18, np.abs(a) + .05 * (r - .5)); return bell(d, .125), bell(d, .060), k
def sculpt(o, W):
    """Fat over muscle, folds, pleats, the whale's face: displacement along the normal, in metres."""
    P, N = co(o), normals(o); F = W.field(P, True); x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; arm = F['arm'] * ss(.00, .03, F['tr']); leg = F['leg']; body = (1 - ss(.15, .6, arm)) * ss(.05, -.0, np.maximum(F['hd'] - .30, 0)); front, back = ss(.25, .7, -N[:, 1]), ss(.1, .6, N[:, 1])
    fold = ss(.055, .0, np.abs(F['hu'] - F['tr'])) * ss(1.38, 1.28, z) * ss(.18, .24, x) + ss(.05, .0, np.abs(x)) * ss(.90, .84, z) * ss(.60, .68, z) * 1.; relax(o, np.clip(fold, 0, 1), 30); relax(o, .35, 2); P, N = co(o), normals(o); a = swing(P); A = np.abs(a)
    tail = ss(.02, -.01, F['tl']) * ss(.24, .30, y); d = np.zeros(len(P)); wob = .012 * vnoise(P, 7, 9)
    # chest and belly: hanging breast pads with a crease under them, a roll of fat round the flanks, folds, navel
    zc = 1.250 - .050 * np.cos(np.clip((x - .135) / .135, -1.2, 1.2) * 1.5) + wob; pc = ss(.20, .08, np.abs(x - .125)) * front * body; d += pc * (.014 * bell(z - zc - .045, .040) - .010 * bell(z - zc, .009)); d -= .010 * bell(x, .016) * bell(z - 1.28, .07) * front * body
    side = ss(.95, 1.3, A) * ss(2.9, 2.0, A) * body * (1 - tail)
    for z0, h, s0, c, amp in ((1.140, .016, .030, 1.188, .011), (1.058, .012, .030, 1.100, .010)): d += side * (h * bell(z - z0 - wob, s0) - amp * bell(z - c - wob - .02 * np.cos(A * 2), .0075))
    d -= .018 * bell(np.hypot(x / .55, (z - 1.022)), .020) * front; d -= .004 * bell(np.hypot(x, (z - 1.022) * 1.6), .05) * front
    # back: furrow of the spine, shoulder blades, two rolls at the nape
    nape = ss(1.9, 2.5, A) * body * (1 - tail); d -= .011 * bell(x, .016) * ss(1.06, 1.14, z) * ss(1.44, 1.36, z) * back * body; d += .012 * bell(np.hypot((x - .125) / .075, (z - 1.30) / .075), 1) * back * body; d -= .008 * bell((x - .215) + (z - 1.24) * .55, .012) * ss(1.12, 1.18, z) * ss(1.36, 1.28, z) * back * body
    for z0, h in ((1.435, .013), (1.515, .013)): d += nape * h * bell(z - z0 - wob - .02 * np.cos(A * 3), .030)
    for c in (1.392, 1.475, 1.556): d -= nape * .011 * bell(z - c - wob - .02 * np.cos(A * 3), .0075)
    # arms and legs: what the thick layer of fat washed out, put back
    def line(pts, w, h, wt=1.):
        nonlocal d; L = spline([V(p) for p in pts], 24); Q = np.stack([x, y, z], 1); e = np.min([np.linalg.norm(Q - np.array(p), axis=1) for p in L], 0); d += h * bell(e, w) * wt
    J = JOINTS; sh, el, wr, hi, kn, an = [np.array(J[k]) for k in ('shoulder', 'elbow', 'wrist', 'hip', 'knee', 'ankle')]; X = np.array((1., 0, 0)); Yb = np.array((0, 1., 0)); m = lambda p, q, t: p + (q - p) * t
    ra = .095; line([sh + (.04, -.085, .015), m(sh, el, .38) + (.055, -.06, 0), m(sh, el, .58) + (.085, -.01, .02)], .010, -.009, arm); line([sh + (.03, .095, .01), m(sh, el, .40) + (.060, .062, 0), m(sh, el, .58) + (.088, .012, .02)], .010, -.009, arm); line([m(sh, el, .55) + (.02, -.10, -.02), m(sh, el, .85) + (-.01, -.09, -.02)], .030, .010, arm); line([m(sh, el, .35) + (.02, .10, -.02), m(sh, el, .75) + (.02, .09, -.02)], .034, .010, arm)
    line([m(sh, el, .93) + (.05, -.05, .03), m(sh, el, 1.) + (-.02, -.075, 0), m(el, wr, .05) + (-.07, -.03, -.03)], .008, -.009, arm); line([m(el, wr, .1) + (.06, .0, .03), m(el, wr, .6) + (.045, -.02, .03)], .018, .008, arm); line([m(el, wr, .95) + (.06, -.02, .02), m(el, wr, .95) + (0, -.07, 0), m(el, wr, .95) + (-.05, -.02, -.02)], .006, -.006, arm)
    line([kn + (.062, -.065, .16), kn + (.058, -.080, .09), kn + (.030, -.088, .055)], .022, .010, leg); line([kn + (-.055, -.070, .15), kn + (-.050, -.082, .08), kn + (-.022, -.088, .05)], .022, .012, leg); line([kn + (.045, -.070, .045), kn + (0, -.092, .062), kn + (-.045, -.070, .045)], .008, -.009, leg); line([kn + (.045, -.068, -.045), kn + (0, -.090, -.058), kn + (-.045, -.068, -.045)], .008, -.008, leg); line([kn + (0, -.092, .0)] * 2 + [kn + (0, -.092, .012)], .030, .010, leg)
    line([kn + (.0, .09, -.06), m(kn, an, .35) + (0, .10, 0), m(kn, an, .58) + (0, .085, 0)], .010, -.009, leg); line([kn + (-.05, .078, .01), kn + (0, .09, .0), kn + (.05, .078, .01)], .007, -.008, leg); line([an + (.055, -.03, .03), an + (0, -.06, .035), an + (-.05, -.03, .03)], .007, -.006, leg); line([an + (.02, -.07, -.02), an + (.035, -.13, -.04)], .006, .004, leg); line([an + (-.01, -.07, -.02), an + (.0, -.135, -.045)], .006, .004, leg)
    # the face: ridge down the snout to a splash guard, twin blowholes, knobs along the lips, creases in the brow, bags under the eyes
    top = ss(.1, .5, N[:, 2]) * ss(1.66, 1.70, z); d += top * (.010 * bell(x, .016) * ss(-.42, -.34, y) * ss(-.06, -.12, y) + .016 * bell(np.hypot(y + .075 - .7 * x, 0), .016) * ss(.085, .04, x)); u = x - .020 - .28 * (y + .02); d += top * (.009 * bell(np.hypot(u / .016, (y + .020) / .034), 1) - .016 * ss(.030, .020, np.abs(y + .020)) * bell(u, .0055))
    zm, g, al = W.bite(P); dz = z - zm; face = (F['hd'] < .03) & (y < .05); rnd = np.random.default_rng(3)
    for k in range(15): q = .012 + .0205 * k + rnd.uniform(-.004, .004); s = rnd.choice((1, -1)); d += face * (.0065 * bell(np.hypot(al - q, dz - g - .040 - .012 * (k % 2)), .0085) * ss(.33, .29, al) * (z < 1.70) + .0055 * bell(np.hypot(al - q - .01, dz + g + .036 + .008 * (k % 2)), .0075) * ss(.30, .26, al))
    Q = np.stack([x, y, z], 1) - np.array(EYE); f = np.array((math.sin(EYAW), -math.cos(EYAW), 0)); r = np.array((math.cos(EYAW), math.sin(EYAW), 0)); q0, q1, q2 = Q @ r, Q[:, 2] - .34 * (Q @ r), Q @ f; ey = face * ss(-.05, -.01, q2)
    for R, h, s0 in ((.043, .006, .007), (.050, -.0065, .0045), (.060, .006, .008), (.069, -.0055, .0045)): d += .62 * ss(.018, .034, dz - g) * ey * h * bell(np.hypot(q0 / 1.15, q1 / (.80 + .1 * (R > .05))) - R, s0) * ss(.012, -.006, q1)                     # bags
    for k, t0 in enumerate((.045, .066, .086)): d -= face * .0065 * bell(z - 1.742 - t0 * .62 - .30 * (x - .12) + .35 * np.maximum(0, .10 - x), .0055) * ss(.235, .17, x) * ss(.02 + .02 * k, .08, x) * (y < -.05) * (z > 1.72)
    for s0, t0 in ((.0, 1.), (.020, .7)): d -= face * .010 * t0 * bell(al - .325 - s0 - .35 * np.maximum(0, zm - z), .0065) * ss(.02, -.01, dz) * ss(-.10, -.04, dz)                                                     # folds at the corners of the mouth
    # pleats, soft in the mesh: the painter cuts the sharp bottom
    wd, nr, k = pleats(P); depth = np.where(z > 1.40, .0085, .0070); d -= wd * k * depth * body; d += k * body * .002
    d += .0016 * vnoise(P, 24, 5) * (z > .15); set_co(o, P + N * d[:, None]); relax(o, .25, 1); return o
# ---------------------------------------------------------------- skin weights from the same fields
def skin_weights(o, W, J, rig):
    P = co(o); F = W.field(P, True); x, y, z = P[:, 0], P[:, 1], P[:, 2]; L = x > 0; names = [b.name for b in rig.data.bones]; ix = {n: i for i, n in enumerate(names)}; out = np.zeros((len(P), len(names))); Q = np.stack([np.abs(x), y, z], 1)
    soft = .022; D = np.stack([F['tr'] + .9 * np.maximum(0, .55 - F['arm'] - F['leg']) * 0, np.where(F['arm'] > .35, F['hu'], .5) - .012, np.where(F['leg'] > .35, F['hu'], .5), F['tl'] - .004, F['hd'] - .004], 1); S = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, .4) / soft); S /= S.sum(1, keepdims=True)
    st = lambda p, a, b, w: ss(-w, w, (p - np.array(b)) @ ((np.array(b) - np.array(a)) / np.linalg.norm(np.array(b) - np.array(a))))
    def put(n, w, side=None):
        if side: out[:, ix[n + '.L']] += w * L; out[:, ix[n + '.R']] += w * ~L
        else: out[:, ix[n]] += w
    kz = [.95, 1.07, 1.24, 1.42, 1.53]; T = S[:, 0]; B = [np.interp(z, kz, np.eye(5)[i]) for i in range(5)]; [put(n, T * b) for n, b in zip(('hips', 'spine', 'chest', 'neck', 'head'), B)]
    a = S[:, 1]; sh, el, wr = J['shoulder'], J['elbow'], J['wrist']; cl, ua, fa = ss(-.075, .045, (Q - np.array(sh)) @ ((np.array(el) - np.array(sh)) / np.linalg.norm(np.array(el) - np.array(sh)))), st(Q, sh, el, .050), st(Q, el, wr, .030); put('clav', a * (1 - cl) * .75, 1); put('chest', a * (1 - cl) * .25); put('uarm', a * cl * (1 - ua), 1); put('farm', a * cl * ua * (1 - fa), 1); put('hand', a * cl * ua * fa, 1)
    l = S[:, 2]; hi, kn, an, ba = J['hip'], J['knee'], J['ankle'], J['ball']; th, sn = ss(.96, .80, z - .10 * (np.abs(x) - .10)), st(Q, hi, kn, .065); ft = ss(.125, .075, z); to = ss(.02, -.02, y - ba[1]) * ss(.07, .05, z); put('hips', l * (1 - th)); put('thigh', l * th * (1 - sn), 1); put('shin', l * th * sn * (1 - ft), 1); put('foot', l * th * sn * ft * (1 - to), 1); put('toe', l * th * sn * ft * to, 1)
    C, _ = W.tailc(); d, i = cKDTree(C).query(P); t = np.clip(i / 50 * 5 - .5, -.5, 4); bl = ss(.17, .30, y); put('hips', S[:, 3] * (1 - bl))
    for k in range(5): put(f'tail{k}', S[:, 3] * bl * np.clip(1 - np.abs(t - k), 0, 1) if k else S[:, 3] * bl * np.clip(1 - t, 0, 1) * 1.)
    h = S[:, 4]; hz = [1.40, 1.44, 1.52]; zb = z - .35 * np.maximum(0, -y - .20); [put(n, h * np.interp(zb if 0 else z, hz, np.eye(3)[i])) for i, n in enumerate(('chest', 'neck', 'head'))]
    # jaw: a clean cut through the mouth, soft behind its corners and down the throat
    zm, g, al = W.bite(P); w = np.interp(al, [0, .255, .33, .45], [.0015, .0015, .030, .060]); jw = ss(-w, w, zm - z) * ss(-.02, -.16, y) * ss(1.40, 1.49, z + .25 * np.maximum(0, -y - .22)) * ss(.34, .05, np.maximum(F['hd'], 0) * 4); jw *= np.interp(al, [0, .24, .33, .45], [1, 1, .55, .0]); keep = out * (1 - jw[:, None]); out[:] = keep; put(JAW, jw)
    for s in (1, -1): c = np.array((s * .170, -.325, 1.745)); q = np.linalg.norm((P - c) / (1, 1, 1), axis=1); w = .6 * ss(.055, .012, q) * (z > EYE.z + .025); out *= (1 - w)[:, None]; put('browL0' if s > 0 else 'browR0', w)
    b = .55 * bell(np.linalg.norm((P - (0, -.30, 1.06)) / (.20, .16, .10), axis=1), 1) * ss(.97, 1.03, z) * (1 - S[:, 1]); out *= (1 - b)[:, None]; put(BELLY, b)
    e = graph(o); nz = (g > .0005) & (np.abs(z - zm) < .06) & (y < 0) & (al < .315); blend = np.where(nz, 0., 1.)[:, None]; n = len(P); deg = np.bincount(e.ravel(), minlength=n)[:, None] + 1                                      # round the lips nothing bleeds from one jaw to the other
    for _ in range(4): A = out.copy(); np.add.at(A, e[:, 0], out[e[:, 1]]); np.add.at(A, e[:, 1], out[e[:, 0]]); out = out + (A / deg - out) * blend
    use = out.max(0) > .01; return set_weights(o, [n for n, u in zip(names, use) if u], out[:, use])
# ---------------------------------------------------------------- the painter: runs on every texel of the finished atlas
def marks(seed=5):
    """Scars and rings as lists of (points in rough place, half width m, kind). They are laid onto the game mesh later."""
    rnd = np.random.default_rng(seed); out = []
    def rake(c, along, across, n, L, gap=.013):
        c, u, v = [np.array(q, float) for q in (c, along, across)]; u /= np.linalg.norm(u); v /= np.linalg.norm(v)
        for i in range(n): l = L * rnd.uniform(.6, 1.); k = rnd.uniform(-.02, .02); out.append(([c + v * gap * (i - n / 2) * (1 + .15 * rnd.uniform(-1, 1)) + u * (t * l + k) + v * .010 * t * t for t in np.linspace(-.5, .5, 9)], .0016, 'rake'))
    rake((.30, -.16, 1.17), (.1, -.3, 1), (.5, 1, .2), 5, .15); rake((-.16, .24, 1.33), (-.8, .1, 1), (1, 0, .7), 5, .14); rake((.05, .58, 1.10), (.4, .3, 1), (1, 0, 0), 4, .11); rake((-.14, -.36, 1.50), (1, .2, .25), (.1, 0, 1), 4, .10, .012); rake((.30, -.03, .68), (.15, -.2, 1), (.1, 1, 0), 4, .13)
    out.append((spline([V(p) for p in ((-.010, -.36, 1.775), (-.030, -.28, 1.82), (-.050, -.19, 1.86), (-.095, -.08, 1.885), (-.125, .03, 1.89))], 30), .0032, 'hero')); out.append((spline([V(p) for p in ((-.050, -.19, 1.86), (-.095, -.17, 1.835), (-.135, -.16, 1.81))], 14), .0024, 'hero')); out.append((spline([V(p) for p in ((-.205, -.31, 1.665), (-.235, -.24, 1.640), (-.262, -.15, 1.625))], 14), .0022, 'hero'))
    for c, n in (((.235, -.20, 1.53), 3), ((-.22, -.25, 1.50), 4), ((.24, .10, 1.72), 2), ((.48, .0, 1.06), 2), ((-.50, .0, 1.03), 2), ((.27, -.06, .62), 2), ((-.29, -.02, .72), 3), ((-.20, .20, 1.10), 2), ((.12, .26, 1.24), 2)):
        for _ in range(n): out.append((np.array(c, float) + rnd.normal(0, .035, 3), rnd.uniform(.008, .014), 'ring'))
    for c in ((.18, .25, 1.18), (-.10, .27, 1.02), (-.31, -.10, 1.13), (.29, .12, 1.26), (-.16, .18, 1.80)): out.append((np.array(c, float), rnd.uniform(.015, .021), 'pit'))
    return out
def hide_paint(W, low, eyes):
    """Builds bake.POST for him: pattern, scars, pleats, mouth and eyes at full atlas sharpness."""
    bv = bvh_of(low); H3 = lambda h: np.array(hexc(h)); near = lambda p: np.array(tuple(bv.find_nearest(V(p))[0])); S, SW, SK, ring, pit = [], [], [], [], []
    for p, w, k in marks():
        if k == 'ring': ring.append((near(p), w))
        elif k == 'pit': pit.append((near(p), w))
        else:
            q = np.array([tuple(V(t)) for t in p]); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); u = np.linspace(0, L[-1], max(6, int(L[-1] / .0012))); q = np.stack([np.interp(u, L, q[:, i]) for i in range(3)], 1); wob = .0012 * np.sin(u * 190 + len(S)); q[:, 0] += wob; S += [near(t) for t in q]; SW += list(w * np.clip(np.minimum(u, L[-1] - u) / (.3 * L[-1]), .15, 1) ** .7); SK += [k == 'hero'] * len(q)
    tree, SW, SK = cKDTree(np.array(S)), np.array(SW), np.array(SK)
    BACK, FLANK, LIMB, HAZE, DEEP, FLECK, PALE, CREAM, VAL, SCAR = [H3(h) for h in ('#1E3468', '#2A4F98', '#2E5299', '#6F90BF', '#101E44', '#9DB4D2', '#DADDDF', '#D6C9AE', '#9A6E74', '#B9C6D8')]; mix = lambda a, b, k: a + (b - a) * np.asarray(k)[:, None]
    def post(C, N, O, pos, part, px, names):
        H = np.zeros(part.shape); C, O = C.copy(), O.copy(); m = part == names.index('hide'); P = pos[m].astype(float); n = len(P); px_ = px[m]; x, y, z = np.abs(P[:, 0]), P[:, 1], P[:, 2]; h = np.zeros(n); base = C[m]
        hd = W.skull(P)[0]; tr = W.trunk(P); tl = W.tail(P); d, i = W.tree.query(P, 1, workers=2); arm = W.arm[i] * ss(.0, .05, tr) * ss(.03, .09, hd); leg = W.leg[i] * ss(.98, .86, z); zm, g, al = W.bite(P); dz = z - zm; a = swing(P); A = np.abs(a); head = ss(.03, .0, hd); tail = ss(.25, .32, y) * ss(1.9, 1.6, hd * 0)
        big, mid, fine = fog(P, 9, 1), fog(P, 30, 2), fog(P, 95, 3, 2); cr = lambda sc, s, st=(1, 1, 1): np.abs(vnoise(P * np.array(st) + .02 * mid[:, None], sc, s))                                            # cr: thin lines where noise crosses zero
        # --- blue: dark back, lighter flanks, limbs; haze and deep blotches
        up = ss(1.2, 2.4, A) * .8 + head * ss(1.66, 1.86, z); col = mix(np.tile(FLANK, (n, 1)), BACK, np.clip(up, 0, 1)); col = mix(col, LIMB, np.clip(arm + leg, 0, 1) * .8); dark = np.clip(ss(.13, .0, z) * .6 + ss(.34, .50, x) * .45 * arm, 0, 1); col = mix(col, DEEP, dark * .5)
        patch = ss(.05, .85, big + .45 * mid); col = mix(col, HAZE, patch * .36); col = mix(col, DEEP, ss(.15, .6, -big + .4 * fine + .2 * head * ss(1.72, 1.85, z)) * .50); fl = ss(.52, .66, vnoise(P, 210, 7)) * ss(-.15, .35, mid); col = mix(col, FLECK, fl * .34)
        rough = .46 + .09 * patch + .05 * fine - .08 * np.clip(head * ss(1.7, 1.86, z) + ss(1.30, 1.42, z) * (1 - head), 0, 1)
        # --- pale throat and belly with a torn edge
        q = (1.20 - A) * .30; q = np.where(z > 1.40, np.minimum(q, zm - z + .25 * np.maximum(0, A - 1.25) * 0 + .004), q); q = q - .35 * arm - .30 * ss(.02, .10, x) * ss(.84, .78, z) - .5 * ss(.80, .74, z); q = np.where(y > .22, -1, q)
        CT, RT = W.tailc(); dt, it = cKDTree(CT).query(P, workers=2); T = np.gradient(CT, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); under = np.stack([0 * T[:, 0], T[:, 2], -T[:, 1]], 1); e = ((P - CT[it]) * under[it]).sum(1); tw = ss(.24, .34, y); q = np.where(tw > 0, np.maximum(q, (e - .35 * RT[it] - .2 * (1 - tw)) * np.where(x > .05, 1.6, 1) - .012 * (x > .05)), q)
        edge = q + .024 * fog(P, 13, 11) + .010 * fog(P, 48, 12, 2); isl = ss(.62, .72, vnoise(P, 38, 13) + .25 * mid) * ss(.055, .03, q); pale = ss(-.004, .004, edge) * (1 - isl); pc = mix(np.tile(PALE, (n, 1)), CREAM, ss(-.2, .7, fog(P, 8, 14)) * .55) * (1 + .07 * fine + .06 * mid)[:, None]; pc = mix(pc, H3('#8FA0B8'), ss(.25, .75, mid - .2 * q * 8) * .30)
        col = mix(col, pc, pale); rough = rough + (.50 - rough) * pale; wd, nr, k = pleats(P); k = k * (1 - ss(.2, .6, arm)); col = mix(col, VAL, np.clip(wd * .35 + nr * .55, 0, 1) * k * np.where(pale > .5, .85, .25)); col = mix(col, VAL * .42, nr * k * .65); rough -= .15 * nr * k; h -= .0016 * nr * k
        # --- skin relief: fine creases, throat wrinkles, pits; nothing under 3 mm
        w1, w2 = ss(.10, .0, cr(38, 21, (1, 1, 2.2))), ss(.12, .0, cr(85, 22, (1.5, 1.5, 1))); h += .00035 * (mid * .8 + fine) - .00055 * w1 * (1 - .5 * pale) - .00030 * w2; col *= (1 - .16 * w1 - .09 * w2)[:, None]; rough += .05 * w1
        # --- marks
        dd, j = tree.query(P, distance_upper_bound=.016, workers=2); ok = np.isfinite(dd); w = np.where(ok, SW[np.minimum(j, len(SW) - 1)], 1); hero = ok & SK[np.minimum(j, len(SW) - 1)]; t = np.where(ok, dd / np.maximum(w, px_ * .55), 9); s = np.exp(-t ** 4 * .7); col = mix(col, np.where(pale[:, None] > .5, H3('#A98F92'), SCAR), s * .85); col = mix(col, H3('#B08088'), np.exp(-(t / .45) ** 2) * hero * .8); ha = np.exp(-(t / 3.2) ** 2) * (1 - s); col *= (1 - .28 * ha)[:, None]; h += .0011 * s - .0006 * np.exp(-(t / .4) ** 2) * hero; rough += (.36 - rough) * s * .7
        for c, r in ring: b = np.linalg.norm(P - c, axis=1); v = b < r * 2; b = b[v] + .0015 * vnoise(P[v], 160, 31); f = np.exp(-((b - r) / max(.0016, 1.1 * px_[v].mean())) ** 2); col[v] = mix(col[v], SCAR, f * .75); col[v] = mix(col[v], HAZE, ss(r, r * .7, b) * .22); h[v] += .0009 * f
        for c, r in pit: u = P - c; b = np.sqrt(u[:, 0] ** 2 + (u[:, 1]) ** 2 + (u[:, 2] * .72) ** 2); v = b < r * 2; f = ss(r, r * .55, b[v] + .002 * vnoise(P[v], 120, 33)); rim = np.exp(-((b[v] - r) / .004) ** 2); col[v] = mix(col[v], H3('#8C6E82'), f * .55); col[v] = mix(col[v], SCAR, rim * .6); h[v] += -.0022 * f + .0010 * rim
        # --- mouth: dark wet lips, gums, throat
        dep = -hd; ez = np.linalg.norm(np.stack([x, y, z], 1) - np.array(EYE), axis=1); ins = ss(.004, .016, dep) * (np.abs(dz) < .075) * (y < -.01) * (al < .36) * (ez > .050); gg = np.maximum(g, 0); lip = np.exp(-(np.maximum(0, np.abs(dz) - gg - .004) / .0085) ** 4) * ss(.345, .325, al) * (1 - ins) * (y < 0)
        col = mix(col, H3('#131C38') * (1 + .3 * fine)[:, None], lip * .92); rough += (.24 - rough) * np.maximum(lip, 0); gum = mix(np.tile(H3('#8A4450'), (n, 1)), H3('#34121B'), ss(.030, .060, dep)); gum = mix(gum, H3('#0E0508'), ss(.055, .11, dep)); gum *= (1 + .22 * mid)[:, None]; col = mix(col, gum, ins); rough += (.24 - rough) * ins; h = h * (1 - .7 * ins)
        # --- round the eyes: dark wet rim
        se = ss(.046, .036, ez); col = mix(col, DEEP, ss(.085, .04, ez) * .55); col = mix(col, H3('#2A161E'), se); rough += (.24 - rough) * ss(.060, .038, ez)
        # --- nails, heels and soles
        toe = (z < .05) & (y < np.array(JOINTS['ball'])[1] - .03); sole = ss(.022, .010, z); col = mix(col, H3('#7C8CA6'), sole * .6); rough += (.70 - rough) * sole
        C[m] = np.clip(col, .004, .62); O[:, :, 1][m] = np.clip(rough, .2, .8); O[:, :, 2][m] = 0; H[m] = h
        # --- eyeballs: iris with fibres, dark rim, oval pupil, bloodshot corners
        m = np.isin(part, [i for i, q in enumerate(names) if q == 'eye']); P = pos[m].astype(float); sg = np.sign(P[:, 0]); d = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1) - np.array(EYE); d /= np.linalg.norm(d, axis=1, keepdims=True); lk = EYAW - 8 * D2R; f, r = np.array((math.sin(lk), -math.cos(lk), -.06)), np.array((math.cos(lk), math.sin(lk), 0)); u, v, w = d @ r, d[:, 2] + .06, d @ f; an = np.arctan2(v, u); R = np.hypot(u, v); R = np.where(w < 0, 2, R)
        fib = .5 + .5 * np.sin(an * 31 + 3 * np.sin(an * 7)) * np.sin(an * 13 + R * 9); iris = mix(np.tile(H3('#8FE4FF'), (len(P), 1)), H3('#1F7FA8'), ss(.16, .44, R)) * (.65 + .6 * fib)[:, None]; c = mix(np.tile(H3('#C9C4B8'), (len(P), 1)), H3('#8E4A48'), ss(.55, .95, np.abs(u) + .25 * fog(P, 300, 41, 2))); c = mix(c, iris, ss(.49, .46, R)); c = mix(c, H3('#06121C'), np.exp(-((R - .465) / .05) ** 2) * .95); c = mix(c, np.array((.003, .003, .005)), ss(.185, .160, np.hypot(u * .78, v * 1.18)))
        c *= (1 - .55 * ss(.25, .75, v))[:, None]; C[m] = c; O[:, :, 1][m] = .08; O[:, :, 2][m] = 0
        # --- teeth: brown at the root, chalky tip, hairline cracks
        m = np.isin(part, [i for i, q in enumerate(names) if q == 'tooth']); P = pos[m].astype(float); zm, g, al = W.bite(P); upper = C[m][:, 2] > .5 if 0 else None; t = np.clip(np.abs(P[:, 2] - zm) / (np.maximum(g, .006) + .012), 0, 1); k = fog(P, 60, 51); c = C[m] * (1 - .16 * ss(.15, .75, np.abs(vnoise(P * (6, 6, 1), 45, 52)) < .06))[:, None]; C[m] = c * (1 + .14 * k)[:, None]; O[:, :, 1][m] = .26 + .10 * np.clip(k, 0, 1); O[:, :, 2][m] = 0
        return C, O, H
    return post
# ---------------------------------------------------------------- the fighter
def rim_point(W, th, dep, dz=0., c0=(0, -.13)):
    """Point `dep` metres inside the face at angle th (0 front, + his left), dz above the bite line."""
    r = np.linspace(.05, .42, 600); P = np.stack([c0[0] + r * math.sin(th), c0[1] - r * math.cos(th), 0 * r], 1)
    P[:, 2] = W.bite(P)[0] + dz; d = W.skull(P)[0]; k = np.argmax(d > -dep); return P[k], np.array((math.sin(th), -math.cos(th), 0.))
def waist_ring(W, z, n=120, tilt=0., lift=0.):
    """Points round the bare trunk at height z (z + tilt at the back), the tail left out."""
    out = []; r = np.linspace(.12, .47, 260)
    for i in range(n): a = 2 * math.pi * i / n; d = np.array((math.cos(a), math.sin(a), 0.)); zz = z + tilt * (.5 + .5 * d[1]); P = np.array((0, -.02, zz)) + r[:, None] * d; h, am, _ = W.human(P); f = smin(W.trunk(P), np.where(am > .3, .3, h), .05); k = max(1, int(np.argmax(f > 0))); t = f[k - 1] / (f[k - 1] - f[k]); R = r[k - 1] + (r[k] - r[k - 1]) * t; out.append((V(np.array((0, -.02, zz)) + d * (R + lift)), V(d)))
    return out
def clean(o):
    """Takes out pairs of triangles that lie back to back on the same three points (the reducer leaves some): the unwrapper cannot lay them flat."""
    t = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get('vertex_index', t); _, inv, n = np.unique(np.sort(t.reshape(-1, 3), 1), axis=0, return_inverse=True, return_counts=True); bad = set(np.flatnonzero(n[inv.ravel()] > 1).tolist())
    if bad: bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.faces[i] for i in bad], context='FACES'); bm.to_mesh(o.data); bm.free(); o.data.update(); print('back to back', o.name, len(bad))
def build(out, prev=None):
    reset(); J = dict(JOINTS); body = load_body('male'); W = Whale(load_body('male', 2)); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o is not body]; bpy.context.view_layer.update(); set_co(body, reframe(co(body))); F = finger_joints(body, J); BLUE = hexc('#2A4F98')
    M = {'hide': material('main_hide', BLUE, .46), 'mouth': material('mouth_flesh', hexc('#8C4A55'), .24), 'gi': material('gi_rope', hexc('#E4DAC4'), .88), 'paper': material('shide_paper', hexc('#F1EDE2'), .75), 'belt': material('belt_satin', hexc('#47248C'), .46), 'glove': material('glove_leather', hexc('#A3191C'), .36), 'tooth': material('tooth_enamel', hexc('#E6DCC0'), .26), 'eye': material('eye_glass', (1, 1, 1), .08), 'band': material('wrist_canvas', hexc('#4E2A98'), .7)}
    bake.SURFACES['main_hide'] = dict(noise=[(40, 0, .03, .04)], dip=.30, wear=0); bake.SURFACES['tooth_enamel'] = dict(noise=[(60, .05, .05, .10)], dip=.4)
    belt_x = (('L', .09), ('C', 0.), ('R', -.09)); rope0 = waist_ring(W, .955, tilt=.085); ry = lambda x: min((p for p, d in rope0 if d.y < 0), key=lambda p: abs(p.x - x)).y - .052
    bl = [dict(name=f'belt{s}', parent='hips', pts=[(x, ry(x), .935), (x * 1.1, ry(x) - .004, .80), (x * 1.15, ry(x) + .002, .67)]) for s, x in belt_x]; e = EYE
    rig = build_rig(J, fingers=F, chains=[dict(name='tail', parent='hips', pts=TAIL), dict(name=JAW, parent='head', pts=[(0, -.03, 1.560), (0, -.03, 1.590)]), dict(name=BELLY, parent='spine', pts=[(0, -.02, 1.03), (0, -.20, 1.02)])] + bl + eye_bones({'eyeL': (e.x, e.y, e.z), 'eyeR': (-e.x, e.y, e.z), 'lidL': (e.x, e.y, e.z), 'lidR': (-e.x, e.y, e.z), 'browL': (.170, -.325, 1.745), 'browR': (-.170, -.325, 1.745)}))
    for n in (JAW, BELLY): rig.data.bones[n + '0'].name = n                     # no number: a bone with a number the game does not know would hang like cloth
    auto_weights(body, rig, lambda b: not b.startswith(('tail', 'belt', 'eye', 'brow', 'lid', JAW, BELLY))); parts = []
    # ---- the skin: one closed mesh from crown to sole. The fine one goes into the maps, the light one into the game
    P, Q = W.mesh(.0045); hi = sculpt(quick('hide_hi', P, Q), W); wr, ha = V(J['wrist']), V(J['hand']); ax = (ha - wr).normalized()
    wrist = lambda c: (V((abs(c.x), c.y, c.z)) - wr).dot(ax) > .012 and abs(c.x) > .42 and c.z > .6; delete_faces(hi, lambda c, n, f: not wrist(c))                                                                      # the hands are in the gloves
    low = dup(hi, 'hide'); mod(low, 'TRIANGULATE'); p = co(low); hd = W.skull(p)[0]; imp = np.clip(ss(.06, .0, hd) * (p[:, 1] < .0) * .75 + ss(.10, .03, np.linalg.norm(np.stack([np.abs(p[:, 0]), p[:, 1], p[:, 2]], 1) - np.array(EYE), axis=1)) * .25 + .45 * (p[:, 1] > .48) * (p[:, 2] > 1.38) + .4 * ss(.07, .03, W.fin(p)) * (p[:, 2] > 1.93), 0, 1); g = low.vertex_groups.new(name='w'); [g.add([int(i)], float(1 - .9 * v), 'REPLACE') for i, v in enumerate(imp)]
    mod(low, 'DECIMATE', ratio=HIDE_TRIS / len(low.data.polygons), vertex_group='w', vertex_group_factor=1.); low['tris'] = HIDE_TRIS + 500; tint(hi, M['hide'], (1, 1, 1)); tint(low, M['hide'], (1, 1, 1)); mod(hi, 'TRIANGULATE'); hi.hide_render = True; low['hi'] = hi.name; skin_weights(low, W, J, rig); print('hide', len(hi.data.polygons), '->', len(low.data.polygons), 'of them on the face', int((W.skull(co(low))[0] < .01).sum()))
    fc = np.empty(len(low.data.polygons) * 3); low.data.polygons.foreach_get('center', fc); fc = fc.reshape(-1, 3); h = W.skull(fc)[0]; tx = np.select([(h < .02) & (fc[:, 1] < .02) & (h > -.03), h < -.03, h < .02, (W.trunk(fc) < .03) & (fc[:, 1] < .05), fc[:, 2] < .30, fc[:, 1] > .3], [2.6, .6, 1.5, 1.25, .7, .8], .9); low.data.attributes.new('texel', 'FLOAT', 'FACE').data.foreach_set('value', tx); parts.append(low)
    # ---- teeth, set into the gums behind the lips, upper and lower interlocking; tongue
    def jawpart(o, top): return rigid(o, 'head' if top else JAW)
    rnd = np.random.default_rng(11); N = 11
    for top in (1, 0):
        for i in range(N):
            k = i - (N - 1) / 2 + (0 if top else .5)
            if not top and i == N - 1: continue
            th = (k * .205 + rnd.uniform(-.018, .018)) ; dz = 1 if top else -1; c, dr = rim_point(W, th, .0165, 0); zm, g, al = [float(q[0]) for q in W.bite(c[None])]
            if al > .285: continue
            big = 1.28 if abs(abs(k) - (2 if top else 1.5)) < .1 else 1.; L = min(.036, .010 + 1.75 * max(g, .004)) * big * rnd.uniform(.9, 1.08); r = (.0128 if top else .0118) * (big ** .5) * (1 - .3 * ss(.15, .3, al)) * rnd.uniform(.92, 1.06); b = V(c) + V((0, 0, dz * (max(g, 0) + .010))); q = V(dr); s = V((q.y, -q.x, 0)); tip = b - V((0, 0, dz * (L + .010))) - q * .006 + s * rnd.uniform(-.003, .003); chip = (top, i) in ((1, 3), (0, 7))
            o = tube('tooth', [b + V((0, 0, dz * .006)), b - V((0, 0, dz * .006)) + q * .0015, b.lerp(tip, .45) + q * .0035, b.lerp(tip, .78) + q * .002, tip if not chip else b.lerp(tip, .86)], [r * .95, r, r * .80, r * .46, r * .10 if not chip else r * .30], 10, flat=(1., .86)); jawpart(o, top)
            z0, z1 = b.z, tip.z; tint(o, M['tooth'], [(1, 1, 1)]); pz = co(o)[:, 2]; t = np.clip((pz - z0) / (z1 - z0), 0, 1)[:, None]; tint(o, M['tooth'], (1 - t) * np.array((.50, .36, .22)) + t * np.array((1, 1, 1)) if 0 else np.array((.46, .32, .19)) * (1 - ss(.05, .55, t)) + np.array((1., .97, .92)) * ss(.05, .55, t)); parts.append(o)
    zt = float(W.bite(np.array([[0, -.25, 1.6]]))[0][0]); o = sphere('tongue', 1, (0, -.235, zt - .030), 28, 18, (.098, .125, .020)); displace(o, lambda p, n: (-.006 * math.exp(-(p.x / .012) ** 2) + .0015 * fbm(p, 60)) if n.z > 0 else 0); rigid(o, JAW); paint(o, M['mouth'], lambda p, n: [.75 + .3 * fbm(p, 30)] * 3); o['uvsize'] = 1; parts.append(o)
    # ---- eyes: a sunken ball and a thick upper lid that closes over it
    f0, r0 = V((math.sin(EYAW), -math.cos(EYAW), 0)), V((math.cos(EYAW), math.sin(EYAW), 0))
    for s in (1, -1):
        m = lambda v: V((v.x * s, v.y, v.z)); c = m(EYE); f, r = m(f0), m(r0); u = V((0, 0, 1)); o = sphere('eye', ER, c, 28, 20); rigid(o, 'eyeL0' if s > 0 else 'eyeR0'); paint(o, M['eye']); o['texel'] = 3.; o['tight'] = 1; parts.append(o)
        tl = 9 * D2R; pole = (u * math.cos(tl) - f * math.sin(tl) + r * -.36).normalized(); a1 = pole.cross(f).normalized(); a2 = pole.cross(a1)
        def lid(a, v): ph = (1 - v) * math.pi * .5; R = ER + .0042 + .0012 * math.exp(-((v - .03) / .05) ** 2); d = a1 * math.cos(a) * math.sin(ph) + a2 * math.sin(a) * math.sin(ph) + pole * math.cos(ph); return c + d * R
        o = face_out(weld(ring_sheet('lid', 28, 9, lid), .0002)); solidify(o, .0030, -1); rigid(o, 'lidL0' if s > 0 else 'lidR0'); tint(o, M['hide'], tuple(np.array(hexc('#1C2F60')) / np.array(BLUE))); o['texel'] = 1.5; parts.append(o)
    # ---- the mawashi: a broad violet band in three wraps, drawn up between the legs
    R0 = [waist_ring(W, z, 72, lift=.002) for z in np.linspace(.862, .992, 13)]
    def band(a, v): i = int(round(a / (2 * math.pi) * 72)) % 72; k = v * 12; j = min(int(k), 11); p = R0[j][i][0].lerp(R0[j + 1][i][0], k - j); return p + R0[j][i][1] * (.007 + .005 * abs(math.sin(v * 3 * math.pi)) ** .45 + .0015 * math.sin(a * 5 + v * 9))
    sa = face_out(ring_sheet('mawashi', 72, 40, band)); wt = lambda o: set_weights(o, ['hips', 'spine'], np.tile([[.88, .12]], (len(o.data.vertices), 1))); wt(sa); paint(sa, M['belt'], lambda p, n: [1 + .12 * fbm(p, 12)] * 3); sa['tris'] = 2400; parts.append(sa); bw = bvh_of(hi)
    fr = [(.0, -.30, .98), (0, -.30, .93), (0, -.24, .86), (0, -.16, .78), (0, -.04, .725), (0, .08, .735), (0, .17, .80), (0, .21, .88), (0, .22, .95)]; pts = []
    for p in spline([V(q) for q in fr], 40): h = bw.find_nearest(p); pts.append((h[0], h[1]))
    def strap(u, v):
        k = v * 39; i = min(int(k), 38); p = pts[i][0].lerp(pts[i + 1][0], k - i); n = V((0, *pts[i][1].lerp(pts[i + 1][1], k - i).yz)).normalized(); w = .115 - .050 * math.sin(v * math.pi) ** .7; q = V(((u - .5) * w, p.y, p.z)); h = bw.find_nearest(q + n * .01); return V((q.x, p.y * .6 + h[0].y * .4, p.z * .6 + h[0].z * .4)) + n * (.010 + .002 * math.sin(u * 9))
    o = sheet('strap', 11, 40, strap); solidify(o, .010, 1); rigid(o, 'hips'); paint(o, M['belt'], lambda p, n: [1.0 + .1 * fbm(p, 12)] * 3); o['tris'] = 700; parts.append(o)
    # the champion's rope: three strands twisted together, fattest at the front, with folded paper streamers
    ring = [(p, d, .022 + .016 * max(0, -d.y) ** 2) for p, d in waist_ring(W, .955, 132, .085, .010)]; RN = len(ring)
    for k in range(3):
        pts3 = [q + d * (r * .9 + math.cos(i / RN * 2 * math.pi * 11 + k * 2.094) * r * .55) + V((0, 0, math.sin(i / RN * 2 * math.pi * 11 + k * 2.094) * r * .55)) for i, (q, d, r) in enumerate(ring)]; o = tube('rope', pts3 + pts3[:1], [r * .66 for _, _, r in ring] + [ring[0][2] * .66], 9, False); wt(o); paint(o, M['gi'], lambda p, n: [.96 + .1 * fbm(p, 60)] * 3); o['tris'] = 1500; parts.append(o)
    for ch in bl:
        Pz = [V(p) for p in ch['pts']]
        for k in range(4):                                              # zig-zag: each fold hangs from the corner of the last
            c = Pz[0] + V(((.016 if k % 2 else -.016), -.004 - .003 * k, .012 - .062 * k)); w, hh = .024 + .004 * k, .074; o = from_data('shide', [c + V((-w, 0, 0)), c + V((w, 0, .010)), c + V((w, -.003, .010 - hh)), c + V((-w, -.003, -hh))], [(0, 1, 2, 3)], False); solidify(o, .0025, 0); chain_weights(o, [f"{ch['name']}{i}" for i in range(2)], Pz, 'hips'); paint(o, M['paper']); parts.append(o)
    # gloves: big padded red mitts with violet cuffs
    g, _ = hands_to(body, J, dict(J), 1.24, .016, .0075); delete_faces(g, lambda c, n, f: c.z > .6); paint(g, M['glove'], lambda p, n: [.95 + .12 * fbm(p, 20)] * 3); copy_weights(body, g, 2); g['tris'] = 3000; parts.append(g)
    for s in (1, -1):
        a, b = V(J['elbow']), V(J['wrist']); a.x *= s; b.x *= s
        for k0, k1, r0, r1, m in ((.72, 1.0, .068, .070, 'glove'), (.56, .74, .070, .068, 'band')): c0, c1 = a.lerp(b, k0), a.lerp(b, k1); o = tube('cuff', [c0.lerp(c1, t) for t in np.linspace(0, 1, 9)], [r0 * .9] + list(np.linspace(r0, r1, 7)) + [r1 * .92], 24); displace(o, lambda p, n: .002 * fbm(p, 40)); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M[m]); parts.append(o)
    budget(parts, 42000); [clean(o) for o in parts]; bake.POST = hide_paint(W, low, EYE); bake_ao(parts, 40, .3)
    if prev: preview(prev, ((28, 1.05, 4.6, None), (-30, 1.55, 2.3, None), (150, 1.05, 4.8, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
