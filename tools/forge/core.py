"""Character forge: turns a CC0 anatomical sculpt into a rigged, clothed, game-ready fighter.
Blender conventions: Z up, the figure faces -Y, its left side is +X. Units are metres."""
import bpy, bake, bmesh, glob, math, os, re, sys, heapq, random
import numpy as np
from mathutils import Vector, Matrix, Euler, noise
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from scipy.spatial import cKDTree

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
    obs = [o for o in obs if o]; ex = '|'.join(o['ex'] for o in obs if o.get('ex')); ops = '|'.join(o['ops'] for o in obs if o.get('ops'))
    if ex: obs[0]['ex'] = ex
    if ops: obs[0]['ops'] = ops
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
    if q.get('ex'): ex = [mirror_x(bpy.data.objects[n]) for n in q['ex'].split('|')]; q['ex'] = ''; extra(q, *ex)
    if q.get('ops'):
        fl = lambda m: (m.data.transform(Matrix.Scale(-1, 4, (1, 0, 0))), m.data.flip_normals()); old = q['ops'].split('|'); q['ops'] = ''
        for k in old: later(q, lambda m, k=k: (fl(m), _OPS[k](m), fl(m)))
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
    me = o.data; nl = len(me.loops); lv, le, ls = [np.empty(k, dtype=np.int64) for k in (nl, nl, len(me.polygons))]
    if not nl: return 0
    me.loops.foreach_get('vertex_index', lv); me.loops.foreach_get('edge_index', le); me.polygons.foreach_get('loop_start', ls); e = np.empty(len(me.edges) * 2, dtype=np.int64); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); lab = np.arange(len(me.vertices))
    while True:                                                                # islands: every vertex takes the smallest label it touches
        m = np.minimum(lab[e[:, 0]], lab[e[:, 1]]); new = lab.copy(); np.minimum.at(new, lab[e[:, 0]], m); np.minimum.at(new, lab[e[:, 1]], m); new = new[new]; new = new[new]
        if (new == lab).all(): break
        lab = new
    P = co(o); c = np.empty(len(ls) * 3); me.polygons.foreach_get('center', c); n = np.empty(len(ls) * 3); me.polygons.foreach_get('normal', n); a = np.empty(len(ls)); me.polygons.foreach_get('area', a); isl = lab[lv[ls]]
    vol = np.bincount(isl, (c.reshape(-1, 3) * n.reshape(-1, 3)).sum(1) * a, len(P)); used = np.bincount(le, minlength=len(e)); shut = np.bincount(lab[e[:, 0]], (used != 2).astype(float), len(P)) == 0; bad = np.where(shut & (vol < 0) & (np.bincount(isl, minlength=len(P)) > 0))[0]
    if len(bad):
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); [bm.faces[i].normal_flip() for i in np.where(np.isin(isl, bad))[0]]; bm.to_mesh(me); bm.free()
    return len(bad)

def finish(parts, rig, out):
    """Joins parts by material, binds them and writes a GLB."""
    groups = {}; maps = []
    for o in parts:                                                     # flames added after budget() may still be quads
        if any(len(f.vertices) != 3 for f in o.data.polygons): mod(o, 'TRIANGULATE')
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
    """Spends a triangle budget across the parts, sparing the small ones. First drops what can never be seen, then keeps a full-detail twin of each part (with its extras) for the maps."""
    if os.environ.get('CULL', '1') != '0': cull_hidden(parts)
    for o in parts: mod(o, 'TRIANGULATE')
    old = {n for o in parts for n in o.get('ex', '').split('|') if n}
    if baking():
        for o in parts:
            if not bake.raw(o): twin(o)
    for n in old: bpy.data.objects.get(n) and bpy.data.objects.remove(bpy.data.objects[n])
    bpy.context.view_layer.update()
    n = {o: len(o.data.polygons) for o in parts}; eq = {o: c * float(o.get('share', 1.)) for o, c in n.items()}; own = {o: int(o['tris']) for o in parts if o.get('tris')}              # o['tris']: this part's own target, outside the shared ratio
    fixed = sum(c for o, c in n.items() if c < 900 and o not in own) + sum(own.values()); big = [o for o in parts if n[o] >= 900 and o not in own]; lo, r = .1, 1.
    for _ in range(20):                                                 # one share for all big parts, counting those that stop at 500
        k = (lo + r) / 2
        if fixed + sum(min(n[o], max(k * eq[o], 500)) for o in big) > tris: r = k
        else: lo = k
    for o in parts:
        if o in own:
            if n[o] > own[o]: decimate(o, own[o] / n[o])
        elif n[o] >= 900 and r * eq[o] / n[o] < .98: decimate(o, max(r * eq[o], 500) / n[o])
    t = sum(len(o.data.polygons) for o in parts); print('tris', sum(n.values()), '->', t); t > tris * 1.07 and print('!! over budget: parts under 900 triangles alone use', sum(c for o, c in n.items() if c < 900), '- make them cheaper or set tris on the big ones')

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

# ================================================================ tailoring kit
# ---------------------------------------------------------------- tailoring: detail that lives on the full-detail twin only, so it costs no game triangles
# Lengths in metres. Call these AFTER the garment has its final shape (simulated, solidified) and before budget(). A line is a list of points near the cloth; first = last point closes it.
# mat=None means "the host's own cloth": material and colour are taken from the host in budget(), so painting the host later is fine.
# Extras may stand at most 8 mm proud (2 mm on parts with o['tight']). low=True builds a real game part instead, weighted like the host: parts += helper(..., low=True).
_OPS = {}
def extra(o, *objs):
    """Bakes painted objects into part o's maps with their own materials: extra(jacket, zip_teeth, zip_tape). They add no game triangles."""
    objs = [q for q in objs if q]; names = [n for n in o.get('ex', '').split('|') if n]
    for q in objs: q.hide_render = True; q.hide_set(True); names.append(q.name)
    o['ex'] = '|'.join(names); return objs[0] if len(objs) == 1 else objs
def later(o, fn):
    """Runs fn(twin) on part o's full-detail twin inside budget(): sculpting that only the maps should see."""
    k = str(len(_OPS)); _OPS[k] = fn; o['ops'] = '|'.join([x for x in o.get('ops', '').split('|') if x] + [k]); return o
def _unit(a): return a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
def _arr(pts): return np.array([tuple(p) for p in pts], dtype=float).reshape(-1, 3)
def _mesh(name, P, F, nrm=None):
    """Fast mesh from numpy: P (n,3), F (m,3 or 4). nrm: exact shading normals per vertex."""
    P = np.asarray(P, dtype=np.float32); F = np.asarray(F, dtype=np.int32); m, k = F.shape; me = bpy.data.meshes.new(name); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.ravel())
    me.loops.add(m * k); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(m); me.polygons.foreach_set('loop_start', np.arange(m, dtype=np.int32) * k); me.update(calc_edges=True); me.shade_smooth()
    if nrm is not None: me.normals_split_custom_set_from_vertices(np.asarray(nrm, dtype=float).tolist())
    return link(bpy.data.objects.new(name, me))

class Skin:
    """A part's surface to draw on: near(P) and cast(O, D) return points and smooth normals as arrays."""
    def __init__(s, o):
        me = o.data; me.calc_loop_triangles(); s.p = co(o); s.n = normals(o); t = np.empty(len(me.loop_triangles) * 3, dtype=np.int32); me.loop_triangles.foreach_get('vertices', t); s.t = t.reshape(-1, 3)
        s.b = BVHTree.FromPolygons(s.p.tolist(), s.t.tolist(), all_triangles=True)
    def mix(s, H, I, A):
        """Blends the vertex values A over triangle I at point H."""
        T = s.t[I]; a, b, c = s.p[T[:, 0]], s.p[T[:, 1]], s.p[T[:, 2]]; u, v, w = b - a, c - a, H - a; uu, uv, vv, wu, wv = [(x * y).sum(1) for x, y in ((u, u), (u, v), (v, v), (w, u), (w, v))]; d = np.maximum(uu * vv - uv * uv, 1e-20)
        y, z = np.clip((vv * wu - uv * wv) / d, 0, 1), np.clip((uu * wv - uv * wu) / d, 0, 1); x = np.clip(1 - y - z, 0, 1); k = x + y + z; return (A[T[:, 0]] * (x / k)[:, None] + A[T[:, 1]] * (y / k)[:, None] + A[T[:, 2]] * (z / k)[:, None])
    def hit(s, P): r = [s.b.find_nearest(p) for p in P.tolist()]; return np.array([tuple(x[0]) for x in r]).reshape(-1, 3), np.array([x[2] for x in r], dtype=int)
    def near(s, P, N=None, lift=.004):
        """Closest points. N, lift: look from slightly outside, so the outer wall of a thick cloth wins."""
        H, I = s.hit(P if N is None else P + N * lift); return H, _unit(s.mix(H, I, s.n))
    def cast(s, O, D, far=4.):
        """First hit of each ray; ok is False where it misses."""
        H = np.zeros((len(O), 3)); I = np.zeros(len(O), dtype=int); ok = np.zeros(len(O), dtype=bool)
        for i, (a, d) in enumerate(zip(O.tolist(), D.tolist())):
            h = s.b.ray_cast(a, d, far)
            if h[0] is not None: H[i] = h[0]; I[i] = h[2]; ok[i] = True
        return H, _unit(s.mix(H, I, s.n)), ok
_SK = {}
def skin_of(o):
    """Cached Skin of a part (rebuilt when its shape changes)."""
    k = hash(co(o).tobytes()); c = _SK.get(o.name)
    if not c or c[0] != k: _SK[o.name] = c = (k, Skin(o))
    return c[1]

class Line:
    """A line lying on a part: points P, normals N, tangents T, left-hand side vectors B, arc length s, total L."""
    def __init__(s, P, N, closed, free=False):
        s.closed = closed; s.free = free; s.P = P; X = np.vstack([P[-1:], P, P[:1]]) if closed else np.vstack([P[:1] * 2 - P[1:2], P, P[-1:] * 2 - P[-2:-1]]); s.T = _unit(X[2:] - X[:-2]); s.N = _unit(N - s.T * (N * s.T).sum(1, keepdims=True)); s.B = np.cross(s.N, s.T)
        d = np.linalg.norm(np.diff(np.vstack([P, P[:1]]) if closed else P, axis=0), axis=1); s.s = np.concatenate([[0], np.cumsum(d)]); s.L = float(s.s[-1])
        if closed: s.s = s.s[:-1]
    def pick(s, S, A):
        """Blends the per-sample array A at arc positions S."""
        x = np.append(s.s, s.L) if s.closed else s.s; A = np.concatenate([A, A[:1]]) if s.closed else A; S = np.mod(S, s.L) if s.closed else np.clip(S, 0, s.L); i = np.clip(np.searchsorted(x, S, 'right') - 1, 0, len(x) - 2); f = (S - x[i]) / np.maximum(x[i + 1] - x[i], 1e-12); f = f.reshape(-1, *[1] * (A.ndim - 1)); return A[i] * (1 - f) + A[i + 1] * f
def _even(P, step, closed):
    d = np.linalg.norm(np.diff(P, axis=0), axis=1); k = np.concatenate([[True], d > 1e-9]); P = P[k]; s = np.concatenate([[0], np.cumsum(d[d > 1e-9])]); n = max(3 if closed else 2, int(round(s[-1] / step)) + 1); x = np.linspace(0, s[-1], n); x = x[:-1] if closed else x; return np.stack([np.interp(x, s, P[:, i]) for i in range(3)], 1)
def line(o, pts, step=.003):
    """Lays a rough list of points onto part o as an evenly sampled Line. For a soft curve through few points pass spline(pts, 30)."""
    if isinstance(pts, Line): return pts
    P = _arr(pts); cl = len(P) > 3 and np.linalg.norm(P[0] - P[-1]) < 1e-5; k = skin_of(o); H, N = k.near(_even(P, step, cl)); H, N = k.near(H, N); H, N = k.near(_even(np.vstack([H, H[:1]]) if cl else H, step, cl)); H, N = k.near(H, N)
    for _ in range(3): N = _unit(N * 2 + np.roll(N, 1, 0) + np.roll(N, -1, 0)) if cl else _unit(np.vstack([N[:1] * 3 + N[1:2], N[1:-1] * 2 + N[:-2] + N[2:], N[-1:] * 3 + N[-2:-1]]))
    return Line(H, N, cl)
def shift(o, pts, off, toward=None):
    """The same line moved sideways on the cloth by off. toward: a point or direction giving the side, otherwise left of travel."""
    l = line(o, pts); off = off * _side(l, toward); k = skin_of(o)
    if l.free: return Line(l.P + l.B * off, l.N, l.closed, True)
    H, N = k.near(l.P + l.B * off, l.N); return Line(H, N, l.closed)
def stiff(o, pts, n=40, lift=.0004):
    """A line for things stiffer than the cloth (zips, webbing, boning): smoothed along its length and resting on the highest folds instead of following each one."""
    l = line(o, pts)
    if l.free: return l
    def sm(A, k):
        for _ in range(k): A = (A * 2 + np.roll(A, 1, 0) + np.roll(A, -1, 0)) / 4 if l.closed else np.concatenate([A[:1], (A[1:-1] * 2 + A[:-2] + A[2:]) / 4, A[-1:]])
        return A
    P, N = sm(l.P, n), _unit(sm(l.N, n)); d = ((l.P - P) * N).sum(1); m = d.copy()
    for i in range(1, 5): m = np.maximum(m, np.maximum(np.roll(d, i), np.roll(d, -i)) if l.closed else np.maximum(np.r_[d[i:], d[-i:]], np.r_[d[:i], d[:-i]]))
    return Line(P + N * (sm(m.clip(0), 12) + lift)[:, None], N, l.closed, True)
def _side(l, toward):
    """+1 or -1: which side of the line `toward` means (a direction if it is a unit vector, else a point)."""
    if toward is None: return 1
    t = np.array(tuple(toward), dtype=float); d = np.broadcast_to(t, l.P.shape) if abs(np.linalg.norm(t) - 1) < 1e-4 else t - l.P; return 1 if (l.B * _unit(d)).sum() >= 0 else -1
def _inward(o, l):
    """+1 or -1: the side of a cloth edge on which there is cloth."""
    k = skin_of(o); a, b = [np.linalg.norm(k.near(l.P + l.B * x, l.N)[0] - l.P, axis=1).mean() for x in (.008, -.008)]; return 1 if a >= b else -1

# --- finding lines on a garment
def edges(o, near=None):
    """Open edges of a cloth as closed point loops, longest first (call before solidify). near=(x, y, z): closest loop first."""
    e = np.empty(len(o.data.edges) * 2, dtype=int); o.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); le = np.empty(len(o.data.loops), dtype=int); o.data.loops.foreach_get('edge_index', le); return _chains(co(o), [tuple(x) for x in e[np.bincount(le, minlength=len(e)) == 1].tolist()], near)
def _chains(P, E, near=None):
    adj = {}; out = []
    for a, b in E: adj.setdefault(a, []).append(b); adj.setdefault(b, []).append(a)
    left = set(adj)
    for start in [v for v in adj if len(adj[v]) == 1] + list(adj):
        if start not in left: continue
        c = [start]; left.discard(start)
        while True:
            n = next((x for x in adj[c[-1]] if x in left), None)
            if n is None: break
            c.append(n); left.discard(n)
        if len(c) > 2 and c[0] in adj[c[-1]]: c.append(c[0])
        if len(c) > 2: out.append([V(P[i]) for i in c])
    ln = lambda c: sum((c[i + 1] - c[i]).length for i in range(len(c) - 1)); out.sort(key=ln, reverse=True)
    if near is not None: out.sort(key=lambda c: (sum(c, V((0, 0, 0))) / len(c) - V(near)).length)
    return out
def trim(o, c, n, r=None):
    """Cuts a garment off clean along a plane: keeps the side the normal n points to, so hems and cuffs get a straight edge. r limits it to a sleeve or leg near c. Before solidify. trim(pants, (0, 0, .12), (0, 0, 1))"""
    bm = bmesh.new(); bm.from_mesh(o.data); c, n = V(c), V(n).normalized(); g = [f for f in bm.faces if r is None or (f.calc_center_median() - c).length < r]; g += list({e for f in g for e in f.edges}) + list({v for f in g for v in f.verts})
    bmesh.ops.bisect_plane(bm, geom=g, plane_co=c, plane_no=-n, clear_outer=True, dist=.0004); bm.to_mesh(o.data); bm.free(); o.data.update(); return o
def cut(o, c, n, keep=None, r=None):
    """Where a plane (point c, normal n) slices part o: point lines, longest (outermost) first. keep(p) or radius r round c limits it. See seamline() for the usual seams."""
    P = co(o); c, n = np.array(tuple(c), dtype=float), _unit(np.array(tuple(n), dtype=float)); d = (P - c) @ n; d = np.where(abs(d) < 1e-9, 1e-9, d); pts = []; ix = {}; E = []; t = skin_of(o).t; s = d[t] > 0; t = t[s.any(1) & ~s.all(1)]
    def q(a, b):
        k = (min(a, b), max(a, b))
        if k not in ix: f = d[a] / (d[a] - d[b]); ix[k] = len(pts); pts.append(P[a] * (1 - f) + P[b] * f)
        return ix[k]
    for a, b, g in t.tolist():
        e = [q(x, y) for x, y in ((a, b), (b, g), (g, a)) if (d[x] > 0) != (d[y] > 0)]; m = (pts[e[0]] + pts[e[1]]) / 2
        if (r is None or np.linalg.norm(m - c) < r) and (keep is None or keep(V(m))): E.append(tuple(e))
    return _chains(pts, E)
def seamline(o, J, which, side=1):
    """Where a tailor would put the seam: outseam, inseam (trousers), sleeve (underside), side, back, front (trunk), armhole. seam(pants, seamline(pants, J, 'outseam', 1))"""
    v = lambda k: np.array((J[k][0] * side, J[k][1], J[k][2])); mx = lambda ks: (lambda z: float(np.interp(z, [J[k][2] for k in ks], [J[k][0] for k in ks])))
    if which in ('outseam', 'inseam'): f = mx(('ankle', 'knee', 'hip')); q = cut(o, (0, 0, 0), (0, 1, 0), (lambda p: p.x * side > f(p.z) + .02) if which == 'outseam' else (lambda p: 0 < p.x * side < f(p.z) - .02 and p.z < J['hip'][2] - .05))
    elif which == 'sleeve': f = mx(('wrist', 'elbow', 'shoulder')); q = cut(o, v('elbow'), np.cross(v('wrist') - v('shoulder'), (1, 0, 0)), lambda p: J['shoulder'][0] * .95 < p.x * side < f(p.z) - .012 and p.z < J['shoulder'][2] - .08)
    elif which == 'armhole': a = v('shoulder'); q = cut(o, a - np.array((.020 * side, 0, 0)), (side, 0, -.18), None, .135)
    else: q = cut(o, (0, .005, 0), (0, 1, 0), lambda p: 0 < p.x * side < J['shoulder'][0] + .03 and p.z < J['shoulder'][2] - .10) if which == 'side' else cut(o, (0, 0, 0), (1, 0, 0), (lambda p: p.y > .03) if which == 'back' else (lambda p: p.y < -.03))
    return q[0]
def ring(o, a, b, t):
    """Loop round a sleeve or trouser leg at share t of the way from joint a to joint b."""
    a, b = V(a), V(b); c = a.lerp(b, t); q = cut(o, c, b - a, r=.16); m = [x for x in q if (sum(x, V((0, 0, 0))) / len(x) - c).length < .06]; return (m or q)[0]
def lay(o, pts, view='front', step=.004):
    """Draws a flat line onto the cloth. pts: (x, z) for view front / back, (y, z) for left / right (his own left is +X)."""
    P = np.array(pts, dtype=float); Q = _even(np.c_[P, np.zeros(len(P))], step, False); ax, sg = {'front': (1, -1), 'back': (1, 1), 'left': (0, 1), 'right': (0, -1)}[view]; O = np.zeros((len(Q), 3)); O[:, ax] = 2 * sg; O[:, 1 - ax] = Q[:, 0]; O[:, 2] = Q[:, 1]; D = np.zeros_like(O); D[:, ax] = -sg
    H, _, ok = skin_of(o).cast(O, D); return [V(h) for h in H[ok]]
def taut(obs, c, n, off=.003, r=None):
    """A strap pulled tight round parts in the plane (c, n): it bridges hollows. Returns a Line for strap(..., low=True)."""
    n = _unit(np.array(tuple(n), dtype=float)); p = np.vstack([_arr(l) for o in (obs if isinstance(obs, (list, tuple)) else [obs]) for l in cut(o, c, n, None, r)]); u = _unit(np.cross(n, (0, 0, 1) if abs(n[2]) < .9 else (0, 1, 0))); v = np.cross(n, u); q = np.stack([p @ u, p @ v], 1); q = q[np.lexsort((q[:, 1], q[:, 0]))]; h = []
    for s in (q, q[::-1]):
        m = []
        for x in s:
            while len(m) > 1 and (m[-1][0] - m[-2][0]) * (x[1] - m[-2][1]) - (m[-1][1] - m[-2][1]) * (x[0] - m[-2][0]) <= 0: m.pop()
            m.append(x)
        h += m[:-1]
    h = np.array(h); P = h[:, :1] * u + h[:, 1:] * v + n * (np.array(tuple(c)) @ n); P = _even(np.vstack([P, P[:1]]), .004, True)
    for _ in range(3): P = (P * 2 + np.roll(P, 1, 0) + np.roll(P, -1, 0)) / 4
    T = _unit(np.roll(P, -1, 0) - np.roll(P, 1, 0)); N = np.cross(T, n); N *= 1 if ((P - P.mean(0)) * N).sum() > 0 else -1; return Line(P + N * off, N, True, True)

# --- building blocks
def _grid(o, l, S, X, fine=.003):
    """Points, normals, tangents and side vectors on the cloth at S along and X across a line: projected coarsely, blended finely."""
    X = np.asarray(X, dtype=float); cx = np.linspace(X.min(), X.max(), max(2, int(math.ceil((X.max() - X.min()) / fine)) + 1)); k = None if l.free else skin_of(o); G, M = [], []
    for x in cx:
        Q = l.P + l.B * x; H, N = (Q, l.N) if k is None else k.near(Q, l.N, .004 + abs(x) * .25); G.append(l.pick(S, H)); M.append(l.pick(S, N))
    G, M = np.stack(G, 1), np.stack(M, 1); f = (X - cx[0]) / (cx[1] - cx[0]); i = np.clip(f.astype(int), 0, len(cx) - 2); f = (f - i)[None, :, None]; T = _unit(l.pick(S, l.T))[:, None]; M = _unit(M[:, i] * (1 - f) + M[:, i + 1] * f); T = _unit(T - M * (M * T).sum(2, keepdims=True)); return G[:, i] * (1 - f) + G[:, i + 1] * f, M, T, np.cross(M, T)
def _finish(o, q, mat, tone=1., low=False, color=(1, 1, 1)):
    """Paints a helper's mesh and hands it over: to the maps (extra) or back as a game part."""
    n = len(q.data.vertices); c = np.ones((n, 4)); c[:, :3] = np.asarray(color) * np.broadcast_to(np.asarray(tone, dtype=float).reshape(-1, 1), (n, 1)); host = mat is None
    if host: q['host'] = 1
    if host and low: _host(o, q, c); mat = o.data.materials[0]; del q['host']
    q.data.materials.clear(); q.data.materials.append(mat or material('host_cloth')); at = q.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', c.astype(np.float32).ravel())
    if low: weights_like(o, q); return q
    return extra(o, q)
def stiffen(q, whole=False):
    """Gives each loose piece of a part one shared set of bone weights, so metal and horn never bend. whole=True: all pieces together. Returns [q]."""
    if not q.vertex_groups: return [q]
    names, W = weights_of(q); n = len(W); L = np.zeros(n, dtype=int)
    if not whole:
        L = np.arange(n); E = np.array([tuple(e.vertices) for e in q.data.edges])
        while True:
            m = np.minimum(L[E[:, 0]], L[E[:, 1]]); old = L.copy(); np.minimum.at(L, E[:, 0], m); np.minimum.at(L, E[:, 1], m)
            if (old == L).all(): break
    for k in np.unique(L): W[L == k] = W[L == k].mean(0)
    set_weights(q, names, W); return [q]
def _host(o, q, c):
    """Multiplies c by the host's own colour under each vertex of q."""
    at = o.data.color_attributes.get('Col')
    if at is None: raise Exception('paint ' + o.name + ' first')
    a = np.empty(len(o.data.vertices) * 4); at.data.foreach_get('color', a); k = skin_of(o); H, I = k.hit(co(q)); c[:, :3] *= k.mix(H, I, a.reshape(-1, 4)[:, :3])
def strip(o, pts, X, hgt, mat=None, tone=None, step=.003, name='strip', color=(1, 1, 1), low=False, ends=False):
    """A band along a line with any cross section. X: offsets across, hgt(s, x) -> height, tone(s, x) -> brightness, both on arrays. The base of hem, pipe, tape and seam."""
    l = line(o, pts); n = max(2, int(round(l.L / step)) + 1); S = np.linspace(0, l.L, n); S = S[:-1] if l.closed else S
    if ends and not l.closed: S = np.concatenate([[0, .0003], S[1:-1], [l.L - .0003, l.L]])
    X = np.asarray(X, dtype=float); a, b = np.meshgrid(S, X, indexing='ij'); h = np.broadcast_to(np.asarray(hgt(a, b), dtype=float), a.shape).copy(); t = np.ones(a.shape) if tone is None else np.broadcast_to(np.asarray(tone(a, b), dtype=float), a.shape)
    if ends and not l.closed: h[[0, -1]] = -.0003
    G, M, T, B = _grid(o, l, S, X); k = len(X); hh = np.vstack([h[-1:], h, h[:1]]) if l.closed else h; ss = np.concatenate([[S[-1] - l.L], S, [l.L]]) if l.closed else S; gs = np.gradient(hh, ss, axis=0); gs = gs[1:-1] if l.closed else gs; gx = np.gradient(h, X, axis=1); nr = _unit(M - T * gs[..., None] - B * gx[..., None])
    m = len(S); i, j = np.meshgrid(np.arange(m if l.closed else m - 1), np.arange(k - 1), indexing='ij'); i2 = (i + 1) % m; F = np.stack([i * k + j, i2 * k + j, i2 * k + j + 1, i * k + j + 1], -1).reshape(-1, 4)
    q = _mesh(name, (G + M * h[..., None]).reshape(-1, 3), F, None if low else nr.reshape(-1, 3)); return _finish(o, q, mat, t.ravel(), low, color)
def stamps(o, tv, tf, C, T, B, N, mat, tone=1., name='stamp', low=False, color=(1, 1, 1)):
    """Copies one small template mesh (x along T, y along B, z along N) to many places at once."""
    tv = np.asarray(tv, dtype=float); m, k = len(C), len(tv); P = C[:, None] + tv[None, :, :1] * T[:, None] + tv[None, :, 1:2] * B[:, None] + tv[None, :, 2:] * N[:, None]; F = (np.asarray(tf)[None] + np.arange(m)[:, None, None] * k).reshape(-1, len(tf[0])); return _finish(o, _mesh(name, P.reshape(-1, 3), F), mat, np.tile(np.broadcast_to(tone, (k,)), m), low, color)
def _dome(L, w, h, nu=7, nv=7, sink=.3):
    """A stitch: thread that rises out of the cloth and dives back in."""
    u = (1 - np.cos(np.linspace(0, math.pi, nu))) / 2; a = np.linspace(0, math.pi, nv); k = np.maximum(1 - (2 * u - 1) ** 4, .02) ** .5; U, A = np.meshgrid(u, a, indexing='ij'); K = k[:, None]; v = np.stack([(U - .5) * L, np.cos(A) * w / 2 * K, (np.sin(A) * K * (1 + sink) - sink) * h], -1).reshape(-1, 3)
    return v, [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1)[::-1] for i in range(nu - 1) for j in range(nv - 1)]
_TOP = {}                                                                      # upper face of real straps, so hardware never lands on their underside
def _frame(o, p, up=(0, 0, 1), lift=0.):
    """Cloth frame at a point: origin, right (seen from outside), up, normal."""
    k = skin_of(o); H, N = k.near(_arr([p])); l = _TOP.get(o.name); i = np.argmin(np.linalg.norm(l.P - H, axis=1)) if l else 0; H, N = k.near(l.P[i:i + 1] + l.T[i] * ((H[0] - l.P[i]) @ l.T[i]) + l.B[i] * ((H[0] - l.P[i]) @ l.B[i]), l.N[i:i + 1]) if l else k.near(H, N); n = l.N[i] if l else N[0]; u = np.array(tuple(up), dtype=float); u = u - n * (u @ n); u = u if np.linalg.norm(u) > 1e-3 else np.cross(n, (1, 0, 0)); u = _unit(u); return H[0] + n * lift, np.cross(u, n), u, n
def lathe(o, pts, prof, mat, seg=24, tone=None, low=False, name='lathe', up=(0, 0, 1)):
    """Round hardware standing on the cloth at each point: prof = [(radius, height), ...] from the rim to the middle."""
    a = np.linspace(0, 2 * math.pi, seg, endpoint=False); v = np.concatenate([np.stack([np.cos(a) * r, np.sin(a) * r, np.full(seg, h)], 1) for r, h in prof]); f = [(j * seg + i, j * seg + (i + 1) % seg, (j + 1) * seg + (i + 1) % seg, (j + 1) * seg + i) for j in range(len(prof) - 1) for i in range(seg)]
    fr = [_frame(o, p, up) for p in (pts if hasattr(pts[0], '__len__') else [pts])]; C, R, U, N = [np.array(x) for x in zip(*fr)]; t = 1. if tone is None else np.repeat(tone, seg); return stamps(o, v, f, C, R, U, N, mat, t, name, low)

# --- seams, threads, edges
def contact(o, pts, w=.004, k=.55, soft=.002):
    """Dark contact line under a trim w wide: the occlusion bake cannot see extras, so each one brings its own."""
    X = [-w / 2 - soft, -w / 2 - soft * .5, -w / 2, 0, w / 2, w / 2 + soft * .5, w / 2 + soft]; return strip(o, pts, X, lambda s, x: .00015, None, lambda s, x: np.interp(abs(x), [w / 2, w / 2 + soft * .5, w / 2 + soft], [k, (1 + k) / 2, 1.]), name='contact')
def seam(o, pts, d=.001, w=.0024, pucker=.00035, pitch=.009, dark=.5):
    """Sewn seam: a dark groove between two soft lips with small puckers. seam(pants, seamline(pants, J, 'outseam', 1))"""
    X = np.array([-11, -8, -6, -4.5, -3.2, -2.2, -1.5, -1, -.5, 0, .5, 1, 1.5, 2.2, 3.2, 4.5, 6, 8, 11]) * .001; rn = np.random.RandomState(3); ph = rn.rand(64) * 1.6
    def pk(s, x): q = s / pitch; return np.cos(2 * math.pi * q + np.interp(q % 64, np.arange(64), ph)) * smoothstep(.0105, .003, abs(x)) * smoothstep(.0008, .002, abs(x))
    return strip(o, pts, X, lambda s, x: .0002 + d * smoothstep(.0105, .0025, abs(x)) * (1 - np.exp(-(x / (w * .5)) ** 2)) + pucker * pk(s, x), None, lambda s, x: (1 - dark * np.exp(-(x / (w * .55)) ** 2)) * (1 + .07 * pk(s, x)), step=pitch / 6, name='seam')
def stitch(o, pts, mat=None, off=0., rows=1, toward=None, size=(.005, .0018, .001), gap=.0025, apart=.005, slant=0., tone=1.35, dark=.72, lift=0.):
    """Rows of real thread. off: distance from the line (to its left, or to the side `toward`); rows=2 is a double stitch; slant in degrees makes whip stitches; lift: height (or one per row) of a trim the thread has to lie on. stitch(jacket, hemline, M['thread'], .005, 2, (0, 0, 1))"""
    l = line(o, pts); sg = _side(l, toward); out = []; L, w, h = size; v, f = _dome(L, w, h); a = slant * D2R
    for r in range(rows):
        up = lift[r] if hasattr(lift, '__len__') else lift; x = sg * (off + r * apart); n = max(1, int(l.L / (L + gap))); S = (np.arange(n) + .5) * l.L / n; G, M, T, B = [q[:, 0] for q in _grid(o, l, S, [x, x + 1e-5])]; t, b = T * math.cos(a) + B * math.sin(a), B * math.cos(a) - T * math.sin(a); hw = abs(math.sin(a)) * L / 2 + w * .5 + .0006
        if dark < 1: strip(o, l, x + np.array([-1.6, -1, 0, 1, 1.6]) * hw, lambda s, q: .00012 + up, None, lambda s, q: np.interp(abs(q - x), [0, hw, hw * 1.6], [dark, dark, 1]), step=.004, name='sink')
        out.append(stamps(o, v, f, G + M * up, t, b, M, mat, np.interp(v[:, 2], [-h * .3, h * .5], [.55, 1]) * (tone if mat is None else 1), 'thread'))
    return out
def topstitch(o, pts, mat=None, off=.005, rows=2, toward=None, **k):
    """Seam with one or two thread rows along one side: the normal look of jeans, gis and jackets."""
    seam(o, pts); return stitch(o, pts, mat, off, rows, toward, lift=[.0002 + .001 * float(smoothstep(.0105, .0025, off + r * k.get('apart', .005))) for r in range(rows)], **k)
def bartack(o, a, b, mat=None, w=.004):
    """Short dense reinforcement between two points (pocket corners, belt loops)."""
    return stitch(o, [a, V(a).lerp(V(b), .5), b], mat, size=(w, .0011, .0009), gap=-w + .0011, slant=84)
def box_stitch(o, p, w=.03, h=.03, up=(0, 0, 1), mat=None):
    """Box and cross: how webbing is sewn down."""
    c, R, U, _ = _frame(o, p, up); q = [V(c + R * x * w / 2 + U * y * h / 2) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; stitch(o, q + q[:1], mat); stitch(o, [q[0], q[2]], mat); return stitch(o, [q[1], q[3]], mat)
def pipe(o, pts, mat=None, r=.002, cord=0., tone=1.25):
    """Piping: a half-round cord sunk between two dark grooves. cord > 0: twisted, one turn every `cord` metres."""
    contact(o, pts, 2 * r + .0012, .45, .0025); X = np.sin(np.linspace(-1, 1, 11) * math.pi / 2) * r; return strip(o, pts, X, lambda s, x: np.sqrt(np.maximum(r * r - x * x, 0)) * (1 + (.18 * np.sin(2 * math.pi * (s / cord + x / r * .25)) if cord else 0)) - .0002, mat, lambda s, x: (tone if mat is None else 1) * np.interp(abs(x) / r, [0, .7, 1], [1, .95, .6]), step=cord / 8 if cord else .003, name='pipe')
def tape(o, pts, mat=None, w=.02, h=.0012, rib=0., tone=1., off=0., toward=None, dark=.5, low=False, color=(1, 1, 1)):
    """Flat band with rounded edges, pressed on the cloth: webbing, binding, stripe, belt. rib: pitch of cross ribs."""
    l = line(o, pts); x0 = off * _side(l, toward); e = min(h, w * .2)
    if not low and dark < 1: contact(o, shift(o, l, x0) if x0 else l, w, dark)
    X = x0 + np.array([-w / 2, -w / 2 + e * .15, -w / 2 + e * .5, -w / 2 + e] + list(np.linspace(-w / 2 + e, w / 2 - e, 7)[1:-1]) + [w / 2 - e, w / 2 - e * .5, w / 2 - e * .15, w / 2]); ed = lambda x: np.clip((w / 2 - abs(x - x0)) / e, 0, 1)
    return strip(o, l, X, lambda s, x: h * np.sqrt(1 - (1 - ed(x)) ** 2) - .0002 * (ed(x) <= 0) + (.0003 * np.sin(2 * math.pi * s / rib) * (ed(x) >= 1) if rib else 0), mat, lambda s, x: tone * (.8 + .2 * ed(x)), step=(rib / 6 if rib else .003) if not low else .012, name='tape', low=low, ends=True, color=color)
def _rev(l): return Line(l.P[::-1], l.N[::-1], l.closed, l.free)
def welt(o, pts, w=.010, h=.0014, toward=None, thread=None, rows=1):
    """Lapped seam: cloth laid over cloth. Hard edge on the line, fading into the host on its left (or `toward`), stitched just behind the edge."""
    l = line(o, pts); l = l if _side(l, toward) > 0 else _rev(l); contact(o, l, .002, .4, .003); X = np.array([0, .15, .5, 1, 2, 4, 6, 8, 10, 12, 14]) * .1 * w
    strip(o, l, X, lambda s, x: h * np.interp(x / w, [0, .015, .05, .1, .7, 1.4], [0, .5, .85, 1, .9, .05]), None, lambda s, x: np.interp(x / w, [0, .05, .2, 1.4], [.8, 1.15, 1.05, 1]), name='welt'); return stitch(o, l, thread, w * .45, rows, dark=.8, lift=h)
def hem(o, edge, w=.025, h=.0015, rows=2, thread=None, roll=.0012, mat=None, tone=1.):
    """Turned hem along a cloth edge (from edges() or ring()): raised band, rounded lip, roping, inner step and stitch rows. hem(pants, edges(pants, near=ankle)[0], thread=M['thread'])"""
    l = line(o, edge); sg = _inward(o, l); contact(o, shift(o, l, sg * w), .0015, .5, .003); X = np.sort(sg * np.array([-.0006, .0002, .001, .002, .003, .004, .0055, w * .4, w * .55, w * .7, w * .85, w - .002, w - .0008, w - .0002, w]))
    def hg(s, x): x = x * sg; rp = .00028 * np.sin(2 * math.pi * (s / .011 + x / w * .8)) * smoothstep(.002, .008, x) * smoothstep(w, w * .7, x); return h * np.interp(x, [-.0006, .0002, .001, w - .002, w - .0008, w], [.1, .6, 1, 1, .8, 0]) + roll * np.exp(-((x - .0022) / .0018) ** 2) + rp + .0001
    strip(o, l, X, hg, mat, lambda s, x: tone * np.interp(x * sg, [0, .002, .0045, .006, w - .002, w], [.9, 1.1, .84, 1, 1.05, .85]), step=.0022, name='hem'); return stitch(o, l if sg > 0 else _rev(l), thread, w - .0035 - .005 * (rows - 1), rows, lift=h) if rows else None
def cuff(o, edge, w=.045, kind='rib', mat=None, pitch=.006, h=.0025, thread=None, tone=1.):
    """Sleeve or ankle end. kind: 'rib' (knit ribs), 'elastic' (gathers that fade into the cloth), 'plain' (stitched band)."""
    if kind == 'plain': return hem(o, edge, w, h, 2, thread, mat=mat, tone=tone)
    l = line(o, edge); sg = _inward(o, l); n = max(8, round(l.L / pitch)); rn = np.random.RandomState(5); ph = np.append(rn.rand(n), 0) * 2.4; ph[-1] = ph[0]; el = kind == 'elastic'; W = w * (1.8 if el else 1); contact(o, shift(o, l, sg * w), .002, .5, .004); X = np.sort(sg * np.r_[-.0005, 0, .0012, .0028, np.linspace(.006, w - .004, 7), w - .002, w - .0005, w + .0002, np.linspace(w + .003, W, 6) if el else []]); q = lambda s: s / l.L * n
    ri = lambda s, x: abs(np.cos(math.pi * q(s) + (np.interp(q(s) % n, np.arange(n + 1), ph) if el else 0))) ** (.7 if el else .5)
    env = lambda x: np.interp(x, [-.0005, 0, .0028, w - .004, w - .0005, w + .0002, w + .003, max(W, w + .004)], [.0, .5, 1, 1, .7, .25 if el else 0, .8 if el else 0, 0])
    return strip(o, l, X, lambda s, x: h * env(x * sg) * (.35 + .65 * ri(s, x)) + .0001, mat, lambda s, x: tone * (.62 + .45 * ri(s, x) * np.minimum(env(x * sg) * 2, 1) + .38 * (1 - np.minimum(env(x * sg) * 2, 1))), step=pitch / 8, name='cuff')
def strap(o, pts, mat, w=.038, h=.003, thread=None, low=False, tracer=None, rib=.004, **k):
    """Strap with edge stitching and an optional centre thread. rib: webbing ribs, 0 for leather. low=True: real geometry (use taut() for the path), stitches baked into it; returns [part]. Hardware then goes on that part: buckle(part, point, ...)"""
    if not low: q = tape(o, pts, mat, w, h, rib=rib, **k); g = _lifted(o, pts, h); [stitch(o, g, thread, s * (w / 2 - .004), tone=1.3) for s in (1, -1) if thread]; tracer and stitch(o, g, tracer, 0); return q
    l = line(o, pts); m = max(8, int(l.L / .012)); S = np.linspace(0, l.L, m, endpoint=not l.closed); X = np.array([-.5, -.5 + h / w * .5, 0, .5 - h / w * .5, .5]) * w; G, M, T, B = _grid(o, l, S, X); lift = np.array([0, h, h * 1.05, h, 0]) + .0005; a = (G + M * lift[None, :, None]); b = G[:, [0, 4]] - M[:, [0, 4]] * .0005; P = np.concatenate([a, b[:, ::-1]], 1); c = P.shape[1]
    F = [(i * c + j, ((i + 1) % m) * c + j, ((i + 1) % m) * c + (j + 1) % c, i * c + (j + 1) % c) for i in range(m if l.closed else m - 1) for j in range(c)]; q = _mesh('strap', P.reshape(-1, 3), F)
    if not l.closed: bm = bmesh.new(); bm.from_mesh(q.data); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bm.to_mesh(q.data); bm.free()
    q = _finish(o, q, mat, 1., True); mid = Line(l.P + l.N * h, l.N, l.closed); _TOP[q.name] = mid; tape(q, mid, None, w * .96, .0004, rib=rib, dark=1)
    for s in (1, -1): thread and stitch(q, shift(q, mid, s * (w / 2 - .004)), thread, lift=.0005)
    if tracer: stitch(q, mid, tracer, lift=.0005)
    return [q]
def wind(name, body, pts, w=.038, t=.0012, off=.0008, cols=5):
    """Bandage or hand wrap laid along any path on the skin: real game geometry that climbs over its own earlier turns. Paint and weight it yourself (copy_weights(body, o)). wind('wrap', body, path, .038)"""
    l = line(body, pts, .007); n = len(l.P); G, M = zip(*[skin_of(body).near(l.P + l.B * x * w, l.N, .012) for x in np.linspace(-.5, .5, cols)]); G, M = np.stack(G, 1), np.stack(M, 1); M = _unit(M + l.N[:, None])
    F, K = G.reshape(-1, 3), M.reshape(-1, 3); S = np.repeat(l.s, cols); near = cKDTree(F).query_ball_point(F, max(w / (cols - 1), .007) * .8); up = np.zeros(len(F))
    for i, js in enumerate(near):                                            # every spot lies one layer above the earlier turns under it, so turns overlap like shingles
        j = np.array(js); j = j[(S[j] < S[i] - w * 1.4) & (K[j] @ K[i] > .2)]; up[i] = up[j].max() + 1 if len(j) else 0
    H = up.reshape(n, cols)
    for _ in range(2): H = np.maximum(H, (np.roll(H, 1, 0) + np.roll(H, -1, 0) + H) / 3); H[0], H[-1] = H[1], H[-2]
    P = G + M * (off + t * 1.15 * H[..., None])
    o = _mesh(name, P.reshape(-1, 3), [(i * cols + j, (i + 1) * cols + j, (i + 1) * cols + j + 1, i * cols + j + 1) for i in range(n - 1) for j in range(cols - 1)])
    if (normals(o) * M.reshape(-1, 3)).sum() < 0: o.data.flip_normals()
    return solidify(o, t, 1)
def _lifted(o, pts, h): l = line(o, pts); return Line(l.P + l.N * h, l.N, l.closed, True)
def strands(o, pts, r, mats, pitch=.08, yarn=.006):
    """Rope look for a smooth tube of radius r along pts: len(mats) twisted strands (2 to 4), one turn every `pitch`, with fine yarn lines."""
    P = _even(_arr(pts), .003, False); cl = np.linalg.norm(P[0] - P[-1]) < 1e-4; n = len(P); T = _unit(np.gradient(P, axis=0)); u = np.cross(T[0], (0, 0, 1) if abs(T[0][2]) < .9 else (1, 0, 0)); U = []
    for t in T: u = _unit(u - t * (u @ t)); U.append(u)
    U = np.array(U); W = np.cross(T, U); s = np.arange(n) * .003; L = s[-1]; turns = max(1, round(L / pitch)) if cl else L / pitch; k = len(mats); sr = r * (.5 if k < 3 else .46 if k == 3 else .40); A = np.linspace(0, 2 * math.pi, 15)[:-1]; out = []
    for i, m in enumerate(mats):
        a = 2 * math.pi * (s / L * turns + i / k); c = P + (U * np.cos(a)[:, None] + W * np.sin(a)[:, None]) * (r + .0006 - sr); t = _unit(np.gradient(c, axis=0)); e = _unit(c - P); f = np.cross(t, e); g = np.sin(A[None] * 5 - 2 * math.pi * s[:, None] / yarn); R = sr * (1 + .05 * g); q = c[:, None] + e[:, None] * (np.cos(A)[None] * R)[..., None] + f[:, None] * (np.sin(A)[None] * R)[..., None]
        out.append(_finish(o, _mesh('strand', q.reshape(-1, 3), [(x * 14 + y, (x + 1) * 14 + y, (x + 1) * 14 + (y + 1) % 14, x * 14 + (y + 1) % 14)[::-1] for x in range(n - 1) for y in range(14)]), m, (np.clip(.55 + .5 * np.cos(A)[None], .4, 1) * (1 + .12 * g)).ravel()))
    H = co(o); D, I = cKDTree(P).query(H); sg = np.sign(((H - P[I]) * normals(o)).sum(1)); at = o.data.attributes.get('sink') or o.data.attributes.new('sink', 'FLOAT', 'POINT'); v = np.empty(len(D)); at.data.foreach_get('value', v); at.data.foreach_set('value', np.where(D < r * 1.4, .5 * r * sg, v)); return out      # the smooth tube steps back behind its strands (twin only)

# --- hardware
def zip_line(o, pts, tape_mat, metal, w=.024, teeth=.007, pitch=.0035, flap=True, open_to=0.):
    """Zip: tape, folded cloth lips, interlocking teeth and a slider at the end of the line. zip_line(jacket, lay(jacket, [(0, 1.0), (0, 1.38)]), M['strap'], M['metal'])"""
    l = stiff(o, pts); tape(o, l, tape_mat, w, .0007); n = int(l.L / pitch); S = (np.arange(n) + .5) * pitch; G, M, T, B = [q[:, 0] for q in _grid(o, l, S, [0, 1e-5])]; side = np.where(np.arange(n) % 2, 1., -1.)[:, None]; x, y, z = pitch * .36, teeth * .36, .0011
    v = np.array([(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0), (-x * .7, -y * .9, z), (x * .7, -y * .9, z), (x * .7, y * .9, z), (-x * .7, y * .9, z)]); f = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]; stamps(o, v, f, G + B * side * teeth * .16 + M * .0007, T, B, M, metal, [.35] * 4 + [1] * 4, 'teeth')
    if flap:
        for s in (1, -1): X = np.sort(s * np.array([teeth * .62, teeth * .66, teeth * .8, teeth * 1.1, w * .42, w * .5, w * .62])); strip(o, l, X, lambda a, q: np.interp(abs(q), np.sort(abs(X)), [.0006, .0016, .0021, .0021, .0017, .0011, .0001]), None, lambda a, q: np.interp(abs(q), np.sort(abs(X)), [.45, .9, 1.15, 1.05, 1, .95, 1]), name='lip')
    c = l.P[-1] - l.T[-1] * .006 + l.N[-1] * .0012; R, U, N = l.B[-1], l.T[-1], l.N[-1]; return slider(o, c, metal, U, N)
def slider(o, c, metal, U, N, k=1.):
    """Zip slider with its pull tab hanging down the line."""
    U, N = _unit(np.asarray(tuple(U), dtype=float)), _unit(np.asarray(tuple(N), dtype=float)); R = np.cross(U, N); out = []
    for w0, w1, y0, y1, z0, z1 in ((.0055, .0042, -.007, .006, 0, .0026), (.0016, .0016, -.005, .004, .0026, .0042), (.0026, .0032, -.026, -.006, .0022, .0034)):
        v = [(s * a * k, y * k, z * k) for z, f in ((z0, 1), (z1, .82)) for s, a, y in ((-1, w1 * f, y0), (1, w1 * f, y0), (1, w0 * f, y1), (-1, w0 * f, y1))]; out.append(stamps(o, v, [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], np.asarray(c, dtype=float)[None], R[None], U[None], N[None], metal, 1., 'slider'))
    return out
def button(o, pts, mat, r=.0075, thread=None, low=False, up=(0, 0, 1)):
    """Four-hole button with a raised rim, sunk thread cross and contact shadow. pts: one point or a list. low=True returns [parts]."""
    pts = pts if hasattr(pts[0], '__len__') else [pts]; h = r * .28; _blob(o, pts, r * 1.25); q = lathe(o, pts, [(r, -.0003), (r, h * .5), (r * .93, h * .9), (r * .84, h), (r * .74, h * .9), (r * .66, h * .6), (r * .3, h * .55), (.0001, h * .55)], mat, 28, [.5, .9, 1.1, 1.15, 1, .8, .95, 1], low, 'button', up)
    for p in [] if low else pts:
        c, R, U, N = _frame(o, p, up, h * .56); v, f = _dome(r * .62, r * .15, r * .12); d = r * .2
        for s in (1, -1): stamps(o, v, f, (c + R * d * s)[None], U[None], R[None] * -1, N[None], thread, .8 if thread else 1.5, 'thread')
        lv = [(math.cos(a) * r * .095, math.sin(a) * r * .095, 0) for a in np.linspace(0, 2 * math.pi, 9)[:-1]]; k = np.array([c + R * x * d + U * y * r * .31 + N * .00005 for x in (1, -1) for y in (1, -1)]); stamps(o, lv, [(0, 1, 2, 3), (0, 3, 4, 7), (4, 5, 6, 7)], k, np.tile(R, (4, 1)), np.tile(U, (4, 1)), np.tile(N, (4, 1)), mat, .12, 'hole')
    return stiffen(q) if low else q
def _blob(o, pts, r, k=.5):
    """Round contact shadow."""
    for p in pts: c, R, U, N = _frame(o, p); a = np.linspace(0, 2 * math.pi, 21); kk = skin_of(o); sg = []; P = np.concatenate([c + (R * np.cos(a[:-1])[:, None] + U * np.sin(a[:-1])[:, None]) * r * x for x in (1.35, 1.05, .7, .05)]); H, M = kk.near(P, np.broadcast_to(N, P.shape)); q = _mesh('blob', H + M * .00015, [(j * 20 + i, j * 20 + (i + 1) % 20, (j + 1) * 20 + (i + 1) % 20, (j + 1) * 20 + i) for j in range(3) for i in range(20)], M); _finish(o, q, None, np.repeat([1, k, k, k], 20))
def snap(o, pts, mat, r=.0055, low=False):
    """Press stud or rivet head."""
    pts = pts if hasattr(pts[0], '__len__') else [pts]; _blob(o, pts, r * 1.15); q = lathe(o, pts, [(r, -.0003), (r, r * .18), (r * .9, r * .3), (r * .72, r * .26), (r * .6, r * .34), (r * .3, r * .42), (.0001, r * .44)], mat, 24, [.5, .9, 1.1, .6, 1, 1.05, 1.05], low, 'snap'); return stiffen(q) if low else q
def eyelet(o, pts, mat, R=.0045, r=.0022, low=False):
    """Metal ring round a dark hole (shoes, belts, laced cuffs)."""
    pts = pts if hasattr(pts[0], '__len__') else [pts]; _blob(o, pts, R * 1.15); lathe(o, pts, [(r * 1.1, .0003), (.0001, .0003)], None, 20, [.06, .03], False, 'hole'); q = lathe(o, pts, [(R, -.0002), (R * .97, R * .2), (R * .85, R * .34), (R * .7, R * .36), (r * 1.05, R * .2), (r, .0002)], mat, 24, [.5, .9, 1.1, 1.1, .8, .35], low, 'eyelet'); return stiffen(q) if low else q
def buttonhole(o, p, mat=None, L=.018, up=(0, 0, 1), along=(1, 0, 0)):
    """Worked buttonhole: a dark slit inside a ring of dense thread. along: direction of the slit."""
    c, R, U, N = _frame(o, p, along); a, b = c - U * L / 2, c + U * L / 2; strip(o, [V(a), V(c), V(b)], [-.0007, 0, .0007], lambda s, x: .0003, None, lambda s, x: .1, step=.002, name='slit'); w = .0026
    for s in (1, -1): stitch(o, [V(x + R * s * (w / 2 + .0006)) for x in (a, c, b)], mat, size=(w, .0009, .0009), gap=-w + .0009, slant=88, dark=1)
    for e in (a, b): stitch(o, [V(e - R * .0032), V(e), V(e + R * .0032)], mat, size=(.0016, .0009, .0011), gap=-.0007, slant=88, dark=1)
def buckle(o, p, mat, size=(.05, .042), kind='frame', up=(0, 0, 1), lift=.003, bar=.0022, low=False, dark=.5):
    """Strap hardware seen from outside, strap running sideways. kind: 'frame' (with prong), 'slide' (tri-glide), 'ladder', 'dring', 'cam' (plate). low=True returns [part]."""
    c, R, U, N = _frame(o, p, up, lift); w, h = size[0] / 2, size[1] / 2; rc = min(w, h) * .35; ob = []; W = lambda x, y, z=0.: V(c + R * x + U * y + N * z)
    rr = [(sx * (w - rc) + rc * math.cos(a), sy * (h - rc) + rc * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in np.linspace(a0, a0 + 1, 7) * math.pi / 2]
    if kind == 'dring': rr = [(w * math.cos(a), h * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)] + [(-w * .15, h), (-w * .15, -h)]
    n = tuple(N); rg = [W(x, y) for x, y in rr]; f = (1.35, .8); k = 6 if low else 10
    if kind == 'cam': g = _even(np.array([(x, y, 0) for x, y in rr + rr[:1]]), .004, True); m = len(g); P = [W(x * q, y * q, z) for q, z in ((1, -lift), (1, .0025), (.94, .0042), (.72, .0042), (.68, .0032), (.0005, .0034)) for x, y, _ in g]; ob.append(_mesh('plate', _arr(P), [(j * m + i, j * m + (i + 1) % m, (j + 1) * m + (i + 1) % m, (j + 1) * m + i) for j in range(5) for i in range(m)])); ob.append(tube('bar', [W(-w * .8, h * .35, .0045), W(w * .8, h * .35, .0045)], bar * 1.3, k, up=n))
    else:
        ob.append(tube('frame', rg + rg[:1] + rg[1:2], bar, k, False, flat=f, up=n))
        for x in {'frame': (0.,), 'slide': (0.,), 'ladder': (-w * .35, w * .35)}.get(kind, ()): ob.append(tube('bar', [W(x, -h), W(x, h)], bar * .85, k, up=n))
        if kind == 'frame': ob.append(tube('prong', [W(0, 0, bar * 1.2), W(w * .5, 0, bar * 1.9), W(w * 1.04, 0, bar * 1.5)], bar * .8, k, up=n))
    if not low: _blob(o, [p], max(w, h) * .9, dark)
    q = join('buckle', ob) if len(ob) > 1 else ob[0]; q = _finish(o, q, mat, 1., low); return stiffen(q, True) if low else q
def patch(o, p, w, h, outline=None, mat=None, lift=.002, up=(0, 0, 1), tone=1., nu=29, nv=25, puff=0., low=False, color=(1, 1, 1)):
    """A piece of cloth or leather laid flat on a part, w x h round point p. outline(v) -> (left, right) as shares of the half width for v = 0 (bottom) .. 1 (top): rounded(), pointed(). Returns it; stitch round it with stitch(q, rim_of(q, p, w, h, outline, .004), thread) and hand those over with _adopt(o, q)."""
    c, R, U, N = _frame(o, p, up); ol = outline or (lambda v: (1, 1)); k = skin_of(o); v = np.r_[0, .004, .02, np.linspace(0, 1, nv)[1:-1], .98, .996, 1]; u = np.r_[-1, -.99, -.95, np.linspace(-1, 1, nu)[1:-1], .95, .99, 1]; E = np.array([ol(x) for x in v]); X = np.where(u[None] < 0, u[None] * E[:, :1], u[None] * E[:, 1:]) * w / 2; Y = np.broadcast_to((v[:, None] - .5) * h, X.shape); Q = (c + X[..., None] * R + Y[..., None] * U).reshape(-1, 3)
    H, M, ok = k.cast(Q + N * .05, np.broadcast_to(-N, Q.shape), .12); H2, M2 = k.near(Q, np.broadcast_to(N, Q.shape)); H[~ok] = H2[~ok]; M[~ok] = M2[~ok]; m = len(u); z = ((H - c) @ N).reshape(len(v), m); q = z.copy()                       # stiffer than the cloth below: bridges its folds
    for _ in range(12): e = np.pad(q, 1, 'edge'); q = np.maximum((e[1:-1, 1:-1] * 2 + e[:-2, 1:-1] + e[2:, 1:-1] + e[1:-1, :-2] + e[1:-1, 2:]) / 6, z - .0012)
    H = H + N * (q - z).reshape(-1, 1); dy, dx = np.gradient(q, 1, 1); M = _unit(N - R * (dx / np.maximum(np.gradient(X, axis=1), 1e-5)).reshape(-1, 1) - U * (dy / np.maximum(np.gradient(Y, axis=0), 1e-5)).reshape(-1, 1)); a = np.minimum(1 - abs(u)[None], 9); b = np.minimum(v, 1 - v)[:, None] * 2; e = np.minimum(a * w, b * h) / 2; hh = lift * np.sqrt(1 - (1 - np.clip(e / max(lift, .0008), 0, 1)) ** 2) - .0002 * (e <= 0) + puff * smoothstep(0, .35, a) * smoothstep(0, .35, b); t = tone * (.78 + .22 * np.clip(e / .0015, 0, 1)) * np.ones_like(hh)
    return _finish(o, _mesh('patch', H + M * hh.reshape(-1, 1), [(j * m + i, j * m + i + 1, (j + 1) * m + i + 1, (j + 1) * m + i) for j in range(len(v) - 1) for i in range(m - 1)]), mat, t.ravel(), low, color)
def rim_of(o, p, w, h, outline=None, inset=0., up=(0, 0, 1), sides='LBR'):
    """The border of a patch() as a point line, `inset` inside it. sides: any of L, B, R, T in that order."""
    c, R, U, N = _frame(o, p, up); ol = outline or (lambda v: (1, 1)); vs = np.linspace(inset / h, 1 - inset / h, 25); P = lambda x, v: V(c + R * x + U * (v - .5) * h); lf = [P(-ol(v)[0] * w / 2 + inset, v) for v in vs]; rt = [P(ol(v)[1] * w / 2 - inset, v) for v in vs]; out = []
    if 'L' in sides: out += lf[::-1]
    if 'B' in sides: out += [lf[0], rt[0]]
    if 'R' in sides: out += rt
    if 'T' in sides: out += [rt[-1], lf[-1]]
    return out
def rounded(r=.25, top=False):
    """Outline for patch(): corners rounded over share r of the height, at the bottom (and the top)."""
    def f(v): q = min(v, 1 - v) if top else v; k = 1 - .5 * r * (1 - math.sqrt(max(0, 1 - (1 - min(q / r, 1)) ** 2))) * 2; return k, k
    return f
def pointed(r=.3):
    """Outline for a flap with a pointed lower edge."""
    return lambda v: (min(1, .02 + v / r), min(1, .02 + v / r))
def pocket(o, p, w=.13, h=.15, kind='patch', mat=None, thread=None, flap=True, close=None, up=(0, 0, 1), lift=.0025, puff=.004):
    """Pocket centred on p. kind 'patch': sewn-on bag with double stitching, turned top and flap; 'welt': cloth-lipped slit w wide; 'jet': welt plus flap. close: metal or horn material for the closing button. pocket(pants, (.17, 0, .66), close=M['metal'])"""
    c, R, U, N = _frame(o, p, up); at = lambda x, y: V(c + R * x + U * y)
    if kind == 'patch':
        ol = rounded(.16); contact(o, rim_of(o, p, w, h, ol, 0, up), .003, .42, .004); q = patch(o, p, w, h, ol, mat, lift, up, 1.03, puff=puff); stitch(q, rim_of(q, p, w, h, ol, .0045, up), thread, 0, 2, dark=1)
        if not flap: stitch(q, [at(-w / 2 + .004, h / 2 - .02), at(0, h / 2 - .02), at(w / 2 - .004, h / 2 - .02)], thread, dark=1)
        _adopt(o, q); y = h / 2 - .002; fh = min(.055, h * .42); lift = lift + puff
    else:
        y = 0; fh = min(.05, h)
        for s in (1, -1): tape(o, [at(-w / 2, s * .0048), at(0, s * .0048), at(w / 2, s * .0048)], mat, .009, .0016, tone=1.08)
        strip(o, [at(-w / 2 + .002, 0), at(0, 0), at(w / 2 - .002, 0)], [-.0011, 0, .0011], lambda s, x: .0006, None, lambda s, x: .15, name='slit'); stitch(o, [at(-w / 2, .0125), at(0, .0125), at(w / 2, .0125)], thread); [bartack(o, at(s * w / 2, -.009), at(s * w / 2, .009), thread) for s in (1, -1)]
    if flap and kind != 'welt':
        g = at(0, y - fh / 2 + .004); fo = rounded(.45); patch(o, g, w * 1.07, fh * 1.06, fo, None, lift * .8, up, .35); q = patch(o, g, w * 1.04, fh, fo, mat, lift + .0014, up, 1.08); stitch(q, rim_of(q, g, w * 1.04, fh, fo, .004, up), thread, dark=1); stitch(q, [at(-w * .5, y - .002), at(0, y - .002), at(w * .5, y - .002)], thread, dark=1)
        if close: button(q, at(0, y - fh * .62), close, .0075, up=up)
        _adopt(o, q)
def _adopt(o, q):
    """Moves the extras made on a trim to the part that carries the trim."""
    if q.get('ex'): extra(o, *[bpy.data.objects[n] for n in q['ex'].split('|')]); del q['ex']
def embroider(o, outline, mat, angle=0., pitch=.0012, h=.0011, tone=1., pad=.0008, color=(1, 1, 1)):
    """Satin-stitch fill of a closed outline (points near the cloth): parallel threads that catch the light, on a slight pad, with a dark rim. angle turns the threads."""
    P = _arr(outline); P = P[:-1] if np.linalg.norm(P[0] - P[-1]) < 1e-6 else P; k = skin_of(o); H, M = k.near(P); n = _unit(M.sum(0)); c = H.mean(0); u = _unit(np.cross(n, (0, 0, 1)) if abs(n[2]) < .9 else np.cross(n, (0, 1, 0))); v = np.cross(n, u); a = angle * D2R; u, v = u * math.cos(a) + v * math.sin(a), v * math.cos(a) - u * math.sin(a); q = np.stack([(H - c) @ u, (H - c) @ v], 1); contact(o, [V(x) for x in H] + [V(H[0])], .0012, .5, .002); A, Bq = q, np.roll(q, -1, 0); segs = []
    for y in np.arange(q[:, 1].min() + pitch * .5, q[:, 1].max(), pitch):
        m = (A[:, 1] > y) != (Bq[:, 1] > y); x = np.sort(A[m, 0] + (y - A[m, 1]) / (Bq[m, 1] - A[m, 1]) * (Bq[m, 0] - A[m, 0])); segs += [(x[i], x[i + 1], y) for i in range(0, len(x) - 1, 2) if x[i + 1] - x[i] > .0012]
    if not segs: return None
    nr = int(max(4, min(24, max(b - a for a, b, _ in segs) / .004 + 3))); t = (1 - np.cos(np.linspace(0, math.pi, nr))) / 2; sg = np.array(segs); X = sg[:, :1] * (1 - t) + sg[:, 1:2] * t; Q = (c + X[..., None] * u + sg[:, 2][:, None, None] * v).reshape(-1, 3); G, N, ok = k.cast(Q + n * .04, np.broadcast_to(-n, Q.shape), .1); G2, N2 = k.near(Q, np.broadcast_to(n, Q.shape)); G[~ok] = G2[~ok]; N[~ok] = N2[~ok]; G = G.reshape(len(sg), nr, 3); N = N.reshape(G.shape); L = (sg[:, 1] - sg[:, 0])[:, None]
    d = np.minimum(t, 1 - t)[None] * L; lift = (h * np.sqrt(np.clip(d / .0025, 0, 1)) + pad * smoothstep(0, .006, d))[..., None]; rn = np.random.RandomState(2).rand(len(sg), 1, 1) * .12 + .94; PP = np.stack([G - v * pitch * .5 + N * lift * .25, G - v * pitch * .22 + N * lift * .85, G + N * lift, G + v * pitch * .22 + N * lift * .85, G + v * pitch * .5 + N * lift * .25], 2); nn = len(sg); ix = np.arange(nn * nr * 5).reshape(nn, nr, 5); F = np.stack([ix[:, :-1, :-1], ix[:, 1:, :-1], ix[:, 1:, 1:], ix[:, :-1, 1:]], -1).reshape(-1, 4); T = np.broadcast_to(np.array([.55, .95, 1, .95, .55]) * rn, PP.shape[:3]) * tone
    return _finish(o, _mesh('satin', PP.reshape(-1, 3), F), mat, T.ravel(), False, color)

# --- folds
CLOTH = dict(wool=(.022, .013), suit=(.013, .0065), gi=(.0115, .0085), canvas=(.011, .009), ripstop=(.0075, .006), satin=(.008, .0055), jersey=(.009, .0045), leather=(.0035, .0016))   # fold half width and depth for each cloth
def _strokes(P, l, reach):
    """For points near a Line: indices, signed distance across it, share along it, line normal there."""
    lo, hi = l.P.min(0) - reach, l.P.max(0) + reach; ix = np.where(((P > lo) & (P < hi)).all(1))[0]
    if not len(ix): return ix, None, None, None, None
    j = cKDTree(l.P).query(P[ix])[1]; d = P[ix] - l.P[j]; s = (d * l.B[j]).sum(1); a = (d * l.T[j]).sum(1); z = (d * l.N[j]).sum(1); m = (abs(s) < reach) & (abs(z) < .022) & (abs(a) < .012); return ix[m], s[m], (l.s[j][m] + a[m]) / l.L, l.N[j][m], a[m]
def _dense(o, ls, reach, size):
    """Splits whole faces near lines until their edges are `size` long."""
    k = cKDTree(np.vstack([l.P for l in ls])); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3]); bm.to_mesh(o.data); bm.free(); o.data.update()
    for _ in range(4):
        me = o.data; e = np.empty(len(me.edges) * 2, dtype=int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); P = co(o); el = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); c = np.empty(len(me.polygons) * 3); me.polygons.foreach_get('center', c); near = k.query(c.reshape(-1, 3), distance_upper_bound=reach)[0] < reach; le = np.empty(len(me.loops), dtype=int); me.loops.foreach_get('edge_index', le); n = np.empty(len(me.polygons), dtype=int); me.polygons.foreach_get('loop_total', n); f = np.repeat(np.arange(len(n)), n); big = near & (np.bincount(f, el[le], len(n)) / n > size * 1.4)
        if not big.any(): break
        mk = np.zeros(len(e), dtype=bool); mk[le[big[f]]] = True
        while True:                                                            # a triangle is split in two or in four, never in three: no slivers
            k2 = np.bincount(f, mk[le], len(n)) == 2
            if not k2.any(): break
            mk[le[k2[f]]] = True
        bm = bmesh.new(); bm.from_mesh(me); bm.edges.ensure_lookup_table(); bmesh.ops.subdivide_edges(bm, edges=[bm.edges[i] for i in np.where(mk)[0]], cuts=1, use_grid_fill=True, use_single_edge=True); bmesh.ops.triangulate(bm, faces=[x for x in bm.faces if len(x.verts) > 3]); bm.to_mesh(me); bm.free(); me.update()
def creases(o, lines, w=.012, d=.006, steep=.35, hi=False, seed=1, wobble=.25):
    """Sculpts folds along lines: a ridge with a valley on each side, one flank steeper, thinning to the far end. lines: point lists, or (points, w, d). Changes the part itself (silhouette and maps); hi=True only the baked twin. creases(jacket, [spline([a, b, c], 12)], .012, .007)"""
    L = [(x if isinstance(x, tuple) and len(x) == 3 and np.isscalar(x[1]) else (x, w, d)) for x in lines]; L = [(line(o, spline(p, 24) if not isinstance(p, Line) and 2 < len(p) < 9 else p), a, b) for p, a, b in L if isinstance(p, Line) or len(p) > 1]
    def run(q):
        n0 = len(q.data.polygons); _dense(q, [l for l, _, _ in L], max(a for _, a, _ in L) * 3, max(.0028, min(a for _, a, _ in L) / 2.5) if hi else max(.0048, min(a for _, a, _ in L) / 2))
        if not hi: q['share'] = q.get('share', 1.) * n0 / len(q.data.polygons)   # more triangles here must not take them from other parts
        P = co(q); D = np.zeros_like(P); K = np.zeros(len(P))
        for i, (l, a, b) in enumerate(L):
            ix, s, t, N, _ = _strokes(P, l, a * 3.4)
            if not len(ix): continue
            t = np.clip(t, 0, 1); wb = np.array([noise.noise(V((x * 5 * max(1, l.L / .08), seed * 3.1, i * 7.7))) for x in np.linspace(0, 1, 33)]); s = s + wobble * 2 * a * np.interp(t, np.linspace(0, 1, 33), wb); ww = a * (1 - .4 * t); s = s * np.where((s > 0) == (i % 2 == 0), 1 + steep, 1 - .4 * steep); e = np.sin(math.pi * np.clip(t, .0, 1)) ** .7
            h = b * e * (np.exp(-abs(s / ww) ** 1.7) - .45 * np.exp(-((abs(s) - 1.6 * ww) / (.9 * ww)) ** 2)); k = h * h + 1e-12; D[ix] += N * (h * k)[:, None]; K[ix] += k          # where folds meet, the stronger one wins: Y shapes, not lumps
        D /= np.maximum(K, 1e-12)[:, None]; e = np.empty(len(q.data.edges) * 2, dtype=int); q.data.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); g = np.bincount(e.ravel(), minlength=len(P))[:, None] + 1
        for _ in range(2): S = D.copy(); np.add.at(S, e[:, 0], D[e[:, 1]]); np.add.at(S, e[:, 1], D[e[:, 0]]); D = S / g
        set_co(q, P + D)
    if not L: return o
    if hi: return later(o, run)
    run(o); return o
def carve(o, strokes, seed=1):
    """Muscle and scar lines on skin: strokes = [(points, width, height), ...], + ridge, - groove, along the surface normal, tapered over the first and last 15 percent. One point = a round dab."""
    for pts, w, amp in strokes:
        P, n = co(o), normals(o); D = np.zeros(len(P))
        if len(pts) == 1: d = np.linalg.norm(P - _arr(pts)[0], axis=1); D = amp * np.exp(-(d / w) ** 2)
        else:
            l = line(o, spline(pts, 24) if 2 < len(pts) < 9 else pts); ix, s, t, N, a = _strokes(P, l, w * 2.6)
            if len(ix): over = np.maximum(-t, t - 1).clip(0) * l.L; k = np.clip(np.minimum(t, 1 - t) / .15, 0, 1); D[ix] = amp * np.exp(-((s * s + over * over) / (w * w))) * np.maximum(k * k * (3 - 2 * k), 0) * ((n[ix] * N).sum(1) > .2)
        set_co(o, P + n * D[:, None])
    return o
def _limb(o, a, b, inner):
    """Maps (distance along a limb from joint a, angle from its inner side) to the outer cloth surface."""
    a, b = np.array(tuple(a), dtype=float), np.array(tuple(b), dtype=float); x = _unit(b - a); f = np.array(tuple(inner), dtype=float); f = _unit(f - x * (f @ x)); g = np.cross(x, f); k = skin_of(o)
    def at(s, ang, ax=x, c0=a):
        c = c0 + ax * s; d = f * math.cos(ang) + g * math.sin(ang); best = None; q = c.copy(); r = 0
        for _ in range(4):
            h = k.b.ray_cast(q.tolist(), d.tolist(), .16 - r if best is None else .016)
            if h[0] is None: break
            best = np.array(tuple(h[0])); q = best + d * .0004; r = np.linalg.norm(q - c)
        return V(best) if best is not None else None
    return at
def fold_lines(o, J, zone, side=1, n=None, w=.011, d=.008, seed=0, at=None):
    """Lines where cloth really folds, for creases(): [(points, w, d), ...]. zone: elbow, knee, ankle, wrist (stacked rolls), crotch, waist, armpit, thigh, blade. at: z of the waistband, or share along the shin/forearm of the lowest roll."""
    R = random.Random(sum(map(ord, zone)) * 31 + (17 if side > 0 else 0) + seed * 101); v = lambda k: V((J[k][0] * side, J[k][1], J[k][2])); j = lambda a: 1 + R.uniform(-a, a); out = []
    def arc(f, s0, mid, half, tilt, conv, k=9, **kw): return [q for q in (f(s0 * (1 - conv * abs(t)) + tilt * t, mid + half * t, **kw) for t in np.linspace(-1, 1, k)) if q is not None]
    if zone in ('elbow', 'knee'):
        el = zone == 'elbow'; A, B, C = (v('shoulder'), v('elbow'), v('wrist')) if el else (v('hip'), v('knee'), v('ankle')); inn = (0, -1, 0) if el else (0, 1, 0); up, lo = _limb(o, B, A, inn), _limb(o, B, C, inn); n = n or (4 if el else 5); pitch = w * 2.5
        f = lambda s, a: lo(s, a) if s >= 0 else up(-s, -a)
        for i in range(n): s0 = (i - (n - 1) / 2) * pitch * j(.25); out.append((arc(f, s0, R.uniform(-.35, .35), R.uniform(.9, 1.45), pitch * R.uniform(-.55, .55), .45), w * j(.2), d * j(.25) * (1.1 - .25 * abs(i - (n - 1) / 2))))
        for i in range(2): out.append((arc(f, (-1, 1)[i] * pitch * .7, math.pi + R.uniform(-.4, .4), .7, pitch * (.9 if i else -.9), 0), w * .8, d * .45))
    elif zone in ('ankle', 'wrist'):
        A, B = (v('knee'), v('ankle')) if zone == 'ankle' else (v('elbow'), v('wrist')); f = _limb(o, A, B, (0, -1, 0)); L = (B - A).length; n = n or 3; s0 = L * (at if at is not None else (.9 if zone == 'ankle' else .86)); a0 = R.uniform(0, 6)
        for i in range(n): out.append((arc(f, s0 - i * w * 2.3 * j(.15), a0 + i * 2.2, R.uniform(1.5, 2.3), w * R.uniform(-1, 1), 0, 15), w * j(.15), d * 1.15 * (1 - .18 * i)))
    elif zone == 'thigh':
        f = _limb(o, v('hip'), v('knee'), (side, 0, 0)); n = n or 3
        for i in range(n): a = (i - (n - 1) / 2) * .55 + R.uniform(-.12, .12); s1 = R.uniform(.05, .12); out.append(([q for q in (f(s, a + .25 * (s - s1) / .25) for s in np.linspace(s1, s1 + R.uniform(.2, .28), 9)) if q is not None], w * 1.5, d * .8))
    else:
        K = J['hip'][2]; sx = J['shoulder'][0]; sz = J['shoulder'][2]; pl = []
        if zone == 'crotch':
            n = n or 4
            for view, m, k in (('front', n, 1), ('back', max(2, n - 1), .8)):
                for i in range(m): a = (2 + 62 * (i + .5) / m + R.uniform(-9, 9)) * D2R; L = R.uniform(.055, .12) * (1.15 - .4 * i / m); x0 = .008 + .007 * i + R.uniform(0, .02); z0 = K - .055 + .009 * i + R.uniform(-.012, .008); pl.append((view, [(side * (x0 + L * t * math.cos(a)), z0 + L * t * math.sin(a) + .010 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)], w * j(.15), d * k * j(.25)))
        elif zone == 'waist':
            z0 = at if at is not None else K + .075; n = n or 5
            for i in range(n): view = 'front' if i % 2 == 0 else 'back'; x = .018 + .115 * (i + .5) / n * j(.2); L = R.uniform(.05, .095); pl.append((view, [(side * (x + .012 * t * (1 if i % 3 else -1)), z0 - L * t) for t in np.linspace(0, 1, 6)], w * .75, d * .8 * j(.25)))
        elif zone == 'armpit':
            n = n or 3
            for view, m, k in (('front', n, 1), ('back', max(1, n - 1), .8)):
                for i in range(m): a = (200 + 38 * i + R.uniform(-7, 7)) * D2R; L = R.uniform(.08, .135) * (1 - .12 * i); x0, z0 = sx - .038, sz - .045 - .010 * i; pl.append((view, [(side * (x0 + L * t * math.cos(a)), z0 + L * t * math.sin(a) - .008 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 7)], w * j(.15), d * .75 * k * j(.25)))
        elif zone == 'blade': pl.append(('back', [(side * (sx - .03 - .09 * t), sz - .05 - .10 * t - .015 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 8)], w * 1.3, d * .6))
        else: raise Exception('no such fold zone: ' + zone)
        out = [(lay(o, p, view, .01), a, b) for view, p, a, b in pl]
    return [(p, a, b) for p, a, b in out if len(p) > 2]
def _branch(o, x, sg):
    """A smaller fold leaving a big one at 35 degrees: the Y of crisp cloth."""
    p, w, d = x; l = line(o, spline(p, 24) if len(p) < 9 else p); i = int(len(l.P) * .42); n = .38 * l.L; t = l.T[i] * .82 + l.B[i] * .57 * sg
    return ([V(l.P[i] + t * n * k) for k in np.linspace(.04, 1, 7)], w * .7, d * .65) if n > .02 else None
def folds(o, J, zones, cloth='gi', sides=(1, -1), k=1., seed=0, at=None, body=None, gap=.003, fine=True):
    """Believable folds where this cloth bends and pulls, different left and right, in the silhouette and the maps, plus fine creases in the maps only. folds(pants, J, 'waist crotch knee ankle', 'gi', body=body). cloth: a row of CLOTH."""
    w, d = CLOTH[cloth]; d *= k; L = []
    for z in zones.split():
        for s in sides: L += fold_lines(o, J, z, s, None, w, d, seed, at)
    if cloth in ('gi', 'canvas', 'ripstop', 'satin'): L += [q for i, x in enumerate(L) if i % 2 == 0 for q in [_branch(o, x, 1 if i % 4 else -1)] if q]
    if cloth == 'leather': return creases(o, L, w, d, hi=True, seed=seed + 1)
    F = []
    if fine:                                                                # small creases riding beside the big ones, baked only
        for i, (p, a, b) in enumerate(L):
            if i % 2 == 0 and b > .003: m = len(p); q = p[m // 5: m - m // 5]; F.append(([V(x) + V((0, 0, a * (1.9 if i % 4 else -1.9))) for x in q], a * .35, b * .22))
    creases(o, L, w, d, seed=seed + 1)
    if body: push_out(o, body, gap)
    if F: creases(o, F, hi=True, seed=seed + 5)
    return o
def tension(o, a, b=None, n=4, L=.10, spread=50., w=.008, d=.005, hi=False, seed=0):
    """Pull folds from an anchor (button, knot, strap, armpit): a fan of n lines L long towards b, or slack folds running from a to b when b is farther than L."""
    R = random.Random(seed + 5); c, N = [x[0] for x in skin_of(o).near(_arr([a]))]; t = np.array(tuple(b), dtype=float) - c if b is not None else np.array((0, 0, -1.)); far = np.linalg.norm(t) if b is not None else 0; t = _unit(t - N * (t @ N)); u = np.cross(N, t); out = []
    for i in range(n):
        k = (i - (n - 1) / 2) / max(1, n - 1)
        if far > L: out.append(([V(c + t * far * s + u * (k * w * 6 * (1 - .5 * abs(2 * s - 1)) + math.sin(math.pi * s) * w * R.uniform(-.6, .6))) for s in np.linspace(.04, .96, 9)], w * (1 + R.uniform(-.2, .2)), d * (1 - .5 * abs(k))))
        else: q = (k * spread + R.uniform(-.12, .12) * spread / n) * D2R; dr = t * math.cos(q) + u * math.sin(q); l = L * R.uniform(.7, 1.15); out.append(([V(c + dr * (.012 + l * s) + u * k * .01 * s * s) for s in np.linspace(0, 1, 7)], w * (1 + R.uniform(-.2, .2)), d * (1 + R.uniform(-.25, .25))))
    return creases(o, out, w, d, hi=hi, seed=seed + 2)
def drape(o, n=10, d=.014, top=None, bottom=None, c=(0, 0), seed=0, sharp=.7, arc=None, fan=0.):
    """Long hanging folds on a cloak, skirt or open jacket: n uneven falls round the centre c, growing from z=top (flat) to z=bottom (d deep), with second folds joining halfway. arc=(a0, a1) limits it to angles in degrees (0 = +X, 90 = back)."""
    P = co(o); z1 = P[:, 2].max() if top is None else top; z0 = P[:, 2].min() if bottom is None else bottom; x, y = P[:, 0] - c[0], P[:, 1] - c[1]; r = np.hypot(x, y); a = np.arctan2(y, x); t = np.clip((z1 - P[:, 2]) / max(z1 - z0, 1e-6), 0, 1); rn = np.random.RandomState(seed + 9); kn = np.append(np.cumsum(.6 + .8 * rn.rand(n)), 0); kn = np.concatenate([[0], kn[:-1] / kn[-2]]); u = (a + math.pi) / (2 * math.pi) + fan * .02 * np.sin(t * 5 + seed); ph = np.interp(u % 1, kn, np.arange(n + 1)); am = np.append(.65 + .7 * rn.rand(n), 0); am[-1] = am[0]; A = np.interp(ph, np.arange(n + 1), am)
    s = abs(np.cos(math.pi * ph)) ** sharp * 2 - 1; s2 = abs(np.cos(math.pi * (ph * 2 + .3))) ** sharp * 2 - 1; h = d * A * (s * smoothstep(0, .75, t) + .32 * s2 * smoothstep(.45, 1, t))
    if arc: k = (np.degrees(a) - arc[0]) % 360; L = (arc[1] - arc[0]) % 360 or 360; h = h * np.where(k <= L, smoothstep(0, 12, np.minimum(k, L - k)), 0)
    P[:, 0] += x / np.maximum(r, 1e-6) * h; P[:, 1] += y / np.maximum(r, 1e-6) * h; set_co(o, P); return o
def wrinkle(o, amp=.0012, size=.02, where=None, stretch=(1, 1, 1), hi=True, seed=0):
    """Fine crumple all over, baked only: amp high, `size` from crease to crease. where(p) -> 0..1 share (near belts, joints). stretch > 1 along an axis makes creases run across it."""
    def run(q):
        P, n = co(q), normals(q); k = np.array(stretch) / size * .6; h = np.zeros(len(P))
        for i, p in enumerate((P * k + seed * 13.7).tolist()):
            g = 1. if where is None else float(where(V(P[i])))
            if g > .01: h[i] = g * (1 - 2.6 * abs(noise.noise(p)) - .9 * abs(noise.noise((p[0] * 2.1, p[1] * 2.1, p[2] * 2.1))))
        set_co(q, P + n * (h * amp)[:, None])
    return later(o, run) if hi else (run(o), o)[1]

# ---------------------------------------------------------------- what nobody can ever see: removed before the atlas and the triangles are shared out
def _bend():
    """World movement of every bone in a few extreme test poses: rest, high kicks, straddle with arms up, crouch in guard, twist; loose chains swing every way."""
    rig = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
    if not rig: return [None]
    body = re.compile(r'^(hips|spine|chest|neck|head|clav|uarm|farm|hand|thigh|shin|foot|toe|f\d\d|bicep|pec)(\.|$)'); R = lambda x, y, z: Euler((x * D2R, y * D2R, z * D2R)).to_matrix(); out = [None]
    def kick(a, b): return {'thigh.' + a: R(-115, 0, 0), 'thigh.' + b: R(20, 0, 0), 'spine': R(18, 0, 15), 'uarm.L': R(-60, -35, 0), 'uarm.R': R(-60, 35, 0), 'farm.L': R(-70, 0, 0), 'farm.R': R(-70, 0, 0), 'neck': R(0, 0, 30)}
    for i, pose in enumerate((kick('L', 'R'), kick('R', 'L'),
                {'thigh.L': R(0, -55, 0), 'thigh.R': R(0, 55, 0), 'uarm.L': R(0, -130, 0), 'uarm.R': R(0, 130, 0), 'neck': R(25, 0, 0), 'foot.L': R(30, 0, 0), 'foot.R': R(30, 0, 0)},
                {'thigh.L': R(-85, -15, 0), 'thigh.R': R(-85, 15, 0), 'shin.L': R(115, 0, 0), 'shin.R': R(115, 0, 0), 'spine': R(30, 0, 0), 'farm.L': R(-125, 0, 0), 'farm.R': R(-125, 0, 0), 'neck': R(-30, 0, 0)},
                {'thigh.L': R(40, 0, 0), 'thigh.R': R(-40, 0, 0), 'spine': R(-25, 0, 35), 'uarm.L': R(70, -25, 0), 'uarm.R': R(70, 25, 0), 'neck': R(0, 0, -40)})):
        M = {}
        for b in rig.data.bones:                                                # parents come first in an armature
            r = pose.get(b.name) or (None if body.match(b.name) else R(*((-45, 0, 0), (0, 45, 0), (45, 0, 0), (0, -45, 0), (-35, 35, 0))[i]) if b.parent and body.match(b.parent.name) else None); h = b.head_local; m = Matrix.Translation(h) @ r.to_4x4() @ Matrix.Translation(-h) if r else Matrix(); M[b.name] = (M[b.parent.name] if b.parent else Matrix()) @ m
        out.append(M)
    return out
def _posed(o, M, P, w):
    """Vertex positions in a pose; w: (vertex, group, weight) lists of the part."""
    if M is None or not o.vertex_groups: return P
    v, k, w = w; g = np.array([np.array(M.get(x.name) or Matrix()) for x in o.vertex_groups]); t = np.bincount(v, w, len(P)); Q = (np.einsum('nij,nj->ni', g[k][:, :3, :3], P[v]) + g[k][:, :3, 3]) * w[:, None]; S = np.stack([np.bincount(v, Q[:, i], len(P)) for i in range(3)], 1); return np.where(t[:, None] > 1e-6, S / np.maximum(t, 1e-6)[:, None], P)
def _vn(P, T):
    c = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); return _unit(np.stack([np.bincount(T.ravel(), np.repeat(c[:, i], 3), len(P)) for i in range(3)], 1))
NOCULL = re.compile(r'^(hand|f\d\d|eye|lid|brow|mouth|jaw|ear)')
def cull_hidden(parts, rays=26, dist=1.5, lip=.04, cell=.015):
    """Deletes cloth nobody can see in any pose (insides of trousers, doubled walls, what lies under a belt), leaving a lip of `lip` metres. Tested from points 15 mm apart, at rest and in five extreme poses; only surfaces that face the viewer hide anything. Kept whole: o['nocull'] = 1, special-shader parts, skin, hair, and everything that moves with hands, eyes, brows or mouth. CULL=0 in the environment switches it off."""
    import time; t0 = time.time(); before = sum(len(o.data.polygons) for o in parts); work = []; ga = math.pi * (3 - 5 ** .5); D = []
    for i in range(rays): z = 1 - (i + .5) / rays * .97; r = math.sqrt(1 - z * z); D.append((math.cos(ga * i) * r, math.sin(ga * i) * r, z))
    D = np.array(D); G = {}
    bake.right_way_out([o for o in parts if not bake.raw(o)], parts)            # flat strips sewn on inside out would count as hidden
    for o in parts:
        outward(o); me = o.data; me.calc_loop_triangles(); t = np.empty(len(me.loop_triangles) * 3, dtype=np.int32); me.loop_triangles.foreach_get('vertices', t); n = np.fromiter((len(v.groups) for v in me.vertices), int, len(me.vertices)); f = np.fromiter((x for v in me.vertices for g in v.groups for x in (g.group, g.weight)), float).reshape(-1, 2); G[o.name] = (co(o), t.reshape(-1, 3), (np.repeat(np.arange(len(n)), n), f[:, 0].astype(int), f[:, 1]))
        if o.get('nocull') or bake.raw(o) or len(o.data.polygons) < 60 or bake.surf(o.data.materials[0]) in ('skin', 'flesh', 'hide', 'hair', 'glass') or o.data.materials[0].name.startswith('face_'): continue
        P, n = co(o), normals(o); skip = {g.index for g in o.vertex_groups if NOCULL.match(g.name)}; held = np.zeros(len(P), dtype=bool)
        if skip: v, k, x = G[o.name][2]; held = np.bincount(v, x * np.isin(k, list(skip)), len(P)) > .3
        key = np.c_[np.floor(P / cell), np.round(n * 1.2)].astype(np.int64); _, rep = np.unique(key, axis=0, return_index=True); rep = rep[~held[rep]]; work.append([o, P, held, rep])   # one tested point per cell and facing
    poses = _bend()
    for M in poses:
        Vs, Fs, pose, b = [], [], {}, 0
        for o in parts:
            Q = _posed(o, M, G[o.name][0], G[o.name][2]); pose[o.name] = Q
            if bake.surf(o.data.materials[0]) in ('flame', 'glow', 'holo', 'crystal', 'void') or any(g.name.startswith(('lid', 'eye')) for g in o.vertex_groups): continue                 # see-through or blinking: hides nothing
            Vs.append(Q); Fs.append(G[o.name][1] + b); b += len(Q)
        bv = BVHTree.FromPolygons(np.vstack(Vs).tolist(), np.vstack(Fs).tolist(), all_triangles=True); ray = bv.ray_cast
        for w in work:
            o, P, held, rep = w
            if not len(rep): continue
            Q = pose[o.name]; n = normals(o)[rep] if M is None else _vn(Q, G[o.name][1])[rep]; u = _unit(np.cross(n, np.where(abs(n[:, 2:]) < .9, [[0, 0, 1.]], [[1., 0, 0]]))); v = np.cross(n, u); seen = np.zeros(len(rep), dtype=bool); C = (Q[rep] + n * .0015).tolist(); A = D[None, :, :1] * u[:, None] + D[None, :, 1:2] * v[:, None] + D[None, :, 2:] * n[:, None]
            for i, (c, ds) in enumerate(zip(C, A.tolist())):
                free = 0
                for d in ds:
                    p = c; left = dist; dv = V(d); out = False
                    for _ in range(12):
                        h = ray(p, d, left)
                        if h[0] is None: out = True; break
                        if h[1].dot(dv) > 0: break                              # a front face seen by the camera: blocked
                        p = h[0] + dv * 2e-4; left -= h[3] + 2e-4                # back faces are not drawn: look on
                        if left <= 0: out = True; break
                    free += out
                    if free > 1: seen[i] = True; break
            if M is not None and seen.any() and len(rep) > 200:                                      # a single point seen through a crack where two layers of cloth cross is not an opening
                k = cKDTree(Q[rep[seen]]); m = np.array([len(x) for x in k.query_ball_point(Q[rep[seen]], cell * 2.2)]); j = np.where(seen)[0]; seen[j[m < 3]] = False
            held[rep[seen]] = True; w[3] = rep[~seen]
    for o, P, held, rep in work:
        if not len(rep): continue
        me = o.data; e = np.empty(len(me.edges) * 2, dtype=int); me.edges.foreach_get('vertices', e); e = e.reshape(-1, 2); L = np.linalg.norm(P[e[:, 0]] - P[e[:, 1]], axis=1); key = np.c_[np.floor(P / cell), np.round(normals(o) * 1.2)].astype(np.int64); _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); ok = np.zeros(inv.max() + 1, dtype=bool); ok[inv[held]] = True; g = np.where(ok[inv], 0., 9.)
        for _ in range(400):                                                    # distance along the cloth from anything visible
            a = g.copy(); np.minimum.at(g, e[:, 0], a[e[:, 1]] + L); np.minimum.at(g, e[:, 1], a[e[:, 0]] + L)
            if (a - g).max() < 1e-7 or g[g < a].min() > lip: break
        gone = g > lip
        if gone.any():
            bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); f = [f for f in bm.faces if all(gone[v.index] for v in f.verts)]
            if len(f) < len(bm.faces): bmesh.ops.delete(bm, geom=f, context='FACES'); bm.to_mesh(me); me.update()
            bm.free()
    print('culled', before, '->', sum(len(o.data.polygons) for o in parts), 'faces in', round(time.time() - t0), 's')
    return parts

# ---------------------------------------------------------------- full-detail twins with their extras
def _reseat(q, old, new):
    """Lets extras follow when twin-only sculpting moved the cloth under them."""
    P = co(q); _, i, inv = np.unique(np.round(P / .002).astype(np.int64), axis=0, return_index=True, return_inverse=True); H, N = old.near(P[i]); S = np.zeros(len(i))
    for k, (h, n) in enumerate(zip(H, N)):
        for s in (1, -1):
            r = new.b.ray_cast((h + n * .010 * s).tolist(), (-n * s).tolist(), .020)
            if r[0] is not None: S[k] = .010 * s - r[3] * s; break
    set_co(q, P + N[inv.ravel()] * S[inv.ravel()][:, None])
def twin(o):
    """The full-detail copy of a part that bake.py casts onto it: o['hi'] if the builder set one, else a copy; then later() sculpting. Extras get the host's look where they asked for it and stay named in o['ex'], where bake.py picks them up."""
    q = bpy.data.objects.get(o.get('hi', '')) or dup(o, 'hi_' + o.name); q.hide_set(False); ex = [x for x in (bpy.data.objects.get(n) for n in o.get('ex', '').split('|') if n) if x]; old = new = None
    if o.get('ops'):
        if ex: old = Skin(q)
        for k in o['ops'].split('|'): _OPS[k](q)
        if ex: new = Skin(q)
    mine = []
    for x in ex:
        y = dup(x, 'ex_' + o.name)
        if y.get('host'):
            at = y.data.color_attributes['Col']; c = np.empty(len(y.data.vertices) * 4); at.data.foreach_get('color', c); c = c.reshape(-1, 4); _host(o, y, c); at.data.foreach_set('color', c.ravel()); y.data.materials.clear(); y.data.materials.append(o.data.materials[0])
        if new: _reseat(y, old, new)
        mine.append(y)
    if 'sink' in q.data.attributes: at = q.data.attributes['sink']; v = np.empty(len(at.data)); at.data.foreach_get('value', v); set_co(q, co(q) - normals(q) * v[:, None]); o.data.attributes.remove(o.data.attributes['sink'])
    o['ex'] = ''; extra(o, *mine); q.hide_render = True; q.hide_set(True); o['hi'] = q.name; return q
# ================================================================ end of the tailoring kit
