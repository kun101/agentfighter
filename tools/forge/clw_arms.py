"""Clawdius' forearms and hands: leather bands wound shingle over shingle, fingerless gloves, bare fingertips."""
from clw_kit import *
from clw_torso import move
def wound(K, s):
    M = K.M; L = 'LR'[s < 0]; out = []; q = Round(K.bvh, K.at('elbow', s), K.at('wrist', s), s, reach=.12, rmax=.066, lo=-.02, hi=.02, soft=(3, 3)); ln = q.L; n, m = 420, 300; v = np.linspace(.030, ln + .012, n); u = np.arange(m) * 360 / m; Uu, Vv = np.meshgrid(u, v); R0 = regrid(np.array([[q.r(a, b) for a in u[::6]] for b in v[::6]])[..., None], n, m, True)[..., 0]; a = Uu * D2R; t = (Vv - v[0]) / (v[-1] - v[0])
    rn = np.random.RandomState(5 if s > 0 else 9); H = np.full(t.shape, .0035); col = np.broadcast_to(C['soot'] * .8, t.shape + (3,)).copy(); P0 = np.stack([np.cos(a) * .05, np.sin(a) * .05, Vv], -1); LZ = v[-1] - v[0]; pos, k = 0., 0
    wid = [.034, .040, .036, .044, .038, .046, .042]; tone = [C['rust'] * .80, C['black'] * 1.15, C['brown'] * 1.10, C['rust'] * .68, C['black'] * 1.25, C['brown'] * 1.20, C['rust'] * .74]                # wide flat leather bands, rust and black, each over the lower edge of the one before
    while pos < LZ + .01:
        w = wid[k % 7]; tl = rn.uniform(.005, .011) * (1 if k % 3 else -.6); ph = rn.uniform(-.6, .6) + (1.2 if s > 0 else -1.2); d = (Vv - v[0]) - (LZ - pos - w * .30) - tl * np.sin(a + ph); e = w / 2 - abs(d) + .0005 * fb(P0 + k, 40, 2, k); m_ = smoothstep(-.0004, .0009, e); n_ = fb(P0 * (1, 1, 1.6) + k, 26, 4, k); big = fb(P0 + 3 * k, 11, 2, k + 4); rim = smoothstep(.0038, .0008, e); g = groove(e - .0046, .0007)
        h = .0052 + .0046 * np.clip(d / w + .5, 0, 1) + .0011 * smoothstep(.0045, .0020, e) - .0008 * g + .0003 * n_; c_ = tone[k % 7]; lc = mixa(c_ * .62, np.clip(c_ * 1.55 + .012, 0, 1), np.clip(.30 + .26 * n_ + .22 * big + .55 * rim, 0, 1)) * (1 - .45 * g)[..., None]; sc = np.clip(fb(P0 + k, 70, 2, k + 7) - .9, 0, 1) * .6; lc = mixa(lc, C['brownl'], np.clip(sc, 0, .5))
        sh = np.exp(-np.maximum(-e, 0) / .0026) * (1 - m_); col = mixa(col * (1 - .62 * sh)[..., None], lc, m_); H = H * (1 - m_) + np.maximum(h, H + .0016) * m_; H = np.minimum(H, .0150); pos += w * .74; k += 1
    H = H + .004 * smoothstep(.06, .0, t) * 0; H -= .006 * smoothstep(.985, 1., t) + .004 * smoothstep(.02, 0, t); D = (np.cos(a)[..., None] * np.array(q.X) + np.sin(a)[..., None] * np.array(q.Y)); P = np.array(q.a) + np.array(q.d) * Vv[..., None] + D * (R0 + .0015 + H)[..., None]
    o = sheet_of('wound', P, col, M['hide'], (13, 15), True, t=0, out=lambda p: p - (np.array(q.a) + np.array(q.d) * ((p - np.array(q.a)) @ np.array(q.d))[:, None]), soft=.30, texel=1.5); copy_weights(K.body, o); nm, W = weights_of(o); nm, W = move(nm, W, ('f0', 'f1', 'f2', 'f3', 'f4'), 'hand.' + L, 1.); tt = (co(o) - np.array(q.a)) @ np.array(q.d); nm, W = move(nm, W, ('hand',), 'farm.' + L, smoothstep(ln, ln - .02, tt)); set_weights(o, nm, W, smooth=1); out.append(o)
    return out
def hands(K):
    """The sculpted hands; the glove is raised off them and ends between the two outer joints of each finger."""
    M = K.M; out = []; J = K.J; wr, hd = np.array(J['wrist']), np.array(J['hand']); axw = _unit(hd - wr)
    def handpart(level):
        o = load_body('male', level); keep = lambda c, n, f: abs(c.x) > .28 and c.z < .95 and (V((abs(c.x), c.y, c.z)) - V(wr)).dot(V(axw)) > -.012; delete_faces(o, keep); return o
    F = np.array([[tuple(c) for c in f] for f in K.F], float); cutd = [.040, .053, .055, .052, .047]                               # metres of bare fingertip: thumb, index .. little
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
    fold = pleats(al2 * 95 + 2.2 * fb(P, 18, 2, 7), .7); h += .0010 * (fold - .5) * gl * (al > .06); set_co(hi, P + N * h[:, None]); skin = mixa(np.array(hexc('#E3B592')), np.array(hexc('#AE7656')), np.clip(.15 + .35 * fb(P, 90, 3, 5) + .55 * knuck + .30 * smoothstep(.02, .045, al) + .25 * np.maximum(-n, 0), 0, 1)); red = smoothstep(.014, .0, al); skin = mixa(skin, np.array(hexc('#D08F78')), .45 * red)
    nail = smoothstep(.55, .72, nb) * smoothstep(.0135, .0115, al) * (dist < .02); nedge = groove(nb - .58, .05) * (al < .014); skin = mixa(skin, C['nail'] * 1.15, .75 * nail) * (1 - .45 * nedge)[:, None]
    leather = mixa(C['leather'] * .50, C['trousw'] * .95, np.clip(.22 + .42 * n + .25 * (fold - .5) + .45 * hem_ + .30 * np.clip(nb, 0, 1) * smoothstep(.075, .095, al + 0 * al) * 0, 0, 1)); leather = mixa(leather, C['brown'] * .9, .45 * lay2) * (1 - .5 * hoop)[:, None]; c = skin * (1 - gl)[:, None] + leather * gl[:, None]; c = c * (1 - .55 * groove(e + .0006, .0011) * (dist < .02))[:, None]; setcol(hi, M['skin'], c)
    Pl, Nl = co(lo), normals(lo); _, f2, a2, d2 = local(Pl); g2 = np.where(d2 > .02, 1, smoothstep(np.array(cutd)[f2] - .002, np.array(cutd)[f2] + .002, a2)); set_co(lo, Pl + Nl * (.0024 * g2)[:, None]); setcol(lo, M['skin'], (1, 1, 1)); lo.name = 'hands'; mod(lo, 'TRIANGULATE'); lo['tris'] = 4200; lo['texel'] = 1.7; lo['nocull'] = 1; print('hands', len(lo.data.polygons), len(hi.data.polygons)); out.append(setpair(lo, hi)); return out
def chains(J): return [dict(name='clavpad' + 'LR'[s < 0], parent='clav.' + 'LR'[s < 0], pts=[(J['shoulder'][0] * s, J['shoulder'][1], J['shoulder'][2]), (J['shoulder'][0] * s, J['shoulder'][1], J['shoulder'][2] + .03)]) for s in (1, -1)] + [dict(name='wristpad' + 'LR'[s < 0], parent='farm.' + 'LR'[s < 0], pts=[(J['wrist'][0] * s, J['wrist'][1], J['wrist'][2]), (J['wrist'][0] * s, J['wrist'][1], J['wrist'][2] + .03)]) for s in (1, -1)]
def cuffed(K, parts):
    """Between forearm and hand lies a bone that takes half the turn of the hand (claw.js): the cuff and the root of the glove hang on it, so a hand turned right over does not wring the wrist."""
    a, b = np.array(K.J['elbow'], float), np.array(K.J['wrist'], float); ln = np.linalg.norm(b - a); d = (b - a) / ln
    for o in parts:
        if o.get('rigid') or o.name.startswith('armcore'): continue
        nm, W = weights_of(o); P = co(o); hit = 0
        for L, sg in (('L', 1), ('R', -1)):
            f, h = 'farm.' + L, 'hand.' + L
            if h not in nm: continue
            t = (P * (sg, 1, 1) - a) @ d - ln; jf = nm.index(f) if f in nm else -1; w = W[:, nm.index(h)] + (W[:, jf] if jf >= 0 else 0); m = (w > .02) & (t > -.075) & (t < .035) & (P[:, 0] * sg > 0) & (W[:, nm.index(h)] + (abs(t) < .05) > .001)
            if not m.any(): continue
            if jf < 0: nm = nm + [f]; W = np.c_[W, np.zeros(len(W))]; jf = len(nm) - 1
            A = smoothstep(-.060, -.016, t); B = smoothstep(.000, .026, t); jh = nm.index(h); q = np.zeros(len(W)); W[m, jf] = (w * (1 - A))[m]; W[m, jh] = (w * A * B)[m]; q[m] = (w * A * (1 - B))[m]; nm = nm + ['wristpad' + L + '0']; W = np.c_[W, q]; hit += int(m.sum())
        if hit: print('cuffed', o.name, hit); set_weights(o, nm, W)
    return parts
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
