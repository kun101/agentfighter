"""Seekdeep's harness: broken steel plates round the nape, a three-armed plate on his left shoulder with a steaming exhaust pipe, a strap of steel links down to the chest and another over the back. The outlines were read off the owner's picture (work3d/seek/pick.py); standard height, lowered at the end."""
import plates as A, sd_body as B
from plates import On, Pipe, plate, hull, bolt, lamp, groove, over, pair, merge, mark, panel
from sd_kit import *
ST, CY, HOT = '#7C8288', '#16C9DC', '#B8FBFF'
def unit(v): v = np.asarray(v, float); return v / np.linalg.norm(v)
class Cast(On):
    """A plane laid through 3D points; what is drawn on it drops along its normal onto the skin."""
    def __init__(s, pts, bv, out, up=(0, 0, 1)): P = np.array(pts); s.c = P.mean(0); n = np.linalg.svd(P - s.c)[2][2]; s.n = V(unit(n if n @ np.array(out) > 0 else -n)); u = V(up); u = (u - s.n * u.dot(s.n)).normalized(); s.y = u; s.x = u.cross(s.n); s.b = bv; s.k = (1., 1.); s.c = V(s.c); s.e = .010
    def uv(s, p): q = V(p) - s.c; return (q.dot(s.x), q.dot(s.y))
    def p(s, u, v): q = s.c + s.x * u + s.y * v; h = s.b.ray_cast(q + s.n * .12, -s.n, .30); return h[0] if h[0] is not None else q
    def out(s, u, v): return s.n
def mir(l): return [(-a, b, c) for a, b, c in l]
def build(x):
    M = M_ = x.M; st, gl = M['steel'], M['glow']; P, Q = B.mesh(.011); o = quick('skinless', P, Q); import sd_skin; sd_skin.weights(o, J, x.rig); SN, SW = weights_of(o); ST_ = cKDTree(co(o)); mod(o, 'SMOOTH', factor=.5, iterations=3); bv = bvh_of(o); bpy.data.objects.remove(o); out = []; s0 = mark_state()
    def on(pts, o_, bone, bolts=(), th=.011, lift=.004, r=.0042, name='collar', shape=None, **k):
        S = Cast(pts, bv, o_); q = plate(S, [S.uv(p) for p in pts], st, bone, col=ST, th=th, lift=lift, bev=.0032, edge=1., rim='#C3CCD2', back=True, lstep=.05, sink=0, shape=shape, name=name, **k); O = over(q); [bolt(O, *S.uv(p), r * (1 + .0 * i), st, col='#9AA0A4', host=q, h=.0028) for i, p in enumerate(bolts)]; out.append(q); return S, q
    a = [(-.030, -.058, 1.578), (.007, -.066, 1.581), (.050, -.060, 1.568), (.085, -.066, 1.555), (.113, -.058, 1.538), (.121, -.044, 1.533), (.115, -.012, 1.545), (.098, .004, 1.557), (.078, -.008, 1.564), (.058, -.014, 1.570), (.020, -.020, 1.583), (-.022, -.022, 1.580)]
    on(a, (.3, 0, 1), 'neck', [(.022, -.046, 1.58), (.066, -.044, 1.565), (.104, -.040, 1.545)])
    b = [(.117, -.012, 1.545), (.100, .006, 1.557), (.096, .034, 1.569), (.118, .050, 1.555), (.150, .050, 1.535), (.143, .016, 1.535), (.137, -.010, 1.531)]; on(b, (.5, 0, 1), 'neck', [(.110, .024, 1.56), (.134, .034, 1.54)])
    c = [(.124, -.050, 1.533), (.138, -.036, 1.522), (.153, -.042, 1.500), (.167, -.044, 1.474), (.172, -.050, 1.450), (.170, -.064, 1.450), (.156, -.060, 1.486), (.143, -.064, 1.506)]; on(c, (1, 0, .6), 'neck', [(.146, -.050, 1.505)], th=.009)
    a2 = [(-.034, -.060, 1.578), (-.075, -.066, 1.558), (-.112, -.056, 1.538), (-.120, -.030, 1.536), (-.098, .006, 1.557), (-.060, -.010, 1.570), (-.028, -.020, 1.580)]; on(a2, (-.3, 0, 1), 'neck', [(-.050, -.040, 1.57), (-.100, -.030, 1.548)]); on(mir(b), (-.5, 0, 1), 'neck', mir([(.110, .024, 1.56), (.134, .034, 1.54)])); on(mir(c), (-1, 0, .6), 'neck', mir([(.146, -.050, 1.505)]), th=.009)
    # the three-armed plate
    y = [(.136, -.006, 1.530), (.152, -.010, 1.516), (.162, -.034, 1.480), (.168, -.060, 1.450), (.172, -.070, 1.440), (.204, -.070, 1.422), (.216, -.046, 1.448), (.234, -.040, 1.459), (.268, -.046, 1.462), (.270, .002, 1.470), (.246, .030, 1.482), (.222, .062, 1.486), (.204, .094, 1.486), (.164, .092, 1.508), (.158, .056, 1.526), (.136, .030, 1.541)]
    S, yp = on(y, (.55, -.2, .85), 'chest', [(.168, -.008, 1.50), (.204, -.040, 1.455), (.190, -.060, 1.440), (.256, -.022, 1.468), (.180, .076, 1.50)], th=.016, lift=.006, r=.0048, name='shoulderplate'); bolt(over(yp), *S.uv((.184, -.036, 1.463)), .0105, st, col='#8D9397', host=yp, h=.004); groove(over(yp), [S.uv(p) for p in ((.160, -.004, 1.51), (.176, -.050, 1.45), (.200, -.056, 1.43))], .0016, .0008)
    pc = np.array(S.at(*S.uv((.204, .018, 1.49)), .016)[0]); d = unit((.52, .10, .85)); pro = [(.041, -.012), (.041, .004), (.037, .010), (.0325, .012), (.030, .014), (.030, .050), (.0335, .053), (.0335, .070), (.031, .075), (.0265, .075), (.0235, .070), (.0235, .046)]; lo_ = [(.041, -.012), (.041, .005), (.031, .013), (.030, .050), (.0335, .054), (.0330, .074), (.0240, .074), (.0235, .046)]
    lo, hi = A._lathe('pipe', pc, d, lo_, 16, st, '#8D9397'), A._lathe('pipe', pc, d, pro, 64, st, '#8D9397'); [A._turn(q, d) for q in ()]; pair(lo, hi)
    for q in (lo, hi):
        f = max(q.data.polygons, key=lambda f: (f.center - V(pc)).cross(V(d)).length); f.normal.dot(f.center - V(pc) - V(d) * (f.center - V(pc)).dot(V(d))) < 0 and q.data.flip_normals()
    out.append(rigid(lo, 'chest')); L = .05; Z = Pipe(pc, pc + d * .1, .030, side=1)
    for v in (.018, .056, .068): mark('groove', [Z.at(u, v, .0005 if v < .05 else .0038)[0] for u in np.linspace(0, 360, 240)], .0008, '#050607', .9, .7, 0, .0006)
    for u in range(0, 360, 30): out.append(lamp(Z, [(u - 5, .024), (u + 5, .024), (u + 5, .043), (u - 5, .043)], gl, 'chest', CY, HOT, lift=.0008, spill=.010, name='pipeslot'))
    e = A._lathe('pipefire', pc, d, [(.0236, .046), (.014, .048), (0, .048)], 14, gl, CY); tint(e, gl, np.array([H3('#1FD3E6') * (1 - k) + H3('#F2FFFF') * k for k in np.clip(1 - np.linalg.norm(np.cross(co(e) - pc, d), axis=1) / .0236, 0, 1)])); out.append(rigid(e, 'chest')); mark('spill', [tuple(pc + d * .066 + (np.cross(d, (1, 0, 0)) * math.cos(t) + np.cross(d, np.cross(d, (1, 0, 0))) * math.sin(t)) * .024) for t in np.linspace(0, 6.28, 50)], .012, CY, .7)
    # straps of steel links
    def ride(o, p=None):
        """A stiff piece that goes where the skin under its middle goes."""
        c = co(o).mean(0) if p is None else np.array(p); d, i = ST_.query(c, 12); w = SW[i].mean(0); k = np.argsort(-w)[:4]; k = k[w[k] > .04]; return set_weights(o, [SN[j] for j in k], np.tile(w[k] / w[k].sum(), (len(o.data.vertices), 1)))
    def strap(path, n, w0, w1, bone, L=.044):
        q = np.array(path); q = np.array([tuple(c) for c in spline([V(c) for c in q], 120)]); near = [bv.find_nearest(V(c)) for c in q]; q = np.array([tuple(h[0]) for h in near]); N = np.array([tuple(h[1]) for h in near]); N = gaussian_filter1d(N, 8, axis=0); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        m = int(n * 1.6); R = []; C_ = []                                                 # the leather band all links sit on: a little wider than they are, one piece from end to end
        for u in np.linspace(0, s[-1], m + 1):
            g = lambda A_, u_: np.array([np.interp(u_, s, A_[:, k]) for k in range(3)]); p = g(q, u); t = unit(g(q, min(u + .012, s[-1])) - g(q, max(u - .012, 0))); nn = g(N, u); nn = unit(nn - t * (nn @ t)); a_ = np.cross(nn, t); w = (w0 + (w1 - w0) * u / s[-1]) * .5 + .0085; C_.append(p); R.append([tuple(p + a_ * a1 * w + nn * z) for a1, z in ((-1, -.012), (-1, .0042), (1, .0042), (1, -.012))])
        o_ = A.loft(R, M_['strap'], 'chest', col='#2B211A', bev=.0016, closed=False, edge=.7, rim='#6B5443', name='strapband'); f = o_.data.polygons[1]
        if f.normal.dot(V(np.cross(np.array(R[1][1]) - np.array(R[0][1]), np.array(R[0][2]) - np.array(R[0][1])))) * np.sign(np.cross(np.array(R[1][1]) - np.array(R[0][1]), np.array(R[0][2]) - np.array(R[0][1])) @ N[0]) < 0: o_.data.flip_normals(); bpy.data.objects[o_['hi']].data.flip_normals()
        W = np.zeros((len(C_), SW.shape[1])); d_, i_ = ST_.query(np.array(C_), 12); W[:] = SW[i_].mean(1); W = W / W.sum(1, keepdims=True); set_weights(o_, SN, np.repeat(W, 4, 0)); out.append(o_)
        for i in range(n):
            u = (i + .5) / n * s[-1]; h = s[-1] / n; at = lambda u_: np.array([np.interp(u_, s, q[:, k]) for k in range(3)]); p = at(u); t = unit(at(min(u + h * .4, s[-1])) - at(max(u - h * .4, 0))); nn = np.array([np.interp(u, s, N[:, k]) for k in range(3)]); nn = unit(nn - t * (nn @ t)); a_ = np.cross(nn, t); w = w0 + (w1 - w0) * (i / max(1, n - 1)); w *= 1. if i % 2 == 0 else .86; l = h * .47; b_ = bone(p); k = lambda a1, c, z: tuple(p + a_ * a1 * w / 2 + t * c * l + nn * z); big = 1 if i % 2 == 0 else .82; T = .017 * big
            o_ = hull([k(a1, c, z) for a1, c, z in ((-1, -.9, -.008), (1, -.9, -.008), (1, .9, -.008), (-1, .9, -.008), (-1, -1, T * .55), (1, -1, T * .55), (1, 1, T * .55), (-1, 1, T * .55), (-.72, -.9, T), (.72, -.9, T), (.72, .9, T), (-.72, .9, T))], st, b_, col='#6A6F73', bev=.0022, edge=1., name='straplink'); out.append(o_)
            out.append(hull([k(a1 * .46, c * .62, z) for a1 in (-1, 1) for c in (-1, 1) for z in (T - .002, T + .0035)] + [k(a1 * .34, c * .5, T + .0065) for a1 in (-1, 1) for c in (-1, 1)], st, b_, col='#7A7F83', bev=.0014, edge=1., name='straplink'))
            if i < n - 1: o_ = hull([tuple(at(u + h * .5) + a_ * a1 * w * .36 + t * c * h * .16 + nn * z) for a1 in (-1, 1) for c in (-1, 1) for z in (-.004, .007)], st, b_, col='#3A3E41', bev=.001, edge=.5, name='straplink'); out.append(o_)
    strap([(.186, -.072, 1.428), (.182, -.100, 1.392), (.190, -.160, 1.362), (.206, -.190, 1.312), (.224, -.172, 1.258), (.242, -.130, 1.218), (.258, -.070, 1.196), (.258, -.010, 1.190)], 8, .056, .044, lambda p: 'chest')
    strap([(.190, .098, 1.480), (.150, .165, 1.420), (.085, .200, 1.330), (.010, .195, 1.240), (-.070, .180, 1.160), (-.130, .150, 1.085), (-.182, .095, 1.035), (-.200, .020, .995)], 13, .052, .044, lambda p: 'chest' if p[2] > 1.15 else 'spine')
    for o in out:
        if o.name.startswith('straplink'): ride(o)
    return shift_z(out, s0, -DROP)
H3 = lambda h: np.array(hexc(h))
