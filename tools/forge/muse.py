"""Musie: one huge soft plush from head to toe. Blush fur, a smooth oval face let into the hood, bead eyes, mitten paws, stubby legs. A violet fighter's belt is the only thing worn."""
from core import *
# silhouette of the body, feet to crown: height -> half width, half depth (metres)
ZS = [.165, .19, .24, .32, .48, .64, .78, .92, 1.06, 1.18, 1.31, 1.40, 1.47, 1.525, 1.565, 1.59, 1.60]
WS = [.25, .335, .388, .420, .438, .430, .418, .408, .410, .410, .392, .350, .296, .232, .160, .085, .0]
DS = [.20, .275, .318, .342, .352, .338, .318, .302, .298, .298, .288, .262, .226, .180, .126, .068, .0]
FZ, FW, FH = 1.236, .326, .246                                            # face window: centre height, half width, half height
def build(out, prev=None):
    reset(); J0 = dict(J_MALE); body = load_body('male')
    J = dict(J0, hips=(0, .01, .44), spine=(0, .01, .60), chest=(0, .0, .78), neck=(0, .0, .98), head=(0, .0, 1.06), top=(0, .0, 1.58), clav=(.14, .0, .93), shoulder=(.345, .0, .90), elbow=(.455, .0, .67), wrist=(.535, -.035, .45), hand=(.56, -.055, .36), hip=(.19, .0, .40), knee=(.198, -.012, .235), ankle=(.202, .03, .085), ball=(.204, -.07, .03), toe=(.205, -.13, .03))
    _, F = hands_to(body, J0, J, 1.2, .018, .011)
    M = {'fur': material('main_fur', hexc('#EDC3B5'), .95), 'face': material('face_rubber', hexc('#F9E0D6'), .52), 'eye': material('ink_glass', hexc('#0B0809'), .07), 'ink': material('mouth_void', (.01, .01, .01), 1), 'belt': material('accent_satin', hexc('#5B35C2'), .42), 'gold': material('gold_metal', hexc('#F0B73C'), .22, 1)}
    be = [dict(name=f'sash{s}', parent='hips', pts=[(x * .03, -.385, .50), (x * .075, -.405, .39), (x * .10, -.40, .28)]) for s, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=be + eye_bones({'eyeL': (.155, -.27, FZ), 'eyeR': (-.155, -.27, FZ), 'mouth': (0, -.29, FZ - .07)})); parts = []
    wd = lambda z: float(np.interp(z, ZS, WS)); dp = lambda z: float(np.interp(z, ZS, DS))
    zz = [float(z) for z in np.interp(np.linspace(0, 1, 76), np.linspace(0, 1, len(ZS)), ZS)]
    def hull(a, v):
        z = zz[int(round(v * 75))]; c, s = math.cos(a), math.sin(a); q = lambda t: math.copysign(abs(t) ** .88, t); return V((q(c) * wd(z), q(s) * dp(z), z))
    b = ring_sheet('plush', 88, 76, hull); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(b.data); bm.free(); weld(b, .003); remesh(b, .022); smooth_mod(b, .6, 10); displace(b, lambda p, n: .006 * fbm(p, 4)); raw = dup(b, 'raw'); B = bvh_of(raw)
    # the face is a smooth shield set into the hood; the fur rolls up around it like a soft collar
    def win(x, z): u, w = x / (FW * (1 - .07 * max(0, (z - FZ) / FH))), (z - FZ) / FH; return (abs(u) ** 2.55 + abs(w) ** 2.45) ** (1 / 2.5)
    def rim(p, n):
        if p.y > -.02: return 0
        r = win(p.x, p.z); return -.052 * float(smoothstep(.995, .90, r)) + .006 * math.exp(-((r - 1.08) / .09) ** 2)
    subsurf(b, 1); displace(b, rim); decimate(b, .30)
    NM = ['hips', 'spine', 'chest', 'neck', 'head']
    def zw(o, sm=0):
        z = co(o)[:, 2]; c = [.40, .58, .76, .94, 1.08]; W = np.zeros((len(z), 5))
        for i in range(5): l = c[i - 1] if i else -9; r = c[i + 1] if i < 4 else 99; W[:, i] = np.where(z < c[i], np.clip((z - l) / (c[i] - l), 0, 1) if i else 1, np.clip((r - z) / (r - c[i]), 0, 1) if i < 4 else 1)
        return set_weights(o, NM, W, smooth=sm)
    LT, DK = V(hexc('#EDC3B5')), V(hexc('#D39F8E')); rel = lambda c: tuple(c[i] / LT[i] for i in range(3))
    def fc(p, n): k = float(smoothstep(.45, .15, p.z)) * .55 + .30 * math.exp(-((win(p.x, p.z) - 1.0) / .04) ** 2) * (1 if p.y < 0 else 0); return rel(LT.lerp(DK, min(1, k)) * (1 + .07 * fbm(p, 7)))
    zw(b); paint(b, M['fur'], fc); parts.append(b)
    # arms end in mittens with a small thumb; legs are short pillars whose tops hide inside the belly
    for s, L in ((1, 'L'), (-1, 'R')):
        m = lambda k: V((J[k][0] * s, J[k][1], J[k][2])); sh, el, wr, ha = m('shoulder'), m('elbow'), m('wrist'), m('hand'); d = (ha - wr).normalized(); tip = ha + d * .085
        pts = spline([sh + V((-s * .10, 0, .045)), sh, el, wr, ha, tip], 26); o = tube('arm', pts, list(np.interp(np.linspace(0, 1, 26), [0, .15, .35, .6, .74, .86, .95, 1], [.110, .124, .120, .104, .098, .100, .078, .018])), 26, flat=(1, 1))
        th = sphere('th', 1, seg=20, rings=14); tb = ha + V((-s * .055, -.065, .020)); xform(th, lambda q: tb + V((q.x * .046, q.y * .050, q.z * .060))); o = join('arm', [o, th]); remesh(o, .017); smooth_mod(o, .6, 7); decimate(o, .55)
        P = co(o); ax = [sh, el, wr]; bn = [f'uarm.{L}', f'farm.{L}', f'hand.{L}', 'chest']; W = np.zeros((len(P), 4))
        for i, p in enumerate(P):
            p = V(p); k1 = (p - el).dot(((el - sh).normalized() + (wr - el).normalized()).normalized()); k2 = (p - wr).dot(d); f1, f2 = float(smoothstep(-.07, .07, k1)), float(smoothstep(-.05, .05, k2)); c0 = float(smoothstep(.0, -.10, (p - sh).dot((el - sh).normalized()))) * .6; W[i] = ((1 - f1) * (1 - c0), f1 * (1 - f2), f1 * f2, (1 - f1) * c0)
        set_weights(o, bn, W, smooth=2); paint(o, M['fur'], lambda p, n: rel(LT.lerp(DK, .30 * float(smoothstep(.42, .28, p.z))) * (1 + .07 * fbm(p, 7)))); parts.append(o)
        hp, kn, an = m('hip'), m('knee'), m('ankle'); lz = np.linspace(0, 1, 30)
        def leg(a, v): z = .46 * v; r = float(np.interp(z, [0, .012, .035, .09, .18, .30, .40, .46], [.092, .118, .134, .138, .136, .142, .130, .06])); cx = an.x + (hp.x - an.x) * v; return V((cx + math.cos(a) * r * 1.0, -.012 * (1 - v) + math.sin(a) * r * 1.06, z))
        o = ring_sheet('leg', 44, 30, leg); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); face_out(o); P = co(o); z = P[:, 2]; f1, f2 = np.clip((.30 - z) / .13, 0, 1), np.clip((.125 - z) / .07, 0, 1)
        set_weights(o, [f'thigh.{L}', f'shin.{L}', f'foot.{L}'], np.stack([1 - f1, f1 * (1 - f2), f1 * f2], 1), smooth=1); paint(o, M['fur'], lambda p, n: rel(LT.lerp(DK, .35 + .35 * float(smoothstep(.10, .0, p.z))) * (1 + .07 * fbm(p, 7)))); parts.append(o)
    # the smooth face, with cheeks blushed into the surface
    n, rg = 72, 26; vs = []; SK, BL, ED = V(hexc('#F9E0D6')), V(hexc('#EE8F8C')), V(hexc('#E8B9AA'))
    for r in range(rg + 1):
        k = r / rg
        for i in range(n):
            a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); R = 1 / max(1e-6, win(c * .1, FZ + s * .1)) * .1; x, z = c * R * k * 1.03, FZ + s * R * k * 1.03; q = front(B, x, z)[0]; vs.append(q + V((0, -.014 + .040 * k ** 7, 0)))
    o = face_out(weld(from_data('face', vs, [(r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i) for r in range(rg) for i in range(n)]), .0004))
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    smooth_mod(o, .5, 3); relf = lambda c: tuple(c[i] / SK[i] for i in range(3))
    def skin(p, nn): e = float(smoothstep(.80, 1.0, win(p.x, p.z))); bl = math.exp(-((abs(p.x) - .168) / .046) ** 2 - ((p.z - 1.163) / .034) ** 2); return relf(SK.lerp(ED, .8 * e).lerp(BL, .78 * bl))
    rigid(o, 'head'); paint(o, M['face'], skin); parts.append(o); BF = bvh_of(o)
    for s in (1, -1):
        p0, n0 = front(BF, s * .155, FZ, 0); bn = 'eyeL0' if s > 0 else 'eyeR0'; Q = n0.to_track_quat('Z', 'Y').to_matrix(); o = sphere('eye', 1, seg=32, rings=24); xform(o, lambda q: p0 + Q @ V((q.x * .034, q.y * .037, q.z * .016))); rigid(o, bn); paint(o, M['eye']); parts.append(o)
        o = sphere('glint', 1, seg=14, rings=10); g0 = p0 + Q @ V((-.007, .015, .0135)); xform(o, lambda q: g0 + Q @ V((q.x * .0085, q.y * .0085, q.z * .0035))); rigid(o, bn); paint(o, M['face'], color=(1.1, 1.25, 1.35)); parts.append(o)
    o = line_on('mouth', BF, [(.047 * t, 1.157 + .023 * abs(t) ** 2.0) for t in np.linspace(-1, 1, 15)], .0058, .0045, 10); rigid(o, 'mouth0'); paint(o, M['ink']); parts.append(o)
    # fighter's belt
    def around(z, lift): r = [B.ray_cast(V((math.cos(a), math.sin(a), 0)) * 1.2 + V((0, 0, z)), -V((math.cos(a), math.sin(a), 0)), 1.2)[0] + V((math.cos(a), math.sin(a), 0)) * lift for a in np.linspace(0, 2 * math.pi, 97)[:-1]]; k = np.array(r); return [V((k[i - 2] + k[i - 1] + k[i] * 2 + k[(i + 1) % 96] + k[(i + 2) % 96]) / 6) for i in range(96)]
    rr = [around(z, l) for z, l in ((.452, .030), (.462, .040), (.490, .043), (.518, .040), (.528, .030))]; o = from_data('belt', [p for r in rr for p in r], [(j * 96 + i, j * 96 + (i + 1) % 96, (j + 1) * 96 + (i + 1) % 96, (j + 1) * 96 + i) for j in range(4) for i in range(96)]); solidify(o, .012, 1); set_weights(o, ['hips', 'spine'], np.tile([.8, .2], (len(o.data.vertices), 1))); paint(o, M['belt'], lambda p, n: [.95 + .1 * fbm(p, 14)] * 3); parts.append(o)
    c = V(rr[2][72]) + V((0, -.014, 0)); o = cyl('medal', .056, .020, c, (math.pi / 2, 0, 0), 36, .004); rigid(o, 'hips'); paint(o, M['gold']); parts.append(o)
    sv = [V((math.sin(i * math.pi / 5) * (.040 if i % 2 == 0 else .018), 0, math.cos(i * math.pi / 5) * (.040 if i % 2 == 0 else .018))) for i in range(10)]; o = from_data('star', [c + p + V((0, -.011, 0)) for p in sv] + [c + V((0, -.021, 0))], [(i, (i + 1) % 10, 10) for i in range(10)], False)
    if normals(o)[10][1] > 0: o.data.flip_normals()
    rigid(o, 'hips'); paint(o, M['belt'], color=(1.5, 1.4, 1.5)); parts.append(o)
    for ch in be: parts.append(ribbon('end', ch, .034, .042, M['belt'], .010, 24, 8, .006, base='hips'))
    budget(parts, 40000); bake_ao(parts, 40, .22, strength=.7)
    if prev: preview(prev, ((0, .85, 4.6, None), (28, 1.0, 4.4, None), (-25, 1.2, 2.4, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
