"""Gemi from the belt down: black karate belt, hip plates, navy leather trousers, straps and pouches, knee and shin armour, boots."""
from gemini import *
TAIL = dict(tailA=[(.022, -.185, .965), (.040, -.215, .87), (.046, -.220, .76), (.044, -.215, .65), (.040, -.21, .55)], tailB=[(-.022, -.185, .965), (-.085, -.225, .905), (-.165, -.235, .865), (-.245, -.230, .835), (-.315, -.22, .785)])
def chains(J): return [dict(name=n, parent='hips', pts=p) for n, p in TAIL.items()]             # bones tailA0..3 (hangs down) and tailB0..3 (flies to his right): springs
def parts(x):
    M, T, J = x.M, x.trunk, x.J; P = []; add = P.append; PL = lambda u, o, **k: add(plate(u, o, k.pop('mat', M['paint']), k.pop('bone'), **k))
    # ---- trousers
    pn = shell(x.body, lambda c, n, f: .40 < c.z < 1.005 and abs(c.x) < .26, lambda c: .010 + .016 * float(smoothstep(.95, .75, c.z)) * float(smoothstep(.44, .60, c.z)) + .010 * float(smoothstep(.56, .50, c.z)) * float(smoothstep(.44, .50, c.z)), 'pants', 2); copy_weights(x.body, pn); split_legs(pn)
    folds(pn, J, 'waist crotch knee', 'leather', body=x.body); solidify(pn, .004, 1); rust = lambda p, n: mixc('navy', 'rust', .55 * float(smoothstep(.12, .34, fbm(p, 16, 4))) * float(smoothstep(.95, .8, p.z))); paint(pn, M['pants'], rust); pn['tris'] = 3600; add(pn)
    # ---- belt: two turns, knot, tails
    for z, of in ((x.BELT + .012, .022), (x.BELT - .014, .026)): sa = sash('belt', x.body, z, .040, of, t=.0025, folds=2, cy=-.02, seg=120); solidify(sa, .004, 1); copy_weights(x.body, sa); no_arms(sa, 'hips'); paint(sa, M['belt'], color=C['belt']); sa['tris'] = 620; add(sa)
    ky = min(c[1] for c in co(sa)) - .004
    for a, b, s in (((-.044, .990), (.040, .962), 1), ((.040, .996), (-.030, .950), -1)): o = tube('knot', spline([V((a[0], ky + .010, a[1])), V((a[0] * .4, ky - .020, a[1] * .6 + b[1] * .4 + .004)), V((b[0] * .4, ky - .024, a[1] * .3 + b[1] * .7)), V((b[0], ky + .006, b[1]))], 20), .024, 14, flat=(1, .55)); paint(o, M['belt'], color=C['belt']); o['tris'] = 260; add(rigid(o, 'hips'))
    for n, c in x.chains.items():
        if not n.startswith('tail'): continue
        pts = [V(p) for p in c['pts']]; N = 60; sp = spline(pts, N); up = V((1, 0, 0)) if n == 'tailA' else V((0, .25, 1))
        def tf(u, v): i = int(round(v * (N - 1))); d = (sp[min(i + 1, N - 1)] - sp[max(i - 1, 0)]).normalized(); s = (up - d * up.dot(d)).normalized(); q = (u - .5) * 2; return sp[i] + s * (q * (.024 + .008 * v)) + d.cross(s) * (.005 * math.sin(q * 2 + v * 6)) - d * (.014 * (1 - abs(q)) * (v > .97))
        o = sheet('tail', 9, N, tf); solidify(o, .006, 0); chain_weights(o, [f'{n}{i}' for i in range(len(pts) - 1)], pts, 'hips'); paint(o, M['belt'], color=C['belt']); o['tris'] = 420; add(o)
    for s in (1, -1):
        L = 'LR'[s < 0]; th, sh = x.limb['thigh.' + L], x.limb['shin.' + L]; neb, vio = nebula('blue', hexc('#4E78BE'), .5, 11, s), nebula('violet', 'blue', .55, 13, 3 + s); tb, sb, fb = 'thigh.' + L, 'shin.' + L, 'foot.' + L
        # hip plates: silver frame, two painted plates, one bolt
        h = lambda l: [(u * s, z) for u, z in l]; T2 = Flare(T, .030, .955, .11)
        PL(T2, h([(44, .950), (128, .950), (132, .845), (104, .815), (66, .818), (58, .850), (48, .875)]), mat=M['steel'], col='silver', th=.008, lift=.012, back=True, bone='hips', edge=0, name='tasset', tris=300)
        PL(T2, h([(62, .944), (124, .944), (126, .902), (74, .898)]), col=vio, th=.009, lift=.020, bone='hips', name='tassetp'); PL(T2, h([(74, .892), (126, .896), (127, .846), (104, .824), (76, .828)]), col=neb, th=.009, lift=.020, bone='hips', name='tassetp'); add(bolt(T2, 52 * s, .934, .007, M['steel'], 'hips', lift=.024))
        # thigh strap, buckle, pouch or holster
        o = sleeve(th, .155, .195, .036, M['leather'], tb, 'strap', 40, 5, .005, 'strap', tris=320); add(o); PL(th, [(62, .148), (92, .148), (92, .202), (62, .202)], mat=M['steel'], col='steel', th=.010, lift=.040, bone=tb, edge=.5, name='buckle'); PL(th, [(68, .156), (86, .156), (86, .194), (68, .194)], mat=M['steel'], col='gun', th=.003, lift=.050, bone=tb, edge=.3, name='buckle')
        if s > 0: PL(th, [(-32, .105), (32, .105), (34, .235), (-34, .235)], mat=M['leather'], col='pouch', th=.046, lift=.036, bev=.008, bone=tb, edge=.12, back=True, name='pouch', tris=200); PL(th, [(-35, .098), (35, .098), (35, .150), (8, .162), (-8, .162), (-35, .150)], mat=M['leather'], col='pouch', th=.007, lift=.082, bone=tb, edge=.2, name='pouch')
        else: PL(th, [(-14, .085), (14, .085), (18, .110), (16, .245), (-16, .245), (-18, .110)], mat=M['leather'], col='strap', th=.020, lift=.038, bev=.006, bone=tb, edge=.3, back=True, name='holster', tris=160)
        # knee pad on the shin bone, wrap behind it
        k = x.at('knee', s); add(sleeve(sh, -.050, .060, [.014, .020, .014], M['leather'], sb, 'strap', 28, 8, .004, 'wrap', tris=420)); kp = Flat(k + V((.004 * s, -.088, .004)), (1, 0, 0), (0, -.10, 1))
        ot = [(-.034, .078), (.034, .078), (.056, .040), (.054, -.030), (.022, -.078), (-.022, -.078), (-.054, -.030), (-.056, .040)]; PL(kp, ot, mat=M['steel'], col='gun', th=.010, lift=.0, bev=.004, back=True, bone=sb, edge=.5, name='knee', tris=160, shape=lambda u, v: -.9 * u * u * 10 - 2.5 * v * v)
        gem = lambda u, v: .030 * min(1, max(0, (.070 - v) / .045), max(0, (.072 + v) / .09)) * max(0, 1 - abs(u) / .052 * .75) - 9 * u * u - 2.5 * v * v
        add(plate(kp, [(a * .86, b * .88) for a, b in ot], M['steel'], sb, lambda p, n, k=k: mixc('silver', 'violet', .15 + .75 * float(smoothstep(k.z + .05, k.z - .03, p.z + abs(p.x - k.x) * .5))), .008, .008, .003, .008, gem, name='knee', tris=200))
        # shin armour: front plate with a V notch, side plates, calf straps
        PL(sh, [(60, .075), (90, .105), (120, .075), (128, .110), (118, .330), (90, .352), (62, .330), (52, .110)], col=neb, th=.012, lift=.020, bev=.004, step=.012, bone=sb, shape=lambda u, v: .016 * max(0, 1 - abs(u - 90) / 30), name='shin', tris=300)
        PL(sh, [(56, .066), (90, .098), (124, .066), (126, .084), (90, .118), (54, .084)], mat=M['steel'], col='silver', th=.018, lift=.022, bone=sb, edge=0, shape=lambda u, v: .016 * max(0, 1 - abs(u - 90) / 30), name='notch', tris=90)
        for a, b in ((0, 50), (130, 178)): PL(sh, [(a + 6, .085), (b, .100), (b - 2, .300), (b - 20, .330), (a + 22, .270), (a, .160)], col=vio, th=.010, lift=.016, bone=sb, name='shin', tris=170); add(bolt(sh, (a + b) / 2, .115, .006, M['steel'], sb, lift=.026))
        PL(sh, [(-20, .085), (-90, .070), (-160, .085), (-150, .200), (-90, .230), (-30, .200)], col=neb, th=.009, lift=.014, bone=sb, step=.014, name='shin', tris=170)
        for v in (.245, .300): add(sleeve(sh, v, v + .022, .018, M['leather'], sb, 'strap', 28, 3, .004, 'strap', tris=150))
    add(sleeve(x.limb['shin.L'], .05, .37, .009, M['under'], 'shin.L', 'under', 24, 14, .003, 'sock', tris=380)); add(sleeve(x.limb['shin.R'], .05, .37, .009, M['under'], 'shin.R', 'under', 24, 14, .003, 'sock', tris=380))
    # ---- boots
    b = boot('boot', x.body, J, top=.165, off=.010); P0 = co(b); sl = sole_of('sole', b, .030, .004); b.data.transform(Matrix.Translation((0, 0, .012))); copy_weights(x.body, b); paint(b, M['boot'], color=C['boot']); b['tris'] = 1700; copy_weights(x.body, sl); paint(sl, M['sole'], color=C['sole']); sl['tris'] = 520; P += [b, sl]; bb = bvh_of(b)
    for s in (1, -1):
        L = 'LR'[s < 0]; top = Top(bb, x.at('ankle', s), x.at('ball', s)); PL(top, [(-.050, .030), (.050, .030), (.056, .060), (.050, .098), (-.050, .098), (-.056, .060)], col=nebula('blue', 'violet', .6, 15, s), th=.012, lift=.006, bev=.004, bone='foot.' + L, name='instep', tris=170); PL(top, [(-.034, .128), (.034, .128), (.040, .185), (.022, .215), (-.022, .215), (-.040, .185)], mat=M['boot'], col='abs', th=.008, lift=.003, bone='foot.' + L, edge=.15, name='toecap', tris=110)
    return P
class Flare(On):
    """The trunk, opening out below height z0 like a skirt: for the hip plates."""
    def __init__(s, on, out, z0, k): s.q = on; s.o_, s.z0, s.kk = out, z0, k; s.k = on.k
    def p(s, u, v): w = max(v, s.z0 - .03); return s.q.a + s.q.d * (v - s.q.z0) + s.q.dir(u) * (s.q.r(u, w) + .004 + s.o_ * max(0, (s.z0 - v) / s.kk) ** .8)
    def out(s, u, v): return s.q.out(u, v)
class Top(On):
    """A foot seen from above and in front: u across, v along from the ankle to the toes."""
    def __init__(s, b, a, c): s.b = b; s.a = V(a); d = V(c) - s.a; d.z = 0; s.d = d.normalized(); s.r_ = V((-s.d.y, s.d.x, 0)) * (1 if -s.d.y > 0 else -1)
    def p(s, u, v):
        m = s.a + s.d * v + V((0, 0, -.045)); w = u / .045; d = (s.r_ * math.sin(w * 1.0) + V((0, 0, 1)) * math.cos(w * 1.0) - s.d * 0).normalized(); h = s.b.ray_cast(m, d, .25); return h[0] if h[0] is not None else m + d * .07
    def out(s, u, v): return (V((0, 0, 1)) + s.r_ * u * 18).normalized()
