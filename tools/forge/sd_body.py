"""Seekdeep's body: one skin from waist to crown, blended from muscles (fields of distance), with a humpback's head, a hooked fin and a tail. Everything here is at standard height (see sd_kit.low)."""
from sd_kit import *
from scipy.interpolate import PchipInterpolator
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
def oell(P, c, A, r, e=2.):
    """ell() along its own three axes A (rows)."""
    return ell((P - np.asarray(c)) @ np.asarray(A).T, (0, 0, 0), r, e)
def half(P): return np.stack([np.abs(P[:, 0]), P[:, 1], P[:, 2]], 1)
def seg(P, pts):
    """Distance to a broken line, and how far along it (0..1)."""
    L = np.array([tuple(p) for p in pts]); d = np.full(len(P), 9.); t = np.zeros(len(P)); n = len(L) - 1
    for i in range(n): a, b = L[i], L[i + 1] - L[i]; u = np.clip((P - a) @ b / (b @ b), 0, 1); q = np.linalg.norm(P - a - u[:, None] * b, axis=1); m = q < d; d[m] = q[m]; t[m] = (i + u[m]) / n
    return d, t
SH, EL, WR = [np.array(JT[k]) for k in ('shoulder', 'elbow', 'wrist')]
UA = unit(EL - SH); UF = unit(np.array((0, -1., 0)) + UA * UA[1]); UO = np.cross(UF, UA); UO = UO if UO[0] > 0 else -UO                                            # upper arm: along, forward, outward
FA = unit(WR - EL); FF = unit(np.array((0, -1., 0)) + FA * FA[1]); FO = np.cross(FF, FA); FO = FO if FO[0] > 0 else -FO; UAX, FAX = np.stack([UO, UF, UA]), np.stack([FO, FF, FA])
TAIL = [(0, .12, .98), (0, .27, .93), (0, .42, .96), (0, .55, 1.08), (0, .63, 1.25), (0, .66, 1.42)]
# ---------------------------------------------------------------- the head: cross sections from the snout (t 0) to the nape (t 1)
Y0, HL, AZ = -.460, .505, 1.43
_t = [0, .012, .035, .08, .15, .23, .32, .42, .52, .64, .78, .90, 1.0, 1.15]
TOP = PchipInterpolator(_t, [.0, .022, .037, .052, .074, .097, .118, .130, .136, .140, .142, .138, .130, .10]); BOT = PchipInterpolator(_t, [.0, .016, .030, .046, .072, .098, .122, .144, .160, .168, .166, .154, .134, .10]); WID = PchipInterpolator(_t, [.0, .030, .050, .068, .086, .104, .122, .138, .150, .160, .166, .164, .158, .13])
BITE = PchipInterpolator([0, .1, .2, .33, .45, .53, .60, .67, .73, .79, .86, .95, 1.2], [.000, .001, .006, .018, .0205, .010, -.018, -.046, -.056, -.046, -.038, -.050, -.08]); GAP = PchipInterpolator([0, .1, .30, .38, .46, .56, 1.2], [.0044, .0048, .0040, .0016, -.003, -.008, -.03])
EYT, EYAW, ER = .600, 66 * D2R, .0325; EF, EU = np.array((math.sin(EYAW), -math.cos(EYAW), 0)), np.array((math.cos(EYAW), math.sin(EYAW), 0)); EYE = np.array((.15, Y0 + EYT * HL, AZ + .012))   # EF looks out of the eye, EU runs along its slit towards the back
def along(P): return (P[:, 1] - Y0) / HL
def sect(P, o=0.):
    t = np.clip(along(P) + o, 0, 1.15); dz = P[:, 2] - AZ; up = dz > 0; h = np.where(up, TOP(t), BOT(t)) + 1e-5; w = WID(t) * (1 + .05 * bell(dz + .06, .05) * ss(.3, .6, t)) + 1e-5; e = np.where(up, 2.15, 2.25); return ((np.abs(P[:, 0]) / w + 1e-6) ** e + (np.abs(dz) / h + 1e-6) ** e) ** (1 / e), w, h, e, dz, t
def skull(P):
    n, w, h, e, dz, t = sect(P); gx = n ** (1 - e) * (np.abs(P[:, 0]) / w + 1e-6) ** (e - 1) / w; gz = n ** (1 - e) * (np.abs(dz) / h + 1e-6) ** (e - 1) / h; n1 = sect(P, .004)[0]; n0 = sect(P, -.004)[0]; gr = np.hypot(gx, gz); gy = np.minimum(np.abs(n1 - n0) / (.008 * HL), 1.3 * gr); d = (n - 1) / np.maximum(np.hypot(gr, gy), 1. / .2)
    d = np.maximum(d, (Y0 - P[:, 1]) * .9); d = np.maximum(d, P[:, 1] - Y0 - 1.13 * HL); Q = half(P)
    Ab = np.stack([EF, unit(EU + (0, 0, .30)), unit(np.array((0, 0, 1.)) - .30 * EU)]); d = smin(d, oell(Q, EYE + (-.010, -.006, .044), Ab, (.040, .074, .023), 2.), .018); d = smin(d, ell(Q, EYE + (-.010, .012, -.032), (.022, .046, .015), 2.), .022)     # brow and the bag under the eye
    d = smin(d, ell(Q, (0, Y0 + .37 * HL, AZ + .117), (.040, .050, .014), 2.), .03); return d                                                                          # the raised lip round the blowhole
# the hollow of the mouth: a flat arch from behind the teeth back into a round throat. Half its width, its middle, and how far roof and floor stand from the middle
MT0, MT1 = .034, .68
MW = PchipInterpolator([.034, .06, .10, .16, .23, .32, .40, .44, .49, .54, .62, .68], [.033, .046, .057, .073, .0885, .1055, .1185, .121, .098, .062, .042, .034]); MC = PchipInterpolator([0, .1, .2, .33, .42, .50, .60, .68], [.000, .001, .006, .018, .019, .012, .006, .004])
MU = PchipInterpolator([.034, .06, .10, .16, .25, .36, .46, .56, .68], [.005, .011, .018, .025, .033, .038, .038, .034, .026]); ML = PchipInterpolator([.034, .06, .10, .16, .25, .36, .46, .56, .68], [.006, .014, .021, .027, .031, .033, .032, .028, .024])
def hollow(P):
    """Below 0 inside the hollow (metres, roughly)."""
    t = along(P); q = np.clip(t, MT0, MT1); u = np.clip(np.abs(P[:, 0]) / MW(q), 0, 1); z = P[:, 2] - AZ - MC(q); v = np.where(z > 0, z - MU(q) * arch(u, q), -z - ML(q) * arch(u, q, 0)) - .005; return np.maximum(np.maximum(v, np.abs(P[:, 0]) - MW(q)), np.maximum(MT0 - t, t - MT1 - .055) * HL)
def arch(u, t, top=1): e = (3.6 if top else 5.2) - (1.4 if top else 3.) * ss(.40, .58, t); return .10 * ss(.50, .40, t) + (1 - .10 * ss(.50, .40, t)) * np.sqrt(np.clip(1 - u ** e, 0, 1))
def bite(P): t = along(P); return AZ + BITE(np.clip(t, 0, 1.2)), GAP(np.clip(t, 0, 1.2)), t
def trunk(P):
    Q = half(P); x, y, z = Q.T; y = y - .005; Z = [.78, .86, .94, 1.0, 1.06, 1.13, 1.20, 1.28, 1.35, 1.42, 1.48, 1.56]; X = [.17, .188, .192, .192, .196, .214, .242, .252, .240, .195, .14, .06]; F = [.13, .150, .150, .146, .148, .160, .172, .172, .150, .115, .08, .03]; B = [.13, .150, .146, .140, .140, .152, .168, .182, .188, .185, .165, .08]
    g = lambda q: PchipInterpolator(Z, q)(np.clip(z, Z[0], Z[-1])); a, b = g(X), np.where(y < 0, g(F), g(B)); e = 2.2; q0, q1 = x / a + 1e-6, np.abs(y) / b + 1e-6; n = (q0 ** e + q1 ** e) ** (1 / e); d = (n - 1) / np.maximum(n ** (1 - e) * np.hypot(q0 ** (e - 1) / a, q1 ** (e - 1) / b), 1e-6); d = np.maximum(d, np.maximum(Z[0] - z, z - Z[-1]))
    d = smin(d, ell(Q, (.198, .066, 1.240), (.088, .108, .165), 2.), .045)                                                                                        # lats
    d = smin(d, ell(Q, (.0, .075, 1.455), (.165, .125, .125), 2.1), .06); d = smin(d, cap(Q, (.05, .05, 1.505), (.240, .03, 1.420), .078, .078), .05)                # hump of the nape, trapezius
    d = smin(d, ell(Q, (.110, .135, 1.335), (.098, .065, .098), 2.), .03); d = smin(d, ell(Q, (.046, .128, 1.09), (.036, .036, .17), 2.), .025)                      # shoulder blade, long muscles of the back
    A = np.stack([unit((.94, .10, .32)), unit((-.05, -.98, .18)), unit((-.3, .15, .94))]); d = smin(d, oell(Q, (.130, -.116, 1.254), A, (.156, .098, .110), 2.4), .007)   # chest
    for i, zc in enumerate((1.148, 1.098, 1.046, .99)): d = smin(d, ell(Q, (.044, -.146 + .002 * i, zc), (.047, .032, .0270), 2.5), .008)                                 # six-pack
    for i in range(4): c = np.array((.172 - .006 * i, -.082 + .012 * i, 1.172 - .047 * i)); A = np.stack([unit((.62, .78, .1)), unit((.2, -.55, .8)), unit((.75, -.55, -.5))]); d = smin(d, oell(Q, c, A, (.018, .021, .048), 2.), .012)     # the saw muscles over the ribs
    for i, zc in enumerate((1.098, 1.035, .975)): d = smin(d, ell(Q, (.118, -.112, zc), (.034, .030, .033), 2.), .018)
    return d
def arms(P):
    Q = half(P); U = lambda t, o=0., f=0.: SH + (EL - SH) * t + UO * o + UF * f; Wf = lambda t, o=0., f=0.: EL + (WR - EL) * t + FO * o + FF * f
    d = cap(Q, SH, EL, .108, .070); d = smin(d, ell(Q, SH + (.046, .010, .020), (.146, .138, .148), 2.05), .03)
    for c, r in ((SH + (.046, -.090, .010), (.098, .076, .142)), (SH + (.122, .0, .004), (.070, .084, .146)), (SH + (.034, .096, .012), (.096, .072, .132))): d = smin(d, ell(Q, c, r, 2.), .014)     # the three heads of the shoulder
    d = smin(d, oell(Q, U(.64, .004, .064), UAX, (.088, .084, .122), 2.05), .012); d = smin(d, oell(Q, U(.56, .050, -.050), UAX, (.074, .074, .134), 2.), .014); d = smin(d, oell(Q, U(.62, -.034, -.054), UAX, (.066, .066, .122), 2.), .014); d = smin(d, oell(Q, U(.78, .070, .012), UAX, (.040, .042, .078), 2.), .016)     # biceps, triceps, the one between
    d = smin(d, cap(Q, EL, WR, .064, .052), .03); d = smin(d, oell(Q, Wf(.26, .030, .018), FAX, (.046, .048, .105), 2.), .018); d = smin(d, oell(Q, Wf(.34, -.022, .0), FAX, (.046, .054, .120), 2.), .018); return d
def tailc(): C = np.array([tuple(p) for p in spline([V(p) for p in TAIL], 51)]); return C, np.interp(np.linspace(0, 1, 51), [0, .18, .4, .62, .82, 1], [.140, .136, .118, .092, .062, .040])
SPAN = .30
def tail(P):
    out = np.full(len(P), .5); m = P[:, 1] > .02; Q = P[m] * [1.12, 1, 1]; C, R = tailc(); d = None
    for i in range(50): e = cap(Q, C[i], C[i + 1], R[i], R[i + 1]); d = e if d is None else np.minimum(d, e)
    f = unit(C[-1] - C[-5]); up = np.array((0, -f[2], f[1])); q = P[m] - C[-1]; x = np.abs(q[:, 0]); t = np.clip(x / SPAN, 0, 1); w = q @ f; h = q @ up - .07 * t ** 1.8                                                   # flukes: a broad swept crescent, tips drooping back, ragged behind
    L = -.085 + .215 * t ** 1.35; T = .030 + .085 * ss(0, .30, t) + .012 * t + .060 * t ** 3 - .010 * np.abs(np.sin(x * 52 + .6 * np.sin(x * 23))) * ss(.06, .16, t) - .016 * bell(x - .155, .007) - .010 * bell(x - .225, .005); mid, hf = (L + T) / 2, np.maximum((T - L) / 2, .004)
    c = (w - mid) / hf; th = np.maximum((.020 - .012 * t) * np.sqrt(np.clip(1 - np.abs(c) ** 2.4, 0, 1)), .0045); o = np.maximum(np.maximum(np.abs(w - mid) - hf, 0), np.maximum(x - SPAN, 0)); fl = np.where(o > 0, np.hypot(o, np.maximum(np.abs(h) - .0045, 0)) - .001, np.abs(h) - th) * .85
    d = smin(d / 1.10, fl, .035); i = 21; f = unit(C[i + 2] - C[i - 2]); up = np.array((0, -f[2], f[1])); q = P[m] - C[i]; w, h, x = q @ f, q @ up - R[i] + .020, np.abs(q[:, 0]); t = np.clip(h / .075, 0, 1); L = -.085 + .105 * t ** 1.1; T = .030 - .016 * np.sin(t * math.pi) + .012 * t; mid, hf = (L + T) / 2, np.maximum((T - L) / 2, .003)     # the second fin, small, hooked
    c = (w - mid) / hf; th = np.maximum((.016 - .011 * t) * np.sqrt(np.clip(1 - np.abs(c) ** 2.2, 0, 1)), .003); o = np.maximum(np.maximum(np.abs(w - mid) - hf, 0), np.maximum(h - .075, 0)); fl = np.where(o > 0, np.hypot(o, np.maximum(x - .003, 0)) - .001, x - th) * .85; d = smin(d, np.where(h < -.03, .2, fl), .020); out[m] = d; return out
FY, FZ, FH = .088, 1.590, .180
def fin(P):
    """Tall, hooked backwards, two nicks in the rear edge."""
    q = P - [0, FY, FZ]; x, w, h = np.abs(q[:, 0]), q[:, 1], q[:, 2]; t = np.clip(h / FH, 0, 1); L = -.135 + .290 * t ** 1.05 - .040 * np.sin(t * math.pi); T = .135 - .046 * np.sin(np.clip(t * 1.05, 0, 1) * math.pi) + .055 * t ** 3 - .011 * bell(h - .098, .005) - .008 * bell(h - .125, .004); mid, hf = (L + T) / 2, np.maximum((T - L) / 2, .004)
    c = (w - mid) / hf; th = np.maximum((.034 - .024 * t) * np.sqrt(np.clip(1 - np.abs(c) ** 2.2, 0, 1)), .0042); o = np.maximum(np.maximum(np.abs(w - mid) - hf, 0), np.maximum(h - FH, 0)); d = np.where(o > 0, np.hypot(o, np.maximum(x - .0042, 0)) - .001, x - th) * .85; return np.where(h < -.06, .2, d)
def eyeq(P): Q = half(P) - EYE; return Q @ EU, Q[:, 2], Q @ EF                                                                                                                    # along the slit, up, outwards
def field(P, full=False):
    tr, ar, hd, tl, fi = trunk(P), arms(P), skull(P), tail(P), fin(P); b = smin(tr, ar, .022); b = smin(b, tl, .05); b = smin(b, fi, .035); nk = b; b = smin(b, hd, .030)
    if full: return dict(tr=tr, ar=ar, hd=hd, tl=tl, fi=fi, nk=nk, skin=b)
    zm, g, t = bite(P); dz = P[:, 2] - zm; dep = -hd; near = np.exp(-(np.maximum(0, dep) / .03) ** 2) * ss(.97, .84, t) * (t < 1)
    b = b - (.0060 * bell(dz - np.maximum(g, 0) - .012, .010) + .0048 * bell(dz + np.maximum(g, 0) + .012, .011)) * near + .0075 * bell(dz - .1 * g, .0040) * near * ss(.36, .46, t)   # rolled lips, and a sharp crease where they are shut
    G = np.where(g > 0, g + .016 * ss(.020, .045, dep) * ss(.44, .30, t), g); cav = np.maximum(np.abs(dz) - G, dep - .11); b = smax(b, -np.where(t > .5, .1, cav), .004); m = dep > .008; w = np.full(len(P), .1); w[m] = hollow(P[m]); b = smax(b, -w, .003)
    u, v, w = eyeq(P); b = smin(b, np.linalg.norm(half(P) - EYE, axis=1) - ER - .0050, .010); v = v - .16 * u; sk = (np.sqrt((u / .0270) ** 2 + (v / np.where(v > 0, .0140, .0150)) ** 2 + (w / .055) ** 2) - 1) * .012; b = smax(b, -sk, .004)
    q = half(P) - (0, Y0 + .37 * HL, AZ + .135); bh = (np.sqrt((q[:, 0] / .0165) ** 2 + (q[:, 1] / .028) ** 2 + (q[:, 2] / .040) ** 2) - 1) * .016; return smax(b, -bh, .006)                # eye holes, blowhole
def mesh(h=.0045):
    """The fused skin: fine blocks only where a coarse look says the surface runs."""
    k = 5; H = h * k; lo, hi = np.array((0, -.49, .80 - 3 * H)), np.array((.66, .84, 1.78))       # the underside of the tail reaches down to .795
    nc = np.ceil((hi - lo) / H).astype(int); g = np.stack(np.meshgrid(*[np.arange(n + 1) for n in nc], indexing='ij'), -1).reshape(-1, 3); Dc = field(lo + g * H).reshape(nc + 1)
    full = np.repeat(np.repeat(np.repeat(Dc[:-1, :-1, :-1], k, 0), k, 1), k, 2).astype(np.float32); mn = Dc[:-1, :-1, :-1].copy(); mx = mn.copy()
    for o in np.ndindex(2, 2, 2): q = Dc[tuple(slice(o[i], nc[i] + o[i]) for i in range(3))]; mn = np.minimum(mn, q); mx = np.maximum(mx, q)
    r = max(.026, H * 1.0); z = np.argwhere((mn < r) & (mx > -r)); off = np.stack(np.meshgrid(*[np.arange(k)] * 3, indexing='ij'), -1).reshape(-1, 3); q = (z[:, None] * k + off).reshape(-1, 3)
    for i in range(0, len(q), 400000): b = q[i:i + 400000]; full[tuple(b.T)] = field(lo + b * h)
    full = np.concatenate([full[:0:-1], full], 0); P, F = net(full, np.array((-(len(full) // 2) * h, lo[1], lo[2])), h); print('skin', len(P), 'points from', len(q), 'samples'); return P, F
def settle():
    """Puts the eyeball where a third of it looks out of the face."""
    s = np.linspace(-.08, .08, 600); d = skull(EYE + s[:, None] * EF); k = s[np.argmax(d > -.0250)]; EYE[:] = EYE + EF * k; print('eye', EYE.round(4), 'moved', round(float(k), 4))
settle()
