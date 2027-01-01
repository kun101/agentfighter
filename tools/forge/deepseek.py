"""Seekdeep, the Abyssal Titan: a giant muscular humpback whale in battered steel. Built from the owner's picture (work3d/tkref/seekdeep).
sd_kit: tools and the frame, sd_body: the shape of the skin, sd_skin: its relief, colours and weights, sd_head: eyes, teeth, lids, barnacles, sd_feet: feet, sd_arms: gauntlets, hands, chains, sd_gear: harness, belt, rope, trousers, leg armour."""
import sd_kit, sd_skin as K, sd_body as B, importlib
from sd_kit import *
PREVIEW_ONLY = ''; FINE = float(os.environ.get('FINE', .0045)); HIDE_TRIS = 15000
class Kit: pass
def materials():
    M = {'hide': material('main_hide', (1, 1, 1), .42), 'glow': material('eye_glow', (1, 1, 1)), 'steel': material('steel_metal', hexc('#7C8084'), .36, 1.)}; bake.SURFACES['main_hide'] = dict(noise=[], dip=.45, wear=.15); return M
def drop(o): set_co(o, co(o) - (0, 0, DROP)); return o
def hide(x):
    P, Q = B.mesh(FINE); hi = K.sculpt(quick('hide_hi', P, Q)); delete_faces(hi, lambda c, n, f: not (abs(c.x) > .42 and (V((abs(c.x), c.y, c.z)) - V(JT['wrist'])).dot(V(tuple(B.FA))) > -.01) and c.z > .84 or c.y > .2); col = K.look(co(hi), normals(hi))[0]; x.hi = hi
    low = dup(hi, 'hide'); mod(low, 'TRIANGULATE'); p = co(low); hd = B.skull(p); t = B.along(p); ez = np.linalg.norm(B.half(p) - B.EYE, axis=1); imp = np.clip(ss(.05, .0, hd) * (t < .7) * .45 + ss(.085, .03, ez) * .45 + .30 * (p[:, 1] > .48) * (p[:, 2] > 1.38), 0, 1); g = low.vertex_groups.new(name='w'); [g.add([int(i)], float(1 - .9 * v), 'REPLACE') for i, v in enumerate(imp)]
    mod(low, 'DECIMATE', ratio=HIDE_TRIS / len(low.data.polygons), vertex_group='w', vertex_group_factor=1.); low['tris'] = HIDE_TRIS + 500; low['nocull'] = 1; tint(hi, x.M['hide'], col); tint(low, x.M['hide'], (1, 1, 1)); low['hi'] = hi.name; K.weights(low, J, x.rig); print('hide', len(hi.data.polygons), '->', len(low.data.polygons))
    fc = np.empty(len(low.data.polygons) * 3); low.data.polygons.foreach_get('center', fc); fc = fc.reshape(-1, 3); h = B.skull(fc); tx = np.select([(h < .02) & (h > -.02), h < -.02, fc[:, 1] > .2, fc[:, 1] < .0], [2.6, .5, .9, 1.4], 1.); low.data.attributes.new('texel', 'FLOAT', 'FACE').data.foreach_set('value', tx); hi.hide_render = True; drop(hi); drop(low); return [low]
def context():
    reset(); x = Kit(); x.J = J; x.hand = big_fingers(); x.F = [[tuple(low(c)) for c in f] for f in x.hand[0]]; x.M = materials(); e = low(B.EYE); d = lambda *p: low(p); br = (B.EYE[0], B.EYE[1] - .005, B.EYE[2] + .032)
    x.belt = [dict(name='belt' + s, parent='hips', pts=[d(k * .045, -.215, .905), d(k * .060, -.235, .795), d(k * .062, -.235, .675)]) for s, k in (('L', 1), ('R', -1))]
    x.rig = build_rig(J, fingers=x.F, chains=[dict(name='tail', parent='hips', pts=[d(*p) for p in B.TAIL]), dict(name='jaw', parent='head', pts=[d(0, B.Y0 + .84 * B.HL, B.AZ - .035), d(0, B.Y0 + .84 * B.HL, B.AZ - .005)]), dict(name='belly', parent='spine', pts=[d(0, -.02, 1.03), d(0, -.20, 1.02)])] + x.belt
        + eye_bones({n + s: (k * p[0], p[1], p[2]) for s, k in (('L', 1), ('R', -1)) for n, p in (('eye', e), ('lid', e), ('brow', low(br)))}))
    for n in ('jaw', 'belly'): x.rig.data.bones[n + '0'].name = n                # no number: a bone with a number the game does not know would hang like cloth
    return x
def build(out, prev=None):
    x = context(); parts = []; only = PREVIEW_ONLY
    if only in ('', 'all', 'body', 'head'): parts += hide(x)
    for m in ('sd_head', 'sd_feet', 'sd_arms', 'sd_gear'):
        if only in ('', 'all', m[3:]) or (only == 'body' and m in ('sd_head', 'sd_feet')):
            try: parts += importlib.import_module(m).build(x)
            except ModuleNotFoundError as e: print('no module yet', m, e) if only else exec('raise')
    return finish(parts, x.rig, out)
