"""Clawdius' body: a heavy-boned fighter. Built from the sculpt, used as the form all clothes are cut on."""
from clw_kit import *
# muscle: (centre, reach) in mm on his left side, height in mm
BULK = [((205, 8, 1318), (48, 60, 62), 21), ((232, -22, 1215), (34, 34, 62), 9), ((238, 46, 1225), (34, 34, 70), 9), ((300, 4, 1030), (36, 44, 72), 9), ((95, -95, 1278), (78, 50, 54), 13), ((150, 70, 1230), (50, 60, 90), 15), ((160, -10, 1255), (40, 60, 80), 11), ((80, 50, 1400), (64, 56, 42), 15), ((120, -70, 760), (60, 70, 120), 12), ((165, 0, 760), (50, 70, 130), 8), ((110, 75, 800), (60, 50, 120), 8), ((150, 60, 340), (50, 45, 80), 8)]
def muscle(body):
    P, N = co(body), normals(body); q = P.copy(); q[:, 0] = abs(q[:, 0]); h = np.zeros(len(P))
    for c, k, a in BULK: h += np.exp(-(((q - np.array(c) / 1e3) / (np.array(k) / 1e3)) ** 2).sum(1)) * a / 1e3
    hand = smoothstep(.86, .84, P[:, 2]) * smoothstep(.30, .33, q[:, 0]); h += .0035 * smoothstep(1.46, 1.40, P[:, 2]) * (1 - hand); set_co(body, P + N * h[:, None]); smooth_mod(body, .3, 2)
def start(chains):
    reset(); [v.clear() for v in PL.MARKS.values()]; PL.PAINT.clear(); J = dict(J_MALE); body = load_body('male'); muscle(body); F = finger_joints(body, J); rig = build_rig(J, fingers=F, chains=chains); own = tuple(c['name'] for c in chains); auto_weights(body, rig, lambda b: not b.startswith(own)); K = SimpleNamespace(J=J, F=F, body=body, rig=rig, M=materials(), chains={c['name']: c for c in chains}); K.bvh = bvh_of(body)
    K.at = lambda k, s=1: V((J[k][0] * s, J[k][1], J[k][2])); return K
