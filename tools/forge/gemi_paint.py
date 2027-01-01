"""Gemi's worn paint: after the bake, every texel that faces the camera of the picture takes the fine detail (scratches, seams, panel lines, edge light)
and the tint of the place it was drawn at; the unseen side takes it from the same spot mirrored. The picture's own light is divided out first."""
from core import *
import time
import gemi_pose as RP
from scipy.ndimage import gaussian_filter, map_coordinates
REF = os.environ.get('GEMI_REF', '/home/user/work3d/tkref/gemi/ref_full.png')
#            detail, tint, blur (pixels: larger keeps more of the drawn light), mirrored too
HOW = dict(face=(.45, .28, 30, 1), arm=(.75, .25, 20, 1), fingers=(.5, .25, 20, 0), locks=(.06, .0, 12, 0), pants=(.40, .30, 26, 1), belt=(.6, .2, 14, 0), tail=(.5, .2, 14, 0), knot=(.6, .2, 14, 0), suit=(.5, .2, 20, 1), neck=(.4, .1, 20, 1), collar=(.6, .4, 22, 1))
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
            kd, kt, sg, mir = HOW.get(nm, (.30, .22, 20, 1)); Y, X = np.nonzero(part == i)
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
            if nm == 'pants': vis = vis * smoothstep(.16, .09, L) * smoothstep(3.6, 2.2, R[:, 2] / np.maximum(R[:, 0], .003))          # no lit floor, no ribbon seen between the legs
            if nm == 'pants': vis = vis * np.maximum(smoothstep(.125, .165, abs(p[:, 0])), smoothstep(.94, .965, p[:, 2])); k_ = (smoothstep(.150, .090, abs(p[:, 0])) * smoothstep(.95, .91, p[:, 2]))[:, None] * .8; C[Y, X] = C[Y, X] * (1 - k_) + np.array((.020, .027, .050)) * k_      # the seat stretches most: plain cloth there
            if nm == 'pants': SE = np.zeros(part.shape, np.float32); SE[Y, X] = smoothstep(.135, .075, abs(p[:, 0])) * smoothstep(.97, .93, p[:, 2]); Image.fromarray((gaussian_filter(SE, 2) * 255).astype(np.uint8)).save('/home/user/work3d/out/gemini_seat.png')       # gemi/pack.sh takes the shade of the closed legs out there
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
        Image.fromarray((np.isin(part, [i for i, nm in enumerate(names) if nm == 'locks']) * 255).astype(np.uint8)).save('/home/user/work3d/out/gemini_hair.png')        # gemi/pack.sh smooths the relief of the hair
        H = worn(C, O, pos, part, px, raw) + cloth(C, O, pos, part, px, names, x)
        print('painted from the picture:', seen, 'texels', round(time.time() - t0), 's'); return C, O, H
    return post
def dust(c, p):
    """Freckles of star dust on the cheekbones."""
    rng = np.random.default_rng(4); f = p[:, 1] < -.06
    for s in (1, -1):
        for _ in range(11): u, v, r = rng.uniform(.030, .064), rng.uniform(1.568, 1.590), rng.uniform(.0005, .0011); a = rng.uniform(0, 3.1); dx, dz = p[:, 0] * s - u, p[:, 2] - v; q = np.hypot(dx * math.cos(a) + dz * math.sin(a), (dz * math.cos(a) - dx * math.sin(a)) * 1.9); k = smoothstep(r * 1.3, r * .5, q) * f * .7; c = c * (1 - k[:, None]) + np.array((.035, .03, .05)) * k[:, None]
    return c
def cloth(C, O, pos, part, px, names, x):
    """The trousers: heavy waxed cloth, worn brown on the thighs and along the seams, with a stitched seam down the outside front and the back of each leg and a fly. Returns the relief in metres."""
    H = np.zeros(part.shape)
    for i, nm in enumerate(names):
        if nm != 'pants': continue
        Y, X = np.nonzero(part == i)
        if not len(Y): continue
        p = pos[Y, X]; w = np.maximum(px[Y, X], .0006); c = C[Y, X]; h = np.zeros(len(p)); n0, n1, n2, n3 = vnoise(p * 15 + 2), vnoise(p * 55 + 5), vnoise(p * 170 + 1), vnoise(p * 420 + 7); D = np.full(len(p), 9.); S = D.copy(); T = np.zeros(len(p)); front = np.zeros(len(p))
        for s, L in ((1, 'L'), (-1, 'R')):
            f = x.limb['thigh.' + L]; q = p - np.array(f.a); v = q @ np.array(f.d); a, b = q @ np.array(f.X), q @ np.array(f.Y); u = np.degrees(np.arctan2(b, a)); r = np.hypot(a, b); own = p[:, 0] * s > .004; front = np.maximum(front, own * np.exp(-((u - (138 if s > 0 else 62)) / 66) ** 2))
            for line in (((-.08, 112), (.05, 144), (.17, 164), (.29, 156), (.42, 116)) if s > 0 else ((-.08, 52), (.10, 50), (.25, 56), (.42, 62)), ((-.08, -62), (.12, -70), (.28, -84), (.42, -92))):
                d = ((u - np.interp(v, [k[0] for k in line], [k[1] for k in line]) + 180) % 360 - 180) * D2R * r; m = own & (abs(d) < abs(D)); D = np.where(m, d, D); S = np.where(m, v, S)
        fly = (p[:, 1] < 0) & (p[:, 2] > .80); d = p[:, 0] - .020 * smoothstep(.82, .88, p[:, 2]); m = fly & (abs(d) < abs(D)); D, S = np.where(m, d, D), np.where(m, p[:, 2], S)
        ad = abs(D); cl = .28 * n0 + .32 * n1 + .40 * n2; z = p[:, 2]; zone = smoothstep(.90, .80, z) * smoothstep(.52, .60, z)
        rub = smoothstep(.56, .68, cl + .11 * front * zone + .08 * np.exp(-(ad / .009) ** 2) + .05 * np.exp(-((z - .63) / .04) ** 2) - .06 * (1 - zone)); rub = rub * (.12 + .88 * smoothstep(.42, .58, n3 * .6 + n2 * .4))
        c = c * (.82 + .36 * n1)[:, None] * (.90 + .20 * n3)[:, None]; c = c * (1 - .70 * rub[:, None]) + (np.array((.165, .088, .046)) * (1 - n2[:, None] * .5) + .010) * .70 * rub[:, None]
        pale = smoothstep(.60, .74, .5 * vnoise(p * 17 + 31) + .3 * vnoise(p * 60 + 3) + .2 * n3 + .06 * front * zone) * (1 - rub) * .40; c = c * (1 - pale[:, None]) + np.array((.060, .078, .125)) * pale[:, None]                         # rubbed thin: paler blue
        gr = np.exp(-(D / np.maximum(.0017, w * 1.1)) ** 2); lip = np.exp(-((ad - .0052) / .0030) ** 2); st = np.exp(-((ad - .0054) / np.maximum(.0008, w * .7)) ** 2) * (np.mod(S, .0080) < .0052); c = c * (1 - .86 * gr[:, None]) * (1 + .62 * lip[:, None]); c = c * (1 - .55 * st[:, None]) + np.array((.115, .105, .110)) * .55 * st[:, None]
        h += .0017 * lip - .0020 * gr + .0003 * st + .00022 * (n3 - .5) + .0004 * (n2 - .5) - .0002 * rub; H[Y, X] = h; C[Y, X] = np.clip(c, 0, 1); O[Y, X, 1] = np.clip(np.maximum(O[Y, X, 1], .74) + .10 * rub + .06 * (n2 - .5), .70, 1); O[Y, X, 2] = 0
    return H
def vnoise(q):
    """Smooth noise 0..1 at many points at once."""
    i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f); r = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): h = (i[:, 0] + a) * 73856093 ^ (i[:, 1] + b) * 19349663 ^ (i[:, 2] + c) * 83492791; h = (h ^ (h >> 13)) * 1274126177; w = (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2]); r = r + w * (((h ^ (h >> 16)) & 0xffff) / 65535.)
    return r
DIRS = [(np.array(a) / np.linalg.norm(a), np.array(b) / np.linalg.norm(b)) for a, b in (((1, .3, .5), (-.5, .1, .95)), ((.4, .2, -1), (1, -.1, .36)), ((.1, 1, .6), (.9, .2, -.45)))]
SEAM = dict(pec=.0110, blade=.0100, waist=.0095, rib=.0085, paulplate=.0100, shin=.0095, calf=.0095, knee=.0080, tasset=.0095, strap=.0055, abs=.0060)      # an engraved line this far inside the edge
def worn(C, O, pos, part, px, raw):
    """Armour that has been fought in: paint chipped off the edges down to the steel, fine scratches, an engraved line that follows the outline. Returns the relief in metres."""
    H = np.zeros(part.shape)
    for i, o in enumerate(raw):
        sf = bake.surf(o.data.materials[0]); nm = o.name.split('.')[0]
        if sf not in ('enamel', 'metal'): continue
        Y, X = np.nonzero(part == i)
        if not len(Y): continue
        p = pos[Y, X]; w = px[Y, X]; n1, n2, big = vnoise(p * 260), vnoise(p * 60 + 9), vnoise(p * 16 + 3); c = C[Y, X]; h = bpy.data.objects.get(o.get('hi', '')); d = np.full(len(p), 9.)
        if h and 'rimw' in h.data.attributes: a = np.empty(len(h.data.vertices)); h.data.attributes['rimw'].data.foreach_get('value', a); cv = co(h); ed = np.empty(len(h.data.edges) * 2, int); h.data.edges.foreach_get('vertices', ed); ed = ed.reshape(-1, 2); ed = ed[(a[ed] > .9).all(1)]; E = np.concatenate([cv[ed[:, 0]] * (1 - t) + cv[ed[:, 1]] * t for t in np.linspace(0, 1, 13)[:-1]]) if len(ed) else cv[:0]; d = cKDTree(E).query(p)[0] if len(E) else d                 # the rim is a line: points every millimetre, not only its corners
        c = (lambda g: g + (c - g) * (.64 if sf == 'enamel' else .8))((c @ (.2126, .7152, .0722))[:, None]); c = np.clip(c * (np.array((1.24, 1.28, 1.36)) if sf == 'enamel' else np.array((1.12, 1.14, 1.20))), 0, .9); s = np.zeros(len(p))                   # the stages are dark: the lacquer has to carry its own blue
        for k, (a, b) in enumerate(DIRS): v = vnoise(np.stack([p @ a * 26, p @ b * 620, np.full(len(p), k * 5.)], 1)); m = vnoise(np.stack([p @ a * 20 + 50, p @ b * 46, np.full(len(p), k * 7.)], 1)); s = np.maximum(s, smoothstep(.80, .90, v) * smoothstep(.52, .78, m))
        chip = smoothstep(.0002, -.0008, d - (.0002 + .0065 * np.maximum(0, n2 * .65 + n1 * .35 - .62) * (1 + big))) if sf == 'enamel' else np.zeros(len(p)); s = s * (1 - chip) * (.55 if sf == 'enamel' else .35); dirt = smoothstep(.55, .85, n2 * .5 + big * .5)
        steel = np.array((.36, .39, .45)); g = 0.
        if nm in SEAM: q = np.maximum(.0008, w * .9); g = np.exp(-((d - SEAM[nm]) / q) ** 2); c = c * (1 - .50 * g[:, None]); lit = np.exp(-((d - SEAM[nm] - q * 2) / q) ** 2); c = c * (1 + .15 * lit[:, None]); H[Y, X] -= .0005 * g
        if sf == 'enamel' and nm in ('pec', 'paulplate', 'shell', 'rib', 'blade'):                                                           # star dust in the blue
            q = p / .0075; i_ = np.floor(q); hs = lambda k: np.modf(np.abs(np.sin(i_ @ np.array((127.1 + k, 311.7, 74.7 - k))) * 43758.5453))[0]; r_ = np.linalg.norm(q - i_ - .5 - .3 * (np.stack([hs(1), hs(2), hs(3)], 1) - .5), axis=1) * .0075; on_ = smoothstep(.0009, .0003, r_) * (hs(4) > .80) * (.35 + .65 * hs(5)) * smoothstep(.35, .65, big); c = c + np.array((.22, .36, .62)) * on_[:, None]
        r1 = np.maximum(.0006, w * .62); lit_ = smoothstep(r1, r1 * .30, np.abs(d - .0001)) * (.10 + .90 * smoothstep(.36, .62, n2 * .55 + big * .45)) * (1. if sf == 'enamel' else .75) * (.3 if nm == 'finger' else 1.); c = c * (1 - lit_[:, None]) + np.array((.80, .89, 1.)) * lit_[:, None]       # rubbed bright along every bevel
        if nm in ('shin', 'calf', 'instep', 'heel', 'kneecap', 'tassetp'): r2 = np.maximum(.0011, w * .9); l2 = (smoothstep(r2, r2 * .45, np.abs(d - .0003)) * (.62 + .38 * smoothstep(.3, .6, n2)))[:, None]; c = c * (1 - l2) + np.array((.66, .73, .82)) * l2; O[Y, X, 1] = O[Y, X, 1] * (1 - l2[:, 0]) + .30 * l2[:, 0]       # leg plates: a thin, steady steel edge, as round the knee in the picture
        fi = .25 if nm in ('finger', 'pinn') else 1.; s = s * fi; c = c * (1 - (.18 if sf == 'metal' else .08) * fi * dirt[:, None]); c = c * (1 - .5 * s[:, None]) + (c * 1.3 + .10) * .5 * s[:, None]; c = c * (1 - chip[:, None]) + steel * (.8 + .4 * n1[:, None]) * chip[:, None]; C[Y, X] = np.clip(c, 0, 1); H[Y, X] -= .00018 * chip + .00006 * s
        O[Y, X, 1] = np.clip(O[Y, X, 1] + .14 * dirt + .12 * s + .10 * chip, .1, 1); O[Y, X, 2] = np.maximum(O[Y, X, 2], np.maximum(chip * .9, .35 * (sf == 'enamel')))
        if nm in ('bracer', 'cuff', 'finger', 'pinn', 'palm', 'thumbbase', 'shell', 'rim', 'fin'): O[Y, X, 2] = np.minimum(O[Y, X, 2], .55); C[Y, X] = np.clip(C[Y, X] * 1.30, 0, .9)        # part lacquer, part steel: pure metal would only mirror the dark stage                  # metal flakes under the lacquer
    return H
