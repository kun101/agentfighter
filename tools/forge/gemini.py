"""Gemi: a powerhouse whose head is a multicoloured blaze. The four-point star burns on his chest. White war vest, gold-edged spiked pauldrons and gauntlets, violet suit, torn scarf."""
from core import *
RB = ['#FF2D55', '#FF8A1F', '#FFD92E', '#35D67C', '#22B8E8', '#3F6BFF', '#9A4DFF', '#FF3FA0']
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male')
    # heavyweight frame: wide shoulders and lats over a hard waist, thick arms
    def mass(p, n):
        z, x = p.z, abs(p.x); arm = float(smoothstep(.2, .27, x)) * float(smoothstep(.86, .95, z)); ch = float(smoothstep(1.06, 1.24, z)) * float(smoothstep(1.45, 1.36, z)) * (1 - arm); leg = float(smoothstep(.14, .32, z)) * float(smoothstep(.98, .84, z)); delt = math.exp(-((p - V((math.copysign(.205, p.x), .01, 1.30))).length / .075) ** 2)
        trap = math.exp(-((z - 1.40) / .05) ** 2) * float(smoothstep(.03, .07, x)) * float(smoothstep(.2, .12, x))
        return .030 * ch + .021 * arm + .016 * leg + .016 * delt + .018 * trap + .004
    def wide(z, x): return .034 * float(smoothstep(.02, .17, x)) * max(float(smoothstep(1.08, 1.28, z)), float(smoothstep(.215, .26, x)) * float(smoothstep(.70, .76, z)))
    displace(body, mass); smooth_mod(body, .3, 2); xform(body, lambda p: V((p.x + math.copysign(wide(p.z, abs(p.x)), p.x), p.y, p.z)))
    for k in ('shoulder', 'elbow', 'wrist', 'hand'): J[k] = (J[k][0] + .034, *J[k][1:])
    F = finger_joints(body, J); C = V((0, -.022, 1.655))
    M = {'main': material('main_gi', hexc('#F1EDF6'), .72), 'dark': material('dark_satin', hexc('#2A1E52'), .5), 'accent': material('accent_satin', hexc('#7A45D6'), .46), 'gold': material('gold_metal', hexc('#E9B23C'), .24, 1), 'hide': material('hide_leather', hexc('#5B2CB4'), .4), 'black': material('black_canvas', hexc('#16131C'), .7), 'spike': material('spike_enamel', hexc('#FFC94A'), .34), 'plate': material('plate_enamel', hexc('#EFEAF6'), .28),
         'fire': material('head_flame', (1, 1, 1), 1), 'star': material('star_crystal', (1, 1, 1), .1, .1), 'glow': material('glow', hexc('#FFFFFF'), 1, 0, (1, 1, 1)), 'void': material('face_void', (.01, .01, .02), 1), 'wrap': material('wrap_linen', hexc('#E6E1EA'), .9), 'suit': material('suit_rubber', hexc('#3A2780'), .42)}
    tl = [dict(name=f'scarf{s}', parent='chest', pts=[(x * .07, .10, 1.44), (x * .12, .23, 1.42), (x * .17, .34, 1.31), (x * .20, .42, 1.13), (x * .22, .47, .93)]) for s, x in (('L', 1), ('R', -1))]
    tb = [dict(name=f'tab{n}', parent='hips', pts=[(0, y, .945), (0, y * 1.12, .77), (0, y * 1.2, .60), (0, y * 1.25, .44)]) for n, y in (('F', -.15), ('B', .15))]
    rig = build_rig(J, fingers=F, chains=tl + tb + eye_bones({'eyeL': (.055, -.19, 1.665), 'eyeR': (-.055, -.19, 1.665)})); auto_weights(body, rig, lambda b: not b.startswith(('scarf', 'tab', 'eye'))); parts = []
    pants = shell(body, lambda c, n, f: .25 < c.z < .98 and abs(c.x) < .26, lambda c: .010 + .034 * float(smoothstep(.92, .62, c.z)) * float(smoothstep(.24, .4, c.z)), 'pants', 2); simulate(pants, body, frames=32, pin=lambda c: 1. if c.z > .945 or c.z < .285 else 0, grow=.1, gravity=.6); push_out(pants, body, .004); copy_weights(body, pants); split_legs(pants); paint(pants, M['dark']); parts.append(pants)
    suit = dup(body, 'suit'); delete_faces(suit, lambda c, n, f: .88 < c.z < 1.47 and not (abs(c.x) > .27 and c.z < .975)); displace(suit, lambda p, n: .002); paint(suit, M['suit'], lambda p, n: [.8 + .5 * float(smoothstep(.0, .9, -n.y)) * float(smoothstep(.2, .1, abs(p.x)))] * 3); bs = bvh_of(suit)
    gloves = dup(body, 'gl'); delete_faces(gloves, lambda c, n, f: abs(c.x) > .27 and c.z < .99); displace(gloves, lambda p, n: .006); paint(gloves, M['hide']); parts.append(gloves)
    boots = boot('boots', body, J, .15); copy_weights(body, boots); paint(boots, M['black']); parts.append(boots)
    # war vest: sleeveless, hanging open around the star, gold piping on every edge
    op = lambda z: float(np.interp(z, [.92, 1.02, 1.12, 1.22, 1.32, 1.42], [.030, .075, .125, .158, .150, .095]))
    vest = shell(body, lambda c, n, f: .90 < c.z < 1.43 and abs(c.x) < .222 and not (c.y < .0 and n.y < .35 and abs(c.x) < op(c.z)), lambda c: .012 + .010 * float(smoothstep(1.0, .9, c.z)), 'vest', 2)
    displace(vest, lambda p, n: .004 * abs(math.sin(p.z * 38 + 5 * p.x + 3 * fbm(p, 5))) * float(smoothstep(1.28, 1.08, p.z))); push_out(vest, body, .007); copy_weights(body, vest); cinch(vest, body, .965, .065, .008, cy=-.02); solidify(vest, .007, 1); paint(vest, M['main']); bv = bvh_of(vest)
    parts.append(vest)
    for s in (1, -1):
        pts = []
        for z in np.linspace(1.40, .955, 30):
            h = bv.ray_cast(V((0, -.06 if z > 1.05 else -.1, z)), V((s, 0, 0)), .4); q, _ = front(bs, s * (op(z) + .004), z, .014); pts.append(q)
        o = tube('pipe', spline(pts, 44), .0085, 10, flat=(1.25, .8)); copy_weights(body, o); paint(o, M['gold']); parts.append(o)
    # the star: a faceted rainbow crystal set into the chest, gold rim
    R0, N, SC = .152, 64, V((0, 0, 1.248)); rb = [V(hexc(c)) for c in RB]
    def spec(a): t = (a / (2 * math.pi) * 8) % 8; i = int(t); f = t - i; return rb[i].lerp(rb[(i + 1) % 8], f)
    def rad(a): c, s = abs(math.cos(a)), abs(math.sin(a)); return R0 * (1 + .16 * s ** 6) / (c ** .60 + s ** .60) ** (1 / .60)
    vs, fs, cl = [], [], []; rings = 14; yb = min(front(bs, x, SC.z + z)[0].y for x in (-.06, 0, .06) for z in (-.05, 0, .05))
    for k in range(rings + 1):
        r = k / rings
        for i in range(N):
            a = 2 * math.pi * i / N; x, z = rad(a) * r * math.cos(a), SC.z + rad(a) * r * math.sin(a); q = front(bs, x, z)[0]; w = float(smoothstep(.9, .25, r)); y = (q.y * (1 - w) + min(q.y, yb) * w) - .008 - .020 * (1 - r) * (.55 + .45 * abs(math.cos(a * 2)) ** 4)
            vs.append(V((x, y, z))); cl.append((a, r))
    for k in range(rings):
        for i in range(N): fs.append((k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i))
    o = face_out(weld(from_data('star', vs, fs, False), .0002))
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    o.data.shade_flat(); copy_weights(body, o, 0, lambda nm, W, P: (['chest'], np.ones((len(P), 1))))
    def sc(p, n): x, z = p.x, p.z - SC.z; a = math.atan2(z, x); r = math.hypot(x, z) / max(.01, rad(a)); return tuple(spec(a + .5).lerp(V((1, 1, 1)), .04 + .75 * max(0, 1 - r * 2.2) ** 1.5))
    paint(o, M['star'], sc); parts.append(o); m = rings * N
    o = tube('srim', [vs[m + i % N] + V((0, -.002, 0)) for i in range(N + 1)], .0058, 8, False); rigid(o, 'chest'); paint(o, M['gold']); parts.append(o)
    # spiked pauldrons, gauntlets with a swept blade
    for s in (1, -1):
        L = 'LR'[s < 0]; a, b = V(J['shoulder']), V(J['elbow']); a.x *= s; b.x *= s; T = Matrix.Translation(a + V((s * .012, 0, .030))) @ Matrix.Rotation(s * .52, 4, 'Y')
        for k, (sx, sz, dz, mt) in enumerate(((.118, .082, .0, 'plate'), (.106, .075, -.042, 'accent'))):
            def cap(q, v, sx=sx, sz=sz): t = v * 1.62; pt = .030 * max(0, math.cos(q) * s) ** 3 * v ** 2; return V((math.cos(q) * sx * math.sin(t) * 1.0 + s * pt, math.sin(q) * (sx + .006) * math.sin(t), math.cos(t) * sz))
            o = weld(ring_sheet('pad', 48, 14, cap)); face_out(o); rm = tube('padr', [cap(q, 1) for q in np.linspace(0, 2 * math.pi, 49)], .0072, 8, False); solidify(o, .006, -1)
            for x, mm in ((o, mt), (rm, 'gold')): x.data.transform(T @ Matrix.Translation((s * .012 * k, 0, dz))); rigid(x, 'uarm.' + L); paint(x, M[mm]); parts.append(x)
        for (x, y, z, ln, r) in ((.050, .0, .066, .20, .030), (.088, .050, .036, .13, .023), (.088, -.050, .036, .13, .023)):
            c = T @ V((s * x, y, z)); dr = V((s * .72, y * 5, .55)); o = spike(c - dr.normalized() * .02, dr, (0, .15, 1), ln, r); rigid(o, 'uarm.' + L); paint(o, M['spike']); parts.append(o); o = torus('sock', r * 1.05, .007, seg=24, ring=8); o.data.transform(Matrix.Translation(c + dr.normalized() * .006) @ dr.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'uarm.' + L); paint(o, M['gold']); parts.append(o)
        a, b = V(J['elbow']), V(J['wrist']); a.x *= s; b.x *= s; d = (b - a).normalized(); outw = V((s, 0, 0)); outw = (outw - d * outw.dot(d)).normalized()
        o = tube('gaunt', [a.lerp(b, t) for t in np.linspace(.14, .93, 12)], list(np.interp(np.linspace(0, 1, 12), [0, .12, .35, .8, 1], [.070, .068, .066, .052, .056])), 30); delete_faces(o, lambda c, n, f: abs(n.dot(d)) < .9); solidify(o, .005, 1); rigid(o, 'farm.' + L); paint(o, M['plate']); parts.append(o)
        for t, r in ((.14, .071), (.40, .0665), (.93, .057)): o = torus('gr', r, .0068, seg=36, ring=10); o.data.transform(Matrix.Translation(a.lerp(b, t)) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'farm.' + L); paint(o, M['gold']); parts.append(o)
        for t, ln in ((.24, .125), (.46, .10), (.68, .075)): o = spike(a.lerp(b, t) + outw * .055, outw * .55 - d * .9, outw, ln * 1.25, .022, .12); rigid(o, 'farm.' + L); paint(o, M['spike']); parts.append(o)
        w = wraps('shin', body, J, .46, .97, 7, s, .046, .008); copy_weights(body, w); paint(w, M['wrap'], lambda p, n: [.94 + .1 * fbm(p, 60)] * 3); parts.append(w)
        a, b = V(J['knee']), V(J['ankle']); c = a.lerp(b, .45); c.x *= s; d = (b - a).normalized(); d.x *= s; o = torus('gs', .072, .009, seg=36, ring=10); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); copy_weights(body, o); paint(o, M['gold']); parts.append(o)
    sa = sash('belt', body, .965, .085, .020, t=.008, folds=2, cy=-.02); copy_weights(body, sa); paint(sa, M['black'], lambda p, n: (1.6, 1.5, 1.9)); parts.append(sa); kp = front(bvh_of(sa), .0, .965, .008)[0]
    bk = [V((math.sin(i * math.pi / 4) * (.052 if i % 2 == 0 else .021), 0, math.cos(i * math.pi / 4) * (.052 if i % 2 == 0 else .021))) for i in range(8)]; o = from_data('buck', [kp + p for p in bk] + [kp + V((0, -.022, 0))], [(i, (i + 1) % 8, 8) for i in range(8)], False)
    if normals(o)[8][1] > 0: o.data.flip_normals()
    rigid(o, 'hips'); paint(o, M['gold']); parts.append(o)
    # tabards, ripped at the hem
    for ch in tb:
        y = ch['pts'][0][1]; s = -1 if y < 0 else 1; P = [V(p) for p in ch['pts']]; sp = spline(P, 40)
        def tf(u, v): c = sp[int(round(v * 39))]; x = (u - .5) * 2; w = .095 + .04 * v; pt = .085 * (1 - abs(x)) * float(smoothstep(.75, 1, v)); return c + V((x * w, s * (.012 * math.cos(x * 7 + v * 2) * v - .03 * x * x), -pt))
        o = sheet('tab', 25, 40, tf); S = Surf(o, 25, 40); solidify(o, .006, 0); bn = [f"{ch['name']}{i}" for i in range(3)]; chain_weights(o, bn, P, 'hips'); paint(o, M['main'] if s < 0 else M['accent']); parts.append(o)
        for lf in (.0045, -.0045):
            for q in (S.band('e', 0, .09, 0, 1, lf, 3, 40), S.band('e', .91, 1, 0, 1, lf, 3, 40), S.band('e', .06, .94, .94, 1, lf, 24, 3)): weights_like(o, q); paint(q, M['gold']); parts.append(q)
            q = S.band('c', .36, .64, 0, .9, lf, 5, 40); weights_like(o, q); paint(q, M['accent'] if s < 0 else M['main']); parts.append(q)
    # scarf: a heavy loop and two long ribbons split at the ends
    for k, (z, r0, r) in enumerate(((1.462, .112, .036), (1.424, .140, .034))):
        o = face_out(weld(ring_sheet('loop', 56, 17, lambda a, v: V((math.cos(a) * (r0 + r * math.cos(v * 2 * math.pi)), .006 + math.sin(a) * (r0 + r * math.cos(v * 2 * math.pi)), z + r * .95 * math.sin(v * 2 * math.pi) - .03 * max(0, -math.sin(a)) + .012 * math.sin(a * 2 + k)))))); displace(o, lambda p, n: .007 * abs(math.sin(p.z * 100 + 3 * math.atan2(p.y, p.x) + k)) + .004 * fbm(p, 15)); copy_weights(body, o, 4, lambda nm, W, P: (['chest', 'neck'], np.c_[np.full(len(P), .65), np.full(len(P), .35)])); paint(o, M['accent' if k else 'main']); parts.append(o)
    for ch in tl:
        P = [V(p) for p in ch['pts']]; sp = spline(P, 48)
        def rf(u, v): x = (u - .5) * 2; tear = .10 * float(smoothstep(.82, 1, v)) * abs(math.sin(u * 9.4 + 1)) ; return sp[int(round(v * 47))] + V((x * (.040 + .060 * v), .014 * math.sin((u - .5) * 6 + v * 7), tear))
        o = sheet('tl', 17, 48, rf); S = Surf(o, 17, 48); solidify(o, .006, 0); bn = [f"{ch['name']}{i}" for i in range(4)]; chain_weights(o, bn, P, 'chest'); paint(o, M['main']); parts.append(o)
        for lf in (.0045, -.0045):
            for q in (S.band('e', 0, .09, 0, 1, lf, 3, 48), S.band('e', .91, 1, 0, 1, lf, 3, 48)): weights_like(o, q); paint(q, M['gold']); parts.append(q)
            q = S.band('v', .1, .9, .70, .80, lf, 9, 5); weights_like(o, q); paint(q, M['accent']); parts.append(q)
    # the blaze. Vertex colour carries data for the flame shader: r = how far towards a tip, g = place on the rainbow, b = how freely it moves
    def fire(o, h, g, b): rigid(o, 'head'); paint(o, M['fire'], lambda p, n: (max(0, min(1, h(p))), max(0, min(1, (g(p) + 1) / 2)), max(0, min(1, b(p))))); parts.append(o)
    hue = lambda p: .27 - 1.02 * max(0, (p.z - 1.51) / .56) + .10 * math.sin(2 * math.atan2(p.x, -(p.y - .02)) + 1.2)
    core = sphere('core', 1, seg=56, rings=44)
    def skull(q):
        t = q.z; jaw = float(smoothstep(.1, -.9, t)); x = q.x * (.148 - .050 * jaw); y = q.y * (.158 - .020 * jaw) - .012 * jaw; z = t * (.205 if t > 0 else .165); up = max(0, t) ** 2; return C + V((x * (1 - .25 * up), y + .05 * up, z))
    xform(core, skull); fire(core, lambda p: .30 * float(smoothstep(-.05, .2, p.z - C.z)) + .22 * float(smoothstep(-.06, .12, p.y)), hue, lambda p: float(smoothstep(-.10, .02, p.y)) * .8 + .2 * float(smoothstep(.10, .16, p.z - C.z)))
    import random; rnd = random.Random(7); k = 0
    # (angle round the head, start height, length, thickness, lean back): a swept crown, flared cheeks, a mane behind
    tg = [(0, .125, .34, .075, .35), (.55, .11, .31, .066, .42), (-.55, .12, .33, .066, .40), (1.05, .09, .32, .068, .5), (-1.05, .08, .29, .068, .5), (1.65, .06, .33, .074, .62), (-1.65, .07, .35, .074, .6), (2.3, .07, .36, .078, .7), (-2.3, .05, .33, .078, .7), (3.05, .08, .40, .085, .78),
          (1.25, -.03, .22, .050, .75), (-1.25, -.03, .23, .050, .75), (1.9, -.05, .27, .058, .85), (-1.9, -.04, .25, .058, .85), (2.7, -.03, .30, .066, .95), (-2.7, -.05, .28, .066, .95), (.28, .16, .24, .05, .3), (-.25, .17, .27, .05, .3), (1.0, -.105, .15, .034, .8), (-1.0, -.10, .16, .034, .8)]
    for a, h0, L, r, bk_ in tg:
        out_ = V((math.sin(a), -math.cos(a), 0)); rr = .095 if h0 > .1 else .118; c = C + V((out_.x * rr, out_.y * (rr + .005) + .012, h0 - .03)); back = V((0, 1, 0)); up = V((0, 0, 1)); w = rnd.uniform(-.25, .25)
        P = [c, c + out_ * L * .18 + up * L * .22 + back * L * .05, c + out_ * L * (.24 + .06 * w) + up * L * .55 + back * L * .22 * bk_, c + out_ * L * .12 + up * L * .84 + back * L * .55 * bk_, c + out_ * L * (.20 + .2 * w) + up * L * 1.05 + back * L * .95 * bk_]
        sp = spline(P, 26); tt = np.linspace(0, 1, 26); tw = rnd.uniform(0, 6); o = tube('tongue', sp, list(np.interp(tt, [0, .12, .35, .65, .88, 1], [r * .5, r * .8, r * .80, r * .42, r * .12, .0006])), 14, flat=(1, .62)); k += 1; pa = np.array([tuple(q) for q in sp]); g0 = (k * .381) % 1
        ht = lambda p, pa=pa: float(np.argmin(((pa - np.array(tuple(p))) ** 2).sum(1))) / 25; fire(o, lambda p, ht=ht: .12 + .88 * ht(p), lambda p, ht=ht, g0=g0: hue(p) + (g0 - .5) * .42 - .10 * ht(p), lambda p, ht=ht: .35 + .65 * ht(p))
    # glare: white-hot eyes cut into black, brows crashing down to the nose
    bc = bvh_of(core)
    def cut(name, pts, lift, mat, bone, n=6):
        d = []
        for i in range(len(pts)): a, b = pts[i], pts[(i + 1) % len(pts)]; d += [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n)]
        o = decal(name, bc, d, lift, 8); rigid(o, bone); paint(o, mat); parts.append(o)
    for s in (1, -1):
        f = lambda P: [(s * x, C.z + z) for x, z in (P if s > 0 else P[::-1])]
        cut('sock', f([(.000, -.040), (.030, -.052), (.085, -.030), (.126, .018), (.138, .088), (.098, .058), (.050, .030), (.016, .002), (.0, -.012)]), .016, M['void'], 'head')
        cut('eye', f([(.022, -.026), (.060, -.022), (.096, .006), (.112, .040), (.070, .024), (.036, .002)]), .021, M['glow'], 'eyeL0' if s > 0 else 'eyeR0')
    cut('maw', [(-.066, C.z - .078), (-.044, C.z - .092), (-.030, C.z - .084), (-.015, C.z - .098), (0, C.z - .086), (.015, C.z - .098), (.030, C.z - .084), (.044, C.z - .092), (.066, C.z - .078), (.050, C.z - .116), (.034, C.z - .108), (.020, C.z - .124), (.0, C.z - .112), (-.020, C.z - .124), (-.034, C.z - .108), (-.050, C.z - .116)], .016, M['void'], 'head', 3)
    nk = cyl('neck', .072, .13, (0, .006, 1.455), seg=32, r2=.062); rigid(nk, 'neck'); paint(nk, M['suit']); parts.append(nk)
    hide_under(suit, [vest, pants], .05); parts.append(suit); budget([p for p in parts if p.name.split('.')[0] not in ('core', 'tongue', 'star')], 56000); bake_ao(parts, 40, .3, skip=('glow', 'flame', 'void', 'star', 'spk'))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
