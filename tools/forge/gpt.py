"""Jipity: the smartest person in any meeting. An invented face (generic CC0 sculpt, restyled) with swept dark hair, thin glasses and a lit seam
down one temple that gives the agent away. Navy blazer, green knit, white collar, a pass on a lanyard, boxing tape on both fists."""
from hair import *
# ---------------------------------------------------------------- the face. Lengths of the base sculpt; the finished head is S times larger around the neck N
S, N, EB = 1.12, np.array((0, .02, 1.425)), 1.10
EYE0 = np.array((.0337, -.1222, 1.5725))
def grow(P): w = smoothstep(1.415, 1.50, P[:, 2])[:, None]; return N + (P - N) * (1 + (S - 1) * w)
def base(P): return N + (P - N) / S                                     # back to the sculpt's own measures (above the neck)
# every row pushes a soft ball of the sculpt, both sides alike: centre, reach, push, in mm (x outward)
FACE = [((58, -98, 1553), (15, 18, 10), (2.4, -1.3, .6)), ((50, -95, 1516), (17, 25, 14), (-3.0, 2., 0)),                              # cheekbone, hollow cheek
    ((28, -140, 1593), (17, 14, 7), (0, -2.2, -1.6)), ((10, -145, 1586), (9, 14, 8), (0, .6, 0)), ((74, -95, 1590), (14, 25, 16), (-1.5, 0, 0)),  # brow ridge, root of the nose, temple
    ((66, -60, 1492), (12, 26, 10), (1.6, 0, -2.6)), ((54, -85, 1473), (12, 22, 8), (1.0, -1, -2.0)),                                   # jaw corner, jaw line
    ((11, -142, 1467), (12, 14, 10), (1.2, -3.2, -2.4)), ((0, -142, 1467), (9, 14, 10), (0, -2.4, -2.2)),                                # chin
    ((0, -164, 1541), (9, 10, 9), (0, -.3, 2.4)), ((15, -148, 1535), (7, 10, 7), (-2.6, 0, .9)), ((8, -156, 1543), (6, 9, 8), (-1.3, 0, .4)),   # nose: tip up, wings in
    ((8, -154, 1557), (6, 12, 16), (-1.7, -.4, 0)), ((0, -150, 1567), (6, 8, 9), (0, -1.6, 0)),                                          # narrow bridge with a small bump
    ((31, -142, 1502), (6, 8, 5), (-3.2, .6, 1.0)), ((16, -148, 1502), (12, 10, 9), (-1.0, 0, 0)),                                       # mouth: narrower, corners up
    ((8, -154, 1509), (10, 7, 4), (0, -1.0, .9)), ((0, -153, 1496), (13, 8, 4.5), (0, -1.7, -1.1)), ((0, -146, 1487), (14, 10, 4), (0, 1.2, 0)), # lips and the crease under them
    ((22, -60, 1445), (9, 20, 26), (1.5, -2., 0)), ((0, -78, 1443), (7, 12, 9), (0, -2.5, 0)),                                          # neck cords, Adam's apple
    ((34, -136, 1561), (13, 10, 5), (0, -.5, 0)), ((42, -128, 1584), (14, 12, 5), (0, -.8, -.4)), ((34, -134, 1577.5), (13, 7, 3.2), (0, 0, 1.3))]   # lower lid pad, outer hood, upper lid a little higher
def warp(P):
    """Base sculpt to finished head, for any points of the body: an invented, handsome young face whose two halves are not alike."""
    P = np.asarray(P, float).reshape(-1, 3); s = np.where(P[:, 0] > 0, 1., -1.); q = P.copy(); q[:, 0] = np.abs(q[:, 0]); f = smoothstep(-.02, -.08, P[:, 1]) * smoothstep(1.42, 1.45, P[:, 2])
    d = q - EYE0; r = np.linalg.norm(d, axis=1); m = q + d * (EB - 1) * np.exp(-(r / .0235) ** 4)[:, None]; m[:, 2] += .0016 * smoothstep(.022, .050, q[:, 0]) * np.exp(-(r / .022) ** 4)
    for c, k, p in FACE: m += np.exp(-(((q - np.array(c) / 1e3) / (np.array(k) / 1e3)) ** 2).sum(1))[:, None] * np.array(p) / 1e3
    m[:, 0] = q[:, 0] + (m[:, 0] - q[:, 0]) * np.minimum(1, q[:, 0] / .006)                                                         # no sideways push on the middle line, or the two halves would fold over each other
    m[:, 0] *= 1 - .035 * f * np.exp(-((P[:, 2] - 1.50) / .03) ** 2); m[:, 2] -= .003 * f * smoothstep(1.487, 1.455, P[:, 2]); L = smoothstep(-.004, .004, P[:, 0]); x, z = m[:, 0] * s, m[:, 2]
    x = x + .0008 * np.exp(-((P[:, 2] - 1.556) / .016) ** 2) * smoothstep(.02, .004, q[:, 0]) * f                                      # nose bends a little to his left, left brow and mouth corner higher, right ear lower
    z = z + .0010 * L * f * np.exp(-((P[:, 2] - 1.592) / .010) ** 2) * smoothstep(.005, .02, q[:, 0]) + .0012 * L * np.exp(-(((q - np.array((.031, -.142, 1.502))) / .010) ** 2).sum(1)) - .0015 * (1 - L) * smoothstep(.072, .080, q[:, 0]) * smoothstep(1.60, 1.58, P[:, 2]) * smoothstep(1.50, 1.52, P[:, 2])
    return grow(np.stack([x, m[:, 1], z], 1))
EYE, ER = np.array((.0362, -.1355, 1.5926)), .0156                       # centre and radius of the ball that the finished lids close on
IRIS, LOOK = .44, np.array((-.02, -1, -.035))                            # iris radius / ball radius; where he looks at rest
def sees(word):                                                          # does the game know this surface yet? (strand, lens and eye shaders are written by others: the model switches over by itself)
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src3d/materials.js'); return bool(re.search(r'\b%s\s*:\s*\{' % word, open(f).read())) if os.path.exists(f) and os.environ.get('NOSEE') != '1' else False

# ---------------------------------------------------------------- painting at atlas sharpness: PAINT[part name] = fn(p, c, r, px) -> colour, roughness, height; flat arrays, one row per texel
PAINT = {}
def post(C, N_, O, pos, part, px, names):
    H = np.zeros(part.shape); C = C.copy(); O = O.copy()
    for n in dict.fromkeys(names):
        if n in PAINT:
            m = np.isin(part, [i for i, k in enumerate(names) if k == n])
            if m.any(): c, r, h = PAINT[n](pos[m].astype(float), C[m].astype(float), O[m][:, 1].astype(float), px[m].astype(float)); C[m] = c; O[m, 1] = r; H[m] = h
    return C, O, H
def fog(p, k, o=3, seed=0): return sum(vnoise(p * k * 2 ** i, seed + i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o)) - .5
def soft(p, c, r): return np.exp(-(((p - np.array(c)) / np.array(r)) ** 2).sum(1))
def drawn(p, px, hairs, w):
    """Single hairs on the skin: hairs = [points], w half width. Returns cover 0..1 and how far along its hair each texel lies."""
    Q, T = [], []
    for h in hairs: h = np.asarray(h); n = max(2, int(np.linalg.norm(np.diff(h, axis=0), axis=1).sum() / .0002)); t = np.linspace(0, 1, n); s = np.linspace(0, 1, len(h)); Q.append(np.stack([np.interp(t, s, h[:, i]) for i in range(3)], 1)); T.append(t)
    Q, T = np.concatenate(Q), np.concatenate(T); a = np.zeros(len(p)); t = np.zeros(len(p)); lo, hi = Q.min(0) - .002, Q.max(0) + .002; i = np.flatnonzero(((p > lo) & (p < hi)).all(1))
    if len(i): d, j = cKDTree(Q).query(p[i], distance_upper_bound=.0025); ok = np.isfinite(d); i, d, j = i[ok], d[ok], j[ok]; ww = w * np.interp(T[j], [0, .15, .6, 1], [.7, 1, .9, .25]); e = np.maximum(px[i] * .55, 1e-5); a[i] = np.clip((ww + e - d) / (2 * e), 0, 1) * np.minimum(1, ww / e + .25); t[i] = T[j]
    return a, t

def skin_paint(cut, brows, EC):
    """The whole skin of head and neck: warm and cool zones, lips, lids, stubble, freckles, pores, creases, the clipped hair at the edge of the haircut."""
    def fn(p, c, r, px):
        b = base(p); q = b.copy(); q[:, 0] = np.abs(q[:, 0]); k = 1 + .5 * fog(p, 40, 3, 1); mul = np.ones_like(c); h = np.zeros(len(p)); face = smoothstep(-.03, -.08, b[:, 1]) * smoothstep(1.44, 1.47, b[:, 2])
        def zone(col, a): nonlocal mul; a = np.clip(a, 0, 1)[:, None]; mul = mul * (1 - a + a * np.array(col))
        ear = smoothstep(.0755, .080, q[:, 0]) * smoothstep(1.522, 1.528, b[:, 2]) * smoothstep(1.592, 1.584, b[:, 2]); nose = soft(q, (0, -.163, 1.540), (.013, .016, .011)) + .8 * soft(q, (.015, -.150, 1.535), (.008, .012, .008)); cheek = soft(q, (.045, -.125, 1.543), (.022, .03, .019))
        zone((1.03, 1.01, .93), .6 * face * smoothstep(1.585, 1.60, b[:, 2])); zone((1.10, .76, .70), .62 * cheek * k); zone((1.10, .74, .68), .62 * nose * k); zone((1.08, .72, .66), .7 * ear * k); zone((.80, .62, .58), .7 * ear * smoothstep(.0865, .080, q[:, 0]) * smoothstep(-.030, -.040, b[:, 1]) * smoothstep(1.536, 1.545, b[:, 2]))
        zone((.84, .72, .78), .55 * (soft(q, (.034, -.136, 1.5665), (.017, .02, .0075)) + .8 * soft(q, (.021, -.135, 1.577), (.008, .02, .010)) + .6 * soft(q, (.036, -.135, 1.582), (.016, .02, .006))) * k)
        zone((.93, .87, .84), .5 * smoothstep(1.475, 1.455, b[:, 2])); zone((.90, .80, .78), .35 * soft(q, (0, -.147, 1.4875), (.016, .012, .0035)))
        # lips, drawn on their own outline
        x = q[:, 0] * 1e3; n = .5 * fog(p, 350, 2, 4) + .5 * fog(p, 120, 2, 9); top = np.interp(x, [0, 2, 6, 14, 22, 27.5, 29], [1510.3, 1510.5, 1511.4, 1509.2, 1506., 1503.3, 1502.6]) / 1e3; bot = np.interp(x, [0, 8, 15, 22, 27.5, 29], [1491.6, 1492.2, 1494.3, 1498., 1501.8, 1502.4]) / 1e3; e = .0006 + n * .0006
        z = b[:, 2] - .0009 * (b[:, 0] > 0) * smoothstep(.015, .03, q[:, 0]); lip = smoothstep(-e, e + .0005, top - z) * smoothstep(-e, e + .0005, z - bot) * smoothstep(-.130, -.136, b[:, 1]) * (x < 29.5); low = z < 1.5023
        zone((.90, .58, .56), .85 * lip); zone((1.06, 1.06, 1.06), lip * low); seam = np.exp(-((z - 1.5024) / .0011) ** 2) * smoothstep(-.130, -.136, b[:, 1]) * smoothstep(.0315, .027, q[:, 0]); zone((.42, .24, .24), .8 * seam); inn = smoothstep(-.1478, -.1465, b[:, 1]) * np.exp(-((z - 1.5024) / .0016) ** 2) * smoothstep(.026, .022, q[:, 0]) * lip; zone((.3, .14, .14), inn)
        # lids: a pink wet rim where the skin meets the ball
        rim = 0
        for s in (1, -1): d = np.linalg.norm(p - EC * np.array((s, 1, 1)), axis=1); rim = rim + smoothstep(.0172, .0164, d) * (p[:, 1] < EC[1] - .002)
        zone((1.05, .70, .66), .8 * np.clip(rim, 0, 1)); nos = smoothstep(.010, .002, np.linalg.norm((q - np.array((.0095, -.149, 1.5345))) * np.array((1, .6, 1.5)), axis=1)); zone((.45, .28, .26), .9 * nos)
        # beard shadow and its single hairs, freckles, moles
        beard = face * np.clip(smoothstep(1.522, 1.505, b[:, 2] + .25 * np.maximum(0, .03 - q[:, 0])) * smoothstep(.0, .01, top - z + .012 + (x > 29) * .02) + soft(q, (.010, -.150, 1.519), (.016, .02, .006)), 0, 1) * (1 - lip) * smoothstep(1.440, 1.462, b[:, 2]); zone((.80, .83, .88), .33 * beard * (1 + fog(p, 90, 2, 6)))
        cell = vnoise(p * 1500, 21); st = smoothstep(.80, .90, cell) * beard; zone((.62, .55, .52), .38 * st); fr = smoothstep(.80, .87, vnoise(p * 620, 31)) * smoothstep(.42, .6, vnoise(p * 90, 33)) * np.clip(cheek + nose, 0, 1); zone((.88, .80, .74), .5 * fr)
        for mo in ((.0405, -.118, 1.5275), (-.046, -.052, 1.455)): zone((.40, .30, .27), .85 * smoothstep(.0011, .0006, np.linalg.norm((b - np.array(mo)) * np.array((1, .25 if mo[0] > 0 else 1, 1)), axis=1)))
        # clipped hair on the scalp: a fade into the haircut, drawn as short streaks along the combed direction
        o = cut.over(p) + 7 * fog(p, 60, 2, 41); tp = cut.top(p); fl = cut.flow(p); d = p - cut.C; al = (d * fl).sum(1)[:, None]; sk = vnoise((d - fl * al) * 1700 + fl * al * 150, 51); sk2 = vnoise((d - fl * al) * 900 + fl * al * 90, 53); wide = np.where(tp > .5, 7., 16.); den = smoothstep(-wide * .8, wide * .15, o) * smoothstep(1.43, 1.47, p[:, 2])
        den = den * (1 - .96 * smoothstep(.0765, .078, q[:, 0]) * smoothstep(-.062, -.055, b[:, 1]) * smoothstep(.004, -.004, b[:, 1]) * smoothstep(1.588, 1.583, b[:, 2])); cov = np.clip(den * 1.25 - .55 * sk - .25 * sk2, 0, 1) * smoothstep(0, .12, den); cov = np.clip(cov * 1.7, 0, .93)
        # brows: a dark ground and single hairs over it
        ba = np.zeros(len(p)); bt = ba.copy()
        for lines, mid in brows: dd, j = cKDTree(mid[:, :3]).query(p, distance_upper_bound=.012); ok = np.isfinite(dd); g = np.zeros(len(p)); g[ok] = smoothstep(1.15, .35, dd[ok] / mid[j[ok], 3]) * mid[j[ok], 4]; zone((.28, .21, .19), .82 * g * (.75 + .5 * vnoise(p * np.array((500, 500, 1400)), 77))); a, t = drawn(p, px, lines, .00027); ba = np.maximum(ba, a); bt = np.maximum(bt, t * a)
        # relief: pores, lip creases, two faint brow lines
        mo = fog(p, 210, 3, 65); zone((.90, .74, .70), np.clip(.30 + 1.6 * mo, 0, .8) * (1 - lip) * (.4 + .6 * face)); pore = np.clip(1 - 2.2 * vnoise(p * 900, 61), 0, 1) * (1 - lip) * (1 - np.clip(rim, 0, 1)) * (.35 + .65 * np.clip(cheek + nose * 1.2 + beard * .5, 0, 1)) * face; h -= 8e-5 * pore; zone((.86, .78, .74), .6 * pore); h += 6e-5 * fog(p, 420, 2, 63) * (1 - lip)
        cr = np.abs(np.sin((q[:, 0] * 1e3 * 2.4 + 2.2 * fog(p, 260, 2, 71) + (z - 1.5023) * 1e3 * .12 * x * .2))) ** .5; h -= 9e-5 * (1 - cr) * lip; zone((.84, .78, .78), .5 * (1 - cr) * lip)
        for zz in (1.6245, 1.6335): h -= 9e-5 * np.exp(-((b[:, 2] - zz - .0016 * np.sin(b[:, 0] * 70) - .004 * fog(p, 30, 1, 81)) / .0007) ** 2) * smoothstep(.034, .018, q[:, 0]) * face
        h += 1.1e-4 * cov * sk + 1.6e-4 * ba; c = c * mul; dark = np.array(HAIR[1]); c = c * (1 - cov[:, None]) + dark * (.55 + .8 * sk)[:, None] * cov[:, None]; c = c * (1 - .9 * ba[:, None]) + dark * (.75 + .5 * bt)[:, None] * .9 * ba[:, None]
        r = .52 - .10 * np.clip(nose + smoothstep(1.59, 1.605, b[:, 2]) * face * soft(q, (0, -.14, 1.62), (.03, .1, .02)), 0, 1) - .17 * lip - .07 * soft(q, (.034, -.135, 1.580), (.017, .02, .007)) + .05 * beard + .08 * smoothstep(1.47, 1.45, b[:, 2]) + .06 * pore + .18 * fog(p, 130, 3, 91); r = np.where(rim > .5, .16, r); r = r * (1 - cov) + .55 * cov; return c, r, h
    return fn
def eye_paint(EC):
    """Iris with fibres, dark rim and pupil, a white that is never white, veins at the corners, the shade of the upper lid."""
    def fn(p, c, r, px):
        s = np.where(p[:, 0] > 0, 1., -1.); o = unit(p - EC * np.stack([s, s * 0 + 1, s * 0 + 1], 1)); L = np.stack([LOOK[0] * s, s * 0 + LOOK[1], s * 0 + LOOK[2]], 1); L = unit(L); rt = unit(np.cross(L, np.array((0, 0, 1.)))); up = np.cross(rt, L); x, y, z = (o * rt).sum(1), (o * up).sum(1), (o * L).sum(1)
        rr = np.hypot(x, y); aa = px / ER; iris = smoothstep(IRIS + .025 + aa, IRIS - .02 - aa, rr) * (z > 0); rho = rr / IRIS; th = np.arctan2(y, x); pu = .36; fib = .5 + .25 * np.sin(th * 23 + 2.5 * np.sin(th * 5)) + .25 * np.sin(th * 41 + 3 * np.sin(th * 3 + rho * 4)); fib = .6 * fib + .4 * vnoise(np.stack([np.cos(th) * 16, np.sin(th) * 16, rho * 3], 1), 3)
        g = smoothstep(pu, pu + .40, rho)[:, None]; ir = (np.array(hexc('#9BD9B0')) * (1 - g) + np.array(hexc('#3E8F70')) * g) * (.45 + 1.0 * fib * smoothstep(pu, .6, rho))[:, None]; rimk = smoothstep(.76, 1., rho)[:, None]; ir = ir * (1 - rimk) + np.array(hexc('#12302A')) * rimk; ir = ir * (1.25 - .55 * smoothstep(-.3, .35, y))[:, None]; pk = smoothstep(pu - .06, pu + .05, rho)[:, None]; ir = ir * pk + .0035 * (1 - pk)
        ex = np.abs(x); vein = smoothstep(.07, .0, np.abs(fog(p, 260, 2, 5) + .02)) * smoothstep(.45, .85, ex); w = np.array(hexc('#DCD3CC')) * (1 - .55 * smoothstep(.45, 1., ex)[:, None] * (1 - np.array((.95, .62, .56)))) * (1 - .30 * vein[:, None] * (1 - np.array((.95, .45, .42)))) * (1 - .40 * smoothstep(IRIS + .10, IRIS, rr))[:, None]
        el = np.degrees(np.arcsin(np.clip(o[:, 2], -1, 1))); sh = (.34 + .66 * smoothstep(17, -2, el)) * (.72 + .28 * smoothstep(-24, -14, el)); c = (w * (1 - iris[:, None]) + ir * iris[:, None]) * sh[:, None]; return c, .24 - .17 * np.maximum(iris, smoothstep(-15, -21, el)), np.zeros(len(p))
    return fn
HAIR = [hexc('#17100D'), hexc('#2E1F18'), hexc('#4E3527')]

def head_parts(body, M, C, EC, line, part, out):
    """Skin, eyes, lashes, brows and hair. Returns the parts, the scalp bvh and the haircut."""
    parts = []; hi, lo = load_body('male', 3), load_body('male', 1)
    for o in (hi, lo): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < 1.372 or abs(v.co.x) > .112], context='VERTS'); bm.to_mesh(o.data); bm.free()
    hi.name = 'hi_skin'; raw3 = co(hi); set_co(hi, warp(raw3)); hi.hide_render = True; HB = bvh_of(hi)
    # the game's head: the sculpt's own second cage, whose points lie exactly on the finished surface, thinned out away from eyes, nose and mouth
    lo.name = 'skin'; base_lo = co(lo); set_co(lo, warp(base_lo))
    # the scalp without ears carries the hair
    sk = dup(lo, 'skull'); bl = {i for i, c in enumerate(base_lo) if abs(c[0]) > .0775 and 1.52 < c[2] < 1.590 and -.060 < c[1] < .0}; bm = bmesh.new(); bm.from_mesh(sk.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bl], context='VERTS'); bm.to_mesh(sk.data); bm.free(); skull = bvh_of(sk); bpy.data.objects.remove(sk); cut = Cut(skull, C, line, part)
    # inside of the sockets and the mouth, and scalp far under the hair, are never seen
    views = [V((math.sin(a * D2R) * math.cos(t * D2R), -math.cos(a * D2R) * math.cos(t * D2R), math.sin(t * D2R))) for a in (-70, -35, 0, 35, 70) for t in (-30, 0, 30)]
    def inside(c, n): o = V(c + n * .0004); return sum(HB.ray_cast(o, d, .2)[0] is None for d in views if d.dot(V(n)) > -.05) < 1   # nobody standing in front of him can see it
    nc = co(lo); nb = base_lo; bm = bmesh.new(); bm.from_mesh(lo.data); bm.verts.ensure_lookup_table(); kill = []
    for f in bm.faces:
        i = [v.index for v in f.verts]; c, b, n = nc[i].mean(0), nb[i].mean(0), np.array(f.normal); e = c - EC * np.array((1 if c[0] > 0 else -1, 1, 1)); r = np.linalg.norm(e)
        if (r < .0222 or r < .036 and e[1] > -.004) and e.dot(n) / r < -.30 and abs(b[0]) < .06 and b[1] < -.085 and 1.545 < b[2] < 1.60: kill.append(f)
        elif b[1] < -.045 and abs(b[0]) < .045 and 1.462 < b[2] < 1.545 and all(inside(p, n) for p in (c, *(nc[i] * .8 + c * .2))): kill.append(f)
        elif cut.over(c[None])[0] > 16: kill.append(f)
    print('head: faces', len(bm.faces), 'hidden', len(kill)); bmesh.ops.delete(bm, geom=kill, context='FACES'); bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.to_mesh(lo.data); bm.free(); lo.data.shade_smooth()
    g = lo.vertex_groups.new(name='keep'); bq = base(co(lo)); bq[:, 0] = np.abs(bq[:, 0]); ky = np.clip(soft(bq, EYE0 + np.array((0, -.008, 0)), (.021, .02, .015)) * 1.6 + soft(bq, (0, -.15, 1.502), (.030, .02, .014)) * 1.3 + .8 * soft(bq, (.008, -.155, 1.537), (.016, .02, .012)) + soft(bq, (.077, -.054, 1.527), (.009, .012, .016)) + .30 + .15 * (bq[:, 1] < -.05) + .42 * (bq[:, 0] > .076), 0, 1)
    for i, k in enumerate(ky): g.add([i], float(1 - k * .97), 'REPLACE')
    mod(lo, 'TRIANGULATE', quad_method='BEAUTY'); n1 = len(lo.data.polygons); mod(lo, 'DECIMATE', ratio=min(1, 7800 / n1), vertex_group='keep', vertex_group_factor=2.5); kq = base(co(lo)); print('thinned', n1, '->', len(lo.data.polygons), 'points near eyes', int(((np.abs(np.abs(kq[:, 0]) - .034) < .02) & (np.abs(kq[:, 2] - 1.5725) < .013) & (kq[:, 1] < -.1)).sum()), 'lips', int(((np.abs(kq[:, 0]) < .032) & (np.abs(kq[:, 2] - 1.502) < .012) & (kq[:, 1] < -.12)).sum()), 'of', len(kq)); lo.vertex_groups.clear()
    copy_weights(body, lo, 1); nm, W = weights_of(lo); P = co(lo); b = base(P); zl = np.clip(1.460 + (b[:, 1] + .13) * .42, 1.460, 1.502); hw = smoothstep(zl - .038, zl, b[:, 2])[:, None]; W = W / np.maximum(W.sum(1, keepdims=True), 1e-9) * (1 - hw) + hw * (np.array(nm) == 'head')   # skull and jaw are bone: they go with the head alone, or the face slides off its own eyes and glasses. The throat does the bending
    add = {k: np.zeros(len(P)) for k in ('lidL0', 'lidR0', 'browL0', 'browR0')}
    for s, L in ((1, 'L'), (-1, 'R')):                                  # the upper lid turns about the ball with its bone: most at the edge, nothing at the fold. A little of the forehead follows the brow
        e = P - EC * np.array((s, 1, 1)); r = np.linalg.norm(e, axis=1); el = np.degrees(np.arctan2(e[:, 2], np.hypot(e[:, 0], e[:, 1]))); az = np.degrees(np.arctan2(e[:, 0] * s, -e[:, 1])); rim = 14 - 12 * (az / 62) ** 2
        add['lid%s0' % L] = .68 * smoothstep(30, 15, el - (rim - 14) * .6) * smoothstep(rim - 9, rim - 4, el) * smoothstep(.0215, .0185, r) * smoothstep(74, 56, np.abs(az)) * (e[:, 1] < 0)
        b = base(P); add['brow%s0' % L] = .36 * np.exp(-((b[:, 2] - 1.5955) / .0085) ** 2) * smoothstep(.004, .016, b[:, 0] * s) * smoothstep(.066, .052, b[:, 0] * s) * smoothstep(-.09, -.11, b[:, 1])
    A = np.stack([add[k] for k in add], 1); W = np.hstack([W * (1 - A.sum(1, keepdims=True)), A]); set_weights(lo, nm + list(add), W, top=4)
    flat_uv(lo)
    paint(hi, M['skin']); paint(lo, M['skin']); lo['hi'] = hi.name; lo['uvkeep'] = lo['tight'] = lo['nocull'] = 1; lo['texel'] = 13; lo['tris'] = len(lo.data.polygons); print('head tris', lo['tris']); parts.append(lo)
    # a dark plug behind the lips, so no light ever shines through the mouth
    x = np.linspace(-.024, .024, 13); g = warp([(a, np.interp(abs(a), (0, .010, .015, .020, .024), (-.1510, -.1504, -.1486, -.1455, -.1412)) + y, z) for z, y in ((1.5050, .0045), (1.5022, .0030), (1.4990, .0045)) for a in x]); o = from_data('plug', g, [(j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i) for j in range(2) for i in range(12)])
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    rigid(o, 'head'); paint(o, M['skin'], color=(.10, .045, .045)); parts.append(o)
    for s in (1, -1):
        L = 'LR'[s < 0]; c = EC * np.array((s, 1, 1)); look = V(LOOK * np.array((s, 1, 1))).normalized(); Q = look.to_track_quat('Z', 'Y').to_matrix()
        ring = [1e-3, 8, 16, 23, 28, 36, 50, 70, 92]; bulge = lambda a: 1 + .060 * float(smoothstep(27, 8, a))
        o = from_data('eye', [V(c) + Q @ V((math.sin(a * D2R) * math.cos(t), math.sin(a * D2R) * math.sin(t), math.cos(a * D2R))) * (ER * bulge(a)) for a in ring for t in np.linspace(0, 2 * math.pi, 25)[:-1]], [(j * 24 + i, j * 24 + (i + 1) % 24, (j + 1) * 24 + (i + 1) % 24, (j + 1) * 24 + i) for j in range(len(ring) - 1) for i in range(24)]); weld(o, .00005)
        e = co(o) - c
        if (normals(o) * e).sum() < 0: o.data.flip_normals()
        rigid(o, 'head'); paint(o, M.get('ball', M['eye'])); o['texel'] = 12; o['tight'] = o['nocull'] = 1; parts.append(o)
        # the edge of the upper lid, found on the finished surface by looking out from the ball; lashes stand on it, a wet line lies on the lower one
        up, dn = [], []
        for az in np.linspace(-60, 62, 25):
            def hits(el): d = np.array((math.sin(az * D2R) * math.cos(el * D2R) * s, -math.cos(az * D2R) * math.cos(el * D2R), math.sin(el * D2R))); h = HB.ray_cast(V(c + d * (ER + .0001)), V(d), .010); return h[0] is not None
            e0 = -6 - 3 * abs(az) / 60; eu = next((e for e in np.arange(e0, 40, .5) if hits(e)), None); ed = next((e for e in np.arange(e0, -45, -.5) if hits(e)), None)
            for st, e in ((up, eu), (dn, ed)):
                if e is not None: st.append((az, e))
        print('lid edges', L, [(round(a), round(float(e))) for a, e in up[::6]], [(round(a), round(float(e))) for a, e in dn[::6]])
        pt = lambda az, el, r: V(c) + V((math.sin(az * D2R) * math.cos(el * D2R) * s, -math.cos(az * D2R) * math.cos(el * D2R), math.sin(el * D2R))) * r
        ua, ue = np.array(up).T; ue = np.convolve(np.pad(ue, 2, 'edge'), np.ones(5) / 5, 'valid'); da, de = np.array(dn).T; de = np.convolve(np.pad(de, 2, 'edge'), np.ones(5) / 5, 'valid'); vs, fs = [], []; rr = random.Random(5 + s)
        def quad(a, b, c_, d): k = len(vs); vs.extend((a, b, c_, d)); fs.append((k, k + 1, k + 2, k + 3))
        A = np.linspace(ua[0], ua[-1], 17); rl = ER + .0016
        for a, b in zip(A[:-1], A[1:]): ea, eb = np.interp(a, ua, ue), np.interp(b, ua, ue); quad(pt(a, ea - .5, rl - .0008), pt(b, eb - .5, rl - .0008), pt(b, eb + 2.2, rl + .0012), pt(a, ea + 2.2, rl + .0012))                       # the dark line at their roots
        n = 30
        for i in range(n):
            t = (i + .5) / n; az = ua[0] + 6 + (ua[-1] - ua[0] - 6) * t; el = float(np.interp(az, ua, ue)); ln = (.0036 + .0036 * math.sin(math.pi * min(1, t * .95 + .05)) ** .8 + .0016 * t) * rr.uniform(.8, 1.15); tip = az + (4 + 18 * (t - .25)) + rr.uniform(-3, 3); w = 1.25
            p0, p1 = pt(az - w, el + .5, rl), pt(az + w, el + .5, rl); m0, m1 = pt(az * .5 + tip * .5 - w * .6, el - 3, rl + ln * .62), pt(az * .5 + tip * .5 + w * .6, el - 3, rl + ln * .62); e = pt(tip, el + 6, rl + ln); k = len(vs); vs.extend((p0, p1, m1, m0, e)); fs.extend(((k, k + 1, k + 2, k + 3), (k + 3, k + 2, k + 4)))
        lu = from_data('lash', vs, fs); rigid(lu, f'lid{L}0'); nmL = [f'lid{L}0', 'head']; set_weights(lu, nmL, np.tile((.68, .32), (len(vs), 1))); vs, fs = [], []
        for i in range(16):
            t = (i + .5) / 16; az = da[0] + 14 + (da[-1] - da[0] - 16) * t; el = float(np.interp(az, da, de)); ln = .0022 * rr.uniform(.7, 1.2); w = .8; r0 = ER + .0012; k = len(vs); vs.extend((pt(az - w, el - 2.5, r0), pt(az + w, el - 2.5, r0), pt(az + 8 * (t - .3), el - 9, r0 + ln))); fs.append((k, k + 1, k + 2))
        ld = from_data('lash', vs, fs); rigid(ld, 'head')
        for q in (lu, ld): solid2(q); paint(q, M['lash']); q['nocull'] = 1; parts.append(q)
        vs, fs = [], []; B = np.linspace(da[0], da[-1], 19)
        for a in B: e = float(np.interp(a, da, de)); vs += [pt(a, e + 3.2, ER + .00008), pt(a, e + .6, ER + .0007), pt(a, e - 2.5, ER + .0009)]
        fs = [(i * 3 + j, i * 3 + j + 1, i * 3 + j + 4, i * 3 + j + 3) for i in range(18) for j in range(2)]; o = from_data('tear', vs, fs)
        if (normals(o) * (co(o) - c)).sum() < 0: o.data.flip_normals()
        rigid(o, 'head'); paint(o, M['eye'], color=hexc('#C98F80')); parts.append(o); o = sphere('tear', .0030, pt(-64, -9, ER - .0006), 10, 7, (1, .8, .75)); rigid(o, 'head'); paint(o, M['eye'], color=hexc('#B8675C')); parts.append(o)
    # brows: painted hairs, and a few real blades that catch the light
    rb = random.Random(23); brows = []; fc = lambda x, z: np.array(front(HB, x, z)[0]); K = Cards(True)
    for s in (1, -1):
        X = [12.5, 20, 30, 41, 50, 57.5]; Z = [1589.2, 1591.6, 1594.6, 1597.4, 1594.8, 1589.4]; hw = [2.8, 3.5, 3.2, 2.5, 1.5, .5]; dz = .0011 * (s > 0)
        at = lambda t, a=0.: grow(np.array([[s * np.interp(t, np.linspace(0, 1, 6), X) / 1e3, -.13, np.interp(t, np.linspace(0, 1, 6), Z) / 1e3 + dz + a * np.interp(t, np.linspace(0, 1, 6), hw) / 1e3]]))[0]; hairs = []
        mid = np.array([(*fc(q[0], q[2]), np.interp(t, np.linspace(0, 1, 6), hw) / 1e3 * 1.25 * S, smoothstep(-.02, .12, t) * smoothstep(1.02, .8, t) * (1 - .85 * (s < 0) * math.exp(-((t - .70) / .022) ** 2))) for t in np.linspace(0, 1, 60) for q in (at(t),)])
        for i in range(330):
            t = rb.random() ** .92 * .97; a = rb.uniform(-1, .75); gap = s < 0 and abs(t + .03 * a - .70) < .030
            if gap: continue
            q = at(t, a); q2 = at(min(t + .05, 1), a); dr = np.array((q2[0] - q[0], q2[2] - q[2])); dr /= np.linalg.norm(dr); u = np.interp(t, [0, .10, .3, 1], [72, 46, 24, 6]) - 16 * a * (t > .15) + rb.uniform(-8, 8); ca, sa = math.cos(u * D2R), math.sin(u * D2R); d = np.array((dr[0] * ca - dr[1] * sa * s, dr[1] * ca + dr[0] * sa * s)); ln = rb.uniform(.0060, .0092) * np.interp(t, [0, .2, .8, 1], [.75, 1, .9, .6]); h = []
            for v in (0, .35, .7, 1): e = (u * v * .45) * D2R * s; dd = np.array((d[0] * math.cos(-e) - d[1] * math.sin(-e), d[1] * math.cos(-e) + d[0] * math.sin(-e))); h.append(fc(q[0] + dd[0] * ln * v, q[2] + dd[1] * ln * v))
            hairs.append(h)
            if i % 22 == 0: P = np.array([h[0], h[1], h[2], h[3]]); NN = np.array([tuple(front(HB, x[0], x[2])[1]) for x in P]); K.add('brow', P + NN * np.array([-.0001, .0007, .0011, .0008])[:, None], NN, .0006, thin=True, seed=rb.random())
        brows.append((hairs, mid))
    o = K.mesh('browhair'); paint_keep(o, M['hair']); nmB, WB = weights_like(lo, o) and weights_of(o); parts.append(o)
    PAINT['skin'] = skin_paint(cut, brows, EC); PAINT['eye'] = eye_paint(EC); PAINT['browhair'] = PAINT['hair'] = PAINT['cap'] = lambda p, c, r, px: strand_paint(c, *HAIR)
    solid = not sees('strand'); cp, hr = groom(cut, solid); rigid(cp, 'head'); a = co(cp); az, el = cut.polar(a); at = {i: ((az[i] / 360 * 46) % 1, min(1, .15 + .5 * (1 - (el[i] + 60) / 150)), .37, 1) for i in range(len(a))}; paint(cp, M['hair']); cp.data.color_attributes['Col'].data.foreach_set('color', np.array([at[i] for i in range(len(a))], float).ravel()); cp['nocull'] = 1; parts.append(cp)
    PAINT['cap'] = lambda p, c, r, px: cap_paint(cut, p); rigid(hr, 'head'); hr['tris'] = 99999; hr['noao'] = 1
    if solid: paint_keep(hr, M['hair']); hr['texel'] = .8
    else: ship(paint_keep(hr, M['strand']), out)
    parts.append(hr); return parts, HB, cut
def lap(u, n=.0008):
    """Says how much of an unwrap lies on top of itself: two places that share a texel get each other's paint."""
    k = np.random.default_rng(1); own = {}; bad = tot = 0
    for i, (a, b, c) in enumerate(u):
        A = abs(((b - a) * np.conj(c - a)).imag) / 2
        for r, s in k.random((max(1, int(A / n / n * 2)), 2)):
            if r + s > 1: r, s = 1 - r, 1 - s
            z = a + (b - a) * r + (c - a) * s; q = (int(z.real // n), int(z.imag // n)); j = own.setdefault(q, i); tot += 1; bad += j != i and not len({*u[j].round(7)} & {*u[i].round(7)})
    print('lying on itself: %.1f %%' % (100 * bad / max(1, tot)))
def flat_uv(o):
    """Unwraps the head in six pieces: face, lower lip with chin (or the two lips would be flattened over each other), two ears, throat, and nape with the back of the head, cut where nobody looks. Each starts as a wrap round a cylinder and is then evened out until every triangle is close to its real size."""
    me = o.data; P = co(o); B = base(P); t = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', t); t = t.reshape(-1, 3); c = B[t].mean(1); ax = np.abs(c[:, 0])
    ch = np.where((ax > .0762) & (c[:, 2] > 1.524) & (c[:, 2] < 1.588) & (c[:, 1] > -.056) & (c[:, 1] < 0), np.where(c[:, 0] > 0, 1, 2), np.where(c[:, 2] < 1.452 + .8 * np.maximum(0, c[:, 1] + .098), 3, 0)); far = (ch == 0) & (c[:, 1] > -.018) & (ax > .05); ch[far] = 3; ch[(ch == 3) & (c[:, 1] < -.030)] = 4; ch[(ch == 0) & (c[:, 2] < 1.5022) & (ax < .0285) & (c[:, 1] < -.09)] = 5
    Q = B[t]; a = np.arctan2(Q[..., 0], -(Q[..., 1] + .045)); m = np.arctan2(c[:, 0], -(c[:, 1] + .045))[:, None]; a = m + (a - m + np.pi) % (2 * np.pi) - np.pi; u = a * .080 + 1j * Q[..., 2]; e = (ch == 1) | (ch == 2); u[e] = (Q[..., 1] * np.where(c[:, 0] > 0, 1, -1)[:, None] + 1j * Q[..., 2])[e]
    a = np.arctan2(Q[..., 0], Q[..., 1] + .045); w = ch == 3; u[w] = (-a * .080 + 1j * Q[..., 2])[w]                        # the nape is unrolled from behind, in one piece
    key = np.stack([t.ravel(), np.repeat(ch, 3)], 1); ids = np.unique(key, axis=0, return_inverse=True)[1].reshape(-1, 3)
    X = np.zeros((len(t), 3), complex); e1, e2 = P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]]; l = np.maximum(np.linalg.norm(e1, axis=1), 1e-9); X[:, 1] = l; X[:, 2] = (e1 * e2).sum(1) / l + 1j * np.linalg.norm(np.cross(e1, e2), axis=1) / l
    F = bake._Flat(X, ids); z = np.zeros(F.n, complex); z[F.C.ravel()] = u.ravel() * S; z = F.run(z, 250); hi, lo = F.stretch(z); u = z[F.C]
    for k in range(6): w = ch == k; u[w] = u[w] - u[w].real.mean() + k
    print('face unwrap: stretch %.2f typical, %.2f for 95 %%, folded over %d of %d' % (np.median(hi), np.percentile(np.maximum(hi, 1 / np.maximum(np.abs(lo), .01)), 95), (lo < 0).sum(), len(t))); lap(u); a = np.empty(u.size * 2); a[::2], a[1::2] = u.real.ravel(), u.imag.ravel(); [me.uv_layers.remove(q) for q in list(me.uv_layers)]; y = me.uv_layers.new(name='UV'); y.data.foreach_set('uv', a)
def cap_paint(cut, p):
    """The under layer: dark, with streaks along the combed direction."""
    fl = cut.flow(p); d = p - cut.C; al = (d * fl).sum(1)[:, None]; k = vnoise((d - fl * al) * 1500 + fl * al * 120, 51) * .6 + vnoise((d - fl * al) * 600 + fl * al * 50, 53) * .4; return np.array(HAIR[0]) * (.5 + 1.5 * k)[:, None] + np.array(HAIR[1]) * (.25 * k)[:, None], .78 - .1 * k, k * 2.5e-4
def paint_keep(o, mat): o.data.materials.clear(); o.data.materials.append(mat); return o
def solid2(o):
    """Shows an open sheet from both sides: the game draws front faces only."""
    b = bmesh.new(); b.from_mesh(o.data); g = bmesh.ops.duplicate(b, geom=b.faces[:] + b.edges[:] + b.verts[:])['geom']; f = [x for x in g if isinstance(x, bmesh.types.BMFace)]; bmesh.ops.reverse_faces(b, faces=f); b.to_mesh(o.data); b.free(); o.data.update(); return o

def glasses(HB, M, EC):
    """Dark acetate front with a bevel, nose pads, hinges and slim metal arms that hook behind the ears."""
    out = []; w, hh, cx, cz = .0272, .0196, .0388, EC[2] - .0015; sq = lambda v, e: math.copysign(abs(v) ** e, v)
    def rim(s, a, k=1., dy=0.): x = s * (cx + sq(math.cos(a), .62) * w * k); z = cz + sq(math.sin(a), .70) * hh * k * (1 - .06 * (math.sin(a) < 0) * abs(math.cos(a))) + .0022 * math.cos(a) * (math.sin(a) > 0); return x, z, 2.6 * x * x
    An = np.linspace(0, 2 * math.pi, 33)[:-1]; gy = min(front(HB, x, z, 0)[0].y - b for s in (1, -1) for a in An for x, z, b in (rim(s, a, 1.05),)) - .0012
    for s in (1, -1):
        prof = [(-1, -1), (-.55, -1.25), (.55, -1.25), (1, -1), (1, 1), (-1, 1)]; vs = []                # across the rim, through the rim (forward is -y)
        for a in An:
            x, z, b = rim(s, a); x2, z2, _ = rim(s, a, .9); t = V((x - x2, 0, z - z2)).normalized(); th = .0013 + .0005 * (math.sin(a) > .3)
            for u, v in prof: vs.append(V((x, gy + b, z)) + t * u * th + V((0, v * .0019, 0)))
        n = len(prof); m = len(An); o = face_out(from_data('rim', vs, [(i * n + j, i * n + (j + 1) % n, ((i + 1) % m) * n + (j + 1) % n, ((i + 1) % m) * n + j) for i in range(m) for j in range(n)])); rigid(o, 'head'); paint(o, M['frame']); out.append(o)
        if M.get('lens'): vs = [V((s * cx, gy + 2.6 * cx * cx - .0012, cz))] + [V((x, gy + b - .0004, z)) for a in An for x, z, b in (rim(s, a, .97),)]; o = from_data('lens', vs, [(0, i + 1, (i + 1) % m + 1) for i in range(m)]); (normals(o)[:, 1].mean() > 0) and o.data.flip_normals(); rigid(o, 'head'); paint(o, M['lens']); out.append(o)
        # hinge block, arm along the temple, hook behind the ear
        e = V((s * (cx + w + .0010), gy + 2.6 * (cx + w) ** 2 + .0012, cz + .0105)); side = lambda y, z, l: (lambda h: h[0] + h[1] * l)(HB.ray_cast(V((s * .4, y, z)), V((-s, 0, 0)), .5)); o = box('hinge', (.0060, .0052, .0072), e, bev=.0012); rigid(o, 'head'); paint(o, M['frame']); out.append(o)
        za = cz + .0115; pts = [e + V((s * .0016, .002, .0005)), e + V((s * .0060, .012, .0008))]; y0 = pts[-1].y; xs = pts[-1].x
        for y in (-.090, -.068, -.050, -.034): h = side(y, za + .001, .0030); xs = h.x; pts.append(V((h.x, y, za + .0006)))
        pts += [V((xs + s * .0005, -.020, za - .006)), V((xs - s * .001, -.010, za - .022))]; o = tube('arm', spline(pts, 15), .0016, 6, flat=(.75, 1.25)); rigid(o, 'head'); paint(o, M['metal']); out.append(o)
        q = V((s * .0098, gy + .0075, cz - .0035)); q = front(HB, s * .0105, cz - .004, .0012)[0]; o = sphere('pad', .0036, q, 7, 5, (.45, .6, 1.25)); rigid(o, 'head'); paint(o, M['frame'], color=(2, 2, 2)); out.append(o); o = tube('padarm', spline([q, q + V((s * .002, -.0035, .002)), V((s * .0135, gy + .0008, cz + .002))], 6), .0007, 5); rigid(o, 'head'); paint(o, M['metal']); out.append(o)
    xi = cx - w; o = tube('bridge', spline([V((xi + .0006, gy + .0006, cz + .0062)), V((xi * .5, gy - .0006, cz + .0092)), V((0, gy - .0012, cz + .0100)), V((-xi * .5, gy - .0006, cz + .0092)), V((-xi - .0006, gy + .0006, cz + .0062))], 9), .0019, 7, flat=(1, 1.05)); rigid(o, 'head'); paint(o, M['frame']); out.append(o); return out

BASE0 = None
def build(out, prev=None):
    global BASE0
    reset(); J = dict(J_MALE); body = load_body('male'); BASE0 = co(body); brawn(body, .007, .005, .004, .004, .002); z = BASE0[:, 2]; k = smoothstep(1.40, 1.43, z)[:, None]; set_co(body, co(body) * (1 - k) + BASE0 * k); F = finger_joints(body, J)
    set_co(body, warp(co(body))); J['head'] = (0, .005, 1.505); J['top'] = (0, -.02, 1.75); EC = EYE; C = grow(np.array([(0, -.045, 1.60)]))[0]; hd = lambda p: V(grow(np.array([p], float))[0])
    M = {'navy': material('main_gi', hexc('#1B2747'), .74), 'lining': material('lining_satin', hexc('#101626'), .5), 'knit': material('accent_knit', hexc('#17996B'), .85), 'shirt': material('shirt_linen', hexc('#F4F5F7'), .8), 'pant': material('dark_gi', hexc('#3A3F4B'), .8), 'belt': material('hide_leather', hexc('#2A1A14'), .4), 'metal': material('buckle_metal', hexc('#D9DEE6'), .22, 1),
         'skin': material('face_flesh', hexc('#CF9A78'), .47), 'hair': material('face_hair', (1, 1, 1), .46), 'lash': material('face_lash_hair', hexc('#15100E'), .5), 'strand': material('face_strand', hexc('#2B1B15'), .42), 'eye': material('face_glass', (1, 1, 1), .07), 'glow': material('glow', hexc('#5CFFC0'), 1, 0, hexc('#5CFFC0')), 'frame': material('dark_enamel', hexc('#0D0E12'), .2), 'tape': material('wrap_linen', hexc('#EDEFF2'), .9), 'shoe': material('shoe_leather', hexc('#F3F5F7'), .42), 'rub': material('rub_rubber', hexc('#FFFFFF'), .55), 'trim': material('trim_leather', hexc('#16A974'), .45), 'card': material('card_paper', hexc('#F7FAFA'), .5), 'strap': material('strap_satin', hexc('#16A974'), .5)}
    bd = dict(name='badge', parent='chest', pts=[(.0, -.175, 1.20), (.0, -.185, 1.12), (.0, -.19, 1.02)])
    rig = build_rig(J, fingers=F, chains=[bd] + eye_bones({f'{n}{s}': (x * p.x, p.y, p.z + dz) for n, dz in (('lid', 0), ('brow', .036)) for s, x in (('L', 1), ('R', -1)) for p in (V(EC),)})); auto_weights(body, rig, lambda b: not b.startswith(('badge', 'lid', 'brow')))
    bake.SURFACES['face_flesh'] = dict(noise=[(60, .02, .04, .06), (7, 0, .05, .06)], dip=.10); bake.SURFACES['face_hair'] = bake.SURFACES['face_glass'] = bake.SURFACES['face_lash_hair'] = dict(noise=[], dip=0); bake.POST = post
    if sees('eye'): M['ball'] = material('face_eye', (1, 1, 1), .07); bake.RAW = tuple({*bake.RAW, 'eye'})
    if sees('lens'): M['lens'] = material('lens_lens', (.82, .93, .90), .03); bake.RAW = tuple({*bake.RAW, 'lens'})
    # ---- head: hairline as (azimuth, elevation) from the centre of the skull
    LINE = [(0, 34), (20, 35), (36, 31), (48, 24), (58, 12), (66, -6), (73, -24), (79, -27), (85, -9), (91, 0), (104, 1), (113, -5), (121, -22), (130, -41), (150, -52), (180, -53)]; part = .030
    parts, bh, cut = head_parts(body, M, C, EC, LINE, part, out); parts += glasses(bh, M, EC)
    def side(y, z, s=1, l=.0009): h = bh.ray_cast(V((s * .4, y, z)), V((-s, 0, 0)), .5); return h[0] + h[1] * l
    # ---- the giveaway: a lit seam from the temple to the jaw and a port behind it
    for s in (1, -1):
        for ln in ([(-.078, 1.566), (-.069, 1.551), (-.067, 1.524), (-.083, 1.497)], [(-.069, 1.551), (-.088, 1.540)]):
            o = tube('seam', spline([side(y, z, s, .0002) for y, z in ln], 13), .0007, 4); rigid(o, 'head'); paint(o, M['glow'], color=(.5, .5, .5)); parts.append(o)
        o = sphere('node', .0021, side(-.083, 1.497, s, .0002), 8, 5); rigid(o, 'head'); paint(o, M['glow'], color=(.5, .5, .5)); parts.append(o)
    if os.environ.get('ONLY') == 'head':                                # quick look at the head alone: ONLY=head
        budget(parts, 42000); preview(prev, ((0, 1.585, .86, None), (-38, 1.585, .86, None), (38, 1.585, .86, None), (90, 1.585, .86, None), (180, 1.585, .9, None)), res=(620, 800), samples=10) if prev else None; return finish(parts, rig, out)
    # ---- shirt collar, knit, blazer
    def collar(u, v): a = (u - .5) * 2 * (math.pi - .17); fr = float(smoothstep(1.7, math.pi - .2, abs(a))); r = .076 + .018 * v; dz = .046 - v * (.040 + .030 * fr ** 2); sx = math.sin(a); return V((sx * r * (1 + .10 * v * fr) + math.copysign(.014, sx) * v * fr, .028 + math.cos(a) * r * 1.05 - .012 * v * fr, 1.412 + dz - .030 * fr))
    k = sheet('collar', 76, 12, collar); push_out(k, body, .006); smooth_mod(k, .4, 3); solidify(k, .0035, 1); copy_weights(body, k, 4); paint(k, M['shirt']); parts.append(k)
    knit = shell(body, lambda c, n, f: .90 < c.z < (1.395 - .030 * max(0, 1 - (c.x / .08) ** 2) if c.y < .02 else 1.41) and abs(c.x) < .19, lambda c: .010, 'knit', 1); displace(knit, lambda p, n: .0012 * math.sin(math.atan2(p.x, -p.y) * 130)); push_out(knit, body, .006); copy_weights(body, knit); paint(knit, M['knit'], lambda p, n: [.9 + .14 * (math.sin(math.atan2(p.x, -p.y) * 130) > 0)] * 3); bk = bvh_of(knit); parts.append(knit)
    rb = [front(bk, x, 1.392 - .034 * (1 - (x / .075) ** 2), .003)[0] for x in np.linspace(-.075, .075, 21)]; o = tube('neckrib', rb, .0085, 10, flat=(1, .6)); copy_weights(body, o); paint(o, M['knit'], color=(.8, .8, .8)); parts.append(o)
    op = lambda z: float(np.interp(z, [.84, .95, 1.06, 1.16, 1.28, 1.40], [.085, .062, .050, .060, .074, .070]))
    jk = shell(body, lambda c, n, f: (.862 < c.z < 1.432 and abs(c.x) < .262) or (abs(c.x) >= .2 and c.z > .885), lambda c: .0165 + .010 * float(smoothstep(1.02, .88, c.z)) * (abs(c.x) < .24) - .005 * float(smoothstep(1.38, 1.43, c.z)), 'jacket', 2)
    simulate(jk, body, frames=30, pin=lambda c: 1. if c.z > 1.385 or (c.z < .905 and abs(c.x) < .25) or (abs(c.x) < .2 and c.y < 0) or (abs(c.x) > .3 and c.z < .935) else 0, grow=.035, gravity=.6, stiff=20, bend=2.5); push_out(jk, body, .0125); bj = bvh_of(jk); copy_weights(body, jk)
    def flare(p): f = float(smoothstep(1.0, .86, p.z)) * (abs(p.x) < .24); return V((p.x * (1 + .07 * f), (p.y + .02) * (1 + .13 * f) - .02, p.z - (.065 * float(smoothstep(1.02, .865, p.z)) if abs(p.x) < .24 else 0)))
    delete_faces(jk, lambda c, n, f: not (c.y < -.01 and abs(c.x) < op(c.z) and n.y < .4)); xform(jk, flare); solidify(jk, .006, 1); paint(jk, M['navy'], lambda p, n: [1 + .10 * fbm(p, 12)] * 3); parts.append(jk)
    for s in (1, -1):
        L = 'LR'[s < 0]; lp = [(op(z) - .006, z) for z in np.linspace(1.395, 1.03, 16)] + [(op(1.03) + .004, 1.03)] + [(op(z) + w, z) for z, w in ((1.10, .026), (1.18, .048), (1.265, .066), (1.322, .074), (1.336, .046), (1.350, .060), (1.385, .044), (1.402, .012))]
        o = decal('lapel', bj, [(s * x, z) for x, z in lp], .0105, 7); solidify(o, .0035, 1); weights_like(jk, o); paint(o, M['navy'], color=(1.35, 1.35, 1.4)); parts.append(o)
        ed = spline([front(bj, s * (op(z) + .002), z, .007)[0] for z in np.linspace(1.03, .88, 9)], 20); o = tube('edge', [flare(p) for p in ed], .0032, 8); weights_like(jk, o); paint(o, M['navy'], color=(1.3, 1.3, 1.35)); parts.append(o)
        # shirt cuff, tape, watch
        a, b = V(J['elbow']), V(J['wrist']); a.x *= s; b.x *= s; d = (b - a).normalized(); rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        o = tube('cuff', [a.lerp(b, t) for t in (.83, .87, .95, .965)], [.040, .0415, .0395, .0365], 30); delete_faces(o, lambda c, n, f: abs(n.dot(d)) < .9); solidify(o, .004, 1); rigid(o, 'farm.' + L); paint(o, M['shirt']); parts.append(o)
        for i in range(3):
            q = V(J['elbow']).lerp(V(J['wrist']), .80) + V((.030, .018 - .0 * i, 0)); q.x *= s; q += d * (-.020 * i); o = sphere('button', .0062, q, 14, 8, (1, 1, .8)); rigid(o, 'farm.' + L); paint(o, M['metal']); parts.append(o)
    # bare fingers, taped knuckles and palm
    hm = hand_mesh(body, J, off=.0004); ax = (V(J['hand']) - V(J['wrist'])).normalized(); along = lambda c: (V((abs(c.x), c.y, c.z)) - V(J['wrist'])).dot(ax); paint(hm, M['skin'], lambda p, n: [1 - .10 * float(smoothstep(.10, .15, along(p)))] * 3); parts.append(hm)
    tp = dup(body, 'tape'); delete_faces(tp, lambda c, n, f: abs(c.x) > .28 and c.z < .95 and -.03 < along(c) < .112 and (V((abs(c.x), c.y, c.z)) - V(F[0][0])).length > .040); subsurf(tp, 1); displace(tp, lambda p, n: .0036 + .0014 * (math.sin(along(p) * 2 * math.pi / .017 + 3 * p.x) > 0)); solidify(tp, .002, 1); paint(tp, M['tape'], lambda p, n: [.93 + .1 * (math.sin(along(p) * 2 * math.pi / .017 + 3 * p.x) > 0)] * 3); parts.append(tp)
    # ---- trousers with a pressed crease, belt, trainers
    pn = shell(body, lambda c, n, f: .075 < c.z < .985 and abs(c.x) < .26, lambda c: .009 + .010 * float(smoothstep(.9, .6, c.z)) * float(smoothstep(.06, .3, c.z)) + .010 * float(smoothstep(.25, .1, c.z)), 'pants', 2)
    simulate(pn, body, frames=26, pin=lambda c: 1. if c.z > .945 or c.z < .12 else 0, grow=.05, gravity=.7, stiff=18, bend=1.5); push_out(pn, body, .005); copy_weights(body, pn); split_legs(pn); displace(pn, lambda p, n: .004 * math.exp(-((abs(p.x) - np.interp(p.z, [.1, .47, .9], [.18, .145, .10])) / .010) ** 2) * (n.y < -.2) * float(smoothstep(.88, .8, p.z))); paint(pn, M['pant'], lambda p, n: [1 + .08 * fbm(p, 20)] * 3); solidify(pn, .004, 1); parts.append(pn)
    sa = sash('belt', body, .962, .036, .016, t=.002, folds=1, cy=-.02); copy_weights(body, sa); paint(sa, M['belt']); parts.append(sa); q = front(bvh_of(sa), 0, .962, .003)[0]; o = box('buckle', (.046, .008, .034), q, bev=.003); rigid(o, 'hips'); paint(o, M['metal']); parts.append(o)
    parts += both(lambda j, s: sneaker(j, dict(upper=M['shoe'], sole=M['rub'], trim=M['trim'], lace=M['rub']), hi=.105, big=1.10), J)
    # ---- lanyard and pass
    for s in (1, -1):
        P = [V((s * .060, .035, 1.435)), V((s * .072, -.045, 1.405))] + [front(bk, s * x, z, .007)[0] for x, z in ((.060, 1.35), (.038, 1.28), (.012, 1.212))]; o = tube('lan', spline(P, 30), .0085, 8, flat=(1, .22)); copy_weights(body, o); paint(o, M['strap']); parts.append(o)
    P = [V(p) for p in bd['pts']]; y0 = front(bk, 0, 1.205, .010)[0].y; off = V((0, y0 - P[0].y, 0)); o = tube('clip', [P[0] + off, P[0] + off + V((0, 0, -.030))], .0042, 10); rigid(o, 'badge0'); paint(o, M['metal']); parts.append(o)
    c = P[0] + off + V((0, -.002, -.098)); o = box('card', (.084, .0055, .116), c, bev=.0035); rigid(o, 'badge0'); paint(o, M['card']); parts.append(o); fy = c.y - .0034
    def dec(nm, dims, x, z, m, col=(1, 1, 1)): o = box(nm, (dims[0], .0016, dims[1]), (c.x + x, fy, c.z + z), bev=.0006, seg=1); rigid(o, 'badge0'); paint(o, M[m], color=col); parts.append(o)
    dec('bar', (.084, .022), 0, .044, 'strap'); dec('photo', (.034, .040), -.018, .006, 'navy', (1.4, 1.4, 1.4)); [dec('tx', (w, .005), .016 + w / 2 - .012, z, 'pant') for w, z in ((.030, .018), (.022, .006), (.026, -.006))]; [dec('code', (.0022 + .0016 * (i % 3), .018), -.030 + .0068 * i, -.038, 'frame') for i in range(10)]
    o = sphere('ph', .0085, (c.x - .018, fy - .001, c.z + .012), 16, 10, (1, .3, 1)); rigid(o, 'badge0'); paint(o, M['knit'], color=(2, 2, 2)); parts.append(o)
    budget(parts, 42000); bake_ao(parts, 40, .28, skip=('glow',))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-22, 1.56, 1.1, None), (155, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
