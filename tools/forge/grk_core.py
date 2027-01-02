"""What is inside Grokium's clothes: one closed dark body from the wrists and ankles to the neck, a little slimmer than he is and carried by the same bones, so that no gap between collar, coat,
trousers and boots ever shows the sky behind him."""
from grk_tools import *
from grk_coat import arm_only
def build(x):
    b, J = x.body, x.J; an, el, wr = V(J['ankle']), V(J['elbow']), V(J['wrist']); fx = (wr - el).normalized(); end = (wr - el).length - .030
    def keep(c, n, f):
        if c.z > 1.525: return False
        a = V((abs(c.x), c.y, c.z)); return not (a.x > .215 and c.z > .6 and (a - el).dot(fx) > end) and not (c.z < .060 or (c.z < .16 and c.y < an.y - .055))
    o = shell(b, keep, lambda c: -.009 - .010 * float(smoothstep(.99, 1.06, c.z) * smoothstep(1.37, 1.33, c.z) * smoothstep(.215, .190, abs(c.x))), 'core', 0); P = co(o); z = P[:, 2]
    def within(P, m, c, r): d = P[m, :2] - c[m]; l = np.linalg.norm(d, axis=1); P[m, :2] = c[m] + d * np.minimum(1, r[m] / np.maximum(l, 1e-6))[:, None]
    c = np.stack([0 * z, np.interp(z, [1.375, 1.43, 1.52], [.032, .026, .012])], 1); within(P, z > 1.40, c, np.interp(z, [1.40, 1.425, 1.445, 1.47, 1.53], [.5, .16, .092, .048, .044]))     # inside the ribbed neck
    d = P[:, :2] - c; fr = smoothstep(.15, .75, -d[:, 1] / np.maximum(np.linalg.norm(d, axis=1), 1e-6)); within(P, (z > 1.37) & (fr > 0), c, np.interp(z, [1.37, 1.40, 1.425, 1.53], [.11, .070, .048, .044]) / np.maximum(fr, .05))     # and behind the tiles on the chest
    c = np.stack([np.sign(P[:, 0]) * an.x, 0 * z + an.y], 1); within(P, z < .20, c, np.interp(z, [.06, .16, .20], [.036, .040, .060])); set_co(o, P)                                          # inside the boot
    bm = bmesh.new(); bm.from_mesh(o.data); n = len(bm.faces); bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); print('note core', n, 'faces, caps', len(bm.faces) - n, 'open edges', sum(e.is_boundary for e in bm.edges)); bm.to_mesh(o.data); bm.free(); o.data.shade_smooth()
    copy_weights(b, o, 3); nw, W = weights_of(o); set_weights(o, nw, arm_only(x, co(o), nw, W, normals(o)), smooth=1); dye(o, x.M['lining'], '#17191C', .15, 20); o['tris'] = 3000; o['texel'] = .35; o['nocull'] = 1; out = [o]
    for s in (1, -1):                                                          # a dome in the end of each cuff, for a hand bent hard
        e, w = [V((q.x * s, q.y, q.z)) for q in (el, wr)]; d = (w - e).normalized(); q = turned('cuffplug', [(.030, -.045), (.0355, -.030), (.0355, -.008), (.025, .001), (.0003, .005)], 12, Matrix.Translation(w) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); dye(q, x.M['lining'], '#17191C'); rigid(q, 'farm.' + 'RL'[s > 0]); q['texel'] = .35; q['nocull'] = 1; out.append(q)
    for s in (1, -1):                                                          # a ball in each ankle, between shin wrap and boot
        k, w = [V((J[q][0] * s, J[q][1], J[q][2])) for q in ('knee', 'ankle')]; d = (k - w).normalized(); q = turned('ankleball', [(.0003, -.040), (.026, -.032), (.040, -.008), (.041, .025), (.040, .070), (.030, .105)], 12, Matrix.Translation(w) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()); dye(q, x.M['lining'], '#17191C'); rigid(q, 'shin.' + 'RL'[s > 0]); q['texel'] = .35; q['nocull'] = 1; out.append(q)
    a = np.linspace(46, 314, 19) * D2R; sn, cs = np.sin(a), np.cos(a); R = [np.stack([sn * (.099 + .012 * np.abs(sn)) * f + 0 * a, (.022 * f + .014 * (1 - f)) - cs * .087 * f, 0 * a + z0 + .004 * np.clip(-cs, 0, 1)], 1) for f, z0 in ((1., 1.428), (.78, 1.446), (.46, 1.462))]      # the floor of the collar, up to the neck
    for flip in (0, 1): q = grid('collarfloor', np.array([r - (0, 0, .002 * flip) for r in R]), False); ((normals(q)[:, 2].mean() < 0) != bool(flip)) and q.data.flip_normals(); dye(q, x.M['lining'], '#17191C'); t = np.repeat([0, .35, 1.], len(a)); set_weights(q, ['chest', 'neck'], np.stack([1 - .5 * t, .5 * t], 1)); q['texel'] = .35; q['nocull'] = 1; out.append(q)
    return out
