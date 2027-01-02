"""Grokium from the belt down: the grey cloth belt with its knot and torn ends, the black belt below it, hip guards in scales, the left hip's strap and ribbons, a cargo pouch,
full black trousers gathered below the knee, shin wraps with straps and heavy boots."""
from grk_tools import *
from grk_coat import ribbon3, turn_out, stud
from grok import KNOT, HIPK
GATHER = .345
def trousers(x):
    M, b, J = x.M, x.body, x.J; inz = lambda c, n, f: GATHER - .03 < c.z < 1.03 and abs(c.x) < .26
    full = lambda c: .012 + .046 * float(smoothstep(.96, .62, c.z)) * float(smoothstep(GATHER - .02, GATHER + .10, c.z)) + .036 * math.exp(-((c.z - .47) / .085) ** 2)
    p = shell(b, inz, full, 'pants', 2); flat = shell(b, inz, lambda c: 0., 'flat', 2); leg = co(flat)[:, 0]; bpy.data.objects.remove(flat); p.data.attributes.new('leg', 'FLOAT', 'POINT').data.foreach_set('value', leg); side = lambda: (lambda a: (p.data.attributes['leg'].data.foreach_get('value', a), a)[1])(np.empty(len(p.data.vertices)))
    simulate(p, b, frames=34, pin=lambda c: 1. if c.z > .985 or c.z < GATHER + .004 else 0, grow=.05, gravity=1.5, bend=.25, stiff=16); [q.modifiers.remove(q.modifiers['col']) for q in (b,) if 'col' in q.modifiers]; untangle(p, b, -.25); smooth_mod(p, .5, 14); push_out(p, b, .005); trim(p, (0, 0, GATHER - .020), (0, 0, 1)); trim(p, (0, 0, 1.020), (0, 0, -1))
    P = co(p); q = np.clip((P[:, 2] - .085) / .385, 0, 1); c = np.c_[np.sign(side()) * (.170 - .032 * q), .052 - .054 * q]; d = P[:, :2] - c; r = np.linalg.norm(d, axis=1); k = smoothstep(GATHER + .030, GATHER - .004, P[:, 2]); P[:, :2] = c + d * (1 + k * (.066 / np.maximum(r, .01) - 1))[:, None]; set_co(p, P); calm(p, [(x_, y, z) for x_ in (-.02, 0, .02) for y in np.linspace(-.05, .07, 7) for z in (.78, .81, .84)], .04, 12)
    copy_weights(b, p); split_legs(p, side=side()); nw, W = weights_of(p); k = smoothstep(.90, .965, co(p)[:, 2]); W *= (1 - k)[:, None]; W[:, nw.index('hips')] += k; set_weights(p, nw, W); folds(p, J, 'crotch knee thigh', 'ripstop', body=b, k=1.15)
    for s in (1, -1): creases(p, [([(s * (J['knee'][0] + .088 * math.cos(a)), .088 * math.sin(a), GATHER + .030 + .030 * ((i * 7) % 3) + .016 * math.sin(a * 2 + i)) for a in np.linspace(-2.6 + i * .9, -1.2 + i * .9, 7)], .010, .009) for i in range(7)], .010, .008, seed=4 + s)
    push_out(p, b, .004); dye(p, M['pants'], 'pants', .14, 10); p['tris'] = 5600; p['texel'] = 1.0
    for s in (1, -1):                                                          # two long piped seams down the front and side of each leg
        for xs in ([(.060, .97), (.088, .80), (.112, .62), (.128, .47), (.122, .36)], [(.118, .97), (.150, .82), (.172, .64), (.176, .48), (.158, .36)]):
            l = lay(p, [(s * a, z) for a, z in xs]); seam(p, l, .0016, .003); cordon(p, l, M['lea'], .0022, '#3A4046')
        outs = clip(seamline(p, J, 'outseam', s), GATHER + .02, .95); seam(p, outs)
    seam(p, lay(p, [(0, .865), (0, .99)])); wrinkle(p, .0009, .020, stretch=(1, 1, .7)); x.pants = p; parts = [p]
    x.thigh = {s: Round(bvh_of(p), (s * J['hip'][0], J['hip'][1], J['hip'][2]), (s * J['knee'][0], J['knee'][1], J['knee'][2]), s, lo=-.02, hi=.10, reach=.16, soft=(1.5, 1.5)) for s in (1, -1)}
    for s in (1, -1):                                                          # sewn panels down the front of the thigh and over the knee, a shade lighter, double stitched
        T = x.thigh[s]; d_ = lambda q, t: min(q, 1 - q) * .070; fine = lambda t, q: .0012 - .0011 * math.exp(-((min(q * .075, (1 - q) * .075, t * .13, (1 - t) * .13) - .006) / .0012) ** 2)
        for a0, a1, v0, v1, lean in ((52, 104, .235, .345, 8), (58, 112, .365, .455, -4)):
            A = [(a0 + lean * t, v0 + (v1 - v0) * t) for t in np.linspace(0, 1, 5)]; B = [(a1 + lean * t, v0 + (v1 - v0) * t) for t in np.linspace(0, 1, 5)]; o = cloth_strip(T, A, B, M['pants'], '#2D3136', .0036, 9, 8, 'panel', fine, e=.08, sink=-.007); weights_like(p, o, 2); o['texel'] = 1.2; parts.append(o)
    for s in (1, -1):                                                          # thigh strap
        T = x.thigh[s]; ring = lambda vs, seg, fine: np.stack([[T.at(360 * i / seg, v + .010 * math.cos((360 * i / seg - 60) * D2R), h)[0] for i in range(seg)] for v, h in vs]); o = turn_out(grid('strap', ring([(.175, -.004), (.177, .0035), (.207, .0035), (.209, -.004)], 20, 0), True), T); dye(o, M['lea'], 'lea', .1); weights_like(p, o, 1); o['texel'] = 1.1; parts.append(o)
    return parts
def hipsurf(x):
    t = dup(x.pants, 't'); u = x.trunk
    class H(plates.On):
        """Round the hips over trousers and kimono: degrees from the front, height."""
        k = (.14 * D2R, 1.)
        def __init__(s): s.r = Round(bvh_of(t), (0, .0, .84), (0, .0, 1.01), front0=True, z0=.84, lo=0, hi=0, reach=.3, soft=(3, 1.5)); s.a, s.d = s.r.a, s.r.d
        def p(s, a, z): d = s.r.dir(a); R = max(s.r.r(a, min(z, 1.005)) if z < 1.01 else 0, u.r(a, max(z, .99)) + .012); return V((0, 0, z)) + d * R
        def out(s, a, z): return s.r.dir(a)
    h = H(); bpy.data.objects.remove(t); return h
def belts(x):
    M, sk = x.M, x.sk; H = hipsurf(x); x.hips = H; parts = []; fold = lambda t, q: .0022 * abs(math.sin(q * 7.5 + math.sin(t * 16) * 1.2)) ** .6 + .0010 * nzz_(t * 40, q * 3); full = [(a, 0) for a in np.linspace(-180, 180, 13)]
    shade = lambda T, Q: np.array(c_('belt'))[None] * np.clip(.62 + .30 * np.abs(np.sin(Q * 7.5 + np.sin(T * 16) * 1.2)) ** .6 + .16 * np.array([nzz_(a * 50, b * 4) for a, b in zip(T, Q)]), .2, 1.1)[:, None]
    for z, h, l, tilt in ((1.016, .044, .0165, .007), (1.043, .040, .0120, -.006)):                      # the cloth belt, wound twice
        w = lambda a: z + tilt * math.sin((a + 20) * D2R); o = cloth_strip(H, [(a, w(a) - h / 2) for a, _ in full], [(a, w(a) + h / 2) for a, _ in full], M['belt'], shade, l + .004, 30, 4, 'belt', fold, e=.12, sink=-.004); rigid(o, 'hips'); o['texel'] = 1.3; o['nocull'] = 1; parts.append(o)
    # black belt under it with pressed segments
    def seg(t, q): a = t * 26; return -.0016 * math.exp(-((a - round(a)) / .05) ** 2) - .0012 * math.exp(-((abs(q - .5) - .36) / .03) ** 2)
    o = cloth_strip(H, [(a, .962) for a, _ in full], [(a, .998) for a, _ in full], M['lea'], 'lea', .0135, 26, 3, 'underbelt', seg, e=.08, sink=-.003); rigid(o, 'hips'); o['nocull'] = 1; parts.append(o)
    # the knot: one turn of cloth over the other
    c = V(KNOT) + V((0, .004, 0)); on = H.at(0, 1.026, .016)[0]; c.y = on.y - .010
    def kn(n, m, fine):
        P = np.zeros((m, n, 3))
        for j in range(m):
            q = -1 + 2 * j / (m - 1)
            for i in range(n):
                a = 2 * math.pi * i / n; r = (1 - abs(q) ** 2.6) ** .5 if abs(q) < 1 else 0; w = .0022 * math.sin(q * 9 + math.sin(a) * 1.3) * r if fine else 0; u_ = q * .031; P[j, i] = (u_ + .010 * math.sin(a) * r, math.cos(a) * (.021 * r + w), math.sin(a) * (.034 * r + w) + q * .008)
        o = weld(grid('knot', P + np.array(c), True, out=c), 1e-5); return o
    lo, hi = kn(12, 8, False), kn(90, 60, True)
    for o in (lo, hi): dye(o, M['belt'], 'belt'); q = (co(o)[:, 0] - c.x) / .031; f = co(o) - np.array(c); tint(o, np.array(c_('belt'))[None] * np.clip(.70 + .30 * np.sin(q * 9 + 1.3 * np.sin(np.arctan2(f[:, 2], -f[:, 1]))) + .15 * nz(co(o), 50, 1, 2), .18, 1.15)[:, None])
    late(lo, hi); rigid(lo, 'hips'); lo['texel'] = 1.7; lo['nocull'] = 1; parts.append(lo)
    parts += ribbon3(x, 'sashR', .020, .026, 15, seed=0, stitched=True, base='hips', twist=.35) + ribbon3(x, 'sashL', .020, .026, 15, seed=3, stitched=True, base='hips', twist=.35)
    parts += ribbon3(x, 'hipA', .018, .027, 15, seed=5, base='hips', twist=.6) + ribbon3(x, 'hipB', .014, .020, 11, seed=7, base='hips', twist=.5)
    # leather over the coat at the left hip, with a hanging strap and its buckle
    class CO(plates.On):
        k = (.17 * D2R, 1.); a = V((0, 0, 0)); d = V((0, 0, 1))
        def p(s, a, z): return sk.at(a, WA - z, .006) if z < WA else sk.at(a, 0, .006) + V((0, 0, z - WA))
        def out(s, a, z): return V((math.sin(a * D2R), -math.cos(a * D2R), 0))
    from grok import WAIST as WA
    K = CO(); q = [(a, 0) for a in np.linspace(56, 142, 7)]; o = cloth_strip(K, [(a, 1.005 - (a - 56) * .0002) for a, _ in q], [(a, 1.047 - (a - 56) * .0002) for a, _ in q], M['lea'], 'lea', .0060, 10, 3, 'hipbelt', lambda t, r: -.0012 * math.exp(-((abs(r - .5) - .34) / .035) ** 2), e=.06); rigid(o, 'hips'); parts.append(o)
    o = plate(K, [(60, 1.001), (72, 1.001), (72, 1.051), (60, 1.051)], M['lea'], 'hips', '#2A2E32', .006, .0065, .002, soft=.004, edge=.5, rim='#7B858B', name='loop'); parts.append(o)
    p0 = K.at(64, 1.00, .012)[0]; d = V((.004, -.014, -1)).normalized(); F = plates.Flat(p0, (math.cos(64 * D2R), math.sin(64 * D2R), 0), -d)
    if F.n.dot(K.out(64, 1)) < 0: F = plates.Flat(p0, (-math.cos(64 * D2R), -math.sin(64 * D2R), 0), -d)
    parts.append(plate(F, [(-.0115, .02), (.0115, .02), (.0130, -.085), (-.0130, -.085)], M['grey'], 'hips', '#85878A', .0035, .0, .001, edge=.3, rim='#D8DADA', name='hang', back=True)); parts.append(plate(F, [(-.0165, -.066), (.0165, -.066), (.0165, -.098), (-.0165, -.098)], M['steel'], 'hips', '#4E565C', .0065, -.0012, .002, soft=.003, edge=.7, rim='#C9D2D6', name='hangbuckle', back=True)); over_ = over(parts[-1]); mark('fill', [], 1, '#000') if 0 else inlay(over_, [(-.0095, -.073), (.0095, -.073), (.0095, -.091), (-.0095, -.091)], '#15181A', .6, d=.0012)
    # hip guards: leather scales hanging from the black belt
    for s in (1, -1):
        for i, (z1, z0, a0, a1, lf) in enumerate(((.895, .842, 50, 104, .020), (.932, .880, 46, 100, .025), (.968, .916, 42, 96, .030))):
            L = lambda a, z: (s * a, z - .0009 * (a - 42)); ol = [L(a0, z1), L((a0 + a1) / 2, z1), L(a1, z1), L(a1 + 1, z0 + .012), L(a1 - 6, z0), L((a0 + a1) / 2, z0 - .004), L(a0 + 6, z0), L(a0 - 1, z0 + .012)]; o = plate(H, ol, M['lea'], 'hips', '#23262A', .0065, lf, .0028, edge=.55, rim='#8A949A', name='scale', back=True, lstep=.030); o['texel'] = 1.2; rigid(o, 'hips') if i == 2 else set_weights(o, ['hips', 'thigh.' + 'RL'[s > 0]], np.tile([.72 + .14 * i, .28 - .14 * i], (len(o.data.vertices), 1))); parts.append(o); t = over(o); [plates.bolt(t, *L(a, (z0 + z1) / 2 + .006), .0038, M['steel'], host=o) for a in (a0 + 7, a1 - 7)]; groove(t, [L(a0 + 4, z0 + .010), L((a0 + a1) / 2, z0 + .006), L(a1 - 4, z0 + .010)], .0018, .0008)
    return parts
def nzz_(a, b): return noise.fractal(V((a, b, 3.3)), 1., 2., 3)
def pouch(x):
    M, T = x.M, x.thigh[1]; k = T.k[0]; u = 48; parts = []; B = lambda w, v0, v1: [(u - w / k, v0), (u + w / k, v0), (u + w / k, v1), (u - w / k, v1)]; r = Flatten(T, u, .155)
    o = plate(r, [(-.050, -.066), (.050, -.066), (.050, .070), (-.050, .070)], M['lea'], 'thigh.L', '#2A2E33', .032, .004, .006, soft=.008, edge=.4, rim='#6D777D', name='pouch', sink=.016, lstep=.04); o['texel'] = 1.2; parts.append(o); t = over(o)
    f = plate(r, [(-.054, -.072), (.054, -.072), (.054, -.018), (.042, -.006), (-.042, -.006), (-.054, -.018)], M['lea'], 'thigh.L', '#353A40', .006, .0355, .0025, edge=.5, rim='#7B858B', soft=.003, name='flap', back=True, lstep=.04); parts.append(f); groove(t, [(-.040, .010), (.040, .010), (.040, .060), (-.040, .060)], .002, .001, closed=True); parts.append(plate(r, [(-.011, -.070), (.011, -.070), (.011, .030), (-.011, .030)], M['grey'], 'thigh.L', '#3C4146', .0035, .0395, .001, edge=.3, name='pstrap', lstep=.05)); plates.bolt(over(parts[-1]), 0, .012, .0045, M['steel'], host=parts[-1]); return parts
class Flatten(plates.On):
    """A gently curved patch around one place of a limb, in metres."""
    def __init__(s, T, u, v): s.T, s.u, s.v = T, u, v; s.c = T.k[0]
    def p(s, a, b): return s.T.p(s.u + a * .55 / s.c, s.v + b) + (s.T.X * -math.sin(s.u * D2R) + s.T.Y * math.cos(s.u * D2R)) * (a * .45)
    def out(s, a, b): return s.T.out(s.u + a * .55 / s.c, s.v)
def boots(x, s):
    M, J = x.M, x.J; S = 'L' if s > 0 else 'R'; kn, an = V((s * J['knee'][0], J['knee'][1], J['knee'][2])), V((s * J['ankle'][0], J['ankle'][1], J['ankle'][2])); leg = Round(x.bvh, kn, an, s, lo=-.02, hi=.0, reach=.085, rmax=.064, soft=(2.5, 2)); L = leg.L; parts = []; shin, foot, toe = 'shin.' + S, 'foot.' + S, 'toe.' + S; v_ = lambda z: (kn.z - z) / (kn.z - an.z) * L
    # wrapped shin: one tube, bandage edges in the maps
    def tb(n, seg, fine):
        R = np.zeros((n, seg, 3))
        for i, v in enumerate(np.linspace(v_(GATHER + .025), v_(.088), n)):
            for j in range(seg):
                u = 360 * j / seg; g = .010 - .007 * float(smoothstep(v_(.122), v_(.100), v))
                if fine: a = (v + .020 * math.sin(u * D2R + .5) + .026 * (u / 360)) / .026; f = a - math.floor(a); g += .0030 * (1 - f) ** .5 - .0012 * math.exp(-(f / .05) ** 2) + .0007 * nzz_(u * .05, v * 60)
                R[i, j] = leg.at(u, v, g)[0]
        o = turn_out(grid('wrap', R, True), leg); dye(o, M['gi'], '#232529', .18, 30); return o
    o, h = tb(7, 14, False), tb(170, 120, True); late(o, h); rigid(o, shin); o['texel'] = 1.1; parts.append(o)
    # straps: a broad one below the knee with a plate on it, two narrow ones at the ankle
    for z0, z1, off, c in ((.326, .286, .0165, '#26292D'), (.208, .182, .0160, '#2B2F33'), (.160, .132, .0205, '#2B2F33')):
        ring = lambda seg, pr: np.stack([[leg.at(360 * i / seg, v_(z + .006 * math.sin((360 * i / seg) * D2R)), h)[0] for i in range(seg)] for z, h in pr]); d = z1 - z0; pl = [(z0, .004), (z0 + d * .05, off), (z1 - d * .05, off), (z1, .004)]; pf = [(z0, .004), (z0 + d * .02, off - .001), (z0 + d * .06, off), (z0 + d * .14, off), (z0 + d * .16, off - .0012), (z0 + d * .19, off), (z0 + d * .5, off + .0006), (z1 - d * .19, off), (z1 - d * .16, off - .0012), (z1 - d * .14, off), (z1 - d * .06, off), (z1 - d * .02, off - .001), (z1, .004)]
        lo, hi = [turn_out(grid('shinstrap', ring(n, p), True), leg) for n, p in ((16, pl), (96, pf))]; [dye(k, M['lea'], c, .12, 20) for k in (lo, hi)]; late(lo, hi); rigid(lo, shin); lo['texel'] = 1.1; parts.append(lo)
    k = leg.k[0]; parts.append(plate(leg, [(52, v_(.330)), (118, v_(.330)), (118, v_(.284)), (96, v_(.274)), (52, v_(.280))], M['lea'], shin, '#2B2F33', .006, .0165, .0025, soft=.003, edge=.5, rim='#7F8A90', name='kneepad', lstep=.035))
    for z, a in ((.195, 30), (.146, 30)): parts.append(plate(leg, [(a - 13, v_(z + .016)), (a + 13, v_(z + .016)), (a + 13, v_(z - .016)), (a - 13, v_(z - .016))], M['steel'], shin, '#555D63', .004, .0165 if z > .17 else .021, .0015, soft=.003, edge=.6, rim='#B9C4C9', name='clip', lstep=.05))
    return parts
def shoe(x, s):
    """A heavy boot built on its own last: round steel-rimmed toe, three straps, thick lug sole. l = along the foot 0 heel .. 1 toe, w = across, h = up."""
    M, J = x.M, x.J; S = 'L' if s > 0 else 'R'; J_ = lambda k: V((s * J[k][0], J[k][1], J[k][2])); an, ba, to = J_('ankle'), J_('ball'), J_('toe'); d = V((to.x - an.x, to.y - an.y, 0)).normalized(); sd = V((-d.y, d.x, 0)) * s; sd = sd if sd.x * s > 0 else -sd; heel = V((an.x, an.y, 0)) - d * .070; LEN = .305; W = lambda l, w, h: heel + d * (l * LEN) + sd * w + V((0, 0, h)); parts = []; foot, toe = 'foot.' + S, 'toe.' + S
    lb = ((ba - heel).dot(d)) / LEN; wid = PchipInterpolator([0, .05, .18, .36, .52, .68, .82, .93, 1], [.022, .036, .044, .044, .050, .057, .056, .045, .024]); top = PchipInterpolator([0, .06, .2, .34, .46, .58, .70, .82, .92, 1], [.10, .135, .150, .145, .118, .094, .080, .073, .064, .050]); mid = PchipInterpolator([0, .4, .7, 1], [0, .002, .006, .004])
    def wt(o):
        c = (co(o) - np.array(heel)) @ np.array(d) / LEN; k = smoothstep(lb - .07, lb + .07, c); return set_weights(o, [foot, toe], np.stack([1 - k, k], 1))
    def up(l, a, g=0., fine=False):
        c, q = math.cos(a), math.sin(a); hh = float(top(l)) + g; w = float(wid(l)) + g; h0 = .020; c = math.copysign(abs(c) ** .80, c); q = abs(q) ** .85; return W(l, float(mid(l)) + c * w * (1 - .10 * q), h0 + q * (hh - h0))
    def body(n, m, fine):
        ls = np.linspace(.0, 1, n); ls = .5 - .5 * np.cos(ls * math.pi) * (1 - .0) if 0 else ls; P = np.zeros((n, m, 3))
        for i, l in enumerate(ls):
            for j in range(m):
                a = math.pi * j / (m - 1); g = 0.
                if fine: cap = smoothstep(.735, .75, l); g = .0028 * cap - .0016 * math.exp(-((l - .735) / .006) ** 2) + .0005 * nzz_(l * 30, a * 6) + (.0022 * math.sin(l * 60 + a * 2) * math.exp(-((l - .60) / .07) ** 2)) - .0018 * math.exp(-((l - .28 + .08 * abs(math.cos(a))) / .006) ** 2)
                P[i, j] = up(min(max(l, .004), .996), a, g)
        c0 = np.array(W(.004, 0, .022)); P = np.concatenate([[c0 + (P[0] - c0) * f - np.array(d) * b for f, b in ((.02, .0075), (.55, .0065), (.90, .0030))], P])     # the back of the heel, closed
        o = grid('boot', P, False, out=W(.5, 0, .04)); dye(o, M['lea'], 'boot', .14, 24); return o
    lo, hi = body(13, 11, False), body(150, 90, True); c = (co(hi) - np.array(heel)) @ np.array(d) / LEN; col = np.array(c_('boot'))[None] * np.clip(1 + .3 * nz(co(hi), 24, 1, 3), .4, 1.7)[:, None]; e = np.exp(-((c - .752) / .006) ** 2)[:, None]; col = col * (1 - e) + np.array(c_('#59636A')) * e; z = co(hi)[:, 2]; du = smoothstep(.065, .02, z)[:, None] * .5; tint(hi, col * (1 - du) + np.array(c_('#4A4641')) * du); late(lo, hi); wt(lo); lo['texel'] = 1.2; lo['nocull'] = 1; parts.append(lo)
    # shaft: padded collar between the boot and the shin straps
    ring = lambda n, pr: np.stack([[V((an.x, an.y, 0)) + d * (math.cos(2 * math.pi * i / n) * r * 1.16 + o_) + sd * (math.sin(2 * math.pi * i / n) * r) + V((0, 0, z)) for i in range(n)] for z, r, o_ in pr]); pr = [(.095, .050, .004), (.120, .051, .000), (.150, .051, -.002), (.168, .047, -.002)]
    o = grid('shaft', ring(14, pr), True, out=V((an.x, an.y, .13))); pf = [(.095 + .073 * t, float(np.interp(t, [0, .34, .75, 1], [.050, .051, .051, .047])) + .0022 * abs(math.sin(t * 9.4)) ** .5, float(np.interp(t, [0, .34, .75, 1], [.004, 0, -.002, -.002]))) for t in np.linspace(0, 1, 40)]; h = grid('shaft', ring(80, pf), True, out=V((an.x, an.y, .13))); [dye(k, M['lea'], 'boot', .12, 24) for k in (o, h)]; late(o, h); set_weights(o, [foot, 'shin.' + S], np.stack([1 - smoothstep(.10, .165, co(o)[:, 2]), smoothstep(.10, .165, co(o)[:, 2])], 1)); parts.append(o)
    # straps across the instep
    for l0, l1, g in ((.47, .575, .0070), (.335, .43, .0090)):
        def st(n, m, prof):
            P = np.zeros((len(prof), n, 3))
            for j, (q, lf) in enumerate(prof):
                for i in range(n): a = math.pi * i / (n - 1); l = l0 + (l1 - l0) * q; P[j, i] = up(l - .13 * abs(math.cos(a)) ** 1.5, a, lf)
            o = grid('instep', P, False, out=W(.5, 0, .04)); dye(o, M['lea'], '#2E3236', .14, 24); return o
        o = st(9, 4, [(0, .0), (.06, g), (.94, g), (1, .0)]); h = st(70, 14, [(0, 0), (.02, g - .001), (.06, g), (.13, g), (.15, g - .0012), (.18, g), (.5, g + .0005), (.82, g), (.85, g - .0012), (.87, g), (.94, g), (.98, g - .001), (1, 0)]); late(o, h); wt(o); o['texel'] = 1.2; parts.append(o)
        p = up((l0 + l1) / 2 - .05, math.pi * .22 if 1 else 0, g + .002); n_ = (p - W((l0 + l1) / 2 - .05, 0, .05)).normalized(); F = plates.Flat(p, d, n_.cross(d)); F = F if F.n.dot(n_) > 0 else plates.Flat(p, -d, n_.cross(d)); parts.append(rigid(plate(F, [(-.018, -.014), (.018, -.014), (.018, .014), (-.018, .014)], M['steel'], foot, '#555D63', .004, .0, .0015, soft=.003, edge=.6, rim='#B9C4C9', name='clip', lstep=.05), foot))
    # the sole: thick rubber with a raised toe bumper and deep lugs, dust in them
    n = 30; A = np.arange(n) * 2 * math.pi / n
    def so(n, hs):
        A = np.arange(n) * 2 * math.pi / n; P = np.zeros((len(hs), n, 3))
        for j, (z, g, lug) in enumerate(hs):
            for i, a in enumerate(A):
                l = .5 - .5 * math.cos(a); l = .5 + (l - .5) * (1.03 + g * 4); w = float(wid(min(max(.5 - .5 * math.cos(a), .004), .996))) ; sn = math.copysign(1, math.sin(a)) if abs(math.sin(a)) > 1e-6 else 0; wv = .5 + .5 * math.copysign(1, math.sin((l if abs(math.sin(a)) > .5 else a * .16) * 62)) if lug else 0; P[j, i] = W(l, float(mid(min(max(l, 0), 1))) + sn * (w + .005 + g - .004 * wv * lug), z + (.014 * smoothstep(.80, .95, l) if z > .03 else 0) - 0)
        return grid('sole', P, True, out=W(.5, 0, .02))
    lo = so(26, [(-.004, -.006, 0), (.002, .001, 0), (.030, .003, 0), (.040, -.004, 0), (.036, -.016, 0)]); hi = so(260, [(-.004, -.007, 1), (-.002, -.001, 1), (.010, .0015, 1), (.0125, .0015, .6), (.014, .0025, 0), (.022, .0030, 0), (.0235, .0016, 0), (.025, .0030, 0), (.031, .003, 0), (.034, .0015, 0), (.040, -.004, 0), (.036, -.016, 0)])
    for o in (lo, hi): dye(o, M['rub'], 'sole', .25, 40); z = co(o)[:, 2]; t = smoothstep(.030, .005, z)[:, None]; tint(o, (np.array(c_('#1B1C1D')) * (1 - t) + np.array(c_('sole')) * t) * np.clip(1 + .5 * nz(co(o), 40, 2, 3), .4, 1.7)[:, None])
    late(lo, hi); wt(lo); lo['nocull'] = 1; parts.append(lo); bt = grid('tread', np.stack([[W(l, float(mid(l)) + q * (float(wid(l)) - .002), -.004) for q in (-1, -.5, 0, .5, 1)] for l in (.01, .06, .2, .36, .52, .68, .82, .93, .985)])); (normals(bt)[:, 2].mean() > 0) and bt.data.flip_normals(); dye(bt, M['rub'], 'sole', .3, 40); wt(bt); bt['nocull'] = 1; parts.append(bt); return parts
def build(x): return trousers(x) + belts(x) + pouch(x) + boots(x, 1) + boots(x, -1) + shoe(x, 1) + shoe(x, -1)
