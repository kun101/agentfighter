"""Musie: a champion sumo bear, two metres of pink plush. Nothing human about it: round belly, mitten paws, shrine rope and a star headband."""
from core import *
def build(out, prev=None):
    reset(); J0 = dict(J_MALE); body = load_body('male')
    J = dict(J0, hips=(0, .02, .70), spine=(0, .02, .84), chest=(0, .01, 1.02), neck=(0, .0, 1.18), head=(0, -.01, 1.25), top=(0, -.01, 1.68), clav=(.08, .01, 1.14), shoulder=(.27, .01, 1.12), elbow=(.42, .01, .92), wrist=(.52, -.05, .74), hip=(.17, .0, .62), knee=(.20, -.02, .36), ankle=(.21, .03, .11), ball=(.225, -.10, .03), toe=(.235, -.17, .03))
    gl, F = hands_to(body, J0, J, 1.5, .018, .011)
    M = {'fur': material('main_fur', hexc('#F58FB0'), .95), 'cream': material('cream_fur', hexc('#FFEBD3'), .95), 'paw': material('cream_plush', hexc('#FFE3C6'), .9), 'belt': material('accent_satin', hexc('#5B35C2'), .42), 'rope': material('rope_rope', hexc('#EBDCB8'), .9), 'gold': material('gold_metal', hexc('#F0B73C'), .22, 1), 'eye': material('eye_glass', (1, 1, 1), .06), 'ink': material('ink_enamel', hexc('#2A1220'), .3), 'paper': material('white_paper', hexc('#FBF8F2'), .9), 'blush': material('blush_plush', hexc('#FF7FA6'), .9), 'tooth': material('tooth_enamel', hexc('#FFFBF0'), .25), 'claw': material('claw_enamel', hexc('#3A1530'), .3), 'dark': material('dark_plush', hexc('#D4467F'), .9)}
    hb = [dict(name=f'scarf{s}', parent='head', pts=[(x * .05, .29, 1.55), (x * .10, .39, 1.51), (x * .14, .47, 1.40), (x * .16, .51, 1.27)]) for s, x in (('L', 1), ('R', -1))]
    sh = [dict(name='shide' + 'ABCD'[i], parent='hips', pts=[(x, y, .645), (x * 1.03, y * 1.05, .55), (x * 1.05, y * 1.08, .46)]) for i, (x, y) in enumerate(((.2, -.285), (-.2, -.285), (.33, -.10), (-.33, -.10)))]
    bell = dict(name='bell', parent='hips', pts=[(0, -.38, .66), (0, -.395, .58)]); ear = [dict(name=f'ear{s}', parent='head', pts=[(x * .19, .0, 1.60), (x * .22, .0, 1.74)]) for s, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=hb + sh + [bell] + ear + eye_bones({'eyeL': (.092, -.29, 1.375), 'eyeR': (-.092, -.29, 1.375), 'browL': (.092, -.28, 1.47), 'browR': (-.092, -.28, 1.47), 'mouth': (0, -.30, 1.31)})); parts = []
    # torso: pear-shaped, heavy belly; head: big sphere sunk into the shoulders
    def torso(q): t = (q.z + 1) / 2; r = math.hypot(q.x, q.y); k = (r ** .7) / max(r, 1e-5); w = np.interp(t, [0, .25, .5, .8, 1], [.33, .385, .37, .29, .19]); d = np.interp(t, [0, .25, .5, .8, 1], [.27, .345, .33, .25, .17]); return V((q.x * k * w, .015 + q.y * k * d * (1.06 if q.y < 0 else .9), .56 + .74 * t))
    b = sphere('torso', 1, seg=60, rings=40); xform(b, torso); hd = sphere('hd', 1, seg=56, rings=40); xform(hd, lambda q: V((q.x * .318 * (1 - .10 * q.z), -.01 + q.y * .285, 1.425 + q.z * .262)))
    lm = []
    for s in (1, -1):
        m = lambda k: V((J[k][0] * s, J[k][1], J[k][2])); lm.append(tube('a', [m('shoulder') - V((s * .08, 0, 0)), m('shoulder'), m('elbow'), m('wrist')], [.125, .118, .105, .082], 24)); lm.append(tube('l', [m('hip') + V((0, 0, .06)), m('hip'), m('knee'), m('ankle') + V((0, 0, .02))], [.17, .165, .135, .105], 26)); e = sphere('e', 1, seg=28, rings=18); xform(e, lambda q: V((s * .205 + q.x * .088, .005 + q.y * .050, 1.655 + q.z * .088))); lm.append(e)
    nb = sphere('nb', 1, seg=40, rings=24); xform(nb, lambda q: V((q.x * .255, .02 + q.y * .22, 1.20 + q.z * .16))); b = join('plush', [b, hd, nb] + lm); remesh(b, .022); smooth_mod(b, .6, 8); displace(b, lambda p, n: .010 * fbm(p, 5)); decimate(b, .5)
    segs = {'hips': ((0, .02, .58), (0, .02, .74)), 'spine': ((0, .01, .80), (0, .01, .92)), 'chest': ((0, .01, .98), (0, .01, 1.16)), 'neck': ((0, 0, 1.18), (0, 0, 1.24)), 'head': ((0, -.01, 1.32), (0, -.01, 1.56))}; rad = {'hips': .3, 'spine': .33, 'chest': .28, 'neck': .2, 'head': .26}
    for s, L in ((1, 'L'), (-1, 'R')):
        m = lambda k: (J[k][0] * s, J[k][1], J[k][2])
        for n, a, c, r in (('uarm', 'shoulder', 'elbow', .11), ('farm', 'elbow', 'wrist', .09), ('thigh', 'hip', 'knee', .15), ('shin', 'knee', 'ankle', .115)): segs[f'{n}.{L}'] = (m(a), m(c)); rad[f'{n}.{L}'] = r
        segs[f'ear{L}0'] = ((s * .20, 0, 1.63), (s * .215, 0, 1.72)); rad[f'ear{L}0'] = .05
    def bind(o, only=None, sm=6):
        nm = [n for n in segs if not only or n in only]; P = co(o); W = np.zeros((len(P), len(nm)))
        for k, n in enumerate(nm): a, c = map(np.array, segs[n]); ab = c - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(P - a - t[:, None] * ab, axis=1) / rad[n]; W[:, k] = np.exp(-(d / .62) ** 2 * 1.6)
        return set_weights(o, nm, W / (W.sum(1, keepdims=True) + 1e-9), smooth=sm)
    bind(b); PK, CR = V(hexc('#F58FB0')), V(hexc('#FFEBD3')); rel = lambda c: tuple(c[i] / PK[i] for i in range(3))
    def col(p, n):
        face = ((p.x / .215) ** 2 + ((p.z - 1.375) / .155) ** 2) ** .5 if p.y < -.08 else 9; bel = ((p.x / .215) ** 2 + ((p.z - .90) / .235) ** 2) ** .5 if p.y < -.05 else 9; j = .10 * fbm(p, 12); k = float(smoothstep(1.06, .92, min(face, bel) + j)); ei = 1 if abs(abs(p.x) - .208) < .046 and p.z > 1.64 and n.y < -.2 else 0
        c = PK.lerp(CR, k); c = c.lerp(V(hexc('#D4467F')), .75 * ei); return rel(c * (1 + .09 * fbm(p, 8)))
    paint(b, M['fur'], col); parts.append(b); B = bvh_of(b)
    nm = [f'{b_}.{s}' for s in 'LR' for b_ in ['hand', 'farm'] + [f'f{i}{j}' for i in range(5) for j in range(3)]]; seg = []
    for s in (1, -1): m = lambda q: V((q[0] * s, q[1], q[2])); seg += [(m(J['wrist']), m(V(J['hand']).lerp(V(F[2][3]), .6))), (m(J['elbow']), m(J['wrist']))] + [(m(F[i][3 - j]), m(F[i][2 - j])) for i in range(5) for j in range(3)]
    P = co(gl); W = np.zeros((len(P), len(nm)))
    for k, (a, c) in enumerate(seg): a, c = np.array(a), np.array(c); ab = c - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); dd = np.linalg.norm(P - a - t[:, None] * ab, axis=1); W[:, k] = 1 / (dd + .006) ** (4 if k % 17 > 1 else 3.4)
    set_weights(gl, nm, W, smooth=3); paint(gl, M['paw'], lambda p, n: [1 + .08 * fbm(p, 30)] * 3); parts.append(gl)
    for s, L in ((1, 'L'), (-1, 'R')):                                  # big soft feet with pads
        an = V((J['ankle'][0] * s, .02, .0)); d = (V((J['toe'][0] * s, J['toe'][1], 0)) - V((an.x, J['ankle'][1], 0))).normalized(); sd = V((-d.y, d.x, 0)); o = sphere('foot', 1, seg=36, rings=24)
        def ft(q): h = .105 * (1 - .28 * max(0, q.x)); return an + d * (.055 + q.x * .155) + sd * (q.y * (.098 + .012 * q.x)) + V((0, 0, max(0., h * (.92 + q.z)) * .78 if q.z > -.92 else 0))
        xform(o, ft); rigid(o, 'foot.' + L); paint(o, M['paw'], lambda p, n: [1 + .06 * fbm(p, 20)] * 3); parts.append(o)
        for k in (-1, 0, 1): c = an + d * .205 + sd * (k * .045) + V((0, 0, .085)); o = tube('toe', [c - d * .035 + V((0, 0, .006)), c + d * .012 + V((0, 0, .004)), c + d * .050 + V((0, 0, -.045))], [.014, .0125, .0012], 10); rigid(o, 'foot.' + L); paint(o, M['claw']); parts.append(o)
    # face: glossy eyes, brows, blush, little cat mouth
    for s in (1, -1):
        cx, cz = s * .092, 1.385; p0, n0 = front(B, cx, cz, .008); bone = 'eyeL0' if s > 0 else 'eyeR0'; o = sphere('eye', 1, seg=36, rings=26); R = n0.to_track_quat('Z', 'Y').to_matrix(); xform(o, lambda q: p0 + R @ V((q.x * .036, min(q.y * .042, .020 + .34 * s * q.x * .036) , q.z * .022))); rigid(o, bone); iv, dk = V(hexc('#7B45E0')), V(hexc('#1B0B36'))
        def ec(p, n, p0=p0, R=R):
            q = R.transposed() @ (p - p0); u, v = q.x / .034, q.y / .042; r = math.hypot(u, v)
            if math.hypot(u - .30, v - .42) < .27 or math.hypot(u + .34, v + .34) < .15: return (1, 1, 1)
            return tuple(dk.lerp(iv, float(smoothstep(.1, -.75, v)) * (1 if r < .84 else .1))) if r < .97 else (.01, .0, .02)
        subsurf(o, 1); paint(o, M['eye'], ec); parts.append(o)
        o = line_on('lash', B, [(cx - s * .050, cz + .004), (cx - s * .020, cz + .026), (cx + s * .020, cz + .043), (cx + s * .050, cz + .046)], [.005, .0115, .0115, .004], .031, 10); rigid(o, bone); paint(o, M['ink']); parts.append(o)
        o = line_on('brow', B, [(cx - s * .058, cz + .030), (cx - s * .012, cz + .066), (cx + s * .058, cz + .108)], [.010, .0195, .006], .034, 12); rigid(o, 'browL0' if s > 0 else 'browR0'); paint(o, M['ink']); parts.append(o)
        o = decal('blush', B, [(s * .150 + .028 * math.cos(a), 1.322 + .017 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .026, 4); rigid(o, 'head'); paint(o, M['blush']); parts.append(o)
    o = line_on('mouth', B, [(-.038, 1.316), (-.028, 1.300), (-.012, 1.301), (0, 1.316), (.012, 1.301), (.028, 1.300), (.038, 1.316)], [.003, .0055, .0055, .005, .0055, .0055, .003], .026, 10); rigid(o, 'mouth0'); paint(o, M['ink']); parts.append(o); p0 = front(B, 0, 1.335, .03)[0]; o = sphere('nose', 1, seg=20, rings=14); xform(o, lambda q: p0 + V((q.x * .015 * (1 + .3 * q.z), q.y * .010, q.z * .0095))); rigid(o, 'mouth0'); paint(o, M['ink']); parts.append(o)
    for s in (1, -1):                                                   # two fangs, and a scar through the brow
        q = front(B, s * .021, 1.300, .028)[0]; o = tube('fang', [q + V((0, 0, .004)), q + V((0, -.004, -.014)), q + V((0, -.001, -.031))], [.0085, .0070, .0008], 10); rigid(o, 'mouth0'); paint(o, M['tooth']); parts.append(o)
    o = line_on('scar', B, [(.128, 1.505), (.116, 1.462), (.120, 1.425)], [.002, .006, .002], .032, 8); rigid(o, 'head'); paint(o, M['dark']); parts.append(o); o = line_on('scar', B, [(.139, 1.330), (.147, 1.295), (.143, 1.262)], [.002, .006, .002], .030, 8); rigid(o, 'head'); paint(o, M['dark']); parts.append(o)
    # headband with star medal and tails
    def around(z, tilt, lift, cy): 
        r = []
        for a in np.linspace(0, 2 * math.pi, 73)[:-1]:
            d = V((math.cos(a), math.sin(a), 0)); c = V((0, cy, z + tilt * math.sin(a))); h = B.ray_cast(c + d * 1.2, -d, 1.2); r.append(h[0] + d * lift)
        k = np.array(r); return [V((k[i - 2] + k[i - 1] + k[i] * 2 + k[(i + 1) % 72] + k[(i + 2) % 72]) / 6) for i in range(72)]
    rg = [around(1.560 + h, .025, .024 + .006 * math.sin(k / 4 * math.pi), -.01) for k, h in enumerate((-.033, -.017, 0, .017, .033))]; o = from_data('band', [p for r in rg for p in r], [(j * 72 + i, j * 72 + (i + 1) % 72, (j + 1) * 72 + (i + 1) % 72, (j + 1) * 72 + i) for j in range(4) for i in range(72)]); solidify(o, .012, 1); rigid(o, 'head'); paint(o, M['belt']); parts.append(o)
    c = V(rg[2][54]) + V((0, -.014, 0)); o = cyl('medal', .047, .018, c, (math.pi / 2, 0, 0), 36, .004); rigid(o, 'head'); paint(o, M['gold']); parts.append(o)
    sv = [V((math.sin(i * math.pi / 5) * (.034 if i % 2 == 0 else .015), 0, math.cos(i * math.pi / 5) * (.034 if i % 2 == 0 else .015))) for i in range(10)]; o = from_data('star', [c + p + V((0, -.010, 0)) for p in sv] + [c + V((0, -.019, 0))], [(i, (i + 1) % 10, 10) for i in range(10)], False); 
    if normals(o)[10][1] > 0: o.data.flip_normals()
    rigid(o, 'head'); paint(o, M['belt'], color=(1.5, 1.4, 1.5)); parts.append(o); o = sphere('kn', .04, V(rg[2][18]) + V((0, .02, 0)), 20, 14, (1.2, .8, 1)); rigid(o, 'head'); paint(o, M['belt']); parts.append(o)
    for ch in hb: parts.append(ribbon('tl', ch, .032, .05, M['belt'], .008, 30, 8, .010, base='head'))
    # mawashi, shrine rope, bell and paper streamers
    def girdle(name, zs, lifts, mat, th): rr = [around(z, 0, l, .01) for z, l in zip(zs, lifts)]; n = len(rr); o = from_data(name, [p for r in rr for p in r], [(j * 72 + i, j * 72 + (i + 1) % 72, (j + 1) * 72 + (i + 1) % 72, (j + 1) * 72 + i) for j in range(n - 1) for i in range(72)]); solidify(o, th, 1); bind(o, ('hips', 'spine')); paint(o, mat, lambda p, n: [.95 + .1 * fbm(p, 14)] * 3); parts.append(o); return o
    girdle('mawashi', (.575, .60, .625, .65, .675, .70), (.030, .034, .034, .030, .034, .030), M['belt'], .012)
    o = tube('apron', [(0, -.335, .625), (0, -.27, .560), (0, -.10, .535), (0, .10, .535), (0, .28, .59)], .07, 20, flat=(1.35, .35)); bind(o, ('hips',)); paint(o, M['belt'], color=(.9, .9, .9)); parts.append(o)
    rc = around(.705, .0, .052, .01); n = 216; 
    for k in range(3):
        pts = []
        for i in range(n): u = i / n * 72; a = rc[int(u) % 72].lerp(rc[(int(u) + 1) % 72], u % 1); th = i / n * 2 * math.pi * 22 + k * 2 * math.pi / 3; d = V((a.x, a.y, 0)).normalized(); fat = .021 + .007 * max(0, -math.sin(i / n * 2 * math.pi)); pts.append(a + d * (math.cos(th) * fat) + V((0, 0, math.sin(th) * fat)))
        o = face_out(tube('rope', pts + [pts[0]], .020, 9, False)); bind(o, ('hips', 'spine')); paint(o, M['rope'], lambda p, n: [1.35 + .2 * fbm(p, 50)] * 3); parts.append(o)
    c = V(bell['pts'][1]) + V((0, -.03, .0)); o = sphere('bell', .050, c, 36, 24); rigid(o, 'bell0'); paint(o, M['gold'], lambda p, n: (.12, .08, .03) if abs(p.x - c.x) < .0045 and p.z < c.z or (V((p.x - c.x, 0, p.z - c.z + .004)).length < .011 and p.y < c.y) else (1, 1, 1)); parts.append(o); o = torus('bb', .051, .0045, c + V((0, 0, .006)), seg=40, ring=8); rigid(o, 'bell0'); paint(o, M['gold']); parts.append(o)
    for ch in sh:
        P = [V(p) for p in ch['pts']]; d = V((P[0].x, P[0].y, 0)).normalized(); sd = V((-d.y, d.x, 0)); vs, fs = [], []
        for k in range(4): z0 = -.045 * k; off = (.018 if k % 2 else -.018); b0 = P[0].lerp(P[2], k / 4) + d * (.012 + .004 * (k % 2)); i = len(vs); vs += [b0 + sd * (off - .027), b0 + sd * (off + .027), b0 + sd * (off + .027 - .004) + V((0, 0, -.058)), b0 + sd * (off - .027 - .004) + V((0, 0, -.058))]; fs.append((i, i + 1, i + 2, i + 3))
        o = from_data('shide', vs, fs, False); solidify(o, .002, 0); chain_weights(o, [f"{ch['name']}0", f"{ch['name']}1"], P, 'hips'); paint(o, M['paper']); parts.append(o)
    budget([p for p in parts if p.name != 'plush'], 46000); bake_ao(parts, 40, .3)
    if prev: preview(prev, ((28, 1.0, 4.4, None), (-25, 1.25, 2.6, None), (160, 1.0, 4.4, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
