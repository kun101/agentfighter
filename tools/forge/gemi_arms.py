"""Gemi's arms: his left is a machine (pauldron, cracked shell, steel bracer, metal hand), his right is bare with an arm band, a steel bracer and a studded fingerless glove."""
from gemini import *
def parts(x): return left(x) + right(x)
def bracer(x, L, P):
    """Steel forearm guard, elbow fin and wrist ring: both arms wear one."""
    M = x.M; f = x.limb['farm.' + L]; b = 'farm.' + L; n = f.L; sheen = lambda p, nn: mixc(mixc('steel', 'violet', .35 + .5 * fbm(p, 16)), 'blue', .25 + .3 * fbm(p, 9))
    P.append(sleeve(f, .030, n * .80, [.022, .020, .016, .015], M['iris'], b, sheen, 44, 10, .004, 'bracer', tris=620)); P.append(sleeve(f, .022, .085, [.026, .027, .025], M['steel'], b, 'steel', 44, 6, .005, 'bracerlip', tris=420))
    P.append(sleeve(f, n * .80, n * .93, [.018, .021, .021, .018], M['paint'], b, 'violet', 40, 6, .005, 'ring', tris=380)); P.append(sleeve(f, n * .835, n * .895, [.024, .024], M['paint'], b, 'dark', 40, 3, .003, 'ring', tris=200))
    P.append(plate(Spike(f), [(-.020, .100), (.020, .100), (.016, .020), (0, -.055), (-.016, .020)], M['iris'], b, 'gun', .008, .014, .003, .008, back=True, edge=.6, name='fin', tris=90))
class Spike(On):
    """The back of the forearm, running straight on past the elbow: u across, v along."""
    def __init__(s, f): s.f = f
    def p(s, u, v): w = max(v, .03); q = s.f.p(-90 + u / s.f.k[0], w); return q + s.f.d * (v - w) + s.f.dir(-90) * (.20 * max(0, .03 - v))
    def out(s, u, v): return s.f.out(-90, v)
def left(x):
    M = x.M; P = []; add = P.append; u, f = x.limb['uarm.L'], x.limb['farm.L']; neb, vio = nebula('blue', hexc('#4E78BE'), .5, 11, 1), nebula('violet', 'blue', .55, 13, 4); U, FA = 'uarm.L', 'farm.L'
    add(sleeve(u, -.020, u.L, .006, M['under'], U, 'under', 32, 12, .003, 'core', tris=420))
    add(sleeve(u, .070, .205, [.016, .024, .024, .018, .014], M['paint'], U, neb, 44, 10, .005, 'shell', tris=620)); add(plate(u, [(-40, .050), (40, .050), (48, .120), (30, .190), (-20, .190), (-52, .120)], M['paint'], U, vio, .009, .026, .003, name='shellp'))
    for l in ([(62, .080), (84, .096), (78, .118), (104, .130), (98, .156), (126, .170)], [(104, .130), (122, .118), (140, .126)], [(78, .118), (58, .140), (66, .165), (48, .186)], [(66, .165), (88, .184)]): add(rod(u, l, M['glow'], U, .0016, 'strip', .0255, 5, name='crack'))
    e = x.at('elbow'); d = (x.at('wrist') - e).normalized(); o = sphere('joint', .046, e, 24, 16); paint(o, M['under'], color=C['under']); o['tris'] = 300; add(rigid(o, FA))
    for i in range(4): add(sleeve(u, u.L - .050 + i * .014, u.L - .041 + i * .014, .012 + .002 * (i % 2), M['under'], U, 'strap', 28, 3, .004, 'ribs', tris=110))
    bracer(x, 'L', P)
    # pauldron: a dome over the shoulder in a pointed silver rim
    c = x.at('shoulder') + V((.012, .0, .006)); dome = Dome(c, V((.62, -.10, .78)), .092); rimo = [(-98, .2), (-70, .0), (-35, .6), (0, .2), (35, .6), (70, .0), (98, .2), (140, .0), (180, .2), (220, .0)]
    add(plate(dome, [(t, 62 + 12 * k) for t, k in rimo], M['steel'], 'clav.L', 'silver', .008, .0, .003, .010, back=True, edge=0, name='pauldron', tris=420)) if 0 else None
    O = [(a * D2R, (72 + 14 * (i % 2))) for i, a in enumerate(range(0, 360, 36))]; xy = lambda r0, k: [(math.cos(a) * r * k, math.sin(a) * r * k) for a, r in r0]
    add(plate(dome, xy(O, 1.0), M['steel'], 'clav.L', 'silver', .012, .0, .004, .011, back=True, edge=0, name='pauldron', tris=420)); add(plate(dome, xy(O, .86), M['paint'], 'clav.L', neb, .010, .007, .004, .009, name='paulplate', tris=420)); add(star(dome, 0, 8, .044, M['star'], 'clav.L', top='star', lift=.019, h=.003, name='pstar'))
    add(rod(dome, [(-46, -6), (-34, -2), (-28, 8)], M['glow'], 'clav.L', .0015, 'strip', .018, 5, name='crack'))
    # metal hand: palm shell and three steel segments per finger on dark ball joints
    J = x.J; ax = (x.at('hand') - x.at('wrist')).normalized(); al = lambda c: (V(c) - x.at('wrist')).dot(ax); h = hand_mesh(x.body, J, off=.003); th = np.array(x.F[0]); kn = [V(f_[3]) for f_ in x.F[1:]]
    delete_faces(h, lambda c, n, f: c.x > 0 and al(c) < min(al(k) for k in kn) + .012 and min((c - V(t)).length for t in th[:3]) > .016); solidify(h, .003, 1); paint(h, M['paint'], lambda p, n: mixc('dark', 'blue', .5)); rigid(h, 'hand.L'); h['tris'] = 420; h['texel'] = 1.5; add(h)
    for i, fg in enumerate(x.F):
        p = [V(q) for q in fg[::-1]]; r = .0105 if i else .0125
        for j in range(3):
            a, b = p[j], p[j + 1]; d = (b - a).normalized(); bn = f'f{i}{j}.L'; R = [r * .86, r * 1.05, r * 1.0, r * .84] if j < 2 else [r * .9, r * .98, r * .8, r * .35]; L_ = (b - a).length * (.84 if j < 2 else 1.12)
            o = tube('finger', [a + d * (L_ * t + .003) for t in (0, .12, .8, 1)], [q * (1 - .07 * j) for q in R], 10); o.data.set_sharp_from_angle(angle=50 * D2R); paint(o, M['steel'], color=C['silver']); o['tris'] = 70; o['texel'] = 1.5; add(rigid(o, bn)); o = sphere('ball', r * .92 * (1 - .07 * j), a, 10, 7); paint(o, M['under'], color=C['under']); o['tris'] = 60; add(rigid(o, bn))
    q = x.at('wrist').lerp(x.at('hand'), .62); n = (kn[0] - kn[3]).cross(ax).normalized(); n = n if n.x < 0 else -n; hh = x.bvh.ray_cast(q, n, .06); add(star(Flat((hh[0] or q + n * .02) + n * .004, n.cross(ax), ax), 0, 0, .020, M['star'], 'hand.L', lift=.004, h=.004, name='palm'))
    return P
class Dome(On):
    """A ball cap: u, v are degrees away from its pole."""
    def __init__(s, c, n, r): s.c, s.n, s.R = V(c), V(n).normalized(), r; s.Y = (V((0, 0, 1)) - s.n * s.n.z).normalized(); s.X = s.Y.cross(s.n); s.k = (r * D2R, r * D2R)
    def out(s, u, v): a = math.hypot(u, v) * D2R; d = s.X * (u / max(math.hypot(u, v), 1e-9)) + s.Y * (v / max(math.hypot(u, v), 1e-9)); return s.n * math.cos(a) + d * math.sin(a)
    def p(s, u, v): return s.c + s.out(u, v) * s.R
def right(x):
    M = x.M; P = []; add = P.append; U, FA, H = 'uarm.R', 'farm.R', 'hand.R'; u, f = x.limb[U], x.limb[FA]; c, n = x.ARMHOLE; c, n = V((-c.x, c.y, c.z)), V((-n.x, n.y, n.z)); wr = x.at('wrist', -1); ax = (x.at('hand', -1) - wr).normalized()
    hi = load_body('male', 2); brawn(hi, .010, .007, .010, .006, .004); delete_faces(hi, lambda q, m, k: q.x < -.12 and (q - c).dot(n) > -.006 and q.z > .6 and (q - wr).dot(ax) < .012); hi.name = 'arm'; copy_weights(x.body, hi, 1); paint(hi, M['skin'], color=C['skin']); hi['tris'] = 900; hi['texel'] = 1.5; add(hi)
    for v0, v1, of, cl, t in ((.148, .196, .005, 'strap', .004), (.158, .186, .009, 'dark', .003)): add(sleeve(u, v0, v1, of, M['leather'] if cl == 'strap' else M['paint'], U, cl, 36, 4, t, 'band', tris=230))
    bracer(x, 'R', P); add(plate(f, [(70, .110), (112, .100), (120, .150), (96, .190), (74, .180)], M['glow'], FA, 'strip', .002, .0205, .0008, edge=0, name='inlay', tris=30)); add(plate(f, [(73, .115), (109, .106), (116, .149), (95, .184), (77, .175)], M['paint'], FA, 'blue', .004, .0195, .001, edge=.1, name='inlay2', tris=40))
    # glove: palm and the first finger segments in black, tips bare
    F = [[V((-q[0], q[1], q[2])) for q in fg] for fg in x.F]; g = load_body('male', 1); brawn(g, .010, .007, .010, .006, .004); keep = lambda q: q.x < -.28 and (q - wr).dot(ax) > -.012 and q.z < wr.z + .05; delete_faces(g, lambda q, m, k: keep(q)); g.name = 'fingers'
    def tip(q): i = min(range(5), key=lambda i: min((q - F[i][j]).length for j in range(4))); a, b = F[i][2], F[i][1]; return (q - a.lerp(b, .25)).dot((b - a).normalized()) > 0 and min((q - F[i][j]).length for j in range(3)) < .030
    gl = dup(g, 'glove'); delete_faces(g, lambda q, m, k: tip(q)); delete_faces(gl, lambda q, m, k: not tip(q)); copy_weights(x.body, g, 0); copy_weights(x.body, gl, 1); displace(gl, lambda p, n: .0028); solidify(gl, .002, -1); paint(g, M['skin'], color=C['skin']); paint(gl, M['leather'], color=C['strap']); g['tris'] = 700; gl['tris'] = 900; g['texel'] = gl['texel'] = 1.5; P += [g, gl]
    kn = [F[i][3] for i in range(1, 5)]; pn = (kn[0] - kn[3]).cross(ax).normalized(); pn = pn if pn.x < 0 else -pn; bg = bvh_of(gl)
    for k in kn: h_ = bg.ray_cast(k + pn * .06, -pn, .1); q = h_[0] if h_[0] is not None else k + pn * .012; o = sphere('stud', .0085, q, 12, 8, (1, 1, 1)); paint(o, M['steel'], color=C['silver']); o['tris'] = 110; add(rigid(o, H))
    return P
