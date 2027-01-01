"""Gemi: a mountain of muscle with a bonfire for a head. Bare bronze torso with fire running under the skin, the four-point star burning on his chest,
white karate trousers, bare feet, and a belt that carries every colour."""
from core import *
RB = ['#FF2D55', '#FF8A1F', '#FFD92E', '#35D67C', '#22B8E8', '#3F6BFF', '#9A4DFF', '#FF3FA0']
def build(out, prev=None):
    reset(); J = dict(J_MALE); body = load_body('male')
    # heavyweight frame: boulder shoulders, wide lats over a hard waist, thick arms and thighs
    def mass(p, n):
        z, x = p.z, abs(p.x); ss = lambda a, b, q: float(smoothstep(a, b, q)); arm = ss(.2, .27, x) * ss(.86, .95, z); ch = ss(1.06, 1.24, z) * ss(1.45, 1.36, z) * (1 - arm); leg = ss(.14, .32, z) * ss(.98, .84, z); g = lambda c, r: math.exp(-((V((x, p.y, z)) - V(c)).length / r) ** 2)
        trap = math.exp(-((z - 1.40) / .05) ** 2) * ss(.03, .07, x) * ss(.2, .12, x); pec = g((.085, -.10, 1.275), .070) * ss(.0, -.6, n.y); bi = g((.235, -.02, 1.21), .060); tri = g((.245, .05, 1.20), .060); fa = g((.318, .0, 1.02), .060); nk = ss(1.40, 1.44, z) * ss(1.52, 1.47, z)
        return .026 * ch + .018 * arm + .017 * leg + .020 * g((.205, .01, 1.30), .075) + .020 * trap + .017 * pec + .012 * bi + .012 * tri + .010 * fa + .016 * nk + .003
    def wide(z, x): return .040 * float(smoothstep(.02, .17, x)) * max(float(smoothstep(1.06, 1.28, z)), float(smoothstep(.215, .26, x)) * float(smoothstep(.70, .76, z)))
    def grow(o): displace(o, mass); smooth_mod(o, .3, 2); xform(o, lambda p: V((p.x + math.copysign(wide(p.z, abs(p.x)), p.x), p.y, p.z)))
    grow(body)
    for k in ('shoulder', 'elbow', 'wrist', 'hand'): J[k] = (J[k][0] + .040, *J[k][1:])
    F = finger_joints(body, J); C = V((0, -.022, 1.665))
    M = {'skin': material('main_skin', hexc('#C8774A'), .46), 'gi': material('gi_gi', hexc('#F3EFF8'), .84), 'belt': material('star_satin', (1, 1, 1), .5), 'gold': material('gold_metal', hexc('#F0B838'), .22, 1), 'black': material('face_void', (.01, .01, .02), 1), 'void': material('face_void', (.01, .01, .02), 1),
         'fire': material('head_flame', (1, 1, 1), 1), 'star': material('star_crystal', (1, 1, 1), .1, .1), 'glow': material('glow', hexc('#FFFFFF'), 1, 0, (1, 1, 1)), 'wrap': material('wrap_linen', hexc('#E6E1EA'), .9)}
    tb = [dict(name=f'tab{n}', parent='hips', pts=[(x * .015, -.205, .945), (x * .060, -.235, .85), (x * .085, -.240, .72), (x * .095, -.235, .59), (x * .10, -.23, .47)]) for n, x in (('L', 1), ('R', -1))]
    rig = build_rig(J, fingers=F, chains=tb + eye_bones({'eyeL': (.055, -.19, 1.675), 'eyeR': (-.055, -.19, 1.675)})); auto_weights(body, rig, lambda b: not b.startswith(('tab', 'eye'))); parts = []
    rb = [V(hexc(c)) for c in RB]
    def spec(a): t = (a / (2 * math.pi) * 8) % 8; i = int(t); f = t - i; return rb[i].lerp(rb[(i + 1) % 8], f)
    # ---- the body: the finer sculpt, with every muscle cut a little deeper
    skin = load_body('male', 1); skin.name = 'skin'; grow(skin); soft = dup(skin, 'soft'); smooth_mod(soft, .5, 26); A, B_ = co(skin), co(soft); k = np.array([1.05 * float(smoothstep(.20, .30, z)) * (0 if abs(x) > .36 and z < .90 else 1) for x, y, z in A])[:, None]; set_co(skin, A + (A - B_) * k); bpy.data.objects.remove(soft); smooth_mod(skin, .4, 2)
    delete_faces(skin, lambda c, n, f: (c.z < 1.50 and c.z > .93) or c.z < .20 or (abs(c.x) > .30 and c.z > .6)); copy_weights(body, skin, 1); bs = bvh_of(skin); cav = A - B_
    LO, HI, CH = V(hexc('#74301F')), V(hexc('#F0AC74')), V(hexc('#35130F')); BASE = V(hexc('#C8774A')); rel = lambda c: tuple(c[i] / max(.004, BASE[i]) for i in range(3))
    def sk(p, n):
        x = abs(p.x); c = BASE.lerp(HI, .55 * float(smoothstep(-.1, .8, n.z)) + .25 * float(smoothstep(.1, .9, -n.y))); c = c.lerp(LO, .5 * float(smoothstep(.1, .9, n.y))); d = float(smoothstep(1.06, .90, p.z)) * float(smoothstep(.29, .32, x)); c = c.lerp(CH, .80 * d); c = c.lerp(CH, .75 * float(smoothstep(.20, .06, p.z)))
        nk = float(smoothstep(1.40, 1.47, p.z)) * float(smoothstep(.16, .10, x)); c = c.lerp(V(hexc('#FF7A2E')), .6 * nk); return rel(c * (1 + .10 * fbm(p, 9)))
    paint(skin, M['skin'], sk); parts.append(skin)
    # fire under the skin: cracks that climb the forearms and branch away from the star
    rnd = random.Random(5)
    def crack(p, d, L, r, hue, bone=None, kids=1):
        pts = []; q = V(p); d = V(d).normalized(); n = max(5, int(L / .012))
        for i in range(n):
            h = bs.find_nearest(q); pts.append(h[0] + h[1] * .0006); d = (d + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * .42); d = (d - h[1] * d.dot(h[1])).normalized(); q = h[0] + d * .012
            if kids and i == n // 2: crack(pts[-1], d + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))), L * .5, r * .75, hue + .5, bone, 0)
        o = tube('crack', pts, list(np.interp(np.linspace(0, 1, n), [0, .15, .7, 1], [r * .4, r, r * .7, r * .1])), 6); copy_weights(body, o, 0); paint(o, M['glow'], lambda p, n: tuple(spec(hue + 6 * (p.z - 1))  * .62)); parts.append(o)
    for s in (1, -1):
        e, w = V(J['elbow']), V(J['wrist']); e.x *= s; w.x *= s
        for i in range(5): a = i * 1.256 + .4; crack(w + V((math.cos(a) * .05, math.sin(a) * .05, .02)), (e - w), .17 + .03 * (i % 2), .0026, i * 1.1 + (s < 0) * 2)
        for i, (x, z, dx, dz) in enumerate(((.085, 1.33, 1, .55), (.10, 1.26, 1, -.1), (.07, 1.18, .8, -1))): crack((s * x, -.25, z), (s * dx, 0, dz), .13, .0024, i * 1.4 + (s < 0) * 3)
    # ---- the star, set flat into the chest
    R0, N, SC = .118, 64, V((0, 0, 1.262)); vs, fs = [], []; rings = 14
    def rad(a): c, s = abs(math.cos(a)), abs(math.sin(a)); return R0 * (1 + .22 * s ** 6) / (c ** .60 + s ** .60) ** (1 / .60)
    yb = min(front(bs, x, SC.z + z)[0].y for x in (-.05, 0, .05) for z in (-.04, 0, .04))
    for k in range(rings + 1):
        r = k / rings
        for i in range(N): a = 2 * math.pi * i / N; x, z = rad(a) * r * math.cos(a), SC.z + rad(a) * r * math.sin(a); q = front(bs, x, z)[0]; w = float(smoothstep(.95, .3, r)); vs.append(V((x, q.y * (1 - w) + min(q.y, yb) * w - .004 - .012 * (1 - r) * (.55 + .45 * abs(math.cos(a * 2)) ** 4), z)))
    for k in range(rings):
        for i in range(N): fs.append((k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i))
    o = face_out(weld(from_data('star', vs, fs, False), .0002))
    if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
    o.data.shade_flat(); copy_weights(body, o, 0, lambda nm, W, P: (['chest'], np.ones((len(P), 1))))
    def sc(p, n): x, z = p.x, p.z - SC.z; a = math.atan2(z, x); r = math.hypot(x, z) / max(.01, rad(a)); return tuple(spec(a + .5).lerp(V((1, 1, 1)), .04 + .75 * max(0, 1 - r * 2.2) ** 1.5))
    paint(o, M['star'], sc); parts.append(o); m = rings * N; o = tube('srim', [vs[m + i % N] + V((0, -.001, 0)) for i in range(N + 1)], .0036, 8, False); rigid(o, 'chest'); paint(o, M['gold']); parts.append(o)
    # ---- white karate trousers, flames licking up from the hems
    pants = shell(body, lambda c, n, f: .20 < c.z < .985 and abs(c.x) < .28, lambda c: .012 + .034 * float(smoothstep(.95, .6, c.z)) + .012 * float(smoothstep(.5, .22, c.z)), 'pants', 2); sd = co(pants)[:, 0].copy(); simulate(pants, body, frames=34, pin=lambda c: 1. if c.z > .945 else 0, grow=.11, gravity=.7); push_out(pants, body, .005); copy_weights(body, pants); split_legs(pants, side=sd); subsurf(pants, 1); solidify(pants, .006, 1)
    def flick(p): a = math.atan2(p.y, abs(p.x) - .155); return .255 + .070 * abs(math.sin(a * 3.5 + .6)) ** 2.2 + .035 * abs(math.sin(a * 8 + 1)) + .02 * fbm(p, 9)
    def gic(p, n):
        h = flick(p) - p.z; c = V((1, 1, 1)) * (1 + .06 * fbm(p, 9)); k = float(smoothstep(-.003, .004, h)); return tuple(c.lerp(spec(.30 + (p.z - .20) * -14 + math.atan2(p.y, p.x) * .6) * .95, k))
    paint(pants, M['gi'], gic); parts.append(pants)
    # ---- the belt: two turns, a square knot and long ends, every colour in order round the waist
    def bc(p, n, off=0): a = math.atan2(p.y + .02, p.x) + off; t = (a / (2 * math.pi) * 16 + (p.z - .95) * 9) % 8; i = int(t); f = t - i; return tuple(rb[i] * (1.0 if f > .07 else .25))
    for z, of in ((.985, .020), (.940, .023)):
        sa = sash('belt', body, z, .046, of, t=.004, folds=1, cy=-.02, seg=240); copy_weights(body, sa); paint(sa, M['belt'], lambda p, n, of=of: bc(p, n, of * 60)); parts.append(sa)
        for e in (-.021, .021): vv = co(sa); q = [V(c) for c in vv[(0 if e < 0 else len(vv) - 240):(240 if e < 0 else None)]]; o = tube('pipe', [c + V((c.x, c.y + .02, 0)).normalized() * .003 for c in q[::3]] + [q[0] + V((q[0].x, q[0].y + .02, 0)).normalized() * .003], .0036, 8, False); copy_weights(body, o); paint(o, M['gold']); parts.append(o)
    kp = front(bvh_of(parts[-1]), 0, .962, 0)[0]; ky = min(c[1] for c in co(sa)) - .012
    for s in (1, -1): o = tube('knot', spline([V((s * .050, ky + .012, .985)), V((s * .020, ky - .016, .978)), V((-s * .014, ky - .020, .948)), V((-s * .040, ky + .004, .932))], 24), .021, 14, flat=(1, .62)); rigid(o, 'hips'); paint(o, M['belt'], lambda p, n, s=s: tuple(rb[int((p.x * s * 30 + 2 + (s < 0) * 3) % 8)])); parts.append(o)
    for ch in tb:
        P = [V(p) + V((0, ky - .205 * -1 - .006, 0)) for p in ch['pts']]; sp = spline(P, 120); sg = 1 if ch['name'] == 'tabL' else -1
        def tf(u, v): i = int(round(v * 119)); x = (u - .5) * 2; return sp[i] + V((x * .030, -.006 * math.cos(x * 2 + v * 5), -.018 * (1 - abs(x)) * (v > .97)))
        o = sheet('end', 7, 120, tf); S = Surf(o, 7, 120); solidify(o, .007, 0); bn = [f"{ch['name']}{i}" for i in range(4)]; chain_weights(o, bn, P, 'hips'); paint(o, M['belt'], lambda p, n, sg=sg: (lambda t: tuple(rb[int(t) % 8] * (1. if t % 1 > .08 else .25)))((1 - p.z) * 15 + (0 if sg > 0 else 4))); parts.append(o)
        for lf in (.0052, -.0052):
            for q in (S.band('e', 0, .10, 0, 1, lf, 3, 60), S.band('e', .90, 1, 0, 1, lf, 3, 60)): weights_like(o, q); paint(q, M['gold']); parts.append(q)
    # ---- gold: one band on each arm, a cuff at each wrist and ankle
    for s in (1, -1):
        L = 'LR'[s < 0]
        for a, b, t, r, h, bone in (('shoulder', 'elbow', .60, .0, .030, 'uarm.'), ('elbow', 'wrist', .90, .0, .034, 'farm.'), ('knee', 'ankle', .86, .0, .030, 'shin.')):
            A0, B0 = V(J[a]), V(J[b]); A0.x *= s; B0.x *= s; d = (B0 - A0).normalized(); c = A0.lerp(B0, t); rr = []; sd = d.cross(V((0, 1, 0))).normalized(); up = sd.cross(d)
            for i in range(40): w = 2 * math.pi * i / 40; dr = sd * math.cos(w) + up * math.sin(w); ht = bs.ray_cast(c, dr, .12); rr.append((ht[0] - c).length if ht[0] else .05)
            mx = [max(rr[i - 1], rr[i], rr[(i + 1) % 40]) + .004 for i in range(40)]; mx = [(mx[i - 2] + mx[i - 1] + mx[i] + mx[(i + 1) % 40] + mx[(i + 2) % 40]) / 5 + .002 for i in range(40)]
            o = ring_sheet('band', 40, 7, lambda w, v: (lambda i: c + d * ((v - .5) * h) + (sd * math.cos(w) + up * math.sin(w)) * (mx[i] + .005 * math.sin(v * math.pi)))(int(round(w / (2 * math.pi) * 40)) % 40)); face_out(o); solidify(o, .005, 1); rigid(o, bone + L); paint(o, M['gold']); parts.append(o)
    # ---- the blaze. Vertex colour carries data for the flame shader: r = how far towards a tip, g = place on the rainbow, b = how freely it moves
    def fire(o, h, g, b): rigid(o, 'head'); paint(o, M['fire'], lambda p, n: (max(0, min(1, h(p))), max(0, min(1, (g(p) + 1) / 2)), max(0, min(1, b(p))))); parts.append(o)
    core = sphere('core', 1, seg=56, rings=44)
    def skull(q):
        t = q.z; jaw = float(smoothstep(.1, -.9, t)); x = q.x * (.150 - .044 * jaw); y = q.y * (.158 - .020 * jaw) - .012 * jaw; z = t * (.200 if t > 0 else .172); up = max(0, t) ** 2; return C + V((x * (1 - .25 * up), y + .05 * up, z))
    xform(core, skull); fire(core, lambda p: .26 * float(smoothstep(-.02, .2, p.z - C.z)) + .22 * float(smoothstep(-.04, .12, p.y)), lambda p: .03 + .19 * float(smoothstep(-.17, .10, p.z - C.z)) - .10 * float(smoothstep(.0, .14, p.y)), lambda p: float(smoothstep(-.10, .02, p.y)) * .8 + .2 * float(smoothstep(.10, .16, p.z - C.z)))
    def tongue(P, r, g0, h0=.10, flat=(1, .58), prof=(.55, 1., .96, .55, .18, .0), n=30, dg=.10, seg=14):
        sp = spline(P, n); tt = np.linspace(0, 1, n); o = tube('tongue', sp, [max(.0006, q * r) for q in np.interp(tt, [0, .12, .32, .62, .86, 1], prof)], seg, flat=flat); pa = np.array([tuple(q) for q in sp])
        ht = lambda p: float(np.argmin(((pa - np.array(tuple(p))) ** 2).sum(1))) / (n - 1); fire(o, lambda p: h0 + (1 - h0) * ht(p), lambda p: g0 - dg * ht(p), lambda p: .30 + .70 * ht(p)); return sp
    U = V((0, 0, 1)); Bk = V((0, 1, 0)); rnd = random.Random(7)
    # kind 1, the crown: nine big S-shaped blades, each burning its own colour, in rainbow order round the head (wraps through -1..1)
    CR = [(0, .22, .046), (.62, .33, .050), (-.62, .28, .048), (1.25, .30, .050), (-1.25, .37, .052), (1.95, .40, .056), (-1.95, .33, .054), (2.70, .36, .058), (-2.70, .45, .060)]
    for i, (a, L, r) in enumerate(CR):
        o_ = V((math.sin(a), -math.cos(a), 0)); c = C + V((o_.x * .105, o_.y * .105 + .016, .095 - .02 * abs(a) / 3)); hu = .02 - .125 * (i if a >= 0 else i) ; sw = .35 if a >= 0 else -.35; sd = V((math.cos(a), math.sin(a), 0)); lean = .25 + .25 * abs(a) / 3
        P = [c - o_ * .05 - U * .02, c + o_ * L * .24 + U * L * .20, c + o_ * L * .36 + U * L * .50 + sd * L * .16 * sw + Bk * L * .16 * lean, c + o_ * L * .20 + U * L * .82 - sd * L * .10 * sw + Bk * L * .5 * lean, c + o_ * L * .46 + U * L * 1.12 + sd * L * .34 * sw + Bk * L * .95 * lean]
        sp = tongue(P, r, hu)
        for q0, k, ss in ((9, .36, 1), (15, .28, -1)):                   # kind 2, licks that fork off every blade
            b0 = sp[q0]; dr = (sp[q0 + 2] - sp[q0]).normalized(); w = sd * ss; tongue([b0, b0 + w * L * k * .30 + dr * L * k * .25, b0 + w * L * k * .42 + dr * L * k * .68, b0 + w * L * k * .34 + dr * L * k * 1.15], r * .48, hu - .05, .35, n=18, seg=10)
    # kind 3, the white-gold heart: a tight spear of hot fire up through the middle
    for a, L in ((0, .44), (2.1, .34), (-2.1, .36)): o_ = V((math.sin(a) * .035, -math.cos(a) * .035 + .02, .13)); tongue([C + o_, C + o_ * 1.3 + U * L * .35, C + o_ * .9 + U * L * .7 + Bk * .03, C + o_ * 1.2 + U * L + Bk * .09], .046, .27, .02, flat=(1, .9), dg=.16)
    # kind 4, scrolls: a mane of flames behind the ears whose tips curl back on themselves
    for s in (1, -1):
        for (x, y, z), R, hu, L in (((.118, .035, .020), .030, .62, .15), ((.110, .075, -.050), .034, .48, .17), ((.075, .115, -.100), .030, .80, .16)):
            c = C + V((s * x, y, z)); ou = V((s * .50, .85, .10)).normalized(); P = [c - ou * .05, c + ou * L * .35 - U * .010, c + ou * L * .8 + U * .004]
            for t in np.linspace(.12, 1, 7): an = -math.pi / 2 + t * 4.1; q = R * (1 - .55 * t); P.append(c + ou * (L * .9 + q * math.cos(an)) + U * (R + q * math.sin(an)))
            tongue(P, .030, hu if s > 0 else hu - .5, .10, flat=(1, .6), prof=(.9, 1., .74, .42, .17, .02), n=34, dg=.14, seg=12)
    # kind 5, pilot light: a short blue beard, the hottest and steadiest part
    for x, L in ((0, .105), (.030, .085), (-.030, .085), (.058, .062), (-.058, .062)): c = C + V((x, -.078 + .4 * abs(x), -.150 + .40 * abs(x))); tongue([c + U * .03, c + V((x * .2, -.012, -L * .30)), c + V((x * .3, -.016, -L * .68)), c + V((x * .1, .004, -L))], .019, .52, .05, n=16, dg=.10, seg=10)
    # kind 6, loose sparks: teardrops that have broken away above the crown
    for i in range(11): a = i * 2.4; r = .05 + .11 * ((i * .37) % 1); c = C + V((math.sin(a) * r, .10 + math.cos(a) * r, .47 + .18 * ((i * .618) % 1))); q = .012 + .010 * ((i * .43) % 1); tongue([c, c + U * q * 1.4 + V((.004, .004, 0)), c + U * q * 3.2 + Bk * .006, c + U * q * 5.5 + Bk * .018], q, .1 - .13 * i, .45, flat=(1, 1), prof=(.25, .9, 1, .5, .18, 0), n=14, seg=10)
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
    budget([p for p in parts if p.name.split('.')[0] not in ('core', 'tongue', 'star', 'crack')], 58000); bake_ao(parts, 40, .3, skip=('glow', 'flame', 'void', 'star', 'spk'))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, rig, out)
