"""Gemi: a duelist whose head is a four-pointed crystal. White silk gi, indigo trousers, gold edging, violet gloves, twin scarf tails."""
from core import *
RB = ['#FF2D55', '#FF8A1F', '#FFD92E', '#35D67C', '#22B8E8', '#3F6BFF', '#9A4DFF', '#FF3FA0']
def build(out, prev=None):
    reset(); J = dict(J_FEMALE); body = load_body('female'); F = finger_joints(body, J)
    M = {'main': material('main_gi', hexc('#F1EDF6'), .72), 'dark': material('dark_satin', hexc('#2A1E52'), .5), 'accent': material('accent_satin', hexc('#7A45D6'), .46), 'gold': material('gold_metal', hexc('#E9B23C'), .26, 1), 'hide': material('hide_leather', hexc('#6A35C8'), .4), 'black': material('black_canvas', hexc('#16131C'), .7),
         'cry': material('head_crystal', (1, 1, 1), .07, .12), 'glow': material('glow', hexc('#FFFFFF'), 1, 0, (1, 1, 1)), 'wrap': material('wrap_linen', hexc('#E6E1EA'), .9), 'suit': material('suit_jersey', hexc('#1D1730'), .55)}
    tl = [dict(name=f'scarf{s}', parent='chest', pts=[(x * .06, .06, 1.37), (x * .11, .17, 1.36), (x * .15, .27, 1.26), (x * .18, .34, 1.10), (x * .2, .39, .94)]) for s, x in (('L', 1), ('R', -1))]
    tb = [dict(name=f'tab{n}', parent='hips', pts=[(x, y, .93), (x * 1.06, y * 1.12, .76), (x * 1.1, y * 1.2, .59), (x * 1.12, y * 1.25, .44)]) for n, x, y in (('F', .0, -.125), ('B', .0, .125))]
    C = V((0, -.03, 1.63)); rig = build_rig(J, fingers=F, chains=tl + tb + eye_bones({'eyeL': (.05, -.13, 1.595), 'eyeR': (-.05, -.13, 1.595)})); auto_weights(body, rig, lambda b: not b.startswith(('scarf', 'tab', 'eye'))); parts = []
    pants = shell(body, lambda c, n, f: .25 < c.z < .97 and abs(c.x) < .23, lambda c: .008 + .034 * float(smoothstep(.9, .62, c.z)) * float(smoothstep(.24, .4, c.z)), 'pants', 2); simulate(pants, body, frames=32, pin=lambda c: 1. if c.z > .93 or c.z < .285 else 0, grow=.1, gravity=.6); push_out(pants, body, .004); copy_weights(body, pants); split_legs(pants); paint(pants, M['dark']); parts.append(pants)
    suit = dup(body, 'suit'); delete_faces(suit, lambda c, n, f: .88 < c.z < 1.40 and not (abs(c.x) > .24 and c.z < .975)); displace(suit, lambda p, n: .002); paint(suit, M['suit'])
    gloves = dup(body, 'gl'); delete_faces(gloves, lambda c, n, f: abs(c.x) > .245 and c.z < .99); displace(gloves, lambda p, n: .0045); paint(gloves, M['hide']); parts.append(gloves)
    boots = boot('boots', body, J, .15); copy_weights(body, boots); paint(boots, M['black']); parts.append(boots)
    # jacket: crossed front, short flared sleeves, cinched by the belt
    jk = shell(body, lambda c, n, f: .84 < c.z < 1.40 and (abs(c.x) < .17 or (c.z > 1.14 and abs(c.x) < .29)), lambda c: .010 + .014 * float(smoothstep(.2, .28, abs(c.x))) + .018 * float(smoothstep(.95, .84, c.z)), 'jacket', 2)
    simulate(jk, body, frames=30, pin=lambda c: 1. if c.z > 1.36 or .93 < c.z < .97 else 0, grow=.06, gravity=.6, colliders=[pants]); push_out(jk, body, .006); copy_weights(body, jk)
    def jc(p, n):
        x = abs(p.x); sl = float(smoothstep(1.178, 1.172, p.z)) if x > .2 else 0; dx = p.x - (.12 - (1.34 - p.z) * .42) ; stripe = p.y < .0 and x < .17 and abs(dx) < .0165; hem = p.z < .862
        return hexc('#E9B23C') if stripe and abs(dx) > .0105 or hem else hexc('#7A45D6') if (stripe or (p.y < .02 and dx > .0165 and p.x > .03 and p.z < 1.3 and x < .15 and False)) else (1, 1, 1)
    cinch(jk, body, .945, .062, .007, cy=-.03); subsurf(jk, 1); solidify(jk, .005, 1); paint(jk, M['main']); parts.append(jk); bj = bvh_of(jk)
    for s, k in ((-1, .004), (1, .010)):                                 # crossed silk lapels with a gold edge, right over left
        ln = [(s * (.085 - .135 * t), 1.345 - .375 * t ** 1.05) for t in np.linspace(0, 1, 26)]; vs = []
        for x, z in ln:
            for w, l in ((-.022, 0), (-.019, k), (.011, k), (.0125, k + .0025), (.019, k + .0025), (.022, 0)): q = front(bj, x + w * s, z + w * .35, l); vs.append(q[0])
        o = face_out(from_data('lapel', vs, [(i * 6 + j, i * 6 + j + 1, i * 6 + 7 + j, i * 6 + 6 + j) for i in range(25) for j in range(5)]))
        if normals(o)[:, 1].mean() > 0: o.data.flip_normals()
        weights_like(jk, o); gd = np.array([j in (3, 4) for _ in ln for j in range(6)]); paint(o, M['accent']); at = o.data.color_attributes['Col']
        for i, g in enumerate(gd):
            if g: at.data[i].color = (*(hexc('#E9B23C')[c] / max(.01, hexc('#7A45D6')[c]) for c in range(3)), 1)
        parts.append(o)
    for s in (1, -1):                                                   # sleeve bands and gold cuffs
        a, b = V(J['shoulder']), V(J['elbow']); c = a.lerp(b, .66); c.x *= s; d = (b - a).normalized(); d.x *= s; o = ring_sheet('sl', 40, 5, lambda q, v: V((math.cos(q) * (.056 + .004 * v), math.sin(q) * (.058 + .004 * v), (v - .5) * .03))); solidify(o, .006, 1); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'uarm.' + 'LR'[s < 0]); paint(o, M['accent']); parts.append(o)
        a, b = V(J['elbow']), V(J['wrist']); c = a.lerp(b, .22); c.x *= s; d = (b - a).normalized(); d.x *= s; o = torus('cf', .046, .006, seg=36, ring=10); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); rigid(o, 'farm.' + 'LR'[s < 0]); paint(o, M['gold']); parts.append(o)
        w = wraps('shin', body, J, .46, .97, 7, s, .044, .007); copy_weights(body, w); paint(w, M['wrap'], lambda p, n: [.94 + .1 * fbm(p, 60)] * 3); parts.append(w)
        a, b = V(J['knee']), V(J['ankle']); c = a.lerp(b, .45); c.x *= s; d = (b - a).normalized(); d.x *= s; o = torus('gs', .060, .0075, seg=36, ring=10); o.data.transform(Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); copy_weights(body, o); paint(o, M['gold']); parts.append(o)
    sa = sash('belt', body, .945, .060, .016, t=.006, folds=1, cy=-.03); copy_weights(body, sa); paint(sa, M['black'], lambda p, n: (1.6, 1.5, 1.9)); parts.append(sa); kp = front(bvh_of(sa), .0, .945, .008)[0]; parts += knot(M['gold'], kp, .9, tails=()); parts += knot(M['black'], kp + V((0, .004, -.01)), .8, tails=(.16, .19), w=.017)
    # tabards
    for ch in tb:
        y = ch['pts'][0][1]; s = -1 if y < 0 else 1; P = [V(p) for p in ch['pts']]; sp = spline(P, 40)
        def tf(u, v): c = sp[int(round(v * 39))]; x = (u - .5) * 2; w = .085 + .035 * v; pt = .075 * (1 - abs(x)) * float(smoothstep(.75, 1, v)); return c + V((x * w, s * (.012 * math.cos(x * 7 + v * 2) * v - .03 * x * x), -pt))
        o = sheet('tab', 25, 40, tf); S = Surf(o, 25, 40); solidify(o, .006, 0); bn = [f"{ch['name']}{i}" for i in range(3)]; chain_weights(o, bn, P, 'hips'); paint(o, M['main'] if s < 0 else M['accent']); parts.append(o)
        for lf in (.0045, -.0045):
            for q in (S.band('e', 0, .09, 0, 1, lf, 3, 40), S.band('e', .91, 1, 0, 1, lf, 3, 40), S.band('e', .06, .94, .94, 1, lf, 24, 3)): weights_like(o, q); paint(q, M['gold']); parts.append(q)
            for q in (S.band('c', .36, .64, 0, .9, lf, 5, 40),): weights_like(o, q); paint(q, M['accent'] if s < 0 else M['main']); parts.append(q)
    # scarf: a silk loop and two ribbons
    for k, (z, r0, r) in enumerate(((1.372, .088, .028), (1.345, .108, .026))):
        o = face_out(weld(ring_sheet('loop', 56, 17, lambda a, v: V((math.cos(a) * (r0 + r * math.cos(v * 2 * math.pi)), .0 + math.sin(a) * (r0 + r * math.cos(v * 2 * math.pi)) * .98, z + r * .9 * math.sin(v * 2 * math.pi) - .02 * max(0, -math.sin(a)) + .01 * math.sin(a * 2 + k)))))); displace(o, lambda p, n: .006 * abs(math.sin(p.z * 110 + 3 * math.atan2(p.y, p.x) + k)) + .004 * fbm(p, 15)); copy_weights(body, o, 4, lambda nm, W, P: (['chest', 'neck'], np.c_[np.full(len(P), .6), np.full(len(P), .4)])); paint(o, M['main']); parts.append(o)
    for ch in tl:
        P = [V(p) for p in ch['pts']]; sp = spline(P, 48); o = sheet('tl', 11, 48, lambda u, v: sp[int(round(v * 47))] + V(((u - .5) * 2 * (.03 + .045 * v), .012 * math.sin((u - .5) * 6 + v * 7), .0))); S = Surf(o, 11, 48); solidify(o, .005, 0); bn = [f"{ch['name']}{i}" for i in range(4)]; chain_weights(o, bn, P, 'chest'); paint(o, M['main']); parts.append(o)
        for lf in (.004, -.004):
            for q in (S.band('e', 0, .1, 0, 1, lf, 3, 48), S.band('e', .9, 1, 0, 1, lf, 3, 48), S.band('e', 0, 1, .96, 1, lf, 11, 3)): weights_like(o, q); paint(q, M['gold']); parts.append(q)
            q = S.band('v', .1, .9, .84, .93, lf, 9, 5); weights_like(o, q); paint(q, M['accent']); parts.append(q)
    # crystal star head: faceted front and back, conic spectrum, gold collar mount
    R0, N = .285, 64; rb = [V(hexc(c)) for c in RB]
    def spec(a): t = (a / (2 * math.pi) * 8) % 8; i = int(t); f = t - i; return rb[i].lerp(rb[(i + 1) % 8], f)
    def rad(a): c, s = abs(math.cos(a)), abs(math.sin(a)); return R0 * (1 + .13 * s ** 6) / (c ** .62 + s ** .62) ** (1 / .62)
    vs, fs, cols = [], [], []; lv = [(0, .085), (.22, .083), (.5, .062), (.8, .03), (1., .006)]
    for sg in (-1, 1):
        for k, (r, y) in enumerate(lv):
            for i in range(N): a = 2 * math.pi * i / N; q = rad(a) * r; ridge = 1 + .22 * abs(math.cos(a * 4)) ** 3 * (1 if 0 < r < 1 else 0); vs.append(C + V((q * math.cos(a), sg * y * (ridge if 0 < r < .9 else 1), q * math.sin(a))))
    n1 = len(lv) * N
    for h in (0, 1):
        for k in range(len(lv) - 1):
            for i in range(N): fs.append((h * n1 + k * N + i, h * n1 + k * N + (i + 1) % N, h * n1 + (k + 1) * N + (i + 1) % N, h * n1 + (k + 1) * N + i))
    for i in range(N): fs.append(((len(lv) - 1) * N + i, (len(lv) - 1) * N + (i + 1) % N, n1 + (len(lv) - 1) * N + (i + 1) % N, n1 + (len(lv) - 1) * N + i))
    o = face_out(weld(from_data('star', vs, fs, False), .0006)); o.data.shade_flat(); rigid(o, 'head')
    def sc(p, n): d = p - C; a = math.atan2(d.z, d.x); r = math.hypot(d.x, d.z) / max(.01, rad(a)); return tuple(spec(a + .5).lerp(V((1, 1, 1)), .10 + .5 * max(0, 1 - r * 2.6) ** 2 + .35 * float(smoothstep(.86, 1, r))) * 1.0)
    paint(o, M['cry'], sc); parts.append(o)
    ed = tube('edge', [C + V((rad(a) * math.cos(a), 0, rad(a) * math.sin(a))) * 1.0 for a in np.linspace(0, 2 * math.pi, 129)], .0052, 6, False); rigid(ed, 'head'); paint(ed, M['glow'], color=(.55, .55, .62)); parts.append(ed)
    nk = cyl('neck', .054, .11, (0, -.005, 1.41), seg=32, r2=.036); rigid(nk, 'neck'); paint(nk, M['suit']); parts.append(nk); nk = torus('nr', .040, .008, (0, -.012, 1.462), seg=36); rigid(nk, 'neck'); paint(nk, M['gold']); parts.append(nk)
    for s in (1, -1):
        e = sphere('eye', 1, seg=24, rings=12); xform(e, lambda q: V((s * (.052 + q.x * .034), -.132 + .030 * (q.x * .5 + .5) + q.y * .005, 1.592 + q.z * .0150 * (1 + .55 * q.x) + .017 * q.x))); rigid(e, 'eyeL0' if s > 0 else 'eyeR0'); paint(e, M['glow']); parts.append(e)
    hide_under(suit, [jk, pants], .05); parts.append(suit); budget(parts, 62000); bake_ao(parts, 40, .3, skip=('glow',))
    if prev: preview(prev, ((28, 1.0, 4.2, None), (-35, 1.3, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=16)
    return finish(parts, rig, out)
