"""Seekdeep's hide: pleats, veins, folds and scars cut into the skin of sd_body, its colours (the same function paints the preview and every texel of the atlas), and its weights."""
import sd_body as B
from sd_body import *
H3 = lambda h: np.array(hexc(h)); mix = lambda a, b, k: a + (b - a) * np.asarray(k)[:, None]
NPL = 9                                                                       # throat pleats on each side
def pleats(P):
    """1 in the bottom of a groove (wide, narrow), and how deep they run here. The lines follow the jaw from the chin back to the neck, like the staves of a barrel."""
    t = along(P); dz = P[:, 2] - AZ; tc = np.clip(t, 0, 1.1); a = np.arctan2(np.abs(P[:, 0]) / WID(tc), np.maximum(-dz, -.3) / BOT(tc)) / (math.pi / 2); u = a * NPL + .5 + .05 * vnoise(P, 4, 3) + .8 * ss(.55, 1.05, t) * a; i = np.round(u); d = np.abs(u - i); r = (np.sin(i * 127.1 + 3.3) * 43758.55) % 1.
    k = ss(.10 + .10 * a ** 2, .17 + .12 * a ** 2 + .05 * r, t) * ss(1.14, .98, t + .05 * r) * ss(-.012, -.034, P[:, 2] - bite(P)[0]) * ss(1.05, .93, a); return bell(d, .12), bell(d, .055), k
def side(c): return lambda s: [(s * x, y, z) for x, y, z in c]
# lines on the skin: (points, half width, height, kind). Points near the skin; they are laid onto it. Kinds: vein both sides, gash, crack, scar, fold
U = lambda t, o=0., f=0.: SH + (EL - SH) * t + UO * o + UF * f
def branch(pts, subs, w, h): return [(pts, w, h)] + [(s, w * .75, h * .8) for s in subs]
VEINS = []
for a in (branch([SH + (.10, -.09, .03), SH + (.12, -.07, -.03), SH + (.10, -.08, -.07), SH + (.06, -.12, -.09)], [[SH + (.12, -.07, -.03), SH + (.13, -.02, -.05), SH + (.13, .03, -.08)], [SH + (.10, -.08, -.07), SH + (.12, -.04, -.10)], [SH + (.02, -.13, -.02), SH + (.05, -.13, -.05), SH + (.10, -.08, -.07)]], .0042, .0042),
          branch([U(.40, .05, .09), U(.52, .03, .11), U(.60, .035, .11), U(.72, .0, .11), U(.86, .01, .09), U(.98, .0, .06)], [[U(.60, .035, .11), U(.66, .06, .08), U(.80, .07, .06)], [U(.52, .03, .11), U(.56, -.02, .11), U(.68, -.04, .09)]], .0046, .0048),
          branch([EL + (.03, -.07, .0), EL + (.06, -.06, -.06), EL + (.07, -.07, -.10)], [[EL + (.06, -.06, -.06), EL + (.09, -.02, -.07)]], .004, .004)): VEINS += a
VEINS = [([p + (p - SH - UA * ((p - SH) @ UA)) * .32 for p in map(np.asarray, v)], w * 1.15, h) for v, w, h in VEINS]                 # out to where the bigger arm has its skin
GASH = [(SH + (.088, -.050, .165)), SH + (.060, -.078, .115), SH + (.046, -.098, .088), SH + (.060, -.110, .045), SH + (.050, -.125, .0), SH + (.036, -.130, -.050)]
GASH = [np.asarray(p) + (np.asarray(p) - SH) * .24 + (.012, 0, .020) for p in GASH]
_rot = lambda p, a: SH + UA * ((p - SH) @ UA) + UO * (((p - SH) @ UO) * math.cos(a) + ((p - SH) @ UF) * math.sin(a)) + UF * (((p - SH) @ UF) * math.cos(a) - ((p - SH) @ UO) * math.sin(a)); GASH = [_rot(p, 30 * D2R) for p in GASH]          # turned a little outwards round the arm: that side faces the picture in his stance
EYC = EYE + EF * .02
CRACK = [EYC + (.0, .020, .014), EYC + (.004, .034, .018), EYC + (-.002, .032, .030), EYC + (-.004, .052, .040), EYC + (-.012, .060, .050), EYC + (-.016, .080, .066), EYC + (-.026, .084, .082), EYC + (-.040, .108, .098), EYC + (-.052, .112, .112)]
def hx(t, x, z): return (x, Y0 + t * HL, AZ + z)
HEADLINE = [hx(.455, .085, .125), hx(.45, .100, .105), hx(.428, .115, .09), hx(.43, .118, .075), hx(.385, .125, .052), hx(.37, .125, .035), hx(.375, .125, .018)]      # the crack from the steel patch down to the lip
CHESTLINE = [(-.155, -.25, 1.40), (-.150, -.25, 1.36), (-.160, -.25, 1.33), (-.148, -.25, 1.29), (-.150, -.25, 1.25)]
SCARS = [[(-.07, -.3, 1.300), (-.11, -.3, 1.275), (-.135, -.3, 1.235)], [(.10, -.3, 1.245), (.14, -.3, 1.262), (.17, -.3, 1.290)], [(-.02, -.3, 1.145), (-.065, -.3, 1.125)], [(.05, -.3, 1.06), (.09, -.3, 1.085), (.12, -.3, 1.09)], [(-.10, -.3, 1.05), (-.075, -.3, 1.01)], [(.055, -.3, 1.33), (.075, -.3, 1.315), (.068, -.3, 1.29)], [(-.03, FY - .02, FZ + .06), (-.03, FY + .03, FZ + .09), (-.03, FY + .07, FZ + .08)], [(.03, FY + .02, FZ + .13), (.03, FY + .05, FZ + .09), (.03, FY + .045, FZ + .05)], [(.03, FY + .08, FZ + .12), (.03, FY + .09, FZ + .07), (.03, FY + .11, FZ + .02)], [(.03, FY - .03, FZ + .09), (.03, FY + .0, FZ + .05)],
         [hx(.62, .03, .15), hx(.68, .08, .14), hx(.72, .11, .11), hx(.75, .13, .085)], [hx(.56, .02, .15), hx(.60, .05, .14), hx(.60, .09, .13)], [hx(.25, .10, .05), hx(.28, .11, .035)], [hx(.72, .17, .04), hx(.77, .17, .045)], [hx(.30, -.09, .08), hx(.40, -.11, .09)], [(.02, .60, 1.16), (.05, .62, 1.22)], [(-.20, .2, 1.32), (-.10, .25, 1.24)], [(.16, .24, 1.22), (.08, .25, 1.30), (.04, .25, 1.31)], [(-.1, .26, 1.14), (-.15, .22, 1.10)]]
_L = {}
def lay(pts, n=60, wob=0., seed=0):
    """Points put onto the bare skin, closely spaced."""
    q = np.array([tuple(p) for p in pts], float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; u = np.linspace(0, L[-1], max(6, int(L[-1] / .0012))); q = np.stack([np.interp(u, L, q[:, i]) for i in range(3)], 1)
    if wob: q = q + wob * np.stack([vnoise(q + i * 9.1, 70, seed + i) for i in range(3)], 1)
    for _ in range(8): d = B.field(q, True)['skin']; g = np.stack([(B.field(q + np.eye(3)[i] * .002, True)['skin'] - d) / .002 for i in range(3)], 1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-6); q = q - g * np.clip(d, -.05, .05)[:, None]
    return q
def tree(ls, key, wob=.0):
    """One search tree for a set of lines: nearest distance, half width there, place along the line 0..1."""
    if key not in _L: q = [lay(p, wob=wob, seed=i) for i, (p, *_r) in enumerate(ls)]; _L[key] = (cKDTree(np.concatenate(q)), np.concatenate([np.full(len(a), l[1]) for a, l in zip(q, ls)]), np.concatenate([np.linspace(0, 1, len(a)) for a in q]))
    return _L[key]
def line_d(P, ls, key, reach, wob=0., mirror=False):
    T, W, S = tree(ls, key, wob); d, i = T.query(half(P) if mirror else P, distance_upper_bound=reach, workers=2); ok = np.isfinite(d); i = np.where(ok, i, 0); return np.where(ok, d, 9.), W[i], S[i]
vein_d = lambda P: line_d(P, VEINS, 'vein', .02, .004, True); gash_d = lambda P: line_d(P, [(GASH, .0085)], 'gash', .05, .003); crack_d = lambda P: line_d(P, [(CRACK, .0022)], 'crack', .05); hl_d = lambda P: line_d(P, [(HEADLINE, .0016), (CHESTLINE, .0015)], 'hl', .02, .002); scar_d = lambda P: line_d(P, [(s, .0017) for s in SCARS], 'scar', .02, .004)
def body_bits(P, F):
    """Where things are: weights 0..1 per point for head, arm, tail, trunk."""
    k = .012; D = np.stack([F['tr'], F['ar'], F['hd'], np.minimum(F['tl'], 9), F['fi']], 1); S = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, .3) / k); S /= S.sum(1, keepdims=True); return S.T
def sculpt(o):
    """Displacement along the normal, in metres."""
    P, N = co(o), normals(o); F = B.field(P, True); tr, ar, hd, tl, fi = body_bits(P, F); x, y, z = half(P).T; t = along(P); d = np.zeros(len(P)); zm, g, _ = bite(P); dz = z - zm
    wd, nr, k = pleats(P); hk = np.maximum(hd, ss(.02, .0, F['hd'])); d += hk * k * (.0022 - .0098 * wd)                                                           # pleats: round staves, deep gaps
    bk = hk * ss(.80, .88, t) * ss(1.10, 1.0, t) * ss(-.16, -.10, z - AZ) * ss(.115, .07, z - AZ); fo = along(P) * HL + .25 * (z - AZ) ** 2 / .1 + .004 * vnoise(P, 18, 6); d -= bk * .0065 * np.abs(np.sin(fo * math.pi / .019)) ** 12          # upright folds behind the cheek
    u, v, w = eyeq(P); r = np.hypot(u / 1.25, (v - .16 * u) / .92) - .004; ey = ss(-.05, -.02, w) * hk
    for R_, h, s0 in ((.033, .0050, .0044), (.0390, -.0062, .0024), (.045, .0050, .0047), (.0510, -.0054, .0024), (.058, .0042, .005), (.065, -.0044, .0026)): d += ey * h * bell(r - R_ - .002 * vnoise(P, 40, 2), s0) * ss(.016, -.004, v) * ss(.066, .034, np.abs(u))
    for s0, a0 in ((.034, 1.), (.044, .7)): d -= ey * .0060 * a0 * bell(v - s0 * .95 + .30 * np.maximum(0, -u) - .10 * u, .0026) * ss(-.055, -.025, u) * ss(.045, .020, u)                                                       # creases over the lid
    for c0, a0 in ((.0, 1.), (.016, .6)): d -= ey * .0048 * a0 * bell((v - .034 - c0) + .55 * (u + .055), .0022) * ss(-.100, -.080, u) * ss(-.030, -.050, u)                                                              # frown lines in front of the eye
    bc = hk * ss(.47, .55, t) * ss(1.0, .86, t); d += bc * ss(.90, .72, t) * (.0036 * bell(dz - .0105, .0065) - .0066 * bell(dz, .0036))                                            # behind the lips the mouth runs on as a deep fold under the eye
    d -= hk * .0016 * bell(np.abs(dz) - np.maximum(g, 0) - .030, .004) * ss(.5, .3, t); sn = hk * ss(.45, .2, t) * (dz > .02); d += sn * .004 * bell(x - .045 - .10 * t, .012)                                        # the bony ridges of the snout
    b = np.minimum(vein_d(P)[0], 9); _, vw, vs = vein_d(P); d += (ar + .0) * .0046 * np.exp(-(b / vw) ** 2) * (1 - .4 * vs) * ss(-.02, .03, x - .20)
    gd, _, gs = gash_d(P); ta = np.clip(np.minimum(gs, 1 - gs) * 6, .25, 1); gw = .0062 * ta * (1 + .35 * vnoise(P, 90, 8)); d += .0022 * bell(gd - gw - .002, .0028) * ta - .0042 * ss(gw + .0015, gw - .0025, gd) * ta
    hd_, hw, _ = hl_d(P); d -= .0030 * bell(hd_, .0019); cd, cw, cs = crack_d(P); d -= .0025 * ss(.005, .001, cd)
    fr = ss(.25, .7, -N[:, 1]) * tr * ss(.02, .05, x) * ss(.235, .18, x) * ss(1.15, 1.19, z) * ss(1.36, 1.30, z); an = np.arctan2(z - 1.335, .30 - x); d += fr * .0022 * np.sin(an * 27 + 1.2 * vnoise(P, 14, 4)) * ss(.05, .12, np.hypot(z - 1.335, .30 - x))                     # fibres of the chest run together at the armpit
    d -= tr * ss(-.02, -.06, y) * (.0088 * bell(x - .088 - .01 * (z - 1.1), .0060) * ss(1.165, 1.14, z) + .0098 * ss(.095, .075, x) * (bell(z - 1.124 + .010 * np.cos(x * 30), .0050) + bell(z - 1.072 + .010 * np.cos(x * 30), .0050))); d -= tr * .0115 * bell(x, .0070) * ss(.9, .96, z) * ss(1.37, 1.30, z) * ss(.1, .5, -N[:, 1]); d -= tr * .011 * bell(x, .012) * ss(1.44, 1.36, z) * ss(.94, 1.0, z) * ss(.1, .5, N[:, 1])                          # breastbone, furrow of the spine
    nip = np.hypot(x - .168, (z - 1.205) * 1.1); d += tr * (y < -.05) * (.0034 * bell(nip, .0050) - .0016 * bell(nip - .009, .0022))
    sf = 1 - .75 * tr * ss(.0, .4, -N[:, 1]) - .5 * hk * k; d += sf * (.0011 * vnoise(P, 26, 5) + .0006 * vnoise(P, 60, 15)); set_co(o, P + N * d[:, None]); return o
PAL = [H3(h) for h in ('#265C8E', '#55A3C2', '#132A50', '#3C7BAE', '#BEC5C9', '#9C8F8A', '#8C6A62', '#8E6E5E', '#35E6F0')]
def look(P, N, px=.002):
    """Colour (linear), roughness and fine relief (metres) of the hide at points P with normals N. px = metres per texel."""
    DEEP, TEAL, NAVY, MID, PALE, SAND, SCAR, GASHC, CY = PAL; n = len(P); F = B.field(P, True); tr, ar, hd, tl, fi = body_bits(P, F); x, y, z = half(P).T; t = along(P); zm, g, _ = bite(P); dz = z - zm; hk = np.maximum(hd, ss(.02, .0, F['hd'])); px = np.broadcast_to(px, (n,)); h = np.zeros(n)
    big, mid, fine = fog(P, 9, 1), fog(P, 30, 2), fog(P, 95, 3, 2); st = fog(P * (1, 1, .35), 60, 7, 2)
    col = mix(np.tile(DEEP, (n, 1)), MID, ss(-.1, .7, mid) * .45); up = ss(-.1, .9, N[:, 2]); teal = np.clip(ss(-.35, .55, big + .35 * mid) * (.35 + .55 * ar + .25 * tl * up + .18 * hk), 0, 1); col = mix(col, TEAL, teal * .62); col = mix(col, NAVY, ss(.0, .62, -big + .5 * fine) * .66); col = mix(col, NAVY, ss(.2, -.8, N[:, 2]) * .45 * (1 - hk * .5)); col *= (1 + .10 * st + .10 * fine)[:, None]
    fl = ss(.50, .68, vnoise(P, 150, 7)) * ss(-.1, .4, mid); col = mix(col, H3('#6F93B0'), fl * .18); ru = ss(.42, .75, fog(P, 42, 19)) * (.5 + .5 * hk); col = mix(col, H3('#5B4A5E'), ru * .30)                                   # pale flecks, rusty violet patches
    fl_ = P + .010 * np.stack([fog(P, 12, 81), fog(P, 12, 82), fog(P, 12, 83)], 1); lg = np.where((ar > .5)[:, None], (1, 1, .16), (1, .16, 1)); s1, s2 = np.abs(vnoise(fl_ * lg, 75, 84)), np.abs(vnoise(fl_ * lg, 170, 85)); k1 = ss(.06, .0, s1) * ss(-.1, .5, vnoise(P, 24, 86)); k2 = ss(.10, .0, s2) * ss(.0, .6, vnoise(P, 30, 87)); col = mix(col, NAVY, k1 * .42); col = mix(col, H3('#6FA3BE'), k2 * .30)        # long fine streaks along the body, dark and pale
    col = mix(col, NAVY, hk * ss(.45, .9, N[:, 2]) * ss(-.3, .5, mid + .4 * big) * .38)                                                                                     # the crown is darker
    rough = .33 + .07 * big + .05 * fine + .05 * ru
    # --- the pale throat, chest, belly, inside of the arms and underside of the tail, with a torn edge
    E = PchipInterpolator([0, .08, .13, .19, .28, .46, .60, .70, .76, .82, .90, 1.0, 1.2], [-.100, -.100, -.076, -.056, -.034, -.018, -.030, -.054, -.046, -.044, -.076, -.108, -.13])(np.clip(t, 0, 1.2)); qh = AZ + E - z
    Xe = PchipInterpolator([.8, .9, 1.05, 1.13, 1.19, 1.27, 1.34, 1.40, 1.5], [.14, .145, .158, .180, .215, .222, .185, .130, .10])(np.clip(z, .8, 1.5)); qt = np.where(N[:, 1] < .15, Xe - x, -.1) - .25 * np.maximum(0, y + .02)
    q = half(P) - SH; al = q @ UA / np.linalg.norm(EL - SH); io = q @ UO; qa = (-io - .012 - .05 * np.abs(al - .7)) * 1. - .05 * ss(.35, .2, al) - .1 * ss(.95, 1.1, al)
    CT, RT = tailc(); dt, it = cKDTree(CT).query(P, workers=2); T = np.gradient(CT, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); un = np.stack([0 * T[:, 0], T[:, 2], -T[:, 1]], 1); ql = ((P - CT[it]) * un[it]).sum(1) - .25 * RT[it] - .5 * (x > .13)
    q = hk * qh + (1 - hk) * (tr * qt + ar * qa + tl * ql - fi * .1); rag = .022 * fog(P, 9, 11, 2) + .012 * vnoise(fl_ * (1, .5, 1) + (0, 0, 0), 38, 12) * ss(.0, .03, np.abs(q) + .02); edge = q + rag; sw_ = .016 * (1 - .55 * hk); pale = ss(-sw_, sw_, edge); pk = pale * (1 - .55 * ar)
    pc = mix(np.tile(PALE, (n, 1)), SAND, ss(-.1, .8, fog(P, 8, 14)) * .26) * (1 + .03 * fine + .05 * big)[:, None]; pc = mix(pc, H3('#8FA9BF'), ss(.1, .8, big + .5 * ss(.05, .0, q)) * .30); col = mix(col, pc, pk); rough += (.47 + .07 * fine - .16 * ss(.15, .55, vnoise(P * (1, 1, .3), 55, 91)) - rough) * pk
    fo_ = np.clip((.016 - B.trunk(P + N * .016) + B.trunk(P)) / .016, 0, 1) * tr; fo_ = ss(.05, .62, fo_); col = mix(col, H3('#4C6279'), fo_ * pk * .80); col = mix(col, NAVY, fo_ * (1 - pk) * .5)
    bd_ = P + .012 * np.stack([vnoise(P, 15, 92 + i) for i in range(3)], 1); wl = np.abs(vnoise(bd_ * (.55, 1, 1.9), 62, 95)); wf = np.abs(vnoise(bd_ * (.7, 1, 2.2), 150, 96)); wr = (ss(.075, .0, wl) * ss(-.25, .25, vnoise(P, 16, 97)) + .55 * ss(.12, .0, wf)) * tr * pk; h -= .00062 * wr; col = mix(col, H3('#667C93'), np.clip(wr, 0, 1) * .50)
    wd, nr, k = pleats(P); k = k * hk; col = mix(col, mix(H3('#3A3F4C')[None] * np.ones((n, 1)), NAVY, 1 - pale), np.clip(wd * .30 + nr * .70, 0, 1) * k * .88); h -= .0012 * nr * k
    cr = lambda sc, s, a=(1, 1, 1): np.abs(vnoise(P * np.array(a) + .02 * mid[:, None], sc, s)); w1, w2 = ss(.10, .0, cr(40, 21, (1, 1, 2.2))), ss(.12, .0, cr(100, 22, (1.5, 1.5, 1))); sm_ = 1 - .65 * pale; h += sm_ * (.00030 * (mid * .8 + .4 * fine) - .00050 * w1 - .00014 * w2); col *= (1 - sm_ * (.18 * w1 + .10 * w2))[:, None]; rough += .05 * w1
    po = ss(.55, .75, vnoise(P, 320, 24)); h -= .00008 * po; col *= (1 - .10 * po)[:, None]
    # --- veins, gash, cracks, scars
    vd, vw, vs = vein_d(P); ve = np.exp(-(vd / (vw * 1.1)) ** 2) * ar; col = mix(col, H3('#6FBBCB'), ve * .58); col = mix(col, NAVY, np.exp(-((vd - vw * 2.1) / .0026) ** 2) * ar * .30)
    gd, _, gs = gash_d(P); ta = np.clip(np.minimum(gs, 1 - gs) * 6, .25, 1); gw = .0062 * ta * (1 + .35 * vnoise(P, 90, 8)); gi = ss(gw + .0008, gw - .0012, gd); col = mix(col, GASHC * (1 + .35 * fine + .25 * vnoise(P, 260, 9))[:, None], gi); col = mix(col, H3('#3A2A30'), np.exp(-((gd - gw) / .0016) ** 2) * .75 * (gd < .03)); col = mix(col, TEAL * 1.2, np.exp(-((gd - gw - .004) / .003) ** 2) * .5 * (gd < .03)); rough += (.62 - rough) * gi; h += gi * .0006 * vnoise(P, 200, 10)
    hd_, hw, _ = hl_d(P); hl = np.exp(-(hd_ / .0016) ** 2); col = mix(col, np.where((tr > .5)[:, None], H3('#5A6475'), H3('#0B1222')), hl * .92); col = mix(col, H3('#DDE6EE'), np.exp(-((hd_ - .0028) / .0014) ** 2) * (tr > .5) * .8)
    sd_, sw, ss_ = scar_d(P); sc = np.exp(-(sd_ / (sw * np.clip(np.minimum(ss_, 1 - ss_) * 5, .3, 1))) ** 2); col = mix(col, H3('#B58C86'), sc * .8); col = mix(col, NAVY, np.exp(-((sd_ - .004) / .002) ** 2) * .35); h += .0006 * sc
    cd, cw, cs = crack_d(P); col = mix(col, CY * .6, np.exp(-(cd / .010) ** 2) * .42); col = mix(col, H3('#06222C'), ss(.0040, .0022, cd) * .9)
    # --- lips, mouth, eye, blowhole
    u, v, w = eyeq(P); ez = np.linalg.norm(half(P) - EYE, axis=1); dep = -F['hd']; gg = np.maximum(g, 0); ins = ss(.006, .014, dep) * (np.abs(dz) < .06) * (t < .58) * (ez > .05) * (t > 0); lip = np.exp(-(np.maximum(0, np.abs(dz) - gg - .002) / .0042) ** 4) * ss(.95, .88, t) * (1 - ins) * hk; col = mix(col, H3('#0C1428'), lip * (.85 - .62 * ss(.60, .72, t))); rough += (.26 - rough) * lip
    gum = mix(np.tile(H3('#7A4038'), (n, 1)), H3('#5C2F36'), ss(.022, .045, dep)); gum = mix(gum, H3('#33161C'), ss(.045, .09, dep)) * (1 + .22 * mid)[:, None]; col = mix(col, gum, ins); rough += (.26 - rough) * ins; h *= 1 - .7 * ins
    r = np.hypot(u / 1.25, (v - .16 * u) / .92) / 1.12; ey = ss(-.05, -.02, w) * hk; col = mix(col, NAVY * .55, ss(.040, .024, r) * ey * .78); col = mix(col, CY * .35, np.exp(-((r - .022) / .006) ** 2) * ey * .14); rough += (.24 - rough) * ss(.055, .03, r) * ey
    b = half(P) - (0, Y0 + .37 * HL, AZ + .135); br = np.hypot(b[:, 0] / .0165, b[:, 1] / .028); col = mix(col, H3('#05070C'), ss(1.02, .85, br) * hk * (z > AZ + .05)); col = mix(col, H3('#6FA0BC'), np.exp(-((br - 1.25) / .16) ** 2) * hk * (z > AZ + .09) * .35)
    return np.clip(col, .004, .60), np.clip(rough, .2, .8), h
def weights(o, J, rig):
    """Out of the same fields. o is still at standard height."""
    P = co(o); F = B.field(P, True); x, y, z = P.T; L = x > 0; names = [b.name for b in rig.data.bones]; ix = {n: i for i, n in enumerate(names)}; out = np.zeros((len(P), len(names))); Q = half(P); soft = .020
    D = np.stack([F['tr'], F['ar'] - .006, F['tl'], F['hd'] + .004, F['fi']], 1); S = np.exp(-np.clip(D - D.min(1, keepdims=True), 0, .4) / soft); S /= S.sum(1, keepdims=True); st = lambda a, b, w: ss(-w, w, (Q - np.array(b)) @ unit(np.array(b) - np.array(a)))
    def put(n, w, side=None):
        if side: out[:, ix[n + '.L']] += w * L; out[:, ix[n + '.R']] += w * ~L
        else: out[:, ix[n]] += w
    kz = [.95, 1.07, 1.22, 1.50]; T = S[:, 0]; b = [np.interp(z + .15 * np.maximum(0, y), kz, np.eye(4)[i]) for i in range(4)]; [put(n, T * q) for n, q in zip(('hips', 'spine', 'chest', 'neck'), b)]; put('neck', S[:, 4])
    a = S[:, 1]; cl = ss(-.085, .035, (Q - SH) @ UA + .25 * ((Q - SH) @ UO)); ua, fa = st(SH, EL, .045), st(EL, WR, .03); put('clav', a * (1 - cl) * .7, 1); put('chest', a * (1 - cl) * .3); put('uarm', a * cl * (1 - ua), 1); put('farm', a * cl * ua * (1 - fa), 1); put('hand', a * cl * ua * fa, 1)
    C, _ = tailc(); d, i = cKDTree(C).query(P); tt = np.clip(i / 50 * 5 - .5, -.5, 4); bl = ss(.14, .27, y); put('hips', S[:, 2] * (1 - bl))
    for k in range(5): put(f'tail{k}', S[:, 2] * bl * (np.clip(1 - np.abs(tt - k), 0, 1) if k else np.clip(1 - tt, 0, 1)))
    h = S[:, 3]; nb = ss(.84, 1.02, along(P)); put('head', h * (1 - nb)); put('neck', h * nb)
    zm, g, t = bite(P); w = np.interp(t, [0, .33, .41, .50, .62, .90], [.0012, .0012, .012, .024, .034, .050]); jw = ss(-w, w, zm - z) * np.interp(t, [0, .60, .78, .96], [1, 1, .55, 0]) * S[:, 3] * ss(.03, .0, np.maximum(F['hd'], 0) * 1.); out *= (1 - jw)[:, None]; put('jaw', jw)
    for s in (1, -1): q = np.linalg.norm((P - (EYE * (s, 1, 1) + (0, -.005, .032))) / (1, 1, .8), axis=1); w = .55 * ss(.045, .010, q) * (z > EYE[2] + .016); out *= (1 - w)[:, None]; put('browL0' if s > 0 else 'browR0', w)
    bw = .35 * bell(np.linalg.norm((P - (0, -.16, 1.03)) / (.14, .10, .08), axis=1), 1) * (S[:, 0] > .5); out *= (1 - bw)[:, None]; put('belly', bw)
    e = graph(o); nz = (g > .0005) & (np.abs(z - zm) < .03) & (t < .37) & (F['hd'] < .02); blend = np.where(nz, 0., 1.)[:, None]; n = len(P); deg = np.bincount(e.ravel(), minlength=n)[:, None] + 1
    for _ in range(4): A = out.copy(); np.add.at(A, e[:, 0], out[e[:, 1]]); np.add.at(A, e[:, 1], out[e[:, 0]]); out = out + (A / deg - out) * blend
    for s in ('.L', '.R'):                                                     # where trunk and arm share the skin, the common part goes to a bone between the two
        c, k, u, h = ix['clav' + s], ix['chest'], ix['uarm' + s], ix['clavh' + s]; m = np.minimum(out[:, c] + out[:, k], out[:, u]); a = np.minimum(m, out[:, c]); out[:, c] -= a; out[:, k] -= m - a; out[:, u] -= m; out[:, h] += 2 * m
    use = out.max(0) > .01; return set_weights(o, [n for n, u in zip(names, use) if u], out[:, use])
