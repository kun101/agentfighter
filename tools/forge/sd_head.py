"""What sits in and on Seekdeep's head: glowing eyes, lids, worn teeth, tongue, barnacles and rivets along the lips, the steel patch, the glowing crack."""
import sd_body as B, sd_skin as K, plates as A
from sd_body import *
CY, HOT = '#16C9DC', '#D9FFFF'
def onhead(t, x, z, up=0.):
    """A point near the head pushed onto its skin: place and normal."""
    p = np.array([(x, Y0 + t * HL, AZ + z)], float)
    for _ in range(8): d = B.skull(p); g = np.stack([(B.skull(p + np.eye(3)[i] * .002) - d) / .002 for i in range(3)], 1); g /= np.linalg.norm(g); p = p - g * d[:, None]
    return p[0] + g[0] * up, g[0]
def onlip(t, off, s=1):
    """On the lip at place t, off metres above (+) or below (-) the mouth line."""
    z = float(bite(np.array([[0, Y0 + t * HL, 0]]))[0][0]) - AZ + off; return onhead(t, s * float(WID(t)) * .9, z)
def dome(c, n, r, h, mat, col, seg=7, rings=2, sink=.35):
    n = V(n).normalized(); x = n.orthogonal().normalized(); y = n.cross(x); vs = []; c = V(c)
    for j in range(rings + 1): a = j / (rings + 1) * math.pi / 2; vs += [c + (x * math.cos(2 * math.pi * i / seg) + y * math.sin(2 * math.pi * i / seg)) * r * math.cos(a) + n * (h * math.sin(a) - (sink * r if j == 0 else 0)) for i in range(seg)]
    vs.append(c + n * h); F = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rings) for i in range(seg)] + [(rings * seg + i, rings * seg + (i + 1) % seg, len(vs) - 1) for i in range(seg)]; o = from_data('barnacle', vs, F); A._turn(o, n); paint(o, mat, None, col); return o
def build(x):
    M = x.M; out = []; st0 = mark_state(); rnd = np.random.default_rng(4); M['tooth'] = material('tooth_enamel', hexc('#6E4B40'), .34); M['mouth'] = material('mouth_flesh', hexc('#7A4038'), .26); M['shell'] = material('shell_suede', hexc('#4F483E'), .5)
    bake.SURFACES['tooth_enamel'] = dict(noise=[(60, .05, .08, .10), (220, .1, .12, .1)], dip=.5)
    # --- teeth: one row of small blunt worn blocks above, a lower one behind the lip
    for top in (1, 0):
        for s in (1, -1):
            for i in range(11):
                t = [.008, .020, .040, .066, .095, .127, .160, .194, .229, .264, .298][i]; w = float(WID(t)); zm, g, _ = [float(q[0]) for q in bite(np.array([[0, Y0 + t * HL, 0]]))]; p, n = onhead(t, s * w, 0); n = np.array((n[0], n[1], 0)); n /= np.linalg.norm(n); c = V(p - n * .0095) + V((0, 0, zm - AZ - (p[2] - AZ))); u = V((n[1], -n[0], 0)); k = 1 if top else -1; hw = (.0080 if i > 2 else .0064 if i > 1 else .0055) * (.95 if top else .9) * rnd.uniform(.92, 1.06); L = g * (1.25 if top else .80) * rnd.uniform(.9, 1.08); hn = .0055
                rows = [[c + u * (a * hw * m) + V(n) * (b * hn * m2) + V((0, 0, k * zz)) for a, b in ((-1, -1), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -1))] for zz, m, m2 in ((g + .006, .92, 1), (g * .25, 1., 1), (g - L * 1.25 if top else g - L * 1.3, .84, .7))]; o = from_data('tooth', [q for r in rows for q in r], [(j * 6 + i2, j * 6 + (i2 + 1) % 6, (j + 1) * 6 + (i2 + 1) % 6, (j + 1) * 6 + i2) for j in range(2) for i2 in range(6)] + [tuple(range(12, 18))]); o = outw(o); hi = dup(o); bevel(hi, .0012, 2, 25); tn = rnd.uniform(.8, 1.15); [paint(q, M['tooth'], lambda p, n, c=c, k=k: [tn * (1.25 - .55 * min(1, max(0, k * (p.z - c.z) / .010))) * f for f in (1, .96, .92)]) for q in (hi, o)]; A.pair(o, hi); rigid(o, 'head' if top else 'jaw'); out.append(o)
    o = sphere('tongue', 1, (0, Y0 + .32 * HL, AZ - .034), 14, 8, (.058, .100, .014)); rigid(o, 'jaw'); paint(o, M['mouth'], lambda p, n: [.8 + .3 * fbm(p, 30)] * 3); out.append(o)
    # --- eyes: glowing balls, a bright ring round the pupil, heavy lids
    for s in (1, -1):
        m = lambda v: V((v[0] * s, v[1], v[2])); c, f, r = m(EYE), m(EF), m(EU); u = V((0, 0, 1)); vs, cols = [], []; R_ = [0, .18, .24, .34, .44, .52, .64, .78, .95, 1.25]; C_ = ['#BFFBFF', '#7FF6FF', '#0B7F92', '#0A6C80', '#E6FFFF', '#25D8E8', '#12AFC4', '#0C7A90', '#064050', '#02161E']; seg = 16
        for a, col in zip(R_, C_):
            for i in range(1 if a == 0 else seg): b = 2 * math.pi * i / seg; vs.append(c + (f * math.cos(a) + (r * math.cos(b) + u * math.sin(b)) * math.sin(a)) * ER); k = .75 if math.sin(b) > .55 and a > .5 else 1; cols.append([q * k for q in hexc(col)])
        F = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)] + [(1 + j * seg + i, 1 + (j + 1) * seg + i, 1 + (j + 1) * seg + (i + 1) % seg, 1 + j * seg + (i + 1) % seg) for j in range(len(R_) - 2) for i in range(seg)]; o = A._turn(from_data('eye', vs, F), f); tint(o, M['glow'], np.array(cols)); rigid(o, 'eyeL0' if s > 0 else 'eyeR0'); out.append(o)
        tl = 12 * D2R; pole = (u * math.cos(tl) - f * math.sin(tl) - r * .22).normalized(); a1 = pole.cross(f).normalized(); a2 = pole.cross(a1)
        def lid(a, v): ph = (1 - v) * math.pi * .43; d = a1 * math.cos(a) * math.sin(ph) + a2 * math.sin(a) * math.sin(ph) + pole * math.cos(ph); return c + d * (ER + .0030 + .0012 * math.exp(-((v - .03) / .06) ** 2))
        o = face_out(weld(ring_sheet('lid', 16, 5, lid), .0002)); solidify(o, .0024, -1); rigid(o, 'lidL0' if s > 0 else 'lidR0'); tint(o, M['hide'], np.tile(H('#15294E'), (len(o.data.vertices), 1))); out.append(o)
    # --- barnacles and steel rivets along both lips, and bumps on the chin: (place, off the mouth line, radius, side, steel)
    for t, off, r, s, st in ((.125, .034, .0058, 1, 1), (.165, .037, .0068, 1, 1), (.060, .030, .0045, 1, 0), (.215, .050, .0036, 1, 0), (.02, .022, .004, 1, 0), (.10, .050, .005, -1, 1), (.045, .040, .0048, -1, 0), (.17, .036, .006, -1, 1), (.115, -.030, .0062, 1, 0), (.155, -.027, .0078, 1, 0), (.215, -.028, .0040, 1, 1), (.285, -.014, .0034, 1, 1), (.235, -.040, .0034, 1, 1), (.135, -.062, .0066, 1, 0), (.185, -.050, .0044, 1, 1), (.055, -.044, .0058, 1, 0), (.095, -.073, .0050, 1, 1), (.03, -.026, .0045, -1, 0), (.12, -.032, .007, -1, 0), (.20, -.03, .0056, -1, 0), (.15, -.06, .006, -1, 0)):
        p, n = onlip(t, off, s); o = dome(p, n, r, r * .78, M['steel' if st else 'shell'], (.25, .26, .27) if st else tuple(rnd.uniform(.8, 1.15) * q for q in (1, .97, .88))); hi = dome(p, n, r, r * .78, M['steel' if st else 'shell'], (.25, .26, .27) if st else (1, .97, .88), 24, 6)
        if not st: displace(hi, lambda q, m: .12 * r * math.sin(18 * math.atan2(q.z - p[2], q.y - p[1])) * min(1, (q - V(p)).length / r))
        A.pair(o, hi); rigid(o, 'head' if off > 0 else 'jaw'); out.append(o)
    p, n = onhead(.085, .012, -.060); o = tube('barnacle', [V(p) - V(n) * .006, V(p) + V((0, .004, -.008)), V(p) + V((0, .008, -.017))], [.010, .0065, .0018], 7); outw(o); paint(o, M['hide'], None, tuple(H('#2A4470'))); rigid(o, 'jaw'); out.append(o)
    # --- the steel patch on the forehead, torn at the edge, five screws
    bv = bvh_of(x.hi) if hasattr(x, 'hi') else None; C, NN = onhead(.455, .088, .105); nrm = V(NN); uax = V((0, 1, 0)); uax = (uax - nrm * uax.dot(nrm)).normalized(); vax = nrm.cross(uax); vax = vax if vax.z > 0 else -vax
    class Skin(A.On):
        k = (1., 1.)
        def p(s, u, v): q = V(C) + uax * u + vax * v; return V(onskin(np.array(q)))
        def out(s, u, v): return nrm
    def onskin(q):
        p = np.array([q], float)
        for _ in range(6): d = B.skull(p); g = np.stack([(B.skull(p + np.eye(3)[i] * .002) - d) / .002 for i in range(3)], 1); g /= np.linalg.norm(g); p = p - g * d[:, None]
        return p[0]
    on = Skin(); S = np.array([(-.052, -.048), (-.030, -.054), (-.018, -.037), (.004, -.040), (.012, -.030), (.040, -.029), (.052, -.006), (.062, .004), (.060, .016), (.030, .030), (.006, .034), (-.006, .050), (-.018, .058), (-.022, .036), (-.040, .006), (-.052, -.010)]) * (1.12, 1.08)
    pl = A.plate(on, S, M['steel'], 'head', col='#82878B', th=.0060, lift=.0, bev=.0018, edge=.7, step=.005, lstep=.03, sink=.004, name='patch'); [A.bolt(A.over(pl), u, v, .0042, M['steel'], col='#9AA0A4', host=pl) for u, v in ((-.038, -.040), (-.036, -.008), (.004, -.022), (.034, .006), (.002, .020), (-.012, .040))]; out.append(pl)
    # --- the glowing crack from the eye up and back
    q = K.lay(K.CRACK, wob=0); i = np.linspace(0, len(q) - 1, 22).astype(int); pts = q[i]; w = np.interp(np.linspace(0, 1, 22), [0, .1, .5, 1], [.0026, .0044, .0034, .0008]); g = np.array([onskin_n(p) for p in pts]); t = np.gradient(pts, axis=0); sd = np.cross(g, t); sd /= np.linalg.norm(sd, axis=1, keepdims=True); vs = []
    for p, n, s, a, l in zip(pts, g, sd, w, np.interp(np.linspace(0, 1, 22), [0, .3, .6, 1], [.0085, .0075, .0035, .0012])): vs += [p + n * l - s * a, p + n * (l + .0010), p + n * l + s * a]      # higher near the eye, where brow and lid folds stand up
    o = from_data('crack', vs, [(j * 3 + k, j * 3 + k + 1, j * 3 + k + 4, j * 3 + k + 3) for j in range(21) for k in (0, 1)]); A._turn(o, V(g[4])); tint(o, M['glow'], np.array([hexc('#1FD3E6'), hexc('#CFFFFF'), hexc('#1FD3E6')] * 22)); rigid(o, 'head'); out.append(o)
    return shift_z(out, st0, -DROP)
def H(h): return np.array(hexc(h))
def onskin_n(p): p = np.array([p]); d = B.skull(p); g = np.stack([(B.skull(p + np.eye(3)[i] * .002) - d) / .002 for i in range(3)], 1)[0]; return g / np.linalg.norm(g)
