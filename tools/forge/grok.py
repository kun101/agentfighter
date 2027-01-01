"""Grokium: capoeirista with a polished black sphere for a head and a ring in permanent orbit. Black techwear, bone-white panels, a twisted lime cord at the waist."""
from core import *
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .024, .015, .010, .012, .014); F = finger_joints(body, J); C = V((0, -.012, 1.63)); R = .178
    M = {'cordA': material('accent_rope', hexc('#A8E02E'), .8), 'cordB': material('cord_rope', hexc('#F2F1F5'), .85), 'main': material('main_canvas', hexc('#17161B'), .74), 'white': material('white_canvas', hexc('#ECEBEF'), .7), 'hide': material('white_leather', hexc('#F2F0F4'), .45), 'head': material('head_enamel', hexc('#050507'), .045, .3), 'rim': material('rim_metal', hexc('#DADCE6'), .2, 1), 'stud': material('stud_metal', hexc('#E6E8F0'), .3, .5), 'glow': material('glow', (1, 1, 1), 1, 0, (1, 1, 1)), 'ring': material('ring_glow', hexc('#CDBBFF'), 1, 0, hexc('#CDBBFF')),
         'knit': material('white_knit', hexc('#E6E4EA'), .9), 'rub': material('white_rubber', hexc('#F4F3F6'), .55), 'suit': material('dark_leather', hexc('#211F27'), .5), 'strap': material('strap_canvas', hexc('#3A3842'), .7)}
    tl = [dict(name=f'scarf{s}', parent='chest', pts=[(x * .07, .09, 1.44), (x * .10, .22, 1.41), (x * .13, .33, 1.29), (x * .15, .41, 1.12), (x * .16, .46, .94)]) for s, x in (('L', 1), ('R', -1))]
    fl = [dict(name=f'flap{s}', parent='hips', pts=[(.075 + x * .015, -.165, .955), (.085 + x * .05, -.19, .82), (.09 + x * .065, -.195, .67), (.09 + x * .07, -.19, .52)]) for s, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=tl + fl + eye_bones({'eyeL': (.06, -.16, 1.64), 'eyeR': (-.06, -.16, 1.64)}, .04)); auto_weights(body, rig, lambda b: not b.startswith(('scarf', 'flap', 'eye'))); parts = []
    pants = shell(body, lambda c, n, f: .13 < c.z < 1.0 and abs(c.x) < .26, lambda c: .010 + .03 * float(smoothstep(.95, .6, c.z)) * float(smoothstep(.13, .3, c.z)), 'pants', 2); simulate(pants, body, frames=36, pin=lambda c: 1. if c.z > .96 or c.z < .165 else 0, grow=.11, gravity=.8); push_out(pants, body, .004); copy_weights(body, pants); split_legs(pants)
    pc = lambda p, n: (22, 22, 20.) if False else (1, 1, 1); paint(pants, M['main']); parts.append(pants); bp = bvh_of(pants)
    for s in (1, -1):                                                   # side stripes laid on the cloth
        vs = []
        for i in range(60):
            z = .93 - .665 * i / 59
            for w in (-.021, -.018, .018, .021): h = bp.ray_cast(V((s * .6, .012 + w - .02 * i / 59, z)), V((-s, 0, 0)), 1); vs.append((h[0] + V((s * (.0085 if abs(w) < .02 else .001), 0, 0))) if h[0] else V((s * .16, w, z)))
        o = from_data('st', vs, [(i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j) for i in range(59) for j in range(3)]); face_out(o); 
        if normals(o)[:, 0].mean() * s < 0: o.data.flip_normals()
        weights_like(pants, o); paint(o, M['white']); parts.append(o)
    # cropped jacket with armoured yoke and a high collar
    jk = shell(body, lambda c, n, f: .965 < c.z < 1.43 and (abs(c.x) < .2 or c.z > 1.0) and not (abs(c.x) > .22 and c.z < 1.1), lambda c: .014 + .012 * float(smoothstep(1.1, .98, c.z)), 'jacket', 2); simulate(jk, body, frames=30, pin=lambda c: 1. if c.z > 1.38 or c.z < .985 else 0, grow=.07, gravity=.6, colliders=[pants]); push_out(jk, body, .007); copy_weights(body, jk)
    cinch(jk, body, .985, .05, .010); subsurf(jk, 1); solidify(jk, .006, 1)
    def jcol(p, n):
        x, yk = abs(p.x), 1.285 - .05 * abs(p.x) / .2 + (.0 if p.y < 0 else -.02)
        if p.y < 0 and abs(p.x - .0) < .0035 and p.z < yk: return (.3, .3, .3)
        return (1, 1, 1)
    paint(jk, M['main'], jcol); parts.append(jk); bj = bvh_of(jk)
    ln = [(.125 - .245 * t, 1.37 - .37 * t) for t in np.linspace(0, 1, 30)]; vs = []     # cross-body harness with a steel slider
    for x, z in ln:
        for w, l in ((-.020, 0), (-.018, .007), (.018, .007), (.020, 0)): vs.append(front(bj, x + w * .83, z + w * .55, l)[0])
    o = face_out(from_data('strap', vs, [(i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j) for i in range(29) for j in range(3)]))
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    weights_like(jk, o); paint(o, M['white']); parts.append(o); q, nn = front(bj, .0, 1.18, .010); o = box('sl', (.056, .012, .034), (0, 0, 0), bev=.004); o.data.transform(Matrix.Translation(q) @ Matrix.Rotation(-.98, 4, 'Y')); weights_like(jk, o); paint(o, M['rim']); parts.append(o)
    for s in (1, -1):                                                   # moulded shoulder caps
        a, b = V(J['shoulder']), V(J['elbow']); a.x *= s; b.x *= s; c = a + V((s * .012, 0, .018)); o = sphere('cap', 1, seg=28, rings=16); xform(o, lambda q: V((q.x * .083, q.y * .085, max(q.z, -.25) * .088))); o.data.transform(Matrix.Translation(c) @ Matrix.Rotation(s * .5, 4, 'Y')); weights_like(body, o); rigid(o, 'uarm.' + 'LR'[s < 0]); paint(o, M['white']); parts.append(o)
        for y, L0, r0 in ((0, .115, .019), (.046, .085, .016), (-.046, .085, .016)):   # steel studs grown into spikes
            d0 = V((s * .80, y * 7, .62)).normalized(); o = spike(c + V((d0.x * .070, d0.y * .070, d0.z * .072)), d0, (0, .1, 1), L0, r0, .2); rigid(o, 'uarm.' + 'LR'[s < 0]); paint(o, M['stud']); parts.append(o)
    fore = dup(body, 'fore'); delete_faces(fore, lambda c, n, f: abs(c.x) > .22 and .872 < c.z < 1.14); displace(fore, lambda p, n: .004); paint(fore, M['suit']); parts.append(fore)
    gl = hand_mesh(body, J, wrist=.035, off=.0055); paint(gl, M['hide']); parts.append(gl)
    for s in (1, -1):
        a, b = V(J['elbow']), V(J['wrist']); d = (b - a).normalized(); d.x *= s
        for k, r, h in ((.16, .050, .030), (.42, .050, .024), (.66, .044, .024), (.9, .039, .03)):
            c = a.lerp(b, k); c.x *= s; o = ring_sheet('strap', 36, 6, lambda q, v: V((math.cos(q) * (r + .003 * math.sin(v * math.pi)), math.sin(q) * (r + .003 * math.sin(v * math.pi)) * 1.05, (v - .5) * h))); solidify(o, .005, 1); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M['white'] if k in (.42, .9) else M['strap']); parts.append(o)
    sa = sash('belt', body, .985, .05, .020, t=.005, folds=1); copy_weights(body, sa); paint(sa, M['suit']); parts.append(sa); kp = front(bvh_of(sa), 0, .985, .006)[0]; o = box('buckle', (.055, .014, .042), kp, bev=.005); rigid(o, 'hips'); paint(o, M['rim']); parts.append(o)
    def cord(pts, r, bones=None, P=None):                               # two strands, lime and white, twisted round each other
        sp = spline(pts, 90 if bones else 200); n = len(sp); acc = 0
        for k, m in enumerate(('cordA', 'cordB')):
            q = []
            for i, c in enumerate(sp): t = (sp[min(i + 1, n - 1)] - sp[max(i - 1, 0)]).normalized(); a0 = t.cross(V((0, 0, 1)) if abs(t.z) < .9 else V((1, 0, 0))).normalized(); b0 = t.cross(a0); an = i / n * 2 * math.pi * (11 if bones else 30) + k * math.pi; q.append(c + (a0 * math.cos(an) + b0 * math.sin(an)) * r * .6)
            o = tube('cord', q, r, 8); chain_weights(o, bones, P, 'hips') if bones else copy_weights(body, o); paint(o, M[m]); parts.append(o)
    bb = bvh_of(sa); wr = [(lambda h, d: (h[0] if h[0] else d * .16) + d * .012)(bb.ray_cast(V((0, -.02, .972)) + d * .5, -d, .5), d) for d in (V((math.cos(a), math.sin(a), 0)) for a in np.linspace(-1.2, -1.2 + 2 * math.pi, 40))]; cord(wr, .0125)
    for ch in fl:
        P = [V(p) for p in ch['pts']]; of = wr[0] - P[0] + V((0, -.012, 0)); P = [p + V((0, of.y, 0)) for p in P]; bn = [f"{ch['name']}{i}" for i in range(3)]; cord(P, .0115, bn, P)
        o = tube('tassel', [P[-1] + V((0, 0, .012)), P[-1] - V((0, 0, .02)), P[-1] - V((0, 0, .055))], [.014, .019, .012], 12); rigid(o, bn[-1]); paint(o, M['cordA']); parts.append(o)
    o = sphere('kn', .027, wr[0] + V((0, -.012, 0)), 18, 12, (1.25, .8, 1)); rigid(o, 'hips'); paint(o, M['cordA']); parts.append(o)
    parts += both(lambda j, s: sneaker(j, dict(upper=M['main'], sole=M['rub'], trim=M['rub'], lace=M['rub'], n=0), hi=.13, big=1.02), J); bs = None
    for s in (1, -1):                                                   # ankle emblem
        c = V((s * (J['ankle'][0] + .047), .052, .105)); 
        for q in (torus('em', .019, .0032, c, (0, math.pi / 2, 0), 28, 8), tube('sl', [c + V((0, -.02, -.02)), c + V((0, .02, .02))], .0032, 6)): rigid(q, 'foot.' + 'LR'[s < 0]); paint(q, M['rub']); parts.append(q)
    # scarf
    for k, (z, r0, r) in enumerate(((1.45, .118, .040), (1.408, .142, .037))):
        o = face_out(weld(ring_sheet('loop', 60, 19, lambda a, v: V((math.cos(a) * (r0 + r * math.cos(v * 2 * math.pi)), .008 + math.sin(a) * (r0 + r * math.cos(v * 2 * math.pi)), z + r * 1.0 * math.sin(v * 2 * math.pi) - .03 * max(0, -math.sin(a)) + .014 * math.sin(a + .8 + k * 3)))))); subsurf(o, 1); displace(o, lambda p, n: .009 * abs(math.sin(p.z * 90 + 2.4 * math.atan2(p.y, p.x) + 2 * fbm(p, 7) + k)) ** 1.5 + .005 * fbm(p, 14)); copy_weights(body, o, 4, lambda nm, W, P: (['chest', 'neck'], np.c_[np.full(len(P), .7), np.full(len(P), .3)])); paint(o, M['knit']); parts.append(o)
    for i, ch in enumerate(tl):
        P = [V(p) for p in ch['pts']]; sp = spline(P, 48); o = sheet('tl', 13, 48, lambda u, v: sp[int(round(v * 47))] + V(((u - .5) * 2 * (.05 + .045 * v), .012 * math.sin((u - .5) * 5 + v * 6 + i), 0))); S = Surf(o, 13, 48); solidify(o, .010, 0); bn = [f"{ch['name']}{k}" for k in range(4)]; chain_weights(o, bn, P, 'chest'); paint(o, M['knit']); parts.append(o)
        for lf in (.0068, -.0068):
            cu, cv = .5, .80; rg = [S.at(cu + .30 * math.cos(a), cv + .075 * math.sin(a), lf) for a in np.linspace(0, 2 * math.pi, 33)]
            for q in (tube('em', rg, .0042, 6, False), tube('sl', [S.at(cu - .36 + .72 * t, cv + .09 - .18 * t, lf) for t in np.linspace(0, 1, 9)], .0042, 6)): weights_like(o, q); paint(q, M['main'], color=(.6, .6, .6)); parts.append(q)
    # head
    o = sphere('head', R, C, 56, 36); rigid(o, 'head'); paint(o, M['head']); parts.append(o); o = torus('rim', R * .985, .0095, C + V((0, .035, 0)), (math.pi / 2, 0, 0), 72, 12); rigid(o, 'head'); paint(o, M['rim']); parts.append(o)
    nk = cyl('nk', .062, .09, (0, .0, 1.455), seg=28); rigid(nk, 'neck'); paint(nk, M['suit']); parts.append(nk)
    for s in (1, -1):
        e = sphere('eye', 1, seg=24, rings=16)
        def ef(q): x, z = s * (.066 + q.x * .046), (min(q.z, .25 + .15 * q.x)) * .030 * (1 + .45 * q.x) + .012 + .030 * q.x; y = -math.sqrt(max(0, R * R - x * x - z * z)); return C + V((x, y * 1.006 - .0015 + q.y * .004, z))
        xform(e, ef); rigid(e, 'eyeL0' if s > 0 else 'eyeR0'); paint(e, M['glow']); parts.append(e)
    rt = (Matrix.Rotation(.50, 4, 'Y') @ Matrix.Rotation(.30, 4, 'X')).to_3x3(); pts = [C + rt @ V((math.cos(a) * .30, math.sin(a) * .30, 0)) for a in np.linspace(0, 2 * math.pi, 97)]; o = tube('orbit', pts, .0052, 8, False); rigid(o, 'head'); paint(o, M['ring']); parts.append(o)
    o = sphere('moon', .021, pts[14], 20, 14); rigid(o, 'head'); paint(o, M['glow']); parts.append(o)
    budget(parts, 42000); bake_ao(parts, 40, .3, skip=('glow', 'spk'))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
