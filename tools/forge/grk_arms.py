"""Grokium's forearms and hands: black segmented under-arm, silver-white bracers (a long winged one on the right, a stepped block on the left), a ring of light near each elbow,
gunmetal gloves with ring joints and finger plates, and a round light in each palm. u = 0 back of the arm and hand, 90 front (thumb side), 180 palm side; v = metres from the elbow."""
from grk_tools import *
FR = [.0545, .0515, .0475, .0430, .0385, .0365]
def arm(x, s):
    M, J = x.M, x.J; S = 'L' if s > 0 else 'R'; farm, hand = 'farm.' + S, 'hand.' + S; m = lambda k: V((J[k][0] * s, J[k][1], J[k][2])); el, wr, ha = m('elbow'), m('wrist'), m('hand'); P = Pipe(el, wr, FR, s, .96); L = P.L; parts = []; k = P.k[0]
    def add(o, t=1.3): o['texel'] = t; parts.append(o); return o
    # under-arm: black segments, drawn into the maps of one plain tube
    def tb(n, seg, fine):
        vs = np.linspace(.034, L - .004, n); R = np.zeros((n, seg, 3))
        for i, v in enumerate(vs):
            for j in range(seg):
                u = 360 * j / seg; g = 0.
                if fine: a = (v - .09) / .040; c = abs(a - round(a)) * .040; b = ((u + (18 if round(a) % 2 else 0)) / 45); d = abs(b - round(b)) * 45 * k; g = -.0030 * max(math.exp(-(c / .0016) ** 2), math.exp(-(d / .0016) ** 2)) + .0008
                R[i, j] = P.at(u, v, g)[0]
        o = turn_(grid('underarm', R, True), P); dye(o, M['gun'], '#1E2226', .1, 30); return o
    o = tb(5, 14, False); h = tb(150, 200, True); tint(h, np.array(c_('#22272B')) * np.clip(.62 + .5 * nz(co(h), 26, s, 3), .2, 1.3)[:, None]); late(o, h); rigid(o, farm); add(o)
    # the ring near the elbow: two grey steel bands with a channel of light between them
    for v0, v1, off, c in ((.040, .066, [.0085, .0105], '#7E888E'), (.080, .112, [.0105, .0050], '#A3ADB2')): add(sleeve(P, v0, v1, off, M['silver'], farm, c, .005, seg=18, rows=2, lips=(v0 + .004, v1 - .004), edge=.5, rim='#EEF4F5', name='ringband'))
    R = np.stack([[P.at(360 * i / 30, v, l)[0] for i in range(30)] for v, l in ((.064, .0085), (.069, .0112), (.077, .0112), (.082, .0085))]); o = turn_(grid('ring', R, True), P); paint(o, M['glow']); tint(o, np.repeat(np.array([(.30, .66, .74), (.90, 1, 1), (.90, 1, 1), (.30, .66, .74)]), 30, 0)); rigid(o, farm); parts.append(o)
    # wrist: dark steel collar and a silver one
    add(sleeve(P, L - .052, L - .024, [.0075, .0095], M['silver'], farm, '#A9B3B8', .005, seg=16, rows=2, lips=(L - .047, L - .029), edge=.6, rim='#F2F7F8', name='cuff')); add(sleeve(P, L - .026, L + .010, [.0085, .0070], M['steel'], farm, '#4A5258', .005, seg=16, rows=2, lips=(L - .018, L - .004), edge=.5, rim='#9AA5AB', name='cuff'))
    if s < 0:                                                                # the long wing
        ol = [(104, .205), (92, .188), (66, .172), (44, .150), (35, .122), (42, .090), (56, .062), (52, .036), (30, .014), (8, -.020), (-12, -.064), (-30, -.030), (-52, .020), (-70, .070), (-84, .125), (-94, .170), (-104, .205)]
        sh = lambda u, v: .006 + max(0, .05 - v) * .20 + .006 * math.exp(-((u + 8) / 26) ** 2) * min(1, max(0, v + .06) / .06)
        cut = [(6, .004), (28, .034), (34, .064), (24, .096), (22, .122), (38, .146), (64, .168), (86, .184), (56, .178), (26, .162), (6, .136), (2, .104), (14, .070), (10, .036)]
        o = plate(P, ol, M['silver'], farm, '#DCE2E5', .0065, .0080, .0032, shape=sh, crest=[[(-34, .060, .0045), (-38, .120, .0055), (-30, .175, .004)]], edge=.7, rim='#FFFFFF', name='wing', back=True, step=.005, lstep=.020); hi = bpy.data.objects[o['hi']]; flow(P, hi, cut, '#77848B', .0034); add(o, 1.7); lit = [(14, .030), (27, .048), (28, .068), (18, .098), (17, .122), (32, .144), (54, .164), (44, .166), (24, .152), (11, .130), (9, .100), (18, .070), (17, .050)]
        add(plates.lamp(over(o), lit, M['glow'], farm, '#8FDCE8', '#F0FFFF', .0010, .008)); [groove(over(o), l, .0015, .0011) for l in ([(-16, .0), (-20, .05), (-22, .11), (-14, .165)], [(-52, .045), (-60, .10), (-70, .15)], [(34, .020), (44, .040), (48, .060)])]
        add(plate(P, [(-96, .15), (-70, .060), (-100, .050), (-128, .09), (-130, .16)], M['silver'], farm, '#8E989D', .005, .006, .0025, edge=.5, rim='#DDE6E8', name='wingunder'), 1.3)
    else:                                                                    # the stepped block with a slot of light
        b0 = [(-62, .050), (-50, .036), (46, .036), (62, .052), (60, .150), (40, .182), (-40, .182), (-60, .150)]; add(plate(P, b0, M['silver'], farm, '#AEB7BC', .0085, .0100, .003, edge=.6, rim='#FFFFFF', name='block', back=True, lstep=.026), 1.5)
        b1 = [(-44, .060), (-32, .048), (32, .048), (44, .062), (36, .118), (22, .134), (-22, .134), (-36, .118)]; o = plate(P, b1, M['silver'], farm, '#D2D9DC', .0125, .0180, .004, crest=[[(-26, .068, .004), (26, .068, .004)], [(-20, .112, .002), (20, .112, .002)]], edge=.7, rim='#FFFFFF', name='block', lstep=.026); add(o, 1.5); top = over(o)
        add(plates.lamp(top, [(-20, .078), (20, .078), (16, .086), (-16, .086)], M['glow'], farm, '#9BE6F0', '#F0FFFF', .0012, .010)); add(plate(P, [(-30, .140), (30, .140), (24, .176), (-24, .176)], M['silver'], farm, '#8B969C', .006, .0185, .0025, edge=.6, rim='#F2F7F8', name='block', lstep=.026))
        [plates.bolt(top, u, .060, .0032, M['steel'], host=o) for u in (-28, 28)]
    parts += glove(x, s, farm, hand); return parts
def turn_(o, P): c = co(o); ax = np.array(P.a) + np.outer((c - np.array(P.a)) @ np.array(P.d), np.array(P.d)); ((normals(o) * (c - ax)).sum(1).mean() < 0) and o.data.flip_normals(); return o
def flow(on, hi, outline, col, depth):
    """Sinks a smoothly outlined hollow into the full-detail mesh and darkens it, with a bright lip."""
    Q = curve(np.array(outline + outline[:1]), 160); p3 = np.array([on.p(u, v) for u, v in Q]); k = np.array(on.k); q = Q * k; c = co(hi); a = np.array(on.a); d = np.array(on.d); v = (c - a) @ d; r = c - a - np.outer(v, d); u = np.degrees(np.arctan2(r @ np.array(on.Y), r @ np.array(on.X))); w = np.c_[u, v] * k; ins = plates._inside(w, q); ds = sl.cKDTree(q).query(w)[0]; sd = np.where(ins, ds, -ds)
    n = r / np.linalg.norm(r, axis=1, keepdims=True); rr = np.linalg.norm(r, axis=1); top = rr > np.percentile(rr, 20); set_co(hi, c - n * (depth * smoothstep(-.0005, .0035, sd))[:, None]); at = hi.data.color_attributes['Col'].data; C0 = np.empty(len(c) * 4); at.foreach_get('color', C0); C0 = C0.reshape(-1, 4)[:, :3]; t = smoothstep(.0005, .003, sd)[:, None]; l = np.exp(-((sd + .0012) / .0012) ** 2)[:, None] * .5
    tint(hi, C0 * (1 - t) + np.array(c_(col)) * t + l * (1 - C0)); return hi
def slim(o, x, S):
    """Thins the fingers of the glove so they stay inside their armour."""
    nm, W = weights_of(o); P = co(o); b = x.rig.data.bones
    for i in range(5):
        for j in range(3):
            n = f'f{i}{j}.{S}'
            if n not in nm: continue
            a, c = np.array(b[n].head_local), np.array(b[n].tail_local); d = (c - a) / np.linalg.norm(c - a); t = (P - a) @ d; ax = a + np.outer(t, d); k = W[:, nm.index(n)][:, None]; P = P + (ax - P) * k * (.34 if i else .30)
    set_co(o, P)
def glove(x, s, farm, hand):
    M, J, b = x.M, x.J, x.rig.data.bones; S = 'L' if s > 0 else 'R'; parts = []; H = lambda n: b[n + '.' + S].head_local.copy(); T = lambda n: b[n + '.' + S].tail_local.copy(); wr, ha = H('hand'), T('hand'); ax = (ha - wr).normalized()
    hm = hand_mesh(x.body, J, off=.0024, wrist=.012); delete_faces(hm, lambda c, n, f: c.x * s > 0); copy_weights(x.body, hm, 1); slim(hm, x, S); dye(hm, M['gun'], '#69727A', .14, 40); hm['tris'] = 780; hm['texel'] = 1.3; wrinkle(hm, .0005, .010); parts.append(hm)
    kn = (H('f40') - H('f10')).normalized(); kn = (kn - ax * kn.dot(ax)).normalized(); pal = kn.cross(ax); pal = pal if pal.dot(V((-s, 0, 0))) > 0 else -pal; hb = bvh_of(hm); mid = (H('f10') + H('f40')) / 2
    # finger armour: three segments each, ring joints between them
    for i in range(5):
        r0 = [.0134, .0116, .0118, .0114, .0104][i]; base = H(f'f{i}0')
        for j in range(3):
            n = f'f{i}{j}'; a, c = H(n), T(n); d = c - a; Ln = d.length; d.normalize(); r = r0 * (1 - .09 * j); mt = Matrix.Translation(a) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
            if j < 2: lo = [(r * .96, .10 * Ln), (r * 1.06, .30 * Ln), (r * .92, .88 * Ln)]; hi = [(r * .80, .05 * Ln), (r * .98, .07 * Ln), (r * 1.02, .12 * Ln), (r * 1.08, .16 * Ln), (r * 1.08, .24 * Ln), (r * 1.0, .28 * Ln), (r * 1.03, .34 * Ln), (r * .99, .6 * Ln), (r * .93, .86 * Ln), (r * .84, .92 * Ln)]
            else: lo = [(r * .98, .08 * Ln), (r * 1.08, .30 * Ln), (r * .98, .75 * Ln), (r * .60, 1.10 * Ln), (.0003, 1.20 * Ln)]; hi = [(r * .84, .03 * Ln), (r * 1.02, .06 * Ln), (r * 1.10, .12 * Ln), (r * 1.10, .22 * Ln), (r * 1.01, .26 * Ln), (r * 1.06, .34 * Ln), (r * 1.03, .6 * Ln), (r * .92, .85 * Ln), (r * .72, 1.04 * Ln), (r * .40, 1.16 * Ln), (.0003, 1.20 * Ln)]
            l, h = turned('finger', lo, 8, mt), turned('finger', hi, 40, mt); dye(l, M['gun'], '#8A949A'); z = (co(h) - np.array(a)) @ np.array(d) / Ln; k = np.where(z < .10, .30, np.where(z < .25, 1.15, .86)); dye(h, M['gun'], '#8A949A'); tint(h, np.array(c_('#8A949A')) * (k * np.clip(1 + .35 * nz(co(h), 60, i, 3), .4, 1.6))[:, None]); late(l, h); rigid(l, f'{n}.{S}'); l['texel'] = 1.25; l['nocull'] = 1; parts.append(l)
    # knuckle guard and the plate on the back of the hand
    on = Round(hb, wr, wr.lerp(mid, 1.02), s, lo=-.01, hi=.02, reach=.07, soft=(2, 2)); ub = math.degrees(math.atan2((-pal).dot(on.Y), (-pal).dot(on.X))); k = on.k[0]; Lh = on.L; q = lambda l: [(ub + a / k, v) for a, v in l]
    if s < 0: c, rim = '#B9C2C7', '#FFFFFF'
    else: c, rim = '#8D979C', '#E6EEF0'
    o = plate(on, q([(-.030, .020), (.030, .020), (.034, .050), (.031, Lh - .012), (.018, Lh - .002), (-.018, Lh - .002), (-.031, Lh - .012), (-.034, .050)]), M['silver'], hand, c, .0065, .0045, .003, crest=[[(ub - .016 / k, .034, .003), (ub + .016 / k, .034, .003)], [(ub - .018 / k, Lh - .022, .0035), (ub + .018 / k, Lh - .022, .0035)]], edge=.6, rim=rim, name='handplate', back=True, lstep=.022); o['texel'] = 1.5; parts.append(o)
    for i in range(1, 5):                                                      # one small steel cap per knuckle
        p = H(f'f{i}0') - pal * .010; d = (T(f'f{i}0') - H(f'f{i}0')).normalized(); w = .0085; u = kn; n = -pal; A = p - d * .011; B = p + d * .013; pts = [A + u * w - n * .003, A - u * w - n * .003, B + u * w * .8 - n * .003, B - u * w * .8 - n * .003, A + u * w * .6 + n * .0045, A - u * w * .6 + n * .0045, B + u * w * .5 + n * .0035, B - u * w * .5 + n * .0035]; o = hull(pts, M['silver'], f'f{i}0.{S}', '#8D979D', .0018, rim='#E6EEF0', name='knuckle'); parts.append(o)
    # the light in the palm
    c = wr.lerp(mid, .52) ; h = hb.ray_cast(c, pal, .06); c = (h[0] if h[0] else c + pal * .018); n = pal; lo = [(.0235, -.004), (.0225, .0030), (.0175, .0040), (.0165, .0015)]; o = plates._lathe('palmring', c, n, lo, 16, M['steel'], '#5A646A'); hi = plates._lathe('palmring', c, n, [(.0235, -.004), (.0235, .0016), (.0222, .0032), (.0205, .0032), (.0200, .0022), (.0190, .0022), (.0185, .0038), (.0172, .0038), (.0165, .0015)], 64, M['steel'], '#7D888E')
    for e in (o, hi): f = co(e); rr = f - np.array(c); rr -= np.outer(rr @ np.array(n), np.array(n)); ((normals(e)[:16] * rr[:16]).sum() < 0) and e.data.flip_normals()
    rigid(late(o, hi), hand); parts.append(o); g = plates._lathe('palm', c, n, [(.0170, .0020), (.0140, .0036), (.0080, .0050), (0, .0054)], 18, M['glow'], '#FFFFFF'); r = np.linalg.norm(co(g) - np.array(c), axis=1); tint(g, np.where(r[:, None] > .0155, (.42, .82, .90), (1., 1., 1.))); rigid(g, hand); parts.append(g); return parts
def build(x): return arm(x, 1) + arm(x, -1)
