"""Jipity: the smartest person in any meeting. An invented face (generic CC0 sculpt, restyled) with swept dark hair, thin glasses and a lit seam
down one temple that gives the agent away. Navy blazer, green knit, white collar, a pass on a lanyard, boxing tape on both fists."""
from core import *
S, N = 1.25, V((0, .02, 1.425))                                          # the head grows a quarter, so it reads from across the arena
def hd(p):
    p = V(p); w = float(smoothstep(1.415, 1.50, p.z)); q = N + (p - N) * (1 + (S - 1) * w); return V((q.x * (1 + .05 * w * float(smoothstep(1.60, 1.66, p.z))), q.y, q.z))
EYE0 = V((.033, -.1218, 1.5737)); EB = 1.24
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); brawn(body, .007, .005, .004, .004, .002); F = finger_joints(body, J)
    def face(p):                                                        # lower, straighter brow, wider eyes, a longer jaw and a broader chin than the base sculpt
        p = V(p); s = 1 if p.x > 0 else -1; q = V((abs(p.x), p.y, p.z))
        if p.z > 1.44:
            d = q - EYE0; k = math.exp(-(d.length / .024) ** 4); q += d * ((EB - 1) * k); f = float(smoothstep(-.02, -.08, p.y))
            q.z -= .004 * f * math.exp(-((p.z - 1.598) / .009) ** 2) * math.exp(-((q.x - .018) / .02) ** 2); q.x *= 1 - .05 * f * math.exp(-((p.z - 1.505) / .03) ** 2); q.z -= .007 * f * float(smoothstep(1.485, 1.45, p.z))
            n = math.exp(-((p.z - 1.540) / .022) ** 2) * float(smoothstep(.022, .0, q.x)) * f; q.y -= .004 * n; q.x *= 1 - .18 * n
        return hd(V((q.x * s, q.y, q.z)))
    xform(body, face); J['head'] = (0, .005, 1.505); J['top'] = (0, -.02, 1.75); er = .014 * S * EB * .985; EC = hd(EYE0); C = hd((0, -.045, 1.60))
    M = {'navy': material('main_gi', hexc('#1B2747'), .74), 'lining': material('lining_satin', hexc('#101626'), .5), 'knit': material('accent_knit', hexc('#17996B'), .85), 'shirt': material('shirt_linen', hexc('#F4F5F7'), .8), 'pant': material('dark_gi', hexc('#3A3F4B'), .8), 'belt': material('hide_leather', hexc('#2A1A14'), .4), 'metal': material('buckle_metal', hexc('#D9DEE6'), .22, 1),
         'skin': material('face_flesh', hexc('#DDA886'), .52), 'hair': material('face_hair', hexc('#2B1B15'), .48), 'eye': material('face_glass', (1, 1, 1), .07), 'glow': material('glow', hexc('#5CFFC0'), 1, 0, hexc('#5CFFC0')), 'frame': material('dark_enamel', hexc('#0D0E12'), .2), 'tape': material('wrap_linen', hexc('#EDEFF2'), .9), 'shoe': material('shoe_leather', hexc('#F3F5F7'), .42), 'rub': material('rub_rubber', hexc('#FFFFFF'), .55), 'trim': material('trim_leather', hexc('#16A974'), .45), 'card': material('card_paper', hexc('#F7FAFA'), .5), 'strap': material('strap_satin', hexc('#16A974'), .5)}
    bd = dict(name='badge', parent='chest', pts=[(.0, -.175, 1.20), (.0, -.185, 1.12), (.0, -.19, 1.02)])
    rig = build_rig(J, fingers=F, chains=[bd] + eye_bones({f'{n}{s}': (x * p.x, p.y, p.z + dz) for n, dz in (('lid', 0), ('brow', .036)) for s, x in (('L', 1), ('R', -1)) for p in (EC,)})); auto_weights(body, rig, lambda b: not b.startswith(('badge', 'lid', 'brow'))); parts = []
    # ---- head and neck: skin, painted like a face
    head = dup(body, 'skin'); delete_faces(head, lambda c, n, f: c.z > 1.36); subsurf(head, 1); bh = bvh_of(head)
    def skin(p, n):
        x = abs(p.x); c = V((1, 1, 1)); ck = math.exp(-((V((x, p.y, p.z)) - hd((.047, -.12, 1.545))).length / .030) ** 2); c = c.lerp(V((1.10, .80, .74)), .55 * ck)
        ns = math.exp(-((p - hd((0, -.162, 1.535))).length / .020) ** 2); c = c.lerp(V((1.08, .82, .76)), .5 * ns); m = hd((0, -.145, 1.5035)); lip = math.exp(-((p.z - m.z) / .0085) ** 4) * math.exp(-(x / .034) ** 6) * float(smoothstep(-.10, -.14, p.y)); c = c.lerp(V((.86, .52, .48)), .75 * lip)
        b = float(smoothstep(1.505, 1.47, p.z)) * float(smoothstep(.03, -.02, p.y)) * float(smoothstep(1.415, 1.435, p.z)); c = c.lerp(V((.80, .76, .76)), .42 * b * (1 - lip)); so = math.exp(-((V((x, p.y, p.z)) - EC).length / .034) ** 2); c = c * (1 - .20 * so); return tuple(c * (1 + .04 * fbm(p, 30)))
    def hw(o): nm, W = weights_of(o); return set_weights(o, nm, W)
    paint(head, M['skin'], skin); parts.append(head)
    for s in (1, -1):
        L = 'LR'[s < 0]; c = V((EC.x * s, EC.y, EC.z)); look = V((-.03 * s, -1, -.03)).normalized()
        e = sphere('eye', er, c, 72, 48)
        def iris(p, n, c=c): d = (p - c).normalized().dot(look); return (.004, .006, .006) if d > .975 else tuple(V(hexc('#27D392')) * (1.25 - 6 * (.975 - d))) if d > .88 else (.01, .06, .045) if d > .855 else (.80, .82, .84)
        rigid(e, 'head'); paint(e, M['eye'], iris); parts.append(e); g = sphere('glint', .0028, c + (look + V((.20, 0, .24))).normalized() * (er + .0004), 10, 8); rigid(g, 'head'); paint(g, M['glow'], color=(1.2, 1, 1.1)); parts.append(g)
        ld = sphere('lid', er * 1.055, (0, 0, 0), 32, 20); delete_faces(ld, lambda ce, n, f: ce.z > er * .12 and ce.y < er * .45); ld.data.transform(Matrix.Translation(c) @ Matrix.Rotation(.10, 4, 'X')); rigid(ld, f'lid{L}0'); paint(ld, M['skin'], lambda p, n: (.80, .70, .68)); parts.append(ld)
        pts = []
        for t in np.linspace(0, 1, 9): x = .0125 + .055 * t; z = EC.z + .029 + .013 * t - .030 * max(0, t - .62) ** 1.2; pts.append(front(bh, s * x, z, .0012)[0])
        o = tube('brow', spline(pts, 22), list(np.interp(np.linspace(0, 1, 22), [0, .12, .55, 1], [.0038, .0066, .0056, .0012])), 10, flat=(.55, 1.0)); displace(o, lambda p, n: .0004 * math.sin((p.x * s * .8 + p.z) * 1900)); rigid(o, f'brow{L}0'); paint(o, M['hair'], color=(.9, .9, .9)); parts.append(o)
        # lash line, so the eyes hold up in a small portrait
        la = [front(bh, s * (EC.x + .0285 * t), EC.z + .0125 * (1 - t * t) ** .7 + .0035 * t, .0008)[0] for t in np.linspace(-1, 1, 11)]; o = tube('lash', spline(la, 20), list(np.interp(np.linspace(0, 1, 20), [0, .5, 1], [.0006, .0019, .0012])), 8); rigid(o, 'head'); paint(o, M['frame']); parts.append(o)
    # ---- hair: a shell swept from a side parting, cut close above the ears, with loose locks at the front
    K = [(0, 31), (28, 30), (50, 25), (64, 2), (74, -25), (83, -26), (91, 2), (106, 8), (122, -10), (140, -36), (160, -50), (180, -53)]; part = .030
    def e0(a): return float(np.interp(abs((math.degrees(a) + 180) % 360 - 180), [k[0] for k in K], [k[1] for k in K])) + 1.5 * math.sin(a * 23) + 1.1 * math.sin(a * 41)
    def hair(a, v):
        el = math.radians(e0(a) + (90 - e0(a)) * v ** .92); d = V((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el))); h = bh.ray_cast(C + d * .4, -d, .5); p = h[0] if h[0] else C + d * .12; up = float(smoothstep(.15, .85, d.z)); fr = float(smoothstep(.25, -.75, d.y))
        edge = float(smoothstep(0, .16, v)); th = .0025 + edge * (.0075 + .019 * up + .017 * up * fr + .006 * float(smoothstep(0, .8, d.y)))
        pr = math.exp(-((p.x - part) / .0045) ** 2) * up * float(smoothstep(.5, .1, d.y)); th *= 1 - .62 * pr
        sd = 1 if p.x > part else -1; flow = V((sd * .85, .75, 0)).normalized() if up > .35 else V((0, .55, -1)).normalized(); ac = (d.cross(flow)).normalized() if d.cross(flow).length > 1e-3 else V((1, 0, 0)); u = (p - C).dot(ac) + .010 * noise.noise(p * 16)
        g = abs(math.sin(u * 2 * math.pi / .021)) ** .7 * .0052 + abs(math.sin(u * 2 * math.pi / .0083 + 1)) * .0016 + .004 * noise.noise(p * 24); return p + d * (th + g * edge * (.35 + .65 * up)) - V((0, 0, .003 * (1 - edge)))
    h = face_out(weld(ring_sheet('hair', 220, 62, hair), .0006)); rigid(h, 'head'); tip = lambda p, n: [.78 + .55 * float(smoothstep(.2, 1, n.z)) + .22 * fbm(p, 40)] * 3; paint(h, M['hair'], tip); parts.append(h)
    rnd = random.Random(11); hb = bvh_of(h)
    for i in range(15):                                                 # the front: locks lifted off the parting and thrown across
        t = i / 14; x = part - .004 - .088 * t; z = C.z + .088 - .020 * t ** 2; q, nn = front(hb, x, z, -.004); L0 = .070 + .018 * math.sin(t * 9) + rnd.uniform(-.008, .008); up = .034 + .010 * math.cos(t * 7)
        P = [q + V((.004, .012, -.010)), q + V((-.004, -.014, up * .55)), q + V((-.018 - .016 * t, .004, up)), q + V((-.042 - .010 * t, .040, up * .98)), q + V((-.055, .040 + L0 * .75, up * .55))]
        o = tube('lock', spline(P, 20), list(np.interp(np.linspace(0, 1, 20), [0, .25, .6, 1], [.006, .0115, .0095, .0008])), 10, flat=(1, .62)); displace(o, lambda p, n: .0009 * math.sin((p.x + p.y * .4) * 1700)); rigid(o, 'head'); paint(o, M['hair'], tip); parts.append(o)
    def side(y, z, s=1, l=.0009): h = bh.ray_cast(V((s * .4, y, z)), V((-s, 0, 0)), .5); return h[0] + h[1] * l
    # ---- glasses
    gy = min(front(bh, x, EC.z, 0)[0].y for x in (.0, .03, .05)) - .004
    for s in (1, -1):
        w, hh, cx = .0365, .0275, s * .0445; R = [V((cx + math.copysign(abs(math.cos(a)) ** .72, math.cos(a)) * w, gy + .011 * (abs(cx + math.cos(a) * w) / .08) ** 2, EC.z - .002 + math.copysign(abs(math.sin(a)) ** .80, math.sin(a)) * hh - .002 * (math.sin(a) < 0) * abs(math.cos(a)))) for a in np.linspace(0, 2 * math.pi, 45)]
        o = tube('rim', R, .0026, 8, False); rigid(o, 'head'); paint(o, M['frame']); parts.append(o); e = V((s * .0815, gy + .012, EC.z + .010)); o = tube('temple', spline([e, e + V((s * .012, .016, .001)), side(-.035, EC.z + .010, s, .004), side(.0, EC.z + .009, s, .004)], 14), .0026, 8); rigid(o, 'head'); paint(o, M['frame']); parts.append(o)
    o = tube('bridge', [V((.010, gy, EC.z + .007)), V((0, gy - .002, EC.z + .0105)), V((-.010, gy, EC.z + .007))], .0026, 8); rigid(o, 'head'); paint(o, M['frame']); parts.append(o)
    # ---- the giveaway: a lit seam from the temple to the jaw and a port behind it
    for s in (1, -1):
        for ln in ([(-.084, 1.588), (-.074, 1.570), (-.072, 1.540), (-.090, 1.508)], [(-.074, 1.570), (-.096, 1.556)]):
            o = tube('seam', spline([side(y, z, s) for y, z in ln], 30), .0013, 8); rigid(o, 'head'); paint(o, M['glow']); parts.append(o)
        c = side(-.090, 1.508, s, .001); o = sphere('node', .0034, c, 14, 10); rigid(o, 'head'); paint(o, M['glow']); parts.append(o)
    # ---- shirt collar, knit, blazer
    def collar(u, v): a = (u - .5) * 2 * (math.pi - .17); fr = float(smoothstep(1.7, math.pi - .2, abs(a))); r = .076 + .018 * v; dz = .046 - v * (.040 + .030 * fr ** 2); sx = math.sin(a); return V((sx * r * (1 + .10 * v * fr) + math.copysign(.014, sx) * v * fr, .028 + math.cos(a) * r * 1.05 - .012 * v * fr, 1.412 + dz - .030 * fr))
    k = sheet('collar', 76, 12, collar); push_out(k, body, .006); smooth_mod(k, .4, 3); solidify(k, .0035, 1); copy_weights(body, k, 4); paint(k, M['shirt']); parts.append(k)
    knit = shell(body, lambda c, n, f: .90 < c.z < (1.395 - .030 * max(0, 1 - (c.x / .08) ** 2) if c.y < .02 else 1.41) and abs(c.x) < .19, lambda c: .010, 'knit', 1); displace(knit, lambda p, n: .0012 * math.sin(math.atan2(p.x, -p.y) * 130)); push_out(knit, body, .006); copy_weights(body, knit); paint(knit, M['knit'], lambda p, n: [.9 + .14 * (math.sin(math.atan2(p.x, -p.y) * 130) > 0)] * 3); bk = bvh_of(knit); parts.append(knit)
    rb = [front(bk, x, 1.392 - .034 * (1 - (x / .075) ** 2), .003)[0] for x in np.linspace(-.075, .075, 21)]; o = tube('neckrib', rb, .0085, 10, flat=(1, .6)); copy_weights(body, o); paint(o, M['knit'], color=(.8, .8, .8)); parts.append(o)
    op = lambda z: float(np.interp(z, [.84, .95, 1.06, 1.16, 1.28, 1.40], [.085, .062, .050, .060, .074, .070]))
    jk = shell(body, lambda c, n, f: (.862 < c.z < 1.432 and abs(c.x) < .262) or (abs(c.x) >= .2 and c.z > .885), lambda c: .0165 + .010 * float(smoothstep(1.02, .88, c.z)) * (abs(c.x) < .24) - .005 * float(smoothstep(1.38, 1.43, c.z)), 'jacket', 2)
    simulate(jk, body, frames=30, pin=lambda c: 1. if c.z > 1.385 or (c.z < .905 and abs(c.x) < .25) or (abs(c.x) < .2 and c.y < 0) or (abs(c.x) > .3 and c.z < .935) else 0, grow=.035, gravity=.6, stiff=20, bend=2.5); push_out(jk, body, .0125); bj = bvh_of(jk); copy_weights(body, jk)
    def flare(p): f = float(smoothstep(1.0, .86, p.z)) * (abs(p.x) < .24); return V((p.x * (1 + .07 * f), (p.y + .02) * (1 + .13 * f) - .02, p.z - (.065 * float(smoothstep(1.02, .865, p.z)) if abs(p.x) < .24 else 0)))
    delete_faces(jk, lambda c, n, f: not (c.y < -.01 and abs(c.x) < op(c.z) and n.y < .4)); xform(jk, flare); solidify(jk, .006, 1); paint(jk, M['navy'], lambda p, n: [1 + .10 * fbm(p, 12)] * 3); parts.append(jk)
    for s in (1, -1):
        L = 'LR'[s < 0]; lp = [(op(z) - .006, z) for z in np.linspace(1.395, 1.03, 16)] + [(op(1.03) + .004, 1.03)] + [(op(z) + w, z) for z, w in ((1.10, .026), (1.18, .048), (1.265, .066), (1.322, .074), (1.336, .046), (1.350, .060), (1.385, .044), (1.402, .012))]
        o = decal('lapel', bj, [(s * x, z) for x, z in lp], .0105, 7); solidify(o, .0035, 1); weights_like(jk, o); paint(o, M['navy'], color=(1.35, 1.35, 1.4)); parts.append(o)
        ed = spline([front(bj, s * (op(z) + .002), z, .007)[0] for z in np.linspace(1.03, .88, 9)], 20); o = tube('edge', [flare(p) for p in ed], .0032, 8); weights_like(jk, o); paint(o, M['navy'], color=(1.3, 1.3, 1.35)); parts.append(o)
        # shirt cuff, tape, watch
        a, b = V(J['elbow']), V(J['wrist']); a.x *= s; b.x *= s; d = (b - a).normalized(); rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        o = tube('cuff', [a.lerp(b, t) for t in (.83, .87, .95, .965)], [.040, .0415, .0395, .0365], 30); delete_faces(o, lambda c, n, f: abs(n.dot(d)) < .9); solidify(o, .004, 1); rigid(o, 'farm.' + L); paint(o, M['shirt']); parts.append(o)
        for i in range(3):
            q = V(J['elbow']).lerp(V(J['wrist']), .80) + V((.030, .018 - .0 * i, 0)); q.x *= s; q += d * (-.020 * i); o = sphere('button', .0062, q, 14, 8, (1, 1, .8)); rigid(o, 'farm.' + L); paint(o, M['metal']); parts.append(o)
    # bare fingers, taped knuckles and palm
    hm = hand_mesh(body, J, off=.0004); ax = (V(J['hand']) - V(J['wrist'])).normalized(); along = lambda c: (V((abs(c.x), c.y, c.z)) - V(J['wrist'])).dot(ax); paint(hm, M['skin'], lambda p, n: [1 - .10 * float(smoothstep(.10, .15, along(p)))] * 3); parts.append(hm)
    tp = dup(body, 'tape'); delete_faces(tp, lambda c, n, f: abs(c.x) > .28 and c.z < .95 and -.03 < along(c) < .112 and (V((abs(c.x), c.y, c.z)) - V(F[0][0])).length > .040); subsurf(tp, 1); displace(tp, lambda p, n: .0036 + .0014 * (math.sin(along(p) * 2 * math.pi / .017 + 3 * p.x) > 0)); solidify(tp, .002, 1); paint(tp, M['tape'], lambda p, n: [.93 + .1 * (math.sin(along(p) * 2 * math.pi / .017 + 3 * p.x) > 0)] * 3); parts.append(tp)
    # ---- trousers with a pressed crease, belt, trainers
    pn = shell(body, lambda c, n, f: .075 < c.z < .985 and abs(c.x) < .26, lambda c: .009 + .010 * float(smoothstep(.9, .6, c.z)) * float(smoothstep(.06, .3, c.z)) + .010 * float(smoothstep(.25, .1, c.z)), 'pants', 2)
    simulate(pn, body, frames=26, pin=lambda c: 1. if c.z > .945 or c.z < .12 else 0, grow=.05, gravity=.7, stiff=18, bend=1.5); push_out(pn, body, .005); copy_weights(body, pn); split_legs(pn); displace(pn, lambda p, n: .004 * math.exp(-((abs(p.x) - np.interp(p.z, [.1, .47, .9], [.18, .145, .10])) / .010) ** 2) * (n.y < -.2) * float(smoothstep(.88, .8, p.z))); paint(pn, M['pant'], lambda p, n: [1 + .08 * fbm(p, 20)] * 3); solidify(pn, .004, 1); parts.append(pn)
    sa = sash('belt', body, .962, .036, .016, t=.002, folds=1, cy=-.02); copy_weights(body, sa); paint(sa, M['belt']); parts.append(sa); q = front(bvh_of(sa), 0, .962, .003)[0]; o = box('buckle', (.046, .008, .034), q, bev=.003); rigid(o, 'hips'); paint(o, M['metal']); parts.append(o)
    parts += both(lambda j, s: sneaker(j, dict(upper=M['shoe'], sole=M['rub'], trim=M['trim'], lace=M['rub']), hi=.105, big=1.10), J)
    # ---- lanyard and pass
    for s in (1, -1):
        P = [V((s * .060, .035, 1.435)), V((s * .072, -.045, 1.405))] + [front(bk, s * x, z, .007)[0] for x, z in ((.060, 1.35), (.038, 1.28), (.012, 1.212))]; o = tube('lan', spline(P, 30), .0085, 8, flat=(1, .22)); copy_weights(body, o); paint(o, M['strap']); parts.append(o)
    P = [V(p) for p in bd['pts']]; y0 = front(bk, 0, 1.205, .010)[0].y; off = V((0, y0 - P[0].y, 0)); o = tube('clip', [P[0] + off, P[0] + off + V((0, 0, -.030))], .0042, 10); rigid(o, 'badge0'); paint(o, M['metal']); parts.append(o)
    c = P[0] + off + V((0, -.002, -.098)); o = box('card', (.084, .0055, .116), c, bev=.0035); rigid(o, 'badge0'); paint(o, M['card']); parts.append(o); fy = c.y - .0034
    def dec(nm, dims, x, z, m, col=(1, 1, 1)): o = box(nm, (dims[0], .0016, dims[1]), (c.x + x, fy, c.z + z), bev=.0006, seg=1); rigid(o, 'badge0'); paint(o, M[m], color=col); parts.append(o)
    dec('bar', (.084, .022), 0, .044, 'strap'); dec('photo', (.034, .040), -.018, .006, 'navy', (1.4, 1.4, 1.4)); [dec('tx', (w, .005), .016 + w / 2 - .012, z, 'pant') for w, z in ((.030, .018), (.022, .006), (.026, -.006))]; [dec('code', (.0022 + .0016 * (i % 3), .018), -.030 + .0068 * i, -.038, 'frame') for i in range(10)]
    o = sphere('ph', .0085, (c.x - .018, fy - .001, c.z + .012), 16, 10, (1, .3, 1)); rigid(o, 'badge0'); paint(o, M['knit'], color=(2, 2, 2)); parts.append(o)
    budget(parts, 66000); bake_ao(parts, 40, .28, skip=('glow',))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-22, 1.56, 1.25, None), (155, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
