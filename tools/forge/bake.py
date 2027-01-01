"""Turns a finished sculpt into a game model with real surface detail: UVs, then a shared atlas baked from the full-detail parts.
out/<who>_c (base colour), _n (tangent normal), _o (R occlusion, G roughness, B metal). Detail on the high side comes from SURFACES: scanned CC0 cloth
and leather projected on all three axes, plus procedural pores, scratches and stains, all in the character's own rest coordinates."""
import bpy, os, math, time, glob, json
import numpy as np
SIZE = int(os.environ.get('ATLAS', 2048)); ON = os.environ.get('BAKE', '1') != '0'; AOS = int(os.environ.get('AOS', 24))
TEXDIR = os.environ.get('FORGE_TEX', '/home/user/work3d/tex')
RAW = ('glow', 'flame', 'void', 'crystal', 'holo', 'fur', 'plush')             # surfaces the game draws with its own shaders: they keep vertex colour
# surface -> scan (folder in TEXDIR, or None), tiles per metre, bump strength, how much the scan's own light and dark shows, roughness swing, noise: [scale, bump, tint, rough]
SURFACES = {
    'skin':    dict(scan=None, rough=0, noise=[(420, .10, .05, .10), (60, .05, .10, .08), (7, 0, .10, .05)]),
    'flesh':   dict(scan=None, rough=0, noise=[(520, .08, .04, .08), (60, .03, .08, .06), (7, 0, .08, .05)]),
    'hair':    dict(scan=None, rough=0, noise=[(300, .2, .25, .1)]),
    'default': dict(scan=None, rough=0, noise=[(200, .08, .06, .08), (9, 0, .08, .10)]),
}
def surf(m): return m.name.split('_')[-1].split('.')[0]
def raw(o): return surf(o.data.materials[0]) in RAW or o.data.materials[0].name.split('_')[0] in ('petal', 'halo', 'star')
def _hex3(c): return (*c[:3], 1)

def hi_material(src):
    """The full-detail look of one surface. Returns (material, sockets) with colour, rough-metal and bumped normal ready for each bake pass."""
    nm = 'HI_' + src.name; m = bpy.data.materials.get(nm)
    if m: return m
    b0 = next(n for n in src.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); base = tuple(b0.inputs['Base Color'].default_value); rough = b0.inputs['Roughness'].default_value; metal = b0.inputs['Metallic'].default_value
    S = dict(SURFACES['default']); S.update(SURFACES.get(surf(src), {})); S.update(SURFACES.get(src.name, {}))
    m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; N, L = t.nodes, t.links; N.clear()
    def math_(op, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): n.inputs[i].default_value = v
            else: L.new(v, n.inputs[i])
        return n.outputs[0]
    at = N.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; pos = N.new('ShaderNodeAttribute'); pos.attribute_name = 'rest'; P = pos.outputs['Vector']
    tint = 1.; rg = rough; hgt = None
    def add(h, k): nonlocal hgt; v = math_('MULTIPLY', h, k); hgt = v if hgt is None else math_('ADD', hgt, v)
    if S.get('scan') and os.path.isdir(f"{TEXDIR}/{S['scan']}"):
        mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (S.get('k', 6),) * 3; L.new(P, mp.inputs['Vector'])
        def im(key):
            f = [q for q in glob.glob(f"{TEXDIR}/{S['scan']}/*") if key in os.path.basename(q)]
            if not f: return None
            n = N.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f[0], check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; n.projection = 'BOX'; n.projection_blend = .25; L.new(mp.outputs[0], n.inputs[0]); w = N.new('ShaderNodeRGBToBW'); L.new(n.outputs[0], w.inputs[0]); return w.outputs[0]
        d, h, r = im('_Color'), im('_Displacement'), im('_Roughness')
        if h: add(math_('SUBTRACT', h, .5), S.get('bump', 1) * .0016)
        if d: q = float(np.mean(bpy.data.images.load([x for x in glob.glob(f"{TEXDIR}/{S['scan']}/*") if '_Color' in x][0], check_existing=True).pixels[:40000:4])); tint = math_('ADD', 1, math_('MULTIPLY', math_('SUBTRACT', math_('DIVIDE', d, max(q, .05)), 1), S.get('tint', .5)))
        if r: rg = math_('ADD', rg, math_('MULTIPLY', math_('SUBTRACT', r, .6), S.get('rough', .4)))
    for sc, bp, tn, ro in S.get('noise', []):
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 4; L.new(P, n.inputs['Vector']); v = math_('SUBTRACT', n.outputs[0], .5)
        if bp: add(v, bp * .12 / sc * 2)
        if tn: tint = math_('MULTIPLY', tint, math_('ADD', 1, math_('MULTIPLY', v, tn * 2.5)))
        if ro: rg = math_('ADD', rg, math_('MULTIPLY', v, ro * 2.5))
    def scale(col, k): n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; L.new(col, n.inputs[0]); (L.new(k, n.inputs['Scale']) if not isinstance(k, (int, float)) else setattr(n.inputs['Scale'], 'default_value', k)); return n.outputs[0]
    mul = N.new('ShaderNodeVectorMath'); mul.operation = 'MULTIPLY'; L.new(at.outputs[0], mul.inputs[0]); mul.inputs[1].default_value = base[:3]; col = scale(mul.outputs[0], tint)
    cm = N.new('ShaderNodeCombineXYZ'); cm.inputs[0].default_value = 0; (L.new(math_('MINIMUM', math_('MAXIMUM', rg, .04), 1), cm.inputs[1]) if not isinstance(rg, float) else setattr(cm.inputs[1], 'default_value', rg)); cm.inputs[2].default_value = metal
    e1, e2 = N.new('ShaderNodeEmission'), N.new('ShaderNodeEmission'); e1.name, e2.name = 'E_C', 'E_O'; L.new(col, e1.inputs[0]); L.new(cm.outputs[0], e2.inputs[0])
    bs = N.new('ShaderNodeBsdfDiffuse'); bs.name = 'E_N'
    if hgt is not None: bp_ = N.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value = 1; bp_.inputs['Distance'].default_value = 1; L.new(hgt, bp_.inputs['Height']); L.new(bp_.outputs[0], bs.inputs['Normal'])
    N.new('ShaderNodeOutputMaterial'); return m
def mode(k):
    for m in bpy.data.materials:
        if m.name.startswith('HI_'): n = m.node_tree; n.links.new(n.nodes[k].outputs[0], next(x for x in n.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])

POST = None   # optional post(C, N, O, pos, part, px, names) -> (C, O, H): numpy painting at full atlas sharpness. C linear colour, O rough/metal in [..., 1:3], pos rest position, part index into the baked parts (-1 outside), px metres per texel, H height in metres or None
def unwrap(objs):
    keep = [o for o in objs if o.get('uvkeep') and o.data.uv_layers]; kept = {}
    for o in keep: u = np.empty(len(o.data.loops) * 2); o.data.uv_layers.active.data.foreach_get('uv', u); kept[o] = u
    for q in bpy.context.view_layer.objects: q.select_set(False)
    for o in objs:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='UV'); o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(70), island_margin=.002, area_weight=.6, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    for o, u in kept.items(): o.data.uv_layers[0].data.foreach_set('uv', u)   # o['uvkeep']: hand-made UVs survive, only moved and scaled
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    for o in objs:                                                             # o['texel']: more atlas for what the eye goes to (faces), less for what it skips
        k = math.sqrt(o.get('texel', 1.)); u = np.empty(len(o.data.loops) * 2); o.data.uv_layers[0].data.foreach_get('uv', u); o.data.uv_layers[0].data.foreach_set('uv', u * k)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0022); bpy.ops.object.mode_set(mode='OBJECT')

def atlas(parts, out):
    """parts: low parts, each with o['hi'] = name of its full-detail twin. Leaves a UV layer on them and writes the maps next to `out`."""
    from PIL import Image
    t0 = time.time(); P = [o for o in parts if not raw(o)]; sc = bpy.context.scene; unwrap(P); tu = time.time() - t0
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
        for q, k in ((l, 1), (h2, 1)):
            c = np.empty(len(q.data.vertices) * 3); q.data.vertices.foreach_get('co', c); c = c.reshape(-1, 3)
            if k: a = q.data.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', c.ravel())
            q.data.vertices.foreach_set('co', (c + off).ravel()); q.data.update()
        hm = hi_material(o.data.materials[0]); h2.data.materials.clear(); h2.data.materials.append(hm); lows[g].append(l); highs[g].append(h2); flat.append(f)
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
    def run(kind, sh, smp, cast=True):
        """One map. cast: from the full-detail twins onto the game mesh; otherwise straight from the game mesh itself."""
        im = img('bk' + kind + str(sh)); first = True
        if sh: mode(sh)
        for lo, hi, (ex, far) in (pairs if cast or kind == 'EMIT' else [(fl, None, (0, 0))]):
            target(lo, im, None if cast or kind != 'EMIT' else sh)
            for q in bpy.context.view_layer.objects: q.select_set(False)
            if cast: hi.hide_render = False; hi.select_set(True)
            lo.hide_render = False; lo.select_set(True); bpy.context.view_layer.objects.active = lo; sc.cycles.samples = smp
            bpy.ops.object.bake(type=kind, use_clear=first, margin=6, **(dict(use_selected_to_active=True, cage_extrusion=ex, max_ray_distance=far) if cast else {})); first = False; lo.hide_render = True
            if hi: hi.hide_render = True
        a = np.empty(SIZE * SIZE * 4, dtype=np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(SIZE, SIZE, 4)[::-1, :, :3].copy()
    C = run('EMIT', 'E_C', 1); O = run('EMIT', 'E_O', 1); N_ = run('NORMAL', 'E_N', 4)
    if POST:                                                                   # where on the body each texel sits, for painting
        W = run('EMIT', None, 1, False); idx = np.round(W / 4).astype(int); part = np.where(W[:, :, 2] > -1, idx[:, :, 0] + 12 * idx[:, :, 1], -1); pos = W - np.stack([4. * idx[:, :, 0], 4. * idx[:, :, 1], 0 * W[:, :, 2]], 2); ins = np.abs(W).sum(2) > 1e-6; part[~ins | (np.abs(pos[:, :, :2]).max(2) > 1.4) | (part >= len(P))] = -1
        du, dv = np.linalg.norm(np.roll(pos, -1, 1) - pos, axis=2), np.linalg.norm(np.roll(pos, -1, 0) - pos, axis=2); px = np.clip(np.minimum(du, dv), 1e-5, .01); px = np.where(part >= 0, px, 1)
        C, O, H = POST(C, N_, O, pos, part, px, [p.name.split('.')[0] for p in P])
        if H is not None:
            gx, gy = (np.roll(H, -1, 1) - np.roll(H, 1, 1)) / (2 * px), (np.roll(H, 1, 0) - np.roll(H, -1, 0)) / (2 * px); n = N_ * 2 - 1; n[:, :, 0] -= gx; n[:, :, 1] -= gy; N_ = np.where((part >= 0)[:, :, None], n / np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6) * .5 + .5, N_)
    for o in parts:
        if raw(o) and surf(o.data.materials[0]) not in ('flame', 'glow'): o.hide_render = False
    fl.hide_render = False; A = run('AO', None, AOS, False)[:, :, 0]
    from PIL import ImageFilter
    A = np.asarray(Image.fromarray((np.clip(A, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3)).filter(ImageFilter.GaussianBlur(1.2)), dtype=np.float32) / 255
    srgb = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 0) ** (1 / 2.4) - .055)
    stem = out.replace('.glb', ''); q8 = lambda x: (np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)
    Image.fromarray(q8(srgb(np.clip(C, 0, 1)))).save(stem + '_c.png'); Image.fromarray(q8(N_)).save(stem + '_n.png'); Image.fromarray(q8(np.stack([A, O[:, :, 1], O[:, :, 2]], 2))).save(stem + '_o.png')
    for o in made: bpy.data.objects.remove(o)
    for o, h in hid.items(): o.hide_render = h
    for o in P:                                                                # the maps carry the colour now
        b = next(n for n in o.data.materials[0].node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); [o.data.materials[0].node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value = (1, 1, 1, 1); o.data.materials[0]['mapped'] = 1
    print('baked', SIZE, 'in', round(time.time() - t0), 's'); return P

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
