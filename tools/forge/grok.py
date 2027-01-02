"""Grokium, the Windmaster: a lean capoeirista in a glossy black helmet with two glowing wind blades crossed on the visor, a long black coat with grey lapels
and torn tails, a crossed kimono over chest tiles, silver bracers with lights in the palms, a grey cloth belt with flying ends, full trousers and heavy boots.
This file makes the body, the rig, the colours and the rest shape of everything that hangs; grk_head, grk_coat, grk_arms and grk_legs make the pieces.
Quick pictures beside the owner's picture: /home/user/work3d/grk/grk.sh look <module> [views]"""
from grk_tools import *
import types, importlib
MODULES = ('head', 'coat', 'arms', 'legs', 'core'); SHARE = dict(core=3000, head=6500, coat=15000, arms=10500, legs=12500)
def materials():
    """Colour comes from the vertex paint (all bases are white), so one material carries many colours and the game draws few pieces."""
    W = (1, 1, 1); M = dict(shell=material('head_enamel', W, .045), steel=material('trim_metal', W, .34, .8), silver=material('accent_metal', W, .30, .45), gun=material('glove_metal', W, .42, .5), rub=material('seal_rubber', W, .5), coat=material('main_ripstop', W, .78),
        lining=material('lining_linen', W, .96), grey=material('collar_leather', W, .56), gi=material('kimono_gi', W, .80), pants=material('pants_ripstop', W, .78), lea=material('gear_leather', W, .44), belt=material('belt_linen', W, .88), glow=material('line_glow', W, 1, 0, W), halo=material('halo_glow', W, 1, 0, W), th=material('thread_satin', W, .5))
    S = bake.SURFACES; r = bake.recipe; bake.RAW_NAMES.update({'head_enamel', 'halo_glow'})
    S['main_ripstop'] = dict(r('main_ripstop'), noise=[(60, .15, .10, .20), (16, .1, .14, .16), (5, 0, .16, .12)], wear=1.5, dip=.45, dirt=.35)          # waxed cotton: rubbed bright on the folds
    S['pants_ripstop'] = dict(r('pants_ripstop'), wear=1.3, dip=.42, dirt=.5); S['lining_linen'] = dict(r('lining_linen'), wear=.7, dirt=.5); S['belt_linen'] = dict(r('belt_linen'), wear=.8, dip=.5, dirt=.25)
    S['collar_leather'] = dict(r('collar_leather'), mm=500, bump=.4, noise=[(50, .1, .08, .16), (14, .05, .12, .14), (5, 0, .10, .10)], wear=.5, dip=.35, dirt=.2); S['gear_leather'] = dict(r('gear_leather'), wear=1.4, dirt=.4)
    S['accent_metal'] = dict(r('accent_metal'), noise=[(30, 0, .06, .16), (6, 0, .10, .14)], wear=.8, dip=.5, scratch=.12); S['glove_metal'] = dict(r('glove_metal'), wear=1.3, dip=.6)
    return M
# ---------------------------------------------------------------- the rest shape of the coat below the waist. phi: degrees from the front, + = his left; s: metres of cloth down from the waist seam
WAIST = 1.035; PHI = (54., 105., 158.); LEN = (.84, .66, .62)                                                                           # where the three strings of bones per side hang, and how long the cloth is there
class Skirt:
    def __init__(s, trunk):
        s.t = trunk; zs = np.linspace(WAIST, .78, 24); s.phi = np.arange(0, 361, 5.); R = np.array([[trunk.r(p, z) for p in s.phi] for z in zs]); R = np.maximum.accumulate(R, 0); d = np.linspace(0, .9, 46); zz = WAIST - d; B = np.stack([np.interp(-zz, -zs, R[:, i]) for i in range(len(s.phi))], 1)
        side = np.abs(np.sin(s.phi * D2R)); fl = (.030 + d[:, None] * (.20 + .10 * (1 - side))) + .10 * side * np.clip(d[:, None] - .34, 0, 1) * 1.5; s.R = gaussian_filter1(B + .026 + fl * smoothstep(0, .10, d)[:, None]); s.d = d
    def r(s, phi, q): p = (phi % 360) / 5; i = int(p); f = p - i; c = s.R[:, i] * (1 - f) + s.R[:, i + 1] * f; return float(np.interp(q, s.d, c))
    def at(s, phi, q, lift=0.): r = s.r(phi, q) + lift; a = phi * D2R; return V((math.sin(a) * r, s.t.a.y - math.cos(a) * r, WAIST - q * .985))
def gaussian_filter1(A):
    from scipy.ndimage import gaussian_filter
    return gaussian_filter(A, (1.5, 1.0), mode=('nearest', 'wrap'))
KNOT = V((.002, -.170, 1.026)); HIPK = V((.196, -.030, 1.035))                                                                             # the knot in front, and where the ribbons leave his left hip
def chains(sk):
    """Everything that swings: six strings in the coat, two belt ends, two ribbons at the hip, two at the left arm."""
    out = []
    for k, sg in (('R', -1), ('L', 1)):
        for n, p, L in zip(('cf', 'cs', 'cb'), PHI, LEN): out.append(dict(name=n + k, parent='hips', pts=[sk.at(sg * p, q * L) for q in (.02, .25, .50, .75, 1)]))
    fall = lambda p, ds: [V(p)] + [V(p) + V(d) for d in ds]
    out.append(dict(name='sashR', parent='hips', pts=fall(KNOT + V((-.016, -.006, -.014)), [(-.030, -.020, -.095), (-.060, -.028, -.20), (-.080, -.028, -.31), (-.095, -.022, -.42)]))); out.append(dict(name='sashL', parent='hips', pts=fall(KNOT + V((.016, -.006, -.014)), [(.022, -.020, -.10), (.032, -.030, -.21), (.040, -.028, -.33), (.046, -.022, -.45)])))
    out.append(dict(name='hipA', parent='hips', pts=fall(HIPK, [(.072, .030, -.10), (.120, .050, -.22), (.150, .060, -.35), (.168, .065, -.49)]))); out.append(dict(name='hipB', parent='hips', pts=fall(HIPK + V((-.004, .03, 0)), [(.066, .045, -.08), (.106, .070, -.17), (.130, .085, -.27), (.142, .095, -.38)])))
    return out
def arm_chains(J):
    a, b = V(J['shoulder']), V(J['elbow']); p = a.lerp(b, .72) + V((.050, .030, 0)); return [dict(name='armA', parent='uarm.L', pts=[p, p + V((.040, .060, -.04)), p + V((.065, .120, -.14)), p + V((.075, .160, -.27))]), dict(name='armB', parent='uarm.L', pts=[p + V((0, 0, -.012)), p + V((.030, .045, -.06)), p + V((.045, .085, -.14)), p + V((.050, .110, -.23))])]
def broaden(body):
    """A thicker chest and a waist that hardly narrows, as in the picture: the trunk swells away from its middle line, most at the back and sides."""
    def f(p, n):
        a = float(smoothstep(.20, .165, abs(p.x))); w = float(smoothstep(.93, 1.02, p.z)) * float(smoothstep(1.27, 1.14, p.z)); c = float(smoothstep(1.12, 1.24, p.z)) * float(smoothstep(1.42, 1.33, p.z)); side = abs(n.x); return a * (w * (.010 + .018 * side) + c * (.010 + .002 * side))
    displace(body, f)
def context():
    x = types.SimpleNamespace(); reset(); x.J = J = dict(J_MALE); x.body = body = load_body('male'); brawn(body, .026, .014, .006, .020, .016); broaden(body); x.F = finger_joints(body, J); x.M = materials()
    t = dup(body, 'form'); P = co(t); ar = (np.abs(P[:, 0]) > .205) & (P[:, 2] > .6); bm = bmesh.new(); bm.from_mesh(t.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[v for v in bm.verts if ar[v.index] or v.co.z < .76 or v.co.z > 1.47], context='VERTS'); bm.to_mesh(t.data); bm.free(); smooth_mod(t, .5, 10); x.form = bvh_of(t); bpy.data.objects.remove(t); bpy.context.view_layer.update()
    x.bvh = bvh_of(body); x.trunk = Round(x.form, (0, .0, .80), (0, .0, 1.42), front0=True, z0=.80, reach=.3, rmax=.25); x.sk = Skirt(x.trunk); x.chains = chains(x.sk) + arm_chains(J); x.rig = build_rig(J, fingers=x.F, chains=x.chains); loose = tuple({c['name'] for c in x.chains}); auto_weights(body, x.rig, lambda b: not b.startswith(loose))
    x.ch = {c['name']: ([f"{c['name']}{i}" for i in range(len(c['pts']) - 1)], c['pts']) for c in x.chains}; return x
def build(out, prev=None):
    only = [m for m in os.environ.get('ONLY', '').split(',') if m] or MODULES; x = context(); parts = []; bake.POST = plates.post
    for m in only:
        q = importlib.import_module('grk_' + m).build(x); [o.__setitem__('mod', m) for o in q]; parts += q; print('module', m, len(q), 'parts')
    sweep(parts); budget(parts, 47500 if only == MODULES else sum(SHARE[m] for m in only)); sweep(parts)
    for m in only: print('module', m, 'tris', sum(len(o.data.polygons) for o in parts if o.get('mod') == m))
    bake_ao(parts, 32, .3, skip=('glow', 'glass', 'enamel'))
    if prev: preview(prev, ((0, 1.0, 4.2, None), (-35, 1.15, 2.0, None), (-60, .55, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, x.rig, out)
