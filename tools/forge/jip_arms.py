"""Jipity's machine arms: layered emerald shoulder caps, black upper arms with light edges, pistons and brass ring joints at the elbows, emerald forearms with a net of light,
brass wrist rings, and hands of green and steel segments that close with the finger bones. u on a limb: 0 outside, 90 front, 180 inside, -90 back; v = metres from the joint."""
from gpt import *
from plates import _lathe
def finger(a, b, r0, r1, bone, M, kind, seg=6):
    """One finger link from joint a to joint b: dark ball, bronze collar, green or steel barrel. kind 0 first link, 1 middle, 2 tip."""
    a, b = V(a), V(b); d = b - a; L = d.length; n = d.normalized(); G = HEX; up = (0, 1, 0)
    lo = [(0, -r0 * .7), (r0 * .95, -r0 * .2), (r0, L * .25), (r1, L * .9), (0, L * .98)] if kind < 2 else [(0, -r0 * .7), (r0 * .95, -r0 * .2), (r0 * 1.02, L * .35), (r1 * .92, L * .85), (r1 * .45, L * 1.18), (0, L * 1.25)]; o = _lathe('finger', a, n, lo, seg, M['metal'], G['steel'], up); hs = []
    def h(p, col): hs.append(_lathe('f', a, n, p, 24, M['metal'], col, up))
    ball = [(r0 * .98 * math.sin(t), -r0 * .98 * math.cos(t) * .9) for t in np.linspace(.15, 1.9, 9)]; h(ball, '#15191B')
    if kind < 2:
        m = '#158A58' if kind == 0 else '#6F8C80'; h([(r0 * .80, L * .10), (r0 * 1.06, L * .12), (r0 * 1.08, L * .24), (r0 * .98, L * .27)], '#8A6B3C' if kind == 0 else '#3B4447'); h([(r0 * .9, L * .26), (r0 * 1.03, L * .29), (r0 * 1.0, L * .50), (r0 * .97, L * .505), (r0 * .97, L * .53), (r0 * 1.0, L * .535), (r1 * 1.06, L * .80), (r1 * .9, L * .84)], m); h([(r1 * .8, L * .82), (r1 * 1.02, L * .86), (r1 * .9, L * .97), (0, L * .99)], '#23292B')
    else: h([(r0 * .80, L * .08), (r0 * 1.06, L * .11), (r0 * 1.06, L * .25), (r0 * .95, L * .28)], '#8A6B3C'); h([(r0 * .9, L * .26), (r0 * 1.03, L * .31), (r0 * 1.03, L * .50), (r1 * 1.0, L * .78), (r1 * .80, L * 1.0), (r1 * .50, L * 1.16), (r1 * .2, L * 1.24), (0, L * 1.255)], '#C2CCC8')
    hi = join('hf', hs); hi.data.set_sharp_from_angle(angle=35 * D2R); pair(o, hi); return rigid(o, bone)
def hand(x, s):
    M, G, L = x.M, HEX, 'LR'[s < 0]; P = []; m = lambda p: V((p[0] * s, p[1], p[2])); w, k = m(x.J['wrist']), [m(f[3]) for f in x.F]; c = (k[1] + k[2] + k[3] + k[4]) / 4; ax = (c - w).normalized(); q = (k[4] - k[1]); q = (q - ax * q.dot(ax)).normalized(); nb = ax.cross(q); nb = nb if nb.x * s > 0 else -nb; Lp = (c - w).length; hb = 'hand.' + L      # ax along the hand, q index to little finger, nb out of its back
    def sec(t, wd, th, off=0., sh=0.): o = w + ax * (Lp * t) + nb * off + q * sh; return [o + q * (a * wd) + nb * (b * th) for a, b in ((-1, -.35), (-.72, -1), (.72, -1), (1, -.35), (1, .40), (.66, 1), (-.66, 1), (-1, .40))]
    P.append(loft([sec(-.10, .021, .017), sec(.14, .023, .018), sec(.38, .034, .0175, -.001), sec(.74, .0385, .0155), sec(.97, .0375, .0125, .001)], M['satin'], hb, G['black'], bev=.003, edge=.35, name='palm'))
    F = Flat(w + ax * (Lp * .56) - nb * .0165, q * s, ax); F.n = -nb; F = Flat(w + ax * (Lp * .56) - nb * .0165, q if q.cross(ax).dot(-nb) > 0 else -q, ax); pl = P[0]; plates._LAID[pl.name] = F; B = over(pl); gl = M['glow']; cir = lambda r, a0=0, a1=360, n=14: [(r * math.cos(a * D2R), r * math.sin(a * D2R)) for a in np.linspace(a0, a1, n + 1)]
    P.append(lamp(B, cir(.0062)[:-1], gl, hb, spill=.016, lift=.0016, name='palmlit')); P.append(light(B, cir(.0112)[:-1], gl, hb, w=.0026, closed=True, step=.006, lift=.0012, spill=.016, name='palmlit')); P.append(light(B, cir(.0178, 20, 200, 9), gl, hb, w=.0016, step=.007, spill=.01, name='palmlit')); P.append(light(B, [(.0112, -.004), (.020, -.010), (.031, -.014)], gl, hb, w=.0014, spill=.008, name='palmlit')); P.append(light(B, [(-.011, -.004), (-.017, -.015), (-.018, -.026)], gl, hb, w=.0014, spill=.008, name='palmlit'))
    groove(B, [(-.034, .020), (-.010, .022), (.010, .026), (.034, .022)], .0016, .001); groove(B, [(.014, .030), (.014, .020)], .0014, .0008)
    # back of the hand: an emerald shell with fine lines, bronze knuckles
    E = Flat(w + ax * (Lp * .56) + nb * .0165, q if q.cross(ax).dot(nb) > 0 else -q, ax); sg = 1 if E.x.dot(q) > 0 else -1; plates._LAID['x'] = E; E2 = Over(E, pl)
    e = plate(E2, [(sg * u, v) for u, v in ((-.029, -.030), (-.018, -.042), (.018, -.042), (.029, -.028), (.033, .014), (.028, .030), (-.030, .030), (-.034, .012))], M['paint'], hb, G['green'], th=.006, lift=.0015, bev=.0025, edge=.35, rim='#9ADFC0', lstep=.02, name='backhand'); P.append(e); q2 = over(e)
    for u in (-.016, 0, .016): groove(q2, [(u * .7, -.036), (u, .024)], .0014, .0006)
    P.append(light(q2, [(sg * -.024, -.020), (sg * -.026, .018)], gl, hb, w=.0020, spill=.008)); P.append(light(q2, [(sg * .023, -.018), (sg * .025, .016)], gl, hb, w=.0020, spill=.008))
    # fingers; the thumb grows from a block on the edge of the palm
    R = [.0102, .0098, .0100, .0096, .0086]
    for i, f in enumerate(x.F):
        pts = [m(c_) for c_ in f[::-1]]
        for j in range(3): P.append(finger(pts[j], pts[j + 1], R[i] * (1, .94, .88)[j], R[i] * (.95, .88, .80)[j], f'f{i}{j}.{L}', M, j))
        if i: P.append(hull([pts[0] + ax * a + q * b + nb * (.004 + h) for a in (-.010, .005) for b in (-.0075, .0075) for h in (.000, .0085)] + [pts[0] + ax * -.003 + nb * .0155], M['metal'], hb, G['brass'], bev=.0015, name='knuckle'))
    t0 = m(x.F[0][3]); t1 = m(x.F[0][2]); d = (t1 - t0).normalized(); P.append(hull([w + ax * .006 - q * .016 - nb * .010, w + ax * .006 - q * .016 + nb * .010, w + ax * .050 - q * .028 - nb * .013, w + ax * .050 - q * .028 + nb * .010] + [t0 + d * .002 + (q * a + nb * b) * .0115 for a, b in ((1, 1), (1, -1), (-1, -1), (-1, 1))], M['satin'], hb, G['gund'], bev=.003, name='palm'))
    return P
def arm(x, s):
    M, G, L = x.M, HEX, 'LR'[s < 0]; P = []; sh, el, wr = (x.at(k, s) for k in ('shoulder', 'elbow', 'wrist')); ua, fa, cl = 'uarm.' + L, 'farm.' + L, 'clav.' + L; mt = (M['metal'], M['rubber'], M['metal']); gl = M['glow']; hk = {'rim': '#9ADFC0', 'edge': .35}
    def PL(on, l, col, bone, **k): P.append(plate(on, l, k.pop('mat', M['paint']), bone, G.get(col, col), **k)); return P[-1]
    # ---- shoulder cap: two emerald shells over the joint, they stay with the collar bone
    pole = V((s * .80, -.10, .60)); fr = lambda l: [(-s * u, v) for u, v in l]; c = sh + V((-s * .012, .004, .004)); B1 = Ball(c, pole, (0, 0, 1), (.078, .080, .084)); B2 = Ball(c + V((s * .004, 0, -.004)), pole, (0, 0, 1), (.072, .078, .080))
    a = PL(B1, fr([(-58, 8), (-60, 34), (-40, 56), (0, 64), (40, 56), (64, 36), (66, 12), (52, -2), (40, -4), (30, -20), (8, -24), (-10, -18), (-32, -22), (-46, -4)]), 'green', cl, th=.010, lift=.004, bev=.0035, lstep=.024, name='cap', **hk); A = over(a)
    groove(A, fr([(-58, 20), (-20, 34), (20, 36), (62, 26)]), .0018, .0008); groove(A, fr([(8, -20), (14, 4), (44, 12)]), .0016, .0007); add = P.append; c0, n0 = A.at(-s * 52, 12); add(_lathe('capbolt', c0, n0, [(.0098, -.001), (.0098, .003), (.0078, .0042), (.0045, .0042), (.003, .0052), (0, .0052)], 14, M['metal'], '#AEB9BB')); rigid(P[-1], cl); mark('groove', [c0 + (n0.orthogonal().normalized() * math.cos(t) + n0.cross(n0.orthogonal().normalized()) * math.sin(t)) * .0112 for t in np.linspace(0, 6.3, 60)], .0012, '#050607', .9, .7, 0, .0005)
    panel(A, fr([(-8, 18), (10, 22), (14, 15), (-4, 10)]), G['coal'], d=.0018, rim='#9ADFC0')
    b = PL(B2, fr([(-44, -8), (0, -12), (44, -8), (56, -24), (38, -40), (24, -42), (8, -57), (-10, -57), (-26, -44), (-46, -40), (-54, -24)]), 'green', cl, th=.009, lift=-.002, bev=.003, lstep=.024, name='cap', **hk); groove(over(b), fr([(-46, -28), (-22, -36), (0, -48), (20, -36), (46, -28)]), .0016, .0007)
    # ---- upper arm: rubber core, black shell between two edges of light, emerald and brass plates below
    U = Pipe(sh, el, [.041, .041, .040, .038, .034, .030], s); Lu = U.L; F = Pipe(el, wr, [.043, .050, .0515, .049, .044, .038, .034], s); Lf = F.L
    add(ribs([sh.lerp(el, t) for t in (.0, .25, .45, .62, .72, .93)], [.046, .041, .041, .040, .029, .026], M['rubber'], ua, G['rubber'], pitch=.012, seg=14, rows=9, name='core'))
    q = PL(U, [(-108, .066), (-60, .060), (0, .064), (70, .058), (118, .066), (118, .150), (96, .164), (40, .178), (0, .172), (-40, .180), (-108, .160)], 'black', ua, mat=M['satin'], th=.008, lift=.003, bev=.003, lstep=.022, edge=.3, name='ushell'); Q = over(q)
    for l, w in (([(-106, .070), (-60, .064), (0, .068), (70, .062), (114, .070), (114, .112)], .0042), ([(-100, .156), (-40, .174), (0, .166), (40, .172), (92, .159)], .0046)): add(light(Q, l, gl, ua, w=w, spill=.007, lift=.0012))
    add(bolt(Q, 70, .082, .0052, M['metal'], host=q, col='#4A5357')); add(bolt(Q, 72, .096, .0026, M['metal'], host=q, col='#4A5357')); groove(Q, [(20, .070), (26, .120), (22, .170)], .0014, .0006); groove(Q, [(-50, .068), (-50, .172)], .0014, .0006); panel(Q, [(4, .120), (14, .120), (14, .142), (4, .142)], G['brass'], metal=1., d=.001, rough=.35)
    PL(U, [(124, .060), (236, .060), (236, .104), (210, .122), (150, .122), (124, .110)], 'deep', ua, th=.008, lift=.003, lstep=.024, name='ushell', **hk); PL(U, [(124, .116), (148, .127), (212, .127), (236, .110), (236, .172), (206, .196), (154, .196), (124, .172)], 'brass', ua, mat=M['metal'], th=.009, lift=.003, lstep=.024, edge=.5, rim='#F0DCAA', name='ubrass')
    add(sleeve(U, .018, .054, .004, M['rubber'], ua, G['suit'], th=.006, seg=14, rows=3, lips=(.030, .044), name='usleeve'))
    for a0, r, off, cs in ((38, .0078, .022, ('#8F7446', '#B4BCBE')), (-38, .0078, .022, ('#8F7446', '#B4BCBE')), (90, .0062, .023, ('#3B4447', '#AEB9BB')), (-90, .0062, .024, ('#3B4447', '#8F7446'))): d = U.dir(a0); P.extend(piston(sh.lerp(el, .60) + d * off, sh.lerp(el, 1.0) + d * (off * .9), r, (ua, ua), (M['metal'], M['metal']), cs, part=.62, seg=6))
    # ---- elbow: hinge with a brass ring on both sides, a dark ball inside
    add(ribs([el - U.d * .034, el, el + F.d * .034, el + F.d * .062, el + F.d * .075], [.026, .031, .033, .046, .050], M['rubber'], [(ua, 0), (fa, .45)], G['rubber'], seg=12, rows=8, name='core'))
    for a0 in (0, 180): d = F.dir(a0); add(ring_joint(el + d * .036, d, .0245, fa, mt, h=.012, seg=16))
    # ---- forearm: emerald shell, open in front of the elbow, with a net of light; bronze elbow plate
    f1 = PL(F, [(-118, .016), (-90, .004), (-58, .020), (-28, .040), (22, .046), (64, .062), (96, .060), (98, .188), (-118, .188)], 'green', fa, th=.008, lift=.004, bev=.003, lstep=.022, name='fshell', shape=lambda u, v: .004 * math.exp(-((v - .07) / .05) ** 2), **hk); f2 = PL(F, [(102, .060), (140, .046), (200, .040), (238, .018), (238, .188), (102, .188)], 'green', fa, th=.008, lift=.004, bev=.003, lstep=.022, name='fshell', **hk); A, B = over(f1), over(f2)
    for O, ls in ((A, ([(86, .186), (84, .104), (58, .082), (24, .078)], [(-20, .186), (-16, .120), (-44, .092), (-84, .086)])), (B, ([(128, .186), (132, .094), (160, .078), (196, .076)],))):
        for l in ls: add(light(O, l, gl, fa, w=.0034, spill=.010, lift=.0012))
    for u, v0 in ((66, .100), (48, .096), (30, .094), (10, .098), (-34, .110), (-54, .102), (-74, .100), (-98, .060)): groove(A, [(u, v0), (u, .187)], .0015, .0007); mark('worn', [A.at(u + 1.2, v)[0] for v in np.linspace(v0, .187, 90)], .0006, '#39D493', .7)
    for u, v0 in ((148, .096), (168, .090), (190, .092), (216, .060)): groove(B, [(u, v0), (u, .187)], .0015, .0007)
    add(light(A, [(38, .186), (38, .140)], gl, fa, w=.0020, spill=.008)); add(light(A, [(-64, .186), (-64, .150)], gl, fa, w=.0020, spill=.008)); panel(A, [(52, .120), (60, .120), (60, .150), (52, .150)], G['coal'], d=.0012, rim='#9ADFC0')
    PL(F, [(-30, .018), (24, .022), (72, .036), (66, .060), (24, .074), (-16, .070), (-34, .046)], 'bronze', fa, mat=M['metal'], th=.013, lift=.006, bev=.003, lstep=.022, edge=.5, rim='#E0C894', name='elbowp'); c = PL(F, [(-132, -.014), (-90, -.030), (-48, -.014), (-42, .030), (-90, .060), (-138, .030)], 'brass', fa, mat=M['metal'], th=.015, lift=.006, bev=.0035, lstep=.022, edge=.5, rim='#F0DCAA', name='elbowp'); groove(over(c), [(-90, -.028), (-90, .058)], .0018, .0008)
    # ---- wrist: dark cuff, brass rings
    add(ribs([wr - F.d * .042, wr - F.d * .020, wr - F.d * .008, wr + F.d * .020], [.041, .040, .030, .0255], M['rubber'], [(fa, .50), ('hand.' + L, 1)], G['rubber'], pitch=.009, seg=12, rows=4, name='core'))
    add(sleeve(F, .184, .206, .0085, M['metal'], fa, G['brass'], th=.008, seg=20, rows=3, lips=(.188, .202), lip=.002, edge=.5, rim='#F0DCAA', name='wrist')); add(sleeve(F, .206, .222, .0055, M['metal'], fa, G['bronze'], th=.006, seg=18, rows=2, edge=.5, rim='#E0C894', name='wrist')); add(light(Pipe(el, wr, [.0526 * .834 + .0026] * 2, s), [(a, .2045) for a in range(0, 360, 20)], gl, fa, w=.0018, closed=True, step=.02, spill=0, channel=False)) if 0 else None
    return [p for p in P if p] + hand(x, s)
def parts(x): return arm(x, 1) + arm(x, -1)
