"""Character forge: turns a CC0 anatomical sculpt into a rigged, clothed, game-ready fighter.
Blender conventions: Z up, the figure faces -Y, its left side is +X. Units are metres."""
import bpy, bake, bmesh, glob, math, os, sys, heapq, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

WORK = os.environ.get('FORGE_WORK', '/home/user/work3d')
V = Vector
D2R = math.pi / 180

# ---------------------------------------------------------------- scene helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7); np.random.seed(7)

def link(o):
    bpy.context.scene.collection.objects.link(o); return o

def active(o):
    for q in bpy.context.view_layer.objects: q.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o; return o

def from_data(name, verts, faces, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces]); me.update()
    if smooth: me.shade_smooth()
    return link(bpy.data.objects.new(name, me))

def co(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def set_co(o, a):
    o.data.vertices.foreach_set('co', np.asarray(a, dtype=float).ravel()); o.data.update()
def normals(o):
    a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('normal', a); return a.reshape(-1, 3)

def apply_mods(o):
    active(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    return o

def mod(o, kind, apply=True, **kw):
    m = o.modifiers.new(kind.lower(), kind)
    for k, v in kw.items(): setattr(m, k, v)
    if apply: active(o); bpy.ops.object.modifier_apply(modifier=m.name)
    return o if apply else m

def subsurf(o, n=1): return mod(o, 'SUBSURF', levels=n, render_levels=n)
def solidify(o, t, offset=-1): return mod(o, 'SOLIDIFY', thickness=t, offset=offset)
def bevel(o, w, seg=2, angle=35): return mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', angle_limit=angle * D2R)
def smooth_mod(o, f=.5, n=5): return mod(o, 'SMOOTH', factor=f, iterations=n)
def decimate(o, ratio): return mod(o, 'DECIMATE', ratio=ratio)
def remesh(o, size): return mod(o, 'REMESH', mode='VOXEL', voxel_size=size, use_smooth_shade=True)

def join(name, obs):
    obs = [o for o in obs if o]
    active(obs[0])
    for o in obs: o.select_set(True)
    bpy.ops.object.join(); obs[0].name = name; return obs[0]

def dup(o, name=None):
    q = o.copy(); q.data = o.data.copy(); link(q); q.name = name or o.name; return q

def delete_faces(o, keep):
    """keep(center, normal, face) -> bool"""
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not keep(f.calc_center_median(), f.normal, f)], context='FACES')
    bm.to_mesh(o.data); bm.free(); o.data.update(); return o

def smoothstep(a, b, x):
    t = np.clip((np.asarray(x, dtype=float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

# ---------------------------------------------------------------- body & joints
def load_body(kind='male', level=0):
    f = glob.glob(WORK + '/hbm/**/*.blend', recursive=True)[0]
    n = f'GEO-body_{kind}_realistic'
    with bpy.data.libraries.load(f) as (src, dst): dst.objects = [n]
    o = link(dst.objects[0]); o.location = (0, 0, 0); o.animation_data_clear(); o.name = 'body'
    for m in list(o.modifiers):
        if m.type == 'MULTIRES': m.levels = level; m.render_levels = level
    apply_mods(o); o.data.materials.clear(); o.data.shade_smooth()
    for a in [a for a in o.data.attributes if a.name.startswith('.sculpt')]: o.data.attributes.remove(a)
    return o

J_MALE = dict(hips=(0, -.01, .95), spine=(0, .0, 1.06), chest=(0, .01, 1.2), neck=(0, .035, 1.42), head=(0, .0, 1.5), top=(0, -.02, 1.69),
    clav=(.03, .01, 1.385), shoulder=(.185, .012, 1.335), elbow=(.298, .012, 1.085), wrist=(.372, -.052, .852), hand=(.4, -.1, .77),
    hip=(.095, -.01, .885), knee=(.138, -.002, .47), ankle=(.17, .052, .085), ball=(.2, -.06, .025), toe=(.215, -.125, .02))
J_FEMALE = dict(hips=(0, -.02, .93), spine=(0, -.03, 1.03), chest=(0, -.015, 1.17), neck=(0, .015, 1.375), head=(0, -.02, 1.455), top=(0, -.03, 1.645),
    clav=(.03, 0, 1.345), shoulder=(.16, .018, 1.3), elbow=(.262, .022, 1.055), wrist=(.335, -.04, .835), hand=(.37, -.085, .76),
    hip=(.085, -.01, .875), knee=(.112, -.01, .47), ankle=(.124, .04, .08), ball=(.145, -.07, .025), toe=(.155, -.135, .02))

def finger_joints(body, J):
    """Finds each finger on the left hand by walking the mesh from the fingertips."""
    p = co(body); wrist = np.array(J['wrist']); hand = np.array(J['hand'])
    axis = (hand - wrist) / np.linalg.norm(hand - wrist)
    idx = np.where(((p - wrist) @ axis > -.01) & (p[:, 0] > .28) & (p[:, 2] < wrist[2] + .03) & (p[:, 2] > .6))[0]
    inv = {int(i): k for k, i in enumerate(idx)}; q = p[idx]; adj = [[] for _ in idx]
    for e in body.data.edges:
        a, b = e.vertices
        if a in inv and b in inv:
            a, b = inv[a], inv[b]; d = float(np.linalg.norm(q[a] - q[b])); adj[a].append((b, d)); adj[b].append((a, d))
    def dijk(src):
        D = np.full(len(q), 1e9); h = [(0., s) for s in src]
        for s in src: D[s] = 0
        while h:
            d, a = heapq.heappop(h)
            if d > D[a]: continue
            for b, w in adj[a]:
                if d + w < D[b]: D[b] = d + w; heapq.heappush(h, (d + w, b))
        return D
    near = list(np.where((q - wrist) @ axis < .012)[0]); D = dijk(near); D[D > 1e8] = -1; tips = []; D0 = D.copy()
    for _ in range(5):
        t = int(np.argmax(D0)); tips.append(t); dt = dijk([t]); D0[dt < .085] = -1
    out = []
    for t in tips:
        dt = dijk([t]); cs = []
        L = .078 if D[t] > .14 else .068
        for d in (0.004, .026, .048, L):
            m = abs(dt - d) < .007; cs.append(q[m].mean(0))
        out.append(cs)
    # the thumb sits furthest forward (-Y); then index -> pinky
    out.sort(key=lambda c: c[0][1]); return out

def build_rig(J, name='rig', fingers=None, chains=(), scale=1):
    arm = bpy.data.armatures.new(name); o = link(bpy.data.objects.new(name, arm)); active(o); bpy.ops.object.mode_set(mode='EDIT')
    eb = arm.edit_bones
    def b(n, h, t, par=None, conn=False):
        e = eb.new(n); e.head = V(h); e.tail = V(t); e.parent = eb[par] if par else None; e.use_connect = conn; return e
    j = {k: V(v) for k, v in J.items()}
    b('hips', j['hips'], j['spine']); b('spine', j['spine'], j['chest'], 'hips'); b('chest', j['chest'], j['neck'], 'spine'); b('neck', j['neck'], j['head'], 'chest'); b('head', j['head'], j['top'], 'neck')
    for s, k in (('L', 1), ('R', -1)):
        m = lambda v: V((v[0] * k, v[1], v[2]))
        b('clav.' + s, m(j['clav']), m(j['shoulder']), 'chest'); b('uarm.' + s, m(j['shoulder']), m(j['elbow']), 'clav.' + s); b('farm.' + s, m(j['elbow']), m(j['wrist']), 'uarm.' + s); b('hand.' + s, m(j['wrist']), m(j['hand']), 'farm.' + s)
        b('thigh.' + s, m(j['hip']), m(j['knee']), 'hips'); b('shin.' + s, m(j['knee']), m(j['ankle']), 'thigh.' + s); b('foot.' + s, m(j['ankle']), m(j['ball']), 'shin.' + s); b('toe.' + s, m(j['ball']), m(j['toe']), 'foot.' + s)
        for fi, f in enumerate(fingers or []):
            pts = [m(c) for c in f[::-1]]; par = 'hand.' + s
            for q in range(3): n = f'f{fi}{q}.{s}'; b(n, pts[q], pts[q + 1], par); par = n
    for ch in chains:
        par = ch['parent']
        for i in range(len(ch['pts']) - 1): n = f"{ch['name']}{i}"; b(n, ch['pts'][i], ch['pts'][i + 1], par); par = n
    bpy.ops.object.mode_set(mode='OBJECT'); return o

# ---------------------------------------------------------------- skin weights
def auto_weights(mesh, rig, only=None):
    """Blender's bone-heat weights. `only` limits which bones deform."""
    for b in rig.data.bones: b.use_deform = only is None or only(b.name)
    active(rig); mesh.select_set(True); bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    for m in list(mesh.modifiers):
        if m.type == 'ARMATURE': mesh.modifiers.remove(m)
    mesh.parent = None
    return mesh

def weights_of(o):
    names = [g.name for g in o.vertex_groups]; W = np.zeros((len(o.data.vertices), len(names)))
    for i, v in enumerate(o.data.vertices):
        for g in v.groups: W[i, g.group] = g.weight
    return names, W

def set_weights(o, names, W, top=4, smooth=0):
    o.vertex_groups.clear()
    W = np.asarray(W, dtype=float)
    if smooth:
        n = len(W); e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2)
        deg = np.bincount(e.ravel(), minlength=n)[:, None] + 1
        for _ in range(smooth):
            S = W.copy(); np.add.at(S, e[:, 0], W[e[:, 1]]); np.add.at(S, e[:, 1], W[e[:, 0]]); W = S / deg
    if W.shape[1] > top:
        cut = np.sort(W, axis=1)[:, -top][:, None]; W = np.where(W >= cut, W, 0)
    W = W / np.maximum(W.sum(1, keepdims=True), 1e-9)
    for k, n in enumerate(names):
        ix = np.where(W[:, k] > .004)[0]
        if len(ix):
            g = o.vertex_groups.new(name=n)
            for i in ix: g.add([int(i)], float(W[i, k]), 'REPLACE')
    return o

def copy_weights(src, dst, smooth=3, remap=None):
    """Nearest-surface weight transfer from the body to clothing."""
    names, W = weights_of(src); me = src.data; me.calc_loop_triangles()
    p = co(src); tr = [tuple(t.vertices) for t in me.loop_triangles]; bvh = BVHTree.FromPolygons([tuple(v) for v in p], tr)
    out = np.zeros((len(dst.data.vertices), len(names)))
    for i, c in enumerate(co(dst)):
        h, _, ti, _ = bvh.find_nearest(V(c)); a, b, c2 = tr[ti]; A, B, C = V(p[a]), V(p[b]), V(p[c2])
        from mathutils.geometry import barycentric_transform
        q = barycentric_transform(h, A, B, C, V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))); out[i] = max(q[0], 0) * W[a] + max(q[1], 0) * W[b] + max(q[2], 0) * W[c2]
    if remap: names, out = remap(names, out, co(dst))
    return set_weights(dst, names, out, smooth=smooth)

def no_arms(o, base='chest'):
    """Trunk pieces that touch the arms at rest must not follow them."""
    nm, W = weights_of(o)
    for j, n in enumerate(nm):
        if n.startswith(('clav', 'uarm', 'farm', 'hand', 'fing', 'f0', 'f1', 'f2', 'f3', 'f4')): W[:, j] = 0
    t = W.sum(1); k = nm.index(base) if base in nm else nm.index('hips'); W[t < .02, k] = 1; return set_weights(o, nm, W / W.sum(1, keepdims=True), smooth=1)

def rigid(o, bone):
    o.vertex_groups.clear(); g = o.vertex_groups.new(name=bone); g.add(list(range(len(o.data.vertices))), 1, 'REPLACE'); return o

def chain_weights(o, bones, pts, base=None):
    """Weights each vertex along a bone chain by where it projects on the polyline."""
    P = [V(p) for p in pts]; n = len(bones); W = np.zeros((len(o.data.vertices), n + (1 if base else 0))); names = list(bones) + ([base] if base else [])
    for i, c in enumerate(co(o)):
        c = V(c); best = (1e9, 0, 0)
        for k in range(n):
            a, b = P[k], P[k + 1]; t = max(0, min(1, (c - a).dot(b - a) / max((b - a).length_squared, 1e-9))); d = (c - a.lerp(b, t)).length
            if d < best[0]: best = (d, k, t)
        _, k, t = best
        if t < .5: W[i, k] += .5 + t; j = k - 1; w = .5 - t
        else: W[i, k] += 1.5 - t; j = k + 1; w = t - .5
        if 0 <= j < n: W[i, j] += w
        elif j < 0 and base: W[i, n] += w
        else: W[i, k] += w
    return set_weights(o, names, W, smooth=1)

# ---------------------------------------------------------------- cloth
def shell(body, keep, off, name, sub=1):
    """Lifts a piece of the body surface to start a garment. off(p) -> metres away from the skin."""
    o = dup(body, name); o.vertex_groups.clear(); delete_faces(o, keep)
    p, n = co(o), normals(o); k = np.array([off(V(c)) for c in p])[:, None]; set_co(o, p + n * k)
    smooth_mod(o, .5, 6)
    if sub: subsurf(o, sub)
    return o

def simulate(o, body, frames=45, pin=None, grow=.0, gravity=1., stiff=12, bend=.6, thick=.004, quality=8, pressure=0, damping=5, selfcol=False, pin_stiff=1., mass=.25, colliders=()):
    """Drapes and wrinkles a garment on the body. pin(p)->0..1 holds fabric in place, grow>0 adds slack so folds form."""
    sc = bpy.context.scene
    for b in [body, *colliders]:
        if not b.modifiers.get('col'):
            b.modifiers.new('col', 'COLLISION')
        b.collision.thickness_outer = .004; b.collision.cloth_friction = 12
    if pin:
        g = o.vertex_groups.new(name='pin')
        for i, c in enumerate(co(o)):
            w = float(pin(V(c)))
            if w > 0: g.add([i], min(1, w), 'REPLACE')
    m = o.modifiers.new('cloth', 'CLOTH'); s = m.settings
    s.quality = quality; s.mass = mass; s.tension_stiffness = stiff; s.compression_stiffness = stiff; s.shear_stiffness = stiff * .4; s.bending_stiffness = bend; s.tension_damping = damping; s.compression_damping = damping; s.air_damping = 2
    s.effector_weights.gravity = gravity; s.shrink_min = -grow; s.shrink_max = -grow
    if pressure: s.use_pressure = True; s.uniform_pressure_force = pressure
    if pin: s.vertex_group_mass = 'pin'; s.pin_stiffness = pin_stiff
    m.collision_settings.distance_min = thick; m.collision_settings.collision_quality = 4; m.collision_settings.use_self_collision = selfcol; m.collision_settings.self_distance_min = .003
    m.point_cache.frame_start = 1; m.point_cache.frame_end = frames; sc.frame_start = 1; sc.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); p = np.empty(len(ev.data.vertices) * 3); ev.data.vertices.foreach_get('co', p); p = p.reshape(-1, 3).copy()
    o.modifiers.remove(m); sc.frame_set(1)
    if np.isfinite(p).all(): set_co(o, p)
    else: print('!! cloth exploded', o.name)
    if pin: o.vertex_groups.remove(o.vertex_groups['pin'])
    return o

def push_out(o, body, d=.003, iters=1):
    """Fixes any skin poking through cloth."""
    me = body.data; bvh = BVHTree.FromPolygons([tuple(c) for c in co(body)], [tuple(p.vertices) for p in me.polygons])
    p = co(o)
    for _ in range(iters):
        for i in range(len(p)):
            h, n, _, _ = bvh.find_nearest(V(p[i]))
            if h is not None and (V(p[i]) - h).dot(n) < d: p[i] = h + n * d
    set_co(o, p); return o

def hide_under(body, garments, maxd=.05):
    """Removes skin that is fully covered, so it can neither poke through nor cost anything."""
    trees = []
    for g in garments: trees.append(BVHTree.FromPolygons([tuple(c) for c in co(g)], [tuple(p.vertices) for p in g.data.polygons]))
    def covered(c, n): return any(t.ray_cast(c + n * .0005, n, maxd)[0] is not None for t in trees)
    bm = bmesh.new(); bm.from_mesh(body.data); hid = {f.index for f in bm.faces if covered(f.calc_center_median(), f.normal)}
    # keep a rim of two rings so nothing opens up when limbs bend
    for _ in range(2): hid = {i for i in hid if all(g.index in hid for e in bm.faces[i].edges for g in e.link_faces)} if not bm.faces.ensure_lookup_table() else hid
    bmesh.ops.delete(bm, geom=[bm.faces[i] for i in hid], context='FACES'); bm.to_mesh(body.data); bm.free(); return body

# ---------------------------------------------------------------- hard-surface & soft building blocks
def tube(name, pts, r, seg=12, cap=True, flat=None, twist=0, up=(0, 0, 1)):
    """Sweeps a round or flattened profile along points. r: number or list; flat: (wide, thin) multipliers."""
    P = [V(p) for p in pts]; n = len(P); verts, faces = [], []; R = r if hasattr(r, '__len__') else [r] * n; u = V(up)
    for i, p in enumerate(P):
        t = (P[min(i + 1, n - 1)] - P[max(i - 1, 0)]).normalized(); s = t.cross(u)
        if s.length < 1e-4: s = t.cross(V((1, 0, 0)))
        s.normalize(); w = s.cross(t).normalized(); u = w; a0 = twist * i / max(1, n - 1)
        for k in range(seg):
            a = 2 * math.pi * k / seg + a0; cx, cy = math.cos(a), math.sin(a)
            if flat:
                f = flat[i] if isinstance(flat, list) else flat; cx = math.copysign(abs(cx) ** .6, cx) * f[0]; cy = math.copysign(abs(cy) ** .6, cy) * f[1]
            verts.append(p + (s * cx + w * cy) * R[i])
    for i in range(n - 1):
        for k in range(seg): a, b = i * seg + k, i * seg + (k + 1) % seg; faces.append((a, b, b + seg, a + seg))
    if cap: faces.append(tuple(range(seg))[::-1]); faces.append(tuple(range((n - 1) * seg, n * seg)))
    return from_data(name, verts, faces)

def spline(pts, n):
    """Catmull-Rom through the points, n samples."""
    P = [V(p) for p in pts]; P = [P[0] * 2 - P[1]] + P + [P[-1] * 2 - P[-2]]; out = []; m = len(P) - 3
    for i in range(n):
        x = i / (n - 1) * m; k = min(int(x), m - 1); t = x - k; a, b, c, d = P[k:k + 4]
        out.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out

def sphere(name, r, loc=(0, 0, 0), seg=32, rings=20, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=r, location=(0, 0, 0)); o = bpy.context.object; o.name = name; o.data.shade_smooth()
    set_co(o, co(o) * np.array(scale) + np.array(loc)); return o
def box(name, dims, loc=(0, 0, 0), rot=(0, 0, 0), bev=0, seg=2):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = name; set_co(o, co(o) * np.array(dims))
    if bev: bevel(o, bev, seg); o.data.shade_smooth()
    return place(o, loc, rot)
def torus(name, R, r, loc=(0, 0, 0), rot=(0, 0, 0), seg=48, ring=12):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=seg, minor_segments=ring); o = bpy.context.object; o.name = name; o.data.shade_smooth(); return place(o, loc, rot)
def cyl(name, r, h, loc=(0, 0, 0), rot=(0, 0, 0), seg=24, bev=0, r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r if r2 is None else r2, depth=h); o = bpy.context.object; o.name = name
    if bev: bevel(o, bev, 2)
    o.data.shade_smooth(); return place(o, loc, rot)
def place(o, loc=(0, 0, 0), rot=(0, 0, 0), scale=1):
    M = Matrix.Translation(V(loc)) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4); o.data.transform(M); o.data.update(); return o
def xform(o, fn):
    set_co(o, np.array([tuple(fn(V(c))) for c in co(o)])); return o
def displace(o, fn):
    p, n = co(o), normals(o); k = np.array([fn(V(a), V(b)) for a, b in zip(p, n)])[:, None]; set_co(o, p + n * k); return o
def fbm(p, s, octv=3): return noise.fractal(V(p) * s, 1., 2., octv)
def mirror_x(o, name=None):
    q = dup(o, name or o.name + '.R'); q.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))); q.data.flip_normals()
    for g in q.vertex_groups: g.name = g.name[:-2] + ('.R' if g.name.endswith('.L') else '.L') if g.name[-2:] in ('.L', '.R') else g.name
    return q

# ---------------------------------------------------------------- materials, colour, contact shading
def material(name, color=(1, 1, 1), rough=.7, metal=0., emit=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 1
    m['forge'] = 1; return m

def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)

def paint(o, mat, fn=None, color=(1, 1, 1)):
    """Assigns a material and a linear vertex colour (fn(p, n) -> rgb) that multiplies it."""
    o.data.materials.clear(); o.data.materials.append(mat)
    for a in [a for a in o.data.color_attributes if a.name == 'Col']: o.data.color_attributes.remove(a)
    at = o.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); p, n = co(o), normals(o)
    c = np.ones((len(p), 4)); c[:, :3] = color
    if fn:
        for i in range(len(p)): c[i, :3] = fn(V(p[i]), V(n[i]))
    at.data.foreach_set('color', c.ravel()); return o

def bake_ao(parts, samples=48, dist=.35, strength=1., floor=.18, skip=()):
    """Hemisphere ray-cast ambient occlusion against the whole character, multiplied into vertex colour."""
    if baking(): skip = tuple(skip) + tuple({o.name.split('.')[0] for o in parts if not bake.raw(o)})  # baked parts get their occlusion from the maps
    V_, F_ = [], []
    surf = lambda o: o.data.materials[0].name.split('_')[-1]
    for o in parts:
        if surf(o) == 'flame': continue                                  # fire gives light, it doesn't block it
        b = len(V_); V_ += [tuple(c) for c in co(o)]; F_ += [tuple(i + b for i in p.vertices) for p in o.data.polygons]
    bvh = BVHTree.FromPolygons(V_, F_); dirs = []; ga = math.pi * (3 - 5 ** .5)
    for i in range(samples): z = 1 - (i + .5) / samples; r = math.sqrt(1 - z * z); dirs.append((math.cos(ga * i) * r, math.sin(ga * i) * r, z))
    for o in parts:
        if o.name.split('.')[0] in skip or surf(o) in skip: continue
        p, n = co(o), normals(o); ao = np.ones(len(p))
        for i in range(len(p)):
            N = V(n[i]); 
            if N.length < .5: continue
            q = N.to_track_quat('Z', 'Y'); s = 0.; w = 0.; c = V(p[i]) + N * .0025
            for d in dirs:
                k = d[2]; h = bvh.ray_cast(c, q @ V(d), dist); w += k
                if h[0] is not None: s += k * (1 - h[3] / dist) ** .7
            ao[i] = 1 - s / w
        # soften over neighbours
        e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); deg = np.bincount(e.ravel(), minlength=len(ao)) + 1
        for _ in range(2): t = ao.copy(); np.add.at(t, e[:, 0], ao[e[:, 1]]); np.add.at(t, e[:, 1], ao[e[:, 0]]); ao = t / deg
        ao = floor + (1 - floor) * np.clip(ao, 0, 1) ** (1.15 * strength)
        at = o.data.color_attributes['Col']; a = np.empty(len(ao) * 4); at.data.foreach_get('color', a); a = a.reshape(-1, 4); a[:, :3] *= ao[:, None]; at.data.foreach_set('color', a.ravel())

# ---------------------------------------------------------------- output
def link_color(m):
    """Vertex colour times base colour; the exporter only writes colour when a material reads it."""
    if m.get('mapped'): return
    nt = m.node_tree; b = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED')
    if b.inputs['Base Color'].links: b.inputs['Base Color'].links[0].from_node.inputs[6].default_value = b.inputs['Base Color'].default_value; return # linked by an earlier preview: keep its tint current
    if not b.inputs['Base Color'].links:
        at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1
        mx.inputs[6].default_value = b.inputs['Base Color'].default_value; nt.links.new(at.outputs[0], mx.inputs[7]); nt.links.new(mx.outputs[2], b.inputs['Base Color'])

def outward(o):
    """Turns any closed piece that was built inside out: the game only draws front faces."""
    bm = bmesh.new(); bm.from_mesh(o.data); seen = set(); n = 0
    for f0 in bm.faces:
        if f0 in seen: continue
        st, isl, vol, closed = [f0], [], 0., True; seen.add(f0)
        while st:
            f = st.pop(); isl.append(f); vol += f.calc_center_median().dot(f.normal) * f.calc_area()
            for e in f.edges:
                closed = closed and len(e.link_faces) == 2
                for g in e.link_faces:
                    if g not in seen: seen.add(g); st.append(g)
        if closed and vol < 0: [f.normal_flip() for f in isl]; n += 1
    bm.to_mesh(o.data); bm.free(); return n

def finish(parts, rig, out):
    """Joins parts by material, binds them and writes a GLB."""
    groups = {}; maps = []
    print('turned outward', sum(outward(o) for o in parts))
    if baking(): [outward(bpy.data.objects[o['hi']]) for o in parts if o.get('hi')]; maps = bake.atlas(parts, out); mapped = {o.data.materials[0].name for o in maps}
    else: mapped = set()
    for o in parts:
        if not o.data.color_attributes.get('Col'): raise Exception('unpainted ' + o.name)
        if o.data.materials[0].name not in mapped:
            for uv in list(o.data.uv_layers): o.data.uv_layers.remove(uv)
        groups.setdefault(o.data.materials[0].name, []).append(o)
    meshes = []; tris = 0
    for n, g in groups.items():
        o = join(n, g) if len(g) > 1 else g[0]; o.name = n; o.data.name = n
        mod(o, 'TRIANGULATE'); tris += len(o.data.polygons)
        for a in [a.name for a in o.data.attributes if not a.is_internal and not a.is_required and a.name not in ('Col', 'UV')]:
            if o.data.attributes.get(a): o.data.attributes.remove(o.data.attributes[a])
        if n in mapped: o.data.color_attributes.remove(o.data.color_attributes['Col'])
        else: o.data.color_attributes.active_color = o.data.color_attributes['Col']; o.data.color_attributes.render_color_index = 0
        m = o.modifiers.new('arm', 'ARMATURE'); m.object = rig; o.parent = rig; meshes.append(o)
        if n in mapped: continue
        # colours are stored 0..1: move any headroom above 1 into the material colour
        at = o.data.color_attributes['Col']; a = np.empty(len(o.data.vertices) * 4); at.data.foreach_get('color', a); a = a.reshape(-1, 4); top = np.maximum(a[:, :3].max(0), 1); a[:, :3] /= top; at.data.foreach_set('color', a.ravel())
        nt = o.data.materials[0].node_tree; bc = next(x for x in nt.nodes if x.type == 'BSDF_PRINCIPLED').inputs['Base Color']; bc.default_value = (*(min(1, bc.default_value[i] * top[i]) for i in range(3)), 1)
        link_color(o.data.materials[0])
    for b in rig.data.bones: b.use_deform = True
    active(rig)
    for o in meshes: o.select_set(True)
    bpy.ops.wm.save_as_mainfile(filepath=out.replace('.glb', '.blend'))
    bpy.ops.export_scene.gltf(filepath=out, use_selection=True, export_apply=False, export_animations=False, export_skins=True, export_all_influences=False, export_yup=True, export_tangents=False, export_texcoords=True, export_vertex_color='ACTIVE', export_all_vertex_colors=False, export_def_bones=False, export_rest_position_armature=True, export_morph=False)
    if PREVIEW: (bake.show([o for o in meshes if o.data.materials[0].name in mapped], out) if maps else None); _preview(*PREVIEW[0], **PREVIEW[1])
    print('OUT', out, 'tris', tris, 'verts', sum(len(o.data.vertices) for o in meshes), 'bones', len(rig.data.bones), 'meshes', len(meshes), os.path.getsize(out) // 1024, 'KB')
    return meshes

PREVIEW = None; NOBAKE = False
def preview(out, *a, **k):
    """Asks finish() for studio pictures: they are taken last, with the real maps on."""
    global PREVIEW; PREVIEW = ((out, *a), k)
def _preview(out, views=((20, 1.0, 3.9, None),), res=(700, 1000), samples=24, bg=(.05, .05, .07)):
    """Studio render for checking a model. views: (yaw degrees, aim height, distance, label)"""
    sc = bpy.context.scene
    if bpy.data.objects.get('body'): bpy.data.objects['body'].hide_render = True
    for m in bpy.data.materials:
        if m.get('forge'): link_color(m)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*bg, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1
    for l, e, c, s in [((-2.2, -3, 3.2), 260, (1, .93, .85), 1.4), ((3.2, -1.2, 1.6), 50, (.7, .8, 1), 2), ((2.2, 2.6, 2.8), 380, (.55, .7, 1), .8), ((-2.4, 2.4, 2.4), 260, (1, .6, .4), .8)]:
        d = bpy.data.lights.new('l', 'AREA'); d.energy = e; d.size = s; d.color = c; q = link(bpy.data.objects.new('l', d)); q.location = l; q.rotation_euler = (V((0, 0, 1)) - q.location).to_track_quat('-Z', 'Y').to_euler()
    f = from_data('floor', [(-5, -5, 0), (5, -5, 0), (5, 5, 0), (-5, 5, 0)], [(0, 1, 2, 3)]); f.data.materials.append(material('floor', (.06, .06, .07), .45))
    cam = link(bpy.data.objects.new('cam', bpy.data.cameras.new('cam'))); cam.data.lens = 85; cam.data.sensor_width = 24; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; sc.camera = cam
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = res; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    for i, (yaw, h, dist, _) in enumerate(views):
        a = yaw * D2R; cam.location = (math.sin(a) * dist, -math.cos(a) * dist, h + .08 * dist); cam.rotation_euler = (V((0, 0, h)) - cam.location).to_track_quat('-Z', 'Y').to_euler(); sc.render.filepath = f'{out}_{i}.png'; bpy.ops.render.render(write_still=True)

# ---------------------------------------------------------------- garments and dressing shared by several fighters
def split(o, mats, pick):
    """Cuts a mesh into one object per material: pick(center, normal) -> index into mats [(material, color or fn)]."""
    out = []
    for k, (m, c) in enumerate(mats):
        q = dup(o, f'{o.name}.{k}'); delete_faces(q, lambda ce, n, f: pick(ce, n) == k)
        if len(q.data.polygons): paint(q, m, c if callable(c) else None, (1, 1, 1) if callable(c) else c); out.append(q)
        else: bpy.data.objects.remove(q)
    bpy.data.objects.remove(o); return out

def sheet(name, cols, rows, fn):
    """Grid patch: fn(u, v) -> point, u and v in 0..1."""
    vs = [fn(i / (cols - 1), j / (rows - 1)) for j in range(rows) for i in range(cols)]
    return from_data(name, vs, [(j * cols + i, j * cols + i + 1, (j + 1) * cols + i + 1, (j + 1) * cols + i) for j in range(rows - 1) for i in range(cols - 1)])

def ring_sheet(name, seg, rows, fn):
    vs = [fn(2 * math.pi * i / seg, j / (rows - 1)) for j in range(rows) for i in range(seg)]
    return from_data(name, vs, [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(rows - 1) for i in range(seg)])

def multi_chain(o, chains, base=None, fall=None):
    """Blends several bone chains across a wide cloth (cloaks, skirts). chains: [(bones, pts)]; fall(p) -> 0..1 share of the chains versus `base` weights."""
    names = []; W = np.zeros((len(o.data.vertices), 0)); D = []
    P = co(o)
    for bones, pts in chains:
        w = np.zeros((len(P), len(bones))); d = np.zeros(len(P)); Q = [V(p) for p in pts]; n = len(bones)
        for i, c in enumerate(P):
            c = V(c); best = (1e9, 0, 0)
            for k in range(n):
                a, b = Q[k], Q[k + 1]; t = max(0, min(1, (c - a).dot(b - a) / max((b - a).length_squared, 1e-9))); e = (c - a.lerp(b, t)).length
                if e < best[0]: best = (e, k, t)
            e, k, t = best; d[i] = e
            j, u = (k - 1, .5 - t) if t < .5 else (k + 1, t - .5); j = min(max(j, 0), n - 1); w[i, k] += 1 - u; w[i, j] += u
        names += bones; W = np.hstack([W, w]); D.append(d)
    D = np.array(D).T; I = 1 / (D + .01) ** 3; I /= I.sum(1, keepdims=True); k = 0
    for q, (bones, _) in enumerate(chains): W[:, k:k + len(bones)] *= I[:, q:q + 1]; k += len(bones)
    if base:
        bn, BW = base; f = np.array([fall(V(c)) for c in P])[:, None]; names = names + bn; W = np.hstack([W * f, BW * (1 - f)])
    return set_weights(o, names, W, smooth=2)

def body_weights_for(src, o):
    """Body weights sampled onto o, returned rather than stored."""
    q = dup(o, 'tmpw'); copy_weights(src, q, smooth=2); r = weights_of(q); bpy.data.objects.remove(q); return r

def wraps(name, body, J, z0, z1, turns, side=1, w=.03, off=.006, axis=('knee', 'ankle'), t=.004):
    """Bandage wound round a limb: a flattened spiral that follows the surface."""
    me = body.data; bvh = BVHTree.FromPolygons([tuple(c) for c in co(body)], [tuple(p.vertices) for p in me.polygons]); a, b = V(J[axis[0]]), V(J[axis[1]]); a.x *= side; b.x *= side
    d = (b - a).normalized(); s = d.cross(V((0, 1, 0))).normalized(); u = s.cross(d); n = int(turns * 26); vs, fs = [], []
    for i in range(n + 1):
        k = i / n; c = a.lerp(b, z0 + (z1 - z0) * k); an = k * turns * 2 * math.pi
        for e, lift in ((-.5, 0), (-.3, 1), (.3, 1), (.5, 0)):
            dr = s * math.cos(an) + u * math.sin(an); q = c + d * (e * w); h = bvh.ray_cast(q, dr, .14); r = (h[0] - q).length if h[0] else .045
            vs.append(q + dr * (r + off + t * lift + .0016 * math.sin(an * 7 + i)))
    for i in range(n):
        for j in range(3): fs.append((i * 4 + j, i * 4 + j + 1, i * 4 + 5 + j, i * 4 + 4 + j))
    o = from_data(name, vs, fs); return o

def hand_mesh(body, J, side=None, off=.0015, wrist=.0):
    """Gloves / skin: the sculpted hands lifted slightly."""
    wr, ha = V(J['wrist']), V(J['hand']); ax = (ha - wr).normalized()
    def keep(c, n, f): q = V((abs(c.x), c.y, c.z)); return (q - wr).dot(ax) > -wrist and abs(c.x) > .28 and c.z < wr.z + .12
    o = dup(body, 'hands'); delete_faces(o, keep); displace(o, lambda p, n: off); return o

def boot(name, body, J, top=.2, off=.006, sole=.014, side_only=None):
    """A close boot built from the sculpted foot, toes smoothed over, with a real sole."""
    o = dup(body, name); o.vertex_groups.clear(); delete_faces(o, lambda c, n, f: c.z < top)
    displace(o, lambda p, n: off); q = dup(o, 'rm'); out = []
    bm = bmesh.new(); bm.from_mesh(o.data); es = [e for e in bm.edges if e.is_boundary]; r = bmesh.ops.extrude_edge_only(bm, edges=es)
    for v in [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]: c = V(v.co); cx = math.copysign(J['ankle'][0], c.x); v.co.x = cx + (c.x - cx) * .8; v.co.y = .055 + (c.y - .055) * .8; v.co.z += .002
    bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); bpy.data.objects.remove(q)
    remesh(o, .0075); smooth_mod(o, .6, 14); displace(o, lambda p, n: .004)
    p = co(o); lo = p[:, 2].min(); p[:, 2] = np.maximum(p[:, 2], lo + .004); set_co(o, p)
    return o

def sole_of(name, shoe, h=.016, flare=-.006):
    """Slab under a shoe following its outline."""
    res = []
    for sgn in (1, -1):
        p = co(shoe); m = (p[:, 0] * sgn > 0) & (p[:, 2] < p[:, 2].min() + .035); q = p[m][:, :2]; c = q.mean(0); n = 40; prof = []
        for i in range(n):
            a = 2 * math.pi * i / n; d = np.array([math.cos(a), math.sin(a)]); prof.append(c + d * (((q - c) @ d).max() + flare))
        prof = [(prof[i - 1] + prof[i] * 2 + prof[(i + 1) % n]) / 4 for i in range(n)]
        # support points give a convex outline; pull the arch in a little
        z = p[:, 2].min(); vs = []; 
        for zz, k in ((z - h * .55, .97), (z - h * .3, 1), (z + h * .6, 1.), (z + h * .75, .96)): vs += [((c + (x - c) * k)[0], (c + (x - c) * k)[1], zz) for x in prof]
        fs = [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(3) for i in range(n)] + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))]
        if True: res.append(from_data(name + str(sgn), vs, fs))
    o = join(name, res); active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); return o

def sash(name, body, z, h=.06, off=.012, tilt=0, t=.006, folds=3, seg=72, cx=0, cy=-.02):
    """Belt or sash hugging the waist, with soft horizontal folds."""
    bvh = BVHTree.FromPolygons([tuple(c) for c in co(body)], [tuple(p.vertices) for p in body.data.polygons]); rows = max(5, folds * 5 + 1)
    R = []
    for i in range(seg):
        a = 2 * math.pi * i / seg; d = V((math.cos(a), math.sin(a), 0)); best = 0
        for zz in (-h / 2, 0, h / 2):
            hit = bvh.ray_cast(V((cx, cy, z + zz)) + d * .225, -d, .225)
            if hit[0]: best = max(best, .225 - hit[3])
        R.append(best)
    R = [(R[i - 2] + R[i - 1] * 2 + R[i] * 3 + R[(i + 1) % seg] * 2 + R[(i + 2) % seg]) / 9 for i in range(seg)]
    def fn(a, v):
        i = int(round(a / (2 * math.pi) * seg)) % seg; f = abs(math.sin(v * folds * math.pi)) ** .5; r = R[i] + off + t * f
        return (cx + math.cos(a) * r, cy + math.sin(a) * r, z + (v - .5) * h + tilt * math.cos(a))
    return ring_sheet(name, seg, rows, fn)

def cinch(o, body, z, h, off=.008, cx=0, cy=-.02):
    """Pulls a garment in under a belt so it blouses above and below it."""
    b = BVHTree.FromPolygons([tuple(c) for c in co(body)], [tuple(p.vertices) for p in body.data.polygons]); P = co(o)
    for i, c in enumerate(P):
        k = float(smoothstep(h * 1.1, h * .5, abs(c[2] - z)))
        if k <= 0: continue
        v = V((c[0] - cx, c[1] - cy, 0)); r = v.length; d = v / max(r, 1e-5); hit = b.ray_cast(V((cx, cy, c[2])) + d * .225, -d, .225)
        if hit[0]: t = .225 - hit[3] + off; P[i, :2] = (V((cx, cy, 0)) + d * (r + (min(r, t) - r) * k))[:2]
    set_co(o, P); return o

class Surf:
    """Samples a deformed grid garment by its (u, v), so trims can be cut as clean geometry that sits exactly on the cloth."""
    def __init__(s, o, cols, rows, closed=False):
        s.p = co(o).copy(); s.n = normals(o).copy(); s.c = cols; s.r = rows; s.k = closed
        if closed and ((s.p - s.p.mean(0)) * s.n).sum() < 0: s.n = -s.n
    def at(s, u, v, lift=0):
        x = u * (s.c if s.k else s.c - 1); y = min(max(v, 0), 1) * (s.r - 1); i = int(math.floor(x)); j = min(int(y), s.r - 2); fx, fy = x - i, y - j
        def g(a, i, j): i = i % s.c if s.k else min(max(i, 0), s.c - 1); return a[j * s.c + i]
        def q(a): return (g(a, i, j) * (1 - fx) + g(a, i + 1, j) * fx) * (1 - fy) + (g(a, i, j + 1) * (1 - fx) + g(a, i + 1, j + 1) * fx) * fy
        return V(q(s.p)) + V(q(s.n)).normalized() * lift
    def band(s, name, u0, u1, v0, v1, lift, cols, rows=3, t=.0):
        """Strip between two v lines (or u lines), lifted off the cloth on one or both faces."""
        return sheet(name, cols, rows, lambda a, b: s.at(u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, lift * (1 if 0 < b < 1 or rows < 3 else .25)))
    def tri(s, name, a, b, c, lift, n=5):
        """Triangle between three (u, v) corners, tessellated so it follows the folds."""
        vs, fs, ix = [], [], {}
        for i in range(n + 1):
            for j in range(n + 1 - i): x, y = i / n, j / n; z = 1 - x - y; ix[i, j] = len(vs); vs.append(s.at(a[0] * z + b[0] * x + c[0] * y, a[1] * z + b[1] * x + c[1] * y, lift))
        for i in range(n):
            for j in range(n - i):
                fs.append((ix[i, j], ix[i + 1, j], ix[i, j + 1]))
                if i + j < n - 1: fs.append((ix[i + 1, j], ix[i + 1, j + 1], ix[i, j + 1]))
        return from_data(name, vs, fs)

def weld(o, d=.0008):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=d); bm.to_mesh(o.data); bm.free(); o.data.update(); o.data.shade_smooth(); return o
def face_out(o):
    active(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); return o

def weights_like(src, o, smooth=0):
    """Copies weights from a finished garment to trims lying on it."""
    names, W = weights_of(src); P = co(src); kd = KDTree(len(P)); [kd.insert(V(c), i) for i, c in enumerate(P)]; kd.balance(); out = np.zeros((len(o.data.vertices), len(names)))
    for i, c in enumerate(co(o)):
        for _, j, d in kd.find_n(V(c), 4): out[i] += W[j] / (d + 1e-4)
    return set_weights(o, names, out, smooth=smooth)

def baking(): return bake.ON and not NOBAKE
def budget(parts, tris):
    """Spends a triangle budget across the parts, sparing the small ones."""
    for o in parts: mod(o, 'TRIANGULATE')
    if baking():                                                        # keep the full-detail twin of every part: its surface is baked into the maps
        for o in parts:
            if not bake.raw(o): q = dup(o, 'hi_' + o.name); q.hide_render = True; q.hide_set(True); o['hi'] = q.name
    n = {o: len(o.data.polygons) for o in parts}; own = {o: int(o['tris']) for o in parts if o.get('tris')}              # o['tris']: this part's own target, outside the shared ratio
    fixed = sum(c for o, c in n.items() if c < 900 and o not in own) + sum(own.values()); big = sum(c for o, c in n.items() if c >= 900 and o not in own); r = min(1, max(.1, (tris - fixed) / max(1, big)))
    for o in parts:
        if o in own:
            if n[o] > own[o]: decimate(o, own[o] / n[o])
        elif n[o] >= 900 and r < .98: decimate(o, max(r, 500 / n[o]))
    print('tris', sum(n.values()), '->', sum(len(o.data.polygons) for o in parts))

# ---------------------------------------------------------------- shared pieces for the non-human builds
def bvh_of(o): return BVHTree.FromPolygons([tuple(c) for c in co(o)], [tuple(p.vertices) for p in o.data.polygons])
def front(bvh, x, z, lift=0, y0=-2):
    """Point on a body's front at (x, z), pushed out along the surface."""
    h = bvh.ray_cast(V((x, y0, z)), V((0, 1, 0)), 4); return (h[0] + h[1] * (lift if h[1].y < 0 else -lift), h[1] if h[1].y < 0 else -h[1]) if h[0] else (V((x, -.1, z)), V((0, -1, 0)))
def decal(name, bvh, outline, lift, rings=6, t=0):
    """Filled patch that hugs a surface: outline is a list of (x, z)."""
    c = np.mean(outline, 0); vs, fs, n = [], [], len(outline)
    for r in range(rings + 1):
        k = r / rings
        for x, z in outline: q = front(bvh, c[0] + (x - c[0]) * k, c[1] + (z - c[1]) * k, lift * (1 - .8 * k ** 8)); vs.append(q[0])
    for r in range(rings):
        for i in range(n): fs.append((r * n + i, r * n + (i + 1) % n, (r + 1) * n + (i + 1) % n, (r + 1) * n + i))
    o = face_out(weld(from_data(name, vs, fs), .0002)); m = normals(o)
    if m[:, 1].mean() > 0: o.data.flip_normals()
    return o
def line_on(name, bvh, pts, r, lift=0, seg=8):
    n = max(len(pts), 17) if len(pts) > 2 else len(pts); q = spline([V((x, 0, z)) for x, z in pts], n) if len(pts) > 2 else [V((x, 0, z)) for x, z in pts]; r = r if isinstance(r, (int, float)) else list(np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(r)), r))
    return tube(name, [front(bvh, c.x, c.z, lift)[0] for c in q], r, seg)
def eye_bones(pts, r=.03): return [dict(name=n, parent='head', pts=[V(p), V(p) + V((0, 0, r))]) for n, p in pts.items()]
def hands_to(body, J0, J1, k=1.3, puff=.0, size=.006):
    """Transplants the sculpted hands (and their finger joints) onto another skeleton, optionally puffed into mittens."""
    o = hand_mesh(body, J0, wrist=.01); w0, w1 = V(J0['wrist']), V(J1['wrist'])
    def f(p): s = 1 if p.x > 0 else -1; q = V((p.x * s, p.y, p.z)); q = (q - w0) * k + w1; return V((q.x * s, q.y, q.z))
    F = [[f(V(c)) for c in fg] for fg in finger_joints(body, J0)]; xform(o, f)
    if puff: displace(o, lambda p, n: puff)
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(o.data); bm.free(); remesh(o, size); smooth_mod(o, .6, 8); J1['hand'] = tuple(f(V(J0['hand']))); return o, F
def tube_limb(name, bones, pts, radii, n=40, seg=22, base=None, fold=0.):
    """Padded limb with fabric bunching at the joints."""
    P = [V(p) for p in pts]; L = np.cumsum([0] + [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]); tt = np.linspace(0, L[-1], n); res = []; 
    sp = spline(P, n); rr = np.interp(np.linspace(0, 1, n), np.linspace(0, 1, len(radii)), radii)
    o = tube(name, sp, list(rr), seg); jt = L[1:-1]
    if fold: displace(o, lambda p, n: fold * sum(math.exp(-((p - q).length / .07) ** 2) for q in P[1:-1]) * math.sin(p.z * 190 + 2 * fbm(p, 12)) + fold * .5 * fbm(p, 16))
    chain_weights(o, bones, P, base); return o
def sneaker(J, mats, hi=.115, big=1., grow=1.):
    """High-top trainer: lofted upper, rubber cup sole, toe cap, tongue, laces, stripes. mats: upper, sole, trim, lace."""
    out = []; an, ba, to = V(J['ankle']), V(J['ball']), V(J['toe']); d = V((to.x - an.x, to.y - an.y, 0)).normalized(); sd = V((-d.y, d.x, 0)); heel = V((an.x, an.y, 0)) - d * .062 * big; LEN = .285 * big
    def W(l, w, h): return heel + d * (l * LEN) + sd * (w * big) + V((0, 0, h * big))
    prof = [(0, .030, .030, .085), (.06, .037, .012, .1), (.2, .040, .012, .105), (.36, .041, .012, .1), (.5, .045, .012, .082), (.66, .050, .012, .066), (.8, .050, .012, .058), (.92, .042, .014, .050), (1., .022, .022, .034)]
    def up(a, v):
        x = v; i = max(0, min(len(prof) - 2, next((k for k in range(len(prof) - 1) if prof[k + 1][0] >= x), len(prof) - 2))); p, q = prof[i], prof[i + 1]; t = (x - p[0]) / (q[0] - p[0]); t = t * t * (3 - 2 * t) * .5 + t * .5; w, lo, hh = [p[k] + (q[k] - p[k]) * t for k in (1, 2, 3)]
        c, s = math.cos(a), math.sin(a); c = math.copysign(abs(c) ** .8, c); s = math.copysign(abs(s) ** .8, s); return W(x, c * w, (lo + hh) / 2 + s * (hh - lo) / 2)
    u = ring_sheet('upper', 32, 40, up); paint(u, mats['upper']); out.append(u)
    col = ring_sheet('collar', 32, 12, lambda a, v: V((an.x, an.y, 0)) + d * ((math.cos(a) * .047 - .008 + .010 * (1 - v)) * big) + sd * (math.sin(a) * .040 * big) + V((0, 0, (.062 + (hi - .05) * v) * big + .004 * math.cos(a * 2)))); solidify(col, .010, 1); paint(col, mats['upper']); out.append(col)
    pad = tube('pad', [V((an.x, an.y, 0)) + d * ((math.cos(a) * .049 - .008) * big) + sd * (math.sin(a) * .042 * big) + V((0, 0, (hi + .012) * big)) for a in np.linspace(0, 2 * math.pi, 29)], .0085 * big, 10, False); paint(pad, mats['trim']); out.append(pad)
    def sole(a, v):
        c, s = math.cos(a), math.sin(a); l = .5 + .53 * math.copysign(abs(c) ** .75, c); wd = .047 + .009 * math.sin(max(0, min(1, (l - .3) / .6)) * math.pi) - .006 * math.exp(-((l - .4) / .15) ** 2); k = [.0, .96, 1.03, 1.0, 1.03, .99, .9][v]; h = [-.002, -.002, .006, .014, .024, .034, .036][v]; return W(.5 + (l - .5) * k, math.copysign(abs(s) ** .8, s) * wd * k, h)
    so = face_out(weld(ring_sheet('sole', 48, 7, lambda a, v: sole(a, int(round(v * 6)))))); paint(so, mats['sole'], lambda p, n: [.93 if n.z < .5 and (p.z / big) % .014 < .004 else 1] * 3); out.append(so)
    cap = ring_sheet('cap', 24, 12, lambda a, v: (lambda p: heel + (p - heel) * 1.0)(up(math.pi * a / (2 * math.pi) * 1.0, .74 + .25 * v) + V((0, 0, .003 * big)))); displace(cap, lambda p, n: .003); paint(cap, mats['trim']); out.append(cap)
    for i in range(5):
        l = .36 + i * .075; z = np.interp(l, [p[0] for p in prof], [p[3] for p in prof]); w = .022 + .003 * i; o = tube('lace', [W(l, -w, z - .007), W(l + .01, -w * .5, z + .005), W(l + .012, 0, z + .0075), W(l + .01, w * .5, z + .005), W(l, w, z - .007)], .0042 * big, 8); paint(o, mats['lace']); out.append(o)
    for sg in (1, -1):
        for i in range(mats.get('n', 2)):
            l = .42 + .09 * i; w = lambda x, h: np.interp(x, [p[0] for p in prof], [p[1] for p in prof]) * (1 - .30 * max(0, (h - .05) / .05) ** 1.5) + .0025; o = sheet('stripe', 5, 9, lambda a, v: W(l + (a - .5) * .045 - v * .05, sg * w(l, .03 + v * .055), .032 + v * .055)); solidify(o, .003, 0); paint(o, mats['trim']); out.append(o)
    side = 'L' if an.x > 0 else 'R'
    for o in out: chain_weights(o, ['foot.' + side, 'toe.' + side], [an, V((ba.x, ba.y, .03)), V((to.x, to.y, .03))]) if o is not col and o is not pad else rigid(o, 'foot.' + side)
    return out
def both(fn, J):
    JR = {k: (-v[0], v[1], v[2]) for k, v in J.items()}; return fn(J, 1) + fn(JR, -1)
def torn(o, z0, amp, freq=26, seed=0):
    """Rips a hem: removes faces below a jagged line."""
    def line(c): a = math.atan2(c.y, c.x - math.copysign(.1, c.x)); return z0 + amp * (abs(noise.noise(V((a * freq / 6, c.x * 9, seed)))) * 1.6 + .5 * abs(math.sin(a * freq / 4)))
    delete_faces(o, lambda c, n, f: c.z > line(c))
def knot(mat, c, s=1., wt='hips', tails=(.17, .2), w=.02, sway=None):
    """Tied belt knot with two falling ends."""
    res = []; o = sphere('knot', 1, seg=20, rings=14); xform(o, lambda q: V(c) + V((q.x * .032 * s, q.y * .022 * s, q.z * .026 * s * (1 + .2 * abs(q.x))))); displace(o, lambda p, n: .003 * math.sin(p.x * 260)); res.append(o)
    for k, L in enumerate(tails):
        sg = 1 if k else -1; o = sheet('end', 7, 20, lambda u, v: V(c) + V((sg * (.012 + .05 * v) + (u - .5) * 2 * w * s * (.8 + .3 * v), -.012 - .02 * math.sin(v * 2.2) + .004 * math.sin(u * 6 + v * 5), -.008 - v * L))); solidify(o, .007, 0); res.append(o)
    for o in res: rigid(o, wt); paint(o, mat)
    return res
def ribbon(name, chain, w0, w1, mat, th=.007, n=36, cols=10, curl=.01, color=None, base='chest'):
    pts = spline(chain['pts'], n); P = [V(p) for p in chain['pts']]
    def fn(u, v): i = int(round(v * (n - 1))); c = pts[i]; x = (u - .5) * 2; w = w0 + (w1 - w0) * v; return c + V((x * w, curl * math.sin(x * 3.5 + v * 6), .25 * w * x * math.sin(v * 3)))
    o = sheet(name, cols, n, fn); solidify(o, th, 0); chain_weights(o, [f"{chain['name']}{i}" for i in range(len(P) - 1)], P, base); paint(o, mat, color or None) if color else paint(o, mat); return o

def spike(c, d, up, L, r, bend=.3):
    """A curved horn growing from c along d, hooking towards up."""
    d, up = V(d).normalized(), V(up).normalized(); return tube('spk', spline([c, c + d * L * .5 + up * L * bend * .25, c + d * L * .92 + up * L * bend], 12), list(np.linspace(1, 0, 12) ** .8 * r + .0008), 10, flat=(1, .62))
def brawn(body, chest=.02, arm=.014, leg=.01, delt=.01, trap=.012):
    """Muscle over the base body; joints stay where they are."""
    def f(p, n):
        z, x = p.z, abs(p.x); a = float(smoothstep(.2, .27, x)) * float(smoothstep(.86, .95, z)); c = float(smoothstep(1.06, 1.24, z)) * float(smoothstep(1.45, 1.36, z)) * (1 - a); l = float(smoothstep(.14, .32, z)) * float(smoothstep(.98, .84, z))
        return chest * c + arm * a + leg * l + delt * math.exp(-((p - V((math.copysign(.205, p.x), .01, 1.30))).length / .075) ** 2) + trap * math.exp(-((z - 1.40) / .05) ** 2) * float(smoothstep(.03, .07, x)) * float(smoothstep(.2, .12, x))
    displace(body, f); smooth_mod(body, .3, 2)
def split_legs(o, z=.84, side=None):
    """Each trouser leg follows its own thigh only, so a high kick never drags the other leg's cloth along. side: x of each vertex before draping, for cloth loose enough to cross the middle."""
    nm, W = weights_of(o); P = co(o); x = P[:, 0] if side is None else np.asarray(side)
    for b in ('thigh', 'shin', 'foot', 'toe'):                          # whatever the cloth picked up from the wrong leg goes to its own one
        a, c = b + '.L', b + '.R'
        if a not in nm or c not in nm: continue
        a, c = nm.index(a), nm.index(c); k = np.clip((x + .006) / .012, 0, 1); t = W[:, a] + W[:, c]; lo = P[:, 2] <= z; W[:, a] = np.where(lo, t * k, W[:, a]); W[:, c] = np.where(lo, t * (1 - k), W[:, c])
    i = nm.index('hips'); low = W.sum(1); W[:, i] += np.where(low < .02, 1, 0); return set_weights(o, nm, W / W.sum(1, keepdims=True), smooth=1)
