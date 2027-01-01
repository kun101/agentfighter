"""Stage kit. Builds a set in Blender and path-traces it layer by layer from the fight camera. In the game every layer stands at its
real distance, so the background keeps film lighting yet shifts with true parallax. X = along the fight, Y = away from the camera, Z = up; fighters stand at Y = 0."""
import bpy, bmesh, math, random, os, sys, json, base64, io, subprocess
import numpy as np
from mathutils import Vector as V, Matrix, noise
sys.path.insert(0, os.path.dirname(__file__))
from core import reset, link, active, from_data, co, set_co, mod, solidify, bevel, decimate, join, smoothstep, tube, sphere, cyl, torus, hexc, spline, sheet, ring_sheet, face_out, weld, remesh, displace, fbm, smooth_mod
PH = '/home/user/work3d/ph'; LAY = {}; MATS = {}; CACHE = {}; R = random.Random(7)
EYE, DIST, HX, Y0, Y1 = 1.42, 9.2, 1.05, -.25, .62
def start(seed=7): reset(); LAY.clear(); MATS.clear(); CACHE.clear(); R.seed(seed)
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
    for f in ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'):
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
def render_layers(key, out, order, spp=40, expo=-1., width=2400, q=78, gq=82, post=None, floor_lum=88.):
    """order: {layer name: metres behind the fight}, back to front; 'ground' gets its own low, wide strip without reflections (the game adds live ones)."""
    flush(); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.cycles.sample_clamp_indirect = 4; sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = .03
    sc.view_settings.view_transform = 'Standard'; sc.view_settings.exposure = expo; sc.render.use_persistent_data = True
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); sc.camera = cam; cam.location = (0, -DIST, EYE); cam.rotation_euler = (math.pi / 2, 0, 0); cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.lens = 18 / HX; cam.data.clip_end = 500; cam.data.clip_start = .1
    meta = []; from PIL import Image; im_ = sc.render.image_settings
    for n in order:
        if n != 'ground' and n != next(iter(order)) and n not in LAY: continue
        gr = n == 'ground'; lo, hi = (Y0, .0) if gr else (Y0, Y1); w = int(width * (1.1 if gr else 1)); h = int(w * (hi - lo) / (2 * HX)); sc.render.resolution_x = w; sc.render.resolution_y = h; cam.data.shift_y = (lo + hi) / 2 / (2 * HX); first = n == next(iter(order)); sc.render.film_transparent = not first
        for l, obs in LAY.items():
            for o in obs:
                o.is_holdout = l == 'ground' and not gr; o.visible_camera = l == n or (l == 'ground' and not first); o.visible_glossy = not gr or l == n
        sc.world.cycles_visibility.glossy = not gr
        for o in bpy.data.objects:
            if o.type == 'LIGHT': o.visible_glossy = not gr
        sc.cycles.samples = spp; sc.cycles.use_denoising = True; im_.file_format = 'PNG'; im_.color_mode = 'RGBA'; f = f'{out}/{key}_{n}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); im = Image.open(f).convert('RGBA'); a = np.asarray(im).astype(float)
        if not first: a = dilate(a)
        if gr:                                                          # expose the floor so fighters and shadows always read on it
            k = np.clip(floor_lum / max(8., np.percentile(a[:, :, :3].max(2), 55)), .7, 3.2); a[..., :3] = 255 * (1 - np.exp(-a[..., :3] * k / 255 * 1.25)) / (1 - math.exp(-1.25 * max(1, k))) if k > 1 else a[..., :3] * k
        if post and n in post: a[..., :3] = post[n](a[..., :3])
        cut = not first and not gr; img = Image.fromarray(np.clip(a if cut else a[..., :3], 0, 255).astype('uint8')); b = io.BytesIO(); img.save(b, 'WEBP', quality=gq if gr else q, method=6, alpha_quality=60, exact=True); mid, half = (lo + hi) / 2, (hi - lo) / 2
        # clip = P * (x, y, z, 1) in game axes: z_game = -Y, depth = DIST - z
        P = [1 / HX, 0, 0, 0, 0, 1 / half, 0, 0, 0, mid / half, 0, -1, 0, -EYE / half - mid * DIST / half, 0, DIST]; rec = dict(name=n, y=order[n], hx=HX, lo=lo, hi=hi, mime='image/webp', cut=cut, gain=2 ** -expo, proj=P, img=base64.b64encode(b.getvalue()).decode()); meta.append(rec); print('layer', n, len(b.getvalue()) // 1024, 'KB')
    open(f'{out}/stage_{key}.json', 'w').write(json.dumps(dict(layers=meta)))
def dilate(a, it=48):
    """Bleeds colour outward from a cut-out so parallax never uncovers black."""
    c, k = a[..., :3].copy(), (a[..., 3] > 235).astype(float); c *= k[..., None]
    for i in range(it):
        s, w = np.zeros_like(c), np.zeros_like(k); st = 1 if i < 16 else 3
        for dy, dx in ((0, st), (0, -st), (st, 0), (-st, 0)): s += np.roll(c * k[..., None], (dy, dx), (0, 1)); w += np.roll(k, (dy, dx), (0, 1))
        m = (k == 0) & (w > 0); c[m] = s[m] / w[m][:, None]; k[m] = 1
    if (k == 0).any() and k.any(): c[k == 0] = c[k == 1].mean(0)
    return np.dstack([c, a[..., 3]])
