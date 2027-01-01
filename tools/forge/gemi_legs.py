"""Gemi from the belt down: black karate belt, hip plates, navy leather trousers, straps and pouches, knee and shin armour, boots."""
from gemini import *
from gemi_arms import band, key
TAIL = dict(tailA=[(.022, -.185, .965), (.040, -.215, .87), (.046, -.220, .76), (.044, -.215, .65), (.040, -.21, .55)], finB=[(-.022, -.185, .965), (-.085, -.225, .905), (-.165, -.235, .865), (-.245, -.230, .835), (-.315, -.22, .785)])
def chains(J): return [dict(name=n, parent='hips', pts=p) for n, p in TAIL.items()]             # bones tailA0..3 (hangs down) and finB0..3 (flies to his right, stiffer): springs
def cavity(o, k=185.):
    """Deep folds are dark at the bottom and rubbed pale on the crest: how far each point lies above or below its smoothed surroundings goes into the colour."""
    P = co(o); e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); g = np.bincount(e.ravel(), minlength=len(P))[:, None] + 1; S = P.copy()
    for _ in range(26): T = S.copy(); np.add.at(T, e[:, 0], S[e[:, 1]]); np.add.at(T, e[:, 1], S[e[:, 0]]); S = T / g
    h = ((P - S) * normals(o)).sum(1); h = h - np.median(h); at = o.data.color_attributes['Col']; c = np.empty(len(P) * 4); at.data.foreach_get('color', c); c = c.reshape(-1, 4); q = np.clip(1 + k * h * np.where(h < 0, 1.5, 1.35), .28, 2.0)[:, None]; c[:, :3] *= q; at.data.foreach_set('color', c.ravel()); print('folds', np.percentile(h * 1000, (2, 50, 98)).round(1), 'mm')
STRAP = lambda s: key([(a, b + (.034 if s > 0 else 0)) for a, b in ((-180, .235), (-90, .205), (0, .150), (80, .172), (130, .215))])
def cinch(o, x):
    """The thigh strap pulls the cloth in, the pouch and the hip plates press it flat: nothing bulges through them."""
    def run(q):
        P = co(q)
        for s in (1, -1):
            f = x.limb['thigh.' + 'LR'[s < 0]]; sv = STRAP(s); a, d, X, Y = (np.array(k) for k in (f.a, f.d, f.X, f.Y)); R = P - a; v = R @ d; c, e = R @ X, R @ Y; u = np.degrees(np.arctan2(e, c)); r = np.hypot(c, e); ix = np.flatnonzero((P[:, 0] * s > .012) & (v > -.05) & (v < .40))
            for i in ix:
                sk = f.r(u[i], v[i]); w = math.exp(-((v[i] - sv(u[i])) / .026) ** 4); lim = sk + .031 * w + .08 * (1 - w)
                if s > 0 and abs((u[i] - 94 + 180) % 360 - 180) < 34 and .153 < v[i] < .293: lim = min(lim, sk + .036)
                if r[i] > lim: P[i] -= (X * c[i] + Y * e[i]) / r[i] * (r[i] - lim)
        T = x.trunk; z = P[:, 2]; c, e = (P - np.array(T.a)) @ np.array(T.X), (P - np.array(T.a)) @ np.array(T.Y); u = np.degrees(np.arctan2(e, c)); r = np.hypot(c, e)
        for i in np.flatnonzero((z > .775) & (abs(u) < 146) & (abs(u) > 2)):
            lim = T.r(u[i], max(z[i], .925)) + .004 + .034 * max(0, (.955 - z[i]) / .15) ** .8 + .024 + .05 * max(0, .785 - z[i]) / .025 + (.030 * float(smoothstep(20, 78, u[i])) * float(smoothstep(.955, .84, z[i])) if 8 < u[i] < 100 else 0) + (.05 if 0 < u[i] < 40 and z[i] < .93 - .0038 * u[i] else 0)
            if r[i] > lim: P[i] -= (np.array(T.X) * c[i] + np.array(T.Y) * e[i]) / r[i] * (r[i] - lim)
        set_co(q, P)
    run(o); later(o, run)
def gusset(o):
    """The seat: what lies between the legs belongs to both of them and to the hips, the more the higher up, so a wide stance spreads the cloth instead of tearing one row of triangles wide."""
    split_legs(o); nm, W = weights_of(o); P = co(o); i, j, h = nm.index('thigh.L'), nm.index('thigh.R'), nm.index('hips'); x, z = P[:, 0], P[:, 2]; up = smoothstep(.70, .86, z); w = .012 + .062 * up; t = W[:, i] + W[:, j]; k = smoothstep(-1, 1, x / w)
    mid = np.exp(-(x / .060) ** 2) * smoothstep(.72, .84, z); tot = t + W[:, h]; hp = np.maximum(W[:, h], tot * .62 * mid); r = np.maximum(tot - hp, 0); lo = z < .93; W[:, h] = np.where(lo, hp, W[:, h]); W[:, i] = np.where(lo, r * k, W[:, i]); W[:, j] = np.where(lo, r * (1 - k), W[:, j]); set_weights(o, nm, W / np.maximum(W.sum(1, keepdims=True), 1e-9), smooth=2)
def parts(x):
    M, T, J = x.M, x.trunk, x.J; P = []; add = P.append; PL = lambda u, o, **k: add(plate(u, o, k.pop('mat', M['paint']), k.pop('bone'), **k))
    # ---- trousers
    pn = shell(x.body, lambda c, n, f: .40 < c.z < 1.005 and abs(c.x) < .26, lambda c: .010 + (.029 + .012 * max(-1, min(1, (abs(c.x) - .115) / .08))) * float(smoothstep(.95, .78, c.z)) * float(smoothstep(.46, .62, c.z)) + .016 * math.exp(-((c.z - .625) / .032) ** 2) + .010 * float(smoothstep(.56, .50, c.z)) * float(smoothstep(.44, .50, c.z)), 'pants', 2); copy_weights(x.body, pn); gusset(pn)
    big = []                                                                   # heavy cloth: pulls out of the crotch, long slack folds down the thigh, rolls that pile up on the knee plate
    for s in (1, -1):
        th = x.limb['thigh.' + 'LR'[s < 0]]; f = lambda l, n=12, th=th: [th.at(a, b, .035)[0] for a, b in zip(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(l)), [q[0] for q in l]), np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(l)), [q[1] for q in l]))]
        for l, w, d in (([(152, .030), (112, .058), (64, .078)], .0150, .0125), ([(158, .062), (122, .115), (78, .160)], .0165, .0145), ([(164, .100), (136, .170), (104, .245)], .0165, .0120), ([(172, .150), (152, .215), (132, .280)], .0140, .0115), ([(40, .060), (52, .150), (70, .235)], .012, .0070), ([(-20, .080), (-8, .170), (20, .250)], .012, .0075),
            ([(0, .236), (62, .258), (118, .242), (168, .212)], .0125, .0135), ([(-40, .272), (20, .290), (80, .282), (150, .258)], .0120, .0130), ([(60, .312), (110, .306), (165, .290), (215, .268)], .0110, .0110), ([(-150, .250), (-100, .272), (-50, .262)], .010, .0100), ([(-170, .290), (-115, .306), (-60, .300)], .0095, .0095), ([(-165, .070), (-120, .100), (-70, .090)], .012, .0095), ([(-160, .125), (-110, .165), (-60, .160)], .012, .0090), ([(-175, .190), (-120, .218), (-75, .206)], .011, .0085)):
            j = 7 if s < 0 else 0; big.append((f([(a + j * (1 if i % 2 else -1), b + (.010 if s < 0 and i == 1 else 0)) for i, (a, b) in enumerate(l)]), w, d * 1.35))
    creases(pn, big, .011, .009, seed=3); folds(pn, J, 'waist crotch', 'canvas', k=.45, body=x.body, gap=.004); folds(pn, J, 'waist knee', 'leather', body=x.body); cinch(pn, x); base = lambda p, n: mixc('#253049', '#3A4A74', .15 + .7 * float(smoothstep(-.2, .4, fbm(p + V((5, 0, 0)), 7)))); paint(pn, M['pants'], base); cavity(pn); solidify(pn, .004, 1); pn['tris'] = 7200; pn['share'] = 1.; add(pn)
    # ---- belt: three turns of black canvas with sewn rows, the knot, two tails
    def rows(f, n=5): k_ = abs((f * n) % 1 - .5) * 2; return mixc('#17181C', '#34353A', .25 + .75 * float(smoothstep(.02, .30, k_)))
    for z, of, hh in ((x.BELT - .018, .021, .040), (x.BELT + .006, .0245, .044), (x.BELT + .024, .021, .030)):
        sa = sash('belt', x.body, z, hh, of, t=.0022, folds=3, cy=-.02, seg=120); solidify(sa, .005, 1); rigid(sa, 'hips'); paint(sa, M['belt'], lambda p, n, z=z, hh=hh: rows((p.z - z) / hh + .5, 4)); sa['tris'] = 420; add(sa)
    ky = min(c[1] for c in co(sa)) - .002; K0 = V((.004, ky - .004, x.BELT + .002)); o = sphere('knot', .030, K0, 24, 16, (1.12, .62, 1.0)); paint(o, M['belt'], color=hexc('#1B1C20')); o['tris'] = 150; add(rigid(o, 'hips'))
    for a, w, lift, sq in ((62, .030, .0165, 1.0), (128, .026, .0225, .92)):                                                        # the two wraps that cross over it
        d = V((math.cos(a * D2R), 0, math.sin(a * D2R))); sd = V((-d.z, 0, d.x)); W_ = lambda u, v, d=d, sd=sd, w=w, lift=lift, sq=sq: K0 + d * (math.sin((v - .5) * 3.0) * .041 * sq) + V((0, -1, 0)) * (math.cos((v - .5) * 3.0) * (.0155 + lift * .55)) + sd * ((u - .5) * w * (1.15 - .35 * abs(v - .5) * 2)) + V((0, 1, 0)) * (.006 * (2 * u - 1) ** 2)
        o = sheet('knot', 13, 22, W_); solidify(o, .005, 0); q = co(o); f_ = (q - np.array(K0)) @ np.array(sd) / w + .5; paint(o, M['belt'], lambda p, n, sd=sd, w=w: rows((p - K0).dot(sd) / w + .5, 4)); outward(o); o['tris'] = 260; add(rigid(o, 'hips'))
    for n, c in x.chains.items():
        if n not in TAIL: continue
        pts = [V(p) for p in c['pts']]; N = 60; sp = spline(pts, N); up = V((1, 0, 0)) if n == 'tailA' else V((0, .25, 1)); uv = []
        def tf(u, v): i = int(round(v * (N - 1))); d = (sp[min(i + 1, N - 1)] - sp[max(i - 1, 0)]).normalized(); s = (up - d * up.dot(d)).normalized(); q = (u - .5) * 2; uv.append(u); return sp[i] + s * (q * (.019 + .010 * v)) + d.cross(s) * (.005 * math.sin(q * 2 + v * 6)) - d * (.014 * (1 - abs(q)) * (v > .97))
        o = sheet('tail', 21, N, tf); T_ = cKDTree(co(o)); UV = np.array(uv); solidify(o, .005, 0); chain_weights(o, [f'{n}{i}' for i in range(len(pts) - 1)], pts, 'hips'); paint(o, M['belt'], lambda p, n_: rows(float(UV[T_.query(tuple(p))[1]]), 5)); o['tris'] = 380; add(o)
    for s in (1, -1):
        L = 'LR'[s < 0]; th, sh = x.limb['thigh.' + L], x.limb['shin.' + L]; neb, vio = nebula('#2A3A66', '#3A3E74', .6, 11, s), nebula('#5E4A90', '#333B6C', .5, 13, 3 + s) if s > 0 else nebula('#303C6A', '#454480', .5, 13, 3 + s); tb, sb, fb = 'thigh.' + L, 'shin.' + L, 'foot.' + L
        # hip plates: silver frame, two painted windows, one bolt
        def ride(o, tb=tb):                                                     # the hip plates lie on the thigh: they follow it half way, as one stiff piece
            for q in (o, bpy.data.objects.get(o.get('hi', ''))):
                if q: rigid(q, 'hips'); q.vertex_groups['hips'].add(range(len(q.data.vertices)), .16 if s < 0 else .88, 'REPLACE'); q.vertex_groups.new(name=tb).add(range(len(q.data.vertices)), .84 if s < 0 else .12, 'REPLACE')
        if s > 0:                                                              # the long plate of the picture: from under the belt at the knot it runs out and down to a corner on the outer thigh. Three flat facets, the crotch stays free
            T2 = Flare(T, .050, .955, .15, (20, 78, .030)); OL = [(7, .952), (70, .952), (84, .792), (55, .783), (44, .806), (35, .846), (13, .898), (7, .918)]; q_ = lambda u, v: u - (34 + (.952 - v) * 155); fc = lambda u, v: .0085 - .00042 * max(0, q_(u, v)) - .00075 * max(0, -q_(u, v)) - .030 * max(0, .838 - v)
            ti = nebula('#4A556F', '#66718B', .6, 16, 3); T_ = x.trunk; inner = lambda p, n: (lambda u: ti(p) if q_(u, p.z) < 1.5 else neb(p))(math.degrees(math.atan2((p - T_.a).dot(T_.Y), (p - T_.a).dot(T_.X)))); PL(T2, OL, col=inner, th=.009, lift=.028, back=True, bone='hips', edge=.3, name='tasset', shape=fc, lstep=.022); ride(P[-1]); add(rim(On2(T2, fc), [(8.6, .950), (68.5, .950), (81.5, .7955), (55.8, .787), (45.8, .8085), (36.5, .849), (14.5, .901), (8.6, .9195)], .0036, .0036, M['iris'], 'hips', lift=.0365, lstep=.022)); ride(P[-1])
            PL(T2, [(44, .947), (65, .947), (72, .872), (52, .872)], col=vio, th=.004, lift=.0372, bone='hips', name='tassetp', shape=fc, lstep=.022); ride(P[-1]); PL(T2, [(53, .865), (72.6, .865), (77.5, .806), (59, .800), (53, .815)], col=vio, th=.004, lift=.0372, bone='hips', name='tassetp', shape=fc, lstep=.022); ride(P[-1]); add(bolt(T2, 15, .932, .0068, M['steel'], 'hips', lift=.0415)); ride(P[-1])
        else:
            E1 = 126; h = lambda l: [(u * s, z) for u, z in l]; T2 = Flare(T, .044, .955, .15)
            PL(T2, h([(38, .950), (E1, .950), (E1 + 5, .836), (E1 - 10, .792), (86, .794), (66, .822), (54, .842), (44, .900)]), col=neb, th=.009, lift=.030, back=True, bone='hips', edge=.3, name='tasset')
            ride(P[-1]); add(rim(T2, h([(40, .948), (E1 - 2, .948), (E1 + 3, .837), (E1 - 11, .795), (86, .797), (67, .824), (56, .844), (46, .899)]), .0042, .0042, M['iris'], 'hips', lift=.0385)); ride(P[-1]); PL(T2, h([(66, .946), (E1 - 6, .946), (E1 - 3, .902), (88, .896), (80, .890), (72, .898)]), col=vio, th=.006, lift=.0418, bone='hips', name='tassetp'); ride(P[-1]); PL(T2, h([(84, .888), (E1 - 3, .895), (E1 - 2, .846), (E1 - 14, .824), (92, .830), (80, .856)]), col=vio, th=.006, lift=.0418, bone='hips', name='tassetp'); ride(P[-1]); add(bolt(T2, 54 * s, .934, .007, M['steel'], 'hips', lift=.044)); ride(P[-1])
        if s < 0: PL(T2, h([(30, .948), (41, .948), (43, .905), (36, .898), (28, .905)]), mat=M['steel'], col='gun', th=.006, lift=.022, back=True, bone='hips', edge=.5, name='clip')
        # thigh strap, buckle, pouch or holster
        sv = STRAP(s); add(band(th, lambda u: sv(u) - .022, lambda u: sv(u) + .022, [.041, .0455, .041], M['leather'], tb, 'strap', .006, 'strap', 300, 44, 5))
        bu = 81 if s > 0 else -15; bv = lambda u, v: (bu + 68 + u, float(sv(bu + 68)) + v + .00052 * u); BK = lambda l, **k: PL(th, [bv(*q) for q in l], mat=M['steel'], bone=tb, name='buckle', **k)     # side-release buckle: steel frame, two slots the strap runs through, the bar between them
        BK([(-15, -.031), (15, -.031), (17, -.026), (17, .026), (15, .031), (-15, .031), (-17, .026), (-17, -.026)], col='steel', th=.007, lift=.0475, bev=.0022, edge=.6); [BK([(q - 4.2, -.022), (q + 4.2, -.022), (q + 4.2, .022), (q - 4.2, .022)], col='#14161C', th=.0012, lift=.0542, bev=.0008, edge=0) for q in (-9, 9)]; BK([(-3.4, -.024), (3.4, -.024), (3.4, .024), (-3.4, .024)], col='silver', th=.0045, lift=.0542, bev=.0015, edge=.4)
        if s > 0:                                                              # cargo pouch on the outside front of the thigh: plum leather box, black piping, flap with a strap and a stud
            pc, pz = 94, .226; pq = lambda l: [(pc + u, pz + v) for u, v in l]; PP = lambda l, **k: PL(th, pq(l), mat=M['leather'], bone=tb, name='pouch', **k)
            PP([(-29, -.058), (29, -.058), (31, .054), (26, .066), (-26, .066), (-31, .054)], col='#35242D', th=.042, lift=.040, bev=.009, edge=.10, back=True); PP([(-27, .020), (27, .020), (24, .058), (-24, .058)], col='#3E2A35', th=.005, lift=.081, bev=.0025, edge=.2)
            PP([(-32, -.066), (32, -.066), (32, -.006), (15, .006), (-15, .006), (-32, -.006)], col='#46303B', th=.008, lift=.081, bev=.003, edge=.25, rim='#9A7F8C'); add(rim(th, pq([(-30, -.062), (30, -.062), (30, -.008), (14, .003), (-14, .003), (-30, -.008)]), .0024, .0022, M['leather'], tb, '#1B1519', lift=.0885, name='piping')); PP([(-7, -.040), (7, -.040), (7, .026), (-7, .026)], col='#2A1C23', th=.005, lift=.088, bev=.0018, edge=.3, rim='#9A7F8C'); add(bolt(th, pc, pz + .014, .0062, M['steel'], tb, 'silver', lift=.0945))
        else: PL(th, [(-10, .060), (18, .060), (20, .085), (16, .235), (-16, .235), (-14, .085)], mat=M['leather'], col='strap', th=.022, lift=.041, bev=.006, bone=tb, edge=.3, back=True, name='holster'); PL(th, [(-7, .070), (13, .070), (11, .110), (-7, .110)], mat=M['steel'], col='gun', th=.008, lift=.061, bev=.003, bone=tb, edge=.6, name='holster')
        # knee: soft wraps, a gun-metal frame and the faceted cap in it
        k = x.at('knee', s); add(sleeve(sh, -.012, .066, [.006, .016, .012], M['leather'], sb, 'strap', 28, 8, .004, 'wrap', tris=300)); kp = Flat(k + V((.005 * s, -.082, .004)), (1, 0, 0), (0, -.08, 1)); ot = [(a_ * 1.10, b_ * 1.10) for a_, b_ in ((0, .094), (.046, .067), (.061, -.008), (.047, -.055), (.006, -.092), (-.006, -.092), (-.047, -.055), (-.061, -.008), (-.046, .067))]; bow = lambda u, v: -8.5 * u * u - 2.2 * v * v
        PL(kp, ot, mat=M['steel'], col='gun', th=.012, lift=.0, bev=.004, back=True, bone=sb, edge=.2, name='knee', lstep=.03, shape=bow); kr = Flat(kp.o, kp.x, kp.y, lambda u, v: bow(u, v)); add(rim(kr, [(a_ * .955, b_ * .955) for a_, b_ in ot], .0044, .0058, M['iris'], sb, lift=.011))
        def gem(u, v): u = abs(u); return max(min(.040 - .30 * abs(v), .040 - 1.02 * max(0, u - .020) - .34 * abs(v)), .001) + bow(u, v)
        def facet(p, n, k=k):
            u, v = (p.x - k.x) * s, p.z - k.z - .004; side = max(0, abs(u) - .020) * 1.02 + .04 * abs(v) > .0016 + .004 * (v > 0); c_ = ('#5B4C86' if u > 0 and s > 0 else '#2B3552') if side else '#A4AEBD' if v > 0 else '#36415F'; return mixc(c_, '#5C6784', .25 * max(0, min(1, .5 + fbm(p, 20))))
        add(plate(kp, [(a * .86, b * .88) for a, b in ot], M['paint'], sb, facet, .008, .009, .003, .006, gem, sink=.016, name='kneecap', edge=.5)); [add(plate(kp, [(a * u_ + du, v_) for a, v_ in ((-.008, -.006), (.008, -.006), (.008, .006), (-.008, .006))], M['steel'], sb, 'gun', .004, .019 + dz, .002, .004, lambda u, v: gem(u, v), name='kneebit')) for u_, du, dz in (() if 1 else ((1, 0, 0),))]
        # shin armour: one bent shell cut into a front, an inner and an outer panel, a silver notch under the knee, calf plate and straps
        rid = lambda u, v: .012 * max(0, 1 - abs(u - 88) / 46) + .004 * float(smoothstep(.24, .09, v)); ln = lambda l: l
        PL(sh, [(64, .186), (88, .196), (112, .186), (108, .300), (114, .362), (88, .340), (62, .362), (68, .300)], col=nebula('#25335A', '#2C3C68', .6, 9, s), th=.010, lift=.020, bev=.0025, step=.012, bone=sb, shape=rid, name='shin')
        PL(sh, [(64, .134), (112, .134), (112, .180), (88, .190), (64, .180)], col='#232A42', th=.006, lift=.020, bev=.002, bone=sb, edge=.5, shape=rid, name='shin')
        PL(sh, [(62, .140), (40, .100), (26, .078), (2, .088), (-6, .135), (8, .200), (16, .300), (18, .366), (58, .368), (64, .300), (60, .188)], col=vio, th=.010, lift=.019, bev=.0025, bone=sb, shape=rid, name='shin'); PL(sh, [(114, .140), (136, .100), (150, .078), (172, .088), (176, .135), (154, .190), (148, .215), (140, .300), (132, .366), (118, .368), (112, .300), (116, .188)], col=nebula('#242C48', '#303660', .7, 12, s), th=.010, lift=.019, bev=.0025, bone=sb, shape=rid, name='shin')
        PL(sh, [(24, .070), (38, .090), (62, .126), (88, .133), (114, .126), (138, .090), (152, .070), (154, .080), (140, .102), (115, .139), (88, .147), (61, .139), (36, .102), (22, .080)], mat=M['steel'], col='silver', th=.016, lift=.019, bev=.002, bone=sb, edge=0, shape=rid, name='notch')
        PL(sh, [(-10, .096), (-34, .135), (-30, .235), (-8, .345), (12, .372), (12, .300), (4, .215), (-10, .140)], col=nebula('#2E3560', '#4E4680', .5, 12, s), th=.008, lift=.016, bev=.002, bone=sb, name='shin'); PL(sh, [(158, .196), (178, .212), (168, .245), (160, .345), (136, .372), (146, .300)], col=neb, th=.008, lift=.016, bev=.002, bone=sb, name='shin')
        for u, v in ((8, .118), (164, .120)): add(bolt(sh, u, v, .0075, M['steel'], sb, lift=.028))
        PL(sh, [(-40, .086), (-90, .072), (-160, .086), (-178, .130), (-165, .190), (-90, .222), (-42, .196), (-36, .135)], col=neb, th=.009, lift=.014, bone=sb, step=.014, name='calf')
        for v in (.236, .305): add(sleeve(sh, v, v + .024, .0165, M['leather'], sb, 'strap', 28, 3, .004, 'strap', tris=130))
    add(sleeve(x.limb['shin.L'], .05, .37, .009, M['under'], 'shin.L', 'under', 24, 14, .003, 'sock', tris=180)); add(sleeve(x.limb['shin.R'], .05, .37, .009, M['under'], 'shin.R', 'under', 24, 14, .003, 'sock', tris=180))
    for s in (1, -1): P += shoe(x, s)
    return P
# ---------------------------------------------------------------- boots: (metres ahead of the ankle, half width, top)
SEC = [(-.086, .020, .100), (-.078, .034, .148), (-.058, .042, .168), (-.030, .0455, .172), (.000, .046, .166), (.030, .045, .150), (.060, .0455, .126), (.090, .047, .108), (.120, .050, .099), (.150, .0515, .092), (.180, .048, .080), (.203, .038, .064), (.216, .022, .050)]
def shoe(x, s):
    """One heavy boot: leather upper, blue instep and heel plates, dark toe cap, thick grey sole with cut lugs."""
    M = x.M; P = []; L = 'LR'[s < 0]; fb, tb = 'foot.' + L, 'toe.' + L; a = x.at('ankle', s); b = x.at('toe', s); d = V((b.x - a.x, b.y - a.y, 0)).normalized(); r = V((-d.y, d.x, 0)); r = r if r.x * s > 0 else -r; o0 = V((a.x, a.y, 0)); Y = [q[0] for q in SEC]; hw = lambda y: float(np.interp(y, Y, [q[1] for q in SEC])); tp = lambda y: float(np.interp(y, Y, [q[2] for q in SEC]))
    bend = lambda y: .006 * math.sin(max(0, y) / .216 * math.pi) * -1                                                              # feet curve a little inwards
    def up(w, t): y = Y[0] + (Y[-1] - Y[0]) * (.5 - .5 * math.cos(math.pi * t)); c, n = math.cos(w), math.sin(w); H = tp(y); z0 = .024; return o0 + d * y + r * (bend(y) + (abs(c) ** .78) * (1 if c > 0 else -1) * hw(y) * (1 - .10 * max(0, n))) + V((0, 0, z0 + (H - z0) * max(0, n) ** .80 if n > 0 else z0 + .004 * n))
    def wt(o):
        nm = [fb, tb]; yv = (co(o) - np.array(o0)) @ np.array(d); yb = (x.at('ball', s) - o0).dot(d); w = smoothstep(yb - .022, yb + .022, yv); set_weights(o, nm, np.stack([1 - w, w], 1)); return o
    o = ring_sheet('boot', 40, 34, up); fill_(o); outward(o); toe = lambda p: (p - o0).dot(d)
    def col(p, n): y = toe(p); c_ = mixc('#26282F', '#30343F', .5 + .8 * fbm(p, 18)); return mixc(c_, '#3A3D45', .5 * float(smoothstep(.150, .156, y)))
    paint(o, M['boot'], col); bb = bvh_of(o); o['tris'] = 560; P.append(wt(o))
    # sole: outline of the foot, lugs cut round the bottom edge, raised bumper at the toe and the heel
    n = 120; pr = []
    for i in range(n): w = 2 * math.pi * i / n; c, q = math.cos(w), math.sin(w); y = .065 + q * .158; h_ = hw(max(Y[0], min(Y[-1], y))); pr.append((y, c, max(.012, h_ + .006)))
    def sl(w, t):
        i = int(round(w / (2 * math.pi) * n)) % n; y, c, h_ = pr[i]; e_ = abs(c) ** .45 * (1 if c > 0 else -1); lug = (i % 8) < 2; top = .036 + .020 * float(smoothstep(.150, .185, y)) + .010 * float(smoothstep(-.045, -.070, y)); arch = .016 * float(smoothstep(-.012, .004, y) * smoothstep(.060, .040, y)); z = [(.010 if lug else 0) + arch, .012 + arch * .7, top - .003, top][min(3, int(round(t * 4)))] if t < .99 else top; ins = [0, .002, .002, 0][min(3, int(round(t * 4)))] if t < .99 else -.006; k_ = 1 - (.004 if lug and t < .1 else 0) / h_
        return o0 + d * (y + (ins if y > .065 else -ins)) + r * (bend(y) + e_ * (h_ + ins) * k_) + V((0, 0, z))
    o = ring_sheet('sole', n, 5, sl); fill_(o); outward(o); o.data.set_sharp_from_angle(angle=35 * D2R); paint(o, M['sole'], lambda p, n_: mixc('#3E4048', '#6E6F78', float(smoothstep(.024, .038, p.z)) * .8)); o['tris'] = 420; P.append(wt(o))
    top = Top(bb, x.at('ankle', s), x.at('toe', s)); neb, vio = nebula('#293864', '#3E3F76', .6, 15, s), nebula('#2A3050', '#363660', .6, 14, s); PL = lambda u, o, **k: P.append(plate(u, o, k.pop('mat', M['paint']), k.pop('bone', fb), **k))
    PL(top, [(-.074, .030), (-.040, .030), (0, .022), (.040, .030), (.074, .030), (.076, .066), (.040, .098), (0, .104), (-.040, .098), (-.076, .066)], col=neb, th=.011, lift=.005, bev=.003, name='instep'); PL(top, [(-.018, .112), (.018, .112), (.021, .140), (-.021, .140)], col='#3A4056', th=.004, lift=.002, bev=.0015, name='tongue')
    for q in (1, -1): PL(top, [(q * .050, .112), (q * .068, .100), (q * .072, .135), (q * .052, .142)], col='#2C3144', th=.003, lift=.002, bev=.0012, name='tongue'); P.append(bolt(top, q * .070, .050, .0065, M['steel'], fb, 'gun', lift=.018))
    hb = Heel(bb, o0, d, r); PL(hb, [(-62, .050), (62, .050), (58, .100), (40, .165), (0, .180), (-40, .165), (-58, .100)], col=neb, th=.008, lift=.004, bev=.003, back=True, name='heel'); q = [top.at(u, .158 - 6 * u * u, .0015)[0] for u in np.linspace(-.066, .066, 25)]; o = tube('seam', q, .0016, 5); paint(o, M['boot'], color=hexc('#14151A')); o['tris'] = 60; P.append(wt(o))
    return P
def fill_(o):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free()
class Heel(On):
    """Round the back of the boot: u degrees from straight behind, v height."""
    def __init__(s, b, o, d, r): s.b, s.o, s.d, s.r_ = b, o, d, r; s.k = (.045 * D2R, 1.)
    def out(s, u, v): a = u * D2R; return -s.d * math.cos(a) + s.r_ * math.sin(a)
    def p(s, u, v): m = s.o - s.d * .030 + V((0, 0, min(v, .150))); q = s.out(u, v); h = s.b.ray_cast(m, q, .2); return (h[0] if h[0] is not None else m + q * .045) + V((0, 0, v - min(v, .150)))
class Flare(On):
    """The trunk, opening out below height z0 like a skirt: for the hip plates."""
    def __init__(s, on, out, z0, k, side=(28, 62, .016)): s.q = on; s.o_, s.z0, s.kk, s.sd = out, z0, k, side; s.k = on.k
    def p(s, u, v): w = max(v, s.z0 - .03); return s.q.a + s.q.d * (v - s.q.z0) + s.q.dir(u) * (s.q.r(u, w) + .004 + s.o_ * max(0, (s.z0 - v) / s.kk) ** .8 + s.sd[2] * float(smoothstep(s.sd[0], s.sd[1], u)) * float(smoothstep(.955, .84, v)))
    def out(s, u, v): return s.q.out(u, v)
class On2(On):
    """A surface with the facets of a plate laid on it, for the moulding along its edge."""
    def __init__(s, on, f): s.q = on; s.f = f; s.k = on.k
    def p(s, u, v): return s.q.p(u, v) + s.q.out(u, v) * s.f(u, v)
    def out(s, u, v): return s.q.out(u, v)
class Top(On):
    """A foot seen from above and in front: u across, v along from the ankle to the toes."""
    def __init__(s, b, a, c): s.b = b; s.a = V(a); d = V(c) - s.a; d.z = 0; s.d = d.normalized(); s.r_ = V((-s.d.y, s.d.x, 0)) * (1 if -s.d.y > 0 else -1)
    def p(s, u, v):
        m = s.a + s.d * v + V((0, 0, -.045)); w = u / .045; d = (s.r_ * math.sin(w * 1.0) + V((0, 0, 1)) * math.cos(w * 1.0) - s.d * 0).normalized(); h = s.b.ray_cast(m, d, .25); return h[0] if h[0] is not None else m + d * .07
    def out(s, u, v): return (V((0, 0, 1)) + s.r_ * u * 18).normalized()
