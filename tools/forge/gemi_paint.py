"""Gemi's worn paint: after the bake, every texel that faces the camera of the picture takes the fine detail (scratches, seams, panel lines, edge light)
and the tint of the place it was drawn at; the unseen side takes it from the same spot mirrored. The picture's own light is divided out first."""
from core import *
import gemi_pose as RP
from scipy.ndimage import gaussian_filter, map_coordinates
REF = os.environ.get('GEMI_REF', '/home/user/work3d/tkref/gemi/ref_full.png')
#            detail, tint, blur (pixels: larger keeps more of the drawn light), mirrored too
HOW = dict(face=(.95, .80, 26, 1), arm=(.55, .45, 30, 1), fingers=(.7, .4, 20, 0), locks=(.45, .30, 16, 0), pants=(.95, .55, 34, 1), belt=(.6, .2, 14, 0), tail=(.5, .2, 14, 0), knot=(.6, .2, 14, 0), suit=(.5, .2, 20, 1), neck=(.4, .1, 20, 1), collar=(.6, .4, 22, 1))
OFF = ('eye', 'lid', 'lash', 'brow', 'cap', 'socket', 'seam')
def painter(parts, x):
    from PIL import Image
    if not os.path.exists(REF): return None
    im = np.asarray(Image.open(REF).convert('RGB'), float) / 255; im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4); lum = im @ (.2126, .7152, .0722) + .004; ll = np.log(lum); blur = {}
    raw = [o for o in parts if not bake.raw(o)]; D = x.D
    def prep(o):
        nm, W = weights_of(o); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); M = np.zeros((len(W), 3, 4))
        for j, n in enumerate(nm):
            if n in D and W[:, j].any(): M += W[:, j, None, None] * np.array(D[n])[None, :3]
        P = co(o); N = normals(o); return P, M, np.einsum('nij,nj->ni', M[:, :, :3], N), np.einsum('nij,nj->ni', M[:, :, :3], P) + M[:, :, 3]
    G = {i: prep(o) for i, o in enumerate(raw)}; off = 0; Vs, Fs = [], []
    for o in parts:
        if bake.surf(o.data.materials[0]) == 'aura': continue
        q = prep(o)[3]; Vs.append(q); Fs += [tuple(v + off for v in p.vertices) for p in o.data.polygons]; off += len(q)
    bv = BVHTree.FromPolygons(np.concatenate(Vs).tolist(), Fs); eye = np.array((0, -RP.DIST, RP.HC))
    def post(C, N, O, pos, part, px, names):
        t0 = time.time(); C = C.copy(); O = O.copy(); seen = 0
        for i, nm in enumerate(names):
            if nm in OFF: continue
            kd, kt, sg, mir = HOW.get(nm, (.75, .40, 20, 1)); Y, X = np.nonzero(part == i)
            if not len(Y): continue
            P, M, Nv, _ = G[i]; p = pos[Y, X]; T = cKDTree(P); d, ix = T.query(p, 3); w = 1 / (d + 2e-4); w /= w.sum(1, keepdims=True); Q = np.zeros_like(p); nn = np.zeros_like(p)
            for k in range(3): m = M[ix[:, k]]; Q += w[:, k:k + 1] * (np.einsum('nij,nj->ni', m[:, :, :3], p) + m[:, :, 3]); nn += w[:, k:k + 1] * Nv[ix[:, k]]
            nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9); v = eye - Q; v /= np.linalg.norm(v, axis=1, keepdims=True); f = (nn * v).sum(1); vis = smoothstep(.16, .42, f); S = Q + nn * .0045 + v * .0015
            for k in np.flatnonzero(vis > 0):
                if bv.ray_cast(S[k].tolist(), v[k].tolist(), .6)[0] is not None: vis[k] = 0
            uv = RP.pix(Q); ok = (uv[:, 0] > 2) & (uv[:, 0] < im.shape[1] - 3) & (uv[:, 1] > 2) & (uv[:, 1] < im.shape[0] - 3); vis *= ok; uv = np.where(ok[:, None], uv, 5)
            if sg not in blur: blur[sg] = gaussian_filter(ll, sg)
            smp = lambda a: map_coordinates(a, [uv[:, 1], uv[:, 0]], order=1); R = np.stack([smp(im[:, :, k]) for k in range(3)], 1); L = smp(lum); det = np.clip(smp(ll) - smp(blur[sg]), -1.3, .9)
            burn = smoothstep(.45, .75, L) * (R[:, 2] > R[:, 0] * 1.15); vis = vis * (1 - burn)                                              # lightning and glow are not paint
            c = C[Y, X]; lc = c @ (.2126, .7152, .0722) + .002
            if nm in ('face', 'arm', 'fingers'): red = R[:, 0] / np.maximum(R[:, 2], .004); vis = vis * smoothstep(1.25, 1.7, red) * smoothstep(.035, .075, L)                                  # only skin lands on skin: no hair, no eyes, no glove
            if nm == 'face': vis = vis * smoothstep(1.0, 1.35, np.hypot((abs(p[:, 0]) - .0385) / .024, (p[:, 2] - 1.6045) / .013)); vis = vis * smoothstep(1.470, 1.485, p[:, 2])
            tint = R / L[:, None]; w0 = vis.copy()
            if mir:
                good = np.flatnonzero(vis > .35); bad = np.flatnonzero(vis < .35)
                if len(good) > 50 and len(bad):
                    d2, j = cKDTree(p[good]).query(p[bad] * (-1, 1, 1), distance_upper_bound=.008); h = np.isfinite(d2); b = bad[h]; g = good[j[h]]; det[b], tint[b], w0[b] = det[g], tint[g], vis[g] * .9 * smoothstep(.008, .003, d2[h])
            # soften the border between seen and unseen texels
            A = np.zeros(part.shape, np.float32); A[Y, X] = w0; inside = gaussian_filter((part == i).astype(np.float32), 3); w0 = np.minimum(w0, (gaussian_filter(A, 3) / np.maximum(inside, 1e-3))[Y, X] * 1.15); w0 = np.clip(w0, 0, 1)[:, None]
            c1 = c * np.exp(kd * det[:, None] * w0); l1 = (c1 @ (.2126, .7152, .0722) + .002)[:, None]; c2 = c1 * (1 - kt * w0) + np.clip(tint, 0, 4) * l1 * kt * w0; C[Y, X] = np.clip(c2, 0, 1); seen += int((w0 > .3).sum())
            if nm not in ('face', 'locks', 'arm', 'fingers'): O[Y, X, 1] = np.clip(O[Y, X, 1] + .16 * np.clip(-det, 0, 1) * w0[:, 0] - .05 * np.clip(det, 0, 1) * w0[:, 0], .08, 1)                     # drawn cracks and grime are dull
            if nm == 'face': C[Y, X] = dust(C[Y, X], p)
        print('painted from the picture:', seen, 'texels', round(time.time() - t0), 's'); return C, O, None
    return post
def dust(c, p):
    """Freckles of star dust on the cheekbones."""
    rng = np.random.default_rng(4); f = p[:, 1] < -.06
    for s in (1, -1):
        for _ in range(11): u, v, r = rng.uniform(.030, .064), rng.uniform(1.568, 1.590), rng.uniform(.0005, .0011); a = rng.uniform(0, 3.1); dx, dz = p[:, 0] * s - u, p[:, 2] - v; q = np.hypot(dx * math.cos(a) + dz * math.sin(a), (dz * math.cos(a) - dx * math.sin(a)) * 1.9); k = smoothstep(r * 1.3, r * .5, q) * f * .7; c = c * (1 - k[:, None]) + np.array((.035, .03, .05)) * k[:, None]
    return c
