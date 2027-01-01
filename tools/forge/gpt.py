"""Jipity: a deadpan plush wedge in round glasses and a bow tie, on real sneakers. All of the face lives on the body."""
from core import *
def build(out, prev=None):
    reset(); J0 = dict(J_MALE); body = load_body('male')
    J = dict(J0, hips=(0, 0, .84), spine=(0, 0, .95), chest=(0, 0, 1.08), neck=(0, 0, 1.36), head=(0, 0, 1.46), top=(0, 0, 1.75), clav=(.10, .01, 1.20), shoulder=(.31, .02, 1.16), elbow=(.44, .03, .95), wrist=(.52, -.02, .745), hip=(.14, .0, .80), knee=(.165, -.01, .45), ankle=(.18, .045, .095), ball=(.205, -.085, .028), toe=(.222, -.17, .025))
    gl, F = hands_to(body, J0, J, 1.42, .007, .0085)
    M = {'fur': material('main_fur', hexc('#FFC21A'), .9), 'black': material('dark_jersey', hexc('#17161A'), .6), 'glove': material('glove_gi', hexc('#F4F2F6'), .8), 'frame': material('dark_enamel', hexc('#0C0B0E'), .18, .0), 'glass': material('lens_glass', hexc('#DDEBFF'), .03), 'satin': material('bow_satin', hexc('#121015'), .34), 'shoe': material('shoe_leather', hexc('#FFB81E'), .45), 'rub': material('rub_rubber', hexc('#F7F5F2'), .55), 'tooth': material('tooth_enamel', hexc('#F6F2EA'), .3), 'ink': material('ink_enamel', hexc('#1A120A'), .35), 'gold': material('gold_metal', hexc('#E3A83A'), .25, 1)}
    rig = build_rig(J, fingers=F, chains=eye_bones({'eyeL': (.112, -.2, 1.43), 'eyeR': (-.112, -.2, 1.43), 'browL': (.112, -.2, 1.55), 'browR': (-.112, -.2, 1.55)}) + [dict(name='bow', parent='chest', pts=[(0, -.27, 1.04), (0, -.27, 1.09)])]); parts = []
    # plush body: a soft tetrahedral wedge, fat at the bottom, slightly dented like stuffed fabric
    zs, we, de = [0, .08, .25, .5, .75, .92, 1], [.47, .515, .485, .37, .265, .185, .15], [.27, .31, .31, .265, .215, .165, .13]
    def wd(q):
        t = (q.z + 1) / 2; r = math.hypot(q.x, q.y); rr = r ** .5 if t < .5 else r ** .62; w, d = np.interp(t, zs, we), np.interp(t, zs, de); k = rr / max(r, 1e-5); return V((q.x * k * w, q.y * k * d * (1.0 if q.y < 0 else .95), .70 + 1.10 * (t if t > .1 else t * .9 + .01)))
    b = sphere('plush', 1, seg=72, rings=52); xform(b, wd); smooth_mod(b, .5, 6); displace(b, lambda p, n: .012 * fbm(p, 4) + .006 * fbm(p, 10)); decimate(b, .62); B = bvh_of(b)
    BN = ['hips', 'spine', 'chest', 'neck', 'head']
    def zw(o):
        z = co(o)[:, 2]; c = [.78, .95, 1.12, 1.33, 1.5]; W = np.zeros((len(z), 5))
        for i in range(5): l = c[i - 1] if i else -9; r = c[i + 1] if i < 4 else 99; W[:, i] = np.where(z < c[i], np.clip((z - l) / (c[i] - l), 0, 1) if i else 1, np.clip((r - z) / (r - c[i]), 0, 1) if i < 4 else 1)
        return set_weights(o, BN, W)
    zw(b); paint(b, M['fur'], lambda p, n: [(.80 + .22 * float(smoothstep(.7, 1.1, p.z))) * (1 + .10 * fbm(p, 9))] * 3); parts.append(b)
    for s in (1, -1):
        L = 'LR'[s < 0]; m = lambda k: V((J[k][0] * s, J[k][1], J[k][2]))
        o = tube_limb('arm', ['uarm.' + L, 'farm.' + L], [m('shoulder'), m('elbow'), m('wrist')], [.072, .066, .058, .060, .054, .047, .044], fold=.008); paint(o, M['black']); parts.append(o)
        o = tube_limb('leg', ['thigh.' + L, 'shin.' + L], [m('hip') + V((0, 0, .03)), m('knee'), m('ankle') + V((0, 0, .03))], [.098, .092, .078, .076, .070, .058, .052], n=46, seg=26, fold=.010); paint(o, M['black']); parts.append(o)
        d = (m('wrist') - m('elbow')).normalized(); w = m('wrist'); o = tube('cuff', [w - d * .05, w - d * .038, w - d * .012, w + d * .002], [.055, .064, .064, .054], 28); rigid(o, 'farm.' + L); paint(o, M['glove']); parts.append(o)
        o = torus('roll', .053, .011, w - d * .05, seg=32, ring=12); o.data.transform(Matrix.Translation(w - d * .05) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Translation(-(w - d * .05))); rigid(o, 'farm.' + L); paint(o, M['glove']); parts.append(o)
    # glove: bind to hand + fingers by distance
    nm = [f'{b_}.{s}' for s in 'LR' for b_ in ['hand', 'farm'] + [f'f{i}{j}' for i in range(5) for j in range(3)]]; seg = []
    for s in (1, -1):
        m = lambda q: V((q[0] * s, q[1], q[2])); seg += [(m(J['wrist']), m(V(J['hand']).lerp(V(F[2][3]), .6))), (m(J['elbow']), m(J['wrist']))] + [(m(F[i][3 - j]), m(F[i][2 - j])) for i in range(5) for j in range(3)]
    P = co(gl); W = np.zeros((len(P), len(nm)))
    for k, (a, c) in enumerate(seg): a, c = np.array(a), np.array(c); ab = c - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1); dd = np.linalg.norm(P - a - t[:, None] * ab, axis=1); W[:, k] = 1 / (dd + .004) ** (4 if k % 17 > 1 else 3.4)
    set_weights(gl, nm, W, smooth=2); paint(gl, M['glove']); parts.append(gl); bg = bvh_of(gl)
    parts += both(lambda j, s: sneaker(j, dict(upper=M['shoe'], sole=M['rub'], trim=M['rub'], lace=M['rub']), hi=.12, big=1.32), J)
    # face: glasses, sleepy lids, brows
    for s in (1, -1):
        cx, cz, R = s * .112, 1.42, .098; p0, n0 = front(B, cx, cz, .045); n0 = (n0 + V((0, -1.6, 0))).normalized(); q = n0.to_track_quat('Z', 'Y').to_matrix()
        o = torus('frame', R, .0088, (0, 0, 0), seg=64, ring=14); o.data.transform(Matrix.Translation(p0) @ q.to_4x4()); rigid(o, 'head'); paint(o, M['frame']); parts.append(o)
        t = tube('temple', [p0 + q @ V((0, 0, 0)) + V((s * R, 0, .01)), p0 + V((s * (R + .035), .07, .012)), p0 + V((s * (R + .045), .17, .0))], .006, 10); rigid(t, 'head'); paint(t, M['frame']); parts.append(t)
        bn = 'eyeL0' if s > 0 else 'eyeR0'; lid = lambda x: cz + .012 + (x - cx) * s * .40                                       # a heavy lid slammed down over a hard stare
        ol = [(x, lid(x)) for x in np.linspace(cx - .056, cx + .056, 13)] + [(cx + .056 * math.cos(a), lid(cx + .056 * math.cos(a)) + .052 * math.sin(a)) for a in np.linspace(0, -math.pi, 15)[1:-1]]
        o = decal('white', B, ol, .029, 6); rigid(o, bn); paint(o, M['tooth']); parts.append(o); px = cx - s * .012; o = decal('pupil', B, [(px + .025 * math.cos(a), min(lid(px + .025 * math.cos(a)), cz - .012 + .027 * math.sin(a))) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .033, 5); rigid(o, bn); paint(o, M['ink']); parts.append(o)
        o = decal('glint', B, [(px + .010 + .0065 * math.cos(a), cz - .008 + .0065 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .036, 3); rigid(o, bn); paint(o, M['tooth']); parts.append(o)
        o = line_on('lid', B, [(x, lid(x)) for x in np.linspace(cx - .064, cx + .064, 9)], [.005] + [.0125] * 7 + [.005], .031, 12); rigid(o, bn); paint(o, M['ink']); parts.append(o)
        o = line_on('brow', B, [(cx - s * .074, cz + .088), (cx - s * .010, cz + .122), (cx + s * .070, cz + .156)], [.010, .0185, .006], .034, 12); rigid(o, 'browL0' if s > 0 else 'browR0'); paint(o, M['ink']); parts.append(o)
    a, b0 = front(B, .017, 1.44, .055)[0], front(B, -.017, 1.44, .055)[0]; o = tube('bridge', [a, (a + b0) / 2 + V((0, -.008, .010)), b0], .0078, 10); rigid(o, 'head'); paint(o, M['frame']); parts.append(o)
    mo = lambda w, h: [(w * x, 1.252 - .24 * (w * x) ** 2 / .07 + h * y) for x, y in [(t, .5) for t in np.linspace(-.9, .9, 13)] + [(1, .15), (1, -.25)] + [(t, -.5) for t in np.linspace(.9, -.9, 13)] + [(-1, -.25), (-1, .15)]]  # gritted teeth, corners dragged down
    o = decal('gum', B, mo(.078, .052), .029, 6); rigid(o, 'chest'); paint(o, M['ink']); parts.append(o); o = decal('teeth', B, mo(.068, .036), .033, 6); rigid(o, 'chest'); paint(o, M['tooth']); parts.append(o)
    for t in np.linspace(-.72, .72, 7): x = .068 * t; z = 1.252 - .24 * x * x / .07; o = line_on('gap', B, [(x, z + .018), (x, z - .018)], .0024, .034, 6); rigid(o, 'chest'); paint(o, M['ink']); parts.append(o)
    o = line_on('bite', B, [(.066 * t, 1.252 - .24 * (.066 * t) ** 2 / .07) for t in np.linspace(-1, 1, 9)], .0024, .034, 6); rigid(o, 'chest'); paint(o, M['ink']); parts.append(o)
    # bow tie
    c = front(B, 0, 1.06, .045)[0]
    for s in (1, -1):
        def wing(a, v): w = .035 + .062 * v ** .8; f = .010 * math.sin(a * 3 + v * 4) * v; return c + V((s * (.012 + .135 * v), math.sin(a) * (.020 + .016 * math.sin(v * math.pi)) + .012 * v, math.cos(a) * w * (1 + .1 * v) + f))
        o = ring_sheet('wing', 36, 18, wing); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); face_out(o); bevel(o, .006, 2, 50); o.data.shade_smooth(); displace(o, lambda p, n: .004 * math.sin((p.z - c.z) / (.03 + .5 * abs(p.x - c.x)) * 5) * max(0, 1 - abs(p.x - c.x) / .13)); rigid(o, 'bow0'); paint(o, M['satin']); parts.append(o)
    o = box('kn', (.046, .052, .056), c + V((0, -.006, 0)), bev=.014, seg=3); rigid(o, 'bow0'); paint(o, M['satin'], color=(1.5, 1.5, 1.6)); parts.append(o)
    budget([p for p in parts if p.name != 'plush'], 40000); bake_ao(parts, 40, .3)
    if prev: preview(prev, ((28, 1.0, 4.4, None), (-25, 1.3, 2.4, None), (165, 1.0, 4.4, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
