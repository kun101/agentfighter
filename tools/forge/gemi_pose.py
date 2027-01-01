"""The stance and the camera of the picture, for Gemi's rest mesh. All picture points are pixels of ref_full.png (2688 x 1512).
solve(ctx) -> {bone: 4x4}; posed(o, D) -> vertices in the stance; project(P) -> pixels; trace = picture pixel -> place on his body at rest."""
import math, numpy as np
from mathutils import Vector as V, Matrix, Quaternion
RECT = {"head": [1196, 66, 296, 324], "chest": [1168, 310, 484, 403], "arm_left": [1426, 202, 454, 387], "arm_right": [994, 350, 296, 336], "belt_hips": [1062, 632, 605, 363], "legs": [926, 806, 994, 685], "boots": [926, 994, 994, 497], "body": [914, 54, 1076, 1438], "ribbons": [1464, 524, 538, 443], "twin": [780, 120, 806, 1197]}; RECT['full'] = [0, 0, 2688, 1512]; RECT['body'] = [914, 54, 1076, 1438]
FACE = {"rot": [[0.9635907382147952, -0.2632815128714522, 0.04664476612424067], [0.2646210026360122, 0.9140160345674275, -0.30749050963817853], [0.038322502404949964, 0.30863819195581493, 0.9504072034005572]], "at": [-0.005440543075522003, -0.06, 1.426079020785581], "ctr": [0.0, -0.06, 1.545], "marks": {"eo": [[0.0465, -0.118, 1.571], [0.0562, -0.1268, 1.5782]], "ei": [[0.0185, -0.129, 1.5695], [0.0208, -0.1328, 1.5718]], "eu": [[0.033, -0.134, 1.578], [0.0388, -0.1368, 1.5836]], "el": [[0.034, -0.133, 1.566], [0.0371, -0.1365, 1.5684]], "bi": [[0.012, -0.142, 1.588], [0.0142, -0.1442, 1.5834]], "bm": [[0.03, -0.139, 1.595], [0.0392, -0.1344, 1.5928]], "bo": [[0.052, -0.118, 1.592], [0.0627, -0.1197, 1.5954]], "al": [[0.019, -0.141, 1.534], [0.0176, -0.1492, 1.5321]], "mc": [[0.03, -0.137, 1.5015], [0.029, -0.139, 1.5002]], "lt": [[0.007, -0.154, 1.51], [0.0066, -0.1584, 1.5107]], "nb": [[0.0, -0.14, 1.574], [0.0, -0.1468, 1.5712]], "nt": [[0.0, -0.164, 1.541], [0.0, -0.1705, 1.5375]], "sn": [[0.0, -0.15, 1.526], [0.0, -0.1585, 1.5194]], "nu": [[0.0, -0.157, 1.531], [0.0, -0.1647, 1.5254]], "tl": [[0.0, -0.155, 1.508], [-0.0, -0.1593, 1.5087]], "ml": [[0.0, -0.15, 1.5025], [0.0, -0.1545, 1.5028]], "ll": [[0.0, -0.152, 1.4935], [0.0, -0.1565, 1.4931]], "cb": [[0.0, -0.135, 1.46], [0.0, -0.1388, 1.4579]], "cf": [[0.0, -0.145, 1.476], [-0.0, -0.1464, 1.4774]]}, "scale": 1.0518741375396496}          # the sculpt's face fitted to the picture: place of the head, and where every landmark has to go (sculpt, target)
K = 2688 / 2576; S = 772.; DIST = 4.4; FL = S * DIST; CX, CY = 1357., 756.; HC = .775                        # pixels per metre at his hips, camera distance, its axis in the picture and its height
def head_matrix(lift=.025):
    """Where facefit.py found the head in the picture: his rest head -> world."""
    f = FACE; return Matrix.Translation(f['at']) @ Matrix(f['rot']).to_4x4() @ Matrix.Translation(-V(f['ctr']) - V((0, 0, lift)))
def pix(P): P = np.asarray(P, float).reshape(-1, 3); w = P[:, 1] + DIST; return np.stack([CX + FL * P[:, 0] / w, CY - FL * (P[:, 2] - HC) / w], 1)
def ray(x, y): return V((0, -DIST, HC)), V(((x - CX) / FL, 1, -(y - CY) / FL))
def reach(head, L, x, y, near):
    """The point L away from `head` that lies under picture pixel (x, y): near = towards us."""
    o, d = ray(x, y); d = d.normalized(); q = o - head; b = q.dot(d); c = q.length_squared - L * L; D = b * b - c; t = -b if D < 0 else -b - math.sqrt(D) if near else -b + math.sqrt(D); p = o + d * t; return head + (p - head).normalized() * L
# where the joints are in the picture (pixels of the 2576 wide view, turned into ref pixels by K), and whether the far end comes towards us
PIX = dict(hips=(1306, 692), neck=(1296, 318), head=(1290, 262))
LIMB = {'uarm.R': ((1158, 582), False), 'farm.R': ((1060, 598), True), 'hand.R': ((1008, 572), True), 'uarm.L': ((1584, 486), True), 'farm.L': ((1670, 396), True), 'hand.L': ((1662, 322), True),
    'thigh.R': ((1012, 990), True), 'shin.R': ((1046, 1226), False), 'foot.R': ((965, 1290), True), 'thigh.L': ((1568, 1008), True), 'shin.L': ((1712, 1276), False), 'foot.L': ((1752, 1350), True)}
YAW = dict(hips=-16, spine=-20, chest=-26, neck=-4, head=24); ROLL = dict(hips=1, spine=2, chest=2, neck=8, head=4); PITCH = dict(hips=3, spine=2, chest=0, neck=8, head=3)   # degrees: + turns to his left, + leans to his right, + bends forward
TWIST = {'uarm.R': 0, 'farm.R': 60, 'hand.R': 90, 'uarm.L': 0, 'farm.L': -40, 'hand.L': 60, 'foot.R': 0, 'foot.L': 0}
CLAV = {'L': (0, 14), 'R': (0, 4)}
CURL = {'R': ((40, 50, 40), (75, 95, 60), (78, 98, 62), (80, 100, 62), (82, 100, 62)), 'L': ((10, 25, 25), (20, 40, 30), (25, 45, 30), (30, 50, 35), (40, 50, 35))}   # thumb first
def solve(x):
    B = x.rig.data.bones; R0 = {b.name: b.matrix_local.copy() for b in B}; H = {b.name: b.head_local.copy() for b in B}; T = {b.name: b.tail_local.copy() for b in B}; D = {}; q = lambda a, d: Quaternion(V(a), math.radians(d))
    def body(n): return (q((0, 0, 1), YAW[n]) @ q((0, 1, 0), -ROLL[n]) @ q((1, 0, 0), PITCH[n])).to_matrix()
    def setb(n, Q, at): D[n] = Matrix.Translation(at) @ Q.to_4x4() @ Matrix.Translation(-H[n])
    o, d = ray(PIX['hips'][0] * K, PIX['hips'][1] * K); setb('hips', body('hips'), o + d * DIST)
    for n in ('spine', 'chest', 'neck', 'head'): p = B[n].parent.name; setb(n, body(n), D[p] @ H[n])
    D['head'] = head_matrix()
    def aim(n, tgt, tw=0, par=None):
        p = B[n].parent.name; at = D[p] @ H[n]; rp = D[p].to_3x3(); d0 = (rp @ (T[n] - H[n])).normalized(); d1 = (tgt - at).normalized(); Q = d0.rotation_difference(d1).to_matrix() @ rp; setb(n, Quaternion(d1, math.radians(tw)).to_matrix() @ Q, at)
    for s in 'LR':
        sg = 1 if s == 'L' else -1; n = 'clav.' + s; at = D['chest'] @ H[n]; fw, up = CLAV[s]; setb(n, D['chest'].to_3x3() @ (q((0, 1, 0), -up * sg) @ q((0, 0, 1), -fw * sg)).to_matrix(), at)
        for k in ('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot'):
            n = f'{k}.{s}'; (px, py), near = LIMB[n]; at = D[B[n].parent.name] @ H[n]; aim(n, reach(at, (T[n] - H[n]).length, px * K, py * K, near), TWIST.get(n, 0))
        setb('toe.' + s, D['foot.' + s].to_3x3(), D['foot.' + s] @ H['toe.' + s])
        ax = (T['hand.' + s] - H['hand.' + s]).normalized(); kn = (H['f40.' + s] - H['f10.' + s]).normalized() if 'f40.' + s in H else V((0, 1, 0)); hinge = (kn - ax * kn.dot(ax)).normalized()
        palm = hinge.cross(ax); palm = palm if palm.dot(V((-sg, 0, 0))) > 0 else -palm
        for i, c in enumerate(CURL[s]):
            a = 0; R = D['hand.' + s].to_3x3()
            for j in range(3):
                n = f'f{i}{j}.{s}'; a += c[j]; fd = (T[n] - H[n]).normalized(); h = fd.cross(palm).normalized(); setb(n, R @ Quaternion(h, math.radians(a)).to_matrix(), D[B[n].parent.name] @ H[n])
    for b in B:                                                                 # chains and face bones ride along with their parent
        if b.name not in D: D[b.name] = D[b.parent.name].copy()
    return D
def posed(o, D):
    from core import weights_of, co
    nm, W = weights_of(o); P = co(o); W = W / np.maximum(W.sum(1, keepdims=True), 1e-9); Q = np.zeros_like(P); P1 = np.c_[P, np.ones(len(P))]
    for j, n in enumerate(nm):
        if n in D and W[:, j].any(): Q += W[:, j:j + 1] * (P1 @ np.array(D[n])[:3].T)
    return Q
