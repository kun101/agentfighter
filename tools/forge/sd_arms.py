"""Seekdeep's arms from the elbow down: battered steel gauntlets over leather straps (left: spike plate with a slanted window, a plate with three slots, a window on the back of the hand; right: two long plates), a real chain round each forearm, and fists of steel blocks that move with the finger bones. Each arm is built on +X; the right one is mirrored afterwards."""
import plates as A
from plates import Pipe, Flat, plate, hull, loft, sleeve, bolt, lamp, groove, panel, over, pair, merge, mark
from sd_kit import *
ST, BL, LE, BR = '#7C8288', '#8195A8', '#1B2740', '#4A3322'
CY, HOT = '#16C9DC', '#8DF3FF'
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def links(pts, mat, bone, L=.040, W=.028, r=.0047, col='#8A9095', name='chain', closed=True):
    """A real chain along points (final places of the links), every second link turned a quarter."""
    q = np.array([tuple(p) for p in pts], float); q = np.vstack([q, q[:1]]) if closed else q; s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; n = max(2, int(round(s[-1] / (L - 2.9 * r)))); n += n % 2 if closed else 0; c = q.mean(0); out = ([], [])
    for i in range(n):
        at = lambda u: np.array([np.interp(u % s[-1] if closed else u, s, q[:, k]) for k in range(3)]); u = (i + .5) * s[-1] / n; p = at(u); h = s[-1] / n * .5; t = unit(at(u + h) - at(max(u - h, 0) if not closed else u - h)); o = p - c; o = unit(o - t * (o @ t)); b = np.cross(t, o); a = (.62 if i % 2 else -.62) + .12 * math.sin(i * 2.3); w = b * math.cos(a) + o * math.sin(a); z = np.cross(t, w)
        for k, (m, g) in enumerate(((6, 4), (24, 10))):
            vs, fs = [], []
            for j in range(m):
                f = 2 * math.pi * (j + .5) / m; cs, sn = math.cos(f), math.sin(f); e = .62; x, y = (L / 2 - r) * math.copysign(abs(cs) ** e, cs), (W / 2 - r) * math.copysign(abs(sn) ** e, sn); d = unit(t * cs / L + w * sn / W); P = p + t * x + w * y; vs += [P + (d * math.cos(v) + z * math.sin(v)) * r * (1.12 if k == 0 else 1) for v in np.arange(g) * 2 * math.pi / g]
            fs = [(j * g + v, j * g + (v + 1) % g, (j + 1) % m * g + (v + 1) % g, (j + 1) % m * g + v) for j in range(m) for v in range(g)]; out[k].append(outw(from_data('link', vs, fs)))
    lo, hi = join(name, out[0]), join('hi_' + name, out[1]); [A._paint(o, mat, col) for o in (lo, hi)]; pair(lo, hi); return rigid(lo, bone)
def block(a, b, ac, up, w, h, mat, bone, col, t0=.0, t1=1., bev=.0022, name='block', top=.62):
    """One finger segment: a six-sided bevelled steel block from a to b. ac = across, up = towards the back of the hand."""
    a, b = np.array(a), np.array(b); d = b - a; pts = []
    for t, k in ((t0, .84), (t0 + .16, 1.), (t1 - .16, 1.), (t1, .86)):
        c = a + d * t
        for x, y in ((-1, -.9), (1, -.9), (1, .35), (top, 1), (-top, 1), (-1, .35)): pts.append(c + ac * x * w / 2 * k + up * y * h / 2 * (k if y > 0 else 1))
    return hull([tuple(p) for p in pts], mat, bone, col=col, bev=bev, edge=.85, rim='#C3CCD2', name=name)
def arm(x, big):
    M = x.M; st, le, dk = M['steel'], M['strap'], M['glove']; EL, WR = np.array(J['elbow']), np.array(J['wrist']); L = float(np.linalg.norm(WR - EL)); S = Pipe(EL, WR, [.066, .077, .081, .077, .071], side=1); P = []; F, ax, ac, pn = x.hand; F = [[low(c) for c in f] for f in F]; up = -pn; bo = 'farm.L'; hb = 'hand.L'
    def add(o, *bolts, r=.0052): [bolt(over(o), u, v, r, st, col='#9AA0A4', host=o, h=.003) for u, v in bolts]; P.append(o); return o
    P.append(sleeve(S, .030, L - .004, .0, dk, bo, col='#16203A', th=.005, seg=14, rows=4, name='undersleeve', edge=0))
    for i, v in enumerate((.060, .098, .132, .166)): P.append(sleeve(S, v, v + .030, [.0035, .0055, .0035], le, bo, col='#1B2742', th=.003, seg=14, rows=2, lips=(v + .002, v + .028), lip=.0012, edge=.5, rim='#6E4E33', name='armstrap'))
    P.append(sleeve(S, L - .050, L - .012, [.005, .0075, .006], st, bo, col=ST, th=.0075, seg=18, rows=3, lips=(L - .048, L - .014), lip=.0012, edge=.9, name='wristring')); ring = P[-1]; A._LAID[ring.name] = S
    class Up(Pipe): pass
    R = Pipe(EL, WR, [.066 + .0215, .077 + .021, .081 + .021, .077 + .021, .071 + .0185], side=1)
    for u in range(-170, 190, 36): bolt(Pipe(EL, WR, [.0835, .094, .098, .094, .0770], side=1), u, L - .031, .0046, st, col='#9AA0A4', host=ring, h=.003)
    if big:
        sp = add(plate(S, [(46, .066), (26, .060), (20, .034), (2, -.006), (-10, -.036), (-26, -.012), (-40, .024), (-56, .050), (-60, .104), (-46, .140), (-26, .146), (2, .128), (26, .130), (44, .104)], st, bo, col=ST, th=.011, lift=.0085, bev=.0032, edge=1., crest=[[(-10, -.036, .0), (-8, .02, .006), (-14, .060, .005), (-20, .144, 0)]], back=True, lstep=.045, name='spikeplate'), (36, .078), (12, .038), (-44, .060), (-50, .104), (22, .118))
        W = [(6, .060), (-20, .052), (-33, .068), (-30, .094), (-5, .104), (9, .088)]; panel(over(sp), W, '#0C1216', .6, .2, .004, rim='#B9C2C4'); P.append(lamp(over(sp), [(2, .066), (-19, .059), (-28, .070), (-26, .088), (-6, .096), (4, .086)], M['glow'], bo, CY, HOT, lift=.0015)); groove(over(sp), [(3, .075), (-28, .079)], .006, .002, col='#23343C')
        lp = add(plate(S, [(36, .134), (26, .140), (2, .138), (-26, .156), (-50, .150), (-60, .160), (-56, .226), (-30, .238), (26, .238), (40, .214)], st, bo, col=ST, th=.011, lift=.0105, bev=.0032, edge=1., back=True, lstep=.04, name='slotplate'), (31, .150), (32, .212), (-50, .168), (-48, .220), (20, .230))
        panel(over(lp), [(19, .152), (-37, .166), (-36, .223), (17, .223)], '#10161A', .6, .2, .004, rim='#B9C2C4')
        for u in (9, -9, -27): P.append(lamp(over(lp), [(u + 6.5, .158 + (9 - u) * .0003), (u - 6, .160 + (9 - u) * .0003), (u - 6, .217), (u + 6.5, .217)], M['glow'], bo, CY, HOT, lift=.0015, spill=.02))
        fr = add(plate(S, [(118, .064), (62, .050), (50, .056), (46, .100), (56, .112), (58, .146), (44, .160), (44, .196), (88, .198), (88, .160), (104, .146), (112, .100)], st, bo, col='#858A90', th=.008, lift=.0075, bev=.0026, edge=1., lstep=.045, name='frontplate'), (106, .076), (56, .068), (52, .184), (80, .184), (72, .120))
        add(plate(S, [(-66, .056), (-120, .066), (-120, .196), (-66, .196)], st, bo, col=ST, th=.008, lift=.007, bev=.0026, edge=.9, lstep=.045, name='backplate'), (-74, .070), (-112, .078), (-112, .186), (-74, .186)); P += [A.ring_joint(S.at(-92, .130, .012)[0], S.at(-92, .130)[1], .021, bo, (st, dk, st), ('#7C8288', '#0C0E0F', '#9AA3A6'), h=.009)]
        ch = lambda u: .088 + .024 * math.sin((u + 60) * D2R) + .006 * math.sin(3 * u * D2R)
    else:
        lg = add(plate(S, [(34, .046), (14, .034), (4, .004), (-12, -.022), (-26, .004), (-36, .040), (-44, .060), (-44, .206), (-30, .216), (20, .216), (34, .200)], st, bo, col=ST, th=.011, lift=.0085, bev=.0032, edge=1., crest=[[(-12, -.022, 0), (-10, .05, .006), (-10, .17, .004), (-10, .214, 0)]], back=True, lstep=.045, name='longplate'), (24, .058), (-34, .066), (24, .196), (-36, .196), (-8, .184)); groove(over(lg), [(8, .03), (8, .215)], .003, .0012)
        add(plate(S, [(78, .062), (44, .050), (40, .060), (40, .186), (50, .204), (80, .204), (86, .180), (70, .150), (66, .110), (78, .092)], st, bo, col='#858A90', th=.008, lift=.0075, bev=.0026, edge=1., lstep=.045, name='sideplate'), (68, .074), (48, .070), (50, .188), (74, .190))
        add(plate(S, [(-54, .050), (-112, .066), (-112, .196), (-54, .200)], st, bo, col=ST, th=.008, lift=.007, bev=.0026, edge=.9, lstep=.045, name='backplate'), (-62, .066), (-104, .078), (-104, .186), (-62, .186))
        ch = lambda u: .094 + .046 * math.sin((u - 20) * D2R) + .006 * math.sin(3 * u * D2R)
    off = lambda u: .0265 + .004 * math.cos(u * D2R) if abs((u + 180) % 360 - 180) < 125 else .016
    us = np.linspace(44, 292, 50) if big else np.linspace(0, 360, 73)[:-1]; of = np.array([(.0240 if abs(u - 60) < 34 or u > 250 else .0185 if u > 120 else .0215) if big else off(u) for u in us]); of = gaussian_filter1d(of, 3, mode='nearest' if big else 'wrap'); P.append(links([S.at(u, ch(u), o)[0] for u, o in zip(us, of)], st, bo, closed=not big))
    # --- the hand: dark blue glove, steel over the back, blocks on every finger
    w = np.array(J['wrist']); g = lambda o, a, n: tuple(w + ax * o + ac * a + up * n); rows = []
    for o, a0, a1, t, b_ in ((-.024, .066, .066, .066, .066), (.008, .072, .070, .062, .060), (.045, .088, .084, .050, .048), (.095, .102, .098, .038, .040), (.126, .100, .094, .026, .030)):
        rows.append([g(o, a0 * math.cos(q) if math.cos(q) > 0 else a1 * math.cos(q), (t if math.sin(q) > 0 else b_) * math.sin(q)) for q in np.arange(12) * math.pi / 6])
    P.append(loft(rows, dk, hb, col='#1D3358', bev=.004, edge=0, name='palm'))
    D = Flat(g(.004, 0, .040), ac, ax if np.dot(np.cross(ac, ax), up) > 0 else -ax); sg = 1 if np.dot(np.cross(ac, ax), up) > 0 else -1; D.n = V(up); q2 = lambda l: [(u, sg * v) for u, v in l]; bow = lambda u, v: .012 - 2.6 * u * u - .15 * max(0, abs(sg * v) - .05)
    ol = [(.060, .004), (.030, -.006), (-.045, -.006), (-.068, .010), (-.082, .060), (-.080, .104), (-.046, .116), (-.040, .100), (-.004, .104), (.004, .120), (.040, .118), (.048, .096), (.074, .092), (.078, .050)] if big else [(.040, .000), (-.030, -.004), (-.060, .016), (-.078, .060), (-.074, .104), (-.030, .114), (.026, .116), (.034, .060)]
    ol = [(a * 1.16, b_ * 1.10) for a, b_ in ol]; hp = plate(D, q2(ol), st, hb, col=ST, th=.0095, lift=.004, bev=.003, edge=1., shape=bow, lstep=.04, sink=0, back=True, name='handplate'); P.append(hp); [bolt(over(hp), u, sg * v, .005, st, col='#9AA0A4', host=hp, h=.003) for u, v in ([(.050, .016), (-.058, .018), (.062, .080), (-.068, .092), (.030, .106)] if big else [(.024, .014), (-.044, .020), (.016, .100), (-.060, .096)])]
    if big: panel(over(hp), q2([(.036, .028), (-.034, .020), (-.050, .034), (-.044, .062), (.030, .068), (.044, .050)]), '#10161A', .6, .2, .004, rim='#B9C2C4'); P.append(lamp(over(hp), q2([(.030, .033), (-.030, .027), (-.040, .036), (-.036, .055), (.026, .060), (.034, .048)]), M['glow'], hb, CY, HOT, lift=.0015, spill=.02))
    for f in range(5):
        p = [np.array(c) for c in F[f][::-1]]; W = (.052, .0495, .0505, .0490, .0445)[f]; H_ = (.046, .050, .051, .050, .044)[f]
        for j in range(3):
            d = unit(p[j + 1] - p[j]); A_ = unit(ac - d * (ac @ d)) if f else unit(np.cross(d, unit(pn - ac * .5))); U_ = np.cross(A_, d); U_ = U_ if U_ @ up > 0 else -U_; b = f'f{f}{j}.L'; k = (1., .96, .90)[j]; ln = np.linalg.norm(p[j + 1] - p[j])
            P.append(block(p[j], p[j + 1], A_, U_, W * k, H_ * k, st, b, BL if f or j else '#8C98A2', .17 if j or f else .05, 1.06 if j == 2 else .86, name='finger'))
            o = A._lathe('knuckle', p[j] - A_ * W * k * .46, A_, [(0, 0), (H_ * .32, 0), (H_ * .40, W * k * .12), (H_ * .40, W * k * .80), (H_ * .32, W * k * .92), (0, W * k * .92)], 6, dk, '#34547E' if j else '#34547E'); hi = A._lathe('knuckle', p[j] - A_ * W * k * .46, A_, [(0, 0), (H_ * .32, 0), (H_ * .40, W * k * .12), (H_ * .40, W * k * .80), (H_ * .32, W * k * .92), (0, W * k * .92)], 24, dk, '#2B4468' if j else '#2A4064'); [outw(q) for q in (o, hi)]; pair(o, hi); rigid(o, b); P.append(o)
    return P
def build(x):
    x.M['strap'] = material('strap_leather', (1, 1, 1), .5); x.M['glove'] = material('glove_leather', (1, 1, 1), .52); x.M.setdefault('glow', material('eye_glow', (1, 1, 1)))
    s = mark_state(); out = merge(flip_x(arm(x, False), s)); return out + merge(arm(x, True))
