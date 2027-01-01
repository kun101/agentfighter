"""Turns a finished sculpt into a game model with real surface detail: UVs, then a shared atlas baked from the full-detail parts.
out/<who>_c (base colour), _n (tangent normal), _o (R occlusion, G roughness, B metal). Detail on the high side comes from SURFACES: scanned CC0 cloth
and leather projected on all three axes, plus procedural pores, scratches and stains, all in the character's own rest coordinates."""
import bpy, os, math, time, glob, json
import numpy as np, scipy.sparse as sp
from scipy.sparse.linalg import splu
from scipy.sparse.csgraph import connected_components as comps
SIZE = int(os.environ.get('ATLAS', 2048)); ON = os.environ.get('BAKE', '1') != '0'; AOS = int(os.environ.get('AOS', 24))
TEXDIR = os.environ.get('FORGE_TEX', '/home/user/work3d/tex')
RAW = ('glow', 'flame', 'void', 'crystal', 'holo', 'fur', 'plush', 'strand')   # surfaces the game draws with its own shaders: they keep vertex colour
RAW_NAMES = {'head_glass', 'void_mask'}                                        # the same for single materials, by full name: bake.RAW_NAMES.add('visor_enamel')
ALBEDO = (.011, .60)                                                           # darkest and brightest linear colour anything but metal may have: black keeps its form, white does not clip
# What a surface looks like in the atlas. Threads finer than about 4 mm never go in here (the tiling layer of the game draws them): this is tone, wear, grain and dirt.
#   scan: folder in TEXDIR; mm: real width of one scan tile; soft: scan features smaller than this many mm are averaged away (None: only what the atlas cannot hold)
#   bump: typical height of the scan's relief in tenths of a mm; tint, rough: how far its light and dark and its roughness typically swing (.1 = 10 %)
#   noise: [scale per metre, bump, tint, rough], blotches about 1/scale metres wide
#   wear: ridges rubbed (lighter; leather and metal also smoother, cloth rougher); dip: creases darkened; dirt: grime that climbs up from the floor; scratch: fine long scratches in the roughness
SURFACES = {
    'skin':    dict(noise=[(420, .10, .05, .10), (60, .05, .10, .12), (7, 0, .10, .10)], dip=.18),
    'flesh':   dict(noise=[(520, .08, .04, .08), (60, .03, .08, .10), (7, 0, .08, .10)], dip=.12),
    'hide':    dict(scan='Leather037', mm=620, bump=.9, tint=.04, rough=.03, noise=[(60, .10, .12, .14), (11, 0, .16, .16)], dip=.25, wear=.25),
    'hair':    dict(noise=[(300, .2, .25, .2), (40, 0, .12, .1)], dip=.3),
    'suit':    dict(scan='Denim', mm=270, soft=7, tint=.05, noise=[(70, .12, .09, .16), (16, .08, .07, .10), (4, 0, .08, .08)], wear=.35, dip=.32),
    'wool':    dict(scan='Melange', mm=270, soft=6, tint=.08, noise=[(60, .5, .12, .14), (12, .15, .10, .10), (4, 0, .12, .08)], wear=.5, dip=.34, dirt=.5),
    'twill':   dict(scan='Denim', mm=270, soft=5, tint=.09, noise=[(70, .2, .11, .18), (14, .1, .10, .11), (5, 0, .12, .09)], wear=.9, dip=.34, dirt=.8),
    'canvas':  dict(scan='Hessian', mm=270, soft=5, tint=.07, noise=[(70, .2, .12, .18), (14, .1, .10, .11), (5, 0, .12, .09)], wear=.8, dip=.34, dirt=.7),
    'gi':      dict(scan='Hessian', mm=330, soft=6, tint=.05, noise=[(60, .2, .09, .16), (14, .1, .09, .10), (5, 0, .12, .08)], wear=.4, dip=.36, dirt=.9),
    'linen':   dict(scan='RoughLinen', mm=270, soft=4, tint=.10, noise=[(90, .5, .16, .16), (22, .2, .14, .12), (6, 0, .18, .10)], wear=1.0, dip=.42, dirt=1.),
    'rope':    dict(scan='RoughLinen', mm=150, tint=.10, bump=.4, noise=[(160, .9, .2, .18), (30, .3, .18, .14), (6, 0, .18, .10)], wear=.7, dip=.55, dirt=.5),
    'knit':    dict(scan='Melange', mm=270, soft=5, tint=.07, noise=[(60, .4, .12, .12), (8, 0, .12, .10)], wear=.3, dip=.4),
    'chunky':  dict(scan='Fabric019', mm=448, tint=.06, bump=2.2, noise=[(40, .4, .14, .12), (8, 0, .14, .10)], wear=.4, dip=.45),
    'jersey':  dict(scan='Melange', mm=270, soft=5, tint=.06, noise=[(50, .15, .08, .12), (8, 0, .10, .10)], wear=.2, dip=.34),
    'satin':   dict(noise=[(25, .08, .06, .18), (5, 0, .08, .16)], wear=.1, dip=.3),
    'ripstop': dict(noise=[(60, .15, .08, .22), (9, 0, .10, .16)], wear=.7, dip=.34, dirt=.6),
    'leather': dict(scan='Leather037', mm=340, bump=.9, tint=.07, rough=.05, noise=[(60, .2, .14, .24), (20, .1, .14, .18), (6, 0, .14, .14)], wear=1.1, dip=.42, dirt=.35),
    'suede':   dict(noise=[(140, .3, .14, .08), (30, .1, .18, .10), (8, 0, .14, .08)], wear=.6, dip=.3, dirt=.9),
    'rubber':  dict(scan='Leather026', mm=500, tint=.03, rough=.05, noise=[(30, 0, .10, .2), (7, 0, .12, .18)], wear=.5, dip=.3, dirt=1.),
    'enamel':  dict(scan='Leather026', mm=500, tint=.02, rough=.03, noise=[(25, 0, .05, .08), (6, 0, .05, .08)], wear=.5, dip=.2, scratch=.05),
    'metal':   dict(scan='Leather026', mm=420, tint=.05, rough=.07, noise=[(30, 0, .10, .24), (6, 0, .12, .2)], wear=1., dip=.6, scratch=.14),
    'glass':   dict(noise=[(8, 0, 0, .04)]),
    'paper':   dict(noise=[(90, .25, .05, .10), (12, .3, .08, .08)], dip=.2, wear=.2),
    'default': dict(noise=[(200, .08, .06, .08), (9, 0, .08, .10)], dip=.2),
}
HARD = ('leather', 'metal', 'enamel', 'rubber', 'hide', 'glass')               # these get smoother where they are rubbed, everything else gets fuzzier
def surf(m): return m.name.split('_')[-1].split('.')[0]
def raw(o):
    """True when this part keeps its vertex colours and stays out of the atlas."""
    m = o.data.materials[0]; return surf(m) in RAW or m.name.split('.')[0] in RAW_NAMES or m.name.split('_')[0] in ('petal', 'halo', 'star')
def _hex3(c): return (*c[:3], 1)

def recipe(name):
    """The SURFACES row for a material name: default < surface word < full name."""
    S = dict(SURFACES['default'], scan=None, wear=0, dirt=0); S.update(SURFACES.get(name.split('.')[0].split('_')[-1], {})); S.update(SURFACES.get(name.split('.')[0], {})); return S
def _scan(folder, key, mm, soft):
    """One map of a CC0 scan as a bpy image: detail the atlas cannot hold (or the recipe does not want) averaged away, then mean 0 and spread 1, stored as .5 + .125 * value. Returns (image, its own mean)."""
    from PIL import Image
    f = sorted(q for q in glob.glob(f"{TEXDIR}/{folder}/*") if key in os.path.basename(q))
    if not f: return None
    n = int(np.clip(mm / max(1000. / DENSITY * 1.1, (soft or 0) * .5), 24, 1024)); nm = f'{folder}{key}{n}'; i = bpy.data.images.get(nm)
    if not i:
        a = np.asarray(Image.open(f[0]).convert('L').resize((n, n), Image.BOX), dtype=np.float32); a = (a - a.mean()) / max(a.std(), 1e-3); a = np.clip(.5 + a * .125, 0, 1)
        i = bpy.data.images.new(nm, n, n, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; i.pixels.foreach_set(np.repeat(a[::-1, :, None], 4, 2).astype(np.float32).ravel()); i.update()
    return i
DENSITY = 500.                                                                 # texels per metre, set by atlas() once the islands are packed
def hi_material(src):
    """The full-detail look of one surface, with an output for each bake pass: E_C colour, E_O roughness and metal, E_N bumped normal."""
    nm = 'HI_' + src.name; m = bpy.data.materials.get(nm)
    if m: return m
    b0 = next(n for n in src.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); base = tuple(b0.inputs['Base Color'].default_value); rough = b0.inputs['Roughness'].default_value; metal = b0.inputs['Metallic'].default_value; S = recipe(src.name); hard = surf(src) in HARD
    m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear()
    def math_(op, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    mul_, plus = lambda a, b: math_('MULTIPLY', a, b), lambda a, b: math_('ADD', a, b)
    def step(x, a, b): n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; L.new(x, n.inputs[0]); n.inputs[1].default_value = a; n.inputs[2].default_value = b; return n.outputs[0]
    def attr(k): n = N.new('ShaderNodeAttribute'); n.attribute_name = k; return n
    def fog(sc, det=4., vec=None): n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L.new(vec or P, n.inputs['Vector']); return n.outputs[0]
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; P = attr('rest').outputs['Vector']; tint = 1.; rg = rough; hgt = None
    def add(h, k): nonlocal hgt; v = mul_(h, k); hgt = v if hgt is None else plus(hgt, v)
    if S.get('scan') and os.path.isdir(f"{TEXDIR}/{S['scan']}"):
        mm = S.get('mm') or 1000. / S.get('k', 4); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1000. / mm,) * 3; L.new(P, mp.inputs['Vector'])
        def im(key):
            i = _scan(S['scan'], key, mm, S.get('soft'))
            if not i: return None
            n = N.new('ShaderNodeTexImage'); n.image = i; n.projection = 'BOX'; n.projection_blend = .25; L.new(mp.outputs[0], n.inputs[0]); w = N.new('ShaderNodeRGBToBW'); L.new(n.outputs[0], w.inputs[0]); return mul_(math_('SUBTRACT', w.outputs[0], .5), 8.)
        if S.get('bump') and (h := im('_Displacement')): add(h, S['bump'] * 1e-4)
        if S.get('tint') and (d := im('_Color')): tint = plus(1, mul_(d, S['tint']))
        if S.get('rough') and (r := im('_Roughness')): rg = plus(rg, mul_(r, S['rough']))
    for sc, bp, tn, ro in S.get('noise', []):
        v = math_('SUBTRACT', fog(sc), .5)
        if bp: add(v, bp * .12 / sc * 2)
        if tn: tint = mul_(tint, plus(1, mul_(v, tn * 2.5)))
        if ro: rg = plus(rg, mul_(v, ro * 2.5))
    cv = attr('curv').outputs['Fac']; ridge, dip = mul_(math_('MAXIMUM', cv, 0), step(fog(35), .40, .62)), math_('MAXIMUM', mul_(cv, -1.), 0)     # curv: -1 deep crease, 0 flat, 1 sharp ridge
    if S['wear']: tint = mul_(tint, plus(1, mul_(ridge, .30 * S['wear']))); rg = plus(rg, mul_(ridge, (-.20 if hard else .08) * S['wear']))
    if S.get('dip'): tint = mul_(tint, math_('SUBTRACT', 1, mul_(dip, S['dip']))); rg = plus(rg, mul_(dip, .10))
    if S.get('scratch'):                                                       # fine lines a few cm long, all running roughly one way
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1., 1., 40.); mp.inputs['Rotation'].default_value = (.5, .35, 0); L.new(P, mp.inputs['Vector']); rg = plus(rg, mul_(step(fog(22, 2., mp.outputs[0]), .60, .68), S['scratch']))
    def vec(op, a, b): n = N.new('ShaderNodeVectorMath'); n.operation = op; [L.new(x, n.inputs[i]) if not isinstance(x, tuple) else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, b))]; return n.outputs[0]
    def scale(col, k): n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; L.new(col, n.inputs[0]); (L.new(k, n.inputs['Scale']) if not isinstance(k, (int, float)) else setattr(n.inputs['Scale'], 'default_value', k)); return n.outputs[0]
    col = scale(vec('MULTIPLY', at.outputs[0], base[:3]), tint)
    if S['dirt']:
        sep = N.new('ShaderNodeSeparateXYZ'); L.new(P, sep.inputs[0]); low = mul_(math_('SUBTRACT', 1, step(plus(sep.outputs[2], mul_(math_('SUBTRACT', fog(14), .5), .5)), .02, .24)), .13 * S['dirt']); mx = N.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; L.new(low, mx.inputs[0]); L.new(col, mx.inputs[4]); mx.inputs[5].default_value = (.147, .102, .069); col = mx.outputs[1]; rg = plus(rg, mul_(low, .25))
    cm = N.new('ShaderNodeCombineXYZ'); cm.inputs[0].default_value = 0; (L.new(math_('MINIMUM', math_('MAXIMUM', rg, .05), 1), cm.inputs[1]) if not isinstance(rg, float) else setattr(cm.inputs[1], 'default_value', max(rg, .05))); cm.inputs[2].default_value = metal
    e1, e2 = N.new('ShaderNodeEmission'), N.new('ShaderNodeEmission'); e1.name, e2.name = 'E_C', 'E_O'; L.new(col, e1.inputs[0]); L.new(cm.outputs[0], e2.inputs[0])
    bs = N.new('ShaderNodeBsdfDiffuse'); bs.name = 'E_N'
    if hgt is not None: bp_ = N.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 1; bp_.inputs['Distance'].default_value = 1; L.new(hgt, bp_.inputs['Height']); L.new(bp_.outputs[0], bs.inputs['Normal'])
    N.new('ShaderNodeOutputMaterial'); return m
def mode(k):
    for m in bpy.data.materials:
        if m.name.startswith('HI_'): n = m.node_tree; n.links.new(n.nodes[k].outputs[0], next(x for x in n.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])

POST = None   # optional post(C, N, O, pos, part, px, names) -> (C, O, H): numpy painting at full atlas sharpness. C linear colour, O rough/metal in [..., 1:3], pos rest position, part index into the baked parts (-1 outside), px metres per texel, H height in metres or None
# ---------------------------------------------------------------- unwrapping: few big islands that keep their real size
def _edges(T):
    """Edges shared by exactly two triangles: (face, side, face, side) with side k running from corner k to k+1."""
    F = len(T); a = T.ravel(); b = T[:, [1, 2, 0]].ravel(); k = np.minimum(a, b).astype(np.int64) * (T.max() + 1) + np.maximum(a, b); o = np.argsort(k, kind='stable'); s = k[o]; st = np.r_[True, s[1:] != s[:-1]]; i = np.flatnonzero(st); n = np.diff(np.r_[i, len(s)]); i = i[n == 2]
    p, q = o[i], o[i + 1]; ok = a[p] == b[q]; return p[ok] // 3, p[ok] % 3, q[ok] // 3, q[ok] % 3                  # pieces that disagree on which way is out never share an island
def _corners(T, E, sew):
    """Number for every corner of every triangle: corners joined across sewn edges get the same one. This is the UV mesh."""
    f, i, g, j = (x[sew] for x in E); r = np.r_[f * 3 + i, f * 3 + (i + 1) % 3]; c = np.r_[g * 3 + (j + 1) % 3, g * 3 + j]; n = len(T) * 3
    return comps(sp.coo_matrix((np.ones(len(r), bool), (r, c)), (n, n)), directed=False)[1].reshape(-1, 3)
def _grow(nrm, area, E, L, limit):
    """First charts: neighbours that face the same way merge, best pairs first, until a chart would bend too far."""
    F = len(nrm); lab = np.arange(F); f, g = E[0], E[2]
    for it in range(60):
        n = lab.max() + 1; A = np.bincount(lab, area, n); N = np.stack([np.bincount(lab, nrm[:, k] * area, n) for k in range(3)], 1); a, b = lab[f], lab[g]; m = a != b
        if not m.any(): break
        lo, hi = np.minimum(a[m], b[m]).astype(np.int64), np.maximum(a[m], b[m]); k, inv = np.unique(lo * n + hi, return_inverse=True); sh = np.bincount(inv, L[m]); p, q = k // n, k % n; ln = np.linalg.norm(N, axis=1); M = np.linalg.norm(N[p] + N[q], axis=1); R = M / (A[p] + A[q])
        cost = (ln[p] + ln[q] - M) / np.maximum(sh, 1e-6) ** 2 + (1 - R) * .1 - .02 * sh / np.sqrt(np.minimum(A[p], A[q]) + 1e-12); ok = R > limit
        if not ok.any(): break
        p, q, cost = p[ok], q[ok], cost[ok]; best = np.full(n, np.inf); np.minimum.at(best, p, cost); np.minimum.at(best, q, cost); mu = (cost <= best[p]) & (cost <= best[q]); p, q = p[mu], q[mu]
        new = comps(sp.coo_matrix((np.ones(len(p), bool), (p, q)), (n, n)), directed=False)[1]; lab = new[lab]
    for it in range(6):                                                        # straighten the outlines: a triangle with two sides on the next chart goes over to it
        d = lab[f] != lab[g]; c = np.bincount(f[d], minlength=F) + np.bincount(g[d], minlength=F); nx = lab.copy(); o = np.full((F, 2), -1)
        o[f[d], 0] = lab[g[d]]; h = d & (o[g, 0] < 0); o[g[h], 0] = lab[f[h]]; x = f[d]; o[x, 1] = lab[g[d]]; h = d & (o[g, 0] >= 0); o[g[h], 1] = lab[f[h]]
        m = (c >= 2) & (o[:, 0] == o[:, 1]) & (o[:, 0] >= 0) & ((np.arange(F) + it) % 2 == 0); nx[m] = o[m, 0]
        if not m.any() and it > 1: break
        lab = nx
    return np.unique(lab, return_inverse=True)[1]
class _Flat:
    """As-rigid-as-possible flattening of many charts at once. X: each triangle laid flat (3 complex numbers), C: corner numbers."""
    def __init__(s, X, C):
        s.ids, c = np.unique(C, return_inverse=True); s.C = c = c.reshape(-1, 3); s.X = X; n = len(s.ids); s.w = np.empty((len(X), 3))
        for k in range(3): a, b = X[:, k] - X[:, k - 1], X[:, (k + 1) % 3] - X[:, k - 1]; z = b * np.conj(a); s.w[:, k] = np.clip(z.real / np.maximum(np.abs(z.imag), 1e-14), .05, 12)      # cotangent of the corner facing side k
        i, j, w = c.ravel(), c[:, [1, 2, 0]].ravel(), s.w.ravel(); A = sp.coo_matrix((np.r_[w, w, -w, -w], (np.r_[i, j, i, j], np.r_[i, j, j, i])), (n, n)).tocsc(); s.lu = splu(A + sp.identity(n, format='csc') * 1e-7, permc_spec='MMD_AT_PLUS_A', options=dict(SymmetricMode=True)); s.n = n
    def run(s, u, it):
        c, w, dx = s.C, s.w, s.X - s.X[:, [1, 2, 0]]; i, j = c.ravel(), c[:, [1, 2, 0]].ravel()
        for _ in range(it):
            d = u[c] - u[c[:, [1, 2, 0]]]; r = (w * d * np.conj(dx)).sum(1); r = r / np.maximum(np.abs(r), 1e-20); q = (w * dx * r[:, None]).ravel()
            b = np.stack([np.bincount(i, q.real, s.n) - np.bincount(j, q.real, s.n), np.bincount(i, q.imag, s.n) - np.bincount(j, q.imag, s.n)], 1) + 1e-7 * np.stack([u.real, u.imag], 1); z = s.lu.solve(b); u = z[:, 0] + 1j * z[:, 1]
        return u
    def stretch(s, u):
        """Largest and smallest stretch of every triangle (the smallest is negative where it folded over)."""
        e1, e2 = s.X[:, 1] - s.X[:, 0], s.X[:, 2] - s.X[:, 0]; U = u[s.C]; g1, g2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; d = e1 * np.conj(e2) - np.conj(e1) * e2; d = np.where(np.abs(d) < 1e-16, 1e-16j, d); al = np.abs((g1 * np.conj(e2) - g2 * np.conj(e1)) / d); be = np.abs((g2 * e1 - g1 * e2) / d); return al + be, al - be
def _overlap(P, tri, ch, pts, pch, ids):
    """Charts (numbers) whose own outline runs over their own surface. P triangle corners (complex), pts outline points, ids their corner number."""
    if not len(pts): return np.zeros(0, int)
    off = np.r_[0, np.cumsum(np.bincount(ch) > 0)]; cell = max(1e-5, float(np.median(np.abs(P[:, 1] - P[:, 0]))) * 2.); lo = np.minimum.reduceat if 0 else None
    x0, x1 = np.floor(P.real.min(1) / cell).astype(int), np.floor(P.real.max(1) / cell).astype(int); y0, y1 = np.floor(P.imag.min(1) / cell).astype(int), np.floor(P.imag.max(1) / cell).astype(int); nx, ny = x1 - x0 + 1, y1 - y0 + 1; n = nx * ny; f = np.repeat(np.arange(len(P)), n); k = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n)
    def key(c, x, y): return (c.astype(np.int64) * 73856093) ^ ((x + 100000).astype(np.int64) * 19349663 << 1) ^ ((y + 100000).astype(np.int64) * 83492791 << 2)
    kt = key(ch[f], x0[f] + k % nx[f], y0[f] + k // nx[f]); o = np.argsort(kt, kind='stable'); kt, f = kt[o], f[o]; kp = key(pch, np.floor(pts.real / cell).astype(int), np.floor(pts.imag / cell).astype(int)); a, b = np.searchsorted(kt, kp), np.searchsorted(kt, kp, 'right'); m = b - a; i = np.repeat(np.arange(len(pts)), m); t = f[np.repeat(a, m) + np.arange(m.sum()) - np.repeat(np.cumsum(m) - m, m)]
    ok = (ch[t] == pch[i]) & (tri[t] != ids[i][:, None]).all(1); i, t = i[ok], t[ok]; p = pts[i]; A = P[t]; cr = lambda u, v: u.real * v.imag - u.imag * v.real
    s = [cr(A[:, (k + 1) % 3] - A[:, k], p - A[:, k]) / np.maximum(np.abs(A[:, (k + 1) % 3] - A[:, k]), 1e-12) for k in range(3)]; ins = np.minimum(np.minimum(s[0], s[1]), s[2]) > 2e-4; return np.unique(pch[i[ins]])
def islands(V, T, cls=None, log=None):
    """Cuts a triangle mesh into few islands with little stretch; triangles of different class `cls` never share one. Returns (uv of every corner in metres as complex numbers, island of every triangle)."""
    t0 = time.time(); P = V[T]; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; n = np.cross(e1, e2); dbl = np.maximum(np.linalg.norm(n, axis=1), 1e-14); nr = n / dbl[:, None]; area = dbl / 2; l1 = np.maximum(np.linalg.norm(e1, axis=1), 1e-9); tx = e1 / l1[:, None]; ty = np.cross(nr, tx)
    X = np.stack([np.zeros(len(T), complex), l1 + 0j, (e2 * tx).sum(1) + 1j * (e2 * ty).sum(1)], 1); E = _edges(T)
    if cls is not None: q = cls[E[0]] == cls[E[2]]; E = tuple(x[q] for x in E)
    L = np.linalg.norm(P[E[0], E[1]] - P[E[0], (E[1] + 1) % 3], axis=1)
    S = nr.copy()                                                              # soft normals: small folds must not cut the cloth up
    W = np.maximum(area, 1e-9)
    for _ in range(6):
        q = S * W[:, None]; s = q * .5
        for k in range(3): s[:, k] += np.bincount(E[0], q[E[2], k], len(T)) + np.bincount(E[2], q[E[0], k], len(T))
        S = s / np.maximum(np.linalg.norm(s, axis=1, keepdims=True), 1e-12)
    lab = _grow(S, area, E, L, .80); uv = np.zeros((len(T), 3), complex)
    def project(F, lab):
        N = np.stack([np.bincount(lab[F], S[F, k] * area[F], lab.max() + 1) for k in range(3)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); N = N[lab[F]]; up = np.where(np.abs(N[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]); a = np.cross(up, N); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(N, a); return (P[F] * a[:, None]).sum(2) + 1j * (P[F] * b[:, None]).sum(2)
    def lay(F, C, init, it, lb, ease=1.):
        """Flattens faces F and grades each chart. Returns corner uv and the set of bad chart numbers."""
        fl = _Flat(X[F], C[F]); u = np.zeros(fl.n, complex); cnt = np.bincount(fl.C.ravel(), minlength=fl.n); u = (np.bincount(fl.C.ravel(), init.real.ravel(), fl.n) + 1j * np.bincount(fl.C.ravel(), init.imag.ravel(), fl.n)) / cnt; u = fl.run(u, it); hi, lo = fl.stretch(u); l = lb[F]; a = area[F]; m = lb.max() + 1; A = np.maximum(np.bincount(l, a, m), 1e-14)
        en = np.bincount(l, a * np.minimum((hi - 1) ** 2 + (lo - 1) ** 2, 9), m) / A; fold = np.bincount(l, a * (lo <= .02), m) / A; far = np.bincount(l, a * ((hi > 1.5) | (lo < .6)), m) / A; sm = np.exp(-A / 1e-3) + (0 if cls is None else 1.5 * np.bincount(l[~cls[F]], minlength=m) / np.maximum(np.bincount(l, minlength=m), 1))      # little and hidden pieces may stretch more: nobody sees it and every island costs vertices
        bad = (en > (.026 + .09 * sm) * ease) | (far > (.025 + .15 * sm) * ease) | (fold > .002 + .015 * sm); U = u[fl.C]
        c = fl.C; a_, b_ = c.ravel(), c[:, [1, 2, 0]].ravel(); k = np.minimum(a_, b_).astype(np.int64) * fl.n + np.maximum(a_, b_); uq, ix, ct = np.unique(k, return_index=True, return_counts=True); rim = ix[ct == 1]; lt = np.repeat(l, 3)[rim]; pa = np.r_[a_[rim], b_[rim]]; pc = np.r_[lt, lt]; pa, ii = np.unique(pa, return_index=True); pc = pc[ii]
        g = ~bad[pc]; bad[_overlap(U, c, l, u[pa][g], pc[g], pa[g])] = True; return U, bad
    for lim in (.80, .90, .96, .99, 2):                                        # charts that refuse to lie flat are cut smaller
        F = np.arange(len(T)) if lim == .80 else np.flatnonzero(isbad[lab])
        if not len(F): break
        if lim > .80:
            if lim < 2:
                mp = np.full(len(T), -1); mp[F] = np.arange(len(F)); ok = (mp[E[0]] >= 0) & (mp[E[2]] >= 0) & (lab[E[0]] == lab[E[2]]); sub = _grow(S[F] if lim < .95 else nr[F], area[F], (mp[E[0]][ok], None, mp[E[2]][ok]), L[ok], lim)
            else: sub = np.arange(len(F))
            lab[F] = lab.max() + 1 + sub; lab = np.unique(lab, return_inverse=True)[1]
        C = _corners(T, E, lab[E[0]] == lab[E[2]]); init = project(F, lab); uv[F], isbad = lay(F, C, init, 12, lab)
        if log: log(f'cut {lim}: {lab.max() + 1} charts, {int(isbad.sum())} bad {time.time() - t0:.1f}s')
    sew = lab[E[0]] == lab[E[2]]; failed = set(); ease = 1.
    for rnd in range(50):                                                      # then sew neighbours together along one seam at a time, keeping each join only if the result still lies flat
        a, b = lab[E[0]], lab[E[2]]; m = np.flatnonzero((a != b) & ~sew)
        if not len(m): break
        n = lab.max() + 1; lo, hi = np.minimum(a[m], b[m]).astype(np.int64), np.maximum(a[m], b[m]); pair = lo * n + hi; va, vb = T[E[0][m], E[1][m]], T[E[0][m], (E[1][m] + 1) % 3]     # a run of seam edges between the same two charts = one seam
        k = np.r_[pair * len(V) + va, pair * len(V) + vb] if n * n * len(V) < 9e18 else None; uq, iv = np.unique(k, return_inverse=True); q = len(m); run = comps(sp.coo_matrix((np.ones(q, bool), (iv[:q], iv[q:])), (len(uq),) * 2), directed=False)[1][iv[:q]]; run = np.unique(run, return_inverse=True)[1]
        ln = np.bincount(run, L[m]); rp = np.zeros(run.max() + 1, np.int64); rp[run] = pair; ra, rb = rp // n, rp % n; rim = np.bincount(a[m], L[m], n) + np.bincount(b[m], L[m], n); A = np.bincount(lab, area, n); gain = ln / np.minimum(rim[ra], rim[rb]) + .15 * ln / np.sqrt(np.minimum(A[ra], A[rb]) + 1e-9); used = np.zeros(n, bool); pick = []
        stamp = np.zeros(n, np.int64); np.maximum.at(stamp, lab, np.arange(len(lab))); cnt = np.bincount(lab, minlength=n)
        for r in np.argsort(-gain):
            x, y = ra[r], rb[r]
            if used[x] or used[y] or (stamp[x], cnt[x], stamp[y], cnt[y]) in failed: continue
            used[x] = used[y] = True; pick.append(r)
        if len(pick) < 12 and ease == 1: ease = 2.4; failed.clear()                 # second go with looser limits for what is still in pieces
        if not pick:
            if rnd > 2 and ease > 1: break
            continue
        pick = np.array(pick); isp = np.zeros(run.max() + 1, bool); isp[pick] = True; eg = m[isp[run]]; er = run[isp[run]]; new = np.arange(n); new[rb[pick]] = ra[pick]; lb = new[lab]; s2 = sew.copy(); s2[eg] = True; F = np.flatnonzero(used[lab]); cur = uv.copy()
        # lay b against a along the seam
        f, i, g, j = (x[eg] for x in E); sw = lab[f] != ra[er]; A0 = np.where(sw, uv[g, (j + 1) % 3], uv[f, i]); A1 = np.where(sw, uv[g, j], uv[f, (i + 1) % 3]); B0 = np.where(sw, uv[f, i], uv[g, (j + 1) % 3]); B1 = np.where(sw, uv[f, (i + 1) % 3], uv[g, j]); w = np.r_[L[eg], L[eg]]; rr = np.r_[er, er]; Z = len(rp); cb = lambda v: np.bincount(rr, v.real * w, Z) + 1j * np.bincount(rr, v.imag * w, Z); Aa, Bb = np.r_[A0, A1], np.r_[B0, B1]; W = np.maximum(np.bincount(rr, w, Z), 1e-12); ca, cb_ = cb(Aa) / W, cb(Bb) / W; rot = cb((Aa - ca[rr]) * np.conj(Bb - cb_[rr])); rot = np.where(np.abs(rot) < 1e-14, 1, rot / np.maximum(np.abs(rot), 1e-14))
        of = np.full(n, -1); of[rb[pick]] = pick; h = of[lab] >= 0; r = of[lab[h]]; cur[h] = (uv[h] - cb_[r][:, None]) * rot[r][:, None] + ca[r][:, None]
        C = _corners(T, E, s2); U, bad = lay(F, C, cur[F], 10, lb, ease); good = ~bad[ra[pick]]
        for r in pick[~good]: failed.add((stamp[ra[r]], cnt[ra[r]], stamp[rb[r]], cnt[rb[r]]))
        keep = np.zeros(n, bool); keep[ra[pick[good]]] = True; kf = keep[lb[F]]; uv[F[kf]] = U[kf]; ke = keep[lb[E[0][eg]]]; sew[eg[ke]] = True; nl = lab.copy(); nl[F[kf]] = lb[F[kf]]; lab = np.unique(nl, return_inverse=True)[1]
        if log: log(f'sew {rnd}: tried {len(pick)}, kept {int(good.sum())}, {lab.max() + 1} charts {time.time() - t0:.1f}s')
    # seams left inside one island whose two sides already lie together are closed for good
    f, i, g, j = E; gap = np.maximum(np.abs(uv[f, i] - uv[g, (j + 1) % 3]), np.abs(uv[f, (i + 1) % 3] - uv[g, j])); near = (lab[f] == lab[g]) & ~sew & (gap < .15 * L)
    if near.any():
        s2 = sew | near; C = _corners(T, E, s2); F = np.flatnonzero(np.isin(lab, np.unique(lab[f[near]]))); U, bad = lay(F, C, uv[F], 6, lab); ok = ~bad[lab[F]]; uv[F[ok]] = U[ok]; sew |= near & ~bad[lab[f]]
    C = _corners(T, E, sew); u = np.zeros(C.max() + 1, complex); cn = np.bincount(C.ravel()); u = (np.bincount(C.ravel(), uv.real.ravel()) + 1j * np.bincount(C.ravel(), uv.imag.ravel())) / cn
    return u[C], lab, C

def _pieces(V, T):
    """Number of the loose piece every triangle belongs to."""
    return comps(sp.coo_matrix((np.ones(T.size, bool), (T.ravel(), T[:, [1, 2, 0]].ravel())), (len(V),) * 2), directed=False)[1][T[:, 0]]
def _flip(o, faces):
    import bmesh
    bm = bmesh.new(); bm.from_mesh(o.data); bm.faces.ensure_lookup_table(); [bm.faces[int(i)].normal_flip() for i in faces]; bm.to_mesh(o.data); bm.free(); o.data.update()
def right_way_out(objs, allp):
    """Open pieces (rings, sheets, torn tubes) that show their back to the world are turned round, and every full-detail piece is turned to agree with its game mesh: the game draws front faces only."""
    from mathutils.bvhtree import BVHTree
    vs, ts, n, k, turned = [], [], 0, np.arange(14) + .5, 0
    for o in allp:
        if any(len(p.vertices) != 3 for p in o.data.polygons): q = o.modifiers.new('tri', 'TRIANGULATE'); bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier=q.name)
        v, t = _mesh(o); vs.append(v); ts.append(t + n); n += len(v)
    bvh = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(ts).tolist()); z = 1 - 2 * k / 14; a = np.pi * (1 + 5 ** .5) * k; D = np.stack([np.sqrt(1 - z * z) * np.cos(a), np.sqrt(1 - z * z) * np.sin(a), z], 1); rng = np.random.default_rng(5)
    for o in objs:
        v, t = _mesh(o); pc = _pieces(v, t); E = _edges(t); inner = np.bincount(E[0], minlength=len(t)) + np.bincount(E[2], minlength=len(t)); nr = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-14); c = v[t].mean(1); bad = np.zeros(pc.max() + 1, bool)
        for q in np.unique(pc[inner < 3]):
            f = np.flatnonzero(pc == q); p = v[t[f]] - v[t[f]].mean((0, 1)); ar = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum() / 2; vol = np.einsum('ij,ij->i', np.cross(p[:, 0], p[:, 1]), p[:, 2]).sum() / 6
            rim = np.sqrt(ar / len(f)) * 1.5 * (3 - inner[f]).sum()
            if rim < .9 * math.sqrt(ar) and abs(vol) > 1e-3 * ar ** 1.5: bad[q] = vol < 0; continue        # nearly closed (a rope strand, a tube): its volume tells
            f = rng.choice(f, min(40, len(f)), replace=False); w = [np.mean([bvh.ray_cast((c[i] + sg * nr[i] * .0025).tolist(), (sg * d).tolist(), .45)[0] is None for d in D[(D @ nr[i]) * 1 > .25]]) for sg in (1, -1) for i in f]; bad[q] = np.mean(w[len(f):]) > np.mean(w[:len(f)]) + .12
        if bad.any(): _flip(o, np.flatnonzero(bad[pc])); turned += int(bad.sum())
        h = bpy.data.objects.get(o.get('hi', ''))
        if h and not any(len(p.vertices) != 3 for p in h.data.polygons):
            V, T = _mesh(h); pc = _pieces(V, T); v, t = _mesh(o); near = BVHTree.FromPolygons(v.tolist(), t.tolist()); n_ = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); od = np.argsort(pc, kind='stable'); cut = np.split(od, np.flatnonzero(np.diff(pc[od])) + 1); wrong = []
            for f in cut:
                s = 0
                for i in f[::max(1, len(f) // 24)]: g = near.find_nearest(V[T[i]].mean(0).tolist()); s += 0 if g[1] is None else np.sign(np.dot(g[1], n_[i]))
                if s < 0: wrong.append(f)
            if wrong: _flip(h, np.concatenate(wrong)); turned += len(wrong)
    if turned: print('turned to face the world:', turned, 'open pieces')
def _mesh(o):
    """(vertex positions, triangles) of a triangulated part."""
    m = o.data; c = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', c); t = np.empty(len(m.loops), np.int32); m.loops.foreach_get('vertex_index', t); return c.reshape(-1, 3), t.reshape(-1, 3).astype(int)
def _seen(objs, allp, VT):
    """How open every triangle lies, 0 hidden to 1 free: ten short rays each, against everything the fighter wears, smoothed over its neighbours. Then a yes or no per triangle: worth full size in the atlas?"""
    from mathutils.bvhtree import BVHTree
    vs, ts, n = [], [], 0
    for o in allp: v, t = VT[o] if o in VT else _mesh(o); vs.append(v); ts.append(t + n); n += len(v)
    bvh = BVHTree.FromPolygons(np.concatenate(vs).tolist(), np.concatenate(ts).tolist()); k = np.arange(22) + .5; ph = np.pi * (1 + 5 ** .5) * k; z = 1 - 2 * k / 22; D = np.stack([np.sqrt(1 - z * z) * np.cos(ph), np.sqrt(1 - z * z) * np.sin(ph), z], 1); DL = D.tolist(); cast = bvh.ray_cast; out = []
    for o in objs:
        v, t = VT[o]; P = v[t]; nr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); A = np.linalg.norm(nr, axis=1); nr /= np.maximum(A, 1e-14)[:, None]; c = (P.mean(1) + nr * .0025).tolist(); up = (nr @ D.T) > .25; w = np.array([sum(cast(p, DL[j], .45)[0] is None for j in np.flatnonzero(u)) / max(1, u.sum()) for p, u in zip(c, up)]); E = _edges(t); A = np.maximum(A, 1e-9); h = None
        for i in range(8 + 12):
            if i == 8: h = w > .07; w0 = w; w = h.astype(float)                # a clean border between seen and hidden, not a speckled one
            s = w * A * 1.; q = A.copy(); np.add.at(s, E[0], (w * A)[E[2]]); np.add.at(s, E[2], (w * A)[E[0]]); np.add.at(q, E[0], A[E[2]]); np.add.at(q, E[2], A[E[0]]); w = s / q
        f = comps(sp.coo_matrix((np.ones(len(E[0]), bool), (E[0], E[2])), (len(t),) * 2), directed=False)[1]; out.append((w0, (w > .5) | (np.bincount(f, A / 2) < .012)[f]))      # small pieces are not worth a cut
    return out
HIDDEN = .14                                                                   # share of the normal atlas area for what nobody can see (insides of trousers, skin under cloth)
def unwrap(objs, allp=()):
    """Gives every part islands in metres, sized by o['texel'], an optional per-face 'texel' attribute and how hidden they are, and packs them. Prints what it got."""
    global DENSITY
    right_way_out(objs, list(allp) or objs); t0 = time.time(); VT = {}; UV, labs, splits, used = [], [], 0, 0; free = [o for o in objs if not (o.get('uvkeep') and o.data.uv_layers)]
    for o in objs: VT[o] = _mesh(o)
    seen = dict(zip(objs, _seen(objs, list(allp) or objs, VT)))
    if free:
        n = np.cumsum([0] + [len(VT[o][0]) for o in free]); uv, lab, C = islands(np.concatenate([VT[o][0] for o in free]), np.concatenate([VT[o][1] + k for o, k in zip(free, n)]), np.concatenate([seen[o][1] for o in free])); cut = np.cumsum([len(VT[o][1]) for o in free])[:-1]; got = dict(zip(free, zip(np.split(uv, cut), np.split(lab, cut), np.split(C, cut))))
    for o in objs:
        v, t = VT[o]
        if o in free: u, l, c = got[o]
        else:                                                                  # o['uvkeep']: hand-made UVs survive, each island only brought to real size
            a = np.empty(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get('uv', a); u = (a[::2] + 1j * a[1::2]).reshape(-1, 3); c = np.unique(np.stack([t.ravel(), np.round(u.real.ravel() * 1e5), np.round(u.imag.ravel() * 1e5)], 1).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1, 3); l = comps(sp.coo_matrix((np.ones(t.size, bool), (c.ravel(), c[:, [1, 2, 0]].ravel())), (c.max() + 1,) * 2), directed=False)[1][c[:, 0]]
            P = v[t]; A3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); l = np.unique(l, return_inverse=True)[1]; A2 = np.abs(((u[:, 1] - u[:, 0]) * np.conj(u[:, 2] - u[:, 0])).imag); u = u * np.sqrt(np.bincount(l, A3) / np.maximum(np.bincount(l, A2), 1e-12))[l][:, None]
        l = np.unique(l, return_inverse=True)[1]; UV.append(u); labs.append(l); splits += len(np.unique(c)); used += len(np.unique(t))
    dens = []; bend, wt = [], []
    for o, u in zip(objs, UV):                                                 # how much the cloth is pulled out of shape: edge lengths in the flat against the real ones
        v, t = VT[o]; e = np.linalg.norm(v[t] - v[t[:, [1, 2, 0]]], axis=2); q = np.abs(u - u[:, [1, 2, 0]]) / np.maximum(e, 1e-9); bend.append(np.maximum(q, 1 / np.maximum(q, 1e-3)).max(1)); wt.append(e[:, 0] * e[:, 1])
    bend, wt = np.concatenate(bend), np.concatenate(wt); i = np.argsort(bend); bend = bend[i][np.searchsorted(np.cumsum(wt[i]), wt.sum() * np.array([.5, .95]))]
    for o, u, l in zip(objs, UV, labs):
        w = np.bincount(l, seen[o][0]) / np.bincount(l); k = np.clip(w / .16, 0, 1); k = HIDDEN + (1 - HIDDEN) * k * k * (3 - 2 * k) if not o.get('uvsize') else np.ones(len(w)); q = o.data.attributes.get('texel')
        if q and q.domain == 'FACE': a = np.empty(len(l)); q.data.foreach_get('value', a); k = k * np.bincount(l, a) / np.bincount(l)
        UV[len(dens)] = u * np.sqrt(k * o.get('texel', 1.))[l][:, None]; dens.append(1)
    big = math.sqrt(.62 / sum((np.abs(((u[:, 1] - u[:, 0]) * np.conj(u[:, 2] - u[:, 0])).imag) / 2).sum() for u in UV))           # about the final size already, so the packer's margin comes out right
    for o, u, l in zip(objs, UV, labs):
        u = u * big + (np.arange(l.max() + 1) * 2.)[l][:, None]                # islands apart, so the packer tells them from each other
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        y = o.data.uv_layers.new(name='UV'); z = np.empty(u.size * 2); z[::2], z[1::2] = u.real.ravel(), u.imag.ravel(); y.data.foreach_set('uv', z)
    for q in bpy.context.view_layer.objects: q.select_set(False)
    for o in objs: o.hide_set(False); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, rotate_method='ANY', scale=True, shape_method='CONCAVE', margin_method='ADD', margin=.0022); bpy.ops.object.mode_set(mode='OBJECT')
    fill = 0; real = []; ar = []
    for o in objs:
        v, t = VT[o]; a = np.empty(len(o.data.loops) * 2); o.data.uv_layers[0].data.foreach_get('uv', a); u = (a[::2] + 1j * a[1::2]).reshape(-1, 3); A2 = np.abs(((u[:, 1] - u[:, 0]) * np.conj(u[:, 2] - u[:, 0])).imag) / 2; P = v[t]; A3 = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) / 2; fill += A2.sum(); real.append(A2 / np.maximum(A3, 1e-12)); ar.append(A2)
    r, w = np.concatenate(real), np.concatenate(ar); i = np.argsort(r); DENSITY = SIZE * math.sqrt(r[i][np.searchsorted(np.cumsum(w[i]), w.sum() / 2)]); n = sum(l.max() + 1 for l in labs)
    print(f'unwrap: {n} islands, {splits / used:.3f} x vertices, {fill * 100:.0f} % of the atlas used, {DENSITY:.0f} texels per metre at {SIZE}, stretch {bend[0]:.2f} x typical and under {bend[1]:.2f} x for 95 %, {time.time() - t0:.1f} s')

def curvature(c, e, n):
    """How sharply a mesh bends at each vertex, -1 deep crease to 1 sharp ridge: full at a 7 mm radius, nothing above 40 mm. Looks about 3 mm around."""
    a, b = e[:, 0], e[:, 1]; d = c[a] - c[b]; q = np.maximum((d * d).sum(1), 1e-10); m = len(c); w = np.maximum(np.bincount(a, minlength=m) + np.bincount(b, minlength=m), 1)
    k = (np.bincount(a, (d * n[a]).sum(1) / q, m) - np.bincount(b, (d * n[b]).sum(1) / q, m)) / w; it = int(np.clip((.003 / max(np.sqrt(np.median(q)), 1e-4)) ** 2, 1, 12))
    for _ in range(it): k = .4 * k + .6 * (np.bincount(a, k[b], m) + np.bincount(b, k[a], m)) / w
    return np.sign(k) * np.clip((np.abs(k) - 12) / 58, 0, 1)

def atlas(parts, out):
    """parts: low parts, each with o['hi'] = name of its full-detail twin. Leaves a UV layer on them and writes the maps next to `out`.
    o['ex'] = 'name|name': objects that exist only on the full-detail side of this part (stitches, zips, buttons), each with its own material, at most 8 mm proud."""
    from PIL import Image
    t0 = time.time(); P = [o for o in parts if not raw(o)]; sc = bpy.context.scene; unwrap(P, parts); tu = time.time() - t0
    def solo(o):
        q = o.copy(); q.data = o.data.copy(); bpy.context.scene.collection.objects.link(q); q.hide_render = q.hide_viewport = False; q.hide_set(False); q.vertex_groups.clear(); q.modifiers.clear(); q.parent = None; return q
    def join(a, name):
        for q in bpy.context.view_layer.objects: q.select_set(False)
        for o in a: o.select_set(True)
        bpy.context.view_layer.objects.active = a[0]; bpy.ops.object.join(); a[0].name = name; return a[0]
    lows, highs, flat = [[], []], [[], []], []                                 # [normal, tight]: o['tight'] = 1 bakes with a close cage (faces, hands), so lips and fingers don't pick up each other
    for i, o in enumerate(P):                                                  # every part is baked on its own spot, so layers never pick up each other's detail
        h = bpy.data.objects.get(o.get('hi', '')) or o; l, h2, f = solo(o), solo(h), solo(o); off = np.array([4. * (i % 12), 4. * (i // 12), 0])
        g = 1 if o.get('tight') else 0
        up = [h2] + [solo(bpy.data.objects[x]) for x in str(o.get('ex', '')).split('|') if x in bpy.data.objects]
        for q in [l] + up:
            c = np.empty(len(q.data.vertices) * 3); q.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
            if q is not l:
                for k in ('rest', 'curv'):
                    if q.data.attributes.get(k): q.data.attributes.remove(q.data.attributes[k])
                a = q.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', c.ravel()); e = np.empty(len(q.data.edges) * 2, np.int32); q.data.edges.foreach_get('vertices', e); n = np.empty(len(c) * 3); q.data.vertices.foreach_get('normal', n)
                a = q.data.attributes.new('curv', 'FLOAT', 'POINT'); a.data.foreach_set('value', curvature(c, e.reshape(-1, 2), n.reshape(-1, 3))); ms = [hi_material(m or o.data.materials[0]) for m in q.data.materials] or [hi_material(o.data.materials[0])]; ix = np.empty(len(q.data.polygons), np.int32); q.data.polygons.foreach_get('material_index', ix); q.data.materials.clear(); [q.data.materials.append(m) for m in ms]; q.data.polygons.foreach_set('material_index', np.minimum(ix, len(ms) - 1))
            q.data.vertices.foreach_set('co', (c + off).ravel()); q.data.update()
        lows[g].append(l); highs[g] += up; flat.append(f)
    pairs = [(join(lows[g], 'LOW%d' % g), join(highs[g], 'HIGH%d' % g), (.012, .03) if g == 0 else (.0025, .006)) for g in (0, 1) if lows[g]]; fl = join(flat, 'FLAT'); made = [x for p in pairs for x in p[:2]] + [fl]; lo = pairs[0][0]; hi = pairs[0][1]; print('bake', len(P), 'parts', sum(len(p[0].data.polygons) for p in pairs), 'low', sum(len(p[1].data.polygons) for p in pairs), 'high tris', round(time.time() - t0, 1), 's, unwrap', round(tu, 1))
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.use_denoising = False; sc.render.bake.margin = 6
    hid = {o: o.hide_render for o in bpy.data.objects if o not in made}
    for o in bpy.data.objects: o.hide_render = True
    def img(name): i = bpy.data.images.new(name, SIZE, SIZE, alpha=False, float_buffer=True); i.colorspace_settings.name = 'Non-Color'; return i
    def target(ob, im, where=0):
        m = bpy.data.materials.new('BK'); m.use_nodes = True
        if where is None or where == 0:                                        # emits its own place in the world
            g = m.node_tree.nodes.new('ShaderNodeNewGeometry'); e = m.node_tree.nodes.new('ShaderNodeEmission'); m.node_tree.links.new(g.outputs['Position'], e.inputs[0]); m.node_tree.links.new(e.outputs[0], next(x for x in m.node_tree.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
        n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n; ob.data.materials.clear(); ob.data.materials.append(m)
        ix = np.zeros(len(ob.data.polygons), dtype=int); ob.data.polygons.foreach_set('material_index', ix)
    wl = sc.world or bpy.data.worlds.new('w'); sc.world = wl; far0 = wl.light_settings.distance
    def run(kind, sh, smp, cast=True, margin=6):
        """One map. cast: from the full-detail twins onto the game mesh; otherwise straight from the game mesh itself."""
        im = img('bk' + kind + str(sh)); first = True
        if sh: mode(sh)
        for lo, hi, (ex, far) in (pairs if cast or kind == 'EMIT' else [(fl, None, (0, 0))]):
            target(lo, im, None if cast or kind != 'EMIT' else sh)
            for q in bpy.context.view_layer.objects: q.select_set(False)
            if cast: hi.hide_render = False; hi.select_set(True)
            lo.hide_render = False; lo.select_set(True); bpy.context.view_layer.objects.active = lo; sc.cycles.samples = smp
            bpy.ops.object.bake(type=kind, use_clear=first, margin=margin, **(dict(use_selected_to_active=True, cage_extrusion=ex, max_ray_distance=far) if cast else {})); first = False; lo.hide_render = True
            if hi: hi.hide_render = True
        a = np.empty(SIZE * SIZE * 4, dtype=np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(SIZE, SIZE, 4)[::-1, :, :3].copy()
    C = run('EMIT', 'E_C', 2); O = run('EMIT', 'E_O', 2); N_ = run('NORMAL', 'E_N', 4); wl.light_settings.distance = .03; fine = run('AO', None, max(8, AOS // 2))[:, :, 0]; wl.light_settings.distance = far0
    W = run('EMIT', None, 1, False, 0); face = np.abs(W).sum(2) > 1e-6; hit = face & (O[:, :, 1] > .02); up = hit & (N_[:, :, 2] > .58); miss = face & ~up; C, O, fine = _fill((C, O, fine[:, :, None]), hit); N_, = _fill((N_,), up); fine = fine[:, :, 0]         # a normal that points into the cloth means the ray met a fold from behind
    print(f'rays that found no full-detail surface: {miss.sum() / max(1, face.sum()) * 100:.1f} %')
    if POST:                                                                   # where on the body each texel sits, for painting
        idx = np.round(W / 4).astype(int); part = np.where(W[:, :, 2] > -1, idx[:, :, 0] + 12 * idx[:, :, 1], -1); pos = W - np.stack([4. * idx[:, :, 0], 4. * idx[:, :, 1], 0 * W[:, :, 2]], 2); part[~face | (np.abs(pos[:, :, :2]).max(2) > 1.4) | (part >= len(P))] = -1
        du, dv = np.linalg.norm(np.roll(pos, -1, 1) - pos, axis=2), np.linalg.norm(np.roll(pos, -1, 0) - pos, axis=2); px = np.clip(np.minimum(du, dv), 1e-5, .01); px = np.where(part >= 0, px, 1)
        C, O, H = POST(C, N_, O, pos, part, px, [p.name.split('.')[0] for p in P])
        if H is not None:
            gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px), (np.roll(H, 1, 0) - np.roll(H, -1, 0)) / (2 * px); n = N_ * 2 - 1; n[:, :, 0] -= gx; n[:, :, 1] -= gy; N_ = np.where((part >= 0)[:, :, None], n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6) * .5 + .5, N_)
    for o in parts:
        if raw(o) and surf(o.data.materials[0]) not in ('flame', 'glow'): o.hide_render = False
    fl.hide_render = False; A = run('AO', None, AOS, False)[:, :, 0]
    from PIL import ImageFilter
    A = np.asarray(Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
    near = np.clip(fine, 0, 1); near = np.asarray(Image.fromarray((near * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)), dtype=np.float32) / 255; A = A * (.45 + .55 * near)
    metal = O[:, :, 2:3]; C = C * (1 - .38 * (1 - near[:, :, None]))    # contact shade under stitches, hems and layers: the game's occlusion only dims ambient light, this also holds under the key light
    lum = np.maximum(C.max(2, keepdims=True), 1e-5); k = np.minimum(1, ALBEDO[1] / lum); C = np.where(metal > .5, C, C * k + np.maximum(0, ALBEDO[0] - lum * k) * .8)
    srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 0) ** (1 / 2.4) - .055)
    stem = out.replace('.glb', ''); q8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8); pad = lambda *a: _fill(a, face)        # the empty space takes the colour of its neighbours: no dark seams from far away, and smaller files
    C, N_, O = pad(C, N_, np.stack([A, O[:, :, 1], O[:, :, 2]], 2))
    Image.fromarray(q8(srgb(np.clip(C, 0, 1)))).save(stem + '_c.png'); Image.fromarray(q8(N_)).save(stem + '_n.png'); Image.fromarray(q8(O)).save(stem + '_o.png')
    for o in made: bpy.data.objects.remove(o)
    for o, h in hid.items(): o.hide_render = h
    for o in P:                                                                # the maps carry the colour now
        b = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [o.data.materials[0].node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (1, 1, 1, 1); o.data.materials[0]['mapped'] = 1
    print('baked', SIZE, 'in', round(time.time() - t0), 's'); return P

def _fill(maps, ok):
    """Fills the texels outside the mask `ok` from the nearest good ones, smoothly, coarse to fine."""
    w = [ok.astype(np.float32)[:, :, None]]; out = []; half = lambda a: (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
    for a in maps:
        st = [(a * w[0], w[0])]
        while st[-1][0].shape[0] > 1 and st[-1][0].shape[0] % 2 == 0: x, y = st[-1]; st.append((half(x), half(y)))
        x, y = st[-1]; r = x / np.maximum(y, 1e-6)
        for x, y in st[-2::-1]: r = np.repeat(np.repeat(r, 2, 0), 2, 1); p = np.pad(r, ((1, 1), (1, 1), (0, 0)), 'edge'); r = p[1:-1] * .5 + (p[:-2] + p[2:]) * .25; r = r[:, 1:-1] * .5 + (r[:, :-2] + r[:, 2:]) * .25; k = np.minimum(y * 4, 1) if y is not w[0] else y; r = r * (1 - k) + k * x / np.maximum(y, 1e-6)
        out.append(r.astype(np.float32))
    return out
def show(P, out):
    """Wires the finished maps into the preview materials, so the studio picture shows what the game gets."""
    stem = out.replace('.glb', ''); done = set()
    for o in P:
        m = o.data.materials[0]
        if m.name in done: continue
        done.add(m.name); t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        def im(k, srgb): n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f'{stem}_{k}.png', check_existing=True); n.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; return n
        c, n, r = im('c', True), im('n', False), im('o', False); sp = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(r.outputs[0], sp.inputs[0]); nm = t.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'UV'; t.links.new(n.outputs[0], nm.inputs['Color'])
        t.links.new(c.outputs[0], b.inputs['Base Color']); t.links.new(sp.outputs[1], b.inputs['Roughness']); t.links.new(sp.outputs[2], b.inputs['Metallic']); t.links.new(nm.outputs[0], b.inputs['Normal'])
