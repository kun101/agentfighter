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
def jawed(o):
    """Roof with the head, floor with the jaw, cheeks and throat shared: the same split as the skin has."""
    p = co(o); z = p[:, 2]; zm, _, t = bite(p); w = np.interp(t, [0, .33, .41, .50, .62, .90], [.0012, .0012, .012, .024, .034, .050]); j = ss(-w, w, zm - z) * np.interp(t, [0, .60, .78, .96], [1, 1, .55, 0]); set_weights(o, ['head', 'jaw'], np.stack([1 - j, j], 1)); return o
def mouth(x):
    """The inside of the mouth: a ribbed roof, the floor, cheeks closing behind, a throat that runs back into the neck, a broad tongue and short baleen along the upper edge. Plain vertex colours with a wet coat (petal: it keeps a little of its own colour in deep shade, so it never goes black)."""
    mix = lambda a, b, k: a + (b - a) * (np.clip(k, 0, 1) if np.ndim(k) else min(1, max(0, float(k))))
    M = x.M['mouth']; out = []; T = np.concatenate([np.linspace(B.MT0, .44, 19), [.475, .51, .55, .59, .635, B.MT1]]); n = len(T); NU = 13; U = np.sin(np.linspace(-1, 1, NU) * math.pi / 2); iw = 18
    C = lambda t: mix(mix(H('#68474B')[None], H('#4A292F'), ss(.10, .40, t)[:, None]), H('#1F0E13'), ss(.40, .66, t)[:, None])
    def sheet(name, top):
        tt, u = np.repeat(T, NU), np.tile(U, n); a = np.abs(u); k = B.arch(a, tt, top); H_ = B.MU(tt) if top else B.ML(tt); rib = (.0026 * np.sin(np.repeat(np.arange(n), NU) * math.pi * 2 / 3 + 2.2 * a) * ss(.95, .6, a) + .0022 * np.exp(-(u / .12) ** 2)) * ss(.06, .12, tt) * ss(.50, .42, tt) * (1 if top else 0)
        e = np.where(a > .999, .0034 * ss(.40, .34, tt), 0); z = B.MC(tt) + (1 if top else -1) * (np.maximum(H_ * k - rib, 0) * np.where(a > .999, ss(.40, .34, tt), 1) + e); P = np.stack([u * B.MW(tt), Y0 + tt * HL, AZ + z], 1); F = [(j * NU + i, j * NU + i + 1, (j + 1) * NU + i + 1, (j + 1) * NU + i) for j in range(n - 1) for i in range(NU - 1)]; o = A._turn(from_data(name, P, F), (0, 0, -1 if top else 1))
        c = C(tt) * (1 + .22 * np.array([fbm(V(p), 45) for p in P]) + 120 * rib)[:, None] * (1 - .45 * ss(.75, 1, a) * ss(.50, .40, tt))[:, None]; return o, P, c
    for top in (1, 0): o, P, c = sheet('palate' if top else 'mouthfloor', top); tint(o, M, c); jawed(o); out.append(o)
    k = 14; a = np.arange(k) * 2 * math.pi / k; t1 = B.MT1; R = [np.stack([np.cos(a) * B.MW(t1) * s, np.full(k, Y0 + (t1 + d) * HL), AZ + B.MC(t1) + np.sin(a) * np.where(np.sin(a) > 0, B.MU(t1), B.ML(t1)) * s], 1) for s, d in ((1.06, -.004), (.60, .035))]; P = np.concatenate(R + [np.array([[0, Y0 + (t1 + .045) * HL, AZ + B.MC(t1)]])]); o = A._turn(from_data('gullet', P, [(i, (i + 1) % k, k + (i + 1) % k, k + i) for i in range(k)] + [(k + i, k + (i + 1) % k, 2 * k) for i in range(k)]), (0, -1, 0)); tint(o, M, np.tile(H('#1B0C10'), (len(P), 1))); jawed(o); out.append(o)
    # the tongue: broad and low, a groove down the middle, its root sinking into the throat
    tt = np.array([.072, .080, .098, .125, .16, .20, .25, .30, .35, .40, .45, .50, .54]); wt = np.array([.010, .022, .030, .039, .047, .056, .063, .066, .066, .060, .050, .038, .026]); hz = np.array([-.0125, -.0105, -.0100, -.0100, -.0100, -.0095, -.0085, -.0070, -.0050, -.0030, -.0050, -.012, -.020]); nu = 11; vs, cs = [], []
    for t, w, h in zip(tt, wt, hz):
        for u in np.linspace(-1, 1, nu): a = abs(u); zf = -float(B.ML(t) * B.arch(min(.999, a * w / float(B.MW(t))), np.array(t), 0)); zt = h - .0032 * math.exp(-(u / .16) ** 2) + .0015 * math.exp(-((a - .5) / .3) ** 2); q = (1 - a ** 3.2) ** .5 if a < 1 else 0; z = zf - .001 + (zt - zf + .001) * q; vs.append((u * w, Y0 + t * HL, AZ + float(B.MC(t)) + z)); cs.append(mix(mix(H('#68464B')[None], H('#472A30'), ss(.12, .42, t))[0], H('#210F14'), ss(.42, .56, t)) * (1 - .35 * math.exp(-(u / .14) ** 2)) * (.62 + .38 * q) * (1 + .25 * fbm(V(vs[-1]), 60)))
    m = len(tt); o = A._turn(from_data('tongue', vs, [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(m - 1) for i in range(nu - 1)]), (0, 0, 1)); tint(o, M, np.array(cs)); jawed(o); out.append(o)
    # baleen: short worn plates hanging from the edge of the roof behind the teeth, like a comb
    rnd = np.random.default_rng(9); vs, fs, cs = [], [], []
    for s in (1, -1):
        for i, t in enumerate(np.linspace(.075, .415, 19)):
            w = float(B.MW(t)); dw = float(B.MW(t + .01) - B.MW(t - .01)); d = V((s * dw, .02 * HL, 0)).normalized(); nn = V((d.y * s, -d.x * s, 0)); c = V((s * w, Y0 + t * HL, AZ + float(B.MC(t)))) - nn * .0035; L = (-.0035 - .0095 * ss(.08, .26, t)) * rnd.uniform(.75, 1.1); hw = .0066; r0 = len(vs); g = rnd.uniform(.85, 1.15)
            for z, k2, q in ((float(B.MU(t)) * .80, 1., .50), (.004, .92, 1.0), (L, .55, 1.35)):
                for a, b in ((-1, 0), (.1, -.0), (1, 0), (0, 1)): vs.append(c + d * (a * hw * k2) - nn * (b * .017 * k2 if b else 0) + V((0, 0, z + (.004 if b and z == L else 0)))); cs.append(np.array(H('#7C6F60')) * g * q * (.75 if b else 1))
            fs += [(r0 + j * 4 + i2, r0 + j * 4 + (i2 + 1) % 4, r0 + (j + 1) * 4 + (i2 + 1) % 4, r0 + (j + 1) * 4 + i2) for j in range(2) for i2 in range(4)] + [tuple(range(r0 + 8, r0 + 12))]
    o = face_out(from_data('baleen', vs, fs)); tint(o, M, np.array(cs)); rigid(o, 'head'); out.append(o); print('mouth', sum(len(f.vertices) - 2 for q in out for f in q.data.polygons), 'triangles'); return out
def build(x):
    M = x.M; out = []; st0 = mark_state(); rnd = np.random.default_rng(4); M['tooth'] = material('tooth_enamel', hexc('#6E4B40'), .34); M['mouth'] = material('petal_enamel', (1, 1, 1), .17); M['shell'] = material('shell_suede', hexc('#4F483E'), .5)
    bake.SURFACES['tooth_enamel'] = dict(noise=[(60, .05, .08, .10), (220, .1, .12, .1)], dip=.5)
    # --- teeth: one row of small blunt worn blocks above, a lower one behind the lip
    for top in (1, 0):
        for s in (1, -1):
            for i in range(11):
                t = [.008, .020, .040, .066, .095, .127, .160, .194, .229, .264, .298][i]; w = float(WID(t)); zm, g, _ = [float(q[0]) for q in bite(np.array([[0, Y0 + t * HL, 0]]))]; p, n = onhead(t, s * w, 0); n = np.array((n[0], n[1], 0)); n /= np.linalg.norm(n); c = V(p - n * .0095) + V((0, 0, zm - AZ - (p[2] - AZ))); u = V((n[1], -n[0], 0)); k = 1 if top else -1; hw = (.0080 if i > 2 else .0064 if i > 1 else .0055) * (.95 if top else .9) * rnd.uniform(.92, 1.06); L = g * (1.25 if top else .80) * rnd.uniform(.9, 1.08); hn = .0055
                rows = [[c + u * (a * hw * m) + V(n) * (b * hn * m2) + V((0, 0, k * zz)) for a, b in ((-1, -1), (-1, .6), (-.6, 1), (.6, 1), (1, .6), (1, -1))] for zz, m, m2 in ((g + .006, .92, 1), (g * .25, 1., 1), (g - L * 1.25 if top else g - L * 1.3, .84, .7))]; o = from_data('tooth', [q for r in rows for q in r], [(j * 6 + i2, j * 6 + (i2 + 1) % 6, (j + 1) * 6 + (i2 + 1) % 6, (j + 1) * 6 + i2) for j in range(2) for i2 in range(6)] + [tuple(range(12, 18))]); o = outw(o); hi = dup(o); bevel(hi, .0012, 2, 25); tn = rnd.uniform(.8, 1.15); [paint(q, M['tooth'], lambda p, n, c=c, k=k: [tn * (1.25 - .55 * min(1, max(0, k * (p.z - c.z) / .010))) * f for f in (1, .96, .92)]) for q in (hi, o)]; A.pair(o, hi); rigid(o, 'head' if top else 'jaw'); out.append(o)
    out += mouth(x)
    # --- eyes: glowing balls, a bright ring round the pupil, heavy lids
    for s in (1, -1):
        m = lambda v: V((v[0] * s, v[1], v[2])); c, f, r = m(EYE), m(EF), m(EU); u = V((0, 0, 1)); vs, cols = [], []; R_ = [0, .13, .22, .32, .44, .55, .68, .82, .98, 1.25]; C_ = ['#E8FFFF', '#9DF6FF', '#16A9BE', '#22D3E6', '#35E6F0', '#14B2C6', '#0A7488', '#053F4D', '#021B25', '#01121A']; seg = 16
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
