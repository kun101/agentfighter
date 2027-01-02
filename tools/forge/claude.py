"""Clawdius, the Radiant Shadow: a big kung fu fighter in a charcoal hood, face in shadow with amber eyes, a halo of forged copper blades on his back, rust linen vest and torn
skirts, hemp rope, leather-wound forearms, bronze shoulder plates, copper knees and shins. One module per region: clw_body, clw_head, clw_torso, clw_waist, clw_arms, clw_legs; shared tools and colours in clw_kit."""
from clw_kit import *
import importlib, traceback, os
def wardrobe(K, only=('torso', 'legs', 'waist', 'head', 'arms')):
    """Everything he wears, in the order in which one piece rests on another."""
    out = []; K.over = [bvh_of(K.body)]; lab = bool(os.environ.get('LAB'))
    def add(m, fn, *a):
        try: L = fn(*a)
        except Exception:
            if not lab: raise
            traceback.print_exc(); print('!! failed', fn.__name__); return []
        for o in L: o['mod'] = m
        out.extend(L); return L
    T, G, W, H, A = (importlib.import_module('clw_' + m) if m in only else None for m in ('torso', 'legs', 'waist', 'head', 'arms'))
    if T: add('torso', T.parts, K)
    if G: add('legs', G.trousers, K)
    if W: add('waist', W.parts, K)
    if H: add('head', H.head, K); add('head', H.mask, K); add('head', H.hood, K); add('head', H.scarf, K, K.over); add('head', H.halo, K)
    if T: add('torso', T.steel, K)
    if A: add('arms', A.parts, K)
    if G: add('legs', G.steel, K); add('legs', G.boots, K)
    A and A.padded(K, out); A and A.cuffed(K, out)
    for o in out: n = sum(len(p.vertices) - 2 for p in o.data.polygons); o['tris'] = min(n, int(o.get('tris') or n))
    return out
def tidy(parts):
    """Takes out needles and points the thinning left behind: a triangle without area cannot be laid flat."""
    import bmesh
    for o in parts:
        b = bmesh.new(); b.from_mesh(o.data); n = len(b.faces); far = [v for v in b.verts if not all(math.isfinite(x) and abs(x) < 3 for x in v.co)]
        if far: print('!! wild points', o.name, len(far)); bmesh.ops.delete(b, geom=far, context='VERTS')
        bmesh.ops.dissolve_degenerate(b, dist=2e-4, edges=b.edges[:]); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 3]); b.verts.index_update(); seen = set(); bad = []
        for f in b.faces:                                                      # needles and doubled faces break the unwrapping
            k = frozenset(v.index for v in f.verts); thin = 2 * f.calc_area() / max(e.calc_length() for e in f.edges) < 4e-5
            if thin or k in seen: bad.append(f)
            seen.add(k)
        if bad: bmesh.ops.delete(b, geom=bad, context='FACES')
        if o.data.materials[0].name in ('main_linen', 'dark_canvas', 'wrap_linen'):   # scraps of cloth that hang on nothing
            left = set(b.faces); drop = []
            while left:
                st = [left.pop()]; isl = [st[0]]
                while st:
                    for v in st.pop().verts:
                        for f in v.link_faces:
                            if f in left: left.remove(f); st.append(f); isl.append(f)
                if len(isl) <= 40: drop += isl; print('scrap', o.name, len(isl), tuple(round(x, 3) for x in isl[0].calc_center_median()))
            if drop: bmesh.ops.delete(b, geom=drop, context='FACES')
        loose = [v for v in b.verts if not v.link_faces]; bmesh.ops.delete(b, geom=loose, context='VERTS'); k = n - len(b.faces)
        if k: print('tidy', o.name, n, '->', len(b.faces))
        b.to_mesh(o.data); b.free(); o.data.update()
    return parts
def build(out, prev=None):
    import clw_body, clw_head, clw_waist, clw_arms, clw_legs
    K = clw_body.start(clw_head.chains() + clw_waist.chains() + clw_arms.chains(J_MALE) + clw_legs.chains(J_MALE)); parts = PL.merge(wardrobe(K)); print('parts', [(o.name, o['tris']) for o in parts]); budget(parts, 47600); tidy(parts); bake.POST = PL.post; bake_ao(parts, 32, .3)
    if prev: preview(prev, ((20, 1.0, 4.2, None), (-35, 1.35, 2.4, None), (165, 1.0, 4.2, None)), res=(620, 900), samples=8)
    return finish(parts, K.rig, out)
