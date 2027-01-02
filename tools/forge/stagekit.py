"""Stage kit. Builds a set in Blender and path-traces it layer by layer from the fight camera. In the game every layer stands at its
real distance, so the background keeps film lighting yet shifts with true parallax. X = along the fight, Y = away from the camera, Z = up; fighters stand at Y = 0."""
import bpy, bmesh, math, random, os, re, sys, json, base64, io, subprocess
import numpy as np
from mathutils import Vector as V, Matrix, noise
sys.path.insert(0, os.path.dirname(__file__))
from core import reset, link, active, from_data, co, set_co, mod, solidify, bevel, decimate, join, smoothstep, tube, sphere, cyl, torus, hexc, spline, sheet, ring_sheet, face_out, weld, remesh, displace, fbm, smooth_mod
PH = '/home/user/work3d/ph'; LAY = {}; MATS = {}; CACHE = {}; R = random.Random(7)
EYE, DIST, HX, Y0, Y1 = 1.42, 9.2, 1.05, -.25, .62
KIT = {}; FONTS = '/home/user/work3d/stagekit/fonts'
def start(seed=7): reset(); LAY.clear(); MATS.clear(); CACHE.clear(); BOX.clear(); R.seed(seed); KIT.clear(); KIT.update(live={}, air=[], deco=[], floor=None, crowd=None, wall=[], shards=None, proxy=[])
def add(layer, *obs):
    for o in obs: LAY.setdefault(layer, []).append(o)
    return obs[0] if len(obs) == 1 else obs
def nt(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
def pm(name, col='#888888', rough=.6, metal=0., emit=0., coat=0., vary=0.):
    k = (name, col, rough, metal, emit); 
    if k in MATS: return MATS[k]
    m, t, b = nt(name); c = hexc(col); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    if emit: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = emit
    if vary:
        n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.3; n.inputs['Detail'].default_value = 8; g = t.nodes.new('ShaderNodeTexCoord'); t.links.new(g.outputs['Object'], n.inputs['Vector']); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = vary; x.inputs[6].default_value = (*c, 1); t.links.new(n.outputs['Color'], x.inputs[7]); t.links.new(x.outputs[2], b.inputs['Base Color'])
    MATS[k] = m; return m
def tx(name, size=2., tint='#ffffff', rough=1., bump=1., metal=0., gloss=None, coat=0.):
    """Scanned surface, box-projected in metres so nothing needs UVs."""
    k = (name, size, tint, rough, bump, metal, gloss)
    if k in MATS: return MATS[k]
    m, t, b = nt(name); g = t.nodes.new('ShaderNodeNewGeometry'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; t.links.new(g.outputs['Position'], mp.inputs['Vector'])
    def im(f, srgb):
        p = f'{PH}/{name}/{f}.jpg'
        if not os.path.exists(p): return None
        n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(p, check_existing=True); n.image.colorspace_settings.name = 'sRGB' if srgb else 'Non-Color'; n.projection = 'BOX'; n.projection_blend = .2; t.links.new(mp.outputs[0], n.inputs['Vector']); return n
    d = im('d', True); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*hexc(tint), 1); t.links.new(d.outputs[0], x.inputs[6]); t.links.new(x.outputs[2], b.inputs['Base Color'])
    r = im('r', False)
    if gloss is not None:
        q = t.nodes.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = gloss[0]; q.inputs['To Max'].default_value = gloss[1]; (t.links.new(r.outputs[0], q.inputs['Value']) if r else None); t.links.new(q.outputs[0], b.inputs['Roughness'])
    elif r: t.links.new(r.outputs[0], b.inputs['Roughness'])
    h = im('h', False) or d; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5 * bump; bp.inputs['Distance'].default_value = .02 * size; t.links.new(h.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    MATS[k] = m; return m
def setm(o, m): o.data.materials.clear(); o.data.materials.append(m); return o
def bx(layer, dims, loc, m, rot=(0, 0, 0), bev=.0):
    x, y, z = [d / 2 for d in dims]; o = from_data('b', [(a * x, b * y, c * z) for c in (-1, 1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], False)
    if bev: bevel(o, bev, 2)
    o.matrix_world = Matrix.Translation(loc) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4(); bake(o); return add(layer, setm(o, m))
def bake(o): o.data.transform(o.matrix_world); o.matrix_world = Matrix(); return o
def rod(layer, pts, r, m, seg=10): return add(layer, setm(tube('r', [V(p) for p in pts], r, seg), m))
BOX = {}
def qb(layer, dims, loc, m, tilt=0.):
    """Queues a box; thousands of these become one mesh per material."""
    vs, fs = BOX.setdefault((layer, m.name), (m, [], []))[1:]; x, y, z = [d / 2 for d in dims]; i = len(vs); c, sn = math.cos(tilt), math.sin(tilt)
    for k in (-1, 1):
        for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): px, pz = a * x, k * z; vs.append((loc[0] + px * c + pz * sn, loc[1] + b * y, loc[2] + pz * c - px * sn))
    fs += [tuple(i + q for q in f) for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]
def flush():
    for (l, _), (m, vs, fs) in BOX.items(): add(l, setm(from_data('q', vs, fs, False), m))
    BOX.clear()
def lathe(layer, prof, loc, m, seg=28):
    n = len(prof); c = V(loc); o = ring_sheet('l', seg, n, lambda a, v: c + V((math.cos(a) * prof[int(round(v * (n - 1)))][0], math.sin(a) * prof[int(round(v * (n - 1)))][0], prof[int(round(v * (n - 1)))][1]))); return add(layer, setm(face_out(o), m))
_torus = torus
def torus(name, R, r, loc=(0, 0, 0), seg=48, ring=12, rot=(0, 0, 0)): return _torus(name, R, r, loc, rot, seg, ring)
def room(name, col, k, cell=.9):
    """Lit interior behind glass: blocky shapes, shadows and a brighter ceiling instead of a flat glow."""
    if ('room', name) in MATS: return MATS['room', name]
    m, t, b = nt(name); g = t.nodes.new('ShaderNodeNewGeometry'); v = t.nodes.new('ShaderNodeTexVoronoi'); v.distance = 'CHEBYCHEV'; v.inputs['Scale'].default_value = 1 / cell * 2.2; mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, .05, .7); t.links.new(g.outputs['Position'], mp.inputs['Vector']); t.links.new(mp.outputs[0], v.inputs['Vector'])
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .55 / cell; t.links.new(g.outputs['Position'], n.inputs['Vector']); bw = t.nodes.new('ShaderNodeRGBToBW'); t.links.new(v.outputs['Color'], bw.inputs[0]); a = t.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; r1 = t.nodes.new('ShaderNodeMapRange'); r1.inputs['From Min'].default_value = .25; r1.inputs['From Max'].default_value = .8; r1.inputs['To Min'].default_value = .12; r1.inputs['To Max'].default_value = 1.1; r2 = t.nodes.new('ShaderNodeMapRange'); r2.inputs['From Min'].default_value = .35; r2.inputs['From Max'].default_value = .65; r2.inputs['To Min'].default_value = .25; r2.inputs['To Max'].default_value = 1.3
    t.links.new(bw.outputs[0], r1.inputs['Value']); t.links.new(n.outputs[0], r2.inputs['Value']); t.links.new(r1.outputs[0], a.inputs[0]); t.links.new(r2.outputs[0], a.inputs[1]); c = t.nodes.new('ShaderNodeMath'); c.operation = 'MULTIPLY'; c.inputs[1].default_value = k; t.links.new(a.outputs[0], c.inputs[0]); t.links.new(c.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (*hexc(col), 1); b.inputs['Base Color'].default_value = (.01, .01, .015, 1); b.inputs['Roughness'].default_value = .12; MATS['room', name] = m; return m
def text(layer, s, loc, size, m, rot=(math.pi / 2, 0, 0), depth=.02, align='CENTER', font=None):
    c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = depth; c.align_x = align; c.align_y = 'CENTER'; c.bevel_depth = 0
    for f in (f'{FONTS}/{font}' if font else '-', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
        if os.path.exists(f): c.font = bpy.data.fonts.load(f, check_existing=True); break
    o = link(bpy.data.objects.new('t', c)); active(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.matrix_world = Matrix.Translation(loc) @ __import__('mathutils').Euler(rot).to_matrix().to_4x4(); bake(o); return add(layer, setm(o, m))
def asset(name):
    if name in CACHE: return CACHE[name]
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=f'{PH}/{name}/{name}.gltf'); new = [o for o in bpy.data.objects if o not in old]; ms = [o for o in new if o.type == 'MESH']
    for o in ms: mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; o.data = o.data.copy(); bake(o)
    o = join('a_' + name, ms) if len(ms) > 1 else ms[0]
    for q in new:
        try:
            if q.type != 'MESH': bpy.data.objects.remove(q)
        except ReferenceError: pass
    if o.data.shape_keys: active(o); o.shape_key_clear()
    p = co(o); lo, hi = p.min(0), p.max(0); o.data.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); o.hide_render = True; o['dim'] = [float(x) for x in hi - lo]; CACHE[name] = o; return o
def put(layer, name, loc, h=None, rz=0., s=None, tilt=(0, 0)):
    """Places a scanned prop; h scales it to a height in metres."""
    a = asset(name); k = s or (h / a['dim'][2] if h else 1); o = bpy.data.objects.new(name, a.data); link(o); o.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Scale(k, 4); o['prop'] = 1; return add(layer, o)
def arch_wall(layer, x0, x1, z1, cx, a, sill, spring, y, th, m, seg=40, trim=None, tr=.12):
    """Wall bay with one arched opening."""
    o = []; 
    for i in range(seg + 1): t = math.pi * i / seg; o.append((cx + a * math.cos(t), spring + a * math.sin(t)))
    o = [(cx + a, sill)] + o + [(cx - a, sill)]; n = len(o); out = []
    for x, z in o:
        dx, dz = x - cx, z - (sill + spring) / 2; k = min([(x1 - cx) / dx if dx > 1e-6 else 1e9, (x0 - cx) / dx if dx < -1e-6 else 1e9, (z1 - (sill + spring) / 2) / dz if dz > 1e-6 else 1e9, ((sill + spring) / 2) / -dz if dz < -1e-6 else 1e9]); out.append((cx + dx * k, (sill + spring) / 2 + dz * k))
    vs = [(x, y, z) for x, z in o] + [(x, y, z) for x, z in out] + [(x0, y, z1), (x1, y, z1), (x0, y, 0), (x1, y, 0)]; fs = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)] + [(n - 1, 0, n, 2 * n - 1)]
    corner = lambda c: max(range(n), key=lambda i: (out[i][0] * c[0] + out[i][1] * c[1]))
    w = from_data('wall', vs, fs, False); q = setm(w, m); bm = bmesh.new(); bm.from_mesh(w.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(w.data); bm.free(); solidify(w, th, 0)
    add(layer, q); bx(layer, (x1 - x0, th * .9, z1), ((x0 + x1) / 2, y + 50, z1 / 2), m) if False else None
    for c in ((x0, z1), (x1, z1), (x0, 0), (x1, 0)):                     # fill the triangles the fan leaves at the corners
        near = sorted(out, key=lambda p: (p[0] - c[0]) ** 2 + (p[1] - c[1]) ** 2); hx = min([p for p in out if abs(p[1] - c[1]) < 1e-4], key=lambda p: abs(p[0] - c[0]), default=None); hz = min([p for p in out if abs(p[0] - c[0]) < 1e-4], key=lambda p: abs(p[1] - c[1]), default=None)
        if hx and hz: t = from_data('c', [(c[0], y, c[1]), (hx[0], y, hx[1]), (hz[0], y, hz[1])], [(0, 1, 2)], False); solidify(t, th, 0); add(layer, setm(t, m))
    if trim: rod(layer, [(x, y - th / 2, z) for x, z in o], tr, trim, 10)
    return o
def lamp(loc, e, col='#ffffff', size=.5, kind='POINT', to=None, sx=None, blur=None):
    d = bpy.data.lights.new('l', kind); d.energy = e; d.color = hexc(col)
    if kind == 'AREA': d.size = size; d.shape = 'RECTANGLE'; d.size_y = sx or size
    elif kind == 'SUN': d.angle = size
    else: d.shadow_soft_size = size
    if kind == 'SPOT': d.spot_size = blur or 1.; d.spot_blend = .6
    o = link(bpy.data.objects.new('l', d)); o.location = loc
    if to is not None: o.rotation_euler = (V(to) - V(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def sky(hdri=None, k=1., rz=0., col='#000000', vis=None, tint=None, rx=0.):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.cycles_visibility.glossy = True; w.use_nodes = True; t = w.node_tree; b = t.nodes['Background']; b.inputs[1].default_value = k
    if hdri:
        e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{PH}/{hdri}/{hdri}.hdr'); c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (rx, 0, rz); t.links.new(c.outputs['Generated'], mp.inputs['Vector']); t.links.new(mp.outputs[0], e.inputs['Vector']); 
        if tint: q2 = t.nodes.new('ShaderNodeMix'); q2.data_type = 'RGBA'; q2.blend_type = 'MULTIPLY'; q2.inputs[0].default_value = 1; q2.inputs[7].default_value = (*tint, 1); q2.clamp_result = False; t.links.new(e.outputs[0], q2.inputs[6]); t.links.new(q2.outputs[2], b.inputs[0])
        else: t.links.new(e.outputs[0], b.inputs[0])
    else: b.inputs[0].default_value = (*hexc(col), 1)
    if vis is not None:                                                 # the sky can look different from how it lights the set
        lp = t.nodes.new('ShaderNodeLightPath'); q = t.nodes.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = k; q.inputs['To Max'].default_value = vis; t.links.new(lp.outputs['Is Camera Ray'], q.inputs['Value']); t.links.new(q.outputs[0], b.inputs[1])
def ground(m, x=60, y0=-6, y1=70, z=0): o = from_data('ground', [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)], [(0, 1, 2, 3)], False); return add('ground', setm(o, m))
def books(layer, x0, x1, z, y, depth, hmax, pal, lean=.07):
    """One shelf of books with gilt bands."""
    x = x0; gl = pm('gilt', '#d9a441', .3, 1)
    while x < x1 - .02:
        w = R.uniform(.022, .062); h = hmax * R.uniform(.68, .97); d = depth * R.uniform(.72, .95)
        if x + w > x1: break
        if R.random() < .05: x += R.uniform(.03, .14); continue
        t = lean if R.random() < .05 else 0; qb(layer, (w * .96, d, h), (x + w / 2, y - d / 2, z + h / 2), R.choice(pal), t)
        if R.random() < .5 and not t:
            for k in (.18, .8): qb(layer, (w * .965, .004, .012), (x + w / 2, y - d, z + h * k), gl)
        x += w
# ======================================================================= kit: see /home/user/work3d/STAGEKIT.md
LIN = lambda v: np.where(v <= .04045, v / 12.92, ((v + .055) / 1.055) ** 2.4)
SRGB = lambda v: np.where(v <= .0031308, v * 12.92, 1.055 * np.maximum(v, 1e-9) ** (1 / 2.4) - .055)
def webp(a, q, alpha=60):
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).round().astype('uint8')).save(b, 'WEBP', quality=q, method=6, alpha_quality=alpha, exact=True); return b.getvalue()
B64 = lambda b: base64.b64encode(bytes(b)).decode()
def look(key):
    """The stage's row of the LOOK table in src3d/stage.js: key = (colour, power, x, y, z), rimL, rimR, gain, haze."""
    t = open(os.path.join(os.path.dirname(__file__), '..', '..', 'src3d', 'stage.js')).read(); row = re.search(r'\n  ' + key + r': \{(.*)\},?\n', t).group(1); arr = lambda k: [x if x.startswith('#') else float(x) for x in re.search(k + r': \[([^\]]*)\]', row).group(1).replace("'", '').replace(' ', '').split(',')]
    return dict(key=arr('key'), rimL=arr('rimL'), rimR=arr('rimR'), haze=arr('haze'), gain=float(re.search(r'gain: ([\d.]+)', row).group(1)))
def key_dir(key, elev=None):
    """Unit vector (Blender axes) pointing AT the key light of the game, so set shadows fall the same way as the fighters' shadows. elev: degrees above the floor instead of the game's."""
    k = look(key)['key']; v = V((k[2], -k[4], k[3])).normalized()
    if elev is not None: h = V((v.x, v.y, 0)).normalized(); e = math.radians(elev); v = h * math.cos(e) + V((0, 0, math.sin(e)))
    return v
def sun(key, energy=4., col=None, elev=None, size=.01):
    v = key_dir(key, elev) * 60; return lamp(tuple(v), energy, col or look(key)['key'][0], size, 'SUN', (0, 0, 0))
def turn(obs, cx, cy, deg):
    """Turns things about the vertical line through (cx, cy). obs: objects, or a layer name with the count it had before: turn(since('shop', n), ...)"""
    M = Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-cx, -cy, 0))
    for o in obs: o.matrix_world = M @ o.matrix_world
    return obs
class turned:
    """with turned('shop', cx, cy, 25): everything added to the layer inside is turned about (cx, cy). Queued boxes (qb) are included."""
    def __init__(s, layer, cx, cy, deg): s.a = (layer, cx, cy, deg)
    def __enter__(s): flush(); s.n = len(LAY.get(s.a[0], [])); s.l = {o for o in bpy.data.objects if o.type == 'LIGHT'}; s.v = len(KIT['live'].get(s.a[0], [])); return s
    def __exit__(s, *e): flush(); bpy.context.view_layer.update(); turn(LAY.get(s.a[0], [])[s.n:] + [o for o in bpy.data.objects if o.type == 'LIGHT' and o not in s.l], *s.a[1:]); _, cx, cy, d = s.a; c, q = math.cos(math.radians(d)), math.sin(math.radians(d)); L = KIT['live'].get(s.a[0], []); L[s.v:] = [(cx + (v[0] - cx) * c - (v[1] - cy) * q, cy + (v[0] - cx) * q + (v[1] - cy) * c, v[2], max(v[3] * c, .2), *v[4:]) for v in L[s.v:]]
def wall(layer, x0, x1, z0, z1, y, th, m, holes=()):
    """A wall with real openings: holes = [(centre x, centre z, width, height)]. Front face at y, th thick. Put flatwin(), interior() or a door behind each hole."""
    xs = sorted({x0, x1, *[v for cx, cz, w, h in holes for v in (max(x0, cx - w / 2), min(x1, cx + w / 2))]}); zs = sorted({z0, z1, *[v for cx, cz, w, h in holes for v in (max(z0, cz - h / 2), min(z1, cz + h / 2))]})
    for c, d in zip(zs, zs[1:]):
        run = None                                                           # neighbours are merged so no seams show
        for a, b in zip(xs, xs[1:] + []):
            solid = not any(abs((a + b) / 2 - cx) < w / 2 and abs((c + d) / 2 - cz) < h / 2 for cx, cz, w, h in holes)
            if solid: run = (run[0], b) if run else (a, b)
            if run and (not solid or b == xs[-1]): qb(layer, (run[1] - run[0], th, d - c), ((run[0] + run[1]) / 2, y + th / 2, (c + d) / 2), m); run = None
def grime(m, k=.5, size=1.2, low=.5, col='#1a1612', drip=True):
    """Dirt on any material: blotches, streaks running down, and a dark foot near the floor. Call once per material."""
    if m.get('grime'): return m
    m['grime'] = 1; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); N = t.nodes.new; L = t.links.new; g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .14 if drip else 1); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3 / size; n.inputs['Detail'].default_value = 7; L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector'])
    r = N('ShaderNodeMapRange'); r.inputs['From Min'].default_value = .48; r.inputs['From Max'].default_value = .72; r.inputs['To Max'].default_value = k; L(n.outputs[0], r.inputs['Value']); sp = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sp.inputs[0]); f = N('ShaderNodeMapRange'); f.inputs['From Max'].default_value = low; f.inputs['To Min'].default_value = k; f.inputs['To Max'].default_value = 0; L(sp.outputs[2], f.inputs['Value']); mx = N('ShaderNodeMath'); mx.operation = 'MAXIMUM'; L(r.outputs[0], mx.inputs[0]); L(f.outputs[0], mx.inputs[1])
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; c = b.inputs['Base Color']; x.inputs[7].default_value = (*hexc(col), 1)
    if c.links: L(c.links[0].from_socket, x.inputs[6])
    else: x.inputs[6].default_value = c.default_value
    L(mx.outputs[0], x.inputs[0]); L(x.outputs[2], c); return m

# ---------------------------------------------------------------- living lights
MODES = dict(buzz=0, scroll=1, breathe=2, window=3, flame=4, blink=5, react=6); AMT = dict(buzz=.6, scroll=.9, breathe=.12, window=.85, flame=.35, blink=.9, react=.8)
def live(layer, x, y, z, w, h, mode, rate=1., phase=None, amt=None):
    """A rectangle (centre x, y, z; full size w x h, metres) whose light lives: buzz (neon), scroll (screen; amt = metres per step), breathe, window (on and off), flame, blink, react (flares up with supers, wall hits and the knockout). At most 6 a layer."""
    KIT['live'].setdefault(layer, []).append((x, y, z, w, h, MODES[mode], rate, R.random() if phase is None else phase, AMT[mode] if amt is None else amt))
def air(x, y, z, w, h, kind='steam', col='#c8d0e0', alpha=.1, shear=0.):
    """Drifting air at (x, y, z = its foot), w x h metres: steam (a rising column), mist (low and wide), shaft (a light beam; shear = metres its top leans, as a part of w)."""
    KIT['air'].append([x, y, z, w, h, dict(steam=0, mist=1, shaft=2)[kind], shear, alpha, col])

# ---------------------------------------------------------------- floor
PW, PH_, PX, PY0, PY1 = 896, 512, 28., -4., 12.
def plan_xy(): X, Y = np.meshgrid((np.arange(PW) + .5) / PW * PX - PX / 2, (np.arange(PH_) + .5) / PH_ * (PY1 - PY0) + PY0); return X, Y
def vnoise(X, Y, size, seed=0, oct=3):
    """Smooth noise, 0..1, blotches about `size` metres across."""
    from scipy.ndimage import map_coordinates
    r = np.random.RandomState(seed + 11); out = 0; tot = 0
    for i in range(oct): g = r.rand(97, 97); k = size / 2 ** i; out = out + map_coordinates(g, [(Y / k + 40) % 96, (X / k + 40) % 96], order=3, mode='grid-wrap') * .55 ** i; tot += .55 ** i
    return np.clip((out / tot - .5) * 1.5 + .5, 0, 1)
def rect(X, Y, x0, x1, y0, y1, soft=.03): return smoothstep(-soft, soft, X - x0) * smoothstep(-soft, soft, x1 - X) * smoothstep(-soft, soft, Y - y0) * smoothstep(-soft, soft, y1 - Y)
def tile_of(name, size, tint, px, q, cap, relief, sat=1.):
    from PIL import Image
    d = np.asarray(Image.open(f'{PH}/{name}/d.jpg').convert('RGB').resize((px, px), Image.LANCZOS)).astype(float) / 255; d = LIN(d); g = d.mean(2, keepdims=True); d = (g + (d - g) * sat) * np.array(hexc(tint)); mean = d.reshape(-1, 3).mean(0)
    from scipy.ndimage import gaussian_filter; low = np.dstack([gaussian_filter(d[..., i], px * .16, mode='wrap') for i in range(3)]); d = d / np.maximum(low, 1e-4) * mean            # big stains are taken out: they would show the repeat
    # the picture is stored at a middle brightness whatever the tint, so dark asphalt keeps its grain; `mean` brings it back
    k = .18 / mean.mean(); d = d * k; enc = SRGB(np.clip(d, 0, 1)) * 255
    while True:                                                             # too big: first lower quality, then a smaller tile (grainy asphalt needs it)
        b = webp(enc, q)
        if len(b) <= cap * 1024 or px < 400: break
        q -= 6
        if q < 34: q = 50; px = int(px * .84); enc = np.asarray(Image.fromarray(np.clip(enc, 0, 255).astype('uint8')).resize((px, px), Image.LANCZOS)).astype(float)
    f = f'{PH}/{name}/h.jpg'; f = f if os.path.exists(f) else f'{PH}/{name}/d.jpg'; h = np.asarray(Image.open(f).convert('L').resize((512, 512), Image.LANCZOS)).astype(float); lo, hi = np.percentile(h, (1, 99)); qh = 72; hp = 512
    while True:
        bh = webp(np.repeat(np.clip((h - lo) / max(1, hi - lo) * 255, 0, 255)[..., None], 3, 2), qh)
        if len(bh) <= cap * .5 * 1024 or hp < 260: break
        qh -= 8
        if qh < 30: qh = 46; hp = int(hp * .84); h = np.asarray(Image.open(f).convert('L').resize((hp, hp), Image.LANCZOS)).astype(float)
    m = LIN(np.clip(enc, 0, 255) / 255).reshape(-1, 3).mean(0); print('tile', name, px, 'px', len(b) // 1024, '+', len(bh) // 1024, 'KB'); return dict(img=B64(b), h=B64(bh), size=size, mean=[round(float(x), 5) for x in m], relief=relief), mean
def floor(name, size=3., tint='#ffffff', gloss=.3, puddles=(), cover=0., b=None, where=None, relief=None, soak=.5, rain=0., caustic=0., cloud=0., mark='crack', far=None, stain=.2, px=768, cap=46, seed=3, sat=1., z=0):
    """The split floor. name: a scan in ph/ that repeats every `size` metres in the game, sharp at any zoom.
    gloss: 0 bone dry .. 1 mirror; a number or f(X, Y) in metres. puddles: [(x, y, radius, depth 0..1)]; cover: part of the floor that is wet by chance.
    b: dict(name, size, tint, gloss, where=f(X, Y) -> 0..1): a second surface (carpet, pavement). where: f(X, Y) -> 0..1, 0 where neither scan applies and the baked 'ground' objects show.
    soak: how dark wet stone gets (1 for varnish and carpet). rain: rings in the puddles. caustic: light ripples under water (.25). cloud: soft shadows of clouds passing over (.15). mark: what a hard landing leaves: crack, scuff, ring, none."""
    X, Y = plan_xy(); val = lambda g: np.broadcast_to(np.asarray(g(X, Y) if callable(g) else g, dtype=float), X.shape).copy(); film = val(gloss); ta, ma = tile_of(name, size, tint, px, 74, cap, relief or .005 * size, sat); K = dict(tile=ta); kb = np.zeros_like(X); mb = ma
    if b: K['tileB'], mb = tile_of(b['name'], b.get('size', 2.), b.get('tint', '#ffffff'), b.get('px', 640), 70, b.get('cap', 26), b.get('relief') or .004 * b.get('size', 2.), b.get('sat', 1.)); kb = np.clip(val(b['where']), 0, 1); film = film * (1 - kb) + val(b.get('gloss', .1)) * kb
    lev = np.zeros_like(X); wx, wy = X + (vnoise(X, Y, 1.1, seed) - .5) * 1.1, Y + (vnoise(X, Y, .8, seed + 1) - .5) * .8
    for x, y, r, d in puddles: q = ((wx - x) / r) ** 2 + ((wy - y) / (r * .62)) ** 2; lev = np.maximum(lev, d * np.clip(1.25 * (1 - q), 0, 1))
    if cover: n = vnoise(X, Y, 2.2, seed + 5, 4); sel = (abs(X) < 10) & (Y > -2.5) & (Y < 8); th = np.quantile(n[sel], 1 - cover); lev = np.maximum(lev, np.clip((n - th) / .10, 0, 1)) 
    wet = np.where(lev > 0, .5 + .5 * lev, 0); from scipy.ndimage import gaussian_filter; wet = np.maximum(gaussian_filter(wet, 1.2), np.clip(film, 0, 1) * .5); on = val(where) if where else np.ones_like(X); rows = np.vstack([wet, kb, np.clip(on, 0, 1)]) * 255; pb = webp(np.repeat(rows[..., None], 3, 2), 80); K.update(plan=B64(pb), rain=rain, caustic=caustic, cloud=cloud, soak=soak, mark=dict(none=0, crack=1, scuff=2, ring=3)[mark], far=float(np.median(film[-40:])) if far is None else far, wet=float(max(film.max(), lev.max()))); KIT['floor'] = K
    print('floor plan', len(pb) // 1024, 'KB; standing water on', round(float((lev[(abs(X) < 9) & (Y > -2) & (Y < 7)] > .35).mean() * 100)), '% of the fighting ground')
    # what is baked: the same mean colour with big stains, so the picture carries only light, shadow and dirt
    m, t, bs = nt('flat floor'); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); im = bpy.data.images.new('flat', PW, PH_, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; st = 1 + (vnoise(X, Y, 3., seed + 20) - .5) * 2 * stain + (vnoise(X, Y, .7, seed + 21) - .5) * stain
    c = (ma * (1 - kb[..., None]) + mb * kb[..., None]) * st[..., None]; im.pixels.foreach_set(np.dstack([c, np.ones_like(X)]).astype('f').ravel()); im.pack(); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / PX, 1 / (PY1 - PY0), 1); mp.inputs['Location'].default_value = (.5, -PY0 / (PY1 - PY0), 0); L(g.outputs['Position'], mp.inputs[0]); tx_ = N('ShaderNodeTexImage'); tx_.image = im; tx_.extension = 'EXTEND'; L(mp.outputs[0], tx_.inputs[0]); L(tx_.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 1; bs.inputs['Specular IOR Level'].default_value = 0
    return ground(m, z=z)
def _deco(P, T, col, a): KIT['deco'].append((np.asarray(P, float).reshape(-1, 2), np.asarray(T, int).reshape(-1, 3), hexc(col), a))
def paint(pts, col, gloss=None):
    """Flat shape on the floor, sharp at any zoom: pts = [(x, y)...], any outline. gloss None: paint that wears off the high stones. gloss 0..1: an inlay (brass, tile, light strip housing) that does not."""
    from mathutils.geometry import tessellate_polygon
    T = tessellate_polygon([[V((x, y, 0)) for x, y in pts]]); _deco(pts, T, col, .4 if gloss is None else .52 + .48 * gloss)
def line(x0, y0, x1, y1, w, col, gloss=None): d = np.array([x1 - x0, y1 - y0], float); n = np.array([-d[1], d[0]]) / max(1e-6, np.linalg.norm(d)) * w / 2; a, b = np.array([x0, y0]), np.array([x1, y1]); _deco([a - n, b - n, b + n, a + n], [(0, 1, 2), (0, 2, 3)], col, .4 if gloss is None else .52 + .48 * gloss)
def hoop(cx, cy, r, w, col, gloss=None, a0=0., a1=360., n=96):
    A = np.radians(np.linspace(a0, a1, n + 1)); P = [(cx + math.cos(a) * q, cy + math.sin(a) * q) for a in A for q in (r - w / 2, r + w / 2)]; _deco(P, [t for i in range(n) for t in ((2 * i, 2 * i + 1, 2 * i + 3), (2 * i, 2 * i + 3, 2 * i + 2))], col, .4 if gloss is None else .52 + .48 * gloss)
def letters(s, x, y, size, col, font='Oswald.ttf', gloss=None, rz=0.):
    o = text('_tmp', s, (0, 0, 0), size, None, rot=(0, 0, rz), depth=0, font=font); LAY.pop('_tmp'); o.data.calc_loop_triangles(); p = co(o); T = [tuple(t.vertices) for t in o.data.loop_triangles]; _deco(p[:, :2] + [x, y], T, col, .4 if gloss is None else .52 + .48 * gloss); bpy.data.objects.remove(o)
def _pack_floor():
    F = KIT['floor']
    if F and KIT['deco']:
        P, C, I, n = [], [], [], 0
        for p, t, c, a in KIT['deco']: P.append(np.round(p / .002)); C.append(np.tile(np.append(SRGB(np.array(c)), a) * 255, (len(p), 1))); I.append(t + n); n += len(p)
        assert n < 65000, 'too many floor shapes'; F['deco'] = dict(p=B64(np.vstack(P).clip(-32767, 32767).astype('<i2').tobytes()), c=B64(np.vstack(C).round().astype('u1').tobytes()), i=B64(np.vstack(I).astype('<u2').tobytes())); print('deco', sum(len(t) for _, t, _, _ in KIT['deco']), 'triangles')
    return F

# ---------------------------------------------------------------- rooms, windows, signs
def _box_room(layer, cx, y, w, h, d, z, wall, floor_, ceil):
    P = lambda a, b, c: (cx + a * w / 2, y + b * d, z + c * h)
    for q, m in (([P(-1, 1, 0), P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1)], wall), ([P(-1, 0, 0), P(-1, 1, 0), P(-1, 1, 1), P(-1, 0, 1)], wall), ([P(1, 1, 0), P(1, 0, 0), P(1, 0, 1), P(1, 1, 1)], wall), ([P(-1, 0, 0), P(1, 0, 0), P(1, 1, 0), P(-1, 1, 0)], floor_), ([P(-1, 1, 1), P(1, 1, 1), P(1, 0, 1), P(-1, 0, 1)], ceil)): add(layer, setm(from_data('rm', q, [(0, 1, 2, 3)], False), m))
def glasspane(name='pane', k=.10):
    if ('pane', name) in MATS: return MATS['pane', name]
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; o, mx, tr, gl = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .04; mx.inputs[0].default_value = k; t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); MATS['pane', name] = m; return m
def figure(layer, x, y, z, h=1.72, m=None, rz=0., seed=None):
    """One still person for a room or a balcony, dressed by chance; cheap, for more than 8 m away."""
    k = R.randint(0, 9999) if seed is None else seed; c = Cast('street', 9, k)[k % 9]; c['act'] = ('stand', 'hips', 'work', 'phone')[k % 4]; obs = person(c, 2, 0); M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Scale(h / 1.72, 4)
    for o in obs: o.matrix_world = M @ o.matrix_world; (setm(o, m) if m else None)
    return add(layer, *obs)
def interior(layer, cx, y, w, h, d=2.4, kind='cafe', z=0., light=1., who=None, glass=True):
    """A real lit room behind a shop window: box, counter, shelves with goods, lamps, now and then a person. y = the glass; the room goes back from there, so leave the wall open or thinner than d.
    kind: cafe, noodle, arcade, server, florist, library, flat, workshop."""
    Kc = dict(cafe=('#8a6a4c', '#3a2a20', '#ffca8a'), noodle=('#7a5240', '#2a1c18', '#ffb469'), arcade=('#3a3450', '#1c1a26', '#9fb4ff'), server=('#39424c', '#20262c', '#bfe6ff'), florist=('#8f9a86', '#4a4a3e', '#fff0d0'), library=('#6a5038', '#33241a', '#ffca8a'), flat=('#a8988a', '#54443a', '#ffd6a0'), workshop=('#70757a', '#3a3c40', '#f0f4ff'))[kind]
    wl, fl, cl = pm('iw' + kind, Kc[0], .9, vary=.35), pm('if' + kind, Kc[1], .5), pm('ic', '#8f8a84', .9); _box_room(layer, cx, y, w, h, d, z, wl, fl, cl); wood = pm('iwood', '#4f3524', .55); dk = pm('idk', '#17161a', .5, .3); em = pm('ilamp' + kind, Kc[2], .4, 0, 7); pal = [pm('ig%d' % i, c, .55) for i, c in enumerate(('#7a3b34', '#3d5a6a', '#8a7a4c', '#4f6a48', '#a89a86', '#5a4060'))]
    n = max(2, int(w / 1.5)); lamp((cx, y + d * .45, z + h - .45), 26 * light * max(1, w * d / 6), Kc[2], .35)
    for i in range(n):                                                       # pendants or tubes: the only things bright enough for the light mask
        x = cx - w / 2 + (i + .5) * w / n
        if kind in ('server', 'arcade', 'workshop', 'library'): qb(layer, (w / n * .55, .1, .05), (x, y + d * .5, z + h - .07), em)
        else: rod(layer, [(x, y + d * .4, z + h), (x, y + d * .4, z + h - .5)], .008, dk, 4); lathe(layer, [(.03, .12), (.15, .0), (.14, .0), (.02, .1)], (x, y + d * .4, z + h - .62), dk, 14); add(layer, setm(sphere('ib', .045, (x, y + d * .4, z + h - .6), 10, 8), em))
    def shelf(x0, x1, yb, zs, dep=.28):
        for zz in zs:
            qb(layer, (x1 - x0, dep, .03), ((x0 + x1) / 2, yb - dep / 2, z + zz), wood); x = x0 + .05
            while x < x1 - .1:
                a = R.uniform(.05, .16); b = R.uniform(.1, .3)
                if R.random() < .8: qb(layer, (a, dep * .6, b), (x + a / 2, yb - dep / 2, z + zz + .015 + b / 2), R.choice(pal))
                x += a + R.uniform(.01, .07)
    if kind in ('cafe', 'noodle', 'florist'):
        bx(layer, (w * .62, .5, 1.02), (cx - w * .12, y + d * .62, z + .51), wood, bev=.02); bx(layer, (w * .66, .58, .05), (cx - w * .12, y + d * .61, z + 1.05), pm('itop', '#9a8f84', .3), bev=.01); shelf(cx - w * .42, cx + w * .42, y + d, [1.25, 1.65, 2.05][:max(1, int((h - 1) / .42))])
        for i in range(max(1, int(w / 1.4))): x = cx - w * .36 + i * 1.25; lathe(layer, [(.16, 0), (.16, .02), (.02, .03), (.02, .7), (.17, .71), (.17, .76), (0, .77)], (x, y + d * .32, z), dk, 14)
        if kind == 'florist': [add(layer, setm(sphere('fl', R.uniform(.05, .11), (cx + R.uniform(-.45, .45) * w, y + R.uniform(.15, .5), z + R.uniform(.35, .95)), 7, 5), R.choice([pm('fl%d' % i, c, .7) for i, c in enumerate(('#b8788a', '#c9a24c', '#d8d0c8', '#5f7a4a', '#5f7a4a'))]))) for _ in range(int(w * 16))]
    elif kind == 'library': [books(layer, cx - w / 2 + .06, cx + w / 2 - .06, z + .2 + i * .36, y + d - .02, .28, .32, pal) or qb(layer, (w, .3, .03), (cx, y + d - .16, z + .18 + i * .36), wood) for i in range(int((h - .4) / .36))]
    elif kind == 'server':
        for i in range(int(w / .7)): x = cx - w / 2 + .4 + i * .7; bx(layer, (.62, .7, min(2.1, h - .2)), (x, y + d - .4, z + min(2.1, h - .2) / 2), dk, bev=.01); [qb(layer, (.03, .01, .02), (x + R.uniform(-.25, .25), y + d - .756, z + R.uniform(.2, 1.9)), pm('iled%d' % (k % 2), ('#8fe0c0', '#ffc070')[k % 2], .4, 0, 3)) for k in range(9)]
    elif kind == 'arcade':
        for i in range(max(1, int(w / .95))): x = cx - w / 2 + .5 + i * .95; bx(layer, (.66, .7, 1.75), (x, y + d * .7, z + .88), R.choice(pal), bev=.03); bx(layer, (.5, .03, .42), (x, y + d * .7 - .36, z + 1.25), pm('iscr%d' % (i % 3), ('#5f8fc0', '#b06a9a', '#70a890')[i % 3], .3, 0, 1.6)); bx(layer, (.62, .3, .05), (x, y + d * .7 - .45, z + .92), dk, (.3, 0, 0))
    elif kind == 'workshop': shelf(cx - w * .46, cx + w * .1, y + d, [.5, 1.1, 1.7], .5); bx(layer, (min(2., w * .4), .7, .08), (cx + w * .25, y + d * .6, z + .9), wood); [bx(layer, (.08, .6, .88), (cx + w * .25 + s * min(.9, w * .18), y + d * .6, z + .44), dk) for s in (-1, 1)]; [qb(layer, (R.uniform(.05, .2), .1, R.uniform(.05, .25)), (cx + w * .25 + R.uniform(-.7, .7) * min(1, w * .2), y + d * .55, z + 1.02), R.choice(pal)) for _ in range(7)]
    else: bx(layer, (w * .5, .5, .45), (cx - w * .12, y + d * .7, z + .22), pal[1], bev=.06); bx(layer, (w * .5, .16, .5), (cx - w * .12, y + d * .88, z + .55), pal[1], bev=.06); shelf(cx + w * .18, cx + w * .46, y + d, [.9, 1.3, 1.7])
    bx(layer, (min(.8, w * .22), .02, min(.6, h * .25)), (cx + w * .3 * R.choice((-1, 1)), y + d - .03, z + h * .68), R.choice(pal))                                 # a poster
    if who if who is not None else R.random() < .4: figure(layer, cx + R.uniform(-.3, .3) * w, y + d * .48, z, rz=R.uniform(-.8, .8))
    if glass: add(layer, setm(from_data('pane', [(cx - w / 2, y, z), (cx + w / 2, y, z), (cx + w / 2, y, z + h), (cx - w / 2, y, z + h)], [(0, 1, 2, 3)], False), glasspane()))
_flat = {}
def flatwin(layer, cx, y, z, w=1., h=1.5, lit=.35, frame=None, col='#ffcf94'):
    """An upstairs window, 30 cm deep: dark glass, half or whole blind, curtains with a lamp behind, a person. Neighbours never match. y = the wall's face; the wall needs a hole there: see wall()."""
    fr = frame or pm('ffr', '#4a4640', .5); k = _flat.get('last'); on = R.random() < lit; kind = R.choice([q for q in (('blind', 'curtain', 'person', 'half') if on else ('dark', 'blindd', 'dark', 'curtaind')) if q != k]); _flat['last'] = kind; back = pm('fwarm', '#b08a62', .9) if on else pm('fdark', '#0d1016', .4); P = lambda a, b, c: (cx + a * w / 2, y + b, z + (c - .5) * h)
    add(layer, setm(from_data('wb', [P(-1, .28, 0), P(1, .28, 0), P(1, .28, 1), P(-1, .28, 1)], [(0, 1, 2, 3)], False), back))
    if on: lamp((cx + R.uniform(-.2, .2) * w, y + .12, z + h * .3), 2.2 * w * h, col, .1)
    if kind in ('blind', 'half', 'blindd'): b = 1 if kind != 'half' else R.uniform(.35, .7); n = int(h * b / .07); [qb(layer, (w * .94, .012, .055), (cx, y + .07, z + h / 2 - (i + .5) * .07), pm('fbl', '#a89c8a', .8)) for i in range(n)]
    if kind in ('curtain', 'curtaind', 'person'):
        for s in (-1, 1): a = w * R.uniform(.16, .3); o = sheet('cu', 14, 2, lambda u, v: (cx + s * (w / 2 - u * a), y + .1 + .03 * math.sin(u * 26), z + (v - .5) * h)); add(layer, setm(o, pm('fcu%d' % R.randint(0, 2), R.choice(('#8a7a6a', '#6a5a5e', '#9a8f80')), .9)))
    if kind == 'person': lathe(layer, [(.0, 0), (.2, .02), (.24, .35), (.1, .45), (.06, .5), (.1, .6), (.09, .72), (0, .76)], (cx + R.uniform(-.15, .15), y + .2, z - h / 2), pm('fman', '#1c1a1c', .9), 14)
    for a, b, c, d in ((w + .1, .07, 0, h / 2), (w + .1, .07, 0, -h / 2), (.07, h, -w / 2, 0), (.07, h, w / 2, 0), (.035, h, 0, 0)): qb(layer, (a, .06, b), (cx + c, y - .01, z + d), fr)
    add(layer, setm(from_data('wg', [P(-1, .04, 0), P(1, .04, 0), P(1, .04, 1), P(-1, .04, 1)], [(0, 1, 2, 3)], False), glasspane('fpane', .16)))
def tube_sign(layer, s, loc, size, col, font='Neonderthaw-Regular.ttf', k=9., double=False, back=True, buzz=False, rz=0.):
    """Real glass-tube neon: bent tube letters in front of a black channel plate, clips, cable, its own light on the wall. Use for one sign in three. Fonts: Neonderthaw, Monoton (big), Oswald, BebasNeue."""
    x, y, z = loc; g = pm('tube' + col, col, .3, 0, k); off = pm('tubeoff', '#c9c4c0', .2); dk = pm('chan', '#0a0a0d', .5, .3); out = []; W = H = 0
    for o_, dy, m in ([(0, -.10, g)] + ([(.035, -.085, g)] if double else [])):
        c = bpy.data.curves.new('ts', 'FONT'); c.body = s; c.size = size; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.fill_mode = 'NONE'; c.bevel_depth = max(.009, size * .022) * (1 if not o_ else .6); c.bevel_resolution = 2; c.offset = -o_ * size; c.font = bpy.data.fonts.load(f'{FONTS}/{font}', check_existing=True); o = link(bpy.data.objects.new('ts', c)); active(o); bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.matrix_world = Matrix.Translation((x, y + dy, z)) @ Matrix.Rotation(math.pi / 2, 4, 'X'); bake(o); add(layer, setm(o, m)); out.append(o); p = co(o); W = max(W, np.ptp(p[:, 0])); H = max(H, np.ptp(p[:, 2])); cz = (p[:, 2].max() + p[:, 2].min()) / 2
    if back: out.append(bx(layer, (W + size * .5, .06, H + size * .45), (x, y, cz), dk, bev=.015)); [rod(layer, [(x + a * W * .42, y - .03, cz), (x + a * W * .42, y - .1, cz)], .012, pm('clip', '#8a8a8a', .3, .9), 5) for a in (-1, -.4, .3, .9)]; rod(layer, [(x + W * .4, y - .02, cz + H / 2), (x + W * .46, y - .04, cz + H / 2 + .5)], .012, dk, 5); out.append(bx(layer, (.22, .1, .14), (x + W * .46, y - .03, cz + H / 2 + .55), pm('trafo', '#3a3a40', .6, .4), bev=.01))
    lamp((x, y - .5 - size * .4, cz), 14 * size * W * k / 9, col, .25 * size, 'AREA', (x, y + 1, cz), W)
    if buzz: live(layer, x, y - .1, cz, W + .2, H + .2, 'buzz')
    return W, H
def box_sign(layer, s, loc, size, col='#f2ead8', back='#6a2a24', font='Oswald.ttf', lit=1.6, frame='#1a1a1e', rz=0., buzz=False):
    """A lit box or painted board (lit=0): dark letters stand on it, edges framed. Quiet enough to be read; only lit > 1 reaches the light mask, softly."""
    x, y, z = loc; lm = pm('bsl' + col, col, .6, 0, 0); o = text(layer, s, (x, y - .075, z), size, lm, depth=.008, font=font); p = co(o); w, h = np.ptp(p[:, 0]) + size * .7, np.ptp(p[:, 2]) + size * .5; cz = (p[:, 2].max() + p[:, 2].min()) / 2; bx(layer, (w, .12, h), (x, y, cz), pm('bsb' + back + str(lit), back, .5, 0, lit), bev=.01)
    for a, b, c, d in ((w + .06, .05, 0, h / 2), (w + .06, .05, 0, -h / 2), (.05, h, -w / 2, 0), (.05, h, w / 2, 0)): qb(layer, (a, .17, b), (x + c, y, cz + d), pm('bsf' + frame, frame, .4, .6))
    if lit: lamp((x, y - .5, cz), 10 * lit * w * h, back, .4)
    if buzz: live(layer, x, y, cz, w, h, 'buzz', amt=.35)
    return w, h

# ---------------------------------------------------------------- people
BASE = {}
def _base(kind):
    """Rest mesh, weights and joints of one CC0 figure, kept as arrays: posing 120 copies takes seconds."""
    if kind in BASE: return BASE[kind]
    import core
    J = core.J_MALE if kind == 'male' else core.J_FEMALE; o = core.load_body(kind); rig = core.build_rig(J); core.auto_weights(o, rig); names, W = core.weights_of(o); P, N = co(o).copy(), core.normals(o).copy(); F = [tuple(p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o); bpy.data.objects.remove(rig); bpy.context.view_layer.update(); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); w = lambda *k: sum(W[:, names.index(n)] for n in names if n.split('.')[0] in k)
    BASE[kind] = dict(P=P, N=N, F=F, W=W, names=names, J={k: V(v) for k, v in J.items()}, arm=w('uarm', 'farm', 'hand'), hand=w('hand'), leg=w('thigh', 'shin', 'foot', 'toe'), foot=w('foot', 'toe'), head=w('head', 'neck'), low=w('thigh', 'shin')); return BASE[kind]
CHAIN = [('hips', None), ('spine', 'hips'), ('chest', 'spine'), ('neck', 'chest'), ('head', 'neck')] + [(a + s, (b + s) if b in ('clav', 'uarm', 'farm', 'thigh', 'shin', 'foot') else b) for s in ('.L', '.R') for a, b in (('clav', 'chest'), ('uarm', 'clav'), ('farm', 'uarm'), ('hand', 'farm'), ('thigh', 'hips'), ('shin', 'thigh'), ('foot', 'shin'), ('toe', 'foot'))]
ENDS = dict(hips=('hips', 'spine'), spine=('spine', 'chest'), chest=('chest', 'neck'), neck=('neck', 'head'), head=('head', 'top'), clav=('clav', 'shoulder'), uarm=('shoulder', 'elbow'), farm=('elbow', 'wrist'), hand=('wrist', 'hand'), thigh=('hip', 'knee'), shin=('knee', 'ankle'), foot=('ankle', 'ball'), toe=('ball', 'toe'))
def _skel(B, pose):
    """pose: yaw, lean (forward), roll, head (nod, turn), drop (hips down), and the way each limb points: uarm.L = (x, y, z) ..."""
    J = B['J']; E = __import__('mathutils').Euler; yaw = Matrix.Rotation(pose.get('yaw', 0), 3, 'Z'); rt = yaw @ E((pose.get('lean', 0) * .4, pose.get('roll', 0), 0)).to_matrix(); R_, H = {}, {}
    def j(n, s): v = J[n].copy(); v.x *= -1 if s == '.R' else 1; return v
    for n, par in CHAIN:
        b, s = n.split('.')[0], n[-2:] if '.' in n else ''; a, e = ENDS[b]; a, e = j(a, s), j(e, s)
        if b == 'hips': r = rt
        elif b in ('spine', 'chest'): r = R_[par] @ E((pose.get('lean', 0) * .5, -pose.get('roll', 0) * .6, pose.get('twist', 0) * .5)).to_matrix()
        elif b in ('neck', 'head'): h = pose.get('head', (0, 0)); r = R_[par] @ E((h[0] * .5, 0, h[1] * .5)).to_matrix()
        elif n in pose: r = (R_['chest'] if b in ('uarm', 'farm') else yaw) @ (e - a).normalized().rotation_difference(V(pose[n]).normalized()).to_matrix()
        elif b == 'hand': r = R_[par]
        elif b in ('foot', 'toe', 'thigh', 'shin'): r = yaw
        else: r = R_[par]
        R_[n] = r; H[n] = (a, V((0, 0, -pose.get('drop', 0))) + yaw @ a if par is None else H[par][1] + R_[par] @ (a - H[par][0]))
    return R_, H
def _skin(B, R_, H, P, W):
    out = np.zeros_like(P)
    for i, n in enumerate(B['names']):
        w = W[:, i]
        if w.max() < 1e-4: continue
        a, h = H[n]; out += w[:, None] * ((P - np.array(a)) @ np.array(R_[n]).T + np.array(h))
    return out
def _garment(B, keep, off, fold=.0, seed=0, it=14, P0=None, hold=None):
    """Faces of the body where keep(vertex) holds, pushed out by off (number or array) with soft folds. it: how far cloth bridges the shapes under it. Ends with a flag per face: seen from the front."""
    k = keep; F = [f for f in B['F'] if all(k[i] for i in f)]; ix = np.unique([i for f in F for i in f]); inv = np.full(len(k), -1); inv[ix] = np.arange(len(ix)); P = (B['P'] if P0 is None else P0)[ix].copy(); n = B['N'][ix]; fn = np.array([n_[:, 1].mean() for n_ in (B['N'][list(f)] for f in F)])
    if fold:                                                                 # cloth hangs over the small shapes of the body; sleeves keep their width
        E = np.array([(inv[a], inv[b]) for f in F for a, b in zip(f, f[1:] + f[:1])]); i, j = np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]]; deg = np.maximum(np.bincount(i, minlength=len(P)), 1)[:, None]; arm = np.maximum(B['arm'], 0 if hold is None else hold)[ix][:, None]
        for s in range(it): S = np.stack([np.bincount(i, P[j, a], len(P)) for a in range(3)], 1) / deg; w = .5 if s < 12 else .5 * (1 - arm); P = P * (1 - w) + S * w
        for s in range(12): n = n * .5 + np.stack([np.bincount(i, n[j, a], len(P)) for a in range(3)], 1) / deg * .5
        n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6)
    o = np.broadcast_to(off, (len(B['P']),))[ix].copy()
    if fold: o += fold * (np.array([noise.noise(V((p[0] * 9 + seed, p[1] * 9, p[2] * 15))) for p in P])) * np.minimum(1, o / .008)
    return P + n * o[:, None], [tuple(int(inv[i]) for i in f) for f in F], B['W'][ix], fn < 0
# clothes are painted in one front and one back view of the resting body (metres), with folds that also go into the relief
CVX, CVZ, CW_, CH_ = .62, 1.56, 560, 480; CV = {}
def _cv():
    if not CV:
        X, Z = np.meshgrid((np.arange(CW_) + .5) / CW_ * 2 * CVX - CVX, (np.arange(CH_) + .5) / CH_ * CVZ); d = lambda a, sx, sy, s: vnoise((X * math.cos(a) + Z * math.sin(a)) / sx, (Z * math.cos(a) - X * math.sin(a)) / sy, 1., s, 2)
        at = lambda z, w: np.exp(-((Z - z) / w) ** 2); bend = np.maximum.reduce([at(1.07, .09) * (abs(X) > .22), at(1.03, .06) * .8, at(.47, .08), at(.14, .08)]); hz = d(.0, .30, .035, 3)
        CV.update(X=X, Z=Z, F=[np.clip((d(.9, .3, .07, 1 + s) + d(-.9, .3, .07, 5 + s)) * .5 * (1 - bend) + (np.roll(hz, s * 90, 1) * .55 + .22) * bend, 0, 1) for s in range(3)], g=vnoise(X, Z, .22, 9), f=vnoise(X, Z, .012, 12, 2))
    return CV
def _band(v, c, w, s=.004): return smoothstep(-w - s, -w + s, v - c) * smoothstep(-w - s, -w + s, c - v)
def _dye(c, part, bot):
    """Front over back of one garment: linear colour and fold height."""
    C = _cv(); X, Z, s = C['X'], C['Z'], c['seed']; A = abs(X); F = np.clip((C['F'][s % 3] - .5) * 1.9 + .5, 0, 1); out = []; k = c['kit']; h3 = lambda x: np.array(hexc(x))[None, None]; lay = lambda a, col, m: a * (1 - m[..., None]) + h3(col) * m[..., None]; dk = lambda a, m, v=.45: a * (1 - m[..., None] * v)
    line_ = lambda x0, z0, x1, z1, w: 1 - smoothstep(w * .5, w * 1.5, np.hypot(X - x0 - np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / max(1e-6, (x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1) * (x1 - x0), Z - z0 - np.clip(((X - x0) * (x1 - x0) + (Z - z0) * (z1 - z0)) / max(1e-6, (x1 - x0) ** 2 + (z1 - z0) ** 2), 0, 1) * (z1 - z0)))
    for back in (0, 1):
        H = F.copy()
        if part == 'low':
            a = np.broadcast_to(h3(c['low'] or '#26262c'), (*X.shape, 3)).copy()
            if s % 3 == 0: a = a * (1 + .9 * np.exp(-((A - .115) / .045) ** 2) * smoothstep(.15, .35, Z) * smoothstep(.95, .7, Z) * (.5 + .7 * C['g']))[..., None]       # worn denim
            a = dk(a, _band(A, .2, .003), .4); a = lay(a, '#16120f', _band(Z, .965, .018) * (k not in ('coat', 'skirt'))); a = lay(a, '#b8b0a0', _band(Z, .965, .013) * _band(X, 0, .016) * (1 - back)); [a := dk(a, m, .5) for m in ([line_(q * .10, .945, q * .17, .86, .003) for q in (-1, 1)] + [_band(X, 0, .003) * (Z > .82)] if not back else [(_band(A, .085, .06, .003) - _band(A, .085, .054, .003)).clip(0) * _band(Z, .85, .06)])]; a = dk(a, smoothstep(.16, .07, Z), .3)
        else:
            a = np.broadcast_to(h3(c['top']), (*X.shape, 3)).copy(); p = c.get('print'); t2 = c.get('trim', '#8a8f98')
            if p == 'plaid': sg = X * .96 + Z * .05; u, v = (np.sin(sg * 2 * math.pi / .085 + q) for q in (0, 1.)); w = np.sin(Z * 2 * math.pi / .085); a = a * (1 + .55 * (u > .2)[..., None] * 1.) * (1 - .45 * (w > .35))[..., None]; a = lay(a, t2, ((abs(np.sin(sg * math.pi / .085)) > .992) | (abs(np.sin(Z * math.pi / .085)) > .992)) * .6)
            if p == 'stripe': a = lay(a, t2, _band((Z / .07) % 1, .5, .24, .05) * (Z > bot + .03))
            if p == 'chest': a = lay(a, t2, _band(Z, 1.235, .05))
            if p == 'block': a = lay(a, t2, smoothstep(1.2, 1.205, Z))
            if p == 'mark' and not back: q = np.hypot(X, (Z - 1.2) * 1.15); a = lay(a, t2, (1 - smoothstep(.066, .07, q)) * smoothstep(.040, .044, q) + _band(X, 0, .03) * _band(Z, 1.2, .009))
            if k == 'knit': H = H * .8 + .2 * (np.sin(X * 2 * math.pi / .016) > 0); a = a * (1 - .12 * (np.sin(X * 2 * math.pi / .016) > .3))[..., None]
            rib = np.maximum(smoothstep(bot + .036, bot + .03, Z) * (A < .24), 0) if k in ('hoodie', 'knit', 'jacket') else 0 * X; a = dk(a, rib, .28); a = dk(a, _band(Z, bot + .036, .003) * (A < .24), .5); a = dk(a, _band(A - (1.33 - Z) * .11, .168, .003) * (Z > 1.16), .4)          # hem, armhole seam
            if k == 'vest': a = lay(a, '#26303e', smoothstep(.198, .203, A)); a = lay(a, '#cfcfc6', (A < .2) * np.maximum(_band(Z, 1.05, .024), _band(A, .105, .022) * (Z > 1.05)))
            if k == 'suit': [a := lay(a, '#3a3c42', m) for m in (_band(Z, .47, .03), _band(Z, .975, .02), _band(Z, 1.085, .03) * (A > .24))]; a = dk(a, np.maximum(_band(X, 0, .004), _band(A, .12, .003)), .45); a = lay(a, t2, _band(A, .158, .012) * (Z < .95) * (Z > .52))
            if not back:
                if k in ('jacket', 'coat'):                                     # open front over a shirt, lapels, buttons, pockets
                    o = c['open']; top = 1.46; w = np.interp(Z, (bot, 1.12, 1.24, top), (o * 1.25 + .012, o * .8 + .004, .05 + o * .5, .075)) if k == 'jacket' else np.interp(Z, (bot, 1.16, 1.24, top), (.0, .0, .03, .07)); inn = smoothstep(.002, -.002, A - w) * (w > .003); sh = np.broadcast_to(h3(c['shirt']), a.shape) * (.8 + .4 * H)[..., None]; sh = dk(sh, _band(X, 0, .0035), .35); sh = dk(sh, smoothstep(.03, 0., w - A), .6)
                    if c.get('tie'): sh = lay(sh, c['tie'], smoothstep(.003, -.003, A - np.interp(Z, (1.0, 1.05, 1.36, 1.38, 1.4), (.004, .032, .016, .022, .022))) * (Z < 1.4) * (Z > 1.01))
                    a = a * (1 - inn[..., None]) + sh * inn[..., None]; lw = np.interp(Z, (1.12, 1.18, 1.34, 1.37, top), (0, .035, .075, .05, .05)); lp = smoothstep(.002, -.002, A - w - lw) * (1 - inn) * (Z > 1.12); a = a * (1 + .30 * lp)[..., None]; a = dk(a, np.exp(-((A - w - lw - .003) / .004) ** 2) * (Z > 1.13) + np.exp(-((A - w - .001) / .004) ** 2) * (1 - inn) * .5, .6); a = dk(a, np.maximum(_band(Z, 1.03 + (A - .1) * .25, .004) * _band(A, .118, .042), 0), .55)
                    if k == 'coat': [a := lay(a, '#15130f', 1 - smoothstep(.008, .011, np.hypot(X - q * .055, Z - z))) for q in (-1, 1) for z in (.9, 1.02, 1.14)]; a = dk(a, _band(X, .012, .003) * (Z < 1.16), .6); a = dk(a, _band(Z, 1.06, .024, .002) * .5 + _band(Z, 1.036, .003), .5)
                if k == 'hoodie': a = lay(a, '#b8b8b0', _band(X, 0, .004) * (s % 2)); q = np.maximum(A - .125, 0) + 0; pk = _band(Z, .985, .075) * (A < np.interp(Z, (.9, 1.0, 1.06), (.14, .14, .085))); a = dk(a, np.clip(pk - np.roll(np.roll(pk, 3, 0), 0, 1) * pk, 0, 1), .5); a = a * (1 + .12 * pk)[..., None]; a = lay(a, '#c8c4b8', np.maximum(line_(-.03, 1.38, -.036, 1.24, .004), line_(.03, 1.38, .034, 1.26, .004)))
                if k == 'shirt': a = dk(a, np.maximum(_band(X, .014, .003), _band(X, -.014, .003)), .4); a = lay(a, '#d8d4c8', 1 - smoothstep(.004, .007, np.hypot(X, (Z - 1.0) % .085 - .04))); a = a * (1 + .35 * (Z > 1.385 - A * .35) * (A < .1))[..., None]; a = dk(a, np.exp(-((Z - 1.383 + A * .35) / .004) ** 2) * (A < .1), .55); a = dk(a, np.clip(_band(X, .09, .04, .002) - _band(X, .09, .035, .002), 0, 1) * _band(Z, 1.24, .045) + _band(Z, 1.285, .004) * _band(X, .09, .04), .5)
                if k in ('tee', 'skirt'): a = dk(a, np.exp(-((np.hypot(X, (Z - 1.44) * .9) - .088) / .005) ** 2), .4)
            elif k == 'hoodie': a = dk(a, np.exp(-((np.hypot(X, (Z - 1.36) * .8) - .11) / .012) ** 2) * (Z < 1.36), .5)
        a = a * ((.58 + .84 * F) * (.86 + .28 * C['g']) * (.93 + .14 * C['f']))[..., None]; out.append(np.dstack([a, H]))
    return np.clip(np.vstack(out), 0, 1)
def _eyes(c, ze):
    """Painted face: brows, eyes, lips, cheeks, stubble or a beard. ze: height of the eyes."""
    n = 200; x, z = np.meshgrid((np.arange(n) + .5) / n * .22 - .11, (np.arange(n) + .5) / n * .30 - .17); s = c['seed']; A = abs(x); sk, hr = np.array(hexc(c['skin'])), np.array(hexc(c['hair'])); lay = lambda a, col, m: a * (1 - m[..., None]) + np.asarray(col) * m[..., None]; a = np.broadcast_to(sk, (n, n, 3)).copy(); g = vnoise(x, z, .05, s % 40); a = a * (.9 + .2 * g)[..., None]
    a = lay(a, sk * (1.05, .62, .55), np.exp(-((A - .05) / .02) ** 2 - ((z + .035) / .02) ** 2) * .35); a = lay(a, sk * .45, np.exp(-((A - .032) / .019) ** 2 - ((z - .002) / .010) ** 2) * .7); a = lay(a, (.42, .42, .42), np.exp(-(((A - .032) / .012) ** 4 + ((z) / .0045) ** 2)) * .8); a = lay(a, (.012, .01, .01), np.exp(-(((x * np.sign(x) - .032) / .0055) ** 4 + (z / .0055) ** 4)))
    a = lay(a, hr * .7, smoothstep(.0065, .002, abs(z - .021 - .1 * (A - .03) * (A < .034) + .25 * np.maximum(A - .034, 0))) * smoothstep(.010, .016, A) * smoothstep(.056, .046, A) * .9); a = lay(a, sk * (.72, .36, .34) if c['sex'] == 'female' else sk * (.7, .5, .46), np.exp(-(x / .022) ** 4 - ((z + .073) / .008) ** 2) * .8); a = lay(a, sk * .25, np.exp(-(x / .02) ** 4 - ((z + .073) / .0016) ** 2) * .8); a = lay(a, sk * .5, np.exp(-(x / .014) ** 2 - ((z + .046) / .004) ** 2) * .6)
    if c.get('beard'): m = np.maximum(smoothstep(-.052, -.066, z + .25 * A * (A < .06)) * smoothstep(-.005, .004, np.hypot(x / 1.5, (z + .074)) - .013), _band(z, -.058, .007) * (A < .034)) ; m = np.maximum(m, smoothstep(.058, .066, A) * smoothstep(.01, -.02, z)); a = lay(a, hr * (.8 + .5 * vnoise(x, z, .006, 3)[..., None]), m * c['beard'])
    return np.dstack([np.clip(a, 0, 1), np.full((n, n), .5)])
def _tex(key, a, rough, rel=.02):
    if key in MATS: return MATS[key]
    m, t, b = nt('cw' + str(key)); h, w = a.shape[:2]; im = bpy.data.images.new('cw', w, h, alpha=True, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(a.astype('f').ravel()); im.pack(); n = t.nodes.new('ShaderNodeTexImage'); n.image = im; n.extension = 'EXTEND'; t.links.new(n.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Specular IOR Level'].default_value = .3
    if rel: q = t.nodes.new('ShaderNodeBump'); q.inputs['Strength'].default_value = .8; q.inputs['Distance'].default_value = rel; t.links.new(n.outputs[1], q.inputs['Height']); t.links.new(q.outputs[0], b.inputs['Normal'])
    MATS[key] = m; return m
SKIN = ('#e0b596', '#c68f6c', '#a86f4c', '#7c4c33', '#5a3626', '#d9a684'); HAIR = ('#171210', '#2a1c14', '#4a3020', '#8a6a42', '#9a968e', '#1c1a20')
WEAR = dict(
    street=dict(top=('#3a4352', '#8c8476', '#7a342e', '#2f4a44', '#a8a296', '#26262c', '#46506e', '#64767e', '#b0aca2', '#5e4a38'), low=('#20242e', '#3a4658', '#2c2a28', '#4c5a70', '#5a5244'), kit=('jacket', 'hoodie', 'shirt', 'coat', 'tee', 'jacket', 'knit', 'shirt', 'hoodie', 'jacket'), hat=(None, None, None, 'beanie', 'cap', None, None, None)),
    smart=dict(top=('#2a3040', '#6a5240', '#8a8a8c', '#4a2e36', '#a09682', '#2c3a34'), low=('#22242a', '#4a4238', '#3a3c42'), kit=('jacket', 'coat', 'knit', 'jacket', 'skirt', 'shirt'), hat=(None,)),
    evening=dict(top=('#1a2238', '#9a7648', '#5a1f2a', '#26262c', '#b0a088', '#3a4636'), low=('#1c1e26', '#2a2420', '#3c3c46'), kit=('coat', 'jacket', 'skirt', 'jacket', 'coat', 'knit'), hat=(None, None, None, None, 'cap')),
    ground=dict(top=('#c8702a', '#b8b83a', '#c8702a', '#2a3a52'), low=('#243040', '#2c2e34'), kit=('vest', 'vest', 'vest', 'jacket'), hat=('ears', 'ears', 'cap', 'ears', None)),
    crew=dict(top=('#a8603c', '#c4bfb6', '#b07a5a', '#aaa69e', '#7a8288'), low=(None,), kit=('suit',), hat=('helmet',)),
    diver=dict(top=('#8a7440', '#6a6a58', '#4a5a5e'), low=(None,), kit=('suit',), hat=('copper',)),
    tech=dict(top=('#2c3444', '#8a8a90', '#5a4672', '#33605c', '#a87a5a', '#26262c', '#b4b2ac'), low=('#20242e', '#2a2a30', '#4c5a70'), kit=('hoodie', 'tee', 'jacket', 'hoodie', 'skirt', 'shirt', 'knit'), hat=(None, None, 'cap', 'beanie', None)))
ACTS = ('stand', 'fold', 'phone', 'hips', 'stand', 'clap', 'pocket'); CHEERS = ('fists', 'clap', 'pump', 'phone', 'shout', 'raise', 'wave')
def Cast(theme, n, seed=1, acts=None):
    """n people of one theme. Returns plain dicts: change any field (act, hat, top, h ...) before you hand them to crowd()."""
    if theme in ('bots', 'fish'): return [dict(kind=theme[:4].rstrip('s'), seed=seed + i, act='bot', cheer=('up', 'hop', 'wave')[i % 3], col=('#cfd4dc', '#8a94a4', '#4a5260', '#c8b48a')[i % 4] if theme == 'bots' else ('#8fa8b4', '#b09a6a', '#6a8f9a')[i % 3], yaw=0., h=1., tint=1.) for i in range(n)]
    r, w, out = random.Random(seed * 97 + 5), WEAR[theme], []; tops = list(w['top']) * 9; A = list(acts or ACTS) * 9
    for i in range(n):
        k = w['kit'][i % len(w['kit'])]; sex = 'female' if k == 'skirt' or r.random() < .45 else 'male'; old = r.random() < .2; top = tops[i]; out.append(dict(kind='human', sex=sex, theme=theme, kit=k, top=top, low=w['low'][i % len(w['low'])], hat=w['hat'][i % len(w['hat'])], skin=SKIN[(i * 5 + seed) % 6], hair=HAIR[4] if old else HAIR[(i * 3 + seed) % 6], do=r.choice(('long', 'bob', 'bun', 'long', 'short') if sex == 'female' else ('short', 'quiff', 'short', 'afro', 'bald', 'quiff')), beard=r.choice((0, 0, .35, .85)) if sex == 'male' else 0, shirt=r.choice(('#c8c4ba', '#5a6a80', '#9a9fa8', '#8a4a3e', '#2c2c30')), trim=r.choice(('#c8c2b4', '#2a2e38', '#8a3a34', '#c09a50', '#5a7a8a')),
            print=dict(shirt=('plaid', 'plaid', None), tee=('mark', 'stripe', 'chest'), knit=('chest', 'stripe', None), hoodie=('mark', 'block', None)).get(k, (None,))[r.randrange(3) if k in ('shirt', 'tee', 'knit', 'hoodie') else 0], tie=r.choice((None, '#5a2026', '#26304a')) if theme in ('smart', 'evening') and sex == 'male' and k == 'jacket' else None, open=r.uniform(.015, .06), h=(1 if sex == 'male' else .96) * r.uniform(.93, 1.06), fat=r.choice((.0, .004, .012, .03)), act=A[i], cheer=CHEERS[(i * 3 + seed) % 7], yaw=r.uniform(-.5, .5), seed=seed * 31 + i, tint=1.))
    return out
def _pose(c, f, cheer):
    s = c['seed']; t = f / 6 * 2 * math.pi if cheer else f / 5 * math.pi; w = math.sin(t / 1 + .3); wi = math.cos(t); sd = 1 if s % 2 else -1; q = dict(yaw=c['yaw'] + .05 * wi, roll=.055 * wi + .035 * sd, lean=.03 + .03 * w, head=(.05 * w, .25 * math.sin(s) + .22 * wi)); D = {'uarm.L': (.16, .05, -1), 'farm.L': (.03, -.28, -1), 'uarm.R': (-.14, .0, -1), 'farm.R': (.0, -.2, -1)}; a = c['act']
    if not cheer:
        if a == 'fold': D = {'uarm.L': (.24, -.24, -.95), 'farm.L': (-.95, -.42, .18 + .03 * w), 'uarm.R': (-.24, -.3, -.95), 'farm.R': (.95, -.52, .06 + .03 * w)}
        elif a == 'phone': D.update({'uarm.R': (-.10, -.34, -.9), 'farm.R': (.28, -.8, .62 + .05 * w), 'uarm.L': (.14, -.1, -.95), 'farm.L': (-.45, -.7, .2)}); q['head'] = (.28 + .03 * w, .0)
        elif a == 'hips': D.update({'uarm.L': (.66, .3, -.8), 'farm.L': (-.66, -.3, -.62), 'uarm.R': (-.12, .05, -1)}); q['roll'] += .05
        elif a == 'pocket': D.update({'uarm.L': (.22, .18, -1), 'farm.L': (-.08, -.4, -.9), 'uarm.R': (-.22, .18, -1), 'farm.R': (.08, -.4, -.9)})
        elif a == 'clap': h = abs(math.cos(t * 1.5)) * .4; D = {'uarm.L': (.2, -.42, -.88), 'farm.L': (-.52 + h, -.8, .5), 'uarm.R': (-.2, -.42, -.88), 'farm.R': (.52 - h, -.8, .5)}
        elif a == 'rail': q.update(lean=.5, drop=.03); D = {'uarm.L': (.25, -.5, -.9), 'farm.L': (-.55, -.85, .1), 'uarm.R': (-.25, -.5, -.9), 'farm.R': (.55, -.85, .12)}
        elif a == 'work': D = {'uarm.L': (.2, -.7, -.5), 'farm.L': (-.1, -.9, .3 + .25 * w), 'uarm.R': (-.2, -.6, -.6), 'farm.R': (.1, -.95, .2 - .2 * wi)}
    else:
        k = c['cheer']; u = abs(math.sin(t / 2 + .2)); u2 = abs(math.sin(t / 2 + 1.3)); q['lean'] = -.04 - .05 * u; q['head'] = (-.14, .25 * math.sin(s) + .1 * w); q['twist'] = .12 * w * sd; e = 1 if s % 3 else .7
        if k == 'fists': D = {'uarm.L': (.5, -.3, .1 + .95 * u), 'farm.L': (.0, -.35, 1), 'uarm.R': (-.42, -.35, (.1 + .95 * u2) * e), 'farm.R': (.1, -.3, 1)}
        elif k == 'clap': h = abs(math.sin(t)) * .5; z_ = .25 * e; D = {'uarm.L': (.36, -.7, z_), 'farm.L': (-.6 + h, -.35, .8), 'uarm.R': (-.36, -.7, z_), 'farm.R': (.6 - h, -.35, .8)}
        elif k == 'wave': D.update({'uarm.R': (-.45, -.1, .9), 'farm.R': (.55 * w, -.1, 1), 'uarm.L': (.24, .1, -1), 'farm.L': (-.1, -.5, -.6)})
        elif k == 'pump': D.update({'uarm.R': (-.4, -.35, -.1 + 1.1 * u), 'farm.R': (.1, -.45 + .3 * u, 1), 'uarm.L': (.4, .15, -.9), 'farm.L': (-.5, -.75, .3)}); q['roll'] = .09 * (u - .5)
        elif k == 'shout': D = {'uarm.L': (.5, -.72, -.1), 'farm.L': (-.72, -.25, .66), 'uarm.R': (-.5, -.72, -.1), 'farm.R': (.72, -.25, .66)}; q['lean'] = .10 + .09 * u; q['head'] = (-.25, .2 * math.sin(s))
        elif k == 'raise': D = {'uarm.L': (.6, -.1, .6 + .3 * w), 'farm.L': (.25 * w + .1, -.1, 1), 'uarm.R': (-.5, -.2, .75 - .2 * w), 'farm.R': (.25 * w - .1, -.1, 1)}
        else: D.update({'uarm.R': (-.2, -.6, .35), 'farm.R': (.12, -.4, .9 + .1 * u), 'uarm.L': (.4, -.55, .0), 'farm.L': (-.5 + .1 * w, -.3, .8)})
    if a == 'sit': q['drop'] = .44 - (.03 * abs(w) if cheer else 0); D.update({'thigh.L': (.16, -1, -.06), 'thigh.R': (-.16, -1, -.02), 'shin.L': (.02, .06, -1), 'shin.R': (-.02, -.1, -1)})
    else: g = .05 * wi; sp = .03 + .05 * (s * .37 % 1) + .04 * cheer; L_, R_ = ('L', 'R') if sd > 0 else ('R', 'L'); x = sd; D.update({'thigh.' + L_: (x * (sp + .07), -.10 + g * .4, -1), 'shin.' + L_: (x * .05, .12, -1), 'thigh.' + R_: (-x * sp, .02, -1), 'shin.' + R_: (-x * .01, .05, -1), 'foot.' + L_: (x * .45, -1, -.45), 'foot.' + R_: (-x * .2, -1, -.45)})
    q.update(D); q.update(c.get('pose', {})); return q
def _wm(name, col, rough=.85, emit=0.): return pm('cw' + name + col, col, rough, 0, emit)
def person(c, f=0, cheer=0):
    """Objects of one person in one frame, feet at the origin, facing the camera."""
    if c['kind'] == 'bot': return _bot(c, f, cheer)
    if c['kind'] == 'fish': return _fish(c, f)
    B = _base(c['sex']); P, J = B['P'], B['J']; z = P[:, 2]; fr = P[:, 1]; out = []; R_, H = _skel(B, _pose(c, f, cheer)); sd = c['seed'] % 50; k = c['kit']; arm, leg = B['arm'], B['leg']; fat = c['fat'] * np.clip(1 - abs(z - 1.08) / .22, 0, 1) * 2.2 * (1 - arm); big = {'suit': .030, 'coat': .021, 'hoodie': .020, 'jacket': .017, 'vest': .016, 'knit': .014}.get(k, .010); ze = 1.58 if c['sex'] == 'male' else 1.542; yh = 0. if c['sex'] == 'male' else -.012
    def geo(g, m, face=False):
        o = from_data('p', _skin(B, R_, H, g[0], g[2]), g[1], True); out.append(setm(o, m)); uv = o.data.uv_layers.new(name='u'); F = g[1]; li = np.fromiter((i for q in F for i in q), 'i'); fro = np.repeat(np.asarray(g[3]), [len(q) for q in F]); p = g[4] if len(g) > 4 else g[0]
        if face: u, v = np.where(fro & (p[li, 2] > 1.38), (p[li, 0] + .11) / .22, -1), (p[li, 2] - ze + .17) / .30
        else: u, v = (p[li, 0] + CVX) / (2 * CVX), (p[li, 2] / CVZ).clip(.002, .998) * .5 + np.where(fro, 0, .5)
        uv.data.foreach_set('uv', np.stack([u, v], 1).astype('f').ravel()); return o
    def rigid(obs, bone, m):
        a, h = H[bone]; r = R_[bone].to_4x4(); r.translation = h - R_[bone] @ a
        for o in obs: o.data.transform(r); out.append(setm(o, m))
    do = c.get('do', 'short') if not c.get('long') else 'long'; ck = (c['sex'], k, c.get('low'), c['hat'], sd, c['fat'], do); fist = bool(cheer) and c['cheer'] in ('fists', 'pump'); bot = {'suit': .05, 'coat': .8, 'skirt': .96, 'tee': .85, 'shirt': .83}.get(k, .87)
    if ck not in BASE:
        G = {}; neck = J['neck'].z; tee = k in ('tee', 'skirt'); sleeve = .5 if tee else 1.1; kp = (B['head'] > .3) | (B['hand'] > .3) | ((arm > .5) & (z < J['elbow'].z + .10) if tee else (B['hand'] > .02)) | ((z > neck - .05) & (abs(P[:, 0]) < .10)) | ((z < .5) & (z > .05) if k == 'skirt' else np.zeros(len(P), bool)); kp &= ~((z < neck - .06) & (arm < .3) & (z > .6)) & ~((abs(P[:, 0]) > .105) & (arm < .5) & (z > .6))
        for n_, cu in (('skin', .75), ('fist', .35)):                         # fingers: a little curled, or a fist
            Q = P.copy()
            for s_ in (-1, 1): a, e = (V((v.x * s_, v.y, v.z)) for v in (J['wrist'], J['hand'])); d = np.array((e - a).normalized()); m = (B['hand'] > .3) & (P[:, 0] * s_ > 0); t_ = (P - np.array(a)) @ d; lim = .07; over = np.maximum(t_ - lim, 0) * m; Q -= (over * (1 - cu))[:, None] * d; Q[:, 1] -= over * (1 - cu) * .35
            G[n_] = _garment(B, kp, 0, P0=Q)
        elbow = z > (J['elbow'].z + .06); torso = (z > bot - .09) & (B['head'] < .55) | (arm > .25); sl = (B['hand'] < .45) & ((arm < .5) | (not tee) | elbow); col_ = smoothstep(neck - .015, neck + .03, z) * (arm < .2); cuff_ = smoothstep(.12, .4, B['hand']); thin = (1 - .8 * col_ * (k not in ('hoodie', 'suit'))) * (1 - .6 * cuff_)
        G['top'] = _garment(B, torso & sl & (z < neck + .035), (big + fat + .010 * smoothstep(1.08, .98, z) * (arm < .25)) * thin, (.006 if k != 'suit' else .012), sd, 42 if k not in ('tee', 'suit') else 26, hold=smoothstep(neck - .10, neck - .02, z)); rest_ = G['top'][0].copy(); tp = G['top'][0]; na = G['top'][2][:, [i for i, q in enumerate(B['names']) if q[:4] in ('uarm', 'farm', 'hand')]].sum(1) < .25
        if k != 'suit': low_ = na & (tp[:, 2] < bot + .02); tp[low_, 2] = bot + .006 * np.sin(tp[low_, 0] * 23 + sd); hemk = smoothstep(1.02, bot, np.where(na, tp[:, 2], 9.)) * (k != 'skirt'); g_ = .012 if k in ('hoodie', 'knit') else .024; tp[:, 1] += np.sign(tp[:, 1] + .01) * g_ * hemk; tp[:, 0] *= 1 + (.05 if g_ < .02 else .08) * hemk; rest_[low_, 2] = bot + .004     # a straight hem that hangs a little away from the legs
        if k == 'vest': aw = arm[np.unique([i for f_ in B['F'] if all((torso & sl & (z < neck + .035))[i] for i in f_) for i in f_])]; x_ = abs(rest_[:, 0]); rest_[:, 0] = np.sign(rest_[:, 0]) * np.where(aw > .5, np.maximum(x_, .215), np.minimum(x_, .19))       # sleeves of another colour
        G['top'] = (*G['top'], rest_)
        if k == 'suit': G['glove'] = _garment(B, B['hand'] > .2, .012)
        if c.get('low') and k != 'skirt': G['low'] = _garment(B, (z < 1.0) & (z > .055) & (arm < .3), .011 + fat * .5 + .012 * smoothstep(.45, .12, z), .006, sd + 9, 20)
        from scipy.spatial import ConvexHull; sp_, sf_, sw_ = [], [], []          # shoes: the tight skin of a foot, so no toes show
        for s_ in (-1, 1): ix = np.where(((B['foot'] > .4) & (z < .125) | (z < .07)) & (P[:, 0] * s_ > 0))[0]; q = P[ix] + B['N'][ix] * np.where(z[ix] > .03, .010, .005)[:, None]; hu = ConvexHull(q); o_ = [(t[::-1] if np.dot(np.cross(q[t[1]] - q[t[0]], q[t[2]] - q[t[0]]), e[:3]) < 0 else t) for t, e in zip(hu.simplices, hu.equations)]; n0 = sum(map(len, sp_)); sp_.append(q); sw_.append(B['W'][ix]); sf_ += [tuple(int(v) + n0 for v in t) for t in o_]
        G['shoe'] = (np.vstack(sp_), sf_, np.vstack(sw_), [True] * len(sf_))
        if do != 'bald':                                                     # hair: a real hairline over the brows, free ears, volume on top
            hl, y_ = z - ze, fr - yh; line_ = np.interp(y_, (-.135, -.10, -.055, -.03, -.012, .01), (.068, .06, .035, .012, -.02, -.075 if do in ('short', 'quiff', 'afro', 'bun') else -.10)); mk = (B['head'] > .8) & (hl > line_); up_ = smoothstep(.03, .11, hl); off = {'short': .006 + .010 * up_, 'quiff': .004 + .016 * up_ * smoothstep(.05, -.12, y_) + .010 * up_, 'afro': .018 + .014 * up_, 'bun': .007 + .004 * up_}.get(do, .012 + .012 * up_); off = off * (1 if not c['hat'] else .45) * smoothstep(-.006, .014, hl - line_) + .002
            G['hair'] = _garment(B, mk, off, .010 if do != 'afro' else .022, sd + 3, 5)
            if do in ('long', 'bob'):                                          # locks that fall beside the face
                lo = -.24 if do == 'long' else -.125; n1 = 30; pts = []
                for i in range(9):
                    v = i / 8; zz = ze + .055 + (lo - .055) * v
                    for a_ in range(n1 + 1): th = (-.16 + 1.32 * a_ / n1) * math.pi; rx = .098 + .012 * math.sin(v * 2.6) - .012 * v * (do == 'bob') + .004 * math.sin(a_ * 2.1 + sd); pts.append((rx * math.cos(th), yh - .035 + (.100 + .010 * v + .004 * math.sin(a_ * 1.7)) * math.sin(th), zz + .012 * math.sin(a_ * 1.3 + sd) * v))
                W_ = np.zeros((len(pts), len(B['names']))); vv = np.repeat(np.arange(9) / 8, n1 + 1); cz = np.clip((ze - .13 - np.array(pts)[:, 2]) / .12, 0, .6); W_[:, B['names'].index('head')] = 1 - cz; W_[:, B['names'].index('chest')] = cz; F_ = [(i * (n1 + 1) + a, i * (n1 + 1) + a + 1, (i + 1) * (n1 + 1) + a + 1, (i + 1) * (n1 + 1) + a) for i in range(8) for a in range(n1)]; G['lock'] = (np.array(pts), F_, W_, np.ones(len(F_), bool))
        BASE[ck] = G
    G = BASE[ck]; sk = ('skin', c['seed'], c['skin'], c['hair'], c.get('beard')); m = _tex(sk, _eyes(c, ze) if sk not in MATS else None, .55, 0)
    if k != 'suit': geo(G['fist' if fist else 'skin'], m, True)
    else: geo(G['glove'], _wm('gl', '#4a4844', .7))
    tk = ('top', c['seed'], k, c['top'], c.get('print')); mt = _tex(tk, _dye(c, 'top', bot) if tk not in MATS else None, .9); geo(G['top'], mt)
    if k == 'suit': q = bx('_p', (.34, .2, .5), (0, .24, 1.2), None, bev=.05); q2 = bx('_p', (.2, .07, .16), (0, -.19, 1.2), None, bev=.02); LAY.pop('_p'); rigid([q], 'chest', _wm('pk', '#8f8c86', .6)); rigid([q2], 'chest', _wm('bx', '#4a4c52', .5))
    if 'low' in G: lk = ('low', c['seed'], c['low'], k); geo(G['low'], _tex(lk, _dye(c, 'low', 0) if lk not in MATS else None, .85))
    if k in ('skirt', 'coat'):                                                 # hanging cloth: a ring that follows hips and thighs
        z1, z0 = 1.0, (.52 if k == 'skirt' else .58); nn, mm = 40, 7; pts = []; W = np.zeros(((nn + 1) * mm, len(B['names'])));
        for i in range(mm):
            v = i / (mm - 1); zz = z1 + (z0 - z1) * v
            for a_ in range(nn + 1): a = 2 * math.pi * a_ / nn; fl = .012 * math.sin(a * 7 + sd) * v; pts.append(((.165 + .075 * v + fl) * math.cos(a), -.005 + (.125 + .075 * v + fl) * math.sin(a), zz)); w = .55 * v; W[len(pts) - 1, B['names'].index('hips')] = 1 - w; W[len(pts) - 1, B['names'].index('thigh.' + ('L' if math.cos(a) > 0 else 'R'))] = w
        geo((np.array(pts), [(i * (nn + 1) + a, i * (nn + 1) + a + 1, (i + 1) * (nn + 1) + a + 1, (i + 1) * (nn + 1) + a) for i in range(mm - 1) for a in range(nn)], W, [a >= nn / 2 for i in range(mm - 1) for a in range(nn)]), mt if k == 'coat' else _wm('sk_', c['low'] or c['top'], .9))
    geo(G['shoe'], _wm('shoe', ('#1a1816', '#b8b4aa', '#3a2a1e')[sd % 3], .6)); sc_ = J['head'] + V((0, 0, 0)); hc = V((0, yh - .045, ze + .035)); ht = c['hat']; mh = _wm('hair', c['hair'], .8)
    if ht not in ('helmet', 'copper') and 'hair' in G:
        geo(G['hair'], mh); geo(G['lock'], mh) if 'lock' in G else None
        if do == 'bun': rigid([sphere('bn', .042, (0, yh + .055, ze + .075), 12, 10)], 'head', mh)
    if k == 'hoodie' and ht != 'hood': rigid([torus('hd', .088, .034, (0, yh + .035, J['neck'].z + .015), 22, 8, rot=(.42, 0, 0))], 'chest', _wm('hd', c['top'], .95))
    if k == 'coat': rigid([torus('cl', .074, .020, (0, yh + .010, J['neck'].z + .018), 22, 8, rot=(.30, 0, 0))], 'chest', _wm('hd', c['top'], .95))
    if ht in ('beanie', 'hood', 'cap'):
        d = sphere('ht', 1, tuple(hc + V((0, .0, .0))), 24, 16, (.088, .110, .100 if ht == 'beanie' else .090)); delete_low(d, hc.z + (-.02 if ht != 'hood' else -.1)); m = _wm('hat', c['top'] if ht == 'hood' else ('#3a4250', '#7a3a34', '#2c2c30')[sd % 3], .95); ob = [d]
        if ht == 'cap': o = sphere('br', 1, (0, yh - .165, ze + .052), 18, 6, (.074, .075, .006)); q = co(o); q[:, 2] -= (q[:, 0] / .074) ** 2 * .016 + np.maximum(0, -(q[:, 1] - yh + .165)) * .18; set_co(o, q); ob.append(o)
        if ht == 'beanie': ob.append((lambda o: (set_co(o, co(o) * np.array((1, 1.22, 1)) + np.array(hc + V((0, 0, .008)))), o)[1])(torus('rm', .084, .013, (0, 0, 0), 24, 8)))
        rigid(ob, 'head', m)
    if ht == 'ears': rigid([sphere('e', .042, tuple(V((s * .092, yh - .035, ze - .005))), 10, 8, (.6, 1, 1.15)) for s in (-1, 1)], 'head', _wm('ear', '#a83a2a', .5)); rigid([torus('eb', .102, .009, tuple(V((0, yh - .035, ze + .018))), 20, 6, rot=(math.pi / 2, 0, 0))], 'head', _wm('dk', '#1c1c20', .6))
    if ht in ('helmet', 'copper'): hc = V((0, yh - .03, ze + .005)); cu = ht == 'copper'; rigid([sphere('he', .165, tuple(hc + V((0, .01, .01))), 24, 16)], 'head', pm('cwhel' + c['top'], '#8a6a3a' if cu else c['top'], .45, .8 if cu else 0)); rigid([sphere('vi', .135, tuple(hc + V((0, -.062, .01))), 20, 14, (.95, .8, .8 if not cu else .7))], 'head', pm('cwvis', '#141a22', .12, .3)); rigid([torus('hr', .125, .02, tuple(J['neck'] + V((0, -.0, .03))), 24, 8)], 'chest', _wm('jt', '#3a3c42', .7))
    hand = [n for n, on in (('hand.R', (c['act'] == 'phone' and not cheer) or (c['cheer'] == 'phone' and cheer)),) if on]
    for n in hand: a = J['hand'].copy(); a.x *= -1; rigid([(lambda o: (LAY.pop('_p'), o)[1])(bx('_p', (.075, .012, .15), tuple(a + V((0, -.02, -.05))), None, bev=.004))], n, pm('cwph', '#c8d8ea', .3, 0, .9))
    if c.get('prop') == 'lamp': a = J['hand'].copy(); a.x *= -1; rigid([(lambda o: (LAY.pop('_p'), o)[1])(bx('_p', (.05, .05, .26), tuple(a + V((0, -.02, -.1))), None, bev=.01))], 'hand.R', pm('cwwand', c.get('propcol', '#ff8a4a'), .4, 0, 3.5))
    S = Matrix.Scale(c['h'], 4)
    for o in out: o.data.transform(S)
    return out
def _bot(c, f, cheer):
    """Small spectator machine of our own: egg body, one lens, two thin arms, floating on a skirt of light."""
    t = f / 6 * 2 * math.pi if cheer else f / 5 * math.pi; w = math.sin(t); y = .05 * w if not cheer else .09 * abs(math.sin(t / 2)) * 2; m, dk, ey = _wm('bot', c['col'], .35), _wm('dk', '#1c1c20', .5), pm('cweye%d' % (c['seed'] % 2), ('#9fe8ff', '#ffb0a0')[c['seed'] % 2], .3, 0, 5 if cheer else 2.2); z = .74 + y; out = [setm(sphere('b', .30, (0, 0, z), 28, 20, (.86, .82, 1.18)), m), setm(sphere('f', .2, (0, -.13, z + .12), 24, 16, (.98, .72, .72)), pm('cwvis', '#141a22', .12, .3)), setm(sphere('e', .062, (.03 * w, -.262, z + .13), 14, 10, (1, .35, 1 if f % 6 != 4 or cheer else .25)), ey), setm(torus('r', .255, .02, (0, 0, z - .09), 30, 8), dk), setm(lathe('_p', [(.05, .2), (.16, .12), (.2, .02), (.0, .0)], (0, 0, .22 + y), None, 20), dk)]; LAY.pop('_p', None)
    for s in (-1, 1):
        up = cheer and (c['cheer'] != 'wave' or s > 0); a = V((s * .25, 0, z + .03)); e = a + (V((s * .13, -.05, .18 + .1 * abs(w))) if up else V((s * .13, -.06, -.17))); h = e + (V((s * (.02 + .09 * w), -.04, .27)) if up else V((-s * .05, -.16, -.13 + .03 * w))); out += [setm(tube('a', [a, e, h], .021, 8), dk), setm(sphere('h', .045, h, 10, 8), m)]
    k = Matrix.Rotation(.3 * math.sin(c['seed'] * 1.7) + .06 * w, 4, 'Z') @ Matrix.Scale(1.15 * c['h'], 4)
    for o in out: o.data.transform(k)
    return out
def _fish(c, f):
    t = f / 12 * 2 * math.pi; L = .34
    def g(u, v): x = (u - .5) * 2 * L; b = math.sin(math.pi * min(1, (u * .96 + .04)) ** .7) ** .8 * .105 if u < .86 else .02 + (u - .86) * .62; bend = math.sin(t - u * 3.4) * .055 * u; a = v * 2 * math.pi; return (x, math.cos(a) * b * .38 + bend, .5 + math.sin(a) * b)
    o = sheet('fi', 24, 12, g); fin = setm(from_data('fn', [(-.06, .0, .59), (.12, 0, .58), (.10, .01, .68)], [(0, 1, 2)], False), _wm('fi', c['col'], .4)); e = setm(sphere('e', .014, (-L * .78, -.03, .52), 8, 6), _wm('dk', '#101014', .2)); return [setm(o, _wm('fi', c['col'], .4)), fin, e]
def crowd(key, cast, bands, lite=None, lum=.05, px=88.5, q=64, rest=.06, seed=5, idle=6, cheer=6, rim=1., hop=True, mid=.5, gap=.62, cap=80):
    """People of the stage. cast: Cast('street', 8) and your changes. bands: [(x0, x1, y, z of their feet, how many, optional dict(rows=[...], scale=, roam=(m/s, half range), act=...))].
    The first `lite` people of the finished list stand on phones too. The middle 5 m get `mid` times the density. Needs no light: the sheet is lit here with the stage's key and sky hue, then scaled to mean luminance lum."""
    KIT['crowd'] = dict(key=key, cast=cast, bands=bands, lite=lite, lum=lum, px=px, q=q, rest=rest, seed=seed, idle=idle, cheer=cheer, rim=rim, hop=hop, mid=mid, gap=gap, cap=cap); r = random.Random(seed); pl = []
    for b in bands:
        x0, x1, y, z, n = b[:5]; o = b[5] if len(b) > 5 else {}; rows = o.get('rows') or list(range(len(cast))); tries = 0; got = []
        while len(got) < n and tries < 4000:
            tries += 1; x = r.uniform(x0, x1); x = got[-1][0] + r.choice((-1, 1)) * r.uniform(gap, gap * 1.25) if got and 'roam' not in o and r.random() < .6 else x; g = o.get('gap', gap) * (1 if tries < 2500 else .7)
            if not x0 <= x <= x1 or abs(x) < 2.5 and r.random() > mid: continue                                          # they stand in twos and threes, not in a row
            if any(abs(x - p[0]) < g for p in got): continue
            near = {p[4] for p in pl + got if abs(p[0] - x) < 3}; c = [k for k in rows if k not in near] or rows; row = r.choice(c); got.append([round(x, 2), round(y + r.uniform(-.12, .12), 2), round(z, 2), round(o.get('scale', 1) * r.uniform(.96, 1.04), 3), row, r.choice((-1, 1)), round(r.uniform(.72, 1.1) * cast[row]['tint'], 2), list(o['roam'][i] * (r.choice((-1, 1)) * r.uniform(.7, 1.2) if i == 0 else 1) for i in (0, 1)) if 'roam' in o else 0])
            if 'roam' in o: p = got[-1]; p[3] = round(o.get('scale', 1) * r.uniform(.6, 1.2), 3); p[2] = round(z + r.uniform(-1, 1) * o.get('tall', 1.), 2); p[1] = round(y + r.uniform(-1, 1) * o.get('deep', .8), 2); p[5] = -1 if p[7][0] > 0 else 1
        pl += got
    r.shuffle(pl); KIT['crowd']['place'] = pl; sh = pm('proxy', '#3a3632', .9)
    for x, y, z, s, row, *_ in pl:                                          # unseen stand-ins: the floor and the walls get their shadows and contact
        if cast[row]['kind'] == 'human' and (not _[-1]): o = setm(tube('px', [V((x, y, z + .06)), V((x, y, z + .5)), V((x, y, z + 1.3 * s)), V((x, y, z + 1.66 * s))], [.13, .15, .2, .1][0] * 1.3, 8), sh); o.visible_camera = False; o.visible_glossy = False; KIT['proxy'].append(o)
    print('crowd', len(pl), 'people'); return pl
def _sheet(out):
    """Renders everybody in every frame as one orthographic picture."""
    K = KIT['crowd']; cs, cols = K['cast'], K['idle'] + K['cheer']; fish = cs[0]['kind'] == 'fish'; cw, ch = 112, 208; w, h = cw / K['px'], ch / K['px']; sc = bpy.context.scene; old = (sc.camera, sc.world); hid = [o for o in bpy.data.objects if not o.hide_render]; 
    for o in hid: o.hide_render = True
    L = look(K['key']); made = []; n = len(cs)
    for r_, c in enumerate(cs):
        for f in range(cols):
            M = Matrix.Translation(((f + .5) * w, (r_ * cols + f) * 4. % 97, -(r_ + 1) * h + .035 * 1))
            for o in person(c, f if f < K['idle'] or c['kind'] == 'fish' else f - K['idle'], int(f >= K['idle'] and c['kind'] != 'fish')): o.matrix_world = M @ o.matrix_world; made.append(o)
    cam = link(bpy.data.objects.new('ccam', bpy.data.cameras.new('ccam'))); cam.data.type = 'ORTHO'; cam.data.ortho_scale = max(cols * w, n * h); cam.data.clip_end = 400; cam.location = (cols * w / 2, -60, -n * h / 2); cam.rotation_euler = (math.pi / 2, 0, 0); sc.camera = cam; wd = bpy.data.worlds.new('cw'); wd.use_nodes = True; hz = np.array(hexc(L['haze'][0])); hz = hz.mean() * .55 + hz * .45; wd.node_tree.nodes['Background'].inputs[0].default_value = (*hz, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .9; sc.world = wd
    v = key_dir(K['key']); lam = [lamp(tuple(V((v.x * 1.6, v.y * .55, v.z)) * 50), 2.6, '#fff4e8', .25, 'SUN', (0, 0, 0)), lamp((-40, 34, 30), 4.2 * K['rim'], L['rimL'][0], .1, 'SUN', (0, 0, 0)), lamp((40, 34, 30), 4.2 * K['rim'], L['rimR'][0], .1, 'SUN', (0, 0, 0))]
    S = 2 if KIT.get('fine') else 1; a, _e = _shot(f'{out}/crowd', cols * cw * S, n * ch * S, 24 if S == 2 else 16, True, 0.)
    if S == 2: p = a.copy(); p[..., :3] *= p[..., 3:]; p = (p[::2, ::2] + p[1::2, ::2] + p[::2, 1::2] + p[1::2, 1::2]) / 4; p[..., :3] /= np.maximum(p[..., 3:], 1e-4); a = p
    al = a[..., 3] > .6; g = LOOKGAIN = L['gain']; m = (a[..., :3][al] @ np.array([.2126, .7152, .0722])).mean(); a[..., :3] = soft_clip(a[..., :3] * K['lum'] / (2 * g) / m); d = np.dstack([SRGB(np.clip(a[..., :3], 0, 1)) * 255, a[..., 3] * 255]); d = dilate(d, 10); qq = K['q']
    from PIL import Image; d[..., 3] = np.where(d[..., 3] > 200, 255, np.where(d[..., 3] < 50, 0, 128)); e = d                 # three steps of edge are enough for the cut-out and half the size
    while True:
        b = webp(e, qq, 100)
        if len(b) <= K['cap'] * 1024 or e.shape[1] < d.shape[1] * .7: break
        qq -= 8
        if qq < 44: qq = 60; e = np.asarray(Image.fromarray(np.clip(e, 0, 255).astype('uint8')).resize((round(e.shape[1] * .88), round(e.shape[0] * .88)), Image.LANCZOS)).astype(float); e[..., 3] = np.where(e[..., 3] > 170, 255, np.where(e[..., 3] < 70, 0, 128))
    Image.fromarray(d.round().astype('uint8')).save(f'{out}/crowd.png'); print('crowd sheet', len(b) // 1024, 'KB')
    for o in made + lam + [cam]: bpy.data.objects.remove(o)
    for o in hid: o.hide_render = False
    sc.camera, sc.world = old; lite = K['lite'] if K['lite'] is not None else len(K['place']) // 2
    return dict(img=B64(b), cols=cols, rows=n, idle=K['idle'], cw=cw, ch=ch, w=w, h=h, gain=2., lite=lite, rest=K['rest'], nohop=0 if K['hop'] else 1, place=K['place'])

# ---------------------------------------------------------------- end walls
WALL_X = 8.55
def wall_add(obs, part='fixed', link_=False):
    """Hands objects to the end wall. Model the LEFT one where it stands: inner face at x = -8.55, away from the fight is smaller x, from y -3.2 (near the camera) to y 5. The right one is its mirror image.
    part: fixed (always there), mid (gone once broken: the section between y -.8 and .8, where bodies hit), broken (shows only then: stumps, rubble), crack (shows after the first hit). link_: a sheet the game cuts into chain-link."""
    for o in obs if isinstance(obs, (list, tuple)) else [obs]: o['part'] = dict(fixed=0, mid=1, broken=2, crack=3)[part] + (8 if link_ else 0); KIT['wall'].append(o)
def shards(kind='stone', cols=('#8a8690', '#6a6670', '#a8a4ac'), n=24, size=None, sparks=False): KIT['shards'] = dict(kind=kind, cols=list(cols), n=n, sparks=sparks, **({'size': size} if size else {}))
def _wl(fn, *a, **k): n = len(LAY.get('_w', [])); fn('_w', *a, **k); flush(); o = LAY['_w'][n:]; del LAY['_w'][n:]; return o
def end_walls(kind, m=None, m2=None):
    """Ready-made walls: barrier (concrete blocks, chain-link above), balustrade (stone, one urn), shelf (low bookcase, brass rail), rail (steel crowd barrier with a board), crates (cases and a net), rock. m, m2: your own materials."""
    X = WALL_X; Y = [-3.2, -.8, .8, 2.9, 5.0]; part = lambda i: 'mid' if i == 1 else 'fixed'; x = X + .25
    if kind == 'barrier':
        m = m or grime(tx('concrete_wall_008', 2.5, '#8d8a90'), .6); st = m2 or pm('wst', '#5a5c62', .4, .8)
        for i in range(4):
            a, b = Y[i] + .02, Y[i + 1] - .02; c, l = (a + b) / 2, b - a; o = from_data('jb', [(-X - w_, y_, z_) for y_ in (a, b) for w_, z_ in ((0, 0), (.0, .12), (.13, .38), (.18, 1.1), (.34, 1.1), (.39, .38), (.52, .12), (.52, 0))], [tuple(range(8)), tuple(range(15, 7, -1))] + [(k, (k + 1) % 8, 8 + (k + 1) % 8, 8 + k) for k in range(8)][:7], False); bevel(o, .02, 1); wall_add(setm(o, m), part(i)); wall_add(setm(from_data('ln', [(-X - .26, a, 1.1), (-X - .26, b, 1.1), (-X - .26, b, 2.35), (-X - .26, a, 2.35)], [(0, 1, 2, 3)], False), st), part(i), True)
            wall_add(_wl(lambda l_: rod(l_, [(-X - .26, a, 2.35), (-X - .26, b, 2.35)], .025, st, 5)), part(i)); wall_add(_wl(lambda l_: rod(l_, [(-X - .26, a, 1.05), (-X - .26, a, 2.4)], .03, st, 6)), 'fixed')
        r = random.Random(3); mr = tx('concrete_wall_008', 1.2, '#b0adb2') if not m2 else m; wall_add([setm(_rock((-X - r.uniform(.05, .5), r.uniform(-.75, .75), r.uniform(.05, .2)), r.uniform(.1, .26), q), mr) for q in range(7)], 'broken'); shards('stone', ('#8d8a90', '#6f6c74', '#a5a2a8'), sparks=True)
    elif kind == 'balustrade':
        m = m or tx('marble_01', 2.4, '#b9bcc8', gloss=(.3, .6))
        for i in range(4):
            a, b = Y[i], Y[i + 1]; c, l = (a + b) / 2, b - a; wall_add(_wl(bx, (.34, l, .18), (-x, c, .09), m, bev=.02), 'fixed'); wall_add(_wl(bx, (.32, l - .01, .13), (-x, c, 1.02), m, bev=.02), part(i))
            for k in range(int((l - .1) / .34)): wall_add(_wl(lathe, [(.05, .18), (.095, .32), (.04, .55), (.05, .96)], (-x, a + .2 + k * .34, 0), m, 5), part(i))
        for y in (-3.1, -.85, .85, 4.9): wall_add(_wl(bx, (.42, .36, 1.2), (-x, y, .6), m, bev=.02), 'fixed')
        wall_add(_wl(lathe, [(.1, 1.2), (.07, 1.28), (.24, 1.5), (.28, 1.66), (.2, 1.72), (.24, 1.78), (0, 1.74)], (-x, .85, 0), m, 14), 'fixed'); r = random.Random(4); wall_add([setm(_rock((-X - r.uniform(.05, .5), r.uniform(-.6, .6), r.uniform(.2, .28)), r.uniform(.08, .2), q), m) for q in range(7)], 'broken'); shards('stone', ('#b9bcc8', '#9a9daa', '#d0d2da'))
    elif kind == 'shelf':
        m = m or tx('dark_wood', 1.6, '#b07c52', gloss=(.3, .6)); br = m2 or pm('wbr', '#b8893a', .3, 1); pal = [pm(f'bk{i}', c, .7) for i, c in enumerate(('#5a2020', '#22384f', '#2c4a34', '#6a5426', '#38284a', '#6f3826', '#b8a67e'))]
        for i in range(4):
            a, b = Y[i], Y[i + 1]; c, l = (a + b) / 2, b - a; wall_add(_wl(bx, (.5, l, .07), (-x, c, 1.28), m), part(i)); wall_add(_wl(bx, (.46, l, .14), (-x, c, .07), m), 'fixed'); wall_add(_wl(bx, (.04, l, 1.2), (-x - .2, c, .66), m), part(i)); wall_add(_wl(bx, (.4, l, .03), (-x, c, .68), m), part(i)); wall_add(_wl(bx, (.48, .07, 1.2), (-x, a + .035, .66), m), 'fixed')
            for z_ in (.14, .7): 
                y = a + .1; r = random.Random(i * 7 + int(z_ * 10))
                while y < b - .12: w_ = r.uniform(.08, .17); h_ = r.uniform(.3, .46); wall_add(setm(_spine(-x + .2, y, w_ * .96, z_, h_), r.choice(pal)), part(i)); y += w_ + (.1 if r.random() < .1 else 0)
            wall_add(_wl(lambda l_: rod(l_, [(-x + .1, a, 1.5), (-x + .1, b, 1.5)], .02, br, 6)), part(i)); wall_add(_wl(lambda l_: rod(l_, [(-x + .1, a, 1.3), (-x + .1, a, 1.52)], .018, br, 6)), 'fixed')
        r = random.Random(5); wall_add([o for _ in range(12) for o in _wl(bx, (r.uniform(.2, .3), r.uniform(.04, .08), r.uniform(.14, .2)), (-X - r.uniform(-.25, .45), r.uniform(-.8, .8), r.uniform(.05, .16)), r.choice(pal), (r.uniform(-1.6, 1.6), r.uniform(-.5, .5), r.uniform(0, 3)))], 'broken'); shards('page', ('#e8dfc8', '#d8ccb0', '#f0eadc'), 30)
    elif kind in ('rail', 'crates', 'rock'):
        st = m or pm('wst2', '#a8acb4', .35, .85); bd = m2 or pm('wbd', '#1c2440', .5)
        if kind == 'rail':
            for i in range(4):
                a, b = Y[i] + .03, Y[i + 1] - .03; c = (a + b) / 2
                for z_ in (.12, 1.16): wall_add(_wl(lambda l_: rod(l_, [(-x, a, z_), (-x, b, z_)], .024, st, 7)), part(i))
                for k in range(int((b - a) / .16) + 1): yy = a + k * (b - a) / int((b - a) / .16); wall_add(_wl(lambda l_: rod(l_, [(-x, yy, .12), (-x, yy, 1.16)], .010 if 0 < k < int((b - a) / .16) else .024, st, 5)), part(i))
                wall_add(_wl(bx, (.05, b - a - .1, .62), (-x + .05, c, .72), bd, bev=.01), part(i)); wall_add([o for yy in (a + .25, b - .25) for o in _wl(bx, (.55, .05, .04), (-x, yy, .03), st)], 'fixed')
            wall_add([o for yy, t in ((-.45, .5), (.35, -.4)) for o in _wl(bx, (.05, .9, .5), (-x - .1, yy, .2), bd, (1.3, t, .3))], 'broken'); shards('glass', ('#2a3a6a', '#a8acb4', '#5a6a9a'), sparks=True)
        elif kind == 'crates':
            r = random.Random(6); m = m or tx('metal_plate', 1.4, '#7a8068', metal=.3, gloss=(.4, .7))
            for i in range(4): a, b = Y[i], Y[i + 1]; c, l = (a + b) / 2, b - a; h = (1.25, 1.05, 1.35, 1.1)[i]; wall_add(_wl(bx, (.8, l - .08, h), (-X - .42, c, h / 2), m, (0, 0, r.uniform(-.04, .04)), .03), part(i)); wall_add([o for k in (.3, .7) for o in _wl(bx, (.84, .06, h + .02), (-X - .42, a + l * k, h / 2 + .005), bd, bev=.005)], part(i)); (wall_add(_wl(bx, (.6, l * .6, .5), (-X - .5, c, h + .25), m, (0, 0, .15), .02), part(i)) if i != 1 else None)
            wall_add([o for _ in range(6) for o in _wl(bx, (r.uniform(.1, .5), r.uniform(.2, .6), .04), (-X - r.uniform(.1, .6), r.uniform(-.7, .7), r.uniform(.05, .35)), m, (r.uniform(-.7, .7), r.uniform(-.7, .7), r.uniform(0, 3)))], 'broken'); shards('wood', ('#7a8068', '#5a5f4c', '#9aa088'), sparks=True)
        else:
            m = m or tx('aerial_rocks_02', 3, '#8a8078'); r = random.Random(8); [wall_add(setm(_rock((-X - .5, y, .35), r.uniform(.6, .8), q, (1, 1.3, r.uniform(1.0, 1.5))), m), 'mid' if abs(y) < .8 else 'fixed') for q, y in enumerate((-3, -2., -1.2, -.4, .4, 1.3, 2.3, 3.3, 4.4))]; wall_add([setm(_rock((-X - r.uniform(0, .5), r.uniform(-.7, .7), .1), r.uniform(.12, .28), q), m) for q in range(8)], 'broken'); shards('stone', ('#8a8078', '#6a625c', '#a89e94'))
def _spine(x, y, w, z, h): P = [(a, b, c) for a in (x, x - .2) for b in (y, y + w) for c in (z, z + h)]; return from_data('bk', P, [(0, 2, 3, 1), (1, 3, 7, 5), (0, 1, 5, 4), (2, 6, 7, 3)], False)
def _rock(c, r, seed, k=(1, 1, 1)):
    o = sphere('rk', r, (0, 0, 0), 9, 6, k); p = co(o); set_co(o, p * np.array([[1 + .55 * noise.noise(V(q) * (1.9 / r) + V((seed * 5.1, 0, 0)))] for q in p]) + np.array(c)); return o
def _walls(key, px=640, spp=48, q=72, lum=.045):
    """Joins, unwraps and bakes the end wall with the light of the set, then packs it."""
    for o in KIT['wall']:
        n = len(o.data.polygons); a = o.data.attributes.new('part', 'INT', 'FACE'); a.data.foreach_set('value', np.full(n, int(o['part'])))
    bpy.context.view_layer.update(); obs = KIT['wall']
    for o in obs:
        bake(o); bm = bmesh.new(); bm.from_mesh(o.data)
        if int(o['part']) < 8 and not o.name.startswith('bk'): bmesh.ops.recalc_face_normals(bm, faces=bm.faces)                                        # the bake looks outward from every face
        bm.to_mesh(o.data); bm.free()
    o = join('endwall', obs); active(o); o.data.update(); mod(o, 'TRIANGULATE'); uv = o.data.uv_layers.new(name='bk'); o.data.uv_layers.active = uv; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15, island_margin=.004); bpy.ops.object.mode_set(mode='OBJECT'); sc = bpy.context.scene; pf = np.empty(len(o.data.polygons), 'i'); o.data.attributes['part'].data.foreach_get('value', pf); gone = np.zeros(len(o.data.vertices), bool); gone[[v for q_, k_ in zip(o.data.polygons, pf) if k_ & 7 == 2 for v in q_.vertices]] = True; P0 = co(o).copy(); P1 = P0.copy(); P1[gone] += [2.2, 0, 0]; mid_ = np.zeros(len(P0), bool); mid_[[v for q_, k_ in zip(o.data.polygons, pf) if k_ & 7 == 1 for v in q_.vertices]] = True; P1[mid_] -= [2.6, 0, 0]; set_co(o, P1)      # rubble is baked in the open, or it leaves black spots on the whole wall; the part that breaks away too, or the ends beside the gap are black
    im = bpy.data.images.new('wb', px, px, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
    for m in {s.material for s in o.material_slots if s.material}: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    for q_ in bpy.data.objects: q_.visible_camera = True; q_.is_holdout = False
    sc.cycles.samples = spp; fill = [lamp((-2.5, -2, 5), 220, '#fff6ee', 4, 'AREA', (-WALL_X, 0, .8)), lamp((-4, 6, 4), 90, '#eef2ff', 3, 'AREA', (-WALL_X, 2, .8))]; bpy.ops.object.bake(type='COMBINED', margin=4); [bpy.data.objects.remove(q_) for q_ in fill]; a = np.empty(px * px * 4, 'f'); im.pixels.foreach_get(a); a = a.reshape(px, px, 4)[::-1, :, :3].astype(float); a = a * 2 ** KIT['expo']; on = a.max(2) > .0005; mean = float((a[on] @ np.array([.2126, .7152, .0722])).mean()); kw = float(np.clip(lum / (2 * look(key)['gain']) / max(mean, 1e-5), .35, 8)); a = soft_clip(a * kw); print('wall mean', round(mean, 4), 'x', round(kw, 2)); b = webp(SRGB(np.clip(a, 0, 1)) * 255, q)
    set_co(o, P0); me = o.data; me.calc_loop_triangles(); uvs = me.uv_layers['bk'].uv; part = np.empty(len(me.polygons), 'i'); me.attributes['part'].data.foreach_get('value', part); P, U, T, I, seen = [], [], [], [], {}
    for t in me.loop_triangles:
        for l, v in zip(t.loops, t.vertices):
            u = uvs[l].vector; k = (v, round(u.x * 4096), round(u.y * 4096), int(part[t.polygon_index])); i = seen.get(k)
            if i is None: i = seen[k] = len(P); c = me.vertices[v].co; P.append((c.x + WALL_X, c.z, -c.y)); U.append((u.x, u.y)); T.append(k[3])
            I.append(i)
    assert len(P) < 65000; print('end wall', len(I) // 3, 'triangles', len(P), 'points', len(b) // 1024, 'KB picture'); bpy.data.objects.remove(o)
    return dict(img=B64(b), p=B64(np.round(np.array(P) / .0005).clip(-32767, 32767).astype('<i2').tobytes()), q=.0005, uv=B64(np.round(np.clip(np.array(U), 0, 1) * 65535).astype('<u2').tobytes()), part=B64(np.array(T).astype('u1').tobytes()), i=B64(np.array(I).astype('<u2').tobytes()), x=WALL_X, gain=2 ** -KIT['expo'], crack=.8 if (KIT['shards'] or {}).get('kind') in ('stone', None) else 0, shards=KIT['shards'] or dict(kind='stone', cols=['#8a8690'], n=24))

# ---------------------------------------------------------------- render
def soft_clip(a, k=.62): return np.where(a > k, k + (1 - k) * (1 - np.exp(-(np.maximum(a, k) - k) / (1 - k))), a)
def _shot(f, w, h, spp, alpha, expo):
    """One render as linear floats: picture (RGBA) and the light mask (what shines by itself and faces the camera)."""
    import OpenEXR
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.render.resolution_x, sc.render.resolution_y = int(w), int(h); sc.render.film_transparent = alpha; sc.cycles.samples = spp; sc.cycles.use_denoising = True; vl = bpy.context.view_layer; vl.use_pass_emit = True; im = sc.render.image_settings; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; im.color_depth = '16'; sc.render.filepath = f + '.exr'; bpy.ops.render.render(write_still=True)
    x = OpenEXR.File(f + '.exr', separate_channels=True); g = lambda n, c: next((q.channels[k].pixels for q in x.parts for k in q.channels if k.endswith(f'{n}.{c}')), None); a = np.dstack([np.nan_to_num(g('Combined', c)).astype('f4') for c in 'RGBA']); k = np.maximum(a[..., 3:], 1e-4) if alpha else 1; a[..., :3] = a[..., :3] / k * 2 ** expo; e = g('Emission', 'R'); e = np.zeros(a.shape[:2], 'f4') if e is None else np.maximum.reduce([np.nan_to_num(g('Emission', c)) for c in 'RGB']); os.remove(f + '.exr'); a[..., 3] = np.clip(a[..., 3], 0, 1); return np.maximum(a, 0), e
def _opts(n, v):
    o = dict(v) if isinstance(v, dict) else dict(y=v); y = o['y']; o.setdefault('hx', HX if n == 'ground' else min(HX, (8.9 + .70 * y) / (y + DIST) + .02)); w, q, soft = (1600, 70, 2.) if y > 50 else (2000, 70, 1.2) if y > 20 else (2400, 72, .5) if y > 9 else (2800, 80, 0.)
    o.setdefault('w', w); o.setdefault('q', q); o.setdefault('soft', soft); return o
def render_layers(key, out, order, spp=40, expo=-1., width=None, q=None, gq=80, post=None, floor_lum=88., only=None, ground_w=1980):
    """order: {layer: metres behind the fight, or dict(y=, w= picture width, q= quality, soft= blur in px at 1600 wide, hi= top, hot= glow of its lamps (1.1), sway=(metres, speed, z0, z1), move=dict(...))}, back to front.
    Only the used part of each cut-out is stored, with a mask of what really shines. only: redo these parts ('crowd', 'wall', 'floor' count too) and keep the rest of the last run. width: a smaller number for drafts."""
    from PIL import Image; from scipy.ndimage import gaussian_filter
    flush(); KIT['expo'] = expo; sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.cycles.sample_clamp_indirect = 4; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03; sc.render.use_persistent_data = False
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); sc.camera = cam; cam.location = (0, -DIST, EYE); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_end = 500; cam.data.clip_start = .1; sf = f'{out}/stage_{key}.json'; old = json.load(open(sf)) if only and os.path.exists(sf) else {}; prev = {l['name']: l for l in old.get('layers', [])}; todo = lambda n: not only or n in only; k_ = (width or 2400) / 2400; KIT['fine'] = k_ >= .9
    for o in KIT['wall']: o.hide_render = True
    meta = []; total = 0; first_n = next(iter(order)); names = [n for n in order if n in ('ground', first_n) or n in LAY]
    for n in names:
        o_ = _opts(n, order[n]); gr = n == 'ground'; first = n == first_n
        if not todo(n) and n in prev: meta.append(prev[n]); continue
        hx = o_['hx']; lo, hi = (Y0, .0) if gr else (Y0, o_.get('hi', Y1)); w = int((ground_w if gr else o_['w']) * k_); h = int(w * (hi - lo) / (2 * hx)); cam.data.lens = 18 / hx; cam.data.shift_y = (lo + hi) / 2 / (2 * hx)
        for l, obs in LAY.items():
            for o in obs: o.is_holdout = l == 'ground' and not gr; o.visible_camera = l == n or (l == 'ground' and not first); o.visible_glossy = not gr or l == n
        sc.world.cycles_visibility.glossy = not gr
        for o in bpy.data.objects:
            if o.type == 'LIGHT': o.visible_glossy = not gr and not (o.data.type == 'AREA' and o.data.size >= 2)                # big studio lamps must not show as white sheets in window glass
        a, e = _shot(f'{out}/{key}_{n}', w, h, spp, not first, expo); cut = not first and not gr; y = o_['y']; rec = dict(name=n, kit=1, y=y, hx=hx, lo=lo, hi=hi, mime='image/webp', cut=cut, gain=2 ** -expo)
        if gr:                                                          # expose the floor so fighters and shadows always read on it
            s8 = SRGB(np.clip(a[..., :3], 0, 1)) * 255; kk = np.clip(floor_lum / max(8., np.percentile(s8.max(2), 55)), .5, 3.2); c = SRGB(soft_clip(LIN(np.clip(s8 * kk, 0, None) / 255) if kk <= 1 else LIN(s8 * kk / 255), .7)) * 255; alpha = None; print('floor exposure x', round(float(kk), 2))
        else:
            c = soft_clip(a[..., :3]); m = np.clip((e * 2 ** expo - .7) / 3.2, 0, 1) ** .75; sg = o_['soft'] * w / 1600; alpha = a[..., 3]
            if sg > .2 and cut: A = gaussian_filter(alpha, sg); c = np.dstack([gaussian_filter(c[..., i] * alpha, sg) for i in range(3)]) / np.maximum(A, 1e-4)[..., None]; alpha = A
            elif sg > .2 and not cut: c = np.dstack([gaussian_filter(c[..., i], sg) for i in range(3)])
            c = SRGB(np.clip(c, 0, 1)) * 255
        if post and n in post: c = post[n](c)
        box = [0, 0, w, h]
        if cut:
            ys, xs = np.where(alpha > .01); pad = 16
            if not len(ys): print('!! empty layer', n); continue
            box = [max(0, xs.min() - pad), max(0, ys.min() - pad), min(w, xs.max() + pad), min(h, ys.max() + pad)]; x0, y0, x1, y1 = [int(v) for v in box]; box = [x0, y0, x1, y1]; c = dilate(np.dstack([c[y0:y1, x0:x1], alpha[y0:y1, x0:x1] * 255]).astype('f4'), 20); rec['crop'] = [x0 / w, 1 - y1 / h, x1 / w, 1 - y0 / h]
        b = webp(c, int((gq if gr else (q or o_['q'])))); total += len(b); rec['img'] = B64(b); x0, y0, x1, y1 = box
        if not gr and m[y0:y1, x0:x1].max() > .08: mm = Image.fromarray((m[y0:y1, x0:x1] * (alpha[y0:y1, x0:x1] if cut else 1) * 255).astype('uint8')); s = min(1, 1100 / mm.width); mm = mm.resize((max(8, round(mm.width * s)), max(8, round(mm.height * s))), Image.BOX); eb = webp(np.repeat(np.asarray(mm)[..., None], 3, 2), 55); rec['emi'] = B64(eb); total += len(eb); print('  mask', n, len(eb) // 1024, 'KB')
        mid, half = (lo + hi) / 2, (hi - lo) / 2; rec['proj'] = [1 / hx, 0, 0, 0, 0, 1 / half, 0, 0, 0, mid / half, 0, -1, 0, -EYE / half - mid * DIST / half, 0, DIST]      # clip = P * (x, y, z, 1) in game axes: z_game = -Y, depth = DIST - z
        if sg_ := o_['soft'] and not gr: rec['soft'] = round(o_['soft'] * 1920 / 1600, 2)
        for f in ('hot', 'sway'): 
            if f in o_: rec[f] = o_[f]
        to = lambda X, Yy, Z: (X * (y + DIST) / (Yy + DIST), EYE + (Z - EYE) * (y + DIST) / (Yy + DIST))                          # a real place as seen on this card
        L = [(*[round(v, 3) for v in to(X, Yy, Z)], round(W_ / 2 * (y + DIST) / (Yy + DIST), 3), round(H_ / 2 * (y + DIST) / (Yy + DIST), 3), md, rt, round(ph, 3), am) for X, Yy, Z, W_, H_, md, rt, ph, am in KIT['live'].get(n, [])]
        if len(L) > 6: print('!! more than 6 living lights on', n)
        if L: rec['live'] = L[:6]
        if 'move' in o_: mv = dict(o_['move']); mv.update(piv=list(to(*mv['piv']))) if 'piv' in mv else None; rec['move'] = mv
        from PIL import Image as I_; I_.fromarray(np.clip(c, 0, 255).astype('uint8')).save(f'{out}/{key}_{n}.png'); meta.append(rec); print('layer', n, f'{x1 - x0}x{y1 - y0}', len(b) // 1024, 'KB'); sys.stdout.flush()
    res = dict(v=2, layers=meta); F = _pack_floor()
    if F: res['floor'] = F
    if KIT['crowd']: res['crowd'] = _sheet(out) if todo('crowd') or 'crowd' not in old else old['crowd']
    if KIT['wall']:
        for o in KIT['wall']: o.hide_render = False
        res['wall'] = _walls(key, 640 if KIT['fine'] else 384, max(16, spp)) if todo('wall') or 'wall' not in old else old['wall']
    if KIT['air']: res['air'] = KIT['air']
    t = json.dumps(res, separators=(',', ':')); open(sf, 'w').write(t); sz = lambda v: len(json.dumps(v)) // 1024; print('file', len(t) // 1024, 'KB:', ' '.join(f'{k} {sz(v)}' for k, v in res.items()))
def delete_low(o, z):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < z], context='FACES'); bm.to_mesh(o.data); bm.free()
def dilate(a, it=48):
    """Bleeds colour outward from a cut-out so parallax never uncovers black."""
    c, k = a[..., :3].copy(), (a[..., 3] > 235).astype(float); c *= k[..., None]
    for i in range(it):
        s, w = np.zeros_like(c), np.zeros_like(k); st = 1 if i < 16 else 3
        for dy, dx in ((0, st), (0, -st), (st, 0), (-st, 0)): s += np.roll(c * k[..., None], (dy, dx), (0, 1)); w += np.roll(k, (dy, dx), (0, 1))
        m = (k == 0) & (w > 0); c[m] = s[m] / w[m][:, None]; k[m] = 1
    if (k == 0).any() and k.any(): c[k == 0] = c[k == 1].mean(0)
    return np.dstack([c, a[..., 3]])
