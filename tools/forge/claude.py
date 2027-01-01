"""Clawdius: hooded mystic. Silhouette = asterisk halo + hood + cloak. 60% cream wool, 30% near-black indigo, 10% burning orange and gold."""
from core import *

def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .016, .012, .008); F = finger_joints(body, J)
    # a shoto build: athletic, slightly longer legs than the sculpt, broad shoulders
    M = {
        'main': material('main_wool', hexc('#EBDCC4'), .92), 'accent': material('accent_knit', hexc('#E8631C'), .85), 'dark': material('dark_canvas', hexc('#232033'), .8),
        'suit': material('suit_jersey', hexc('#17151F'), .6), 'hide': material('hide_leather', hexc('#1B1718'), .42), 'gold': material('gold_metal', hexc('#E3A83A'), .24, 1), 'petal': material('petal_enamel', hexc('#F97C22'), .26, .3),
        'wrap': material('wrap_linen', hexc('#D9C8AC'), .95), 'void': material('void', (.002, .002, .004), 1), 'glow': material('glow', hexc('#FFE9C9'), 1, 0, hexc('#FFE9C9')), 'core': material('core_glow', hexc('#FF8A33'), 1, 0, hexc('#FF7A22')),
    }
    parts = []
    # cloak: three bone chains so it swings in sections
    cz = [1.36, 1.1, .84, .58, .34]; cl = []
    for n, x, sp in (('capeL', .13, 1.9), ('capeC', 0, 1), ('capeR', -.13, 1.9)): cl.append(dict(name=n, parent='chest', pts=[(x * (1 + (sp - 1) * (i / 4)), .115 + .035 * i, z) for i, z in enumerate(cz)]))
    tail = dict(name='scarf', parent='chest', pts=[(.05, .1, 1.44), (.08, .2, 1.36), (.1, .28, 1.22), (.12, .33, 1.05), (.13, .36, .9)])
    front = dict(name='knot', parent='chest', pts=[(.055, -.16, 1.37), (.065, -.18, 1.26), (.07, -.185, 1.13)])
    tas = dict(name='tassel', parent='hips', pts=[(.12, -.135, .965), (.135, -.15, .87), (.14, -.15, .76)])
    rig = build_rig(J, fingers=F, chains=cl + [tail, front, tas] + eye_bones({'eyeL': (.055, -.14, 1.6), 'eyeR': (-.055, -.14, 1.6)})); nochain = lambda b: not b.startswith(('cape', 'scarf', 'knot', 'tassel', 'eye'))
    auto_weights(body, rig, nochain)

    # ---- trousers: loose martial-arts cut, gathered into shin wraps
    pants = shell(body, lambda c, n, f: .2 < c.z < 1.0 and abs(c.x) < .24, lambda c: .012 + .04 * float(smoothstep(.95, .7, c.z)) * float(smoothstep(.2, .36, c.z)), 'pants', 2)
    simulate(pants, body, frames=38, pin=lambda c: 1. if c.z > .96 or c.z < .235 else 0, grow=.13, gravity=.7); push_out(pants, body, .004); copy_weights(body, pants); split_legs(pants); paint(pants, M['dark'])
    # ---- fitted undersuit on the torso and arms
    suit = dup(body, 'suit'); delete_faces(suit, lambda c, n, f: .9 < c.z < 1.46 and not (abs(c.x) > .28 and c.z < .88)); displace(suit, lambda p, n: .003); paint(suit, M['suit'])
    gloves = hand_mesh(body, J, wrist=.0); paint(gloves, M['hide'])
    boots = boot('boots', body, J, .19); copy_weights(body, boots); paint(boots, M['hide']); so = sole_of('sole', boots); copy_weights(body, so); paint(so, M['hide'], color=(.5, .5, .5))
    sh = []
    for s in (1, -1):
        w = wraps('shin', body, J, .60, .97, 6, s, .050, .0155); copy_weights(body, w); paint(w, M['wrap'], lambda p, n: [.92 + .1 * fbm(p, 60)] * 3); sh.append(w)
        w = wraps('fore', body, J, .3, .97, 7, s, .034, .006, ('elbow', 'wrist')); copy_weights(body, w); paint(w, M['wrap'], lambda p, n: [.92 + .1 * fbm(p, 60)] * 3); sh.append(w)
        for k, zz in ((.24, .012), (.99, .0)):
            a, b = V(J['elbow']), V(J['wrist']); c = a.lerp(b, k); c.x *= s; d = (b - a).normalized(); d.x *= s
            r = torus('cuff', .052 if k < .5 else .041, .0075, seg=32, ring=10); r.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(r, 'farm.' + ('L' if s > 0 else 'R')); paint(r, M['gold']); sh.append(r)

    # ---- mantle: heavy wool poncho over the shoulders, pointed front and back
    def mant(a, v):
        ca, sa = math.cos(a), math.sin(a); r0x, r0y = .085, .09; L = .30 + .1 * (abs(sa) ** 3); w = v ** .85
        x = ca * (r0x + w * .27); y = .015 + sa * (r0y + w * .135); z = 1.455 - w * (L * (.62 + .38 * abs(sa))) - .05 * max(0, w - .0) * abs(ca)
        return (x, y, z + .03 * (1 - w))
    mantle = ring_sheet('mantle', 110, 34, mant); push_out(mantle, body, .012)
    simulate(mantle, body, frames=42, pin=lambda c: 1. if c.z > 1.445 else 0, grow=.05, gravity=1.0, bend=1.2, stiff=18, thick=.008); push_out(mantle, body, .008)
    S = Surf(mantle, 110, 34, True); solidify(mantle, .007, 0)
    copy_weights(body, mantle, 8, lambda nm, W, P: (nm, W * np.array([[.35 if n.startswith(('farm', 'hand', 'f')) else .55 if n.startswith('uarm') else 1. for n in nm]])))
    paint(mantle, M['main'], lambda p, n: [.94 + .1 * fbm(p, 9)] * 3); parts.append(mantle); tr = []
    for lf in (.0052,): tr.append(S.band('hem', 0, 1, .945, 1.0, lf, 181, 4)); tr.append(S.band('line', 0, 1, .775, .79, lf, 181, 3))
    for q in range(34): u = q / 34; w = .42 / 34; tr.append(S.tri('tooth', (u - w, .925), (u + w, .925), (u, .81), .0050, 4))
    for o in tr: weights_like(mantle, o); paint(o, M['accent'])
    parts += tr

    # ---- cloak
    def cape(u, v): x = (u - .5) * 2; return (x * (.165 + .17 * v), .118 + .06 * v + .02 * (1 - x * x) + .012 * math.sin(u * 30) * v, 1.37 - 1.05 * v)
    cloak = sheet('cloak', 64, 84, cape); simulate(cloak, body, frames=40, pin=lambda c: 1. if c.z > 1.35 else 0, grow=.05, gravity=.9, bend=1.5, stiff=15, colliders=[pants])
    p = co(cloak)                                                       # fray the hem so it reads as travelled
    for i in range(len(p)):
        v = i // 64 / 83
        if v > .93: p[i, 2] += .02 * noise.noise(V(((i % 64) / 63 * 26, 3, 1))) * (v - .93) / .07
    set_co(cloak, p); S = Surf(cloak, 64, 84); solidify(cloak, .007, 0); ch = [([f"{c['name']}{i}" for i in range(4)], c['pts']) for c in cl]; multi_chain(cloak, ch, (['chest'], np.ones((len(cloak.data.vertices), 1))), lambda c: float(smoothstep(1.36, 1.24, c.z)))
    wear = lambda p: 1 - .4 * float(smoothstep(.62, .3, p.z)) * (.6 + .5 * fbm(p, 14))
    paint(cloak, M['main'], lambda p, n: [(.93 + .1 * fbm(p, 8)) * wear(p)] * 3); parts.append(cloak); tr = []
    for lf in (.0055, -.0055):
        tr += [S.band('hem', 0, 1, .965, 1, lf, 64, 4), S.band('edge', 0, .03, 0, 1, lf, 3, 84), S.band('edge', .97, 1, 0, 1, lf, 3, 84), S.band('line', .03, .97, .842, .852, lf, 64, 3)]
        for q in range(13): u = .06 + .88 * (q + .5) / 13; w = .4 / 13; tr.append(S.tri('tooth', (u - w, .95), (u + w, .95), (u, .868), lf, 4))
    for o in tr: weights_like(cloak, o); paint(o, M['accent'], lambda p, n: [wear(p)] * 3)
    parts += tr

    # ---- hood: deep cowl around an empty dark face
    C = V((0, -.012, 1.6)); face = sphere('void', 1, seg=32, rings=20); xform(face, lambda q: C + V((q.x * .125, q.y * .12 + .0, q.z * .155))); rigid(face, 'head'); paint(face, M['void'])
    def hoodf(a, v):
        # polar grid: v = 0 is the face opening, v = 1 the back of the skull
        ca, sa = math.cos(a), math.sin(a); th0 = .64 + .12 * sa + .10 * max(0, sa) ** 6; th = th0 + (math.pi - th0) * v; d = V((math.sin(th) * ca, -math.cos(th), math.sin(th) * sa))
        r = V((d.x * .160, d.y * .178, d.z * .197)); k = max(0, d.y) * max(0, d.z + .15); r += V((0, .075 * k, .05 * k)); e = (1 - v) ** 4
        r.y -= .07 * e * (1 + .75 * sa); r.x *= 1 - .05 * e; r.z += .012 * e * max(0, sa) - .01 * e * max(0, -sa); low = max(0, -d.z - .4); r.x *= 1 + .55 * low; r.y *= 1 + .3 * low
        f = .016 * abs(math.sin(a * 5 + v * 3 + 1.3 * noise.noise(V((ca * 2, sa * 2, v * 3))))) ** 3 * math.sin(min(1, v * 1.25) * math.pi) ** .7 + .006 * noise.noise(V((ca * 3, sa * 3, v * 5)))
        return C + r + d * f
    hood = ring_sheet('hood', 84, 40, hoodf); weld(hood, .0004) if 0 else None; S = Surf(hood, 84, 40, True)
    if (S.at(0, .5, 1) - C).length < (S.at(0, .5, 0) - C).length: hood.data.flip_normals(); S = Surf(hood, 84, 40, True)
    solidify(hood, .010, -1)
    def hw(o):
        copy_weights(body, o, 0); nm, W = weights_of(o); k = np.array([float(smoothstep(1.42, 1.5, c[2])) for c in co(o)])[:, None]
        if 'head' not in nm: nm = nm + ['head']; W = np.hstack([W, np.zeros((len(W), 1))])
        W = W * (1 - k); W[:, nm.index('head')] += k[:, 0]; return set_weights(o, nm, W)
    hw(hood); paint(hood, M['main'], lambda p, n: [.95 + .1 * fbm(p, 10)] * 3); rim = tube('rim', [S.at(i / 84, .012, -.003) for i in range(85)], .012, 10, False, flat=(.62, 1.15)); band = S.band('hb', 0, 1, .03, .15, .003, 169, 5); stitch = S.band('hs', 0, 1, .185, .197, .0025, 169, 3)
    for o in (rim, band, stitch): hw(o); paint(o, M['accent'])
    parts += [hood, rim, band, stitch]
    eyes = []
    for s in (1, -1):
        e = sphere('eye', 1, seg=24, rings=12); xform(e, lambda q: V((s * (.045 + q.x * .038), -.138 + .012 * abs(q.x), 1.60 + (min(q.z, .30 + .2 * q.x)) * .021 * (1 + .45 * q.x) + .024 * q.x))); xform(e, lambda q, s=s: V((q.x, q.y - .006, q.z))); rigid(e, 'eyeL0' if s > 0 else 'eyeR0'); paint(e, M['glow']); eyes.append(e)
    # ---- halo: eleven enamel petals floating behind the hood, each with a molten seam
    halo = []; hc = V((0, .175, 1.655))
    for i in range(11):
        a = math.pi / 2 + (i - 5) * 2 * math.pi / 11; d = V((math.cos(a), .0, math.sin(a))); r0, r1 = .115, .36 - .02 * (i % 2)
        pr = [(r0, .011), (r0 + .02, .019), (r1 - .125, .034), (r1 - .09, .035), (r1 - .02, .017), (r1 + .045, .0015)]; vs, fs = [], []; side = V((-d.z, 0, d.x))
        for r, w in pr:
            c = hc + d * r + V((0, .05 * (r - r0), 0))
            for x, y in ((-1, 0), (-.62, -.62), (0, -1.0), (.62, -.62), (1, 0), (.62, .62), (0, .8), (-.62, .62)): vs.append(c + side * (x * w) + V((0, y * .011, 0)))
        n = len(pr)
        for j in range(n - 1):
            for k in range(8): fs.append((j * 8 + k, j * 8 + (k + 1) % 8, (j + 1) * 8 + (k + 1) % 8, (j + 1) * 8 + k))
        fs += [tuple(range(8))[::-1], tuple(range((n - 1) * 8, n * 8))]; o = from_data('petal', vs, fs, False); active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT')
        bevel(o, .003, 2, 20); o.data.shade_smooth(); rigid(o, 'head'); paint(o, M['petal'], lambda p, n, a=a: [(.72 + .5 * min(1, max(0, ((p - hc).length - r0) / .25)))] * 3); halo.append(o)
        s = tube('seam', [hc + d * (r0 + .03) + V((0, -.0125, 0)), hc + d * ((r0 + r1) / 2) + V((0, -.0085, 0)), hc + d * (r1 - .04) + V((0, .0, 0))], [.0025, .0045, .0015], 8); rigid(s, 'head'); paint(s, M['core']); halo.append(s)
    hub = torus('hub', .098, .0085, hc, (math.pi / 2, 0, 0)); rigid(hub, 'head'); paint(hub, M['gold']); halo.append(hub)

    # ---- scarf: two fat knitted loops, a front fall and a long tail behind
    sc = []
    for k, (z, rx, ry, r, t) in enumerate(((1.462, .125, .125, .040, .018), (1.424, .145, .14, .036, -.014))):
        pts = [(math.cos(a) * rx, .012 + math.sin(a) * ry - .012, z + t * math.sin(a + .7 + k) - .022 * max(0, -math.sin(a))) for a in np.linspace(0, 2 * math.pi, 61)[:-1]]
        o = ring_sheet('loop', 60, 21, lambda a, v, pts=pts, r=r, k=k: (lambda i: (lambda c, d: c + d * (math.cos(v * 2 * math.pi) * r * 1.0) + V((0, 0, math.sin(v * 2 * math.pi) * r * 1.05)))(V(pts[i]), V((pts[i][0], pts[i][1], 0)).normalized()))(int(round(a / (2 * math.pi) * 60)) % 60))
        weld(o); face_out(o); subsurf(o, 1); displace(o, lambda p, n, k=k: .009 * (abs(math.sin(p.z * 95 + 2.4 * math.atan2(p.y, p.x) + 3 * fbm(p, 7) + k)) ** 1.5) + .006 * fbm(p, 14)); rigid(o, 'chest')
        copy_weights(body, o, 6, lambda nm, W, P: (['chest', 'neck'], np.c_[np.full(len(P), .6), np.full(len(P), .4)])); paint(o, M['accent']); sc.append(o)
    def fall(name, chain, w0, w1, n=40, cols=14, th=.011):
        pts = spline(chain['pts'], n); 
        def fn(u, v): i = int(round(v * (n - 1))); c = pts[i]; w = w0 + (w1 - w0) * v; x = (u - .5) * 2; return c + V((x * w, .010 * math.sin(x * 5 + v * 4) * (1 - .3 * v) + .02 * x * x * (1 if c.y > 0 else -1) * -1, 0))
        o = sheet(name, cols, n, fn); solidify(o, th, 0); subsurf(o, 1); chain_weights(o, [f"{chain['name']}{i}" for i in range(len(chain['pts']) - 1)], chain['pts'], 'chest'); paint(o, M['accent']); return o
    sc += [fall('fallF', front, .052, .06), fall('fallB', tail, .05, .075, 56)]
    for (o0, chain) in ((sc[-2], front), (sc[-1], tail)):                # knitted fringe hanging from the last row
        P = co(o0); last = f"{chain['name']}{len(chain['pts']) - 2}"; lo = P[P[:, 2] < P[:, 2].min() + .012]; x0, x1 = lo[:, 0].min() + .004, lo[:, 0].max() - .004
        for i in range(10):
            x = x0 + (x1 - x0) * i / 9; e = V(lo[np.argmin(abs(lo[:, 0] - x))]); e.z += .004; o = tube('fr', [e, e + V((.001, .001, -.028)), e + V((.002, .002, -.056 - .008 * (i % 2)))], [.0045, .004, .0022], 6); rigid(o, last); paint(o, M['accent'], color=(.9, .9, .9)); sc.append(o)

    # ---- dark sash and the gold beads
    sa = sash('sash', pants, .975, .085, .004, t=.008, folds=3); copy_weights(body, sa); paint(sa, M['dark'], color=(.55, .5, .6)); beads = []
    bv = BVHTree.FromPolygons([tuple(c) for c in co(sa)], [tuple(p.vertices) for p in sa.data.polygons]); N = 26
    for i in range(N):
        a = 2 * math.pi * i / N; d = V((math.cos(a), math.sin(a), 0)); z = .972 - .02 * math.cos(a - .5); h = bv.ray_cast(V((0, -.02, z)) + d * .5, -d, .5); c = (h[0] if h[0] else V((0, -.02, z)) + d * .16) + d * .012
        b = sphere('bead', .0185 if i % 13 else .024, c, 20, 12); copy_weights(body, b, 0, lambda nm, W, P: (nm, np.repeat(W.mean(0)[None], len(P), 0))); paint(b, M['gold'], lambda p, n: [.9 + .15 * fbm(p, 50)] * 3); beads.append(b)
    T = [V(p) for p in tas['pts']]; o = tube('cord', spline([T[0], T[0].lerp(T[1], .5), T[1]], 10), .0042, 8); chain_weights(o, ['tassel0', 'tassel1'], T, 'hips'); paint(o, M['gold']); beads.append(o)
    b = sphere('tb', .021, T[1], 20, 12); rigid(b, 'tassel1'); paint(b, M['gold']); beads.append(b)
    for i in range(26): a = i * 2.4; r = .015 * math.sqrt(i / 26); q = T[1] + V((math.cos(a) * r, math.sin(a) * r, -.012)); o = tube('th', [q, q + V((math.cos(a) * r * .5, math.sin(a) * r * .5, -.05)), q + V((math.cos(a) * r * .9, math.sin(a) * r * .9, -.105 - .01 * (i % 3)))], [.0028, .0032, .002], 5); rigid(o, 'tassel1'); paint(o, M['accent']); beads.append(o)

    parts += [pants, suit, gloves, boots, so, face, sa] + sh + eyes + halo + sc + beads
    hide_under(suit, [p for p in parts if p.name.startswith(('mantle', 'pants', 'sash'))], .06); budget(parts, 42000)
    bake_ao(parts, 40, .3, skip=('void',)); 
    if prev: preview(prev, prev_views, res=(620, 900), samples=20)
    return finish(parts, rig, out)
prev_views = ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None))
