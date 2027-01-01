"""Musie: one huge soft plush from head to toe. Blush fur, a smooth oval face let into the hood, bead eyes, mitten paws, stubby legs. Nothing worn."""
from core import *
# silhouette of the body, feet to crown: height -> half width, half depth (metres)
ZS = [.165, .185, .23, .30, .39, .49, .61, .73, .84, .94, 1.04, 1.14, 1.25, 1.35, 1.44, 1.51, 1.56, 1.59, 1.60]
WS = [.22, .32, .410, .465, .492, .496, .480, .452, .428, .414, .410, .413, .412, .390, .338, .262, .176, .095, .0]
DS = [.18, .27, .350, .402, .430, .434, .412, .376, .344, .322, .314, .318, .318, .300, .260, .204, .138, .075, .0]
CY = [.0, .0, .0, -.008, -.018, -.026, -.026, -.018, -.008, .0, .0, .0, .0, .0, .0, .0, .0, .0, .0]                 # the belly leads, so the side view is round too
FZ, FW, FH = 1.236, .326, .246                                            # face window: centre height, half width, half height
def build(out, prev=None):
    import core; core.NOBAKE = True                                       # plush is drawn as real fur shells, not from baked maps
    reset(); J0 = dict(J_MALE); body = load_body('male')
    J = dict(J0, hips=(0, .01, .44), spine=(0, .01, .60), chest=(0, .0, .78), neck=(0, .0, .98), head=(0, .0, 1.06), top=(0, .0, 1.58), clav=(.14, .0, .93), shoulder=(.325, .0, .865), elbow=(.525, .0, .695), wrist=(.685, -.020, .550), hand=(.745, -.028, .490), hip=(.20, .0, .40), knee=(.210, -.012, .235), ankle=(.214, .03, .085), ball=(.216, -.07, .03), toe=(.217, -.13, .03))
    _, F = hands_to(body, J0, J, 1.2, .018, .011)
    M = {'fur': material('main_fur', hexc('#EDC3B5'), .95), 'face': material('face_rubber', hexc('#F9E0D6'), .52), 'eye': material('ink_glass', hexc('#0B0809'), .07), 'ink': material('mouth_void', (.01, .01, .01), 1)}
    rig = build_rig(J, fingers=F, chains=eye_bones({'eyeL': (.155, -.27, FZ), 'eyeR': (-.155, -.27, FZ), 'mouth': (0, -.29, FZ - .07)})); parts = []
    wd = lambda z: float(np.interp(z, ZS, WS)); dp = lambda z: float(np.interp(z, ZS, DS)); cy = lambda z: float(np.interp(z, ZS, CY))
    zz = [float(z) for z in np.interp(np.linspace(0, 1, 76), np.linspace(0, 1, len(ZS)), ZS)]
    def hull(a, v):
        z = zz[int(round(v * 75))]; c, s = math.cos(a), math.sin(a); q = lambda t: math.copysign(abs(t) ** .96, t); return V((q(c) * wd(z), cy(z) + q(s) * dp(z) * (1 + .05 * max(0, s) * math.exp(-((z - .36) / .13) ** 2)), z))
    b = ring_sheet('plush', 88, 76, hull); bm = bmesh.new(); bm.from_mesh(b.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(b.data); bm.free(); weld(b, .003); lm = [b]
    for s in (1, -1):
        m = lambda k: V((J[k][0] * s, J[k][1], J[k][2])); sh, el, wr, ha = m('shoulder'), m('elbow'), m('wrist'), m('hand'); d = (ha - wr).normalized(); nrm = V((-d.z * s, 0, d.x * s)) * s
        lm.append(tube('arm', spline([V((s * .14, 0, .90)), sh, el, wr, ha, ha + d * .095], 30), list(np.interp(np.linspace(0, 1, 30), [0, .2, .42, .62, .78, .88, .96, 1], [.15, .165, .142, .124, .112, .118, .092, .020])), 30))
        th = sphere('th', 1, seg=22, rings=16); tb = ha + V((-s * .020, -.070, .060)); xform(th, lambda q: tb + V((q.x * .050, q.y * .060, q.z * .060))); lm.append(th)
        cx = J['ankle'][0] * s; leg = ring_sheet('leg', 44, 26, lambda a, v: V((cx + math.cos(a) * float(np.interp(v * .36, [0, .010, .032, .085, .2, .36], [.108, .134, .152, .158, .158, .165])), .0 + math.sin(a) * float(np.interp(v * .36, [0, .010, .032, .085, .2, .36], [.116, .144, .164, .172, .172, .18])), v * .36)))
        bm = bmesh.new(); bm.from_mesh(leg.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(leg.data); bm.free(); lm.append(leg)
    for o in lm: face_out(o)
    b = join('plush', lm); remesh(b, .016); smooth_mod(b, .6, 6); displace(b, lambda p, n: .026); remesh(b, .018); smooth_mod(b, .6, 8); displace(b, lambda p, n: -.026 + .005 * fbm(p, 4)); smooth_mod(b, .6, 5)
    xform(b, lambda p: V((p.x, p.y, max(p.z, .0)))); raw = dup(b, 'raw'); B = bvh_of(raw)
    # the face is a smooth shield set into the hood; the fur rolls up around it like a soft collar
    def win(x, z): w = (z - FZ) / FH; u = x / (FW * (1 - .10 * max(0, w) + .01 * max(0, -w))); e = 2.35 if w > 0 else 2.95; return (abs(u) ** e + abs(w) ** e) ** (1 / e)
    def rim(p, n):
        if p.y > -.02: return 0
        r = win(p.x, p.z); return -.052 * float(smoothstep(.995, .90, r)) + .006 * math.exp(-((r - 1.08) / .09) ** 2)
    subsurf(b, 1); displace(b, rim); decimate(b, .30)
    NM = ['hips', 'spine', 'chest', 'neck', 'head']
    LT, DK = V(hexc('#EDC3B5')), V(hexc('#D39F8E')); rel = lambda c: tuple(c[i] / LT[i] for i in range(3))
    def fc(p, n): k = float(smoothstep(.45, .15, p.z)) * .55 + .30 * math.exp(-((win(p.x, p.z) - 1.0) / .04) ** 2) * (1 if p.y < 0 else 0); return rel(LT.lerp(DK, min(1, k)) * (1 + .07 * fbm(p, 7)))
    P = co(b); nm = NM + [f'{k}.{L}' for L in 'LR' for k in ('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot')]; W = np.zeros((len(P), len(nm))); zc = [.38, .55, .72, .86, .99]; ix = {n: i for i, n in enumerate(nm)}
    for i, p in enumerate(P):
        x, y, z = p; L = 'L' if x > 0 else 'R'; q = V((abs(x), y, z)); tw = np.interp(z, zc, np.arange(5)); k = int(min(3, tw)); W[i, k] = 1 - (tw - k); W[i, k + 1] = tw - k
        zz_ = max(.30, min(1.5, z)); out_ = (math.hypot(x / wd(zz_), (y - cy(zz_)) / max(.05, dp(zz_))) - 1) * wd(zz_); sh, el, wr, ha = (V(J[k_]) for k_ in ('shoulder', 'elbow', 'wrist', 'hand'))
        ar = float(smoothstep(-.055, .085, out_)) * float(smoothstep(.24, .34, abs(x))) * float(smoothstep(1.12, .98, z)) * float(smoothstep(.27, .36, z))
        if ar > 0:                                                        # only what hugs the arm itself moves with it, so the flank stays put when a paw goes up
            def seg(a_, b_): e = b_ - a_; return (q - a_ - e * max(0, min(1, (q - a_).dot(e) / e.dot(e)))).length
            ar *= float(smoothstep(.235, .150, min(seg(sh, el), seg(el, wr), seg(wr, ha + (ha - wr) * 1.5))))
        if ar > 0:
            t1 = ((el - sh).normalized() + (wr - el).normalized()).normalized(); f1 = float(smoothstep(-.08, .08, (q - el).dot(t1))); f2 = float(smoothstep(-.05, .05, (q - wr).dot((ha - wr).normalized()))); W[i] *= 1 - ar; W[i, ix['uarm.' + L]] += ar * (1 - f1); W[i, ix['farm.' + L]] += ar * f1 * (1 - f2); W[i, ix['hand.' + L]] += ar * f1 * f2
        lg = float(smoothstep(.34, .17, z)) * float(smoothstep(.0, .09, abs(x))) * (1 - ar)
        if lg > 0: g1 = float(smoothstep(.27, .17, z)); g2 = float(smoothstep(.15, .05, z)); W[i] *= 1 - lg; W[i, ix['thigh.' + L]] += lg * (1 - g1); W[i, ix['shin.' + L]] += lg * g1 * (1 - g2); W[i, ix['foot.' + L]] += lg * g1 * g2
    set_weights(b, nm, W, smooth=5); paint(b, M['fur'], fc); parts.append(b); b['tris'] = 13000                       # every fur shell draws this mesh again: 13k strays under 1 mm from the 35k one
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
    o = face_out(line_on('mouth', BF, [(.047 * t, 1.157 + .023 * abs(t) ** 2.0) for t in np.linspace(-1, 1, 15)], .0058, .0045, 10)); rigid(o, 'mouth0'); paint(o, M['ink']); parts.append(o)
    budget(parts, 40000); bake_ao(parts, 40, .22, strength=.7)
    if prev: preview(prev, ((0, .85, 4.6, None), (28, 1.0, 4.4, None), (-25, 1.2, 2.4, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
