"""Jipity below the waist: emerald hip wrap, two crossed belts, the long apron, and the torn emerald skirt with its black leather strips, all on spring chains.
Cloth is drawn in (q, s): q = degrees round the hips (0 front, 90 her left, 180 back, 270 her right), s = metres down from the waist. Every layer uses the same form, so layers never cross."""
from gpt import *
from mathutils.geometry import delaunay_2d_cdt
Z0 = .955; SEG = .165; NB = 4; CY = -.012
CH = (('skirtH', 74), ('skirtG', 112), ('skirtF', 142), ('skirtE', 168), ('skirtD', 192), ('skirtC', 218), ('skirtB', 250), ('skirtA', 286))     # chain, degrees
CUTS = (128, 180, 233)                                                          # the cloth is torn into four panels there; each panel swings on its own two chains
class Drape:
    """The form the skirt hangs in: the hips, then a cone with soft folds."""
    def __init__(s, body):
        P = co(body); P = P[np.abs(P[:, 0]) < .24]; s.z = np.linspace(.80, 1.06, 27); R = []
        for z in s.z: Q = P[(np.abs(P[:, 2] - z) < .012) & (np.abs(P[:, 0]) < (.165 if z > .93 else .195))]; a = np.degrees(np.arctan2(Q[:, 0], -(Q[:, 1] - CY))) % 360; r = np.hypot(Q[:, 0], Q[:, 1] - CY); g = np.array([max([.0] + list(r[np.abs((a - k + 180) % 360 - 180) < 6])) for k in range(0, 360, 5)]); R.append(taut_row(np.where(g > 0, g, .12)))
        R = gaussian_filter(np.array(R), (1.5, 1.5), mode=('nearest', 'wrap')); R = np.maximum.accumulate(R[::-1], 0)[::-1]; s.R = np.hstack([R, R[:, :1]])
    def r(s, q, d):
        z = Z0 - d; f = (q % 360) / 5; i = int(f); f -= i; a = [float(np.interp(z, s.z, s.R[:, k])) for k in (i, i + 1)]; r = a[0] * (1 - f) + a[1] * f; e = max(0., d); t = q * D2R; side = abs(math.sin(t)); w = float(smoothstep(.03, .50, e))
        return r + .010 + .006 * float(smoothstep(.02, .10, e)) + e * (.10 + .09 * side) + w * (.032 * math.sin(t * 9 + 2.2 * math.sin(t * 2.)) + .011 * math.sin(t * 21 + 1.)) + .05 * w * w * math.sin(t * 3 + .6)
    def p(s, q, d, lift=0.): r = s.r(q, d) + lift; t = q * D2R; return V((math.sin(t) * r, CY - math.cos(t) * r, Z0 - d * .985))
def chains(x):
    f = x.drape = Drape(x.body); out = [dict(name=n, parent='hips', pts=[f.p(q, .010 + SEG * i) for i in range(NB + 1)]) for n, q in CH]
    out.append(dict(name='apronA', parent='hips', pts=[V(apron(0, .012 + .100 * i, x)) for i in range(5)])); out.append(dict(name='sashA', parent='hips', pts=[f.p(STRIP(d), d, .016) for d in (.03, .17, .31, .45, .59)])); return out
STRIP = lambda d: 302 - 38 * float(smoothstep(0, .45, d))
def apron(u, d, x, lift=0.):
    f = x.drape; b = f.r(0, min(d, .07)) if d < .07 else f.r(0, .07); y = CY - b - .004 - d * .10; k = float(smoothstep(0, .30, d)); return (u, y + (u / .09) ** 2 * (.018 * (1 - k) + .004) - lift + k * .006 * math.sin(u * 62 + .6), Z0 - .015 - d)
def ragged(top, hem, seed, amp=.010, step=7.):
    """Closes an outline with a torn lower edge through the hem points."""
    g = np.random.default_rng(seed); H = [hem[0]]
    for a, b in zip(hem, hem[1:]):
        n = max(1, int(abs(b[0] - a[0]) / step))
        for i in range(1, n + 1): t = i / n; H.append((a[0] + (b[0] - a[0]) * t + (g.uniform(-1, 1) * .5 if i < n else 0), a[1] + (b[1] - a[1]) * t + (g.uniform(-1, 1) * amp if i < n else 0)))
    return list(top) + H
def cloth(name, outline, holes, fn, mat, colour, wts, kq=.0042, step=(.040, .010), both=1, inner=None, gap=.0012):
    """A flat cut pattern triangulated and laid on fn(q, s, lift): outer and inner face, game mesh and full twin from the same outline. wts(q, s) -> {bone: weight}"""
    K = np.array((kq, 1.)); O = np.array(outline) * K; HS = [np.array(h) * K for h in holes]
    def tri(st):
        lo, hi = O.min(0), O.max(0); G = np.array([(lo[0] + st * (i + .5 * (j % 2)), lo[1] + st * .87 * j) for j in range(int((hi[1] - lo[1]) / st / .87) + 2) for i in range(int((hi[0] - lo[0]) / st) + 2)]); rim = []; E = []; n = 0
        for Q in [O] + HS:
            c = plates._cutline(Q, max(st, .016)); m = len(c); rim.append(c); E += [(n + i, n + (i + 1) % m) for i in range(m)]; n += m
        rim = np.concatenate(rim); ok = plates._inside(G, O)
        for h in HS: ok &= ~plates._inside(G, h)
        G = G[ok]; G = G[cKDTree(rim).query(G)[0] > st * .45] if len(G) else G; A = np.concatenate([rim, G]); v, _, f, *_ = delaunay_2d_cdt([V((a, b)) for a, b in A], E, [], 0, 1e-6); v = np.array([tuple(q) for q in v]); f = np.array([tuple(q) for q in f]); c = v[f].mean(1); k = plates._inside(c, O)
        for h in HS: k &= ~plates._inside(c, h)
        return v / K, f[k]
    def make(st, nm):
        uv, F = tri(st); n = len(uv); P = [fn(a, b, gap / 2) for a, b in uv]; f = F.tolist(); a, b, c = (V(P[i]) for i in f[len(f) // 2]); q = uv[f[len(f) // 2]].mean(0); out = (V(fn(*q, .01)) - V(fn(*q, 0))).dot((b - a).cross(c - a)) > 0; f = f if out else [t[::-1] for t in f]
        if both: P += [fn(a, b, -gap / 2) for a, b in uv]; f += [[i + n for i in t[::-1]] for t in f]
        o = from_data(nm, P, f); cl = np.array([rgb(colour(a, b)) for a, b in uv]); ci = np.array([rgb((inner or colour)(a, b)) for a, b in uv]); cl = np.concatenate([cl, ci]) if both else cl; paint(o, mat); q = np.ones((len(P), 4), np.float32); q[:, :3] = cl; o.data.color_attributes['Col'].data.foreach_set('color', q.ravel()); return o, uv
    lo, uv = make(step[0], name); hi, uh = make(step[1], name + 'h'); pair(lo, hi)
    for o, q in ((lo, uv), (hi, uh)): W = [wts(a, b) for a, b in q]; W = W + W if both else W; nm = sorted({k for w in W for k in w}); set_weights(o, nm, np.array([[w.get(k, 0) for k in nm] for w in W]))
    lo['tris'] = len(lo.data.polygons); lo['nocull'] = 1; return lo
def along(name, d, seg, n=NB):
    """Weights down one chain: each bone rules the middle of its own segment."""
    t = d / seg - .5; i = int(math.floor(t)); f = t - i; f = float(smoothstep(.1, .9, f)); w = {}
    for j, k in ((i, 1 - f), (i + 1, f)): b = 'hips' if j < 0 else f'{name}{min(j, n - 1)}'; w[b] = w.get(b, 0) + k
    return w
def skirt_wts(q, d):
    w = {}; own = float(smoothstep(.20, .34, d)); k = sum(q > c for c in CUTS) * 2
    for Cs, sh in ((CH, 1 - own), (CH[k:k + 2], own)):
        Q = [c[1] for c in Cs]; i = int(np.clip(np.searchsorted(Q, q) - 1, 0, len(Q) - 2)); f = float(np.clip((q - Q[i]) / (Q[i + 1] - Q[i]), 0, 1))
        for j, m in ((i, 1 - f), (i + 1, f)):
            for b, v in along(Cs[j][0], d - .010, SEG).items(): w[b] = w.get(b, 0) + v * m * sh
    return {b: v for b, v in w.items() if v > 1e-4}
# ---------------------------------------------------------------- painting
def _grid(a, pitch, w, px): d = np.abs((a / pitch) % 1 - .5) * pitch; return np.clip((w / 2 + px * .6 - d) / (px * 1.2), 0, 1) * np.minimum(1, w / np.maximum(px, 1e-5))
def weave(p, c, r, px):
    """The faint woven circuit in the emerald cloth: threads down and across that start and stop, lighter towards the torn hem."""
    q = np.degrees(np.arctan2(p[:, 0], -(p[:, 1] - CY))) % 360; d = Z0 - p[:, 2]; m = q * .0052; cell = np.stack([np.floor(m / .010), np.floor(d / .05), m * 0], 1); cel2 = np.stack([np.floor(m / .03), np.floor(d / .007), m * 0 + 7], 1)
    a = _grid(m, .010, .0013, px) * (vnoise(cell + .01, 3) > .35); b = _grid(d, .007, .0011, px) * (vnoise(cel2 + .01, 5) > .50); f = vnoise(np.stack([m * 260, d * 30, m * 0], 1), 9); g = np.clip(a * .45 + b * .32, 0, .55) * smoothstep(.02, .30, d); c = c * (.84 + .30 * f)[:, None]; return c * (1 - g[:, None]) + np.array(hexc('#2C9A76')) * g[:, None], r - g * .12, -g * .0002
def grain(p, c, r, px):
    """Worn black leather with long stitches of light along its weave."""
    n = vnoise(p * 420, 2); k = vnoise(p * np.array((90, 90, 22)), 4); e = np.clip((k - .62) * 3, 0, 1) * np.clip((n - .45) * 3, 0, 1) * .22; return c * (.80 + .36 * n)[:, None] * (1 - e[:, None]) + np.array(hexc('#7E8785')) * e[:, None] * .7, r + .10 * (n - .5), (n - .5) * .0004
AP = [(-.086, 0), (.086, 0), (.0885, .194), (.0895, .308), (-.025, .397), (-.030, .266), (-.0615, .230)]
def _seg(x, y, a, b): a, b = np.array(a), np.array(b); d = b - a; t = np.clip(((x - a[0]) * d[0] + (y - a[1]) * d[1]) / (d @ d), 0, 1); return np.hypot(x - a[0] - t * d[0], y - a[1] - t * d[1])
def _pin(x, y, Q): return plates._inside(np.stack([x, y], 1), np.array(Q))
def apron_paint(p, c, r, px):
    x, y = p[:, 0], Z0 - .015 - p[:, 2]; c = np.zeros_like(c) + np.array(hexc('#17191A')); h = np.zeros(len(p)); N = lambda a: np.array(hexc(a)); inn = [(-.060, -.01), (.058, -.01), (.050, .262), (-.006, .318), (-.022, .250)]; I = _pin(x, y, inn)
    # the middle: quilted black weave
    a, b = (x + y * .55) / .0062, (y - x * .55) / .0062; w = np.sin(a * 2 * np.pi) * .5 + .5; w2 = np.sin(b * 2 * np.pi) * .5 + .5; t = np.where((np.floor(a) + np.floor(b)) % 2 > 0, w, w2); n = vnoise(p * 300, 1); c[I] = (np.array(hexc('#1C1F20')) * (.55 + .75 * t[:, None]) * (.8 + .4 * n[:, None]))[I]; h += np.where(I, t * .0004, 0); r = np.where(I, .52, .46)
    def line(a, b, w, col, k=1., up=0., rg=.35):
        nonlocal c, h, r; d = _seg(x, y, a, b); m = np.clip((w / 2 - d) / np.maximum(px, .0004) + .5, 0, 1) * k; c = c * (1 - m[:, None]) + N(col) * m[:, None]; h += m * up; r = r * (1 - m) + rg * m
    gr = '#11694A'; P = AP
    for a, b in ((P[0], P[6]), (P[6], P[5]), (P[1], P[2])): line(a, b, .0190, gr, 1, .0008); line(a, b, .0030, '#3C9574', .6)
    br = [(.0885, .194), (.0895, .308), (.030, .354), (.022, .338), (.066, .300), (.064, .222)]; B = _pin(x, y, br); c[B] = N('#4E412C') * (.8 + .4 * n[B][:, None]); h[B] += .0008; r = np.where(B, .34, r)
    for a, b in zip(inn, inn[1:] + inn[:1]): line(a, b, .0042, '#0A0B0B', 1, -.0006, .6); line((a[0] * 1.045, a[1] + .002), (b[0] * 1.045, b[1] + .002), .0016, '#8E7B55', .8)
    for a, b in (((-.066, .105), (-.046, .135)), ((-.060, .175), (-.036, .205)), ((.060, .098), (.082, .080)), ((.064, .222), (.066, .300)), ((.066, .300), (.022, .338)), ((.064, .222), (.088, .196)), ((.0, .322), (.008, .360)), ((-.026, .290), (-.010, .300))): line(a, b, .0030, '#0B0C0C', 1, -.0006, .6); line((a[0] + .002, a[1] - .002), (b[0] + .002, b[1] - .002), .0013, '#A08B5E', .8)
    for a, b in zip(P, P[1:] + P[:1]): line(a, b, .0030, '#8A7A55' if a[1] > .2 else '#3E8F6E', .8)
    d = np.hypot(x + .008, y - .333)
    for R, w, col in ((.0095, .0035, '#7D6E50'), (.0058, .0022, '#0C0D0D'), (.0028, .004, '#9A8A66')): m = np.clip((w / 2 - np.abs(d - R)) / np.maximum(px, .0004) + .5, 0, 1); c = c * (1 - m[:, None]) + N(col) * m[:, None]; h += m * .0005
    e = smoothstep(.55, .9, vnoise(p * np.array((60, 60, 25)), 8)) * .25; return c * (1 - e[:, None]) + N('#4A4E4D') * e[:, None], r, h
def belt(x, name, zf, a, b, w, off, th, col='#26282A'):
    T = x.trunk; A = np.radians(np.arange(0, 361, 5)); mid = lambda u: zf(u); f_ = x.drape; R = np.array([max(f_.r(u, Z0 - mid(u)) - .012 - .034 * float(smoothstep(.945, .975, mid(u))), max(T.r(u, mid(u) + k * w) for k in (-.45, 0, .45))) for u in range(-180, 181, 5)]); R = gaussian_filter(R, 1.2, mode='wrap' if b - a > 350 else 'nearest')
    def pt(u, k, o): r = float(np.interp(u, np.arange(-180, 181, 5), R)) + off + o; t = u * D2R; z = mid(u) + k * w; c = T.a + T.d * ((z - T.z0) / max(T.d.z, 1e-6)) if hasattr(T, 'z0') else T.a; return V((c.x + math.sin(t) * r, c.y - math.cos(t) * r, z))
    def make(n, sec, nm): U = np.linspace(a, b, n); m = len(sec); o = from_data(nm, [pt(u, k, o_) for u in U for k, o_ in sec], [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(n - 1) for j in range(m - 1)]); return paint(face_out(o), x.M['leather'], color=hexc(col))
    lo = make(max(6, int((b - a) / 13)), [(-.5, -.040), (-.5, -.002), (-.47, th), (.47, th), (.5, -.002), (.5, -.040)], name); hi = make(int((b - a) / 1.5), [(-.5, -.040), (-.5, th * .6), (-.47, th * .9), (-.43, th), (-.36, th * .86), (0, th * .92), (.36, th * .86), (.43, th), (.47, th * .9), (.5, th * .6), (.5, -.040)], name + 'h')
    n = normals(lo); q = co(lo) - np.array((0, CY, 0)); q[:, 2] = 0
    for o in (lo, hi):
        if ((co(o) - np.array((0, CY, 0)))[:, :2] * normals(o)[:, :2]).sum() < 0: o.data.flip_normals()
    pair(lo, hi); rigid(lo, 'hips'); lo['nocull'] = 1; plates._LAID[lo.name] = T; O = over(lo)
    for k in (-.37, .37): groove(O, [(u, mid(u) + k * w) for u in np.linspace(a + .5, b - .5, 40)], .0020, .0008)
    for k in (-.47, .47): mark('worn', [tuple(pt(u, k, th)) for u in np.linspace(a, b, 900)], .0013, '#8C8F8A', .75)
    for k in (-.30, .30): [mark('worn', [tuple(pt(u + e, k, th * .9)) for e in (0, .3, .6)], .0006, '#8F8A78', .9) for u in np.arange(a + 1, b - 1, 1.6)]
    return lo, O, pt
def parts(x):
    M, G, T, f = x.M, HEX, x.trunk, x.drape; P = []; add = P.append; mt = (M['metal'], M['rubber'], M['metal'])
    def PL(l, col, **k): q = plate(T, l, k.pop('mat', M['paint']), 'hips', G.get(col, col), **k); P.append(q); return q
    gn = dict(rim='#5E9C80', edge=.3)
    # ---- hip wrap: folded emerald bands, high on her right where the skin shows
    for l, lf, gs in (([(-41, .950), (-46, .980), (-58, .994), (-72, 1.016), (-98, 1.030), (-140, 1.026), (-178, 1.020), (-178, .950), (-110, .955), (-70, .955)], .007, [[(-50, .975), (-75, .998), (-110, 1.010), (-170, 1.004)]]), ([(41, .950), (44, .992), (62, 1.008), (98, 1.030), (140, 1.030), (178, 1.020), (178, .950), (110, .955), (70, .955)], .007, [[(50, .985), (80, 1.006), (120, 1.012), (170, 1.004)]]),
        ([(-27, .925), (-34, .948), (-60, .964), (-100, .985), (-150, .985), (-178, .980), (-178, .872), (-130, .872), (-95, .876), (-62, .893), (-40, .910)], .012, [[(-32, .930), (-62, .938), (-100, .950), (-170, .945)], [(-45, .915), (-70, .912), (-110, .914), (-170, .910)]]), ([(38, .925), (40, .948), (62, .964), (100, .985), (150, .985), (178, .980), (178, .872), (130, .872), (95, .876), (66, .893), (46, .908)], .012, [[(42, .930), (66, .938), (100, .950), (170, .945)], [(52, .912), (80, .908), (110, .914), (170, .910)]])):
        q = PL(l, 'green', th=.006, lift=lf, bev=.003, lstep=.030, name='hipwrap', **gn); O = over(q)
        for g in gs: groove(O, g, .0028, .0012, smooth=True); mark('worn', [O.at(u, z + .0022)[0] for u, z in plates._walk(O, g, .001, smooth=True)], .0008, '#6FD3A8', .6)
    # ---- belts
    zu = lambda u: float(np.interp(u, (-180, -130, -90, -50, -17, 10, 48, 90, 140, 180), (1.000, 1.008, 1.010, .996, .972, .962, .972, .990, 1.000, 1.000))); zl = lambda u: float(np.interp(u, (-180, -120, -75, -40, -10, 6, 30, 52, 100, 180), (.925, .915, .906, .910, .922, .930, .942, .952, .948, .925)))
    b2, O2, p2 = belt(x, 'belt', zl, -180, 180, .034, .015, .006); b1, O1, p1 = belt(x, 'belt', zu, -180, 180, .038, .012, .006); P += [b2, b1]
    def box_on(pt, u, du, k0, k1, o0, o1, mat, col, name, **k): return hull([pt(u + a * du, b, o) for a in (-1, 1) for b in (k0, k1) for o in (o0,)] + [pt(u + a * du * .86, b * .94, o1) for a in (-1, 1) for b in (k0, k1)], mat, 'hips', G.get(col, col), name=name, **k)
    for pt, us in ((p1, (-47, 41, 128, -128)), (p2, (-64, 64, 150, -150))):
        for u in us: q = box_on(pt, u, 2.3, -.66, .66, -.004, .0105, M['leather'], '#2F3130', 'loop', bev=.002, edge=.6, rim='#8C8F8A'); add(q)
    c, n = O1.at(-19, zu(-19)); c = p1(-19, 0, .006); n = (c - V((0, CY, c.z))).normalized(); add(hull([c + (n.cross(V((0, 0, 1))) * math.cos(t) + V((0, 0, 1)) * math.sin(t)) * .0215 * k + n * h for t in np.linspace(0, 2 * math.pi, 7)[:-1] for k, h in ((1, -.002), (.9, .0035))], M['metal'], 'hips', '#4A4232', bev=.0015, edge=.6, rim='#B59C6A', name='stud')); add(ring_joint(c + n * .004, n, .0155, 'hips', mt, cols=('#77633F', '#3A3226', '#8A7A58'), h=.005, seg=14, name='stud'))
    # clip buckle on the lower belt
    def bk(u, du, k0, k1, o0, o1, col, nm='clip'): add(box_on(p2, u, du, k0, k1, o0, o1, M['metal'], col, nm, bev=.0022, edge=.6, rim='#9C8861'))
    bk(2.5, 5.2, -.62, .62, .0, .0150, '#5E4E33'); bk(13.5, 2.6, -.66, .66, .0, .0165, '#6E5B3A'); bk(-5.5, 1.9, -.66, .66, .0, .0165, '#6E5B3A'); bk(8.6, 2.6, .34, .60, .0, .0150, '#5E4E33'); bk(8.6, 2.6, -.60, -.34, .0, .0150, '#5E4E33'); bk(8.6, 2.2, -.20, .20, .0, .0115, '#3B3326')
    for z in (-.30, .0, .30): mark('groove', [tuple(p2(u, z, .0152)) for u in np.linspace(-.5, 5.5, 60)], .0011, '#0B0A08', .9, .6, 0, .0008)
    for s_, k in ((-1, 1), (1, 1)): add(hull([p2(-25 + s_ * k * e + a, b, o) for (a, b, e) in ((0, .62, 0), (0, -.62, 0), (0, 0, 2.2)) for o in (-.002, .0095)] + [p2(-25 + a, b, .0095) for a, b in ((1.5 * s_, .62), (1.5 * s_, -.62))], M['metal'], 'hips', '#4A4232', bev=.0015, edge=.6, rim='#B59C6A', name='loop'))
    # ---- apron
    PAINT['apron'] = apron_paint; aw = lambda u, d: along('apronA', d, .100); ap = cloth('apron', AP, [], lambda u, d, l=0.: apron(u, d, x, l), M['leather'], lambda u, d: '#1C1F20', aw, kq=1., step=(.034, .007), both=0); add(ap)
    # ---- the torn emerald skirt
    edge = lambda d: 52 + 40 * float(smoothstep(.0, .55, d)); D_ = np.linspace(.0, .50, 9); L = [(edge(d), d) for d in D_]; R_ = [(360 - edge(d) + 0, d) for d in D_]
    hem = [(edge(.50), .50), (95, .590), (101, .625), (106, .560), (114, .600), (121, .655), (126, .600), (127, .480), (127.6, .300), (129, .300), (131, .470), (133, .610), (140, .655), (148, .600), (155, .660), (163, .700), (171, .640), (177, .690), (178.6, .520), (179.4, .340), (181, .340), (183, .520), (185, .640), (192, .690), (199, .610), (206, .650), (214, .720), (222, .640), (229, .665), (231.5, .500), (232.4, .290), (234, .290), (236, .480), (238, .600), (245, .690), (252, .620), (258, .660), (264, .570), (268, R_[-1][1])]
    sk = ragged([p for p in L[::1]], hem, 4); top = [p for p in R_[::-1]]; O_ = sk + [p for p in top if p[1] < .499]; blob = lambda q, d, a, b, sd: [(q + a * math.cos(t) * k, d + b * math.sin(t) * k) for t, k in zip(np.linspace(0, 6.283, 9)[:-1], np.random.default_rng(sd).uniform(.55, 1.15, 8))]
    H_ = [blob(104, .520, 2.6, .020, 1), blob(111, .475, 1.2, .009, 2), blob(151, .575, 2.6, .018, 3), blob(169, .600, 1.6, .012, 4), blob(205, .590, 2.5, .016, 5), blob(247, .545, 2.8, .022, 6), blob(253, .500, 1.3, .010, 7), blob(236, .585, 1.6, .010, 8)]
    ramp = lambda cs: (lambda q, d: tuple(np.interp(d, (0, .20, .42, .66), [hexc(c)[i] for c in cs]) for i in range(3))); PAINT['skirt'] = weave
    add(cloth('skirt', O_, H_, lambda q, d, l=0.: f.p(q, d, l), M['cloth'], ramp(('#0A4A35', '#0D5B42', '#137353', '#1E9470')), skirt_wts, both=0, step=(.040, .010))); P[-1]['noao'] = 1
    # ---- black leather over it: a band down each open edge with torn tails, and one loose strip on her right
    PAINT['strap'] = grain; blk = lambda q, d: '#1B1D1E'
    eR = [(360 - edge(d) + 1.2, d) for d in np.linspace(0, .50, 9)]; tail = [(269, .600), (268, .690), (265.5, .760), (263.5, .690), (262.5, .590), (260, .640), (257, .560)]; inR = [(360 - edge(d) - 13 - 8 * (1 - d / .5), d) for d in np.linspace(.50, 0, 8)]
    add(cloth('strap', eR + tail + inR, [blob(263, .52, 1.2, .012, 11)], lambda q, d, l=0.: f.p(q, d, l + .0165), M['leather'], blk, skirt_wts, step=(.036, .010), both=0))
    eL = [(edge(d) - 1.2, d) for d in np.linspace(0, .44, 8)]; tl = [(90, .520), (93, .560), (95, .500), (98, .530), (100, .450)]; inL = [(edge(d) + 9 + 9 * (1 - d / .44), d) for d in np.linspace(.42, 0, 8)]
    add(cloth('strap', eL + tl + inL, [], lambda q, d, l=0.: f.p(q, d, l + .0165), M['leather'], blk, skirt_wts, step=(.036, .010), both=0))
    sw = [(.0, 15.), (.10, 14.), (.25, 11.), (.40, 8.5), (.50, 7.)]; rt = [(STRIP(d) + w, d) for d, w in sw]; lf = [(STRIP(d) - w, d) for d, w in sw[::-1]]; c_ = STRIP(.6); add(cloth('strap', rt + [(c_ + 5, .585), (c_ + 2, .56), (c_ + 1, .630), (c_ - 2, .575), (c_ - 4, .610)] + lf, [], lambda q, d, l=0.: f.p(q, d, l + .027), M['leather'], blk, lambda q, d: along('sashA', d - .03, .14), step=(.034, .010), both=0))
    return [p for p in P if p]
