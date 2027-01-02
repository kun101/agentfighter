"""What is inside Grokium's clothes: one closed dark body from the wrists and ankles to the neck, a little slimmer than he is and carried by the same bones, so that no gap between collar, coat,
trousers and boots ever shows the sky behind him."""
from grk_tools import *
def build(x):
    b, J = x.body, x.J; an, el, wr = V(J['ankle']), V(J['elbow']), V(J['wrist']); fx = (wr - el).normalized(); end = (wr - el).length - .030
    def keep(c, n, f):
        if c.z > 1.525: return False
        a = V((abs(c.x), c.y, c.z)); return not (a.x > .215 and c.z > .6 and (a - el).dot(fx) > end) and not (c.z < .060 or (c.z < .16 and c.y < an.y - .055))
    o = shell(b, keep, lambda c: -.009, 'core', 0); P = co(o); z = P[:, 2]
    def within(P, m, c, r): d = P[m, :2] - c[m]; l = np.linalg.norm(d, axis=1); P[m, :2] = c[m] + d * np.minimum(1, r[m] / np.maximum(l, 1e-6))[:, None]
    c = np.stack([0 * z, np.interp(z, [1.375, 1.43, 1.52], [.032, .026, .012])], 1); within(P, z > 1.40, c, np.interp(z, [1.40, 1.425, 1.445, 1.47, 1.53], [.5, .16, .092, .048, .044]))     # inside the ribbed neck
    c = np.stack([np.sign(P[:, 0]) * an.x, 0 * z + an.y], 1); within(P, z < .20, c, np.interp(z, [.06, .16, .20], [.034, .038, .060])); set_co(o, P)                                          # inside the boot
    bm = bmesh.new(); bm.from_mesh(o.data); n = len(bm.faces); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('note core', n, 'faces, caps', len(bm.faces) - n, 'open edges', sum(e.is_boundary for e in bm.edges)); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
    copy_weights(b, o, 3); dye(o, x.M['gi'], '#17191C', .15, 20); o['tris'] = 3000; o['texel'] = .35; o['nocull'] = 1; return [o]
