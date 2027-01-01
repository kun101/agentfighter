"""SeekDeep: a grappler built like a submarine. Whale head and flukes, wet blue hide, ruined white gi, violet belt, red gloves."""
from core import *
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male'); F = finger_joints(body, J); C = V((0, -.045, 1.63))
    # bulk up: thicker torso, traps, arms and legs; joints stay put
    def bulk(p, n):
        z, x = p.z, abs(p.x); arm = float(smoothstep(.2, .27, x)) * float(smoothstep(.84, .95, z)); tor = float(smoothstep(.9, 1.05, z)) * float(smoothstep(1.46, 1.36, z)) * (1 - arm); leg = float(smoothstep(.12, .3, z)) * float(smoothstep(.98, .85, z))
        return .054 * tor + .028 * arm + .024 * leg + .014 * math.exp(-((p - V((math.copysign(.215, p.x), .01, 1.30))).length / .08) ** 2)
    displace(body, bulk); smooth_mod(body, .3, 2)
    M = {'hide': material('main_skin', hexc('#2F55D8'), .46), 'gi': material('gi_gi', hexc('#E9E5EE'), .85), 'belt': material('belt_canvas', hexc('#5B2FB4'), .7), 'glove': material('glove_leather', hexc('#C41F22'), .32), 'tooth': material('tooth_enamel', hexc('#F8F4E6'), .25), 'eye': material('eye_glass', (1, 1, 1), .08), 'glow': material('glow', hexc('#CFEFFF'), 1, 0, hexc('#CFEFFF')), 'band': material('wrist_canvas', hexc('#6A3CD0'), .7)}
    tail = dict(name='tail', parent='hips', pts=[(0, .12, .98), (0, .27, .93), (0, .42, .96), (0, .55, 1.08), (0, .63, 1.25), (0, .66, 1.42)])
    bl = [dict(name=f'belt{s}', parent='hips', pts=[(x * .02, -.20, .94), (x * .05, -.225, .81), (x * .065, -.22, .68)]) for s, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=[tail] + bl + eye_bones({'eyeL': (.17, -.23, 1.66), 'eyeR': (-.17, -.23, 1.66), 'browL': (.15, -.24, 1.70), 'browR': (-.15, -.24, 1.70)})); auto_weights(body, rig, lambda b: not b.startswith(('tail', 'belt', 'eye', 'brow'))); parts = []
    BL, PALE = V(hexc('#2F55D8')), V(hexc('#E6ECF8')); rel = lambda c: tuple(V(c)[i] / max(.004, BL[i]) for i in range(3))
    def skinc(p, n):                                                    # countershading: pale front and inner limbs, speckled back
        k = float(smoothstep(.1, .75, -n.y)) * float(smoothstep(.16, .05, abs(p.x))) * float(smoothstep(.95, 1.02, p.z)); sp = fbm(p, 26); c = BL.lerp(PALE, k * .92) * (1 + .12 * fbm(p, 6)); c = c * (1.35 if sp > .55 and n.y > -.1 else 1); return rel(c)
    hide = dup(body, 'hide'); delete_faces(hide, lambda c, n, f: c.z < 1.46 and not (abs(c.x) > .28 and c.z < .845) and not (.30 < c.z < .9 and abs(c.x) < .2)); paint(hide, M['hide'], skinc); parts.append(hide); bb = bvh_of(body)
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
    nk = ring_sheet('neck', 48, 14, lambda a, v: V((math.cos(a) * (.125 + .05 * (1 - v)), .01 + math.sin(a) * (.12 + .035 * (1 - v)), 1.37 + .15 * v))); copy_weights(body, nk, 2); paint(nk, M['hide'], lambda p, n: rel(BL.lerp(PALE, float(smoothstep(.2, .8, -n.y))))); parts.append(nk)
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
    # the gi: sleeves ripped off at the shoulder, trousers shredded below the knee
    jk = shell(body, lambda c, n, f: .84 < c.z < 1.41 and abs(c.x) < .262 and not (c.y < 0 and abs(c.x) < (c.z - 1.06) * .36), lambda c: .012 + .012 * float(smoothstep(1., .84, c.z)), 'jacket', 2); simulate(jk, body, frames=30, pin=lambda c: 1. if c.z > 1.37 or .94 < c.z < .98 else 0, grow=.06, gravity=.7); push_out(jk, body, .006); copy_weights(body, jk)
    delete_faces(jk, lambda c, n, f: abs(c.x) < .225 + .03 * noise.noise(V((c.y * 40, c.z * 40, 1))) and c.z > .855 + .03 * abs(noise.noise(V((c.x * 30, c.y * 30, 3)))))
    dirt = lambda p, n: (lambda k: (1 - .22 * k, 1 - .26 * k, 1 - .24 * k))(max(0, min(1, .5 + 1.1 * fbm(p, 6) + .5 * float(smoothstep(.7, .3, p.z))))); cinch(jk, body, .965, .075, .008); S0 = solidify(jk, .008, 1); paint(jk, M['gi'], dirt); parts.append(jk); bj = bvh_of(jk)
    for s in (1, -1):                                                   # thick lapel
        pts = [front(bj, s * x, z, .004)[0] for x, z in [((z - 1.05) * .36 + .004, z) for z in np.linspace(1.33, 1.07, 14)]] + [front(bj, -s * .03, .99, .004)[0]]; o = tube('lapel', pts, .019, 12, flat=(1.1, .38)); copy_weights(body, o); paint(o, M['gi'], dirt); parts.append(o)
    pn = shell(body, lambda c, n, f: .18 < c.z < 1.0 and abs(c.x) < .26, lambda c: .014 + .035 * float(smoothstep(.95, .6, c.z)), 'pants', 2); simulate(pn, body, frames=32, pin=lambda c: 1. if c.z > .95 else 0, grow=.12, gravity=.5); push_out(pn, body, .006); copy_weights(body, pn); split_legs(pn); torn(pn, .21, .17, 30, 5); solidify(pn, .007, 1); paint(pn, M['gi'], dirt); parts.append(pn)
    rl = decal('logo', bj, [(.10 + .030 * math.cos(a) * (1 + .25 * math.cos(a)), 1.19 + .017 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]], .004, 4); weights_like(jk, rl); paint(rl, M['band'], color=(.5, 1.3, 1.5)); parts.append(rl)
    sa = sash('belt', body, .965, .075, .018, t=.010, folds=1, cy=-.02); copy_weights(body, sa); paint(sa, M['belt'], lambda p, n: [.95 + .12 * fbm(p, 12)] * 3); parts.append(sa); kp = front(bvh_of(sa), 0, .965, .012)[0]; parts += knot(M['belt'], kp, 1.35, tails=())
    for ch in bl: parts.append(ribbon('end', ch, .034, .038, M['belt'], .010, 26, 8, .005, base='hips'))
    # gloves: big padded red mitts with violet cuffs
    g, _ = hands_to(body, J, dict(J), 1.18, .008, .0075); F2 = None; paint(g, M['glove'], lambda p, n: [.95 + .12 * fbm(p, 20)] * 3); copy_weights(body, g, 2); parts.append(g)
    for s in (1, -1):
        a, b = V(J['elbow']), V(J['wrist']); d = (b - a).normalized(); d.x *= s
        for k0, k1, r0, r1, m in ((.70, .98, .056, .062, 'glove'), (.52, .72, .060, .060, 'band'), (.60, .64, .064, .064, 'gi')):
            c0, c1 = a.lerp(b, k0), a.lerp(b, k1); c0.x *= s; c1.x *= s; o = tube('cuff', [c0.lerp(c1, t) for t in np.linspace(0, 1, 9)], [r0 * .95] + list(np.linspace(r0, r1, 7)) + [r1 * .95], 28); displace(o, lambda p, n: .002 * fbm(p, 40)); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M[m]); parts.append(o)
    budget(parts, 64000); bake_ao(parts, 40, .3, skip=('glow', 'tooth'))
    if prev: preview(prev, ((28, 1.0, 4.4, None), (-35, 1.3, 2.4, None), (150, 1.0, 4.6, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
