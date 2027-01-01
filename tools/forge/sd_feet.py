"""Seekdeep's feet: big blue animal feet, three thick ridged toes in front with long curved horn claws, a short heel. In final height (the feet stand on the floor)."""
import sd_skin as K
from sd_body import *
AN, BA, TO = [np.array(J[k]) for k in ('ankle', 'ball', 'toe')]
DIR = unit((TO - AN) * (1, 1, 0)); SD = np.array((-DIR[1], DIR[0], 0)); SD = SD if SD[0] > 0 else -SD      # along the foot, and towards the little toe
H3 = lambda h: np.array(hexc(h)); at = lambda f, s, z: np.array((AN[0], AN[1], 0)) + DIR * f + SD * s + np.array((0, 0, z))
TOES = [(-.062, -.13), (.002, .0), (.064, .15)]                                # across, splay
def toe(i): s, a = TOES[i]; d = unit(DIR + SD * a); L = (.190, .207, .184)[i]; return [at(.07, s * .55, .078), at(.07, s * .55, .078) * .35 + (at(0, s, .066) + d * L * .62) * .65, at(0, s, .055) + d * L * .80, at(0, s, .036) + d * L], d
def field(P):
    d = cap(P, at(0, 0, .17), at(.0, 0, .075), .060, .064); d = smin(d, ell((P - at(.07, 0, .050)) @ np.stack([DIR, SD, (0, 0, 1)]).T, (0, 0, 0), (.108, .080, .054), 2.3), .05); d = smin(d, ell((P - at(-.045, 0, .040)) @ np.stack([DIR, SD, (0, 0, 1)]).T, (0, 0, 0), (.055, .052, .042), 2.2), .04)
    for i in range(3): q, _ = toe(i); t = np.minimum(np.minimum(cap(P, q[0], q[1], .040, .039), cap(P, q[1], q[2], .039, .042)), cap(P, q[2], q[3], .042, .037)); d = smin(d, t, .020)
    return smax(d, -(P[:, 2] - .004), .012)
def claw(x, i):
    q, d = toe(i); a = V(q[3]); d = V(d); z = V((0, 0, 1)); pts = [a - d * .012 + z * .006, a + d * .018 + z * .012, a + d * .038 + z * .004, a + d * .052 - z * .014, a + d * .060 - z * .030]; r = [.0250, .0240, .0180, .0100, .0018]; o = tube('claw', spline(pts, 7), list(np.interp(np.linspace(0, 1, 7), np.linspace(0, 1, 5), r)), 9); hi = tube('claw', spline(pts, 40), list(np.interp(np.linspace(0, 1, 40), np.linspace(0, 1, 5), r)), 32)
    displace(hi, lambda p, n: .0006 * math.sin(14 * math.atan2((p - a).dot(V(SD)), (p - a).z + .01)) + .0010 * fbm(V((p.x, p.y, p.z * 1.0)), 90)); L = .07
    for k in (o, hi): outw(k); paint(k, x.M['horn'], lambda p, n: [(.62 + .75 * min(1, max(0, (p - a).dot(d) / L)) ** .8 + .30 * fbm(V((p.dot(V(SD)) * 9, p.z * 9, (p - a).dot(d))), 20)) * c for c in (1, .97, .90)])
    hi.hide_render = True; o['hi'] = hi.name; rigid(o, 'toe.L'); return o
def build(x):
    x.M['horn'] = material('claw_enamel', hexc('#565045'), .38); bake.SURFACES['claw_enamel'] = dict(noise=[(60, .1, .12, .1), (240, .2, .12, .1)], dip=.3, wear=.3); h = .0045 if sd_fine() < .006 else .007; lo, hi = np.array((AN[0] - .16, AN[1] - .36, -.02)), np.array((AN[0] + .20, AN[1] + .13, .24)); n = np.ceil((hi - lo) / h).astype(int); g = np.stack(np.meshgrid(*[np.arange(k + 1) for k in n], indexing='ij'), -1).reshape(-1, 3); P, Q = net(field(lo + g * h).reshape(n + 1).astype(np.float32), lo, h); o = quick('foot_hi', P, Q); P, N = co(o), normals(o)
    f = (P - at(0, 0, 0)) @ DIR; top = ss(.1, .6, N[:, 2]); d = np.zeros(len(P))
    for i in range(3):
        q, di = toe(i); e, t = seg(P, q); s = np.linalg.norm(q[3] - q[0]) * t; d += ss(.062, .040, e) * ss(.06, .10, f) * (.0045 * np.abs(np.sin(s * math.pi / .0215 + .5 * i)) ** .6 - .003) * ss(-.2, .5, N[:, 2])           # thick ridges across the toes
        d += .0035 * bell(e - .034, .006) * ss(.95, .99, t) * 0
    d -= .0035 * bell((f - .030) - .6 * (P[:, 2] - .12), .004) * ss(.06, .09, P[:, 2]) + .003 * bell((f - .012) - .6 * (P[:, 2] - .12), .004) * ss(.06, .09, P[:, 2]); d += .0011 * vnoise(P, 34, 5) + .0006 * vnoise(P, 90, 6); set_co(o, P + N * d[:, None])
    P, N = co(o), normals(o); m, f2 = fog(P, 24, 3), fog(P, 90, 5, 2); c = np.tile(H3('#1B3A69'), (len(P), 1)); c = K.mix(c, H3('#33618F'), ss(.3, .95, N[:, 2]) * (.45 + .3 * m)); c = K.mix(c, H3('#0F1D3A'), np.clip(ss(.3, -.5, N[:, 2]) * .7 + ss(.0, .9, -m) * .45, 0, 1)); c = K.mix(c, H3('#0F1D3A'), ss(.0005, -.0025, d) * .7); c = K.mix(c, H3('#6B7C93'), ss(.018, .006, P[:, 2]) * .5); c *= (1 + .12 * f2)[:, None]; x.foot = c
    lo_ = dup(o, 'foot'); mod(lo_, 'TRIANGULATE'); mod(lo_, 'DECIMATE', ratio=1150 / len(lo_.data.polygons)); tint(o, x.M['hide'], np.clip(c, .004, .6)); tint(lo_, x.M['hide'], (1, 1, 1)); o.hide_render = True; lo_['hi'] = o.name; lo_['tris'] = 1150; lo_['nocull'] = 1; lo_['texel'] = 1.1
    p = co(lo_); fr = (p - BA) @ DIR; z = p[:, 2]; to = ss(-.045, .01, fr) * ss(.12, .08, z); sh = ss(.115, .17, z); set_weights(lo_, ['foot.L', 'toe.L', 'shin.L'], np.stack([(1 - to) * (1 - sh), to * (1 - sh), sh], 1)); out = [lo_] + [claw(x, i) for i in range(3)]
    for q in list(out): h_ = mirror_x(bpy.data.objects[q['hi']]); m_ = mirror_x(q); m_['hi'] = h_.name; h_.hide_render = True; out.append(m_)
    return out
def sd_fine(): return float(os.environ.get('FINE', .0045))
