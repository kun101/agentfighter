"""Jipity, the Generative Architect: an athletic woman in emerald, black and brass armour with two machine arms, silver-black hair swept to one side and glowing
braids on the other, crossed belts and a torn emerald skirt. This file makes the body, the rig, the colours and the surfaces that the armour is laid on;
jip_head, jip_torso, jip_arms, jip_legs and jip_skirt make the pieces. Quick pictures of one module: /home/user/work3d/jip/jip.sh"""
import plates
from plates import *
import types, importlib, functools
MODULES = ('head', 'torso', 'arms', 'legs', 'skirt'); SHARE = dict(head=18800, torso=7600, arms=8200, legs=8600, skirt=3900)     # triangles each module may use in the game
# ---------------------------------------------------------------- colours, sampled from the picture
HEX = dict(green='#0E6643', lime='#178556', deep='#073B27', teal='#0B5E47', black='#15191B', coal='#0B0D0E', gun='#3B4447', gunl='#5B666A', gund='#23292B', steel='#AEB9BB', brass='#BD9F70', bronze='#6A5638', bone='#DAD6C6', rubber='#131719', suit='#1A1F22', leather='#1E2021', strap='#2A2A29', cloth='#0F7355', clothd='#0A4636',
    skin='#EBBE9F', lip='#B8655F', hair='#15181B', silver='#9FB0B0', tip='#7FBFA6', glow='#22F09A', hot='#D6FFEC')
C = {k: hexc(v) for k, v in HEX.items()}
HAND = 1.16                                                                     # her machine hands are a little larger than life
def materials():
    """Few materials, many colours: the colour comes from the vertex paint, so the whole fighter is a dozen draw calls."""
    W = (1, 1, 1); M = dict(paint=material('main_enamel', W, .24), satin=material('dark_enamel', W, .36), metal=material('trim_metal', W, .30, 1), rubber=material('dark_rubber', W, .50), leather=material('gear_leather', W, .46), cloth=material('skirt_satin', W, .58),
        skin=material('face_flesh', W, .46), hair=material('face_hair', W, .40), lash=material('face_lash_hair', C['coal'], .5), eye=material('face_glass', W, .07), glow=material('line_glow', W, 1, 0, W)); S = bake.SURFACES; r = bake.recipe
    S['main_enamel'] = dict(r('main_enamel'), noise=[(70, .03, .05, .05), (9, 0, .08, .05)], wear=.5, dip=.45, scratch=.10, dirt=.15); S['dark_enamel'] = dict(r('dark_enamel'), noise=[(70, .04, .07, .10), (9, 0, .12, .09)], wear=.8, dip=.4, scratch=.16, dirt=.3)
    S['trim_metal'] = dict(r('trim_metal'), wear=.7, dip=.55); S['gear_leather'] = dict(r('gear_leather'), wear=.9, dirt=.4)
    S['face_flesh'] = dict(noise=[(60, .02, .03, .05), (7, 0, .03, .05)], dip=.10); S['face_hair'] = S['face_glass'] = S['face_lash_hair'] = dict(noise=[], dip=0); return M
# ---------------------------------------------------------------- forms
class Form(Round):
    """A Round whose radii were reworked: fn(R, angles, heights) -> R. Smooth shells over the living shape."""
    def __init__(s, src, fn): s.__dict__.update(src.__dict__); s.R = fn(src.R.copy(), np.arange(s.nu) * 360 / s.nu, np.linspace(s.v0, s.v1, s.nv) + s.z0); s.k = (math.pi / 180 * float(s.R.mean()), 1.)
def taut_row(r, k=1.):
    """Radii of one cross section, pulled taut over hollows like a hard shell (k = how far)."""
    from scipy.spatial import ConvexHull
    n = len(r); a = np.arange(n) * 2 * np.pi / n; P = np.stack([r * np.cos(a), r * np.sin(a)], 1); H = P[ConvexHull(P).vertices]; A, B = H, np.roll(H, -1, 0); D = np.stack([np.cos(a), np.sin(a)], 1); E = B - A; den = D[:, :1] * E[None, :, 1] - D[:, 1:] * E[None, :, 0]
    with np.errstate(all='ignore'): t = (A[None, :, 0] * E[None, :, 1] - A[None, :, 1] * E[None, :, 0]) / den; u = (A[None, :, 0] * D[:, 1:] - A[None, :, 1] * D[:, :1]) / den
    t[~((u > -1e-6) & (u < 1 + 1e-6) & (t > 0))] = np.nan; h = np.nanmax(t, 1); return r + (np.where(np.isfinite(h), h, r) - r) * k
def context():
    """Everything the modules share: joints, body, rig, colours, and the surfaces trunk / chest (taut) / front / back / limb."""
    reset(); [v.clear() for v in plates.MARKS.values()]; PAINT.clear(); J = dict(J_FEMALE); cage = load_body('female'); F = finger_joints(cage, J); w = np.array(J['wrist']); F = [[w + (np.array(c) - w) * HAND for c in f] for f in F]; J['hand'] = tuple(w + (np.array(J['hand']) - w) * HAND); body = load_body('female', 1); mods = [importlib.import_module('jip_' + m) for m in MODULES]
    x = types.SimpleNamespace(J=J, F=F, body=body, M=materials(), C=C, mods=dict(zip(MODULES, mods))); ch = [c for m in mods if hasattr(m, 'chains') for c in m.chains(x)]; own = tuple(c['name'] for c in ch); x.chains = {c['name']: c for c in ch}
    x.rig = build_rig(J, fingers=F, chains=ch); auto_weights(cage, x.rig, lambda b: not b.startswith(own)); copy_weights(cage, body, 1); bpy.data.objects.remove(cage); bpy.context.view_layer.update(); x.bvh = bvh_of(body)
    nm, W = weights_of(body); arm = W[:, [i for i, n in enumerate(nm) if n.startswith(('uarm', 'farm', 'hand', 'f0', 'f1', 'f2', 'f3', 'f4'))]].sum(1); t = dup(body, 'form'); bm = bmesh.new(); bm.from_mesh(t.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if arm[v.index] > .6 or v.co.z < .78 or v.co.z > 1.47], context='VERTS'); bm.to_mesh(t.data); bm.free(); smooth_mod(t, .5, 10); x.form = bvh_of(t); bpy.data.objects.remove(t); bpy.context.view_layer.update()
    x.trunk = Round(x.form, (0, -.03, .84), (0, -.005, 1.385), front0=True, lo=0, hi=0, soft=(1.6, 1.6), nu=120, nv=90, reach=.26, rmin=.05, z0=.84)
    def chest(R, a, z): k = smoothstep(1.05, 1.12, z) * smoothstep(1.40, 1.36, z); return gaussian_filter(np.array([taut_row(r, q) for r, q in zip(R, k)]), (1.8, 2.2), mode=('nearest', 'wrap'))
    x.chest = Form(x.trunk, chest); x.front, x.back, x.yoke = Ray(x.form, 'front'), Ray(x.form, 'back'), Ray(x.form, 'yoke'); x.at = lambda k, s=1: V((J[k][0] * s, J[k][1], J[k][2])); x.limb = {}
    for s, L in ((1, 'L'), (-1, 'R')):
        for n, a, b in (('thigh', 'hip', 'knee'), ('shin', 'knee', 'ankle')): x.limb[f'{n}.{L}'] = Round(x.bvh, x.at(a, s), x.at(b, s), s, reach=.15, rmax=.118)
    return x
def on_detail(parts):
    """plates.post, with every texel's place moved from the thin game mesh onto the detailed twin first: on round plates the two lie some mm apart and the marks would miss."""
    H = {}; plates.MARKS['fill'][:] = [(l[0], max(l[1], .0014), *l[2:]) for l in plates.MARKS['fill']]       # wide enough to cover fully on coarse texels too
    for o in parts:
        h = bpy.data.objects.get(o.get('hi', ''))
        if h: H.setdefault(o.name.split('.')[0], []).append((co(h), normals(h)))
    H = {k: (np.concatenate([a for a, _ in v]), np.concatenate([b for _, b in v])) for k, v in H.items()}
    def post(C_, N_, O, pos, part, px, names):
        pos = pos.copy()
        for n in dict.fromkeys(names):
            if n not in H: continue
            m = np.isin(part, [i for i, k in enumerate(names) if k == n])
            if not m.any(): continue
            P, (v, q) = pos[m].astype(float), H[n]; d, j = cKDTree(v).query(P, k=4, distance_upper_bound=.025, workers=2); ok = np.isfinite(d[:, 0]); j = np.where(np.isfinite(d), j, j[:, :1]); j[~ok] = 0; w = 1 / np.maximum(np.where(np.isfinite(d), d, 1e3), 1e-5) ** 2; w /= w.sum(1, keepdims=True)
            c = (v[j] * w[..., None]).sum(1); nn = q[j[:, 0]]; off = ((P - c) * nn).sum(1); P[ok] -= (nn * off[:, None])[ok]; pos[m] = P
            print('marks on', n, 'moved %.1f mm at most, %.1f typical' % (np.abs(off[ok]).max() * 1e3 if ok.any() else 0, np.median(np.abs(off[ok])) * 1e3 if ok.any() else 0))
        return plates.post(C_, N_, O, pos, part, px, names)
    return post
def build(out, prev=None):
    only = [m for m in os.environ.get('ONLY', '').split(',') if m] or MODULES; x = context(); parts = []
    for m in only: new = merge(x.mods[m].parts(x)); [o.__setitem__('mod', m) for o in new]; parts += new; print('module', m, 'parts', len(new))
    for m in only: print(m, end=': '); budget([o for o in parts if o['mod'] == m], SHARE[m])
    for o in parts: 'sharp_edge' in o.data.attributes and o.data.attributes.remove(o.data.attributes['sharp_edge'])                      # the crisp edges are in the maps, the game mesh is smooth
    bake.POST = on_detail(parts); bake_ao(parts, 32, .28, skip=('glow',))
    if prev: preview(prev, ((20, .95, 4., None), (-30, 1.25, 2.3, None), (165, .95, 4., None)), res=(620, 900), samples=8)
    return finish(parts, x.rig, out)
