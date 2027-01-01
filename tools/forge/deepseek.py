"""SeekDeep: a sumo grand champion who happens to be a whale. Huge grooved belly, flukes, wet blue hide, violet mawashi under a champion's white rope, red gloves."""
from core import *
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); F = finger_joints(body, J); C = V((0, -.045, 1.63))
    # bulk up: a barrel of a belly, thick neck, arms and thighs; joints stay put
    def bulk(p, n):
        z, x = p.z, abs(p.x); ss = lambda a, b, q: float(smoothstep(a, b, q)); arm = ss(.2, .27, x) * ss(.84, .95, z); tor = ss(.9, 1.05, z) * ss(1.46, 1.36, z) * (1 - arm); leg = ss(.12, .3, z) * ss(.98, .85, z); g = lambda c, r: math.exp(-((V((x, p.y, z)) - V(c)).length / r) ** 2)
        return .050 * tor + .032 * arm + .032 * leg + .020 * g((.215, .01, 1.30), .08)  + .030 * g((.07, .03, 1.42), .07)
    hide = load_body('male', 1); hide.name = 'hide'                       # weights are taken from the lean body, before it bulks up
    M = {'hide': material('main_skin', hexc('#2F55D8'), .46), 'gi': material('gi_rope', hexc('#F2EEE6'), .9), 'paper': material('shide_paper', hexc('#FFFFFF'), .7), 'belt': material('belt_canvas', hexc('#5B2FB4'), .7), 'glove': material('glove_leather', hexc('#C41F22'), .32), 'tooth': material('tooth_enamel', hexc('#F8F4E6'), .25), 'eye': material('eye_glass', (1, 1, 1), .08), 'glow': material('glow', hexc('#CFEFFF'), 1, 0, hexc('#CFEFFF')), 'band': material('wrist_canvas', hexc('#6A3CD0'), .7)}
    tail = dict(name='tail', parent='hips', pts=[(0, .12, .98), (0, .27, .93), (0, .42, .96), (0, .55, 1.08), (0, .63, 1.25), (0, .66, 1.42)])
    bl = [dict(name=f'belt{s}', parent='hips', pts=[(x, -.27, .93), (x * 1.1, -.285, .80), (x * 1.15, -.28, .67)]) for s, x in (('L', .09), ('C', 0.), ('R', -.09))]
    rig = build_rig(J, fingers=F, chains=[tail] + bl + eye_bones({'eyeL': (.17, -.23, 1.66), 'eyeR': (-.17, -.23, 1.66), 'browL': (.15, -.24, 1.70), 'browR': (-.15, -.24, 1.70)})); auto_weights(body, rig, lambda b: not b.startswith(('tail', 'belt', 'eye', 'brow'))); parts = []
    copy_weights(body, hide, 1); displace(body, bulk); smooth_mod(body, .4, 4); displace(hide, bulk); smooth_mod(hide, .4, 5)
    BL, PALE = V(hexc('#2F55D8')), V(hexc('#E6ECF8')); rel = lambda c: tuple(V(c)[i] / max(.004, BL[i]) for i in range(3))
    def skinc(p, n):                                                    # countershading: a pale grooved belly, speckled back
        k = 0 * float(smoothstep(-.05, .45, -n.y)) * float(smoothstep(.215, .165, abs(p.x))) * float(smoothstep(.88, .94, p.z)) * float(smoothstep(1.47, 1.40, p.z)) * (p.y < .02); sp = fbm(p, 26); gr = abs(math.sin(math.atan2(p.x, .10 - p.y) * 21)) ** .5; c = BL.lerp(PALE * (.66 + .34 * gr), k * .95) * (1 + .12 * fbm(p, 6)); c = c * (1.35 if sp > .55 and n.y > -.1 else 1)
        return rel(c)
    delete_faces(hide, lambda c, n, f: c.z < 1.46 and not (abs(c.x) > .28 and c.z < .845)); paint(hide, M['hide'], skinc); parts.append(hide)
    # the trunk is its own barrel: chest, great round belly and a neck as wide as the head
    TZ = [.84, .90, .97, 1.05, 1.13, 1.21, 1.29, 1.36, 1.42, 1.48, 1.54]; TX = [.150, .190, .226, .240, .226, .202, .184, .170, .156, .146, .145]; TF = [.130, .200, .290, .345, .325, .255, .196, .165, .150, .144, .140]; TB = [.130, .158, .172, .174, .170, .168, .166, .156, .148, .144, .140]
    cub = lambda V0, z: float(np.interp(z, zz, np.convolve(np.pad(np.interp(zz, TZ, V0), 12, 'edge'), np.ones(25) / 25, 'valid')))
    zz = np.linspace(TZ[0], TZ[-1], 200); groove = lambda a: (1 - abs(math.sin(a * 17)) ** .55)
    def trunk(a, v):
        z = TZ[0] + (TZ[-1] - TZ[0]) * v; x, y = math.cos(a), math.sin(a); fr = max(0, -y); e = .88; q = lambda c: math.copysign(abs(c) ** e, c)
        r = cub(TF, z) if y < 0 else cub(TB, z); pec = .016 * math.exp(-((z - 1.285) / .05) ** 2) * math.exp(-((abs(x) - .50) / .28) ** 2) * (y < 0); na = .010 * math.exp(-((a - 1.5 * math.pi) / .055) ** 2 - ((z - 1.02) / .014) ** 2)
        k = 1 - .020 * groove(a) * float(smoothstep(.25, .55, fr)) * float(smoothstep(.90, .97, z)); return V((q(x) * (cub(TX, z)) * k, .005 + q(y) * (r + pec - na) * k, z))
    tk = face_out(ring_sheet('trunk', 192, 74, trunk))
    def trunk_w(o):
        P = co(o); nm = ['hips', 'spine', 'chest', 'neck', 'head']; kz = [.95, 1.07, 1.24, 1.43, 1.52]; return set_weights(o, nm, np.stack([np.interp(P[:, 2], kz, np.eye(5)[i]) for i in range(5)], 1))
    def trunkc(p, n):
        a = math.atan2(p.y, p.x); k = float(smoothstep(.10, .34, -math.sin(a))); return rel(BL.lerp(PALE * (1 - .42 * groove(a)), k) * (1 + .10 * fbm(p, 6)))
    trunk_w(tk); paint(tk, M['hide'], trunkc); parts.append(tk)
    # whale head: one big smooth hull with a jaw line, throat grooves, blowhole and dorsal fin
    def hull(a, v):
        # axis runs front (v=0) to back (v=1)
        t = v * math.pi; y = -math.cos(t); r = math.sin(t) ** .72; ca, sa = math.cos(a), math.sin(a); up = max(0, sa); dn = max(0, -sa)
        x = ca * r * .278 * (1 - .12 * max(0, y)) ; z = sa * r * (.25 if sa > 0 else .215) + .035 * (1 - y * y) * up; yy = y * (.315 if y < 0 else .265) - .018 * dn * r
        g = .0065 * (1 if dn > .28 and y < .45 else 0) * min(1, (dn - .28) * 5) * min(1, max(0, (.45 - y) * 4)) * (abs(math.sin(a * 17)) ** .6 - .6) if dn > .28 else 0
        d = V((ca, 0, sa)); return C + V((x, yy, z)) + d * g
    H = face_out(weld(ring_sheet('head', 136, 70, hull), .0004)); bh = bvh_of(H); jaw = lambda p: 1.625 + .022 * math.cos(p.x * 11) - .12 * max(0, p.y + .05) - C.z
    def hc(p, n):
        q = p - C; j = jaw(p); c = BL.lerp(PALE, float(smoothstep(.004, -.008, q.z - j)) * float(smoothstep(.14, .05, q.y)))
        m = math.exp(-((q.z - j) / (.006 + .015 * float(smoothstep(-.10, -.20, q.y)))) ** 4) * (1 if q.y < .05 else 0); c = c * (1 - .97 * m); c = c.lerp(V((.01, .015, .05)), .0)
        if q.z < j and q.y < .1: c = c * (.72 + .28 * abs(math.sin(math.atan2(q.z, q.x) * 17)) ** .5)
        sc = math.exp(-(((q.x - .05) * .8 + (q.z - .12) * .6) / .004) ** 2) * (1 if .05 < q.z < .17 and q.x > -.03 else 0) if q.y < 0 else 0; c = c.lerp(PALE, .5 * sc); return rel(c * (1 + .1 * fbm(p, 7) + (.25 if fbm(p, 24) > .55 and q.z > j + .05 else 0)))
    def hw(o, k=0): copy_weights(body, o, 0); nm, W = weights_of(o); nm = nm if 'head' in nm else nm + ['head']; W = W if W.shape[1] == len(nm) else np.hstack([W, np.zeros((len(W), 1))]); W[:] = 0; W[:, nm.index('head')] = 1; return set_weights(o, nm, W)
    hw(H); paint(H, M['hide'], hc); parts.append(H)
    for i in range(18):                                                 # a saw of teeth along the jaw, bared at the front
        x = (i - 8.5) * .0245; lo = i % 2; z = 1.625 + .022 * math.cos(x * 11) + .010; q, nn = front(bh, x, z, 0)
        for _ in range(3): z = C.z + jaw(q); q, nn = front(bh, x, z, 0)
        L0 = (.030 if lo else .042) * (1.3 if i in (4, 6, 11, 13) else 1); dz = V((0, 0, 1 if lo else -1)); o = tube('tooth', [q - dz * .020 + nn * .001, q - dz * .004 + nn * .006, q + dz * (L0 - .020) + nn * .006], [.0175, .0145, .0008], 10); hw(o); paint(o, M['tooth']); parts.append(o)
    def fin(name, c, L, hh, th, sweep, ax, up, side, bone):
        vs, fs, cols, rows = [], [], 20, 16; c, ax, up, side = V(c), V(ax), V(up), V(side)
        o = ring_sheet(name, 24, 18, lambda a, v: c + up * (hh * v) + ax * (math.cos(a) * L * (1 - v) ** .62 * .5 + sweep * v ** 1.7) + side * (math.sin(a) * th * (1 - v ** 1.4 * .9))); weld(o); face_out(o); rigid(o, bone); return o
    f = fin('dorsal', C + V((0, .05, .238)), .20, .19, .020, .13, (0, 1, 0), (0, 0, 1), (1, 0, 0), 'head'); paint(f, M['hide'], lambda p, n: rel(BL * .8)); parts.append(f)
    for s in (1, -1):                                                   # eyes under a heavy scowling ridge
        ec = V((s * .180, -.215, 1.665)); h = bh.find_nearest(ec); p0, n0 = h[0], h[1]; n0 = n0 if n0.dot(p0 - C) > 0 else -n0
        so = sphere('sock', .046, p0 - n0 * .030, 24, 16); rigid(so, 'head'); paint(so, M['hide'], lambda p, n: (.12, .12, .2)); parts.append(so)
        e = sphere('eye', .0305, p0 - n0 * .002, 28, 20); ir = (p0 + V((s * -.3, -1.6, 1.1)) - p0).normalized(); ir = (n0 + V((-s * .05, -.28, -.03))).normalized(); q0 = p0 - n0 * .002; rigid(e, 'eyeL0' if s > 0 else 'eyeR0'); paint(e, M['eye'], lambda p, n: (lambda d: (.004, .004, .01) if d > .93 else tuple(V(hexc('#59D8FF')) * (1.1 - .6 * (d - .74) / .19)) if d > .74 else (.01, .02, .06) if d > .71 else (.88, .9, .95))((p - q0).normalized().dot(ir))); parts.append(e)
        t0 = n0.cross(V((0, 0, 1))).normalized() * (1 if s > 0 else -1); t0 = t0 if t0.x * s > 0 else -t0; br = tube('brow', [p0 + n0 * .006 - t0 * .074 + V((0, 0, -.010)), p0 + n0 * .022 - t0 * .024 + V((0, 0, .022)), p0 + n0 * .014 + t0 * .030 + V((0, 0, .044)), p0 + t0 * .072 + V((0, 0, .048))], [.013, .026, .022, .009], 12); rigid(br, 'browL0' if s > 0 else 'browR0'); paint(br, M['hide'], lambda p, n: rel(BL * .42)); parts.append(br)
    # tail with flukes
    P = [V(p) for p in tail['pts']]; sp = spline(P, 60); bn = [f'tail{i}' for i in range(5)]; o = tube('tail', sp, list(np.interp(np.linspace(0, 1, 60), [0, .15, .5, .85, 1], [.10, .115, .085, .045, .032])), 26, flat=(1, 1)); chain_weights(o, bn, P, 'hips'); paint(o, M['hide'], lambda p, n: rel(BL.lerp(PALE, .9 * float(smoothstep(.25, .8, -n.z if p.y < .45 else n.y)))*(1 + .1 * fbm(p, 9)))); parts.append(o)
    tp = P[-1]
    for s in (1, -1):
        def fl(a, v): w = .088 * (1 - v) ** .55 + .004; ba = tp + V((s * (.02 + .235 * v), -.012 * math.sin(v * 3), .0 + .16 * v ** .8 - .05 * v ** 3)); return ba + V((-s * .0, 0, 1)) * (math.cos(a) * w * .9 - .04 * (1 - v)) + V((0, 1, 0)) * (math.sin(a) * .020 * (1 - .8 * v))
        o = face_out(weld(ring_sheet('fluke', 24, 22, fl))); rigid(o, 'tail4'); paint(o, M['hide'], lambda p, n: rel(BL * (.75 + .1 * fbm(p, 12)))); parts.append(o)
    # the mawashi: a broad violet belt and a cloth drawn up between the legs, over dark shorts
    sh = shell(body, lambda c, n, f: .70 < c.z < 1.0 and abs(c.x) < .215, lambda c: .010, 'shorts', 1); sd = co(sh)[:, 0].copy(); push_out(sh, body, .007); copy_weights(body, sh); no_arms(sh, 'hips'); split_legs(sh, side=sd); solidify(sh, .005, 1); paint(sh, M['belt'], lambda p, n: (.20, .22, .55)); parts.append(sh)
    sa = sash('mawashi', tk, .935, .125, .012, t=.010, folds=3, cy=-.02); trunk_w(sa); paint(sa, M['belt'], lambda p, n: [1 + .12 * fbm(p, 12)] * 3); parts.append(sa); bw = bvh_of(sa)
    o = sheet('apron', 15, 26, lambda u, v: (lambda x, z: front(bw, x, max(z, .905), .010)[0] * 1 + V((0, .30 * max(0, .905 - z), min(0, z - .905))))((u - .5) * (.19 - .09 * v), 1.0 - .24 * v)); solidify(o, .010, 1); copy_weights(body, o, 3, lambda nm, W, P: (['hips'], np.ones((len(P), 1)))); paint(o, M['belt'], lambda p, n: [1.15 + .1 * fbm(p, 12)] * 3); parts.append(o)
    # the champion's rope: three strands twisted together, fattest at the front, with folded paper streamers
    ring = []; RN = 120
    for i in range(RN):
        a = 2 * math.pi * i / RN; d = V((math.cos(a), math.sin(a), 0)); h = bw.ray_cast(V((0, -.02, .975)) + d * .6, -d, .6); ring.append(((h[0] if h[0] else d * .2 + V((0, -.02, .975))), d, .019 + .013 * max(0, -math.sin(a)) ** 2))
    for k in range(3):
        pts = [q + d * (r * 1.0 + math.cos(i / RN * 2 * math.pi * 17 + k * 2.094) * r * .55) + V((0, 0, .012 + math.sin(i / RN * 2 * math.pi * 17 + k * 2.094) * r * .55)) for i, (q, d, r) in enumerate(ring)]; o = tube('rope', pts + pts[:1], [r * .74 for _, _, r in ring] + [ring[0][2] * .74], 10, False); trunk_w(o); paint(o, M['gi'], lambda p, n: [.96 + .1 * fbm(p, 60)] * 3); parts.append(o)
    for ch in bl:
        P = [V(p) for p in ch['pts']]; q0 = front(bw, P[0].x, .96, .034)[0]; of = q0 - P[0]; P = [p + V((0, of.y, 0)) for p in P]
        for k in range(4):                                              # zig-zag: each fold hangs from the corner of the last
            c = P[0] + V(((.016 if k % 2 else -.016), -.004 - .003 * k, .012 - .062 * k)); w, hh = .024 + .004 * k, .074; o = from_data('shide', [c + V((-w, 0, 0)), c + V((w, 0, .010)), c + V((w, -.003, .010 - hh)), c + V((-w, -.003, -hh))], [(0, 1, 2, 3)], False); solidify(o, .0025, 0); chain_weights(o, [f"{ch['name']}{i}" for i in range(2)], P, 'hips'); paint(o, M['paper']); parts.append(o)
    # gloves: big padded red mitts with violet cuffs
    g, _ = hands_to(body, J, dict(J), 1.18, .008, .0075); F2 = None; paint(g, M['glove'], lambda p, n: [.95 + .12 * fbm(p, 20)] * 3); copy_weights(body, g, 2); parts.append(g)
    for s in (1, -1):
        a, b = V(J['elbow']), V(J['wrist']); d = (b - a).normalized(); d.x *= s
        for k0, k1, r0, r1, m in ((.70, .98, .056, .062, 'glove'), (.52, .72, .060, .060, 'band'), (.60, .64, .064, .064, 'gi')):
            c0, c1 = a.lerp(b, k0), a.lerp(b, k1); c0.x *= s; c1.x *= s; o = tube('cuff', [c0.lerp(c1, t) for t in np.linspace(0, 1, 9)], [r0 * .95] + list(np.linspace(r0, r1, 7)) + [r1 * .95], 28); displace(o, lambda p, n: .002 * fbm(p, 40)); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M[m]); parts.append(o)
    budget(parts, 64000); bake_ao(parts, 40, .3, skip=('glow', 'tooth', 'rope', 'paper'))
    if prev: preview(prev, ((28, 1.0, 4.4, None), (-35, 1.3, 2.4, None), (150, 1.0, 4.6, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
