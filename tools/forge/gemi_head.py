"""Gemi's head: young sharp face, glowing ice-blue eyes, spiky black hair with blue and violet tips, black undersuit collar inside a raised blue collar."""
from gemini import *
N0, GROW = np.array((0, .02, 1.425)), 1.075                                    # the finished head is a little larger than the sculpt's, round the neck
EYE = np.array((.0337, -.1222, 1.5725)); ER = .0128                            # eyeball of the sculpt: centre and radius, before growing
def grow(P): P = np.asarray(P, float).reshape(-1, 3); w = smoothstep(1.415, 1.50, P[:, 2])[:, None]; return N0 + (P - N0) * (1 + (GROW - 1) * w)
def chains(J): E = grow([EYE])[0]; return eye_bones({f'{n}{s}': (k * E[0], E[1], E[2] + dz) for n, dz in (('lid', 0), ('brow', .034)) for s, k in (('L', 1), ('R', -1))})   # bones lidL0 lidR0 browL0 browR0
FACE = [((66, -60, 1492), (14, 28, 14), (-3.5, 0, 1)), ((40, -110, 1478), (18, 24, 12), (-4, 1, 1)), ((0, -142, 1462), (13, 16, 10), (0, -2, -3)), ((50, -95, 1516), (17, 25, 14), (-3, 2, 0)), ((28, -140, 1593), (18, 14, 7), (0, -1.5, -1.5)), ((0, -164, 1541), (9, 10, 9), (0, -1, 1.5)), ((15, -148, 1535), (7, 10, 7), (-2.4, 0, .8)), ((31, -142, 1502), (6, 8, 5), (-1.5, 0, -.6)), ((0, -153, 1496), (13, 8, 4.5), (0, -1.4, -.6))]   # soft pushes in mm: centre, reach, push
def face(P):
    P = np.asarray(P, float).reshape(-1, 3); s = np.where(P[:, 0] > 0, 1., -1.); q = P.copy(); q[:, 0] = abs(q[:, 0]); m = q.copy()
    for c, k, p in FACE: m += np.exp(-(((q - np.array(c) / 1e3) / (np.array(k) / 1e3)) ** 2).sum(1))[:, None] * np.array(p) / 1e3
    m[:, 0] = (q[:, 0] + (m[:, 0] - q[:, 0]) * np.minimum(1, q[:, 0] / .006)) * s; return grow(m)
def parts(x):
    M = x.M; P = []; add = P.append; c, n = x.NECK
    hi = load_body('male', 2); delete_faces(hi, lambda q, m, f: (q - c).dot(n) > -.012 and abs(q.x) < .11); set_co(hi, face(co(hi))); hi.name = 'face'; fb = bvh_of(hi); E = grow([EYE])[0]
    def skin(p, nn):
        b = N0 + (np.array(p) - N0) / GROW; X, z = abs(b[0]), b[2]; k = C['skin']; lip = math.exp(-((z - 1.5015) / .0075) ** 2 - (X / .022) ** 4) * (b[1] < -.135); k = mixc(k, 'lip', .8 * lip); k = mixc(k, 'lid', .75 * math.exp(-((z - 1.579 - .10 * (X - .034)) / .0035) ** 2 - ((X - .035) / .016) ** 4) * (b[1] < -.11)); return mixc(k, (.25, .09, .06), .25 * math.exp(-((X - .046) / .02) ** 2 - ((z - 1.545) / .018) ** 2))
    copy_weights(x.body, hi, 1); W = weights_of(hi); paint(hi, M['skin'], skin); hi['tris'] = 3600; hi['texel'] = 3; hi['tight'] = hi['nocull'] = 1; add(hi)
    for s in (1, -1):
        L = 'LR'[s < 0]; ec = V((E[0] * s, E[1], E[2])); r = ER * GROW * 1.02; o = sphere('eye', r, ec, 28, 20)
        def iris(p, nn, ec=ec): a = math.hypot(p.x - ec.x - .0008, p.z - ec.z + .0005) / r; return (.02, .03, .05) if a < .15 else mixc((.95, 1., 1.), 'irishot', (a - .15) / .12) if a < .27 else mixc('irishot', 'iris', (a - .27) / .18) if a < .45 else (.03, .08, .16) if a < .52 else (.62, .66, .72)
        paint(o, M['eye'], iris); o['tris'] = 260; o['texel'] = 3; o['nocull'] = 1; add(rigid(o, 'head'))
        o = plate(Flat(ec + V((0, -r * 1.01, -.0004)), (1, 0, 0), (0, 0, 1), lambda u, v: -(r - math.sqrt(max(0, r * r - u * u - v * v)))), [(math.cos(t) * .0052, math.sin(t) * .0052) for t in np.linspace(0, 2 * math.pi, 15)[:-1]], M['glow'], 'head', lambda p, nn, ec=ec: tuple(q * .30 for q in mixc('irishot', 'iris', min(1, math.hypot(p.x - ec.x, p.z - ec.z) / .005))), .0004, 0, .0002, .002, edge=0, name='irisglow', tris=60); add(o)
        bl = [(.012, 1.5835), (.026, 1.5885), (.042, 1.5945), (.058, 1.5925)]; Q = [np.array(N0 + (np.array((X * s, -.16, z)) - N0) * GROW) for X, z in bl]; q = [front(fb, a[0], a[2], .0010)[0] for a in (np.array(t) for t in spline([V(a) for a in Q], 14))]; o = tube('brow', q, list(np.interp(np.linspace(0, 1, 14), [0, .15, .6, 1], [.0032, .0046, .0040, .0008])), 8, flat=(1, .45)); paint(o, M['hair'], color=C['hair']); set_weights(o, [f'brow{L}0', 'head'], np.tile((.36, .64), (len(o.data.vertices), 1))); o['tris'] = 120; add(o)
    # ---- hair: a cap and about seventy locks. Each lock: root on the skull as (azimuth, elevation) in degrees (0 front, 90 his left), direction it leaves in, length, thickness, how much it hooks
    H = V(grow([(0, -.045, 1.60)])[0]); cap = dup(hi, 'cap'); delete_faces(cap, lambda q, m, f: hairline(q, H) > 0); copy_weights(x.body, cap, 1); displace(cap, lambda p, nn: .008); solidify(cap, .004, -1); rigid(cap, 'head'); paint(cap, M['hair'], color=C['hair']); cap['tris'] = 700; add(cap)
    def lock(az, el, out, L, w, hook=.3, flat=.42, blue=.5):
        a, e = az * D2R, el * D2R; d = V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); h = fb.ray_cast(H + d * .3, -d, .3); p0 = (h[0] if h[0] is not None else H + d * .1) + d * .006; ox, oy, oz = out; o_ = V((ox, oy, oz)).normalized(); pts = [p0 - d * .006]
        for i in range(1, 6): t = i / 5; q = p0 + (o_ * t + d * (.35 * math.sin(min(1, t * 1.4) * math.pi / 2) * (1 - .5 * t)) + V((ox, oy, 0)) * 0 + d * hook * t ** 3) * L; r_ = (q - H); m = fb.ray_cast(H + r_.normalized() * .3, -r_.normalized(), .3); R = (m[0] - H).length + .010 if m[0] is not None else 0; pts.append(H + r_.normalized() * max(r_.length, R) if r_.z > -.13 else q)
        sp = spline(pts, 14); o = tube('lock', sp, [w * v for v in np.interp(np.linspace(0, 1, 14), [0, .15, .45, .8, 1], [.6, 1, .92, .45, .03])], 8, flat=(1, flat), up=tuple(d)); P_ = co(o); T = np.repeat(np.linspace(0, 1, 14), 8); k = np.ones((len(P_), 4)); tip = 'hairblue' if (math.sin(az * 2.7 + el) > -blue + .2) else 'hairviolet'
        for i, t in enumerate(T[:len(P_)]): k[i, :3] = mixc('hair', mixc(tip, 'hairviolet', .5 * float(smoothstep(.8, 1, t))), float(smoothstep(.55, .95, t)) * .95)
        paint(o, M['hair']); o.data.color_attributes['Col'].data.foreach_set('color', k.ravel()); o['tris'] = 110; o['nocull'] = 1; add(rigid(o, 'head'))
    R = random.Random(11); J_ = lambda v: R.uniform(-v, v)
    for az, L, ox in ((-62, .100, -.30), (-48, .115, -.22), (-34, .120, -.14), (-20, .125, -.02), (-8, .135, .16), (4, .120, .22), (16, .100, .34), (28, .095, .5), (42, .100, .6), (56, .095, .6)): lock(25 + az * .35, 58, (ox + .5 * math.sin(az * D2R), -.75, -.9), L, .021, -.10)         # fringe, falling from the parting
    for s in (1, -1):
        for i in range(5):
            for j in range(3): az = (68 + 17 * i) * s; el = 48 - 26 * j; lock(az + J_(5), el + J_(4), (math.sin(az * D2R) * .9, -math.cos(az * D2R) * .5 + .25, -.75 + .12 * i), .085 + .02 * (j == 1) + J_(.01), .021, .42)
    for az in range(-170, 180, 28):
        for el in (-14, -36): lock(az, el, (math.sin(az * D2R) * .55, .35, -.95), .075, .019, .25) if abs(az) > 105 else None
    for i in range(16): az = -180 + i * 22.5; lock(az + J_(8), 66 + J_(8), (math.sin(az * D2R) * 1.1 - .1, -.55 * math.cos(az * D2R) + .15, .12), .095 + J_(.012), .024, .22)
    for az, el, out, L in ((20, 86, (-.3, .1, 1.0), .085), (40, 78, (.6, .1, .7), .075), (-60, 70, (-.9, -.1, .7), .085), (-90, 52, (-1, 0, .35), .085), (90, 50, (1, 0, .30), .080)): lock(az, el, out, L, .016, -.35)             # cowlicks
    # ---- collars
    nb = Round(x.bvh, (0, .035, 1.36), (0, .012, 1.475), front0=True, lo=0, hi=0, reach=.11, rmin=.03, soft=(3, 2)); top = lambda w: .098 - .040 * max(0, 1 - abs(((w + 180) % 360) - 180) / 24)
    o = ring_sheet('neck', 64, 9, lambda a, t: nb.at(a / D2R, .020 + (top(a / D2R) - .020) * t, .005 + .0012 * (round(a / D2R / 11.25) % 2))[0]); face_out(o)
    solidify(o, .003, -1); copy_weights(x.body, o); paint(o, M['under'], color=C['under']); o['tris'] = 520; add(o); add(rod(nb, [(-7, .022), (-7, .060)], M['steel'], 'neck', .0014, 'silver', .008, 5, name='seam')); add(rod(nb, [(7, .022), (7, .060)], M['steel'], 'neck', .0014, 'silver', .008, 5, name='seam'))
    def col(a, t): w = a * D2R; r = .088 + .020 * t + .012 * float(smoothstep(110, 180, abs(a))); f = float(smoothstep(140, 50, abs(a))); return V((math.sin(w) * r * 1.08, .022 - math.cos(w) * r * .98, 1.385 + .002 * f + t * (.075 - .020 * f)))
    A = 142; o = sheet('collar', 44, 8, lambda u, t: col(180 + (u - .5) * 2 * A if 1 else 0, t) if 0 else col((u - .5) * 2 * A + 180, t)); solidify(o, .006, 0); rigid(o, 'chest'); paint(o, M['paint'], nebula('blue', 'violet', .7, 14)); o['tris'] = 420; add(o)
    o = tube('collarrim', [col((u - .5) * 2 * A + 180, 1.0) for u in np.linspace(0, 1, 34)], .0036, 6); paint(o, M['steel'], color=C['silver']); o['tris'] = 260; add(rigid(o, 'chest'))
    for e in (-1, 1): o = tube('collarrim', [col(180 + e * A, t) for t in np.linspace(-.1, 1, 8)], .0036, 6); paint(o, M['steel'], color=C['silver']); o['tris'] = 70; add(rigid(o, 'chest'))
    return P
def hairline(q, H):
    """Over 0 where the scalp carries hair."""
    d = q - H; az = abs(math.degrees(math.atan2(d.x, -d.y))); el = math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))); return el - float(np.interp(az, [0, 30, 50, 62, 75, 100, 125, 180], [34, 33, 22, 6, 4, 4, -30, -48]))
