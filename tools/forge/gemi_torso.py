"""Gemi's chest, back and waist: dark undersuit, blue and violet plates, the chest star, light strips, shoulder straps, and the two ribbons of star dust."""
from gemini import *
RIBBON = dict(auraA=[(.120, .105, 1.170), (.26, .20, 1.12), (.42, .27, 1.05), (.59, .31, 1.05), (.76, .33, 1.09), (.93, .33, 1.10), (1.10, .32, 1.05)], auraB=[(.110, .110, 1.120), (.22, .20, .98), (.36, .27, .86), (.52, .31, .78), (.69, .33, .75), (.85, .33, .70), (.99, .32, .60)])
def chains(J): return [dict(name=n, parent='chest', pts=p) for n, p in RIBBON.items()]          # bones auraA0..5 and auraB0..5: springs, root behind his left ribs
def trunk(x):
    """A closed dark body inside the vest from belt to neck, carried like the vest: whatever an armhole or the shoulder plate opens up, there is his body behind it. (Idea and outline from clw_torso.trunk)"""
    Q = co(x.body); nm, W = weights_of(x.body); arm = W[:, [i for i, n in enumerate(nm) if n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'))]].sum(1); Q = Q[(arm < .55) & (abs(Q[:, 0]) < .195) & (Q[:, 2] > .94) & (Q[:, 2] < 1.50)]; zs = np.array([1.00, 1.05, 1.10, 1.15, 1.20, 1.245, 1.285, 1.32, 1.35, 1.378, 1.402, 1.425]); K = 22; A = np.arange(K) / K * 2 * math.pi; U = np.stack([np.sin(A), -np.cos(A)], 1); R = []
    for z in zs: d = Q[abs(Q[:, 2] - z) < .014][:, :2] - (0, .012); s_ = (d @ U.T).max(0); D_ = np.cos(A[:, None] - A[None]); R.append(np.where(D_ > .15, s_[None] / np.maximum(D_, .15), 9).min(1))            # the taut outline of every section, no hollow where the arm was
    R = gaussian_filter(np.array(R), (.5, .5), mode=('nearest', 'wrap')) - .007; P = np.stack([U[:, 0] * R, .012 + U[:, 1] * R, zs[:, None] + 0 * R], -1); b = bvh_of(x.body)
    for i in range(len(zs)):                                                   # never outside his own skin
        for k in range(K):
            p = V(P[i, k]); h, n_, _, d = b.find_nearest(p); s_ = (p - h).dot(n_); P[i, k] = np.array(p - n_ * max(0, s_ + .006)) if d < .035 else P[i, k]
    o = from_data('trunk', P.reshape(-1, 3), [(i * K + q, i * K + (q + 1) % K, (i + 1) * K + (q + 1) % K, (i + 1) * K + q) for i in range(len(zs) - 1) for q in range(K)] + [tuple(range(K))[::-1], tuple((len(zs) - 1) * K + q for q in range(K))]); outward(o); copy_weights(x.body, o); no_arms(o); paint(o, x.M['under'], color=C['under']); o['tris'] = 99999; o['nocull'] = 1; o['texel'] = .4; return o
def parts(x):
    M, T, F, B = x.M, x.trunk, x.front, x.back; P = []; add = P.append; PL = lambda u, o, **k: add(plate(u, o, k.pop('mat', M['paint']), k.pop('bone', 'chest'), **{**(dict(grow=.0032, sink=.012, edge=.45, rim='#5E78C4', bev=.0022) if u is T and 'mat' not in k else {}), **k}))
    # ---- undersuit
    o = shell(x.body, lambda c, n, f: .935 < c.z < 1.46 and abs(c.x) < .235 and (abs(c.x) < .185 or x.armness(c) < .5), lambda c: .004, 'suit', 2); q = no_arms(copy_weights(x.body, o), 'chest'); c, n = x.NECK; trim(o, c, -n)
    for s in (1, -1): c, n = x.ARMHOLE; c, n = V((c.x * s, c.y, c.z)) + V((n.x * s, n.y, n.z)) * .008, V((-n.x * s, -n.y, -n.z)); trim(o, c, n)
    solidify(o, .003, -1); copy_weights(x.body, o); no_arms(o); paint(o, M['under'], color=C['under']); o['tris'] = 1080; add(o); add(trunk(x))
    for s in (1, -1):                                                          # a rolled edge round each arm hole
        c, n = x.ARMHOLE; c, n = V((c.x * s, c.y, c.z)), V((n.x * s, n.y, n.z)); a = V((0, 1, 0)); b = n.cross(a).normalized(); ds = [a * math.cos(2 * math.pi * i / 32) + b * math.sin(2 * math.pi * i / 32) for i in range(32)]
        r = np.array([(lambda h: h[3] if h[0] else .07)(x.bvh.ray_cast(c, d, .12)) for d in ds]); r = np.minimum(np.maximum(gaussian_filter(r, 2.2, mode='wrap'), r - .004) + (.0095 if s < 0 else .007), .090 if s < 0 else .086); pt = [c + d * q for d, q in zip(ds, r)]
        o = tube('hole', pt + pt[:1], .0100, 8, False, flat=(1.7, .9), up=tuple(n)); paint(o, M['leather'], color=C['strap']); weld(o, .0006); q = co(o); nq = normals(o); i0 = int(np.argmin(q @ np.array(a))); nq[i0] @ np.array(a) > 0 and o.data.flip_normals(); o['nocull'] = 1; o['tris'] = 420; add(rigid(o, 'chest'))
    # ---- both sides alike: outlines in (degrees round the trunk, height)
    for s in (1, -1):
        m = lambda l: [(u * s, z) for u, z in l]; L = 'LR'[s < 0]; neb = nebula('#243A74', '#40418C', .6, 9, s); vio = nebula('#6E56A8', '#313C78', .55, 12, 3 + s)
        PL(T, m([(2.5, 1.222), (22, 1.204), (24, 1.224), (56, 1.302), (52, 1.362), (37, 1.376), (20, 1.362), (9, 1.338), (2.5, 1.322)]), col=neb, th=.013, lift=.006, bev=.0024, step=.008, shape=lambda u, v: .007 * math.exp(-((abs(u) - 28) / 22) ** 2 - ((v - 1.285) / .045) ** 2), name='pec')
        PL(T, m([(57, 1.298), (63, 1.246), (46, 1.192), (24, 1.201), (25.5, 1.221)]), col=vio, th=.013, lift=.006, bev=.0024, shape=lambda u, v: .004 * max(0, 1 - abs(v - 1.222 - (abs(u) - 40) * .0017) / .02), name='pec')
        PL(T, m([(18, 1.197), (35, 1.188), (31, 1.165), (11.5, 1.171)]), col=nebula('blue', hexc('#3F5A88'), .9, 20), th=.008, bone='chest', name='block')
        PL(T, m([(35, 1.184), (60, 1.222), (67, 1.238), (75, 1.212), (64, 1.180), (45, 1.147)]), col=vio, th=.010, name='rib')
        PL(T, m([(45.5, 1.143), (63, 1.176), (73, 1.166), (66, 1.118), (54, 1.116)]), col=vio, th=.010, bone='spine', name='rib')
        PL(T, m([(70, 1.236), (77, 1.212), (74, 1.176), (96, 1.180), (98, 1.240)]), col=neb, th=.009, name='rib'); PL(T, m([(75, 1.170), (70, 1.140), (104, 1.142), (106, 1.174)]), col=neb, th=.009, bone='spine', name='rib')
        PL(T, m([(43, .955), (46, 1.030), (51, 1.064), (62, 1.086), (104, 1.100), (108, .955)]), col=vio, th=.009, bone='spine', name='waist')
        for i, (l, bn) in enumerate(((((2, 1.150), (14, 1.166), (31, 1.157), (26, 1.121), (2, 1.103)), 'spine'), (((2, 1.096), (19, 1.115), (28, 1.105), (26, 1.070), (2, 1.048)), 'spine'), (((2, 1.041), (19, 1.061), (27, 1.050), (25, .965), (2, .960)), 'hips'))):
            PL(T, m(l), col=nebula('abs', None, 0, 16, i), th=.010, lift=.004, bev=.0022, bone=bn, edge=.25, name='abs')
            if i: add(bolt(T, 22 * s, l[1][1] - .012, .0035, M['glow'], bn, 'strip', lift=.014, name='screw'))
        for a, b in (((45, 1.126), (37, 1.097)), ((37, 1.097), (29, .965))): pass
        PL(T, m([(41.5, 1.128), (46, 1.128), (39, 1.097), (32, .965), (28, .965), (34.5, 1.096)]), mat=M['glow'], col='strip', th=.006, lift=.003, bev=.001, edge=0, bone='spine', name='strip')
        # shoulder strap over the shoulder, with a buckle in front
        PL(x.yoke, [(s * .088, 24), (s * .142, 24), (s * .136, 90), (s * .136, 155), (s * .086, 155), (s * .082, 90)], col=vio, th=.009, lift=.010, bev=.003, step=.012, back=True, name='strap')
        PL(x.yoke, [(s * .080, 32), (s * .150, 32), (s * .148, 52), (s * .080, 52)], mat=M['steel'], col='gun', th=.016, lift=.012, bev=.004, edge=.6, back=True, name='buckle'); PL(x.yoke, [(s * .094, 37), (s * .136, 37), (s * .135, 47), (s * .094, 47)], mat=M['steel'], col='silver', th=.004, lift=.028, bev=.002, edge=0, name='buckle')
        # back: blades, ribs, flanks
        bk = lambda l: [(180 - u, z) if s > 0 else (-180 + u, z) for u, z in l]
        PL(T, bk([(4, 1.345), (30, 1.360), (58, 1.330), (62, 1.270), (38, 1.225), (4, 1.250)]), col=neb, th=.012, lift=.006, name='blade'); PL(T, bk([(7, 1.240), (38, 1.216), (60, 1.258), (66, 1.200), (40, 1.150), (7, 1.170)]), col=neb, th=.010, name='blade'); PL(T, bk([(7, 1.160), (40, 1.140), (64, 1.180), (70, 1.110), (40, 1.060), (7, 1.080)]), col='abs', th=.009, bone='spine', edge=.25, name='blade')
        PL(T, bk([(7, 1.070), (40, 1.050), (68, 1.095), (70, .955), (7, .955)]), col='abs', th=.008, bone='spine', edge=.25, name='blade')
    for i, z in enumerate(np.linspace(.985, 1.335, 9)): w = .5 * (.35 / 8 - .006); PL(T, [(174.5, z - w), (185.5, z - w), (187, z + w * .4), (180, z + w), (173, z + w * .4)], mat=M['steel'], col='gun', th=.014, lift=.006, edge=.5, bone='spine' if z < 1.16 else 'chest', name='spines')
    PL(T, [(-16.5, 1.201), (16.5, 1.201), (9, 1.172), (-9, 1.172)], col='dark', th=.010, lift=.004, name='block')
    PL(T, [(-1.4, .96), (1.4, .96), (1.4, 1.155), (-1.4, 1.155)], col='under', th=.005, edge=.2, bone='spine', name='abs')
    # silver V under the collar
    PL(T, [(-38, 1.390), (-18, 1.376), (-7, 1.348), (0, 1.338), (7, 1.348), (18, 1.376), (38, 1.390), (36, 1.404), (16, 1.394), (5, 1.366), (0, 1.360), (-5, 1.366), (-16, 1.394), (-36, 1.404)], mat=M['paint'], col='#AAB4C2', th=.012, lift=.008, bev=.003, edge=0, name='vee')
    # the star in its dark socket
    PL(T, [(u / T.k[0], 1.285 + v) for u, v in star4(.084, n=5)], col='under', th=.016, lift=.006, bev=.0024, edge=.5, name='socket', shape=lambda u, v: .004); add(star(T, 0, 1.285, .068, M['star'], 'chest', lift=.026, h=.012))
    PL(T, [(61, 1.203), (64, 1.199), (71.5, 1.221), (68.5, 1.225)], mat=M['glow'], col='strip', th=.004, lift=.012, bev=.001, edge=0, name='strip')
    # ---- ribbons: colour tells the shader where it is, along = (r - .25) / .4, across = (b - .8) / .2
    for n, c in x.chains.items():
        if not n.startswith('aura'): continue
        pts = [V(p) for p in c['pts']]; N = 34; sp = spline(pts, N); K = 5; vs, cs = [], []
        for i, p in enumerate(sp):
            t = i / (N - 1); d = (sp[min(i + 1, N - 1)] - sp[max(i - 1, 0)]).normalized(); w = .020 + .070 * float(smoothstep(0, .5, t)) + .035 * float(smoothstep(.6, 1, t)); a = .5 + 1.1 * math.sin(t * 4.2 + (n == 'auraB')); side = (V((0, 0, 1)) - d * d.z).normalized(); side = (side * math.cos(a * .6) + d.cross(side) * math.sin(a * .6))
            for j in range(K): q = j / (K - 1) * 2 - 1; fork = .085 * (1 - abs(q)) * float(smoothstep(.86, 1, t)); vs.append(p + side * (q * w) - d * fork + d.cross(side) * (.016 * math.sin(q * 2.6 + t * 7))); cs.append((.25 + .4 * t, .75 - .4 * t, .8 + .2 * j / (K - 1), 1))
        o = from_data('ribbon', vs, [(i * K + j, i * K + j + 1, (i + 1) * K + j + 1, (i + 1) * K + j) for i in range(N - 1) for j in range(K - 1)]); paint(o, M['aura']); o.data.color_attributes['Col'].data.foreach_set('color', np.array(cs).ravel());
        chain_weights(o, [f'{n}{i}' for i in range(len(pts) - 1)], pts, 'chest'); o['nocull'] = 1; o['tris'] = len(o.data.polygons) * 2; add(o)
        u, v = {'auraA': (136, 1.170), 'auraB': (140, 1.120)}[n]; PL(T, [(u - 9, v - .020), (u + 9, v - .024), (u + 11, v + .020), (u - 7, v + .024)], mat=M['steel'], col='gun', th=.016, lift=.008, edge=.6, name='socket2')
    return P
