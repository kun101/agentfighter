"""Grokium: capoeirista with a black glass globe for a head and a ring in permanent orbit. Black techwear, bone-white panels, a twisted lime cord at the waist."""
from core import *
import core
# ---------------------------------------------------------------- small makers for turned and woven pieces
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
def planet(x, y, w=.075):
    """Our own mark: a planet with a tilted ring passing in front and one moon. x, y in metres from its middle, w its width. Returns (ink, moon), each 0..1."""
    x, y = np.asarray(x) * 2 / w, np.asarray(y) * 2 / w; e = .045; cut = lambda d: np.clip(.5 - d / e, 0, 1); t = .42; u, v = x * math.cos(t) + y * math.sin(t), y * math.cos(t) - x * math.sin(t); a, b = .97, .22
    q = np.sqrt((u / a) ** 2 + (v / b) ** 2); d = (q - 1) * q / np.maximum(np.sqrt((u / a ** 2) ** 2 + (v / b ** 2) ** 2), 1e-3); thick = .060 - .035 * np.clip(v / b, -1, 1); disc = np.hypot(x, y) - .62
    near = np.where(v < .04, 1., 0.); ring = cut(np.abs(d) - thick); body = cut(disc) * (1 - near * cut(np.abs(d) - thick - .06)); far = ring * (1 - near) * cut(-(disc - .07)); return np.maximum(np.maximum(body, ring * near), far), cut(np.hypot(x + .66, y - .76) - .125)

# ---------------------------------------------------------------- the globe, its bezel and collar, the orbit
RT = (Matrix.Rotation(-.25, 4, 'Y') @ Matrix.Rotation(.45, 4, 'X')).to_3x3(); ORB = .285     # the near half of the ring runs under the eyes like a chin line
def helmet(M, C, R):
    parts = []; add = lambda o, b, m, c=(1, 1, 1): (rigid(o, b), paint(o, M[m], color=c), parts.append(o), o)[3]
    add(sphere('head', R, C, 48, 26), 'head', 'head')                       # the eyes are drawn inside the glass by the game (materials.js, head_glass)
    # bezel: brushed steel band between two rubber seals, 8 recessed screws
    back = .035; B = Matrix.Translation(C + V((0, back, 0))) @ Matrix.Rotation(math.pi / 2, 4, 'X'); at = lambda h, e: (math.sqrt(R * R - (back - h) ** 2) + e, h); line_ = lambda p: [at(h * 1.25, e * 1.2) for h, e in p]
    o = add(turned('bezel', line_([(-.0112, -.002), (-.0104, .0022), (-.0070, .0050), (.0070, .0050), (.0104, .0022), (.0112, -.002)]), 60, B), 'head', 'rim'); o['texel'] = 1.6
    h = turned('bezel_hi', line_([(-.0068, -.001), (-.0068, .0034), (-.0064, .0042), (-.0052, .0050), (-.0046, .0050), (-.0043, .0044), (-.0039, .0044), (-.0036, .0050), (.0036, .0050), (.0039, .0044), (.0043, .0044), (.0046, .0050), (.0052, .0050), (.0064, .0042), (.0068, .0034), (.0068, -.001)]), 360, B)
    paint(h, M['rim']); P = co(h); a = np.arctan2(P[:, 2] - C.z, P[:, 0]); tint(h, (.94 + .10 * nz(np.c_[a * 3, a * 0, a * 0], 1, 3)) * np.where(np.abs(np.abs(P[:, 1] - C.y - back) - .0051) < .0005, .3, 1)); h.hide_render = True; h.hide_set(True); o['hi'] = h.name
    for k in (-1, 1): extra(o, paint(turned('seal', line_([(k * x, e) for x, e in ((.0070, -.002), (.0070, .0016), (.0078, .0025), (.0094, .0025), (.0104, .0014), (.0108, -.002))]), 240, B), M['seal']))
    for i in range(8):
        q = (i + .5) * math.pi / 4; m = B @ Matrix.Rotation(q, 4, 'Z') @ Matrix.Translation(V((at(0, .0060)[0], 0, 0))) @ Matrix.Rotation(math.pi / 2, 4, 'Y')
        extra(o, paint(turned('well', [(.0036, .0002), (.0033, .0004), (.0030, .0001), (.0001, .0001)], 24, m), M['seal']), tint(paint(turned('screw', [(.0026, .0002), (.0025, .0008), (.0021, .0011), (.0012, .0011), (.0010, .0004), (.0001, .0004)], 6 * 4, m), M['rim']), np.repeat([1., 1., 1., .9, .2, .15], 24)))
    # collar: steel locking ring under the globe, rubber bellows down to the neck
    N = Matrix.Translation(V((C.x, C.y, 1.4655))); o = add(turned('collar', [(.070, -.008), (.0825, -.008), (.0845, -.0055), (.0845, .0045), (.0815, .0085), (.074, .0085)], 32, N), 'head', 'rim')
    pr = [(.070, -.008), (.0822, -.008), (.0845, -.0062), (.0845, -.0034), (.0833, -.0028), (.0833, .0016), (.0845, .0022), (.0845, .0046), (.0828, .0070), (.0808, .0078), (.0796, .0070), (.074, .0085)]; h = turned('collar_hi', pr, 288, N); P = co(h); a = np.arctan2(P[:, 1] - C.y, P[:, 0]); g = (np.abs(P[:, 2] - 1.4649) < .003) & (np.sin(a * 36) > .2); P[g, :2] += (P[g, :2] - np.array([C.x, C.y])) * .016; set_co(h, P)
    paint(h, M['rim']); tint(h, np.where(np.abs(P[:, 2] - 1.4649) < .0025, np.where(g, .8, .3), .85)); h.hide_render = True; h.hide_set(True); o['hi'] = h.name
    def bel(n, seg):
        t = np.linspace(0, 1, n); r = .0655 + .0045 * np.abs(np.sin(t * 4 * math.pi)) ** .6 * np.minimum(1, t * 30) + .006 * (1 - t) ** 2; a = np.arange(seg) * 2 * math.pi / seg; cy = C.y + .040 * (1 - t) ** 1.2
        return grid('bellows', np.stack([r[:, None] * np.cos(a), cy[:, None] + r[:, None] * np.sin(a), np.repeat((1.388 + .072 * t)[:, None], seg, 1)], -1), True, (0, .01, 1.43))
    o = bel(6, 20); w = smoothstep(1.388, 1.46, co(o)[:, 2]); set_weights(o, ['neck', 'head'], np.c_[1 - w, w]); paint(o, M['seal']); h = bel(90, 128); paint(h, M['seal']); h.hide_render = True; h.hide_set(True); o['hi'] = h.name; parts.append(o)
    # orbit: a dark steel hoop with a line of light let into it, four clips and a moon, all on their own bone
    Q = Matrix.Translation(C) @ RT.to_4x4()
    dark = .16; o = add(turned('orbit', [(ORB + x, y) for x, y in ((.0022, -.0048), (.0022, .0048), (0, .0062), (-.0022, .0048), (-.0022, -.0048), (0, -.0062))], 72, Q, True), 'ring0', 'rim', (dark,) * 3); o['nocull'] = 1
    for k, e, w in ((1, .0026, .0022), (-1, .0026, .0013)): o = turned('light', [(ORB + k * e, -w), (ORB + k * e, w)], 72, Q); k < 0 and o.data.flip_normals(); add(o, 'ring0', 'ring')
    for i in range(4):
        m = Q @ Matrix.Rotation(.65 + i * math.pi / 2, 4, 'Z') @ Matrix.Translation(V((ORB, 0, 0))); o = box('clip', (.0095, .016, .0165), bev=.0014, seg=1); o.data.transform(m); add(o, 'ring0', 'rim', (.5,) * 3)
        for y in (-.0045, .0045): extra(o, tint(paint(turned('screw', [(.0017, .0), (.0016, .0006), (.0006, .0006), (.0005, .0001), (.0001, .0001)], 18, m @ Matrix.Translation(V((.0047, y, 0))) @ Matrix.Rotation(math.pi / 2, 4, 'Y')), M['rim']), np.repeat([.3, 1., 1., .2, .15], 18)))
    m = Q @ Matrix.Rotation(-2.2, 4, 'Z') @ Matrix.Translation(V((ORB, 0, 0))); c = m.translation; r = .0195
    def moon(a, b):
        o = sphere('moon', r, (0, 0, 0), a, b); P = co(o); k = np.zeros(len(P)); sh = np.ones(len(P)) * (1 + .30 * nz(P, 60, 2, 3)); rn = np.random.RandomState(4)
        for _ in range(26):                                                 # craters: a bowl, a raised rim, pale dust thrown out
            d = rn.normal(size=3); d /= np.linalg.norm(d); w = .0016 + .0052 * rn.rand() ** 2.2; x = np.linalg.norm(P - d * r, axis=1) / w; k += w * (-.34 * np.exp(-(x / .62) ** 4) + .20 * np.exp(-((x - .92) / .20) ** 2)); sh *= 1 - .34 * np.exp(-(x / .66) ** 4) + .22 * np.exp(-((x - 1.) / .3) ** 2)
        set_co(o, P * (1 + k / r)[:, None]); o.data.transform(m); return o, sh
    o, sh = moon(14, 9); add(o, 'ring0', 'cap'); h, sh = moon(110, 70); paint(h, M['cap']); tint(h, np.clip(sh, .2, 1.3)[:, None] * np.array([.92, .90, 1.0])); h.hide_render = True; h.hide_set(True); o['hi'] = h.name; o['texel'] = 2
    for k in (-1, 1): add(turned('sleeve', [(.0075, r * .88), (.0095, r * .90), (.0095, r * 1.20), (.0070, r * 1.26)], 8, m @ Matrix.Rotation(math.pi / 2 * k, 4, 'X')), 'ring0', 'rim', (.45,) * 3)
    return parts
def eyes_for_studio(C, R):
    """The game draws the eyes inside the glass. The studio pictures get stand-ins that are never exported."""
    for s in (1, -1):
        e = sphere('pv_eye', 1, seg=24, rings=16)
        def ef(q): x, z = s * (.066 + q.x * .046), (min(q.z, .25 + .15 * q.x)) * .030 * (1 + .45 * q.x) + .012 + .030 * q.x; y = -math.sqrt(max(0, R * R - x * x - z * z)); return C + V((x, y * 1.004 + q.y * .002, z))
        xform(e, ef); s > 0 and e.data.flip_normals(); paint(e, material('pv_glow', (1, 1, 1), 1, 0, (1, 1, 1)))

# ---------------------------------------------------------------- shoulder armour
def shoulder(M, J, s):
    """Two-layer cap with a rolled lip, chipped at the edges, and three spikes screwed into steel collars."""
    parts = []; bone = 'uarm.' + 'LR'[s < 0]; a = V(J['shoulder']); a.x *= s; c = a + V((s * .016, -.006, .019)); T = np.array(Matrix.Translation(c) @ Matrix.Rotation(s * .5, 4, 'Y')); ax = np.array([.087, .092, .091])
    def plate(name, ts, n, turnin):
        az = np.arange(n) * 2 * math.pi / n; ca = np.cos(az); tm = np.radians(90 + 22 * np.maximum(ca, 0) ** 3 - 8 * np.maximum(-ca, 0)); t = np.array(ts)[:, None]; th = t * tm; t1 = .60 - .04 * np.abs(np.sin(az)) ** 3 + .10 * np.maximum(ca, 0) ** 6
        b = np.minimum(th, math.pi / 2 - .52 * np.maximum(ca, 0) ** 2); sn = np.sin(b) + np.cos(b) * (th - b); d = np.stack([sn * ca * s, sn * np.sin(az), np.cos(b) - np.sin(b) * (th - b)], -1); D = t - t1                                          # D: distance to the edge of the upper plate, as a share of the whole
        top = smoothstep(.014, -.010, D); y = d[..., 1] * ax[1]; slot = np.exp(-((np.abs(y) - .0205) / .0016) ** 2) * smoothstep(-.05, -.09, D) * smoothstep(.06, .2, t)
        e = .0052 * top - .0012 * np.exp(-((D - .022) / .008) ** 2) - .0016 * slot + .0030 * np.exp(-((t - .965) / .026) ** 2) + .0045 * np.exp(-(y / .009) ** 2) * smoothstep(.02, .06, D) * (ca > 0)                + .026 * smoothstep(.48, 1., t)        # raised upper plate, its shadow gap, two cuts between the spikes, rolled lip
        fl = np.stack([ca * s, np.sin(az), 0 * az], -1) * .011 * smoothstep(.55, 1., t)[..., None]; P = d * (ax + e[..., None]) + fl                     # the lower edge stands off the sleeve
        if turnin: q = d[-1] * (ax + .019) + fl[-1] * .9 + np.array([0, 0, .002]); P = np.concatenate([P, q[None], (d[-1] * (ax + .010) + fl[-1] * .5 + np.array([0, 0, .020]))[None]])
        return grid(name, P @ T[:3, :3].T + T[:3, 3], True, c), d, D, t
    o, *_ = plate('cap', (1e-4, .30, .50, .58, .64, .72, .84, .94, 1.), 22, True); rigid(o, bone); paint(o, M['cap']); o['texel'] = 1.5; parts.append(o)
    h, d, D, t = plate('cap_hi', np.linspace(1e-4, 1, 150), 230, True); paint(h, M['cap']); n = len(h.data.vertices); pad = lambda x: np.r_[np.broadcast_to(x, d.shape[:2]).ravel(), np.zeros(2 * d.shape[1])]; D, t = pad(D), pad(t); P = co(h)
    edge = np.maximum(np.exp(-((D + .012) / .011) ** 2), np.exp(-((t - .968) / .022) ** 2)); w = .42 + .45 * nz(P, 130, s + 5, 3) + .55 * nz(P, 32, s + 2); chip = smoothstep(.40, .46, edge * w) + smoothstep(.88, .92, .5 + .5 * nz(P, 120, s + 9, 2)) * .9
    chip = np.clip(chip, 0, 1); set_co(h, P - normals(h) * (.0007 * chip)[:, None]); grime = 1 - .45 * np.exp(-((D - .024) / .012) ** 2) - .16 * np.clip(nz(P, 28, s + 3, 3) + .1, 0, 1); low = smoothstep(.004, .012, D) * smoothstep(.945, .930, t); col = np.array([1., 1., 1.]) * grime[:, None]; col = col * (1 - low[:, None]) + np.array([.085, .085, .10]) * (low * grime)[:, None]; rimc = smoothstep(.02, .3, chip) * (1 - chip); tint(h, col * (1 - chip[:, None]) + np.array([.10, .10, .115]) * chip[:, None] + .12 * rimc[:, None]); h.hide_render = True; h.hide_set(True); o['hi'] = h.name
    def spot(d0):                                                           # where a direction leaves the plate, and its frame
        l = T[:3, :3].T @ np.array(tuple(d0)); k = 1 / np.linalg.norm(l / ax); return V(T[:3, :3] @ (l * k) + T[:3, 3]) + V(d0) * .0035
    for y, L, r in ((0, .115, .0150), (.5, .085, .0125), (-.5, .085, .0125)):
        d0 = V((s * .80, y, .62)).normalized(); p = spot(d0); m = Matrix.Translation(p) @ d0.to_track_quat('Z', 'Y').to_matrix().to_4x4(); sg = 12
        o = turned('socket', [(r + .0045, -.004), (r + .0045, .0035), (r + .003, .0055), (r - .001, .0055)], sg, m); rigid(o, bone); paint(o, M['rim'], color=(.5,) * 3); h = turned('socket_hi', [(r + .0045, -.004), (r + .0045, .0006), (r + .0036, .0012), (r + .0036, .0018), (r + .0045, .0024), (r + .0045, .0040), (r + .0032, .0055), (r + .0006, .0055), (r - .0004, .0040), (r - .0012, .0040)], 72, m); paint(h, M['rim']); tint(h, np.repeat([.3, .5, .15, .15, .5, .6, .6, .5, .12, .1], 72)); h.hide_render = True; h.hide_set(True); o['hi'] = h.name; parts.append(o)
        up = V((0, .1, 1)); sh = lambda n, g, wob=0: turned('spike', [(max(r * (1 - t) ** .82 * (1 + (.06 if t < .10 else 0)), .0006), L * t) for t in np.linspace(0, 1, n)], g, m)
        def bend(q): Z = np.maximum((co(q) - np.array(p)) @ np.array(d0), 0) / L; set_co(q, co(q) + np.outer(Z ** 2 * L * .2, np.array(up)))
        o = sh(6, 9); bend(o); rigid(o, bone); paint(o, M['rim']); h = sh(70, 60); Z = np.clip((co(h) - np.array(p)) @ np.array(d0) / L, 0, 1); bend(h); paint(h, M['rim']); tint(h, (.50 + .58 * Z ** .55) * (1 - .55 * np.exp(-((Z - .10) / .012) ** 2)) * (1 + .10 * nz(co(h) * np.array([1, 1, .2]), 400, 3))); h.hide_render = True; h.hide_set(True); o['hi'] = h.name; parts.append(o)
    return parts

# ---------------------------------------------------------------- scarf
def wrap(name, a0, a1, r0, z0, hr, hz, n, m, seed, lobes=5, twist=1, amp=.013, end=0):
    """One turn of gathered cloth round the neck. r0, z0: functions of the angle (0 = his left, -90 degrees = front); hr, hz: half thickness and half height; end tapers an open piece."""
    shut = end == 0; a = np.linspace(a0, a1, n, endpoint=not shut); v = math.pi + np.arange(m) * 2 * math.pi / m; A, B = np.meshgrid(a, v); k = np.ones_like(A) if shut else np.minimum(1, np.minimum(A - a0, a1 - A) / end) ** .5 * .8 + .2; k = np.clip(k, .2, 1)
    def skin(d): r = r0(A) + (hr * k + d) * np.cos(B); return np.stack([np.cos(A) * r * 1.06, .006 + np.sin(A) * r * .98, z0(A) + (hz * k + d) * np.sin(B)], -1)
    P = skin(0); w1, w2, am, g2 = (nz(P, *q).reshape(A.shape) for q in ((11, seed), (30, seed + 1), (16, seed + 2), (22, seed + 3))); ph = lobes * B / (2 * math.pi) * 2 + twist * A / (2 * math.pi) + .62 * w1 + .10 * w2
    fr_ = lambda x: x - np.floor(x); over = lambda x: fr_(x) ** .8 * (1 - smoothstep(.80, 1, fr_(x))); lobe = lambda x, p: 1 - np.abs(2 * fr_(x) - 1) ** p                # round folds mixed with folds that fall over the next one
    f = (.45 * lobe(ph, 2.1) + .75 * over(ph)) * (.75 + .7 * am); f2 = over(-ph * 3 + w1 * 1.5 + .4) * np.clip(.35 + 1.6 * g2, 0, 1)
    fine = nz(P * np.array([1, 1, 1.]), 75, seed + 4, 2).reshape(A.shape); o = grid(name, np.concatenate([(q := skin(k * (amp * (f - .45) + .0075 * f2) + .0004 * (1 - 3 * np.abs(fine)))), q[:1]]), shut)
    c = np.stack([np.cos(A) * r0(A) * 1.06, .006 + np.sin(A) * r0(A) * .98, z0(A)], -1); Q = co(o)[:len(c.reshape(-1, 3))]
    if ((Q - c.reshape(-1, 3)[:len(Q)]) * normals(o)[:len(Q)]).sum() < 0: o.data.flip_normals()
    return weld(o, .00005)
def scarf(M, tl):
    parts = []; fr = lambda a: np.maximum(0, -np.sin(a)); W = lambda o: set_weights(o, ['chest', 'neck'], np.tile([.72, .28], (len(o.data.vertices), 1)))
    for o, t in ((wrap('loop', 0, 2 * math.pi, lambda a: .110 + .012 * fr(a), lambda a: 1.446 - .036 * fr(a) + .016 * np.sin(a + 1.0), .033, .036, 420, 160, 1., 2, 1, .019), 900),
                 (wrap('loop', 0, 2 * math.pi, lambda a: .140 + .002 * fr(a) ** 2, lambda a: 1.405 - .060 * fr(a) ** 1.6 - .016 * np.sin(a + 1.0), .034, .036, 420, 160, 6., 2, -1, .021), 950),
                 (wrap('loop', -3.0, -.15, lambda a: .112 + .046 * np.maximum(0, np.sin((a + .15) / -2.85 * math.pi)) ** .7, lambda a: 1.372 - .030 * np.exp(-((a + .95) / .45) ** 2) + .080 * smoothstep(-.9, -2.75, a), .026, .037, 300, 130, 11., 2, 1, .018, .5), 500)):
        W(o); paint(o, M['knit']); o['tris'] = t; o['texel'] = 1.2; parts.append(o)
    for i, ch in enumerate(tl):                                             # two tails blown out behind him: pleated at the neck, opening towards a slanted, fringed end
        P0 = [V(p) for p in ch['pts']]; sp = np.array([tuple(p) for p in spline(P0, 160)]); L = np.linalg.norm(np.diff(sp, axis=0), axis=1).sum(); bn = [f"{ch['name']}{k}" for k in range(4)]; sg = 1 if i == 0 else -1
        def cloth(u, w):                                                    # u -1..1 across, w 0..1 along (may run past 1)
            hw = .036 + .056 * np.clip(w, 0, 1) ** .7 + .0035 * np.sin(w * 11 + i * 2 + u) ; w = w + u * sg * hw * .27 / L * np.clip(w, 0, 1) ** 3; x = np.clip(w, 0, 1) * 159; c = np.stack([np.interp(x, np.arange(160), sp[:, k]) for k in range(3)], -1); e = sp[-1] - sp[-4]; e = e / np.linalg.norm(e); c = c + np.maximum(w - 1, 0)[..., None] * L * e
            g = np.gradient(sp, axis=0); g = np.stack([np.interp(x, np.arange(160), g[:, k]) for k in range(3)], -1); g /= np.linalg.norm(g, axis=-1, keepdims=True); X_ = np.array([1., 0, 0]) - g * g[..., :1]; X_ /= np.linalg.norm(X_, axis=-1, keepdims=True); N_ = np.cross(g, X_)
            pl = np.sin(2 * math.pi * (u + .12 * np.sin(w * 4 + i)) + i); pl = np.sign(pl) * np.abs(pl) ** .8; off = .0190 * pl * (1 - .45 * w) + .012 * np.sin(w * 7 + i * 1.7) * w + .010 * np.sin(u * 1.6 + w * 5 + i) * w; return c + X_ * (u * hw * (1 - .10 * np.abs(pl) * (1 - w)))[..., None] + N_ * off[..., None], hw
        def tail(nu, nw):
            u, w = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(0, 1, nw)); P, hw = cloth(u, w); o = grid('tl', P); return o, u.ravel(), w.ravel(), (u * hw).ravel()
        o, *_ = tail(9, 19); solidify(o, .003, 0); chain_weights(o, bn, P0, 'chest'); paint(o, M['knit']); o['nocull'] = 1; o['texel'] = 1.3; parts.append(o)
        h, u, w, x = tail(125, 380); Q = co(h); hem = smoothstep(.0055, .0035, (1 - np.abs(u)) * np.abs(x).max()) + smoothstep(.0075, .0055, (1 - w) * L); n0 = normals(h); run = nz(np.c_[u * 9, w * 5, u * 0], 1, i + 2, 2); cr = nz(Q, 55, i + 4, 1); set_co(h, Q + n0 * (.0022 * (1 - 3 * np.abs(run)) * (1 - .5 * w) + .0005 * (1 - 3 * np.abs(cr)))[:, None])
        solidify(h, .003, 0); two = len(h.data.vertices) // len(u); u, w, x, hem, Q = np.tile(u, two), np.tile(w, two), np.tile(x, two), np.tile(hem, two), np.tile(Q, (two, 1)); set_co(h, co(h) + normals(h) * (.0009 * np.clip(hem, 0, 1))[:, None]); paint(h, M['knit']); k = np.ones((len(u), 3)) * (1 - .10 * smoothstep(.75, 1, w) - .22 * np.exp(-((np.clip(hem, 0, 1) - .5) / .22) ** 2))[:, None]
        if i == 1:                                                          # the planet mark, printed once, on the tail the camera sees; the ink has cracked a little
            ink, dot = planet(x * sg, (.80 - w) * L, .100); old = .5 + .5 * nz(Q, 330, 3, 2); keep = smoothstep(.14, .22, old) * smoothstep(.0, .022, np.abs(nz(Q, 60, 8, 1)) + .005); ink, dot = ink * (.2 + .8 * keep), dot * (.2 + .8 * keep); k = k * (1 - ink - dot)[:, None] + np.outer(ink, [.032, .032, .042]) + np.outer(dot, [.42, .82, .045])
        tint(h, k); h.hide_render = True; h.hide_set(True); o['hi'] = h.name; rn = np.random.RandomState(i + 3); fs = []
        for j in range(18):
            q = -.97 + 1.94 * j / 17; l = .026 + .010 * rn.rand(); e, _ = cloth(np.array([q + rn.normal() * .02 * t for t in (0, .5, 1)]), np.array([.994, 1 + l * .5 / L, 1 + l / L])); fs.append(tube('fringe', [V(p) for p in e], [.0030, .0026, .0012], 3, False))
        o = join('fringe', fs); o.data.flip_normals(); rigid(o, bn[-1]); paint(o, M['knit'], color=(.86,) * 3); o['nocull'] = 1; parts.append(o)
    return parts

# ---------------------------------------------------------------- jacket, trousers, webbing, cord
KNOT = V((-.072, -.176, .948))                                              # where the cord is tied: on the side the camera sees
def cord_path(x): return [KNOT + V((x * a, b, c)) for a, b, c in ((.010, -.006, -.012), (.026 - .004 * x, -.034, -.140), (.036 - .006 * x, -.040, -.285 - .010 * x), (.040 - .006 * x, -.034, -.425 - .020 * x))]
def links(o):
    """Averaging matrix: each vertex to the mean of its neighbours, along the edge only where the cloth ends, so smoothing never shortens it."""
    import scipy.sparse as sp
    e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); n = len(o.data.vertices); le = np.empty(len(o.data.loops), dtype=int); o.data.loops.foreach_get('edge_index', le); rim = np.bincount(le, minlength=len(e)) == 1; on = np.zeros(n, bool); on[e[rim].ravel()] = True; i, j = np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]]; ok = np.r_[rim, rim] | ~on[i]; A = sp.coo_matrix((np.ones(ok.sum()), (i[ok], j[ok])), (n, n)).tocsr(); return sp.diags(1 / np.maximum(np.asarray(A.sum(1)).ravel(), 1)) @ A
def stretch(o, body, gap, rounds=14, hold=None):
    """Pulls cloth taut over the body: it bridges hollows (between the chest muscles, under the ribs) as woven cloth does. gap(P) = least distance to the skin."""
    A = links(o); k = skin_of(body); P = co(o); P0 = P.copy(); H = np.zeros(len(P)) if hold is None else hold(P); g = gap(P)
    for _ in range(rounds):
        for _ in range(4): P = P + (A @ P - P) * .6 * (1 - H)[:, None]
        q, n = k.near(P); d = ((P - q) * n).sum(1); P += n * np.maximum(g - d, 0)[:, None]
    set_co(o, P); return o
def calm(o, pts, r, rounds=40):
    """Cloth stiffened by what is sewn on it: folds die out within r of the points."""
    import scipy.spatial as sl
    P = co(o); d = sl.cKDTree(core._arr(pts)).query(P)[0]; k = smoothstep(r * 1.9, r, d)[:, None]; A = links(o)
    for _ in range(rounds): P = P + (A @ P - P) * .6 * k
    set_co(o, P); return o
def lip(o, loop, c, k=.74, up=.03):
    """Turns an open end inwards so nobody looks into an empty sleeve or leg: a ring of faces from the edge towards the axis point c, `up` metres inside. up is a vector."""
    import scipy.spatial as sl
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
    import scipy.spatial as sl
    nm, W = weights_of(o); d = sl.cKDTree(core._arr(pts)).query(co(o))[0]; k = smoothstep(r * 1.9, r, d)[:, None]; A = links(o)
    for _ in range(rounds): W = W + (A @ W - W) * .6 * k
    return set_weights(o, nm, W)
def zone(o, mat, pick):
    """Another material on the faces of the full-detail twin where pick(centres, normals) is true."""
    def run(q):
        me = q.data; n = len(me.polygons); c = np.empty(n * 3); m = np.empty(n * 3); me.polygons.foreach_get('center', c); me.polygons.foreach_get('normal', m); ix = np.empty(n, dtype=np.int32); me.polygons.foreach_get('material_index', ix); me.materials.append(mat); ix[pick(c.reshape(-1, 3), m.reshape(-1, 3))] = len(me.materials) - 1; me.polygons.foreach_set('material_index', ix)
    return later(o, run)
def clip(l, lo, hi): return [p for p in l if lo < p[2] < hi]
def panel(o, pts, w, mat, th):
    """An inset strip of another cloth with a row of thread along both edges."""
    l = line(o, pts); tape(o, l, mat, w, .0009, dark=.6); [stitch(o, shift(o, l, s * (w / 2 - .005)), th, lift=.0009) for s in (1, -1)]; [contact(o, shift(o, l, s * (w / 2 + .0005)), .001, .35, .002) for s in (1, -1)]
LIME, BONE = np.array(hexc('#9ED42B')[:3]), np.array(hexc('#CFCBBF')[:3])
def rope(pts, r, mat, pitch=.075, step=.0105):
    """Three-strand cord, two lime and one white. The low part has the lobes too, and its columns follow the strands, so the twist shows in the outline."""
    def make(st, k):                                                        # k columns per strand
        P = core._even(core._arr(pts), .002, False); T = core._unit(np.gradient(P, axis=0)); u = np.cross(T[0], (1., 0, 0) if abs(T[0][2]) > .9 else (0, 0, 1.)); U = []
        for t in T: u = core._unit(u - t * (u @ t)); U.append(u)
        U = np.array(U); W = np.cross(T, U); L = (len(P) - 1) * .002; n = int(L / st) + 1; x = np.linspace(0, len(P) - 1, n); at = lambda A: np.stack([np.interp(x, np.arange(len(P)), A[:, i]) for i in range(3)], 1); P, U, W = at(P), core._unit(at(U)), core._unit(at(W)); s = np.linspace(0, L, n)
        j = np.arange(3 * k); al = ((j % k) / k - .5) * 2 * math.pi / 3; sr = .464 * r; d = r - sr; q = np.maximum(sr * sr - (d * np.sin(al)) ** 2, 0); R = np.maximum(d * np.cos(al) + np.sqrt(q), .66 * r); th = j / k * 2 * math.pi / 3 + 2 * math.pi * s[:, None] / pitch; yarn = np.zeros((n, 3 * k))
        if k > 8: yarn = np.sin(9 * al[None] - 2 * math.pi * s[:, None] / .0075); R = R[None] + .0005 * yarn
        else: R = np.broadcast_to(R, (n, 3 * k))
        Q = P[:, None] + (U[:, None] * np.cos(th)[..., None] + W[:, None] * np.sin(th)[..., None]) * R[..., None]; v = [tuple(p) for p in Q.reshape(-1, 3)]; m = 3 * k; f = [(i * m + a, i * m + (a + 1) % m, (i + 1) * m + (a + 1) % m, (i + 1) * m + a) for i in range(n - 1) for a in range(m)] + [tuple(range(m))[::-1], tuple((n - 1) * m + a for a in range(m))]
        o = from_data('cord', v, f); ((co(o) - np.repeat(P, m, 0)) * normals(o)).sum() < 0 and o.data.flip_normals(); c = np.where((j // k)[:, None] < 2, LIME, BONE); edge = np.interp(abs(al) / (math.pi / 3), [0, .55, .85, 1], [1.05, .95, .55, .30]); return o, (np.broadcast_to(c, (n, m, 3)) * (edge[None] * (1 + .16 * yarn))[..., None]).reshape(-1, 3)
    o, c = make(step, 4); paint(o, mat); tint(o, c); o['tris'] = len(o.data.polygons) * 2 + 40; h, c = make(.0016, 26); paint(h, mat); tint(h, c); h.hide_render = True; h.hide_set(True); o['hi'] = h.name; return o
def clothes(M, J, body, fl):
    pit = [(s * x, y, z) for s in (1, -1) for x, z in ((.178, 1.235), (.195, 1.20), (.172, 1.20)) for y in np.linspace(-.05, .07, 7)]
    def lg0(o, k='leg'): a = np.empty(len(o.data.vertices)); o.data.attributes[k].data.foreach_get('value', a); return a
    parts = []; nm, Wb = weights_of(body); arm = np.array([n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4')) for n in nm]); kb = KDTree(len(body.data.vertices)); [kb.insert(V(c), i) for i, c in enumerate(co(body))]; kb.balance(); armw = Wb[:, arm].sum(1)
    def on_arm(P): return np.array([armw[kb.find(p)[1]] for p in P.tolist()])
    # ---- trousers: wide ripstop, gathered at the ankle
    pants = shell(body, lambda c, n, f: .125 < c.z < 1.03 and abs(c.x) < .26, lambda c: .010 + .032 * float(smoothstep(.95, .6, c.z)) * float(smoothstep(.13, .3, c.z)), 'pants', 2)
    flat = shell(body, lambda c, n, f: .125 < c.z < 1.03 and abs(c.x) < .26, lambda c: 0., 'flat', 2); leg = co(flat)[:, 0]; leg = pants.data.attributes.new('leg', 'FLOAT', 'POINT').data.foreach_set('value', leg); bpy.data.objects.remove(flat)        # which leg a thread belongs to, before loose cloth crosses the middle
    simulate(pants, body, frames=36, pin=lambda c: 1. if c.z > .97 or c.z < .165 else 0, grow=.13, gravity=.8, bend=.25, stiff=16); untangle(pants, body, -.25); push_out(pants, body, .004); trim(pants, (0, 0, .138), (0, 0, 1)); trim(pants, (0, 0, 1.012), (0, 0, -1)); P = co(pants)
    for x in (1, -1): calm(pants, [(x * (.163 + .06 * math.cos(a)), .040 + .06 * math.sin(a), z) for a in np.linspace(0, 6.28, 24) for z in (.14, .165, .19)], .030, 40)
    P = co(pants); q = np.clip((P[:, 2] - .085) / .385, 0, 1); c = np.c_[np.sign(lg0(pants)) * (.170 - .032 * q), .052 - .054 * q]; d = P[:, :2] - c; r = np.linalg.norm(d, axis=1); k = smoothstep(.225, .168, P[:, 2]); P[:, :2] = c + d * (1 + k * (.0635 / np.maximum(r, .01) - 1))[:, None]      # elastic ankle, snug on the shoe
    q, n = skin_of(body).near(P); k = np.exp(-(P[:, 0] / .050) ** 4) * smoothstep(.66, .74, P[:, 2]) * smoothstep(.90, .86, P[:, 2]); P += (q + n * .008 - P) * (k * .9)[:, None]; set_co(pants, P); calm(pants, [(x, y, z) for x in (-.02, 0, .02) for y in np.linspace(-.05, .07, 7) for z in (.78, .81, .84)], .04, 12); copy_weights(body, pants); split_legs(pants, side=lg0(pants))
    nw, W = weights_of(pants); k = smoothstep(.90, .955, co(pants)[:, 2]); W *= (1 - k)[:, None]; W[:, nw.index('hips')] += k; set_weights(pants, nw, W)          # everything the belt holds stays with the hips
    folds(pants, J, 'crotch knee ankle thigh', 'ripstop', body=body)
    for s in (1, -1): calm(pants, clip(seamline(pants, J, 'outseam', s), .17, .96), .030); calm(pants, [(s * .135 + x, -.10, z) for x in np.linspace(-.05, .05, 9) for z in np.linspace(.425, .56, 9)], .03, 30); calm(pants, clip(seamline(pants, J, 'inseam', s), .24, .84), .025, 25)
    push_out(pants, body, .003); E = [e for e in edges(pants) if e[0][2] < .25]; paint(pants, M['main']); pants['tris'] = 6000; pants['texel'] = .9; parts.append(pants)
    for s in (1, -1):
        panel(pants, clip(seamline(pants, J, 'inseam', s), .24, .86), .050, M['flex'], M['th'])
        l = line(pants, clip(seamline(pants, J, 'outseam', s), .185, .93)); tape(pants, l, M['white'], .044, .0011, dark=.5); [pipe(pants, shift(pants, l, x * .0245), M['seal'], .0021) for x in (1, -1)]; [stitch(pants, shift(pants, l, x * .0165), M['th'], lift=.0011, dark=.85) for x in (1, -1)]
        for e in E:
            if e[0][0] * s > 0: cuff(pants, e, .042, 'elastic', h=.0035)
        for i, (z, h) in enumerate(((.548, .048), (.494, .052), (.438, .048))):   # knee: three padded slats, so it can bend
            p = lay(pants, [(s * .135, z), (s * .1351, z)])[0]; w = .148 - .012 * abs(i - 1); ol = rounded(.34, True); contact(pants, rim_of(pants, p, w, h, ol), .003, .35, .004); q = patch(pants, p, w, h, ol, M['seal'], .0025, puff=.0035, nu=41); stitch(q, rim_of(q, p, w, h, ol, .005, sides='LBRT'), M['th'], dark=.8); core._adopt(pants, q)
        zip_line(pants, lay(pants, [(s * .150, .795), (s * .112, .905)]), M['strap'], M['rim'], w=.018, teeth=.006)
    seam(pants, lay(pants, [(0, .865), (0, .95)])); topstitch(pants, clip(seamline(pants, J, 'back'), .86, 1.0), M['th'])
    wrinkle(pants, .0006, .016, stretch=(1, 1, .7))
    p = core.cut(pants, (0, .004, .655), (0, 0, 1), lambda p: p.x < -.1 and abs(p.y) < .03)[0]; p = V(min(p, key=lambda q: q[0])); w, h = .135, .165      # cargo pocket on the outer thigh the camera sees: real geometry
    pk = patch(pants, p, w, h, rounded(.22), M['main'], .004, puff=.013, nu=9, nv=8, low=True); parts.append(pk); pk['texel'] = 1.2; pk['nocull'] = 1; ol = rounded(.22); contact(pants, rim_of(pants, p, w, h, ol), .004, .3, .008); top = p + V((0, 0, h / 2 - .032))
    stitch(pk, rim_of(pk, p, w, h, ol, .007), M['th'], 0, 2); contact(pk, [top + V((0, y, -.030)) for y in np.linspace(-.062, .062, 9)], .004, .3, .007); fo = rounded(.4); q = patch(pk, top, w * .99, .058, fo, M['seal'], .0026, puff=.001); stitch(q, rim_of(q, top, w * .99, .058, fo, .005), M['lime']); core._adopt(pk, q); snap(pk, [top + V((0, y, -.012)) for y in (-.046, .046)], M['rim'], .0062)
    strap(pk, lay(pk, [(0, .742), (0, .578)], 'right'), M['white'], .026, .0022, thread=M['th']); buckle(pk, lay(pk, [(0, .655), (0, .654)], 'right')[0], M['rim'], (.032, .030), 'slide', up=(0, 1, 0), lift=.0035)
    # ---- jacket: cropped blouson, taut over the chest, slack above its ribbed hem
    keep = lambda c, n, f: .975 < c.z < 1.44 and (abs(c.x) < .2 or c.z > 1.0) and not (abs(c.x) > .22 and c.z < 1.08); jk, flat = shell(body, keep, lambda c: .012, 'jacket', 1), shell(body, keep, lambda c: 0., 'flat', 1); subsurf(flat, 1); a0, el, wr = V(J['shoulder']), V(J['elbow']), V(J['wrist']); ax = np.array(tuple((el - a0).normalized()))
    subsurf(jk, 1); P = co(jk); sl = np.array([(V((abs(p[0]), p[1], p[2])) - el) @ V(ax) for p in P]); ar = on_arm(co(flat)); copy_weights(body, flat, 6); set_weights(jk, *weights_of(flat)); bpy.data.objects.remove(flat); jk.data.attributes.new('arm', 'FLOAT', 'POINT').data.foreach_set('value', ar); fix = lambda P: np.maximum.reduce([smoothstep(1.395, 1.42, P[:, 2]), smoothstep(1.0, .99, P[:, 2]) * (1 - ar), smoothstep(-.012, -.002, sl) * (ar > .5)])
    stretch(jk, body, lambda P: .010 + .006 * ar, 40, fix); P = co(jk); z = P[:, 2]; r = np.c_[P[:, 0], P[:, 1] + .01, z * 0]; r /= np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-6); slack = smoothstep(1.022, 1.065, z) * smoothstep(1.24, 1.10, z) * (1 - smoothstep(.1, .5, ar)); P = P + r * (.020 * slack)[:, None]; P[:, 2] -= .005 * slack
    set_co(jk, P + normals(jk) * (.007 * smoothstep(.3, .8, ar) * smoothstep(-.20, -.05, sl))[:, None]); calm(jk, pit, .040, 60); push_out(jk, body, .003); simulate(jk, body, frames=32, pin=lambda c: 1. if c.z > 1.395 or (c.z < 1.012 and abs(c.x) < .2) or ((V((abs(c.x), c.y, c.z)) - el) @ V(ax) > -.02 and abs(c.x) > .24) else 0, grow=.06, gravity=.6, bend=.25, stiff=16, colliders=[pants])
    [q.modifiers.remove(q.modifiers['col']) for q in (body, pants) if 'col' in q.modifiers]; untangle(jk, body); push_out(jk, body, .007); calm(jk, pit, .040, 60); push_out(jk, body, .003); trim(jk, (0, 0, .999), (0, 0, 1))
    me = jk.data; bm = bmesh.new(); bm.from_mesh(me); al = bm.verts.layers.float['arm']; q = el - V(ax) * .022
    for s in (1, -1): g = [f for f in bm.faces if all(v[al] > .35 and v.co.x * s > 0 for v in f.verts) and (V((f.calc_center_median().x * s, *f.calc_center_median()[1:])) - el) @ V(ax) > -.09]; g += list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts}); bmesh.ops.bisect_plane(bm, geom=g, plane_co=V((q.x * s, q.y, q.z)), plane_no=V((ax[0] * s, ax[1], ax[2])), clear_outer=True, dist=.0004)      # the sleeve only: the trunk hangs a hand's breadth away
    bm.to_mesh(me); bm.free(); me.update()
    n2, W = weights_of(jk); P = co(jk); k = smoothstep(1.06, 1.015, P[:, 2]) * (abs(P[:, 0]) < .215); W *= (1 - k)[:, None]; W[:, n2.index('hips')] += k; set_weights(jk, n2, W); spread(jk, pit, .055)                 # the hem sits on the hips with the belt
    yf = lambda x: 1.292 - .30 * abs(x); yb = lambda x: 1.275 - .18 * abs(x); xs = np.linspace(-.19, .19, 30)
    folds(jk, J, 'elbow blade', 'ripstop', body=body); folds(jk, J, 'armpit', 'ripstop', k=.55, body=body); calm(jk, pit, .022, 25); calm(jk, lay(jk, [(x, yf(x)) for x in xs]) + lay(jk, [(x, yb(x)) for x in xs], 'back'), .010, 20); [calm(jk, e, .026, 60) for e in edges(jk) if sum((a - b).length for a, b in zip(e, e[1:])) > .15 and e[0][2] < 1.3]; calm(jk, lay(jk, [(.012, 1.0), (.012, 1.40)]), .035, 30); calm(jk, lay(jk, [(-.16, 1.166), (-.03, 1.218)]), .014, 20); calm(jk, [p for z in (1.10, 1.125, 1.15) for p in lay(jk, [(.055, z), (.155, z)], step=.01)], .030, 70); push_out(jk, body, .006); cu = [e for e in edges(jk) if abs(sum(p[0] for p in e) / len(e)) > .2 and sum((a - b).length for a, b in zip(e, e[1:])) > .15]; he = min(edges(jk), key=lambda e: sum(p[2] for p in e) / len(e)); paint(jk, M['main']); jk['tris'] = 6500; jk['texel'] = 1.3; parts.append(jk)
    zone(jk, M['seal'], lambda c, n: (c[:, 2] > np.where(c[:, 1] < .01, yf(c[:, 0]), yb(c[:, 0]))) & (abs(c[:, 0]) - .165 < .18 * (c[:, 2] - 1.335)))
    def flex(c, n):
        x = abs(c[:, 0]); a = (np.c_[x, c[:, 1:]] - np.array(tuple(el))); t = a @ ax; d = np.linalg.norm(a - t[:, None] * ax, axis=1); slv = (d < .085) & (c[:, 2] > 1.07) & (x > .165); return (~slv & (x > .11) & (abs(c[:, 1] - .01) < .036 + .25 * np.maximum(1.15 - c[:, 2], 0)) & (c[:, 2] < 1.27)) | (slv & (n[:, 0] * np.sign(c[:, 0]) < -.62))
    zone(jk, M['flex'], flex)
    for v, f in (('front', yf), ('back', yb)): l = lay(jk, [(x, f(x)) for x in np.linspace(-.195, .195, 15)], v); pipe(jk, l, M['white'], .0021); stitch(jk, l, M['th'], .007, toward=(0, 0, -1))
    for s in (1, -1):
        topstitch(jk, seamline(jk, J, 'armhole', s), M['th'], rows=1)
    zl = lay(jk, [(0, 1.0), (0, 1.40)]); zip_line(jk, zl, M['strap'], M['rim'], w=.026, teeth=.0085)
    sf = lay(jk, [(.034, 1.035), (.034, 1.40)]); tape(jk, sf, M['main'], .036, .0026, color=(1.35,) * 3); [stitch(jk, shift(jk, sf, x * .0145), M['th'], lift=.0026) for x in (1, -1)]; snap(jk, [lay(jk, [(.034, z), (.0341, z)])[0] + V((0, -.0024, 0)) for z in (1.075, 1.165, 1.255)], M['rim'], .0065)
    for e in cu: hem(jk, e, .030, .0022, thread=M['th'], mat=M['seal'])
    cuff(jk, he, .038, 'rib', M['flex'], .0065, .0032); zip_line(jk, lay(jk, [(-.150, 1.170), (-.040, 1.214)]), M['strap'], M['rim'], w=.020, teeth=.0065); pocket(jk, lay(jk, [(.105, 1.125), (.1051, 1.125)])[0], .088, .052, 'jet', thread=M['th'], close=M['rim'])
    l = lay(jk, [(-.13, 1.205), (.13, 1.205)], 'back'); welt(jk, l, .012, .002, (0, 0, -1), M['th']); wrinkle(jk, .0006, .016)
    # ---- webbing sling: one closed loop from the left shoulder to the right side, pulled tight
    n = V((.761, 0, -.649)); sp = taut([jk], (.125, 0, 1.37), n, .0025, .44); st = strap(jk, sp, M['white'], .038, .003, thread=M['th'], low=True, tracer=M['lime']); no_arms(st[0]); st[0]['texel'] = 1.5; st[0]['tris'] = 900; parts += st; at = lambda z, back: V(min(sp.P.tolist(), key=lambda q: abs(q[2] - z) + 9 * ((q[1] > 0) != back)))
    parts += buckle(st[0], at(1.205, False), M['rim'], (.056, .050), 'cam', up=n, lift=.004, low=True); planet_on(M, parts[-1], st[0], at(1.205, False), n); buckle(st[0], at(1.20, True), M['rim'], (.044, .046), 'slide', up=n); box_stitch(st[0], at(1.10, False), .030, .030, n, M['th']); box_stitch(st[0], at(1.30, False), .030, .030, n, M['th'])
    # ---- belt: webbing, frame buckle, loops, spare end
    bl = taut([pants], (0, 0, .982), (0, 0, 1), .002, .3); be = strap(pants, bl, M['strap'], .036, .003, thread=M['th'], low=True)[0]; rigid(be, 'hips'); be['tris'] = 700; parts.append(be); B = V(min(bl.P.tolist(), key=lambda q: abs(q[0] - .028) + 9 * (q[1] > 0))); bu = buckle(be, B, M['rim'], (.050, .046), 'frame', low=True)[0]; rigid(bu, 'hips'); parts.append(bu)
    fr = [V(q) for q in sorted((q for q in bl.P.tolist() if q[1] < 0 and .055 < q[0] < .135))]; tape(be, fr, M['strap'], .032, .003, rib=.004, color=(1.25,) * 3); eyelet(be, fr[3:-3:4], M['rim'], .004, .0019)
    for x, y in ((-.02, -1), (-.125, -1), (.145, -1), (-.10, 1), (.0, 1), (.10, 1)): q = V(min(bl.P.tolist(), key=lambda q: abs(q[0] - x) + 9 * (q[1] * y < 0))); tape(be, [q + V((0, 0, z)) for z in (-.021, 0, .021)], M['main'], .013, .0028)
    # ---- cord: round the hips below the belt, a real overhand knot, two swinging ends
    k = skin_of(pants); cs = core.cut(pants, (0, 0, KNOT.z), (0, 0, 1), None, .3)[0]; hu = taut([pants], (0, 0, KNOT.z), (0, 0, 1), .0105, .3).P; an = np.arctan2(hu[:, 1], hu[:, 0]); a0_ = math.atan2(KNOT.y, KNOT.x); i = int(np.argmin(abs(np.angle(np.exp(1j * (an - a0_)))))); hu = np.roll(hu, -i, 0); print('cord front', hu[0].round(4), 'knot', KNOT[:]); hu[:, 2] += .010 * np.sin(np.linspace(0, 2 * math.pi, len(hu)) + .6) * np.sin(np.linspace(0, math.pi, len(hu)))
    o = rope(hu, .0120, M['cord']); rigid(o, 'hips'); parts.append(o); t = np.linspace(0, 2 * math.pi, 120); Kn = np.stack([(np.sin(t) + 2 * np.sin(2 * t)) * .0098, -np.sin(3 * t) * .0095, (np.cos(t) - 2 * np.cos(2 * t)) * .0082], 1) + np.array(tuple(KNOT)) + np.array([0, -.008, .002]); o = rope(Kn, .0108, M['cord'], .06, .008); rigid(o, 'hips'); parts.append(o)
    for ch in fl:
        Q = [V(p) for p in ch['pts']]; bn = [f"{ch['name']}{i}" for i in range(3)]; o = rope(spline(Q, 60), .0115, M['cord']); chain_weights(o, bn, Q, 'hips'); parts.append(o); e, d = Q[-1], (Q[-1] - Q[-2]).normalized(); m = Matrix.Translation(e) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        b = turned('whip', [(.009, -.008), (.0132, -.0065), (.0138, 0), (.0132, .0075), (.008, .009)], 12, m); rigid(b, bn[-1]); paint(b, M['cord'], color=tuple(BONE * .9)); h = turned('whip_hi', [(.0128 + .0009 * abs(math.sin(q * 6 * math.pi)), -.0075 + .016 * q) for q in np.linspace(0, 1, 60)], 48, m); paint(h, M['cord']); tint(h, np.repeat(.45 + .6 * abs(np.sin(np.linspace(0, 1, 60) * 6 * math.pi)) ** .6, 48)[:, None] * BONE); h.hide_render = True; h.hide_set(True); b['hi'] = h.name; parts.append(b); rn = np.random.RandomState(len(parts)); fs = []
        for i in range(13):                                                 # the unlaid end: a brush of yarns
            a = i * 2.4; q = .0095 * math.sqrt(i / 13); L = .050 + .012 * rn.rand(); c = lambda g, x: m @ V((math.cos(a) * q * g, math.sin(a) * q * g, x)); f = tube('brush', [c(1, .004), c(1.25, L * .5), c(1.7 + .5 * rn.rand(), L)], [.0042, .0044, .0016], 4, False); paint(f, M['cord']); tint(f, np.tile((LIME if i % 3 else BONE) * (.8 + .3 * rn.rand()), (len(f.data.vertices), 1))); fs.append(f)
        o = join('brush', fs); rigid(o, bn[-1]); o['nocull'] = 1; parts.append(o)
    q = el - V(ax) * .022; [lip(pants, e, (math.copysign(.167, e[0][0]), .046, .138), up=(0, 0, .022)) for e in E]; lip(jk, he, (0, -.01, 1.0), .86, (0, 0, .024)); [lip(jk, e, (math.copysign(q.x, e[0][0]), q.y, q.z), .78, (-ax[0] * .03 * (1 if e[0][0] > 0 else -1), -ax[1] * .03, -ax[2] * .03)) for e in cu]      # last, so the trims above found plain cloth edges
    return parts
def planet_on(M, plate, host, p, up):
    """The planet mark struck into a metal plate."""
    c, R, U, N = core._frame(host, p, up, .0085); g = np.linspace(-.010, .010, 60); x, y = np.meshgrid(g, g); ink, dot = planet(x, y, .019); o = grid('mark', (c + R * x[..., None] + U * y[..., None] + N * (.0004 * np.maximum(ink, dot))[..., None])); ((normals(o) @ N).mean() < 0) and o.data.flip_normals(); paint(o, M['rim']); tint(o, 1 - .82 * np.maximum(ink, dot).ravel()); extra(plate, o)
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .024, .015, .010, .012, .014); F = finger_joints(body, J); C = V((0, -.012, 1.63)); R = .178
    M = {'main': material('main_ripstop', hexc('#24252B'), .60), 'flex': material('flex_jersey', hexc('#2E2F38'), .84), 'cord': material('cord_rope', (1, 1, 1), .85), 'white': material('white_canvas', hexc('#BEBAB0'), .7), 'hide': material('white_leather', hexc('#F2F0F4'), .45), 'head': material('head_glass', hexc('#050507'), .045), 'rim': material('rim_metal', hexc('#A6A9B2'), .30, 1), 'seal': material('coat_rubber', hexc('#15161A'), .30), 'cap': material('cap_rubber', hexc('#B8B4AA'), .44), 'ring': material('ring_glow', hexc('#CDBBFF'), 1, 0, hexc('#CDBBFF')),
         'knit': material('scarf_linen', hexc('#BBB6AA'), .88), 'rub': material('white_rubber', hexc('#F4F3F6'), .55), 'suit': material('dark_leather', hexc('#211F27'), .5), 'strap': material('strap_canvas', hexc('#3A3B45'), .78), 'th': material('thread_satin', hexc('#70737F'), .5), 'lime': material('lime_satin', hexc('#A8E02E'), .5)}
    tl = [dict(name=f'scarf{s}', parent='chest', pts=[(x * .07, .09, 1.44), (x * .10, .22, 1.41), (x * .13, .33, 1.29), (x * .15, .41, 1.12), (x * .16, .46, .94)]) for s, x in (('L', 1), ('R', -1))]
    fl = [dict(name=f'flap{s}', parent='hips', pts=cord_path(x)) for s, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=tl + fl + [dict(name='ring', parent='head', pts=[C, C + RT @ V((0, 0, .05))])]); auto_weights(body, rig, lambda b: not b.startswith(('scarf', 'flap', 'ring'))); parts = []
    parts += clothes(M, J, body, fl)
    for s in (1, -1): parts += shoulder(M, J, s)
    fore = dup(body, 'fore'); delete_faces(fore, lambda c, n, f: abs(c.x) > .22 and .872 < c.z < 1.14); displace(fore, lambda p, n: .004); paint(fore, M['suit']); parts.append(fore)
    gl = hand_mesh(body, J, wrist=.035, off=.0055); paint(gl, M['hide']); gl['tris'] = 4200; parts.append(gl)
    for s in (1, -1):
        a, b = V(J['elbow']), V(J['wrist']); d = (b - a).normalized(); d.x *= s
        for k, r, h in ((.16, .050, .030), (.42, .050, .024), (.66, .044, .024), (.9, .039, .03)):
            c = a.lerp(b, k); c.x *= s; o = ring_sheet('strap', 36, 6, lambda q, v: V((math.cos(q) * (r + .003 * math.sin(v * math.pi)), math.sin(q) * (r + .003 * math.sin(v * math.pi)) * 1.05, (v - .5) * h))); solidify(o, .005, 1); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M['white'] if k in (.42, .9) else M['strap']); o['tris'] = 230; parts.append(o)
    parts += both(lambda j, s: sneaker(j, dict(upper=M['main'], sole=M['rub'], trim=M['rub'], lace=M['rub'], n=0), hi=.13, big=1.02), J); bs = None
    for s in (1, -1):                                                   # the planet mark on the ankle
        m = Matrix.Translation(V((s * (J['ankle'][0] + .047), .052, .105))) @ Matrix.Rotation(s * math.pi / 2, 4, 'Y') @ Matrix.Rotation(s * math.pi / 2, 4, 'Z'); a = np.linspace(0, 2 * math.pi, 25)[:-1]
        for q in (sphere('em', .0105, seg=14, rings=8, scale=(1, 1, .45)), tube('em', [V((.021 * math.cos(x) * .91 - .006 * math.sin(x) * .41, .021 * math.cos(x) * .41 + .006 * math.sin(x) * .91, -.0045 * math.sin(x))) for x in np.r_[a, a[:1]]], .0016, 5, False), sphere('em', .003, (-.011, .0155, 0), 8, 6)): q.data.transform(m); rigid(q, 'foot.' + 'LR'[s < 0]); paint(q, M['rub']); parts.append(q)
    parts += scarf(M, tl) + helmet(M, C, R)
    sweep(parts); budget(parts, 42000); sweep(parts); bake_ao(parts, 40, .3, skip=('glow', 'glass'))
    if prev: eyes_for_studio(C, R); preview(prev, ((-35, 1.0, 4.2, None), (-35, 1.15, 2.0, None), (-60, .55, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
