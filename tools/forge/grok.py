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
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .024, .015, .010, .012, .014); F = finger_joints(body, J); C = V((0, -.012, 1.63)); R = .178
    M = {'cordA': material('accent_rope', hexc('#A8E02E'), .8), 'cordB': material('cord_rope', hexc('#F2F1F5'), .85), 'main': material('main_canvas', hexc('#17161B'), .74), 'white': material('white_canvas', hexc('#ECEBEF'), .7), 'hide': material('white_leather', hexc('#F2F0F4'), .45), 'head': material('head_glass', hexc('#050507'), .045), 'rim': material('rim_metal', hexc('#A6A9B2'), .30, 1), 'seal': material('coat_rubber', hexc('#15161A'), .34), 'cap': material('cap_rubber', hexc('#B8B4AA'), .44), 'ring': material('ring_glow', hexc('#CDBBFF'), 1, 0, hexc('#CDBBFF')),
         'knit': material('scarf_linen', hexc('#BBB6AA'), .88), 'rub': material('white_rubber', hexc('#F4F3F6'), .55), 'suit': material('dark_leather', hexc('#211F27'), .5), 'strap': material('strap_canvas', hexc('#3A3842'), .7)}
    tl = [dict(name=f'scarf{s}', parent='chest', pts=[(x * .07, .09, 1.44), (x * .10, .22, 1.41), (x * .13, .33, 1.29), (x * .15, .41, 1.12), (x * .16, .46, .94)]) for s, x in (('L', 1), ('R', -1))]
    fl = [dict(name=f'flap{s}', parent='hips', pts=[(.075 + x * .015, -.165, .955), (.085 + x * .05, -.19, .82), (.09 + x * .065, -.195, .67), (.09 + x * .07, -.19, .52)]) for s, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=tl + fl + [dict(name='ring', parent='head', pts=[C, C + RT @ V((0, 0, .05))])]); auto_weights(body, rig, lambda b: not b.startswith(('scarf', 'flap', 'ring'))); parts = []
    pants = shell(body, lambda c, n, f: .13 < c.z < 1.0 and abs(c.x) < .26, lambda c: .010 + .03 * float(smoothstep(.95, .6, c.z)) * float(smoothstep(.13, .3, c.z)), 'pants', 2); simulate(pants, body, frames=36, pin=lambda c: 1. if c.z > .96 or c.z < .165 else 0, grow=.11, gravity=.8); push_out(pants, body, .004); copy_weights(body, pants); split_legs(pants)
    pc = lambda p, n: (22, 22, 20.) if False else (1, 1, 1); paint(pants, M['main']); pants['tris'] = 5500; parts.append(pants); bp = bvh_of(pants)
    for s in (1, -1):                                                   # side stripes laid on the cloth
        vs = []
        for i in range(60):
            z = .93 - .665 * i / 59
            for w in (-.021, -.018, .018, .021): h = bp.ray_cast(V((s * .6, .012 + w - .02 * i / 59, z)), V((-s, 0, 0)), 1); vs.append((h[0] + V((s * (.0085 if abs(w) < .02 else .001), 0, 0))) if h[0] else V((s * .16, w, z)))
        o = from_data('st', vs, [(i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j) for i in range(59) for j in range(3)]); face_out(o); 
        if normals(o)[:, 0].mean() * s < 0: o.data.flip_normals()
        weights_like(pants, o); paint(o, M['white']); parts.append(o)
    # cropped jacket with armoured yoke and a high collar
    jk = shell(body, lambda c, n, f: .965 < c.z < 1.43 and (abs(c.x) < .2 or c.z > 1.0) and not (abs(c.x) > .22 and c.z < 1.1), lambda c: .014 + .012 * float(smoothstep(1.1, .98, c.z)), 'jacket', 2); simulate(jk, body, frames=30, pin=lambda c: 1. if c.z > 1.38 or c.z < .985 else 0, grow=.07, gravity=.6, colliders=[pants]); push_out(jk, body, .007); copy_weights(body, jk)
    cinch(jk, body, .985, .05, .010); subsurf(jk, 1); solidify(jk, .006, 1)
    def jcol(p, n):
        x, yk = abs(p.x), 1.285 - .05 * abs(p.x) / .2 + (.0 if p.y < 0 else -.02)
        if p.y < 0 and abs(p.x - .0) < .0035 and p.z < yk: return (.3, .3, .3)
        return (1, 1, 1)
    paint(jk, M['main'], jcol); jk['tris'] = 6000; parts.append(jk); bj = bvh_of(jk)
    ln = [(.125 - .245 * t, 1.37 - .37 * t) for t in np.linspace(0, 1, 30)]; vs = []     # cross-body harness with a steel slider
    for x, z in ln:
        for w, l in ((-.020, 0), (-.018, .007), (.018, .007), (.020, 0)): vs.append(front(bj, x + w * .83, z + w * .55, l)[0])
    o = face_out(from_data('strap', vs, [(i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j) for i in range(29) for j in range(3)]))
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    weights_like(jk, o); paint(o, M['white']); parts.append(o); q, nn = front(bj, .0, 1.18, .010); o = box('sl', (.056, .012, .034), (0, 0, 0), bev=.004); o.data.transform(Matrix.Translation(q) @ Matrix.Rotation(-.98, 4, 'Y')); weights_like(jk, o); paint(o, M['rim']); parts.append(o)
    for s in (1, -1): parts += shoulder(M, J, s)
    fore = dup(body, 'fore'); delete_faces(fore, lambda c, n, f: abs(c.x) > .22 and .872 < c.z < 1.14); displace(fore, lambda p, n: .004); paint(fore, M['suit']); parts.append(fore)
    gl = hand_mesh(body, J, wrist=.035, off=.0055); paint(gl, M['hide']); parts.append(gl)
    for s in (1, -1):
        a, b = V(J['elbow']), V(J['wrist']); d = (b - a).normalized(); d.x *= s
        for k, r, h in ((.16, .050, .030), (.42, .050, .024), (.66, .044, .024), (.9, .039, .03)):
            c = a.lerp(b, k); c.x *= s; o = ring_sheet('strap', 36, 6, lambda q, v: V((math.cos(q) * (r + .003 * math.sin(v * math.pi)), math.sin(q) * (r + .003 * math.sin(v * math.pi)) * 1.05, (v - .5) * h))); solidify(o, .005, 1); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M['white'] if k in (.42, .9) else M['strap']); parts.append(o)
    sa = sash('belt', body, .985, .05, .020, t=.005, folds=1); copy_weights(body, sa); paint(sa, M['suit']); parts.append(sa); kp = front(bvh_of(sa), 0, .985, .006)[0]; o = box('buckle', (.055, .014, .042), kp, bev=.005); rigid(o, 'hips'); paint(o, M['rim']); parts.append(o)
    def cord(pts, r, bones=None, P=None):                               # two strands, lime and white, twisted round each other
        sp = spline(pts, 90 if bones else 200); n = len(sp); acc = 0
        for k, m in enumerate(('cordA', 'cordB')):
            q = []
            for i, c in enumerate(sp): t = (sp[min(i + 1, n - 1)] - sp[max(i - 1, 0)]).normalized(); a0 = t.cross(V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))).normalized(); b0 = t.cross(a0); an = i / n * 2 * math.pi * (11 if bones else 30) + k * math.pi; q.append(c + (a0 * math.cos(an) + b0 * math.sin(an)) * r * .6)
            o = tube('cord', q, r, 8); chain_weights(o, bones, P, 'hips') if bones else copy_weights(body, o); paint(o, M[m]); parts.append(o)
    bb = bvh_of(sa); wr = [(lambda h, d: (h[0] if h[0] else d * .16) + d * .012)(bb.ray_cast(V((0, -.02, .972)) + d * .5, -d, .5), d) for d in (V((math.cos(a), math.sin(a), 0)) for a in np.linspace(-1.2, -1.2 + 2 * math.pi, 40))]; cord(wr, .0125)
    for ch in fl:
        P = [V(p) for p in ch['pts']]; of = wr[0] - P[0] + V((0, -.012, 0)); P = [p + V((0, of.y, 0)) for p in P]; bn = [f"{ch['name']}{i}" for i in range(3)]; cord(P, .0115, bn, P)
        o = tube('tassel', [P[-1] + V((0, 0, .012)), P[-1] - V((0, 0, .02)), P[-1] - V((0, 0, .055))], [.014, .019, .012], 12); rigid(o, bn[-1]); paint(o, M['cordA']); parts.append(o)
    o = sphere('kn', .027, wr[0] + V((0, -.012, 0)), 18, 12, (1.25, .8, 1)); rigid(o, 'hips'); paint(o, M['cordA']); parts.append(o)
    parts += both(lambda j, s: sneaker(j, dict(upper=M['main'], sole=M['rub'], trim=M['rub'], lace=M['rub'], n=0), hi=.13, big=1.02), J); bs = None
    for s in (1, -1):                                                   # the planet mark on the ankle
        m = Matrix.Translation(V((s * (J['ankle'][0] + .047), .052, .105))) @ Matrix.Rotation(s * math.pi / 2, 4, 'Y') @ Matrix.Rotation(s * math.pi / 2, 4, 'Z'); a = np.linspace(0, 2 * math.pi, 25)[:-1]
        for q in (sphere('em', .0105, seg=14, rings=8, scale=(1, 1, .45)), tube('em', [V((.021 * math.cos(x) * .91 - .006 * math.sin(x) * .41, .021 * math.cos(x) * .41 + .006 * math.sin(x) * .91, -.0045 * math.sin(x))) for x in np.r_[a, a[:1]]], .0016, 5, False), sphere('em', .003, (-.011, .0155, 0), 8, 6)): q.data.transform(m); rigid(q, 'foot.' + 'LR'[s < 0]); paint(q, M['rub']); parts.append(q)
    parts += scarf(M, tl) + helmet(M, C, R)
    budget(parts, 42000); bake_ao(parts, 40, .3, skip=('glow', 'glass'))
    if prev: eyes_for_studio(C, R); preview(prev, ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
