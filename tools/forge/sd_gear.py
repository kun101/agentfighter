"""Seekdeep's gear: torn navy trousers, knee caps, shin armour, ankle joints, champion's belt (our own sign: whale flukes over two bars), hemp rope with its knot, hip guards of leather scales. The harness is in sd_harness. Final height (legs already short)."""
import plates as A
from plates import Pipe, Flat, On, plate, hull, sleeve, bolt, lamp, groove, panel, over, pair, merge, mark
from sd_kit import *
ST, LE, BR, CY, HOT = '#7C8288', '#2A2220', '#4A3A2A', '#16C9DC', '#D9FFFF'
H3 = lambda h: np.array(hexc(h)); mix = lambda a, b, k: a + (b - a) * np.asarray(k)[:, None]; G_ = lambda z: z - DROP
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
HI, KN, AN = [np.array(J[k]) for k in ('hip', 'knee', 'ankle')]
# ---------------------------------------------------------------- trousers
def pants_f(P):
    Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); d = ell(Q, (0, -.002, G_(.93)), (.192, .158, .135), 2.5); d = smin(d, cap(Q, HI + (.012, .006, -.01), KN + (0, .012, .035), .118, .104), .05); d = smin(d, ell(Q, HI + (.030, .060, -.02), (.10, .09, .12), 2.), .05)
    d = smin(d, cap(Q, KN + (0, .010, .03), KN + (AN - KN) * .20 + (0, .012, 0), .101, .088), .03); u = unit(AN - KN); d = smax(d, (Q - (KN + (AN - KN) * .30)) @ u, .02); return smax(d, P[:, 2] - G_(1.0), .01)
# tears: centre (on the side with sign s), tilt, half length, half width
TEARS = [(1, .40, 62, .064, .0200, 8), (1, .60, 104, .044, .0150, 58), (1, .66, 30, .040, .0130, 20), (-1, .36, 56, .062, .0190, -6), (-1, .60, 74, .062, .0170, 34), (-1, .62, 112, .040, .0130, 66)]      # side, place hip..knee, angle round the thigh (0 outside, 90 front), length, width, tilt
def tears(P):
    """Distance into the tears (<1 inside), and how ragged the rim is there."""
    best = np.full(len(P), 9.)
    for s, t, an, hl, hw, tilt in TEARS:
        S = Pipe(HI, KN, .115, side=1); c, n = S.at(an, t * S.L); c, n = np.array(c), np.array(n); a = unit(np.cross(n, KN - HI)); b = np.cross(n, a); q = P * (s, 1, 1) - c; x, y = q @ a, q @ b; cs, sn = math.cos(tilt * D2R), math.sin(tilt * D2R); x, y = x * cs + y * sn, y * cs - x * sn; lens = np.sqrt(np.clip(1 - (x / hl) ** 2, .0, 1)); rag = .0030 * np.sin(x * 900 + 3 * np.sin(x * 330)) + .0016 * np.sin(x * 2100)
        d = np.where(np.abs(x) < hl, (np.abs(y) + rag) / (hw * lens ** 1.3 + 1e-4), 9.); d = np.where((q @ n > -.06) & (P[:, 0] * s > 0), d, 9.); best = np.minimum(best, d)
    return best
def pants_h(P, N):
    Q = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); u = unit(KN - HI); al = (Q - HI) @ u; L = np.linalg.norm(KN - HI); ang = np.arctan2(-(Q[:, 1] - HI[1]), Q[:, 0] - HI[0]); wv = vnoise(P, 11, 3); S = np.sign(P[:, 0]); h = np.zeros(len(P))
    f = np.sin((al * 62 + 1.5 * np.sin(ang * 1.5 + S) + 1.9 * wv + S)); h += .0075 * ss(.15, 1, f) * ss(L * .55, L * .86, al) * ss(L * 1.42, L * 1.0, al)                                                                                          # cloth heaped over the knee guard
    g = np.sin((Q[:, 0] * .8 + (P[:, 2] - G_(.80)) * 1.1) * 75 + 2.4 * wv); h += .0065 * ss(.1, 1, g) * ss(.15, .03, Q[:, 0]) * ss(.2, .8, -N[:, 1]) * ss(G_(.66), G_(.76), P[:, 2]); g = np.sin((al * 1.0 - (ang - 1.2) * .035) * 48 + 2.6 * vnoise(P, 8, 9)); h += .0045 * ss(.2, 1, g) * ss(L * .1, L * .35, al) * ss(L * .8, L * .5, al)
    h += .0022 * vnoise(P, 22, 4) + .0010 * vnoise(P, 60, 5); t = tears(P); h += -.0085 * ss(1.05, .92, t) + .0034 * bell(t - 1.25, .22); return h
def pants_paint(pos, C, R, px):
    P = pos
    for _ in range(2): d0 = pants_f(P); gr = np.stack([pants_f(P + np.eye(3)[i] * .003) - d0 for i in range(3)], 1); P = P - gr / np.maximum(np.linalg.norm(gr, axis=1, keepdims=True), 1e-9) * np.clip(d0, -.02, .02)[:, None]       # onto the true cloth under the coarse game mesh
    n = len(P); w = fog(P, 26, 31); f = fog(P, 90, 33, 2); c = np.tile(H3('#212C45'), (n, 1)); c = mix(c, H3('#384864'), ss(-.2, .8, w) * .55); c = mix(c, H3('#111726'), ss(.1, .8, -w) * .6); dirt = ss(.25, .7, fog(P, 14, 37) + .25 * f) * ss(G_(.86), G_(.70), P[:, 2]); c = mix(c, H3('#5A4B38'), dirt * .55); c *= (1 + .16 * f)[:, None]
    q = P * 1.; tw = np.sin((q[:, 0] + q[:, 2] * 1.0 + q[:, 1] * .6) * 2 * math.pi / .0026); h = .00008 * tw * (px < .0013); c *= (1 + .035 * tw * (px < .0013))[:, None]; t = tears(P); i = ss(1.02, .90, t); sk = mix(np.tile(H3('#9A8377'), (n, 1)), H3('#6E5A58'), ss(-.2, .8, f)); sk = mix(sk, H3('#2A2030'), ss(.55, 1., t) * .8); c = mix(c, sk, i)
    fr = ss(1.0, 1.10, t) * ss(1.65, 1.3, t); th = (np.sin(P @ np.array((1100., 700., 300.))) > .1); c = mix(c, np.where(th[:, None], H3('#5E7BA0'), H3('#26365A')), fr * .8); h = h + fr * th * .0004; seam = bell(np.abs(P[:, 0]), .0011) * (P[:, 2] > G_(.79)); h -= seam * .0008; c *= (1 - .5 * seam)[:, None]; return np.clip(c, .004, .6), np.where(i > .5, .5, .82 - .05 * dirt), h
def trousers(x):
    h = .0055 if fine() < .006 else .008; lo, hi = np.array((-.32, -.22, AN[2] + .06)), np.array((.32, .22, G_(1.02))); n = np.ceil((hi - lo) / h).astype(int); g = np.stack(np.meshgrid(*[np.arange(k + 1) for k in n], indexing='ij'), -1).reshape(-1, 3); P, Q = net(pants_f(lo + g * h).reshape(n + 1).astype(np.float32), lo, h); o = quick('trousers_hi', P, Q); delete_faces(o, lambda c, n_, f: c.z < G_(.985)); P, N = co(o), normals(o); set_co(o, P + N * pants_h(P, N)[:, None]); m = x.M['pants']; q = dup(o, 'trousers'); mod(q, 'TRIANGULATE'); mod(q, 'DECIMATE', ratio=3000 / len(q.data.polygons))
    for k in (o, q): paint(k, m)
    pair(q, o); q['nocull'] = 1; P = co(q); S = P[:, 0] > 0; Q_ = np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1); u = unit(KN - HI); al = (Q_ - HI) @ u; th = ss(-.07, .06, al + .25 * (Q_[:, 0] - .1)) * ss(.0, .05, Q_[:, 0]); sh = ss(-.04, .05, (Q_ - KN) @ unit(unit(KN - HI) + unit(AN - KN))) ; W = np.stack([1 - th, th * (1 - sh) * S, th * (1 - sh) * ~S, th * sh * S, th * sh * ~S], 1); e = graph(q); deg = np.bincount(e.ravel(), minlength=len(W))[:, None] + 1
    for _ in range(3): B_ = W.copy(); np.add.at(B_, e[:, 0], W[e[:, 1]]); np.add.at(B_, e[:, 1], W[e[:, 0]]); W = B_ / deg
    set_weights(q, ['hips', 'thigh.L', 'thigh.R', 'shin.L', 'shin.R'], W); return [q]
def fine(): return float(os.environ.get('FINE', .0045))
# ---------------------------------------------------------------- leg armour (left leg; the right one is its mirror image)
def enamel(on, ol, col, rough=.34, metal=.35, d=.0016, rim='#B9C2C4', r=.0056):
    """A large field of worn blue enamel. Like plates.panel(), but with thick dots: the thin model cuts the corner of a curved plate by a few millimetres and small dots would miss it."""
    k = np.array(on.k); Q = A._inset(np.array(ol, float) * k, 0.); c = Q.mean(0); Q = c + (Q - c) * (1 - r * .8 / np.linalg.norm(Q - c, axis=1, keepdims=True)); lo, hi = Q.min(0), Q.max(0); g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], .0022), np.arange(lo[1], hi[1], .0022)), -1).reshape(-1, 2); g = g[A._inside(g, Q)]
    c0 = np.array(hexc(col)); q = [tuple(on.at(u, v, o_)[0]) for o_ in (-.0065, 0, .0055) for u, v in g / k]; n = vnoise(np.array(q), 46, 77) if len(q) else []; lv = np.digitize(n, (-.35, 0., .35))
    for i, f in enumerate((.70, .92, 1.12, 1.4)):
        if (lv == i).any(): A.MARKS['fill'].append((np.array(q, np.float32)[lv == i], r, c0 * f, 1., rough, metal, d))
    mark('worn', [on.at(u, v, 0)[0] for u, v in A._walk(on, ol, .0011, True)], .0013, rim, .9)
def leg(x):
    M = x.M; st, le = M['steel'], M['strap']; L = float(np.linalg.norm(AN - KN)); S = Pipe(KN, AN, [.100, .102, .092, .084, .084], side=1); P = []; b = 'shin.L'; C = 68                                     # C: the angle the shin looks to
    P.append(sleeve(S, L * .16, L * .97, -.008, le, b, col='#20283C', th=.004, seg=14, rows=3, edge=0, name='legsleeve'))
    for a, w, o in ((.20, .040, .002), (.42, .030, .003), (.62, .030, .003), (.80, .026, .002)): P.append(sleeve(S, L * a, L * a + w, [o, o + .003, o], le, b, col=BR if a != .42 else '#2A3550', th=.004, seg=14, rows=2, lips=(L * a + .003, L * a + w - .003), lip=.0012, edge=.5, rim='#8A6A48', name='legstrap'))
    v = lambda t: L * t; BLU = '#1C5068'
    # main plate: a keel down the middle, V-cut under the knee, steel frame round two blue enamel faces; beside it a long cheek plate on either side
    keel = lambda u, w: .026 * max(0, 1 - abs(u - C) / 62) + .010 * ss(.62, 1., w / L) + .006 * ss(.30, .05, w / L)
    for s in (1, -1):
        ck = [(46, .12), (74, .05), (98, .12), (104, .30), (92, .48), (90, .66), (100, .84), (88, .97), (48, .93), (36, .55)]; o = plate(S, [(C + s * a, v(t)) for a, t in ck], st, b, col=ST, th=.008, lift=.0045, bev=.0026, edge=1., shape=lambda u, w: .008, lstep=.040, step=.006, name='shincheek'); P.append(o); on = over(o); enamel(on, [(C + s * a, v(t)) for a, t in ((58, .17), (74, .11), (92, .17), (97, .31), (86, .47), (84, .67), (93, .83), (85, .91), (56, .88))], BLU); [bolt(on, C + s * a, v(t), .0040, st, col='#9AA0A4', host=o, h=.0022) for a, t in ((86, .145), (91, .875))]
    ol = [(0, .24), (26, .15), (48, .04), (60, .09), (59, .24), (46, .36), (42, .58), (47, .78), (58, .92), (52, 1.00), (22, .965), (0, 1.03)]; ol = [(C + a, v(t)) for a, t in ol] + [(C - a, v(t)) for a, t in ol[-2:0:-1]]
    o = plate(S, ol, st, b, col=ST, th=.011, lift=.010, bev=.0036, edge=1., shape=keel, lstep=.034, step=.006, name='shinplate'); P.append(o); on = over(o)
    for s in (1, -1): enamel(on, [(C + s * a, v(t)) for a, t in ((3, .36), (20, .29), (36, .25), (39, .38), (34, .58), (38, .78), (45, .88), (22, .88), (3, .935))], BLU); bolt(on, C + s * 50, v(.145), .0115, st, col='#8D9397', host=o, h=.0045); [bolt(on, C + s * a, v(t), .0036, st, col='#9AA0A4', host=o, h=.002) for a, t in ((49, .945), (12, .935))]
    groove(on, [(C, v(.30)), (C, v(.97))], .0014, .0006, lift=0)
    ad = unit(AN - KN); ou = np.cross((0, -1., 0), ad); ou = ou if ou[0] > 0 else -ou; P.append(A.ring_joint(AN + ou * .068 + np.array((0, .030, .012)), ou + np.array((0, .15, 0)), .030, b, (st, M['glove'], st), ('#6C7276', '#0C0E0F', '#8D9397'), h=.016))
    # knee cap: a bevelled shield, standing out in the middle
    f = unit(np.array((math.sin((90 - C) * D2R), -math.cos((90 - C) * D2R), .10))); r = unit(np.cross(f, (0, 0, 1))); r = r if r[0] > 0 else -r; u = np.cross(r, f); u = u if u[2] > 0 else -u; c = KN + f * .112 + np.array((0, 0, .026)); k = lambda x_, y_, z_: tuple(c + r * x_ + u * y_ + f * z_)
    rim = [(-.056, .086), (.056, .086), (.084, .012), (.040, -.086), (-.040, -.086), (-.084, .012)]; top = [(a * .56, b_ * .56) for a, b_ in rim]; bk = lambda x_, y_: -.030
    o = hull([k(a, b_, bk(a, b_)) for a, b_ in rim] + [k(a, b_, bk(a, b_) + .012) for a, b_ in rim] + [k(a, b_, .020) for a, b_ in top], st, b, col=ST, bev=.0035, edge=1., name='kneecap'); P.append(o); bv = A.bvh_of(bpy.data.objects[o['hi']])
    class K(On):
        k = (1., 1.)
        def p(s, a, b_): o_ = V(k(a, b_, .1)); h = bv.ray_cast(o_, -V(f)); return h[0] if h[0] is not None else V(k(a, b_, 0))
        def out(s, a, b_): return V(f)
    K = K(); [bolt(K, a, b_, .0075, st, col='#9AA0A4', host=o, h=.0035) for a, b_ in ((.060, .050), (-.060, .050), (.050, -.034), (-.050, -.034))]; groove(K, [(-.022, -.070), (-.016, -.038), (.016, -.038), (.022, -.070)], .0026, .0012); groove(K, [(a * .90, b_ * .90) for a, b_ in rim], .0018, .0008, closed=True)
    return P
# ---------------------------------------------------------------- belt
class Oval(On):
    """Round the waist: u degrees (0 front, 90 his left), v real height."""
    def __init__(s, rx, rf, rb, z, e=2.25, y=.004): s.q = rx, rf, rb, z, e, y; s.k = (.19 * D2R, 1.)
    def p(s, u, v):
        rx, rf, rb, z, e, y = s.q; g = lambda r: float(np.interp(v, z, r)); a = u * D2R; sn, cs = math.sin(a), math.cos(a); ry = g(rf) if cs > 0 else g(rb); r = ((abs(sn) / g(rx)) ** e + (abs(cs) / ry) ** e) ** (-1 / e); return V((sn * r, y - cs * r, v))
    def out(s, u, v): return V((math.sin(u * D2R), -math.cos(u * D2R), 0))
def flukes():
    h = [(0, .0125), (.010, .0205), (.024, .0275), (.0385, .0270), (.0345, .0155), (.0240, .0040), (.0125, -.0050), (.0078, -.0150), (.0075, -.0235)]; return h + [(-a, b) for a, b in h[::-1][:-1]]
def belt(x):
    M = x.M; st, le, gl = M['steel'], M['belt'], M['glow']; z = lambda q: G_(q); zs = [z(.90), z(.96), z(1.02), z(1.10)]; W = Oval([.214, .212, .208, .204], [.190, .188, .184, .180], [.178, .176, .172, .170], zs); P = []; b = 'hips'; fr = lambda u: math.exp(-(((u + 180) % 360 - 180) / 34) ** 4); lo_ = lambda u: z(.938 - .022 * fr(u)); hi_ = lambda u: z(1.052 + .030 * fr(u))
    def ring(n, m, fancy):
        def f(a, t): u = a / D2R; v = lo_(u) + (hi_(u) - lo_(u)) * t; e = min(t, 1 - t) * (hi_(u) - lo_(u)); q = W.at(u, v)[0]; n_ = V((math.sin(a), -math.cos(a), 0)); return q + n_ * ((.0035 * math.exp(-((e - .005) / .0035) ** 2) + .003 * ss(0, .003, e) - .0018 * math.exp(-((e - .0115) / .0014) ** 2) + .002 * ss(.012, .03, e)) if fancy else .003)
        return solidify(ring_sheet('belt', n, m, f), .009, -1)
    lo, hi = ring(40, 3, 0), ring(200, 60, 1); [A._paint(o, le, '#241E1D') for o in (lo, hi)]; lo = face_out(lo); pair(lo, hi); rigid(lo, b); P.append(lo)
    for e in (.0115,):
        for w in (0, 1):
            for u in np.arange(0, 360, 2.1): v = lo_(u) + e if w == 0 else hi_(u) - e; v2 = lo_(u + 1.2) + e if w == 0 else hi_(u + 1.2) - e; q = [W.at(u + (1.2 * i / 4), v + (v2 - v) * i / 4, .005)[0] for i in range(5)]; mark('fill', q, .0008, '#8C7453', .9, .8, 0, -.0004)
    F = Flat((0, -.2065, z(1.000)), (1, 0, 0), (0, 0, 1), dome=lambda a, c: -2.2 * a * a); ol = [(-.100, .034), (-.056, .080), (.056, .080), (.100, .034), (.100, -.038), (.060, -.083), (-.060, -.083), (-.100, -.038)]; o = plate(F, ol, st, b, col=ST, th=.016, lift=-.002, bev=.004, edge=1., sink=.020, lstep=.05, name='buckle'); P.append(o); on = over(o); ins = [(a * .90, c * .89) for a, c in ol]; groove(on, ins, .0022, .0014, closed=True)
    for a in range(0, 360, 30): r = .0745; (abs(math.cos(a * D2R) * r) < .09) and bolt(on, r * math.cos((a + 15) * D2R) * 1.08, r * math.sin((a + 15) * D2R) * .98, .0052, st, col='#9AA0A4', host=o, h=.0032)
    c = F.at(0, 0, .0135)[0]; cn = V((0, -1, 0)); rg = A._lathe('buckring', c, cn, [(.066, -.006), (.066, .004), (.0625, .0075), (.0575, .0075), (.055, .003), (.055, -.002)], 28, st, '#8D9397'); rh = A._lathe('buckring', c, cn, [(.066, -.006), (.066, .0035), (.0655, .0055), (.0635, .0075), (.0600, .0078), (.0580, .0066), (.0565, .0066), (.0552, .0045), (.055, -.002)], 72, st, '#8D9397'); [A._turn(q, cn) for q in (rg, rh)]; pair(rg, rh); P.append(rigid(rg, b))
    w = A._lathe('window', c, cn, [(.0562, .0012), (.030, .0016), (0, .0016)], 24, M['enamel'], '#071330'); wh = A._lathe('window', c, cn, [(.0562, .0012), (.030, .0016), (0, .0016)], 48, M['enamel'], '#071330'); pair(w, wh); P.append(rigid(w, b)); SF = Flat(c + cn * .0016, (1, 0, 0), (0, 0, 1)); E = []
    bars = [[(-.040, -.0250), (.040, -.0250), (.0365, -.0325), (-.0365, -.0325)], [(-.0295, -.0385), (.0295, -.0385), (.0235, -.0455), (-.0235, -.0455)]]; fl = [(a, c_ * 1.05 + .008) for a, c_ in flukes()]
    for k, q in enumerate([fl] + bars):
        for g, h, cA, cB in ((.0024, .0012, '#4FA6FF', '#58B4FF'), (0, .0042, '#2444E8', '#3E6BFF')): Q = np.array(q); Q = Q[::-1] if (Q[:, 0] * np.roll(Q[:, 1], -1) - Q[:, 1] * np.roll(Q[:, 0], -1)).sum() < 0 else Q; Q = A._inset(Q, -g) if g else Q; o = plate(SF, [tuple(v_) for v_ in Q], gl, b, col=lambda p, n, cA=cA, cB=cB: A.mixc(cA, cB, min(1, max(0, (p.z - c.z + .045) / .09))), th=h, lift=0, bev=.0008, edge=0, sink=.001, lstep=.08, step=.05, name='sign'); E.append(o)
    for o in E: del o['hi']
    P += E; mark('spill', [SF.at(.05 * math.cos(a), .05 * math.sin(a))[0] for a in np.linspace(0, 6.28, 60)], .012, '#3E6BFF', .6)
    for u, lampy in ((44, 1), (-44, 1), (72, 0), (-72, 0), (100, 1), (-100, 1), (128, 0), (-128, 0), (156, 1), (-156, 1), (180, 0)):
        q, n = W.at(u, z(.997), .004); F2 = Flat(q, V((math.cos(u * D2R), math.sin(u * D2R), 0)), (0, 0, 1)); s = .0315 if lampy else .0255; o = plate(F2, [(-s, -s * .8), (-s, s * .8), (-s * .8, s), (s * .8, s), (s, s * .8), (s, -s * .8), (s * .8, -s), (-s * .8, -s)], st, b, col=ST, th=.0075, lift=0, bev=.0022, edge=.9, lstep=.09, sink=.006, name='beltplate'); P.append(o); on = over(o); [bolt(on, a * s * .74, c_ * s * .74, .0040, st, col='#9AA0A4', host=o, h=.0025) for a in (1, -1) for c_ in (1, -1)]
        if lampy:
            pc = F2.at(0, 0, .0075)[0]; r0 = A._lathe('lampring', pc, F2.n, [(.0195, -.001), (.0185, .005), (.0150, .005), (.0140, .002)], 10, st, '#7C8288'); r1 = A._lathe('lampring', pc, F2.n, [(.0195, -.001), (.0193, .004), (.0180, .0055), (.0155, .0055), (.0145, .004), (.0140, .002)], 40, st, '#7C8288'); [A._turn(t, F2.n) for t in (r0, r1)]; pair(r0, r1); P.append(rigid(r0, b))
            d = A._lathe('lampglass', pc, F2.n, [(.0142, .001), (.0115, .0055), (.006, .0078), (0, .0084)], 12, gl, CY); tint(d, gl, np.array([H3('#0E8FA2') * (1 - k) + H3('#8FF4FF') * k for k in np.clip(((co(d) - np.array(pc)) @ np.array(F2.n) - .001) / .0075, 0, 1)])); P.append(rigid(d, b)); mark('spill', [pc], .013, CY, .35)
        else: groove(on, [(.013 * math.cos(a), .013 * math.sin(a)) for a in np.linspace(0, 6.28, 25)], .0022, .0014); groove(on, [(0, -.008), (0, .010)], .0022, .0014); groove(on, [(-.006, .004), (0, .010), (.006, .004)], .002, .0012)
    return P
# ---------------------------------------------------------------- rope
def rope(pts, r, mat, name='rope', seg=7, step=.02, twist=46., bones='hips', closed=False, caps=True):
    """Three strands laid round each other. Returns a part with its twin."""
    P = [V(p) for p in pts]; L = sum((b - a).length for a, b in zip(P[:-1], P[1:]))
    def make(n, sg, k):
        C = [tuple(c) for c in spline(P, n)]; C = np.array(C); T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]; u = np.cross(T[0], (0, 0, 1)) if abs(T[0][2]) < .9 else np.cross(T[0], (1, 0, 0)); vs, cl = [], []
        for i in range(n):
            u = u - T[i] * (u @ T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); a = np.arange(sg) * 2 * math.pi / sg; ph = (a - twist * s[i]) * 1.5; lob = np.abs(np.cos(ph)); rr = r * ((.74 + .30 * lob ** .55) if k else .97); vs += list(C[i] + np.cos(a)[:, None] * u * rr[:, None] + np.sin(a)[:, None] * w * rr[:, None] if k else C[i] + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * rr); yarn = np.sin(ph * 9 + s[i] * 420) if k else 0 * a; cl += [np.array((1, .95, .86)) * (.14 + .94 * l ** .85 + .10 * y) for l, y in zip(lob, yarn)]
        F = [(i * sg + j, i * sg + (j + 1) % sg, (i + 1) * sg + (j + 1) % sg, (i + 1) * sg + j) for i in range(n - 1) for j in range(sg)] + ([tuple(range(sg)), tuple(range((n - 1) * sg, n * sg))] if caps else []); o = outw(from_data(name, vs, F)); tint(o, mat, np.array(cl) * H3('#6F6350') / .62 if k else np.ones((len(vs), 3))); return o
    lo, hi = make(max(3, int(L / step) + 1), seg, 0), make(max(20, int(L / .0022)), 36, 1); pair(lo, hi); return rigid(lo, bones) if isinstance(bones, str) else lo
def tassel(c, d, mat, bone, r=.019, L=.066, seed=0):
    """A frayed rope end: strands that fan out like a brush."""
    rn = np.random.default_rng(seed); d = V(d).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); c = V(c); pr = [(r * .72, 0), (r * .98, L * .25), (r * 1.30, L * .62), (r * 1.62, L * 1.0), (r * .9, L * 1.06), (0, L * .98)]; q = A._lathe('tassel', c, d, pr, 10, mat, '#6F6350'); H_ = []; R_ = lambda t: float(np.interp(t, [0, .25, .62, 1.], [.72, .98, 1.30, 1.62])) * r
    for ring, n in ((1., 34), (.72, 22), (.4, 10)):
        for i in range(n):
            a = 6.283 * (i + rn.uniform(-.3, .3)) / n; l = rn.uniform(.90, 1.14); w = 6.283 * r * 1.2 / 34 * rn.uniform(.45, .62); e = lambda t, da=0.: x * math.cos(a + da) + y * math.sin(a + da); tw = rn.uniform(-.25, .25); pts = [c + d * (L * t * l) + e(t, tw * t) * (R_(t) * ring + rn.uniform(-.0012, .0012)) for t in (0., .25, .5, .75, 1.)]; H_.append(outw(tube('hair', pts, [w * .8, w, w, w * .9, w * .25], 6))); tint(H_[-1], mat, np.tile(H3('#8C7D64') * rn.uniform(.55, 1.15) * (.6 + .4 * ring), (len(H_[-1].data.vertices), 1)))
    H_.append(dup(q)); tint(H_[-1], mat, np.tile(H3('#3A3022'), (len(q.data.vertices), 1))); xform(H_[-1], lambda p: c + (p - c) * .90); h = join('hi_tassel', H_); outw(q); pair(q, h); return rigid(q, bone)
def ropes(x):
    m = x.M['rope']; z = G_; R = .0225; W = Oval([.246, .238, .228], [.206, .204, .200], [.196, .192, .188], [z(.86), z(.91), z(.97)]); P = []; zz = lambda u: z(.940 - .046 * math.exp(-(u / 52) ** 2) + .012 * math.sin(u * D2R * 1.0)); P.append(rope([W.at(u, zz((u + 180) % 360 - 180), 0)[0] for u in np.linspace(8, 352, 46)], R, m, 'roperound'))
    K = np.array((0, -.226, z(.892))); k = lambda *p: tuple(K + np.array(p)); loops = [[(-.050, .012, .012), (-.026, -.018, .026), (.006, -.032, .012), (.030, -.026, -.016), (.046, -.004, -.034)], [(.050, .012, .014), (.026, -.014, .030), (-.004, -.022, .024), (-.030, -.022, -.004), (-.046, -.002, -.036)], [(-.016, .006, .040), (.000, -.026, .038), (.018, -.040, .008), (.010, -.034, -.028), (-.006, -.008, -.040)], [(-.034, .010, -.006), (-.012, -.020, -.030), (.014, -.022, -.032), (.036, .008, -.014)]]
    P += [rope([k(*p) for p in l], R * .92, m, 'knot', step=.018) for l in loops]; c = sphere('knot', 1, tuple(K + (0, .008, 0)), 10, 7, (.042, .026, .036)); tint(c, m, np.tile(H3('#4A3A26'), (len(c.data.vertices), 1))); h = dup(c); pair(c, h); P.append(rigid(c, 'hips'))
    for s, n, L in ((1, 'L', .172), (-1, 'R', .158)):
        ch = x.belt[0 if s > 0 else 1]['pts']; a, b, e = [np.array(c) for c in ch]; top = K + (s * .040, -.002, -.030); d = unit(b - a); d1 = unit(e - b); pts = [top + (-s * .012, .004, .014), top + (s * .010, -.008, -.020), top + d * .08 + (s * .006, 0, 0), top + d * .08 + d1 * (L - .08)]; o = rope(pts, R * .95, m, 'ropetail', step=.024); p = co(o); t = np.clip((top[2] - p[:, 2]) / L, 0, 1); w0 = ss(.16, .0, t); w2 = ss(.35, .62, t); set_weights(o, ['hips', f'belt{n}0', f'belt{n}1'], np.stack([w0, (1 - w0) * (1 - w2), (1 - w0) * w2], 1)); P.append(o); end = pts[-1]
        for i in range(2): rr = [tuple(end + d1 * (-.006 + .012 * i) + (math.cos(v) * .0185 * np.array((1, 0, 0)) + math.sin(v) * .0185 * np.cross(d1, (1, 0, 0)))) for v in np.linspace(0, 2 * math.pi, 13)]; P.append(rope(rr, .0068, m, 'binding', seg=4, step=.016, twist=110., bones=f'belt{n}1'))
        P.append(tassel(end + d1 * .006, d1, m, f'belt{n}1', seed=3 + s))
    return P
def guards(x):
    """Two skirts of cracked leather scales over the hips."""
    z = G_; W = Oval([.222, .262, .300], [.186, .214, .246], [.180, .206, .236], [z(.95), z(.86), z(.76)][::-1] and [z(.76), z(.86), z(.95)]); W.q = ([.345, .298, .226], [.285, .248, .190], [.270, .232, .184], [z(.76), z(.86), z(.95)], 2.1, .004); P = []; m = x.M['guard']
    for s, ol in ((1, [(26, .952), (20, .880), (30, .818), (36, .806), (40, .812), (44, .800), (50, .790), (55, .797), (58, .782), (66, .772), (70, .780), (82, .766), (96, .764), (100, .774), (112, .768), (128, .776), (134, .952)]), (-1, [(30, .952), (26, .872), (40, .842), (62, .822), (66, .830), (84, .808), (102, .798), (108, .806), (128, .800), (134, .952)])):
        o = plate(W, [(s * u, z(v)) for u, v in ol], m, 'hips', col=lambda p, n: [c * (.75 + .5 * max(0, fbm(p, 18) + .3)) for c in H3('#3E342B')], th=.010, lift=.002, bev=.003, edge=.9, rim='#9A7C52', lstep=.032, step=.006, sink=0, back=True, name='hipguard'); on = over(o); rn = np.random.default_rng(5 + s); rows = [.925, .893, .862, .832, .803, .776]
        for i, v in enumerate(rows):
            groove(on, [(s * u, z(v + .004 * math.sin(u * .2 + i))) for u in np.linspace(18, 138, 30)], .0030, .0018, col='#120D0A'); v1 = rows[i + 1] if i + 1 < len(rows) else v - .03
            for u in np.arange(20 + (i % 2) * 8, 138, 17): du = rn.uniform(-2, 2); groove(on, [(s * (u + du), z(v)), (s * (u + du + rn.uniform(-1.5, 1.5)), z(v1))], .0026, .0016, col='#120D0A')
        for _ in range(16): u, v = rn.uniform(24, 130), rn.uniform(.78, .94); q = [(s * u, z(v))]; [q.append((q[-1][0] + rn.uniform(-3, 3), q[-1][1] - .006)) for _ in range(4)]; groove(on, q, .0010, .0008, col='#0E0A08')
        p = co(o); sd = '.L' if s > 0 else '.R'; t = ss(z(.95), z(.80), p[:, 2]) * .42; [outw(q_) for q_ in [o] + twins(o)]; set_weights(o, ['hips', 'thigh' + sd], np.stack([1 - t, t], 1)); P.append(o)
    return P
def build(x):
    M = x.M; M['pants'] = material('trousers_twill', (1, 1, 1), .82); M['belt'] = material('belt_leather', (1, 1, 1), .55); M['guard'] = material('guard_leather', (1, 1, 1), .62); M['rope'] = material('rope_rope', (1, 1, 1), .85); M['enamel'] = material('window_enamel', (1, 1, 1), .22); M.setdefault('strap', material('strap_leather', (1, 1, 1), .5)); M.setdefault('glove', material('glove_leather', (1, 1, 1), .52)); A.PAINT['trousers'] = pants_paint; out = trousers(x); s = mark_state(); out += flip_x(leg(x), s); out += leg(x); out += belt(x) + ropes(x) + guards(x)
    if os.environ.get('NOHARN') is None:
        try: import sd_harness; out += sd_harness.build(x)
        except ModuleNotFoundError: pass
    return merge(out)
