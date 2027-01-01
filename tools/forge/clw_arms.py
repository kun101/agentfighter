"""Clawdius' forearms and hands: leather bands wound shingle over shingle, fingerless gloves, bare fingertips."""
from clw_kit import *
from clw_torso import move
def wound(K, s):
    M = K.M; L = 'LR'[s < 0]; out = []; q = Round(K.bvh, K.at('elbow', s), K.at('wrist', s), s, reach=.12, rmax=.066, lo=-.02, hi=.02, soft=(3, 3)); ln = q.L; n, m = 420, 300; v = np.linspace(.030, ln + .012, n); u = np.arange(m) * 360 / m; Uu, Vv = np.meshgrid(u, v); R0 = regrid(np.array([[q.r(a, b) for a in u[::6]] for b in v[::6]])[..., None], n, m, True)[..., 0]; a = Uu * D2R; t = (Vv - v[0]) / (v[-1] - v[0])
    rn = np.random.RandomState(5 if s > 0 else 9); H = np.full(t.shape, .004); col = np.broadcast_to(C['soot'], t.shape + (3,)).copy(); wid = [.050, .032, .040, .030, .044, .030, .038, .030, .036, .030, .034]; c0 = .97; tone = ['brown', 'leather', 'brown', 'black', 'leather', 'brown', 'black', 'brown', 'leather', 'brown', 'leather']; P0 = np.stack([np.cos(a) * .05, np.sin(a) * .05, Vv], -1)
    LZ = (v[-1] - v[0]); pos = .0; k = 0; top = LZ + .004
    while pos < LZ + .01:                                                      # from the wrist up: each band lies over the lower edge of the one before
        w = wid[k % len(wid)] * .95; tl = rn.uniform(.010, .018) * (1 if k % 3 else -.5); ph = rn.uniform(-.6, .6) + (1.2 if s > 0 else -1.2); cen = LZ - pos - w * .30; d = (Vv - v[0]) - cen - tl * np.sin(a + ph) - .0016 * fb(np.stack([np.cos(a), np.sin(a), 0 * a + k], -1), 2.2, 3, k); e = w / 2 - abs(d); fr = .0009 * fb(np.stack([a * 22, 0 * a + k, d * 30], -1), 1, 2, k + 3); m_ = smoothstep(-.0006, .0010, e + fr); n_ = fb(P0 + k, 34, 4, k); st = fb(np.stack([a * 2.2 + k, d * 70, 0 * a], -1), 1., 3, k + 9)
        h = .0052 + .0044 * np.clip((d / w + .5), 0, 1) + .0009 * smoothstep(.0042, .0022, e) - .0007 * groove(e - .0050, .0009) + .0005 * st; rim = smoothstep(.0045, .0010, e); lc = mixa(C[tone[k % len(tone)]] * .55, C['brownl' if tone[k % len(tone)] == 'brown' else 'trousw'] * .95, np.clip(.22 + .38 * n_ + .28 * st + .50 * rim, 0, 1)) * (1 - .40 * groove(e - .0050, .0010))[..., None]; sh = np.exp(-np.maximum(-e, 0) / .0022) * (1 - m_); col = col * (1 - .6 * sh)[..., None]; new = H * .35 + h if False else h + .0010 * (k % 2)
        H = H * (1 - m_) + np.maximum(new, H + .0012) * m_; H = np.minimum(H, .0150); col = mixa(col, lc, m_); pos += w * .62; k += 1
    H = H + .004 * smoothstep(.06, .0, t) * 0; H -= .006 * smoothstep(.985, 1., t) + .004 * smoothstep(.02, 0, t); D = (np.cos(a)[..., None] * np.array(q.X) + np.sin(a)[..., None] * np.array(q.Y)); P = np.array(q.a) + np.array(q.d) * Vv[..., None] + D * (R0 + .0015 + H)[..., None]
    o = sheet_of('wound', P, col, M['hide'], (13, 15), True, t=0, out=lambda p: p - (np.array(q.a) + np.array(q.d) * ((p - np.array(q.a)) @ np.array(q.d))[:, None]), soft=.30, texel=1.5); copy_weights(K.body, o); nm, W = weights_of(o); nm, W = move(nm, W, ('f0', 'f1', 'f2', 'f3', 'f4'), 'hand.' + L, 1.); tt = (co(o) - np.array(q.a)) @ np.array(q.d); nm, W = move(nm, W, ('hand',), 'farm.' + L, smoothstep(ln, ln - .02, tt)); set_weights(o, nm, W, smooth=1); out.append(o)
    for uu, vv, l, tip, w in ((200, .105, .085, .6, .0095), (232, .140, .065, -.5, .0085), (160, .060, .060, .4, .0080)):                       # loose ends that stand off
        p0 = q.p(uu, vv) + q.dir(uu) * .010; d = q.dir(uu); e = (V(q.d) * 1. + d * .35 + V(d).cross(V(q.d)) * tip).normalized(); pts = [p0 - e * .012 - d * .004, p0 + d * .003, p0 + e * l * .5 + d * .008, p0 + e * l + d * .004]; o = tube_of('bandend', pts, .0013, lambda t, w=w: w * np.interp(t, [0, .8, 1], [1, .9, .25]), M['hide'], tuple(d), (5, 4), (60, 24), False, 5, lambda S, F, t: (0 * S, mixa('leather', 'brownl', np.clip(.35 + .5 * np.sin(F) ** 2 + .3 * fb(np.stack([S * 50, np.sin(F), 0 * S], -1), 1, 2), 0, 1)))); out.append(rigid(o, 'farm.' + L))
    return out
def hands(K):
    """The sculpted hands; the glove is raised off them and ends between the two outer joints of each finger."""
    M = K.M; out = []; J = K.J; wr, hd = np.array(J['wrist']), np.array(J['hand']); axw = _unit(hd - wr)
    def handpart(level):
        o = load_body('male', level); keep = lambda c, n, f: abs(c.x) > .28 and c.z < .95 and (V((abs(c.x), c.y, c.z)) - V(wr)).dot(V(axw)) > -.012; delete_faces(o, keep); return o
    F = np.array([[tuple(c) for c in f] for f in K.F], float); cutd = [.036, .045, .046, .044, .040]                               # metres of bare fingertip: thumb, index .. little
    def local(P):
        q = P.copy(); q[:, 0] = abs(q[:, 0]); best = np.full(len(q), 9.); fi = np.zeros(len(q), int); al = np.zeros(len(q))
        for i, f in enumerate(F):
            tipd = np.r_[.004, .026, .048, .078]; f2 = np.vstack([f[0] + _unit(f[0] - f[1]) * .006, f]); sd = np.r_[-.002, tipd]
            for a, b, s0, s1 in zip(f2[:-1], f2[1:], sd[:-1], sd[1:]): ab = b - a; t = np.clip(((q - a) @ ab) / (ab @ ab), 0, 1); d = np.linalg.norm(q - a - ab * t[:, None], axis=1); m = d < best; best = np.where(m, d, best); fi = np.where(m, i, fi); al = np.where(m, s0 + (s1 - s0) * t, al)
        return q, fi, al, best
    kn = _unit(F[1][3] - F[4][3]); back = _unit(np.cross(kn, axw)); th = F[0][0] - F[2][3]; back = back * (-1 if back @ th > 0 else 1)           # away from the palm
    lo, hi = handpart(1), handpart(3); copy_weights(K.body, lo, 1); P, N = co(hi), normals(hi); q, fi, al, dist = local(P); cut_ = np.array(cutd)[fi]; gl = smoothstep(cut_ - .0004, cut_ + .0008, al) * 1.; gl = np.where(dist > .02, 1, gl); e = al - cut_; nb = (N * (1, 1, 1) * np.c_[np.sign(P[:, 0]), np.ones(len(P)), np.ones(len(P))]) @ back; W3 = np.stack([q @ kn, q @ axw, q @ back], 1); sg = np.sign(P[:, 0])
    n = fb(P, 60, 4, 2); knuck = sum(groove(al - c, .0016) for c in (.026, .0285, .0235)) * (1 - gl); hoop = groove(e - .0052, .0008) * gl; hem_ = smoothstep(.0058, .0046, e) * gl; h = gl * .0022 + .0009 * hem_ - .0008 * hoop + .0005 * n * gl - .0004 * knuck
    al2 = W3[:, 1] - wr @ axw; cr = W3[:, 0] - (wr @ kn); band = lambda c, w, t: abs(al2 - c - t * cr) < w; lay2 = np.zeros(len(P))
    for c, w, t in ((.018, .012, .25), (.046, .010, -.55), (.070, .009, .35)): d = al2 - c - t * cr; m = smoothstep(w + .0008, w - .0008, abs(d)) * (fi != 0) * (al > .070); h += .0016 * m - .0007 * groove(abs(d) - w * .8, .0009) * m; lay2 = np.maximum(lay2, m)
    fold = pleats(al2 * 95 + 2.2 * fb(P, 18, 2, 7), .7); h += .0010 * (fold - .5) * gl * (al > .06); set_co(hi, P + N * h[:, None]); skin = mixa(np.array(hexc('#BC8868')), np.array(hexc('#7E4A34')), np.clip(.15 + .35 * fb(P, 90, 3, 5) + .55 * knuck + .30 * smoothstep(.02, .045, al) + .25 * np.maximum(-n, 0), 0, 1)); red = smoothstep(.014, .0, al); skin = mixa(skin, np.array(hexc('#B87460')), .45 * red)
    nail = smoothstep(.55, .72, nb) * smoothstep(.0135, .0115, al) * (dist < .02); nedge = groove(nb - .58, .05) * (al < .014); skin = mixa(skin, C['nail'] * 1.15, .75 * nail) * (1 - .45 * nedge)[:, None]
    leather = mixa(C['leather'] * .50, C['trousw'] * .95, np.clip(.22 + .42 * n + .25 * (fold - .5) + .45 * hem_ + .30 * np.clip(nb, 0, 1) * smoothstep(.075, .095, al + 0 * al) * 0, 0, 1)); leather = mixa(leather, C['brown'] * .9, .45 * lay2) * (1 - .5 * hoop)[:, None]; c = skin * (1 - gl)[:, None] + leather * gl[:, None]; c = c * (1 - .55 * groove(e + .0006, .0011) * (dist < .02))[:, None]; setcol(hi, M['skin'], c)
    Pl, Nl = co(lo), normals(lo); _, f2, a2, d2 = local(Pl); g2 = np.where(d2 > .02, 1, smoothstep(np.array(cutd)[f2] - .002, np.array(cutd)[f2] + .002, a2)); set_co(lo, Pl + Nl * (.0024 * g2)[:, None]); setcol(lo, M['skin'], (1, 1, 1)); lo.name = 'hands'; mod(lo, 'TRIANGULATE'); lo['tris'] = 4200; lo['texel'] = 1.7; lo['nocull'] = 1; print('hands', len(lo.data.polygons), len(hi.data.polygons)); out.append(setpair(lo, hi)); return out
def chains(J): return [dict(name='clavpad' + 'LR'[s < 0], parent='clav.' + 'LR'[s < 0], pts=[(J['shoulder'][0] * s, J['shoulder'][1], J['shoulder'][2]), (J['shoulder'][0] * s, J['shoulder'][1], J['shoulder'][2] + .03)]) for s in (1, -1)]
def padded(K, parts):
    """The upper half of each upper arm follows the swing of the arm but not its turning: plates stay on top, the sleeve twists evenly towards the elbow (claw.js moves the extra bone)."""
    a, b = np.array(K.J['shoulder']), np.array(K.J['elbow']); d = b - a; d2 = d @ d
    for o in parts:
        nm, W = weights_of(o)
        for L in 'LR':
            u = 'uarm.' + L
            if u not in nm or W[:, nm.index(u)].max() < .01: continue
            P = co(o) * (1, 1, 1); P[:, 0] = abs(P[:, 0]); t = (P - a) @ d / d2; k = np.ones(len(P)) if o.data.materials[0].name == 'trim_metal' else 1 - smoothstep(.12, .90, t); j = nm.index(u); m = W[:, j] * k; W[:, j] -= m; nm = nm + ['clavpad' + L + '0']; W = np.c_[W, m]; set_weights(o, nm, W)
    return parts
def parts(K): return wound(K, 1) + wound(K, -1) + hands(K)
