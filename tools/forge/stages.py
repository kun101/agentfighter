"""stages.py <key> <outdir> [spp] [width]: the nine arenas."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from stagekit import *

def library():
    """The reading room of an old library, late afternoon: oak cases under an iron gallery, tall leaded windows above it, an arch into a second hall, a worn runner under the duel. What is bright stays above the fighters' heads."""
    key = 'library'; G0, YW = 3.6, 11.5; U = R.uniform; seen = lambda X, Y: rect(X, Y, -7.9, 7.9, -1.72, 1.72, .012)
    floor('herringbone_parquet', 2.1, '#aca096', gloss=lambda X, Y: .42 - .2 * rect(X, Y, -99, 99, 1.9, 4.2, .6), mark='scuff', soak=1, stain=.3, sat=.8, relief=.004, cap=40, b=dict(name='poly_wool_herringbone', size=.7, tint='#b87672', gloss=0, where=seen, relief=.009, cap=20))
    for s in (-1, 1):                                                        # the runner: navy border between two dull gold lines, a woven key pattern, fringe at both ends
        line(-7.9, s * 1.415, 7.9, s * 1.415, .05, '#2c3446'); line(-7.9, s * 1.665, 7.9, s * 1.665, .05, '#2c3446'); line(-7.9, s * 1.71, 7.9, s * 1.71, .025, '#6e5a40'); line(-7.72, s * 1.37, 7.72, s * 1.37, .032, '#a58a5c'); line(s * 7.72, -1.37, s * 7.72, 1.37, .022, '#a58a5c'); line(s * 7.81, -1.39, s * 7.81, 1.39, .14, '#2c3446'); line(-7.5, s * 1.28, 7.5, s * 1.27, .018, '#a58a5c')
        for i in range(40):                                                  # a woven zigzag. Nothing may overlap: all floor marks lie in one plane
            a, b, c, lo_, hi_, t_ = -7.9 + i * .395, -7.9 + (i + .5) * .395, -7.9 + (i + 1) * .395, 1.44, 1.64, .035; P = [([(a, lo_), (b, hi_ - t_), (c, lo_)], '#2c3446'), ([(a, lo_ + t_), (b, hi_), (a, hi_)], '#2c3446'), ([(c, lo_ + t_), (c, hi_), (b, hi_)], '#2c3446'), ([(a, lo_), (b, hi_ - t_), (b, hi_), (a, lo_ + t_)], '#b09060'), ([(b, hi_ - t_), (c, lo_), (c, lo_ + t_), (b, hi_)], '#b09060')]
            for q, col in P: q = [(x, s * y) for x, y in q]; paint(q if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1])) > 0 else q[::-1], col)
        for i in range(58): y = -1.71 + i * .06; line(s * 7.9, y, s * (7.99 + U(0, .03)), y + U(-.012, .012), .022, '#9a8a6c')
    for i in range(-9, 10):                                                  # small woven flowers over the field, thinned by wear
        for j in (-1, 0, 1):
            x, y = (i + (j % 2) * .5) * .78, j * .74
            if abs(x) < 7.3 and j < 1: [line(x + q * .10, y + .19, x + q * .29, y + .55, .024, '#b27a68') for q in (-1, 1) if abs(x + q * .39) < 7.35]
            if abs(x) < 7.3: [paint([(x + math.cos(a) * r, y + math.sin(a) * r) for a, r in ((t, .04), (t + .5, .12), (t + .785, .165), (t + 1.07, .12), (t + 1.57, .04))], '#c08c70') for t in (0, 1.57, 3.14, 4.71)]; paint([(x + math.cos(t) * .03, y + math.sin(t) * .03) for t in np.linspace(0, 6.28, 7)[:-1]], '#a58a5c')
    # ---- materials
    oak, dark = tx('oak_veneer_03', 1.3, '#7c6450', gloss=(.38, .62)), tx('oak_veneer_03', 1.1, '#54443a', gloss=(.42, .68)); oakv, darkv = tx('oak_veneer_03', 1.3, '#7c6450', bump=.9, gloss=(.38, .62)), tx('oak_veneer_03', 1.1, '#54443a', bump=.9, gloss=(.42, .68))
    for m in (oakv, darkv): next(n for n in m.node_tree.nodes if n.type == 'MAPPING').inputs['Rotation'].default_value = (0, math.pi / 2, 0)       # upright grain for posts
    plas = grime(tx('plastered_wall', 3, '#77806f'), .35, drip=False); stone = grime(tx('plastered_wall', 2.2, '#a39c8c'), .45); gold, iron, brass = pm('gold', '#a07c40', .42, 1), pm('iron', '#20231f', .5, .6), pm('brass', '#b08c4c', .32, 1); paper = pm('paper', '#c2b69a', .85)
    PAL = ('#6a3430', '#35485c', '#40563f', '#7a6238', '#4c3a54', '#7c4c38', '#3c5050', '#9a8a6c', '#573038', '#3a3a42', '#6c5a48', '#8a7a5e'); pal = [pm(f'bk{i}', c, .62, vary=.45) for i, c in enumerate(PAL)]; opal = pm('opal', '#ffe2ba', .4, 0, 3.6); pal2 = [pm(f'bk{i}', '#%02x%02x%02x' % tuple(int(int(c[k:k + 2], 16) * .72) for k in (1, 3, 5)), .62) for i, c in enumerate(PAL)]
    def row(l, x0, x1, z, yb, dep, hm):
        """A shelf as people leave it: sets in one binding, odd single books, a gap, a pile lying flat."""
        x = x0
        while x < x1 - .03:
            r = R.random()
            if r < .07: x += U(.05, .24); continue
            if r < .13 and x1 - x > .4:
                w, zz = U(.24, .32), z
                for _ in range(R.randint(2, 5)):
                    t = U(.03, .06)
                    if zz + t > z + hm: break
                    qb(l, (w * U(.82, 1), dep * .8, t), (x + w / 2, yb - dep * .42, zz + t / 2), R.choice(pal)); zz += t
                x += w + .03; continue
            n = R.randint(4, 14) if r < .55 else R.randint(1, 3); w, h, d = U(.028, .062), hm * U(.66, .96), dep * U(.78, .94); m = R.choice(pal); g = R.random() < .55
            for i in range(n):
                if x + w > x1: break
                t = .1 if i == n - 1 and R.random() < .12 else 0; x += .02 if t else 0; qb(l, (w * .94, d, h), (x + w / 2, yb - d / 2, z + h / 2), pal2[pal.index(m)] if R.random() < .45 else m, -t)
                if g and not t: [qb(l, (w * .95, .004, .012), (x + w / 2, yb - d - .001, z + h * k), gold) for k in (.16, .74, .84)]
                x += w
    def case(l, cx, yb, w, z0, h, n, mid=True):
        """Bookcase with plinth, posts, cornice and brass label plates; yb = its back."""
        y = yb - .22; bx(l, (w, .03, h), (cx, yb - .015, z0 + h / 2), darkv); S = [-1, 1] + ([0] if mid and w > 2.2 else [])
        for s in S: x = cx + s * (w / 2 - .05); bx(l, (.11, .46, h - .2), (x, y, z0 + h / 2), oakv, bev=.012); [qb(l, (.018, .012, h - .75), (x + q, y - .235, z0 + h / 2 + .05), darkv) for q in (-.028, .028)]
        bx(l, (w + .12, .54, .2), (cx, y, z0 + .1), oak, bev=.02); bx(l, (w + .08, .52, .14), (cx, y, z0 + h - .17), oak, bev=.015); bx(l, (w + .22, .60, .07), (cx, y, z0 + h - .065), oak, bev=.02); bx(l, (w + .32, .66, .04), (cx, y, z0 + h - .01), dark, bev=.012); H = (h - .46) / n
        for i in range(n):
            z = z0 + .22 + i * H; bx(l, (w - .1, .40, .03), (cx, y + .01, z - .015), oak)
            for a, b in (((-w / 2 + .12, -.07), (.07, w / 2 - .12)) if len(S) > 2 else ((-w / 2 + .12, w / 2 - .12),)): row(l, cx + a, cx + b, z, yb - .04, .30, H - .05); qb(l, (.09, .006, .022), (cx + (a + b) / 2, y - .195, z - .015), brass)
    def panels(l, x0, x1, z0, z1, y, k=.62):
        """Oak wainscot: frame and raised fields."""
        n = max(1, round((x1 - x0) / k)); w = (x1 - x0) / n; bx(l, (x1 - x0, .04, z1 - z0), ((x0 + x1) / 2, y + .02, (z0 + z1) / 2), dark); Z = [z0 + .16, z0 + (z1 - z0) * .36, z1 - .12]
        for z in Z: bx(l, (x1 - x0, .035, .1), ((x0 + x1) / 2, y - .01, z), oak, bev=.008)
        for i in range(n + 1): qb(l, (.1, .034, z1 - z0), (x0 + i * w, y - .01, (z0 + z1) / 2), oakv)
        for i in range(n): [bx(l, (w - .2, .03, b - a - .2), (x0 + (i + .5) * w, y - .005, (a + b) / 2), oakv, bev=.014) for a, b in zip(Z, Z[1:])]
        bx(l, (x1 - x0, .09, .18), ((x0 + x1) / 2, y - .03, z0 + .09), oak, bev=.015)
    def canvas(l, cx, y, z, w, h, seed):
        """A dark oil landscape of our own in a gilt frame: hills, a river, evening clouds."""
        X, Y = np.meshgrid(np.linspace(0, w * 4, 300), np.linspace(0, h * 4, 200)); v = Y / (h * 4); c = np.array([.30, .22, .12]) * (1 - v[..., None]) + np.array([.07, .09, .10]) * v[..., None]; cl = vnoise(X * .5, Y * 1.6, 1.3, seed, 5); c = c * (.55 + .9 * cl[..., None])
        for i, (b, col) in enumerate(((.46, (.075, .078, .065)), (.36, (.045, .050, .034)), (.20, (.022, .024, .014)))): e = b + (vnoise(X, X * 0, 2.2 - i * .4, seed + 7 * i, 5) - .5) * .34; c = np.where((v < e)[..., None], np.array(col) * (.5 + vnoise(X, Y * 2, .5, seed + i, 4)[..., None]), c)
        rv = np.abs(X / (w * 4) - .55 - .16 * np.sin(v * 16)) < .015 + .10 * np.clip(.26 - v, 0, 1); c = np.where((rv & (v < .27))[..., None], c * .4 + np.array([.15, .12, .08]), c); c *= .75 + .5 * vnoise(X, Y, .09, seed + 3, 2)[..., None]; im = bpy.data.images.new('oil', 300, 200, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([c, np.ones_like(v)]).astype('f').ravel()); im.pack()
        m, t, b = nt(f'oil{seed}'); N, L = t.nodes.new, t.links.new; g, sp, mx, my, cb, it = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMapRange'), N('ShaderNodeMapRange'), N('ShaderNodeCombineXYZ'), N('ShaderNodeTexImage'); it.image = im; L(g.outputs['Position'], sp.inputs[0]); mx.inputs[1].default_value, mx.inputs[2].default_value, my.inputs[1].default_value, my.inputs[2].default_value = cx - w / 2, cx + w / 2, z - h / 2, z + h / 2; L(sp.outputs[0], mx.inputs[0]); L(sp.outputs[2], my.inputs[0]); L(mx.outputs[0], cb.inputs[0]); L(my.outputs[0], cb.inputs[1]); L(cb.outputs[0], it.inputs[0]); L(it.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .38
        add(l, setm(from_data('oil', [(cx - w / 2, y - .03, z - h / 2), (cx + w / 2, y - .03, z - h / 2), (cx + w / 2, y - .03, z + h / 2), (cx - w / 2, y - .03, z + h / 2)], [(0, 1, 2, 3)], False), m))
        for q, d, r in ((.09, .10, .03), (.02, .07, .012)): [bx(l, (w + 2 * q, d, .07), (cx, y - .05, z + s * (h / 2 + q - .01)), gold, bev=r) for s in (-1, 1)]; [bx(l, (.07, d, h + 2 * q), (cx + s * (w / 2 + q - .01), y - .05, z), gold, bev=r) for s in (-1, 1)]
    # ---- daylight in the glass: trees of a garden against a pale sky. Well below white, it only reads as bright beside the dark room
    m, t, b = nt('garden'); N, L = t.nodes.new, t.links.new; g, sp, n1, n2, zr, ad, th, mx, mu = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeTexNoise'), N('ShaderNodeTexNoise'), N('ShaderNodeMapRange'), N('ShaderNodeMath'), N('ShaderNodeMapRange'), N('ShaderNodeMix'), N('ShaderNodeMix'); n1.inputs['Scale'].default_value = .8; n1.inputs['Detail'].default_value = 10; n1.inputs['Roughness'].default_value = .66; n2.inputs['Scale'].default_value = .35; zr.inputs[1].default_value, zr.inputs[2].default_value, zr.inputs[3].default_value, zr.inputs[4].default_value = 4.2, 7.0, .44, -.16; th.inputs[1].default_value, th.inputs[2].default_value = .58, .70; L(g.outputs['Position'], sp.inputs[0]); L(g.outputs['Position'], n1.inputs['Vector']); L(g.outputs['Position'], n2.inputs['Vector']); L(sp.outputs[2], zr.inputs[0]); L(n1.outputs[0], ad.inputs[0]); L(zr.outputs[0], ad.inputs[1]); L(ad.outputs[0], th.inputs[0])
    for x in (mx, mu): x.data_type = 'RGBA'
    mu.inputs[6].default_value, mu.inputs[7].default_value = (.37, .31, .23, 1), (.24, .25, .25, 1); mx.inputs[7].default_value = (.055, .062, .045, 1); L(n2.outputs[0], mu.inputs[0]); L(mu.outputs[2], mx.inputs[6]); L(th.outputs[0], mx.inputs[0]); L(mx.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 2.1; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; day = m
    lead = pm('lead', '#1c1d1c', .6, .4)
    def window(x0, x1, cx, a=1.05, sill=4.38, sp_=6.0):
        n0 = len(LAY.get('wall', [])); arch_wall('wall', x0, x1, 8.8 - G0, cx, a, sill - G0, sp_ - G0, YW + .3, .6, plas, trim=stone, tr=.09); [o.data.transform(Matrix.Translation((0, 0, G0))) for o in LAY['wall'][n0:]]; top = lambda x: sp_ + math.sqrt(max(0, a * a - (x - cx) ** 2))
        for q in (-1, 1): bx('wall', (.09, .16, top(cx + q * a / 3) - sill), (cx + q * a / 3, YW + .25, (sill + top(cx + q * a / 3)) / 2), stone, bev=.02)
        for z in (5.2, sp_): bx('wall', (2 * a, .16, .09), (cx, YW + .25, z), stone, bev=.02)
        for i in range(1, 9): x = cx - a + i * a * 2 / 9; qb('wall', (.02, .02, top(x) - sill), (x, YW + .27, (sill + top(x)) / 2), lead)
        for i in range(1, 9): z = sill + i * .29; hw = a if z < sp_ else math.sqrt(max(0, a * a - (z - sp_) ** 2)); qb('wall', (2 * hw, .02, .02), (cx, YW + .27, z), lead)
        bx('wall', (2 * a + .4, .5, .1), (cx, YW - .02, sill - .05), stone, bev=.02); o = add('wall', setm(from_data('dayl', [(cx - a, YW + .5, sill), (cx + a, YW + .5, sill), (cx + a, YW + .5, sp_ + a), (cx - a, YW + .5, sp_ + a)], [(0, 1, 2, 3)], False), day)); o.visible_shadow = o.visible_diffuse = False
    def gallery(x0, x1, cols):
        """Iron gallery on thin columns: floor and ceiling belong to the wall, rail and fascia stand in front of the people up there."""
        c, w = (x0 + x1) / 2, x1 - x0; bx('wall', (w, 2.05, .1), (c, 10.52, G0 - .05), dark); bx('wall', (w, 2., .05), (c, 10.5, G0 - .18), plas); [bx('wall', (.1, 1.9, .14), (x0 + (i + .5) * w / int(w / 1.1), 10.5, G0 - .26), oak) for i in range(int(w / 1.1))]
        bx('gal', (w, .1, .34), (c, 9.5, G0 - .17), oak, bev=.015); bx('gal', (w, .16, .07), (c, 9.47, G0 + .01), oak, bev=.015); bx('gal', (w, .13, .05), (c, 9.48, G0 - .35), dark, bev=.012); [qb('gal', (.07, .07, .07), (x0 + (i + .5) * .2, 9.44, G0 - .06), dark) for i in range(int(w / .2))]; qb('gal', (w, .012, .018), (c, 9.445, G0 - .19), gold)
        rod('gal', [(x0, 9.5, G0 + 1.06), (x1, 9.5, G0 + 1.06)], .035, oak, 8); [qb('gal', (w, .03, .03), (c, 9.5, G0 + z), iron) for z in (.12, .93)]; n = int(w / .14)
        for i in range(n + 1):
            x = x0 + i * w / n; qb('gal', (.018, .018, .84), (x, 9.5, G0 + .52), iron)
            if i % 2: add('gal', setm(torus('sc', .045, .007, (x + w / n / 2, 9.5, G0 + .82), 12, 5, rot=(math.pi / 2, 0, 0)), iron))
        for x in cols: lathe('gal', [(.16, 0), (.16, .10), (.11, .16), (.10, .5), (.075, .58), (.062, 2.72), (.085, 2.77), (.07, 2.83), (.10, 2.97), (.15, 3.12), (.16, 3.25)], (x, 9.52, 0), iron, 18); lathe('gal', [(.082, 2.75), (.094, 2.77), (.082, 2.79)], (x, 9.52, 0), gold, 18); bx('gal', (.09, .09, 1.16), (x, 9.5, G0 + .58), iron, bev=.01); add('gal', setm(sphere('fi', .06, (x, 9.5, G0 + 1.2), 12, 8), gold))
    # ---- the long wall: cases, the arch, a panelled bay with the tall clock
    AX = -2.6; lo = ((-9.35, 3.2), (-6.35, 2.55), (1.45, 2.95), (6.75, 2.75), (9.65, 2.6))
    for cx, w in lo: case('wall', cx, YW, w, 0, 3.24, 7)
    arch_wall('wall', -5.05, -.1, G0, AX, 1.5, 0, 1.62, YW + .3, .6, dark, trim=oak, tr=.085); [bx('wall', (.34, .3, 1.7), (AX + s * 1.75, YW - .05, .85), oakv, bev=.02) for s in (-1, 1)]; [bx('wall', (.44, .38, .12), (AX + s * 1.75, YW - .06, z), oak, bev=.02) for s in (-1, 1) for z in (.06, 1.70)]; bx('wall', (.28, .34, .30), (AX, YW - .08, 3.16), oak, bev=.03); [panels('wall', a, b, 0, 3.24, YW - .01, .6) for a, b in ((-5.05, -4.52), (-.68, -.1))]
    bx('wall', (40, .2, G0), (20.0, YW + .12, G0 / 2), dark) if 0 else [bx('wall', (w, .2, G0), (x, YW + .12, G0 / 2), dark) for x, w in ((-8, 6), (5.5, 11.2))]; panels('wall', 3.1, 5.3, 0, 3.24, YW); put('wall', 'vintage_grandfather_clock_01', (4.2, YW - .28, 0), 2.45)
    for x in (3.45, 4.95): bx('wall', (.1, .05, .26), (x, YW - .06, 2.5), brass, bev=.01); rod('wall', [(x, YW - .08, 2.45), (x, YW - .2, 2.42), (x, YW - .24, 2.52)], .012, brass, 6); add('wall', setm(sphere('sc', .065, (x, YW - .24, 2.62), 14, 10), opal)); lamp((x, YW - .36, 2.64), 7, '#ffd9ac', .07)
    for cx, x0, x1 in ((-8.4, -11.05, -5.5), (-2.6, -5.5, .3), (3.2, .3, 6.1), (9.0, 6.1, 11.05)): window(x0, x1, cx)
    case('wall', -5.5, YW, 2.5, G0, 2.5, 5); case('wall', 6.1, YW, 2.5, G0, 2.5, 5); canvas('wall', .3, YW, 5.3, 1.9, 1.25, 3); panels('wall', -.95, 1.55, G0, 4.4, YW, .6)
    bx('wall', (23, .3, .25), (0, YW - .12, 7.9), stone, bev=.06); gallery(-11.05, 11.05, (-10.95, -7.72, -5.0, -.15, 3.05, 5.32, 8.2, 10.95))
    # ---- both ends of the room turn towards the camera
    for s in (-1, 1):
        x0, x1 = (-19.6, -11) if s < 0 else (11, 19.6); c = (x0 + x1) / 2; n0 = {l: (flush(), len(LAY.get(l, [])))[1] for l in ('wall', 'gal')}
        [case('wall', s * q, YW, 2.55, 0, 3.24, 7) for q in (12.45, 15.3, 18.1)]; bx('wall', (8.6, .2, G0), (c, YW + .12, G0 / 2), dark); window(*sorted((s * 11.0, s * 17.0)), s * 14.0); window(*sorted((s * 17., s * 23.)), s * 19.6) ; case('wall', s * 16.8, YW, 2.4, G0, 2.5, 5); canvas('wall', s * 11.9, YW, 5.2, 1.2, .9, 11 + s); gallery(min(x0, x1), max(x0, x1), (s * 13.9, s * 16.7)); flush()
        for l in n0: turn(LAY[l][n0[l]:], s * 11, YW if l == 'wall' else YW, -s * 22)
    # ceiling: dark beams, and it keeps the sun out except through the glass
    bx('wall', (56, 17, .2), (0, 3.6, 8.9), dark); [bx('wall', (.3, 11, .4), (i * 3.4, 6, 8.6), dark, bev=.03) for i in range(-6, 7)]; [bx('wall', (46, .26, .34), (0, y, 8.65), dark, bev=.03) for y in (4, 7.5)]
    # ---- the second hall through the arch
    bx('hall', (9.4, 13, .06), (-2.7, 18.3, -.02), tx('herringbone_parquet', 2.1, '#8a7868', gloss=(.3, .5))); bx('hall', (9.4, 13, .1), (-2.7, 18.3, 3.55), plas); HL = (-7.15, 1.75); [bx('hall', (.2, 13, 4.4), (x, 18.3, 2.2), dark) for x in (-7.3, 1.9)]
    for s in (-1, 1):
        for i in range(4):
            y = 13.9 + i * 2.75
            with turned('hall', HL[s > 0], y, -s * 90): case('hall', HL[s > 0], y, 2.3, 0, 2.9, 6, False)
    for i in range(4): y = 12.5 + i * 2.75; [bx('hall', (.5, .3, 3.5), (x, y, 1.75), oakv, bev=.03) for x in (-6.95, 1.55)]; bx('hall', (9.1, .32, .42), (-2.7, y, 3.32), oak, bev=.04)
    panels('hall', -7.2, 1.8, 0, 3.5, 24.3, .73); [case('hall', x, 24.3, 2.0, 0, 2.9, 6) for x in (-5.5, .3)]; canvas('hall', AX, 24.2, 2.25, 1.9, 1.3, 5); lamp((AX, 23.3, 3.1), 50, '#ffe0b8', .2)
    for y in (14.6, 18.2, 21.8): rod('hall', [(AX, y, 3.5), (AX, y, 3.06)], .014, brass, 6); add('hall', setm(sphere('pg', .13, (AX, y, 2.92), 18, 12), opal)); lathe('hall', [(.0, 3.10), (.07, 3.06), (.08, 3.01), (.0, 3.01)], (AX, y, 0), brass, 14); lamp((AX, y, 2.65), 190, '#ffe2bc', .14)
    bx('hall', (1.5, .7, .06), (AX + .2, 20.5, .78), oak, bev=.01); [bx('hall', (.07, .6, .76), (AX + .2 + s * .65, 20.5, .38), dark) for s in (-1, 1)]; figure('hall', AX + .9, 19.3, 0, rz=.5, seed=8)
    # ---- between the wall and the people: turned cases, the globe, a rolling ladder
    for cx, cy, w, d in ((-8.9, 8.7, 2.5, 24), (8.9, 8.8, 2.6, -24)):
        with turned('mid', cx, cy, d): case('mid', cx, cy, w, 0, 2.5, 5); put('mid', 'book_encyclopedia_set_01', (cx - .5, cy - .2, 2.5), None, .2, s=1.1)
    lathe('mid', [(0, 2.5), (.09, 2.5), (.07, 2.56), (.15, 2.7), (.17, 2.84), (.10, 2.97), (.12, 3.0), (0, 2.98)], (9.5, 8.45, 0), pm('urn', '#5a6a66', .35), 22)
    gm, t, b = nt('globe'); n1 = t.nodes.new('ShaderNodeTexNoise'); cr = t.nodes.new('ShaderNodeValToRGB'); g = t.nodes.new('ShaderNodeNewGeometry'); n1.inputs['Scale'].default_value = 2.1; n1.inputs['Detail'].default_value = 8; t.links.new(g.outputs['Position'], n1.inputs['Vector']); t.links.new(n1.outputs[0], cr.inputs[0]); e = cr.color_ramp.elements; e[0].position, e[0].color, e[1].position, e[1].color = .505, (.085, .12, .12, 1), .525, (.27, .20, .11, 1); t.links.new(cr.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .4
    x, y, z = 4.5, 8.5, 1.2; add('mid', setm(sphere('gl', .52, (x, y, z), 40, 24), gm)); [add('mid', setm(torus('me', r_, .018, (x, y, z), 48, 8, rot=ro), ma)) for r_, ro, ma in ((.56, (math.pi / 2, 0, .5), brass), (.60, (0, 0, 0), oak), (.63, (0, 0, 0), oak))]; [rod('mid', [(x + math.cos(a) * .6, y + math.sin(a) * .6, 1.2), (x + math.cos(a) * .5, y + math.sin(a) * .5, .5), (x + math.cos(a) * .62, y + math.sin(a) * .62, 0)], .035, oak, 9) for a in (.6, 2.17, 3.74, 5.31)]; rod('mid', [(x - .42, y - .3, .42), (x + .42, y + .3, .42)], .025, oak, 7); rod('mid', [(x - .42, y + .3, .42), (x + .42, y - .3, .42)], .025, oak, 7)
    for q in (-.23, .23): rod('gal', [(1.0 + q, 9.9, .05), (1.0 + q, 10.85, 3.0)], .026, oak, 8)
    for i in range(12): t_ = (i + .6) / 12.5; bx('gal', (.46, .09, .025), (1.0, 9.9 + .95 * t_, .05 + 2.95 * t_), oak)
    rod('gal', [(.0, 10.84, 2.98), (2.9, 10.84, 2.98)], .016, brass, 7)
    for s in (-1, 1): lathe('gal', [(.24, 0), (.24, .08), (.17, .14), (.15, .78), (.22, .86), (.22, .92)], (AX + s * 2.0, 10.7, 0), stone, 8); put('gal', 'potted_plant_02', (AX + s * 2.0, 10.7, .92), .85, s * 1.3)
    # ---- brass chandeliers with small opal globes
    for x, z in ((-6.3, 4.55), (.4, 4.7), (7.0, 4.55)):
        y = 7.4; rod('lamp', [(x, y, z + .2), (x, y, 8.8)], .012, iron, 5); lathe('lamp', [(0, z - .26), (.03, z - .22), (.02, z - .15), (.08, z - .05), (.05, z + .06), (.025, z + .12), (.03, z + .5), (.0, z + .54)], (x, y, 0), brass, 16); add('lamp', setm(torus('ch', .62, .016, (x, y, z), 48, 8), brass))
        for a in np.linspace(.2, 6.48, 9)[:-1]: c, s = math.cos(a), math.sin(a); rod('lamp', [(x + c * .05, y + s * .05, z + .02), (x + c * .3, y + s * .3, z - .12), (x + c * .62, y + s * .62, z)], .011, brass, 6); rod('lamp', [(x + c * .62, y + s * .62, z), (x + c * .62, y + s * .62, z + .09)], .018, brass, 7); add('lamp', setm(sphere('og', .068, (x + c * .62, y + s * .62, z + .155), 14, 10), opal))
        lamp((x, y, z - .35), 95, '#ffdcb0', .5); live('lamp', x, y, z + .1, 1.6, .6, 'breathe', .8, amt=.10)
    # ---- front row: low cases, two reading tables with green lamps, a rope where the middle is open
    def low(cx, w, r=0., y=5.35):
        with turned('near', cx, y, r):
            bx('near', (w, .5, .05), (cx, y, 1.05), oak, bev=.014); bx('near', (w - .06, .46, .12), (cx, y, .06), dark, bev=.01); bx('near', (w - .08, .03, .95), (cx, y + .2, .55), darkv); n = max(1, round(w / 1.1)); [bx('near', (.06, .44, .95), (cx - w / 2 + .05 + i * (w - .1) / n, y, .55), oakv, bev=.01) for i in range(n + 1)]
            for i in range(n): a = cx - w / 2 + .1 + i * (w - .1) / n; b_ = a + (w - .1) / n - .1; [(qb('near', (b_ - a + .04, .4, .025), ((a + b_) / 2, y, z - .0125), oak), row('near', a, b_, z, y + .17, .27, .36)) for z in (.14, .60)]
            for _ in range(int(w * 1.1)): x = cx + U(-.42, .42) * w; zz = 1.075; [(qb('near', (.30 * U(.8, 1), .22, t_), (x, y, zz + t_ / 2), R.choice(pal), 0), zz := zz + t_) for t_ in [U(.03, .055) for _ in range(R.randint(1, 3))]]
    def openbook(x, y, z): [add('near', setm(from_data('ob', [(x, y - .13, z + .012), (x + s * .1, y - .13, z + .035), (x + s * .19, y - .13, z + .018), (x + s * .19, y + .13, z + .018), (x + s * .1, y + .13, z + .035), (x, y + .13, z + .012)][::s], [(0, 1, 4, 5), (1, 2, 3, 4)], False), paper)) for s in (-1, 1)]; qb('near', (.41, .28, .012), (x, y, z + .006), pal[0])
    def chair(x, y, r):
        with turned('near', x, y, r): bx('near', (.44, .42, .05), (x, y, .46), pm('hide', '#4a3a34', .5), bev=.02); [rod('near', [(x + a * .19, y + b * .18, 0), (x + a * .19, y + b * .18, .46)], .018, dark, 7) for a in (-1, 1) for b in (-1, 1)]; [rod('near', [(x + a * .19, y - .19, .45), (x + a * .20, y - .25, .98)], .018, dark, 7) for a in (-1, 1)]; bx('near', (.42, .03, .12), (x, y - .25, .93), oak, bev=.012); [rod('near', [(x + a * .09, y - .2, .48), (x + a * .09, y - .245, .9)], .009, dark, 5) for a in (-1, 0, 1)]
    def table(cx, r, y=5.3):
        with turned('near', cx, y, r):
            bx('near', (2.7, .95, .055), (cx, y, .775), oak, bev=.016); bx('near', (2.45, .74, .1), (cx, y, .70), dark); [lathe('near', [(.05, 0), (.06, .08), (.03, .12), (.045, .3), (.035, .5), (.055, .58), (.055, .7)], (cx + a * 1.18, y + b * .34, 0), oak, 12) for a in (-1, 1) for b in (-1, 1)]; bx('near', (2.3, .05, .05), (cx, y, .18), dark)
            for q in (-.72, .68):
                x = cx + q; lathe('near', [(.0, .80), (.095, .80), (.09, .825), (.02, .84), (.013, .9), (.013, 1.15)], (x, y + .1, 0), brass, 18); o = sheet('shade', 14, 8, lambda u, v: (x + (u - .5) * .30, y + .1 + math.cos(v * math.pi) * .085 * -1, 1.15 + math.sin(v * math.pi) * .075)); solidify(o, .006, 0); add('near', setm(o, pm('green', '#2c6a4c', .18, 0, .28))); qb('near', (.22, .05, .02), (x, y + .1, 1.155), opal); lamp((x, y + .02, 1.10), 3.2, '#ffdfae', .05)
            openbook(cx - .25, y - .15, .803); openbook(cx + 1.0, y - .2, .803); [qb('near', (.27, .2, .045), (cx + U(-.06, .06) + .22, y + .12, .825 + k * .046), R.choice(pal)) for k in range(4)]; [qb('near', (.25, .19, .05), (cx - 1.1 + U(-.03, .03), y + .05, .83 + k * .05), R.choice(pal)) for k in range(3)]
        chair(cx - .6, y - .72, r + 14); chair(cx + .55, y - .78, r - 22)
    low(-11.1, 2.9, 6); table(-7.5, 4); low(-4.5, 2.1, -5); low(3.9, 2.2, 6); table(7.0, -5); low(10.9, 2.8, -7); put('near', 'ArmChair_01', (-9.45, 5.15, 0), None, 2.5); put('near', 'ArmChair_01', (9.2, 5.2, 0), None, -.5)
    P = [-3.15, -1.15, .85, 2.55]
    for i, x in enumerate(P):
        lathe('near', [(.0, 0), (.15, 0), (.15, .025), (.04, .05), (.02, .07), (.02, .9), (.035, .92), (.03, .98), (.0, 1.0)], (x, 5.45, 0), brass, 18)
        if i: a = P[i - 1]; rod('near', [(a + (x - a) * t_, 5.45, .88 - .26 * 4 * t_ * (1 - t_)) for t_ in np.linspace(0, 1, 15)], .02, pm('rope', '#5c2a30', .85), 8)
    # ---- people: readers on the floor and along the gallery
    c = Cast('smart', 10, seed=5); [q.update(u) for q, u in zip(c, (dict(act='fold'), dict(act='phone'), dict(act='pocket', hat=None), dict(act='stand'), dict(act='clap'), dict(act='stand'), dict(act='hips'), dict(act='pocket'), dict(act='fold'), dict(act='clap')))]
    crowd(key, c, [(-12, -5.2, 6.5, 0, 7), (-3.1, 2.5, 6.6, 0, 3), (3, 12, 6.5, 0, 8), (-11.5, 11.5, 7.5, 0, 9), (-10.6, 10.6, 9.95, G0, 9)], lite=18, mid=.55, lum=.06, cap=74)
    end_walls('shelf', oak, brass)
    for i, cc in enumerate(('#5a2020', '#22384f', '#2c4a34', '#6a5426', '#38284a', '#6f3826', '#b8a67e')):       # the kit's thick spines become several thin old ones with gilt lines
        m = MATS.get((f'bk{i}', cc, .7, 0., 0.))
        if m: t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); N, L = t.nodes.new, t.links.new; g, sp, w_, ab, wn, mr, vm, gt, wv, mx = N('ShaderNodeNewGeometry'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeTexWhiteNoise'), N('ShaderNodeMapRange'), N('ShaderNodeVectorMath'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMix'); L(g.outputs['Position'], sp.inputs[0]); w_.operation = 'DIVIDE'; w_.inputs[1].default_value = .046; L(sp.outputs[1], w_.inputs[0]); ab.operation = 'FLOOR'; L(w_.outputs[0], ab.inputs[0]); wn.noise_dimensions = '1D'; L(ab.outputs[0], wn.inputs['W']); mr.inputs[3].default_value, mr.inputs[4].default_value = .35, 1.15; L(wn.outputs['Value'], mr.inputs[0]); vm.operation = 'SCALE'; h_ = np.array(hexc(PAL[i])) * .55; vm.inputs[0].default_value = tuple(h_); L(mr.outputs[0], vm.inputs['Scale']); wv.operation = 'PINGPONG'; wv.inputs[1].default_value = .14; L(sp.outputs[2], wv.inputs[0]); gt.operation = 'LESS_THAN'; gt.inputs[1].default_value = .008; L(wv.outputs[0], gt.inputs[0]); mx.data_type = 'RGBA'; L(gt.outputs[0], mx.inputs[0]); L(vm.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.16, .11, .05, 1); L(mx.outputs[2], b.inputs['Base Color'])
    # ---- light: a low sun behind the glass throws the window grid on the floor, lamps under the gallery wake the books, the room itself stays cool
    el, az = math.radians(32), math.radians(17); lamp((60 * math.cos(el) * math.sin(az), 60 * math.cos(el) * math.cos(az), 60 * math.sin(el)), 16., '#ffeed6', .012, 'SUN', (0, 0, 0))
    for cx, w in lo: lamp((cx, 10.35, 3.2), 15 * w, '#ffe0b8', w * .8, 'AREA', (cx, 11.5, 1.6), .1)
    for s in (-1, 1):
        for q in (12.45, 15.3, 18.1): a = -s * math.radians(22); dx, dy = s * q - s * 11, 10.35 - YW; lamp((s * 11 + dx * math.cos(a) - dy * math.sin(a), YW + dx * math.sin(a) + dy * math.cos(a), 3.2), 38, '#ffe0b8', 1.6, 'AREA', (s * 11 + dx * math.cos(a), YW + dx * math.sin(a), 1.6), .1)
    for x in (-8.4, -2.6, 3.2, 9.0): lamp((x, 11.2, 5.6), 60, '#e8ecf0', 1.8, 'AREA', (x, 4, 3), 2.4); air(x - 1.9, 5.6, .0, 2.2, 4.6, 'shaft', '#e0d6c2', .030, .9)
    sky(col='#39404a', k=.5); lamp((-8, -7, 8), 1000, '#f2f0ee', 5, 'AREA', (0, 6, 2)); lamp((9, -6, 7.5), 900, '#e8eef6', 5, 'AREA', (2, 7, 2)); [lamp((x, 5.2, 8.2), 500, '#f4ece0', 3, 'AREA', (x, 11.5, 4.4)) for x in (-12, -4, 4, 12)]
    return dict(far=dict(y=40, w=300, q=50), hall=dict(y=18, w=3200, q=68, soft=.45), wall=dict(y=11, w=2300, q=62, soft=.45, hi=.52), gal=dict(y=9.5, w=2200, q=58, soft=.3), mid=dict(y=8.6, w=2200, q=66), lamp=dict(y=7.4, w=2200, q=66), near=dict(y=5.2, w=2600, q=68, hi=.10), ground=0)

def tower(layer, x, y, w, d, h, wall, glows, fl=.95, lit=.45, cols=None, top=True):
    """City tower: curtain wall grid with randomly lit rooms."""
    bx(layer, (w, d, h), (x, y, h / 2), wall); n = cols or max(3, int(w / .9)); m = int(h / fl); fr = pm('mull', '#14121c', .5, .5)
    for j in range(1, m):
        if R.random() < .12: continue
        run = R.random() < .2
        for i in range(n):
            if R.random() < (.85 if run else lit): qb(layer, (w / n * .74, .05, fl * .58), (x - w / 2 + (i + .5) * w / n, y - d / 2 - .01, j * fl + .3), R.choice(glows))
    for i in range(n + 1): qb(layer, (.07, .14, h), (x - w / 2 + i * w / n, y - d / 2 - .04, h / 2), fr)
    if top: qb(layer, (w * .5, d * .5, 1.2), (x, y, h + .6), wall); rod(layer, [(x + w * .15, y, h + 1), (x + w * .15, y, h + 5)], .05, fr, 6); add(layer, setm(sphere('b', .14, (x + w * .15, y, h + 5), 8, 6), pm('beacon', '#ff2030', .5, 0, 20)))
def sign(layer, s, loc, size, col, back='#0c0a14', frame=True, k=9., vert=False):
    """Neon sign: glowing letters on a dark box with a tube border and its own light."""
    g = pm('neon' + col, col, .4, 0, k); x, y, z = loc
    if vert:
        for i, c in enumerate(s): text(layer, c, (x, y - .16, z - (i - (len(s) - 1) / 2) * size * 1.08), size, g)
        w, h = size * 1.25, len(s) * size * 1.08 + size * .35
    else: o = text(layer, s, (x, y - .16, z), size, g); P = co(o); w = P[:, 0].max() - P[:, 0].min() + size * .7; h = size * 1.45
    bx(layer, (w, .22, h), (x, y, z), pm('sb' + back, back, .35, .4), bev=.03)
    if frame: a, b = w / 2 - .05, h / 2 - .05; rod(layer, [(x - a, y - .14, z - b), (x + a, y - .14, z - b), (x + a, y - .14, z + b), (x - a, y - .14, z + b), (x - a, y - .14, z - b)], .022, g, 6)
    lamp((x, y - .7, z), 26 * size * k / 9, col, .3)
def rack(layer, x, y, h=2.6, w=1.1, lights=('#37e0ff', '#35ff9a', '#ffb020')):
    body = pm('rack', '#141a24', .35, .7); fr = pm('rackf', '#2a3342', .3, .9); bx(layer, (w, .9, h), (x, y, h / 2), body, bev=.02); n = int(h / .17)
    for i in range(n):
        z = .14 + i * (h - .2) / n; qb(layer, (w * .86, .03, .12), (x, y - .455, z), fr)
        for q in range(7):
            if R.random() < .6: c = R.choice(lights); qb(layer, (.035, .02, .035), (x - w * .36 + q * .07, y - .475, z), pm('led' + c, c, .4, 0, 14))
        qb(layer, (w * .3, .02, .03), (x + w * .22, y - .475, z), pm('vent', '#05070b', .8))
    for s in (-1, 1): bx(layer, (.05, .06, h), (x + s * w * .47, y - .46, h / 2), pm('edge' + lights[0], lights[0], .4, 0, 5))
def ridge(layer, y, h, m, seed=0, x=70, n=150, rough=1., base=-3.):
    """A mountain range with eroded flanks."""
    def f(u, v): X = (u - .5) * 2 * x; e = v; hh = h * (.35 + .65 * abs(noise.noise(V((X * .035 + seed, seed, 0)))) * 1.9 + rough * .22 * noise.noise(V((X * .16, seed * 3, e * 3))) + rough * .08 * noise.noise(V((X * .6, e * 9, seed)))); q = noise.multi_fractal(V((X * .12, e * 2.2, seed)), 1, 2, 5); return (X + q * 1.2, y + (1 - e) * -h * .9 + q * 1.4, base + (hh - base) * e ** 1.15)
    return add(layer, setm(sheet('ridge', n, 34, f), m))
def rocks(layer, names, xs, y, hs, m=None, seed=1):
    r = random.Random(seed)
    for x in xs: o = put(layer, r.choice(names), (x + r.uniform(-.8, .8), y + r.uniform(-.5, .5), -.12), r.uniform(*hs), r.random() * 6)

def city():
    """A corner at a crossing, 2 in the morning, rain just over: two blocks with lit shops, a side street running back under an elevated line, a barrier with people in front."""
    key = 'city'; road = lambda X, Y: rect(X, Y, 1.5, 5.6, 4.3, 99, .05); night = pm('night', '#15161c', .5, .4); steel = pm('steel', '#8a8f98', .42, .85); iron = pm('iron', '#23252b', .5, .6); tw = pm('tw', '#1b1d28', .5, .3)
    floor('asphalt_02', 3.2, '#8a8a90', gloss=.32, puddles=[(-4.9, 1.2, 1.5, 1), (2.6, -1.0, 1.15, .9), (6.4, 2.4, 1.8, 1), (-8.6, -.7, 1.3, .9), (-.4, 3.2, 1.5, .85), (3.4, 6.6, 1.6, 1)], cover=.05, rain=1, mark='crack', relief=.014,
          b=dict(name='concrete_pavement', size=2.2, tint='#6c7684', gloss=.28, where=lambda X, Y: rect(X, Y, -99, 99, 4.4, 99) * (1 - road(X, Y))))
    for i in range(-6, 7): line(i * 2.6 - .7, 3.3, i * 2.6 + .7, 3.3, .12, '#8f8c80')
    for x in (-7.4, 7.4): [paint([(x + q - .22, -1.4), (x + q + .22, -1.4), (x + q + .22, 2.3), (x + q - .22, 2.3)], '#908d83') for q in (-1.1, -.37, .37, 1.1)]
    hoop(1.0, 1.7, .33, .05, '#4a4b50', gloss=.5); hoop(1.0, 1.7, .18, .04, '#4a4b50', gloss=.5)
    conc, kerb = grime(tx('concrete_wall_008', 3.5, '#85838a'), .7), grime(tx('concrete_wall_008', 2.5, '#8f8c94'), .6); brick, dark = grime(tx('brick_wall_10', 2.4, '#b08a7a'), .55), grime(tx('brick_wall_10', 2.2, '#77706e'), .6); tile, plas, tin = grime(tx('concrete_tile_facade', 3., '#ffffff'), .6), grime(tx('plastered_wall', 3, '#8f8672'), .75), grime(tx('corrugated_iron_02', 2., '#8a8f94'), .6)
    def house(l, cx, y, w, h, m, kind, sg=None, deg=0, n=2, fh=3., lit=.34, trim=conc, awn=None, tag=None, d=2.4, pipe=True, g=3.9):
        """One narrow town house: shop below, real window openings above, string course, cornice, pipes. Everything turns about the middle of its front."""
        with turned(l, cx, y, deg):
            W = [(cx - w / 2 + (i + .5) * w / n, z, min(1.15, w / n * .62), 1.5) for z in np.arange(g + 1.35, h - 1.1, fh) for i in range(n)]; wall(l, cx - w / 2, cx + w / 2, g, h, y, .3, m, W); bx(l, (w - .04, 5, h - g), (cx, y + 3.1, (h + g) / 2), m)
            for s in (-1, 1): bx(l, (.36, .6, g), (cx + s * (w / 2 - .18), y + .22, g / 2), trim, bev=.02); bx(l, (.44, .68, .3), (cx + s * (w / 2 - .18), y + .22, .15), trim, bev=.02); bx(l, (.06, 2.8, g), (cx + s * (w / 2 - .03), y + 1.5, g / 2), m)
            bx(l, (w, .62, .2), (cx, y + .02, g - .05), trim, bev=.03); bx(l, (w - .1, .2, .9), (cx, y + .16, g - .55), night); bx(l, (w + .1, .6, .26), (cx, y - .02, h - .1), trim, bev=.04); [qb(l, (.14, .2, .16), (cx - w / 2 + (i + .5) * .42, y - .12, h - .32), trim) for i in range(int(w / .42))]
            iw = w - .74
            if kind == 'shut':                                               # roller shutter with a tag on it
                [qb(l, (iw, .05 if i % 2 else .09, .085), (cx, y + .22, .05 + i * .085), tin) for i in range(34)]; bx(l, (iw, .3, .34), (cx, y + .16, 3.0), iron, bev=.02); tag and text(l, tag[0], (cx, y + .168, 1.45), tag[2], pm('tag' + tag[1], tag[1], .8), depth=.002, font='PermanentMarker-Regular.ttf')
            else:
                interior(l, cx, y + .26, iw, 2.6, d, kind, z=.34, light=1.9); bx(l, (iw, .22, .34), (cx, y + .22, .17), trim, bev=.01); k = max(3, int(iw / 1.05)); [qb(l, (.06, .1, 2.62), (cx - iw / 2 + i * iw / k, y + .22, 1.64), iron) for i in range(k + 1)]; [qb(l, (iw, .1, .06), (cx, y + .22, z), iron) for z in (.36, 2.35, 2.95)]; dx = cx + iw / 2 - iw / k / 2; qb(l, (iw / k - .08, .05, .3), (dx, y + .2, .55), iron); rod(l, [(dx - .3, y + .1, 1.1), (dx - .3, y + .1, 1.55)], .014, steel, 6)
                lamp((cx, y - 1.0, 2.5), 34, '#ffd2a0', .08)                                                                                    # the shop's light falls on the pavement and on backs
            if awn:
                a0, a1, N_ = cx - iw / 2 - .1, cx + iw / 2 + .1, 12
                for i in range(N_): u0, u1 = a0 + (a1 - a0) * i / N_, a0 + (a1 - a0) * (i + 1) / N_; um = (u0 + u1) / 2; o = from_data('aw', [(u0, y - .05, 3.12), (u1, y - .05, 3.12), (u1, y - .62, 2.84), (u0, y - .62, 2.84), (u1, y - 1.15, 2.62), (u0, y - 1.15, 2.62), (u1, y - 1.16, 2.45), (um, y - 1.16, 2.38), (u0, y - 1.16, 2.45)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7, 8)], False); solidify(o, .008, 0); add(l, setm(o, pm('aw' + awn[i % 2], awn[i % 2], .85, vary=.5)))
                [rod(l, [(x, y, 2.5), (x, y - 1.12, 2.6)], .014, iron, 5) for x in (a0 + .05, a1 - .05)]
            for a, z, b, c in W: flatwin(l, a, y, z, b, c, lit); bx(l, (b + .26, .22, .09), (a, y - .05, z - c / 2 - .06), trim, bev=.01); bx(l, (b + .3, .1, .2), (a, y - .02, z + c / 2 + .1), trim, bev=.01)
            for a, z, b, c in W:
                if R.random() < .24: put(l, 'exterior_aircon_unit', (a + R.choice((-.1, .1)), y - .32, z - c / 2 - .72), .52, 0)
            if pipe: x = cx - w / 2 + .5; rod(l, [(x, y - .1, .1), (x, y - .1, h - .4)], .055, iron, 8); [qb(l, (.18, .12, .05), (x, y - .08, z), iron) for z in np.arange(1., h, 1.6)]
            if l == 'shop' and kind != 'shut':                               # a bracket lamp washes the wall: relief of brick and plaster shows
                x = cx + w / 2 - .25; rod(l, [(x, y, g + .9), (x, y - .4, g + 1.05), (x, y - .5, g + .9)], .018, iron, 6); lathe(l, [(.02, .1), (.14, 0), (.13, 0), (.0, .08)], (x, y - .5, g + .78), iron, 14); add(l, setm(sphere('wl', .04, (x, y - .5, g + .78), 10, 8), pm('wl', '#ffc98c', .4, 0, 5))); lamp((x, y - .55, g + .7), 26, '#ffbe84', .06)
            sg and sg(l, cx, y - .1, g - .5)
    def blade(l, s, x, y, z, size, col, back, lit=1.5):
        """Upright sign on a bracket over the pavement, square to the street."""
        w, h = size * 1.35, len(s) * size * 1.06 + size * .5; bx(l, (w, .16, h), (x, y, z), pm('bl' + back + str(lit), back, .5, 0, lit), bev=.012); [text(l, c, (x, y - .09, z - (i - (len(s) - 1) / 2) * size * 1.06), size, pm('bsl' + col, col, .6), depth=.008, font='Oswald.ttf') for i, c in enumerate(s)]
        for a, b, c, d in ((w + .06, .05, 0, h / 2), (w + .06, .05, 0, -h / 2), (.05, h, -w / 2, 0), (.05, h, w / 2, 0)): qb(l, (a, .2, b), (x + c, y, z + d), iron)
        [qb(l, (.5, .05, .05), (x + w / 2 + .2, y, z + q * h * .35), iron) for q in (-1, 1)]; lit and lamp((x, y - .6, z), 9 * lit * w * h, back, .4)
    box = lambda s, size, c, b, lit=1.5, f='Oswald.ttf': lambda l, x, y, z: box_sign(l, s, (x, y, z), size, c, b, f, lit=lit)
    # left block, its corner turned towards the crossing
    with turned('shop', -5, 11.2, 13):
        house('shop', -14.6, 11.2, 4.8, 11.5, tile, 'shut', box('LOOP LAUNDRY', .36, '#31414a', '#b9c4c4', 0), tag=('fork', '#8f5a66', 1.0))
        house('shop', -9.9, 11.2, 4.6, 5.3, plas, 'noodle', lambda l, x, y, z: tube_sign(l, 'Ramen', (x, y, z + .05), .78, '#ff5a3c', buzz=True), awn=('#6a2428', '#a89a86'), n=3)
        house('shop', -5.1, 11.2, 5.0, 12.5, dark, 'arcade', box('GPU BAR', .46, '#191420', '#bfa878', 1.4), n=3)
        house('shop', -.9, 11.2, 3.4, 11, plas, 'florist', box('TOKENS', .40, '#2c4a40', '#cfc4ac', 0), awn=('#2f4a40', '#98917e'), n=2)
        # on the low roof: tank, ducts, a railing, a sitting lamp; the towers show behind it
        lathe('shop', [(.0, 6.3), (.95, 6.3), (1.0, 8.0), (.98, 8.1), (.0, 8.75)], (-11.0, 13.2, 0), grime(tx('dark_wood', 1.2, '#8a7464'), .5), 22); [rod('shop', [(-11 + a, 13.2 + b, 5.2), (-11 + a * .9, 13.2 + b * .9, 6.3)], .05, iron, 6) for a in (-.75, .75) for b in (-.7, .7)]; bx('shop', (1.3, .9, .8), (-8.8, 13, 5.8), tin, bev=.03); [add('shop', setm(torus('tank', .99, .015, (-11, 13.2, z), 40, 6), iron)) for z in (6.7, 7.3, 7.8)]
        # balcony with somebody watching the fight
        bx('shop', (2.0, 1.0, .12), (-5.1, 10.7, 4.2), conc, bev=.02); [rod('shop', [(-6.05 + i * .158, 10.24, 4.25), (-6.05 + i * .158, 10.24, 5.2)], .011, iron, 5) for i in range(13)]; rod('shop', [(-6.08, 10.24, 5.2), (-4.12, 10.24, 5.2)], .025, iron, 7); figure('shop', -5.4, 10.6, 4.26, rz=.2, seed=12)
    # right block: a corner house with its door on the cut corner, then two more
    deli = box('PROMPT COFFEE', .40, '#2a1a14', '#cdb98e', 1.5)
    house('shop', 7.4, 12.8, 3.39, 11.5, brick, 'cafe', lambda l, x, y, z: tube_sign(l, 'OPEN', (x, y, z + .02), .62, '#ffa060', 'BebasNeue-Regular.ttf', k=4.), deg=-45, n=2, d=1.3, pipe=False)
    house('shop', 11.2, 11.6, 5.2, 11.5, brick, 'cafe', deli, n=3, awn=('#3a3040', '#9a8c78'))
    house('shop', 16.1, 11.6, 4.6, 7.4, conc, 'server', lambda l, x, y, z: tube_sign(l, '24/7', (x, y, z + .02), .62, '#66c4ff', 'Monoton-Regular.ttf', buzz=True), n=2); house('shop', 20.6, 11.6, 4.4, 11, tile, 'shut', box('CACHE REPAIRS', .34, '#5a2420', '#b8b2a4', 0), tag=('hello world', '#5a7a8a', .6))
    for i, z in enumerate((4.1, 7.1, 10.1)):                                 # fire escape on the corner house
        bx('shop', (2.9, .95, .05), (11.4, 11.05, z), iron); [rod('shop', [(9.95 + k * .242, 10.6, z), (9.95 + k * .242, 10.6, z + .95)], .010, iron, 4) for k in range(13)]; rod('shop', [(9.95, 11.5, z + .95), (9.95, 10.6, z + .95), (12.85, 10.6, z + .95), (12.85, 11.5, z + .95)], .02, iron, 6)
        if i < 2: [rod('shop', [(10.3 + (i % 2) * 2, yy, z), (12.3 - (i % 2) * 2, yy, z + 3)], .03, iron, 5) for yy in (10.75, 11.2)]; [qb('shop', (.24, .45, .03), (10.3 + (i % 2) * 2 + (k + .5) * .2 * (1 - 2 * (i % 2)), 10.97, z + (k + .5) * .3), iron) for k in range(10)]
    for a, b, z0, z1, y in ((-14, -3, 5.9, 6.6, 10.2), (-3, 8, 7.2, 6.9, 11.4), (8, 19, 6.3, 6.0, 10.6)): [rod('shop', [(a + (b - a) * t, y, z0 + (z1 - z0) * t - (.55 + .12 * q) * 4 * t * (1 - t) + q * .22) for t in np.linspace(0, 1, 13)], .016, pm('cable', '#0b0b0e', .8), 5) for q in range(2)]
    # the side street: fronts run back on the right, a house steps out on the left, signs hang over it one behind the other
    house('side', 6.25, 17.3, 6.4, 10.5, brick, 'noodle', None, deg=-90, n=4, awn=('#5a4a2c', '#8f8672'), d=1.8); house('side', 6.05, 23.6, 6.0, 13, plas, 'workshop', None, deg=-90, n=3, d=1.8); house('side', -1.1, 20.5, 6.6, 12, tile, 'flat', box('LOCAL HOST HOTEL', .34, '#e8dcc4', '#3a2430', 0), n=5, lit=.45)
    bx('side', (5.2, .1, 10.4), (8.86, 14.04, 5.2), brick); lamp((7.9, 13.4, 6.5), 34, '#b4bcd4', .4)      # the end of that wall, seen only from the far left
    blade('side', 'NOODLES', 5.35, 15.6, 5.2, .42, '#2a1a14', '#c08a48', 1.25); blade('side', 'AGENT', 5.3, 18.8, 6.4, .46, '#e8e2d4', '#2c4a5c', 1.5); blade('side', 'BOOKS', 5.1, 22.2, 5.0, .5, '#d8d0bc', '#5a2c34', 1.5); blade('side', 'ROOMS', 2.6, 20.0, 6.6, .42, '#d8cfba', '#3a4a44', 1.5)
    for y, z in ((14.6, 5.9),):                                              # bulbs on a cable across the street
        P = [(1.4 + 4.7 * t, y, z - .5 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 12)]; rod('side', P, .012, night, 4); [add('side', setm(sphere('bb', .042, (a, b, c - .08), 8, 6), pm('bulbs', '#ffc98c', .4, 0, 4))) for a, b, c in P[1:-1]]; lamp((3.7, y, z - 1), 60, '#ffc890', .5)
    for y in (24,): x = 1.9; rod('side', [(x, y, 0), (x, y, 5.2), (x + .9, y, 5.5)], .05, iron, 7); qb('side', (.5, .2, .06), (x + .9, y, 5.46), pm('led', '#ffe2b8', .4, 0, 12)); lamp((x + .9, y, 5.2), 130, '#ffcf9a', .3)
    for x, y in ((2.1, 15.6), (5.0, 21.5)): bx('side', (1.5, 3.6, .55), (x, y, .55), pm('car%d' % int(y), ('#39424c', '#4a2e30')[int(y) % 2], .25, .5, coat=.6), bev=.14); bx('side', (1.3, 1.9, .5), (x, y + .1, 1.05), pm('carg', '#0c0e12', .08), bev=.16); [bx('side', (.26, .03, .1), (x + s * .55, y - 1.81, .66), pm('tail', '#ff3020', .4, 0, 3)) for s in (-1, 1)]; [add('side', setm(cyl('wh', .3, .2, (x + s * .7, y + q, .3), (0, math.pi / 2, 0), 18), night)) for s in (-1, 1) for q in (-1.15, 1.15)]
    # elevated line across the end of the street, with a train of its own
    for z in (6.1, 7.5): bx('via', (60, .3, .22), (0, 30, z), iron)
    for i in range(36): x = -30 + i * 1.7; rod('via', [(x, 29.9, 6.1), (x + .85, 29.9, 7.5), (x + 1.7, 29.9, 6.1)], .06, iron, 5); qb('via', (.08, .1, 1.3), (x, 29.85, 6.8), iron)
    bx('via', (60, 4, .3), (0, 32, 6.1), iron); [bx('via', (.5, .5, 6), (x, 30.2, 3), iron, bev=.03) for x in (-12, -3.4, 1.0, 7.2, 15)]; [bx('via', (1.5, .7, .5), (x, 30.2, 5.8), iron, bev=.05) for x in (1.0, 7.2)]
    for c in range(3):
        x = c * 9.4 - 9.4; bx('tram', (9.1, 2.4, 2.7), (x, 33, 8.9), pm('tr', '#7c8288', .35, .6), bev=.12); bx('tram', (9.12, 2.42, .22), (x, 33, 8.05), pm('trb', '#8a3a34', .4, .2)); [bx('tram', (1.0, .05, .8), (x + (q - 2.5) * 1.45, 31.78, 9.2), pm('trw', '#ffcf94', .4, 0, .62), bev=.02) for q in range(6)]; [lathe('tram', [(.0, 0), (.15, .02), (.2, .3), (.06, .42), (.1, .52), (.08, .66), (0, .7)], (x + R.uniform(-3.8, 3.8), 31.75, 8.72), night, 10) for _ in range(4)]
    # mid and far city: real window grids, mostly dark
    gl = [pm('g%d' % i, c, .5, 0, e) for i, (c, e) in enumerate((('#ffbe78', .5), ('#f0c898', .36), ('#8fa6c4', .3), ('#aeb8c4', .24), ('#e08f60', .42)))]
    for i in range(12): x = -34 + i * 6.2 + R.uniform(-1, 1); tower('tow', x, 50 + R.uniform(-5, 5), R.uniform(4, 5.8), 5, R.uniform(13, 27) * (.8 if 3 < x < 9 else 1), tw, gl, .95, .24, cols=7)
    for i in range(22): x = -5 + i * .95; qb('tow', (.6, .1, R.uniform(.8, 1.9)), (x, 42, 1.6), R.choice(gl[:2] + [tw, tw])); i % 5 or bx('tow', (4.6, 3, R.uniform(4.2, 6)), (x + 1.9, 43.7, 2.4), tw)
    for x in (-2, 3, 9): lamp((x, 38.5, 4.6), 420, '#ffc48a', .3); qb('tow', (.35, .1, .1), (x, 40, 4.9), pm('led', '#ffe2b8', .4, 0, 12))
    for i in range(24): x = -74 + i * 6.4 + R.uniform(-1.5, 1.5); tower('far', x, 88 + R.uniform(-6, 6), R.uniform(4.5, 8), 5, R.uniform(18, 52), tw, gl, 1.35, .2, cols=7)
    m, t, b = nt('skyback'); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.018, .018, .05); n = N('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 6; n.inputs['Scale'].default_value = 1.6; sp = N('ShaderNodeSeparateXYZ'); q = N('ShaderNodeMapRange'); q.inputs['From Max'].default_value = 62; ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .55; cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .15, (.135, .092, .105, 1); e[1].position, e[1].color = 1.05, (.010, .013, .030, 1); k = e.new(.55); k.color = (.040, .038, .070, 1)
    L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(g.outputs['Position'], sp.inputs[0]); L(sp.outputs[2], q.inputs['Value']); L(n.outputs[0], ad.inputs[0]); L(q.outputs[0], ad.inputs[2]); L(ad.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; b.inputs['Base Color'].default_value = (0, 0, 0, 1); o = from_data('sky', [(-220, 130, -5), (220, 130, -5), (220, 130, 140), (-220, 130, 140)], [(0, 1, 2, 3)], False); o.visible_diffuse = False; add('far', setm(o, m))
    # on the pavement behind the people: a noodle cart under an umbrella, scooters, a phone box
    x, y = -6.9, 8.7; bx('mid', (1.9, .8, .9), (x, y, .75), pm('cart', '#5a3a30', .5, .1), bev=.03); bx('mid', (2.05, .95, .05), (x, y, 1.22), steel, bev=.01); [rod('mid', [(x + s * .95, y - .4, 1.2), (x + s * .95, y - .4, 2.3)], .02, steel, 6) for s in (-1, 1)]; bx('mid', (1.9, .03, .34), (x, y - .42, 2.15), pm('cartb', '#a89a80', .7)); text('mid', 'HOT BUNS', (x, y - .445, 2.15), .24, pm('cartt', '#5a2420', .7), depth=.002, font='Oswald.ttf'); [lathe('mid', [(0, 0), (.2, .02), (.23, .28), (.21, .3)], (x + q, y, 1.25), steel, 18) for q in (-.55, .05)]; lamp((x, y - .2, 2.0), 22, '#ffca8a', .1); add('mid', setm(sphere('cb', .05, (x, y - .2, 2.02), 10, 8), pm('bulb', '#ffc98c', .4, 0, 8)))
    def parasol(u, v): a = u * 2 * math.pi; r = 1.45 * v * (1 - .05 * abs(math.sin(a * 4)) * v); return (x + math.cos(a) * r, y + math.sin(a) * r, 3.02 - .48 * v ** 1.5 - .05 * abs(math.sin(a * 4)) * v)
    o = sheet('pa', 64, 8, parasol); solidify(o, .01, 0); add('mid', setm(o, pm('para', '#7a3a34', .85, vary=.4))); rod('mid', [(x, y, 1.2), (x, y, 3.08)], .025, steel, 8)
    x, y = 8.9, 8.6; [bx('mid', (.09, .09, 2.35), (x + a * .46, y + b * .46, 1.3), iron) for a in (-1, 1) for b in (-1, 1)]; bx('mid', (1.06, 1.06, .34), (x, y, 2.58), iron, bev=.02); bx('mid', (.9, .02, .2), (x, y - .54, 2.58), pm('phb', '#cfd8dc', .5, 0, 1.5)); text('mid', 'PHONE', (x, y - .555, 2.58), .17, night, depth=.002, font='Oswald.ttf'); [qb('mid', (.9, .03, .03), (x, y - .47, .5 + k * .42), iron) for k in range(5)]; bx('mid', (.34, .2, .5), (x, y + .36, 1.5), steel, bev=.02); lamp((x, y, 2.3), 14, '#dfeaff', .15); add('mid', setm(from_data('pn', [(x - .44, y - .46, .2), (x + .44, y - .46, .2), (x + .44, y - .46, 2.4), (x - .44, y - .46, 2.4)], [(0, 1, 2, 3)], False), glasspane()))
    for x, c, r in ((-2.9, '#3f5a5c', 25), (-1.6, '#7a6a4a', 32)):           # scooters at the kerb
        with turned('mid', x, 8.4, r): sc = pm('sc' + c, c, .28, .1, coat=.7); [add('mid', setm(torus('ty', .2, .055, (x + s * .62, 8.4, .25), 28, 8, rot=(math.pi / 2, 0, 0)), night)) for s in (-1, 1)]; bx('mid', (.62, .26, .34), (x + .42, 8.4, .6), sc, bev=.09); bx('mid', (.5, .24, .08), (x, 8.4, .36), sc, bev=.03); bx('mid', (.1, .36, .62), (x - .36, 8.4, .68), sc, (0, .22, 0), .04); bx('mid', (.62, .25, .1), (x + .36, 8.4, .84), night, bev=.04); rod('mid', [(x - .62, 8.4, .3), (x - .38, 8.4, 1.08)], .03, steel, 7); rod('mid', [(x - .36, 8.1, 1.1), (x - .36, 8.7, 1.1)], .018, night, 7); add('mid', setm(sphere('hl', .07, (x - .48, 8.4, .96), 12, 8), steel))
    # front row of things: kerbs, street furniture, and the barrier that holds the people back
    bx('near', (40, .3, .14), (-18.5, 4.5, .05), kerb, bev=.02); bx('near', (40, .3, .14), (25.6, 4.5, .05), kerb, bev=.02)
    def fence(x0, w=2.25, r=0., bd=None, y=5.45, z=.12):
        with turned('near', x0 + w / 2, y, r):
            for s in (x0 + .03, x0 + w - .03): rod('near', [(s, y, z), (s, y, z + 1.08)], .019, steel, 7); bx('near', (.05, .6, .03), (s, y, z + .015), steel)
            rod('near', [(x0 + .03, y, z + 1.08), (x0 + w - .03, y, z + 1.08)], .021, steel, 8); rod('near', [(x0 + .03, y, z + .2), (x0 + w - .03, y, z + .2)], .016, steel, 7); k = int(w / .15); [rod('near', [(x0 + i * w / k, y, z + .2), (x0 + i * w / k, y, z + 1.08)], .0085, steel, 5) for i in range(1, k)]
            if bd: bx('near', (w * .8, .02, .56), (x0 + w / 2, y - .03, z + .66), pm('bd' + bd[1], bd[1], .7, vary=.3), bev=.004); text('near', bd[0], (x0 + w / 2, y - .045, z + .66), .3, pm('bdt' + bd[2], bd[2], .7), depth=.002, font='Oswald.ttf')
    bds = [None, ('OPEN WEIGHTS CUP', '#2c3a4a', '#a8a89c'), None, None, ('NO HALLUCINATIONS', '#4a2a2c', '#b0a694'), None]
    for i in range(6): fence(-12.3 + i * 2.3, r=R.uniform(-5, 5), bd=bds[i])
    for i in range(4): fence(5.9 + i * 2.3, r=R.uniform(-5, 5), bd=(None, ('STREET FINALS', '#2c3a4a', '#a8a89c'), None, None)[i])
    for x, r in ((2.5, .1), (4.55, -.12)): put('near', 'concrete_road_barrier', (x, 5.5, 0), .82, r); add('near', setm(sphere('hz', .055, (x, 5.5, .96), 12, 8), pm('hazard', '#ff7414', .4, 0, 4.5))); lathe('near', [(.09, .8), (.09, .9), (.05, .9)], (x, 5.5, 0), night, 12); live('near', x, 5.5, .96, .3, .3, 'blink', .8 + x * .05)
    for x, s in ((-10.9, 1), (11.9, -1)): rod('near', [(x, 5, 0), (x, 5, 4.5), (x + .15 * s, 5, 4.85), (x + .9 * s, 5, 4.98)], .05, iron, 10); lathe('near', [(.13, 0), (.13, .5), (.075, .62), (.05, .64)], (x, 5, 0), iron, 14); bx('near', (.62, .24, .09), (x + 1.1 * s, 5, 4.97), iron, bev=.02); qb('near', (.5, .18, .03), (x + 1.1 * s, 5, 4.915), pm('led', '#ffe2b8', .4, 0, 12)); lamp((x + 1.1 * s, 5, 4.75), 170, '#ffcf9a', .25)
    x = 6.35; rod('near', [(x, 4.9, .1), (x, 4.9, 3.6)], .05, iron, 10); lathe('near', [(.11, .1), (.11, .5), (.06, .6)], (x, 4.9, 0), iron, 12); bx('near', (.3, .24, .86), (x, 4.78, 3.2), night, bev=.03)      # traffic light at the corner
    for k, (c, e_) in enumerate((('#ff3a28', 6), ('#3a2c14', 0), ('#14301f', 0))): add('near', setm(cyl('tl', .09, .04, (x, 4.65, 3.47 - k * .27), (math.pi / 2, 0, 0), 20), pm('tl' + c, c, .4, 0, e_))); lathe('near', [(.0, 0), (.115, .0), (.115, .02), (0, .02)], (x, 4.72, 3.57 - k * .27), night, 16)
    bx('near', (.62, .03, .18), (x + .05, 4.84, 2.62), pm('stn', '#2c4a5c', .5)); text('near', 'LATENT ST', (x + .05, 4.82, 2.62), .11, pm('stt', '#c8ccc8', .6), depth=.001, font='Oswald.ttf')
    hy = pm('hyd', '#7a3a30', .45, .1); lathe('near', [(.0, .12), (.15, .12), (.15, .17), (.1, .19), (.1, .62), (.135, .64), (.135, .69), (.11, .72), (.09, .82), (.03, .87), (.03, .92), (0, .92)], (-3.4, 4.95, 0), hy, 20); [add('near', setm(cyl('hyc', .055, .1, (-3.4 + a, 4.95 + b, .52), (math.pi / 2 if b else 0, math.pi / 2 if a else 0, 0), 12), hy)) for a, b in ((.13, 0), (-.13, 0), (0, -.13))]; put('near', 'metal_trash_can', (7.3, 4.95, .12), .95, .4); [put('near', 'trashbag', (a, b, .12), c, r) for a, b, c, r in ((7.95, 5.0, .5, .3), (8.4, 5.1, .42, 2.1), (-8.5, 4.95, .46, 1.))]; put('near', 'cardboard_box_01', (-9.1, 5.0, .12), .34, .6); put('near', 'utility_box_01', (-7.3, 5.05, .12), 1.1, 0)
    c = Cast('street', 10, seed=3); [q.update(u) for q, u in zip(c, (dict(act='phone'), dict(act='fold'), dict(act='hips', sex='female', do='long', hat=None, beard=0), dict(act='pocket', kit='coat', top='#4e4238', hat='beanie', trim='#2a2e38', beard=.35), dict(act='stand'), dict(act='clap', sex='female', do='bob', top='#6e5a44'), dict(act='pocket', kit='hoodie', hat='hood', top='#3c4046'), dict(act='fold', do='afro', top='#74604a'), dict(act='clap'), dict(act='phone', sex='female', do='bun', kit='coat', top='#585f6c', hat=None, beard=0)))]
    crowd(key, c, [(-12.3, 1.2, 6.2, .12, 13), (5.9, 12.5, 6.2, .12, 7), (1.9, 5.2, 6.6, 0, 3), (-12.5, 1.0, 7.2, .12, 9), (6.1, 12.8, 7.3, .12, 5)], lite=16, mid=.6, lum=.062)
    end_walls('barrier'); air(3.3, 13.2, 0, 1.5, 3.4, 'steam', alpha=.13); air(-9.2, 9.6, 2.6, 1.0, 2.0, 'steam', alpha=.10); air(0, 9.4, 0, 30, .8, 'mist', alpha=.07)
    sky('shanghai_bund', .30, 2.2, tint=(.75, .74, 1.0)); sun(key, 1.8, '#c8d2f4', size=.3); lamp((-9, -6, 9), 700, '#dcdff0', 6, 'AREA', (0, 6, 1)); lamp((9, -5, 8), 660, '#d6e4f2', 6, 'AREA', (2, 7, 1)); lamp((3.5, 9, 14), 900, '#aeb8e0', 5, 'AREA', (4, 22, 2)); lamp((0, 20, 34), 9000, '#9aa4c4', 16, 'AREA', (0, 50, 10))
    return dict(far=dict(y=88, soft=1.4, w=1400), tow=dict(y=50, soft=1.0, w=1700), tram=dict(y=33, q=64, w=1500, move=dict(mode='pass', x0=42, x1=-42, every=25, dur=7)), via=dict(y=30, w=1500, q=62), side=dict(y=19, q=68), shop=dict(y=12, q=76, soft=.35), mid=dict(y=8.6, w=2300, q=72), near=dict(y=5, w=2700, q=74, hi=.44), ground=0)

def observatory():
    """The terrace of an old mountain observatory on a clear moonlit night: a paved court with a brass star chart, steps and a balustrade with people behind it, two arms of a colonnade that open on the domes, a village in the valley and snowy peaks."""
    key = 'observatory'; T = np.linspace; mk = lambda n, c, r=.6, m=0., e=0.: pm('o' + n, c, r, m, e)
    stone, dark, pave = grime(tx('plastered_wall', 2.2, '#a9b3ca', bump=1.4), .5, col='#1c2028'), grime(tx('concrete_wall_008', 2.6, '#a3b0c8'), .55, col='#1a1d24'), tx('marble_01', 3.6, '#93a8d6'); brass, iron, steel = mk('brass', '#8f6a34', .42, .9), mk('iron', '#1d2028', .5, .6), mk('steel', '#7c8392', .5, .6); plas = grime(tx('plastered_wall', 3, '#8a92a6'), .75, size=2., col='#20242e'); slate = grime(tx('roof_slates_02', 2.2, '#5a6478'), .5); flame = mk('flame', '#ff9a3e', .4, 0, 3.4)
    # floor: pale slabs with an inlaid star chart, and the meridian line with the eight phases of the moon
    floor('marble_01', 3.6, '#7d8598', gloss=.26, cover=0, mark='crack', relief=.022, soak=.5, sat=.22, stain=.26, cap=52)
    br, bz, sv = '#a5834a', '#6a5638', '#9ba3b2'; cx, cy = 0., .7; pol = lambda r, a: (cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a)))
    for r, w in ((3.5, .05), (3.18, .025), (2.3, .03), (.62, .03)): hoop(cx, cy, r, w, br, gloss=.75, n=128)
    for i in range(120): a = i * 3; u, v = pol(3.2, a), pol(3.47 if i % 5 == 0 else 3.3, a); line(*u, *v, .03 if i % 5 == 0 else .014, br, gloss=.7)
    for i in range(16):                                                      # compass star: every ray has a light and a dark half
        a = i * 22.5; r, q = ((2.26, .42), (1.5, .36), (1.05, .30), (1.05, .30))[(i % 4 and (1 if i % 4 == 2 else 2))], 11.25
        for s, c in ((1, br), (-1, bz)): paint([pol(.64, a), pol(r[1] + .3, a + s * q * .9), pol(r[0], a)], c, gloss=.7)
    for g, e in (([(2.5, 20), (2.9, 27), (2.72, 36), (3.02, 44), (2.55, 50), (2.72, 36)], 0), ([(2.9, 95), (2.55, 103), (2.8, 112), (2.5, 121), (3.0, 128), (2.9, 140)], 0), ([(2.5, 168), (2.85, 175), (3.02, 186), (2.7, 194), (2.5, 168)], 0), ([(2.6, 215), (2.95, 222), (2.6, 230), (2.9, 238), (2.62, 247)], 0), ([(2.9, 285), (2.55, 292), (2.5, 305), (2.85, 311), (2.9, 285)], 0), ([(2.6, 330), (3.0, 338), (2.66, 346)], 0)):
        P = [pol(*p) for p in g]; [line(*u, *v, .010, br, gloss=.7) for u, v in zip(P, P[1:])]; [paint([(x + (.062 if k % 2 else .024) * math.cos(k * math.pi / 4), y + (.062 if k % 2 else .024) * math.sin(k * math.pi / 4)) for k in range(8)], sv, gloss=.8) for x, y in set(P)]
    for s in (-1, 1): line(s * 3.56, cy, s * 14, cy, .035, br, gloss=.75); [line(s * x, cy - .07, s * x, cy + .07, .016, br, gloss=.7) for x in np.arange(3.8, 14, .2)]
    for i in range(8):                                                       # new, crescent, half, gibbous, full and back
        x = (-10.1, -8.5, -6.9, -5.3, 5.3, 6.9, 8.5, 10.1)[i]; y = cy + .62; f = (.0, .25, .5, .75, 1., .75, .5, .25)[i]; s = 1 if i < 4 else -1; hoop(x, y, .36, .03, br, gloss=.75, n=48)
        if f: A = T(-90, 90, 20); paint([(x + s * .31 * math.cos(math.radians(a)), y + .31 * math.sin(math.radians(a))) for a in A] + [(x + s * .31 * (1 - 2 * f) * math.cos(math.radians(a)), y + .31 * math.sin(math.radians(a))) for a in A[::-1][1:-1]], sv, gloss=.8)

    # ---- sky painted as one picture: moonlit air over the peaks, Milky Way, stars of every size
    w_, h_ = 2400, 1100; r = np.random.RandomState(4); X, Z = np.meshgrid(T(-115, 115, w_), T(-5, 100, h_)); t = np.clip(Z / 88, 0, 1)[..., None] ** .6; C_ = [np.array(hexc(c)) for c in ('#56647e', '#2a3552', '#11172b')]; S = np.where(t < .5, C_[0] + (C_[1] - C_[0]) * t * 2, C_[1] + (C_[2] - C_[1]) * (t * 2 - 1))
    d = (Z - 37 - .42 * X) / 1.085; a = (X + .42 * (Z - 37)) / 1.085; n1, n2 = vnoise(a, d, 16, 3, 5), vnoise(a, d * 1.7, 9, 8, 5); band = np.exp(-(d / (11 + 5 * n1)) ** 2) * (.35 + .9 * n1); rift = np.exp(-((d + 2 - 9 * (n2 - .5)) / 3.2) ** 2) * smoothstep(.3, .6, n2); band = band * (1 - .75 * rift); S = S + band[..., None] * np.array((.085, .086, .098)) * smoothstep(6, 34, Z)[..., None] + (band * (n2 > .5) * (n2 - .5))[..., None] * np.array((.07, .05, .05))
    k = 9500; px, pz = r.randint(3, w_ - 3, k), r.randint(60, h_ - 3, k); keep = r.rand(k) < .25 + .75 * band[pz, px] / band.max(); mag = .12 + .30 * r.pareto(2.6, k).clip(0, 2.2)
    for x, z, m, c in zip(px[keep], pz[keep], mag[keep], r.rand(k)[keep]):
        m *= min(1, (z / h_) * 2.2); q = np.array((1, .86, .72)) if c < .2 else np.array((.78, .88, 1)) if c > .6 else np.ones(3); S[z, x] += m * q; (S[z - 1:z + 2, x] .__iadd__(m * .3 * q), S[z, x - 1:x + 2].__iadd__(m * .3 * q)) if m > .45 else None
    m, t, b = nt('skypic'); im = bpy.data.images.new('skypic', w_, h_, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([S.clip(0, 1.2), np.ones_like(X)]).astype('f').ravel()); im.pack(); g = t.nodes.new('ShaderNodeNewGeometry'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / 230, 1, 1 / 105); mp.inputs['Location'].default_value = (.5, 0, 5 / 105); sx, cb = t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeCombineXYZ'); ti = t.nodes.new('ShaderNodeTexImage'); ti.image = im
    for u, v in ((g.outputs['Position'], mp.inputs[0]), (mp.outputs[0], sx.inputs[0]), (sx.outputs[0], cb.inputs[0]), (sx.outputs[2], cb.inputs[1]), (cb.outputs[0], ti.inputs[0]), (ti.outputs[0], b.inputs['Emission Color'])): t.links.new(u, v)
    b.inputs['Emission Strength'].default_value = 1; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Specular IOR Level'].default_value = 0; o = from_data('sky', [(-115, 130, -5), (115, 130, -5), (115, 130, 100), (-115, 130, 100)], [(0, 1, 2, 3)], False); o.visible_diffuse = o.visible_glossy = False; add('far', setm(o, m)); o = from_data('met', [(-3.2, 88, 43.98), (3.2, 88, 43.90), (3.35, 88, 44.0), (3.2, 88, 44.1)], [(0, 1, 2, 3)], False); add('star', setm(o, mk('meteor', '#dfe8ff', .5, 0, 1.2)))

    # ---- peaks: one height field per range; snow lies where the slope lets it
    def snow(name, rock, lo, hi, bare):
        m, t, b = nt(name); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); sp, sn = N('ShaderNodeSeparateXYZ'), N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sp.inputs[0]); L(g.outputs['Normal'], sn.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .55; n.inputs['Detail'].default_value = 9; L(g.outputs['Position'], n.inputs['Vector'])
        def mth(op, x, y, c=None): q = N('ShaderNodeMath'); q.operation = op; [L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((x, y, c)) if v is not None]; return q.outputs[0]
        f = mth('MULTIPLY_ADD', n.outputs[0], .55, sn.outputs[2]); h = mth('MULTIPLY_ADD', sp.outputs[2], 1 / (hi - lo), -lo / (hi - lo)); f = mth('ADD', f, mth('MULTIPLY', mth('MINIMUM', h, 1.), .30)); r_ = N('ShaderNodeMapRange'); r_.inputs['From Min'].default_value = bare; r_.inputs['From Max'].default_value = bare + .16; L(f, r_.inputs['Value']); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*hexc(rock), 1); x.inputs[7].default_value = (*hexc('#8d97ab'), 1); L(r_.outputs[0], x.inputs[0]); L(x.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; b.inputs['Specular IOR Level'].default_value = .1; return m
    def hills(l, y0, y1, xw, m, nx, ny, top, grain=1.):
        def f(u, v): x = (u - .5) * 2 * xw; y = y0 + (y1 - y0) * v; q = V((noise.noise(V((x * .13, y * .13, 3.))), noise.noise(V((x * .13, y * .13, 8.))), 0)) * 2.2 * grain; d = noise.noise(V((x * .55, y * .55, 1.))) * .9 + abs(noise.noise(V((x * 1.3, y * 1.3, 5.)))) * -.7 + noise.noise(V((x * 3.1, y * 3.1, 2.))) * .22; return (x, y, max(0., top(x + q.x, y + q.y) + d * grain))
        return add(l, setm(sheet('hill', nx, ny, f), m))
    HORN = [(-58, 72, 14, .5), (-47, 75, 16, 1.9), (-36, 69, 12.5, .2), (-25, 75, 19.5, 2.6), (-16, 68, 12, 4.), (-8, 74, 14, .9), (-1, 70, 10.5, 3.), (5, 77, 11.5, 5.), (13, 74, 13, 1.2), (20, 69, 11.5, 2.2), (28, 76, 18.5, .4), (37, 70, 12.5, 3.3), (47, 75, 15.5, 1.), (58, 72, 13, 2.)]
    def horns(x, y):
        h = 0.
        for a, b_, H, ph in HORN: d = math.hypot(x - a, (y - b_) * .8); t = math.atan2(y - b_, x - a); h = max(h, H - d * (.92 + .34 * abs(math.sin(1.5 * t + ph)) + .14 * abs(math.sin(4 * t + ph * 3))) * max(.6, 1 - .012 * d))
        return h
    hills('peaks', 54, 86, 64, snow('snowa', '#2e3543', 2, 18, .93), 470, 130, horns)
    wood = mk('wood', '#1b2430', .95); hill = hills('woods', 37, 47, 42, wood, 260, 30, lambda x, y: (1.6 + 1.9 * smoothstep(4, 30, abs(x - 4)) + .9 * noise.noise(V((x * .12, 4., 0)))) * math.sin(min(1., (y - 37) / 8) * math.pi / 2), .35); P = co(hill); P = P[P[:, 2] > .5]; rr = random.Random(3); vs, fs = [], []
    for _ in range(4200):                                                    # firs: three stacked skirts, five sides each
        p = P[rr.randrange(len(P))] + [rr.uniform(-.2, .2), rr.uniform(-.2, .2), -.05]; h = rr.uniform(.35, 1.0) * (1.15 if abs(p[0] - 4) > 12 else .8)
        for q in range(3):
            i = len(vs); ra, zb, zt = h * (.24 - .06 * q), h * (.08 + .27 * q), h * (.52 + .24 * q); ph = rr.random() * 6; vs += [(p[0] + ra * math.cos(ph + k * 1.2566), p[1] + ra * math.sin(ph + k * 1.2566), p[2] + zb) for k in range(5)] + [(p[0], p[1], p[2] + zt)]; fs += [(i + k, i + (k + 1) % 5, i + 5) for k in range(5)]
    add('woods', setm(from_data('firs', vs, fs, False), mk('fir', '#222d3a', .9)))
    # a village on the far side of the valley, seen between the domes: house fronts, snow on the roofs, warm windows, one church
    wall_, roof_ = mk('vwall', '#5a606e', .9), mk('vroof', '#9aa3b4', .9); warm = [mk('vw%d' % i, c, .5, 0, e) for i, (c, e) in enumerate((('#ff9c48', 2.8), ('#ffb468', 2.2), ('#ff8238', 2.)))]
    def house(x, y, z, w, h, d=.8):
        qb('town', (w, d, h), (x, y, z + h / 2), wall_); add('town', setm(from_data('rf', [(x - w * .6, y - d * .6, z + h), (x + w * .6, y - d * .6, z + h), (x + w * .6, y, z + h + w * .55), (x - w * .6, y, z + h + w * .55), (x + w * .6, y + d * .6, z + h), (x - w * .6, y + d * .6, z + h)], [(0, 1, 2, 3), (3, 2, 4, 5)], False), roof_)); [qb('town', (.13, .03, .15), (x + q * w * .26, y - d / 2 - .02, z + h * zz), rr.choice(warm)) for q in (-1, 1) for zz in ((.35, .75) if h > .8 else (.5,)) if rr.random() < .62]
    shelf = lambda x, y: (1.5 + (y - 50) * .42 + .5 * noise.noise(V((x * .2, y * .2, 6.)))) * float(smoothstep(19, 9, abs(x - 4.5))) - .1; hills('town', 49.8, 59, 24, snow('snowb', '#27303d', 1, 6, .98), 150, 36, shelf, .22)
    for i in range(44): u = max(-2., min(2., rr.gauss(0, 1))); x = 4.5 + u * 4.6; y = 50.6 + rr.random() * 6.5; house(x, y, shelf(x, y) - .25, rr.uniform(.7, 1.15), rr.uniform(.85, 1.35))
    x = 6.2; qb('town', (.8, .8, 4.6), (x, 52, 4.2), wall_); add('town', setm(lathe('_t', [(.62, 6.5), (.1, 8.2), (0, 8.7)], (x, 52, 0), None, 4), roof_)); LAY.pop('_t'); qb('town', (.3, .03, .5), (x, 51.58, 5.9), warm[0]); [lamp((a, 50.5, b), 26, '#ffb870', .3) for a, b in ((1, 4.6), (6, 4.8), (10.5, 5.2))]
    for x, z in ((1.2, 4.2), (4.4, 4.4), (8.8, 4.6)): live('town', x, 53, z, 1., 1.2, 'window', .5 + x * .03)
    def fog(l, y, z0, z1, xw, col, k, sd):                                   # mist lying in the valley
        m = bpy.data.materials.new('fog' + l + str(y)); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; g, sp, n, mp, a, b, mx, tr, em, o = [N('ShaderNode' + q) for q in ('NewGeometry', 'SeparateXYZ', 'TexNoise', 'Mapping', 'MapRange', 'Math', 'MixShader', 'BsdfTransparent', 'Emission', 'OutputMaterial')]; L(g.outputs['Position'], sp.inputs[0]); L(g.outputs['Position'], mp.inputs[0]); mp.inputs['Scale'].default_value = (.10, .1, .35); mp.inputs['Location'].default_value = (sd, 0, 0); L(mp.outputs[0], n.inputs['Vector']); n.inputs['Detail'].default_value = 5
        a.inputs['From Min'].default_value = z1; a.inputs['From Max'].default_value = z0; a.interpolation_type = 'SMOOTHSTEP'; a.inputs['To Max'].default_value = k * 2; L(sp.outputs[2], a.inputs['Value']); b.operation = 'MULTIPLY'; L(a.outputs[0], b.inputs[0]); L(n.outputs[0], b.inputs[1]); b.use_clamp = True; em.inputs[0].default_value = (*hexc(col), 1); L(b.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); q = from_data('fog', [(-xw, y, z0 - .5), (xw, y, z0 - .5), (xw, y, z1), (-xw, y, z1)], [(0, 1, 2, 3)], False); q.visible_diffuse = q.visible_glossy = q.visible_shadow = False; add(l, setm(q, m))
    fog('peaks', 57.5, .2, 8.5, 62, '#6b7691', .55, 0); fog('town', 49.5, .2, 4.4, 45, '#626d88', .6, 9); fog('woods', 36.5, .2, 2.6, 36, '#566079', .5, 4)

    # ---- the domes
    def dome(x, y, r, az, half=.30, h=None, tube=True):
        """Plastered drum with pilasters and arched windows, gallery with a rail, and a turning dome of riveted sheets with its shutter open."""
        h = h or r * .95; l = 'dome'; azr = math.radians(az); P = lambda a, rr_, z: (x + rr_ * math.sin(a), y - rr_ * math.cos(a), z); arc = [math.radians(q) for q in range(-100, 101, 4)]
        lathe(l, [(r * 1.07, 0), (r * 1.07, .7), (r * 1.02, .8), (r * .98, .9), (r * .98, h - .75), (r * 1.01, h - .7), (r * 1.01, h - .45), (r * 1.10, h - .3), (r * 1.10, h - .1), (r * .9, h)], (x, y, 0), plas, 72); n = 14
        for i in range(n):
            a = (i + .5) / n * 2 * math.pi
            if math.cos(a) < -.2: continue
            bx(l, (.42, .28, h - 1.7), P(a, r * .99, .9 + (h - 1.7) / 2), plas, (0, 0, a), .03); a = (i + 1) / n * 2 * math.pi
            if math.cos(a) < .05: continue
            on = i % 3 != 1; zc = .45 + h * .33; ww, wh = min(.74, h * .18), min(1.5, h * .32); A = [(ww / 2 * math.cos(t), wh / 2 + ww / 2 * math.sin(t)) for t in T(0, math.pi, 9)]; O = [(ww / 2, -wh / 2)] + A + [(-ww / 2, -wh / 2)]; loc = lambda u, w, d: V(P(a, r * .98 + d, zc + w)) + V((math.cos(a), math.sin(a), 0)) * u
            add(l, setm(from_data('wn', [loc(u, w, .02) for u, w in O], [tuple(range(len(O)))], False), mk('dwin', '#ff9c4a', .5, 0, .8) if on else mk('dwof', '#141a26', .3))); rod(l, [loc(u * 1.12, w * 1.04, .05) for u, w in O + O[:1]], .07, stone, 6); [rod(l, [loc(u, -wh / 2, .05), loc(u, wh / 2 + .3, .05)], .022, iron, 4) for u in (-.12, .12)]; [rod(l, [loc(-ww / 2, w, .05), loc(ww / 2, w, .05)], .022, iron, 4) for w in (-.3, .15, .6)]
            if on: p = loc(0, -.2, .55); lamp(tuple(p), 9, '#ffb46a', .2)
        for z in (.45, .9): rod(l, [P(a, r * 1.075, h + z) for a in arc], .028, iron, 5)
        [rod(l, [P(a, r * 1.075, h - .1), P(a, r * 1.075, h + .9)], .022, iron, 4) for a in arc[::2]]
        sheet_ = grime(mk('domem', '#66728a', .55, .25), .8, size=2.4, low=.01, col='#4a3226'); z0 = h + .25; D = V((math.sin(azr), -math.cos(azr), 0)); sd = V((math.cos(azr), math.sin(azr), 0)); na, ne = 120, 40; vs = []; fs = []
        for j in range(ne + 1):
            e = math.pi / 2 * j / ne
            for i in range(na): a = 2 * math.pi * i / na; vs.append((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        for j in range(ne):
            for i in range(na):
                q = (j * na + i, j * na + (i + 1) % na, (j + 1) * na + (i + 1) % na, (j + 1) * na + i); c = sum((V(vs[k]) for k in q), V()) / 4
                if not (abs(c.dot(sd)) < half * .62 and c.dot(D) > -.12 and c.z > .16): fs.append(q)
        o = from_data('dm', [(x + a * r, y + b * r, z0 + c * r) for a, b, c in vs], fs, True); solidify(o, .10, -1); add(l, setm(o, sheet_)); lathe(l, [(r * 1.02, h), (r * 1.04, h + .05), (r * 1.04, h + .28), (r * 1.0, h + .34)], (x, y, 0), steel, 72)
        for i in range(24):                                                  # standing seams and rivet bands
            a = i / 24 * 2 * math.pi; L_ = [V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for e in T(.02, 1.45, 18)]; L_ = [q for q in L_ if not (abs(q.dot(sd)) < half * .72 and q.dot(D) > -.12 and q.z > .14)]
            if len(L_) > 1 and math.cos(a) > -.3: rod(l, [(x + q.x * r * 1.003, y + q.y * r * 1.003, z0 + q.z * r * 1.003) for q in L_], .028, sheet_, 4)
        for e in (.42, .85): L_ = [V((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) for a in T(azr + half * .72 / math.cos(e), azr + 2 * math.pi - half * .72 / math.cos(e), 70)]; rod(l, [(x + q.x * r * 1.003, y + q.y * r * 1.003, z0 + q.z * r * 1.003) for q in L_], .03, sheet_, 4)
        for s in (-1, 1):                                                    # shutter leaves slid to both sides, rails at top and foot
            def leaf(u, v): e = .14 + v * 1.62; c = D * math.cos(e) + V((0, 0, math.sin(e))); w = s * (half * .60 + u * half * .50); q = c * math.sqrt(max(.01, 1 - w * w)) + sd * w; q = q * r * 1.045; return (x + q.x, y + q.y, z0 + q.z)
            o = sheet('lf', 5, 26, leaf); solidify(o, .07, 0); add(l, setm(o, mk('leaf', '#7a859c', .55, .2))); rod(l, [leaf(0, v) for v in T(0, 1, 20)], .06, steel, 5)
        add(l, setm(sphere('in', r * .93, (x, y, z0), 40, 20), mk('inside', '#1a1214', .95))) if not tube else None; [lamp(tuple(V((x, y, z0 + r * .30)) + D * r * .1 + sd * r * .55 * q), 150 * (r / 5) ** 2, '#ff4a2a', .15) for q in (-1, 1)]
        if tube:
            a = (D * .60 + V((0, 0, .80))).normalized(); c = V((x, y, z0 + r * .12)); rod(l, [c - a * r * .2, c + a * r * .84], r * .155, mk('tel', '#8b93a4', .5, .3), 28); [rod(l, [c + a * r * k, c + a * r * (k + .035)], r * .17, iron, 28) for k in (.45, .62, .81)]; o = lathe(l, [(r * .95, h + .1), (r * .95, h + .15), (0, h + .16)], (x, y, 0), iron, 40)
        for s in (-1, 1): a = .95 + s * .035; rod(l, [P(a, r * 1.09, .2), P(a, r * 1.12, h + .9)], .025, iron, 5)                                   # ladder to the gallery
        [rod(l, [P(.915, r * (1.09 + .03 * z / h), z), P(.985, r * (1.09 + .03 * z / h), z)], .014, iron, 4) for z in np.arange(.4, h + .8, .3)]
    dome(-9.6, 27, 5.6, 24); dome(14.2, 30, 4.2, -38, h=3.4); dome(21.5, 25, 2.6, 15, h=2.6, tube=False)
    with turned('dome', -21, 26, 24):                                        # the long house with the library, turned towards the court
        W = [(-27 + i * 1.75, 2.1, .85, 1.7) for i in range(7)]; wall('dome', -28.4, -15.6, 0, 4., 24, .35, plas, W); bx('dome', (12.8, 5, 3.9), (-22, 27, 1.95), plas); [flatwin('dome', a, 24.02, z, b, c, .45) or bx('dome', (1.1, .2, .1), (a, 23.95, z - c / 2 - .06), stone) for a, z, b, c in W]; bx('dome', (13.1, .5, .25), (-22, 23.95, 4.05), stone, bev=.03); o = from_data('rf', [(-28.7, 23.5, 4.15), (-15.3, 23.5, 4.15), (-15.3, 26.6, 6.2), (-28.7, 26.6, 6.2)], [(0, 1, 2, 3)], False); add('dome', setm(o, slate)); [bx('dome', (.5, .5, 1.2), (a, 26, 6.2), dark, bev=.02) for a in (-26, -18)]
    x = 9.3; rod('dome', [(x, 31, 0), (x, 31, 7.6)], .05, iron, 6); [rod('dome', [(x - .5, 31, z), (x + .5, 31, z)], .02, iron, 4) for z in (5.2, 6.1, 7.)]; add('dome', setm(sphere('bea', .09, (x, 31, 7.7), 10, 8), mk('beacon', '#ff3424', .4, 0, 5))); live('dome', x, 31, 7.7, .7, .7, 'blink', .45); [add('dome', setm(sphere('cup', .09, (x + .5 * math.cos(a), 31 + .5 * math.sin(a), 7.3), 8, 6), iron)) for a in (0, 2.1, 4.2)]
    live('dome', -7.6, 23, 8.6, 5., 7., 'breathe', .5, amt=.16)

    # ---- the colonnade: two arms of one circle round the court, open in the middle. It stands on the upper terrace, .45 m above the court
    R0, yc, H0 = 30., -16.8, .45; at = lambda a, dr=0., z=0.: ((R0 + dr) * math.sin(a), yc + (R0 + dr) * math.cos(a), z); bx('col', (44, 12, .45), (0, 14.55, .225), pave)
    def lantern(l, x, y, z, k=1., chain=0.):
        """Caged iron lantern, its foot at z."""
        s = .13 * k; qb(l, (s * 2.3, s * 2.3, .03 * k), (x, y, z + .015 * k), iron); [qb(l, (.016 * k, .016 * k, .34 * k), (x + a * s, y + b * s, z + .19 * k), iron) for a in (-1, 1) for b in (-1, 1)]; [qb(l, (s * 2, .010 * k, .010 * k), (x, y - s, z + q * k), iron) for q in (.14, .26)]; lathe(l, [(s * 1.5, .35 * k), (s * 1.5, .37 * k), (s * .5, .47 * k), (s * .25, .50 * k), (s * .25, .54 * k), (0, .55 * k)], (x, y, z), iron, 4); o = add(l, setm(sphere('fl', .042 * k, (x, y, z + .2 * k), 12, 8, (1, 1, 1.5)), flame)); o.visible_shadow = False; lamp((x, y, z + .2 * k), (120 if chain else 80) * k, '#ffa658', .05); chain and rod(l, [(x, y, z + .54 * k), (x, y, z + .54 * k + chain)], .01, iron, 4)
    for s in (-1, 1):
        A = [s * (.172 + i * .0735) for i in range(6)]
        for i, a in enumerate(A):
            p = at(a, 0, H0); end = i == 0
            if end: bx('col', (1.0, 1.0, 4.9), (p[0], p[1], H0 + 2.45), stone, (0, 0, -a), .03); bx('col', (1.16, 1.16, .5), (p[0], p[1], H0 + .25), stone, (0, 0, -a), .03); bx('col', (1.16, 1.16, .2), (p[0], p[1], H0 + 4.72), stone, (0, 0, -a), .03); [bx('col', (1.012, 1.012, .018), (p[0], p[1], H0 + z), iron, (0, 0, -a)) for z in np.arange(.92, 4.5, .44)]; fr = (p[0] - .52 * math.sin(a), p[1] - .52 * math.cos(a)); add('col', setm(cyl('dial', .30, .04, (*fr, H0 + 3.12), (math.pi / 2, 0, -a), 48), mk('face', '#8b909c', .6))); add('col', setm(torus('dr', .31, .035, (*fr, H0 + 3.12), 48, 8, rot=(math.pi / 2, 0, -a)), brass)); [bx('col', (.02, .05, .07), (fr[0] + .24 * math.sin(q) * math.cos(a), fr[1] - .24 * math.sin(q) * math.sin(a) - .01, H0 + 3.12 + .24 * math.cos(q)), iron, (0, q, -a)) for q in T(0, 2 * math.pi, 13)[1:]]; [bx('col', (.016, .05, w_h), (fr[0] + w_h / 2 * math.sin(q) * math.cos(a), fr[1] - .02, H0 + 3.12 + w_h / 2 * math.cos(q)), iron, (0, q, -a)) for w_h, q in ((.20, .9), (.14, -1.1))]
            else:
                prof = [(.47, 0), (.47, .16), (.42, .18), (.44, .28), (.36, .36), (.345, .42)]; seg = 48; lathe('col', prof, p, stone, 32); lathe('col', [(.29, 4.42), (.33, 4.46), (.33, 4.52), (.40, 4.64), (.40, 4.68)], p, stone, 32); bx('col', (.9, .9, .2), (p[0], p[1], H0 + 4.79), stone, (0, 0, -a), .02)
                def shaft(t, v): rr_ = .345 - .055 * v ** 1.6; rr_ *= 1 - .07 * (.5 + .5 * math.cos(t * 16)) ** 2.; return (p[0] + rr_ * math.cos(t), p[1] + rr_ * math.sin(t), H0 + .4 + 4.04 * v)
                add('col', setm(face_out(ring_sheet('sh', 128, 6, shaft)), stone))
        a0, a1 = A[0] - s * .022, A[-1] + s * .03; n = 22
        for u, v in zip(T(a0, a1, n + 1), T(a0, a1, n + 1)[1:]):             # beam in three steps, tooth row, roof edge
            m_ = (u + v) / 2; le = abs(v - u) * R0
            for w, h, z in ((.72, .30, 5.50), (.80, .28, 5.79), (1.16, .16, 6.12)): bx('col', (le * (1 + w / R0) + .012, w, h), at(m_, 0, z), stone, (0, 0, -m_)); 
            [bx('col', (.13, .9, .13), at(m_ + q * le / R0 * .25, 0, 5.98), stone, (0, 0, -m_)) for q in (-1, 1)]
            bx('col', (le + .02, 1.02, .05), at(m_, 0, 6.225), mk('snowcap', '#a9b2c4', .9), (0, 0, -m_))
        for i in (0, 2, 4): p = at((A[i] + A[i + 1]) / 2, 0, 4.02); lantern('col', *p, 1.5, .6); live('col', p[0], p[1], p[2] + .3, .7, .9, 'breathe', .7 + i * .13)
        p = at(A[0], 0, 6.25); lathe('col', [(.3, 0), (.3, .14), (.16, .2), (.12, .34)], p, stone, 20); add('col', setm(sphere('gl', .34, (p[0], p[1], 6.92), 28, 18), stone)); add('col', setm(torus('gr', .42, .022, (p[0], p[1], 6.92), 40, 6, rot=(.5, .3, 0)), brass))

    # ---- edge of the terrace: wall, three steps in the middle, balustrade on both sides with lanterns on the piers
    x0, x1 = -2.3, 2.9
    for i in range(3): bx('bal', (x1 - x0, .34, .15 * i + .10), ((x0 + x1) / 2, 7.60 + i * .34, .075 * i + .05), dark); bx('bal', (x1 - x0, .40, .05), ((x0 + x1) / 2, 7.58 + i * .34, .15 * i + .125), stone, bev=.012)
    for s, e in ((-1, x0), (1, x1)):
        X1 = s * 17.; c, w = (e + X1) / 2, abs(X1 - e); bx('bal', (w, .46, .42), (c, 8.42, .21), dark, bev=.02); bx('bal', (w, .52, .09), (c, 8.40, .455), stone, bev=.02); bx('bal', (w, .30, .13), (c, 8.42, 1.33), stone, bev=.03); bx('bal', (w, .36, .04), (c, 8.42, 1.41), stone, bev=.012); piers = [e + s * (.2 + k * 4.55) for k in range(4)]
        for x in np.arange(.65, w, .30):
            if min(abs(e + s * x - q) for q in piers) > .34: lathe('bal', [(.075, .50), (.075, .54), (.04, .57), (.088, .72), (.082, .80), (.042, 1.02), (.036, 1.14), (.06, 1.18), (.06, 1.27)], (e + s * x, 8.42, 0), stone, 14)
        for k, x in enumerate(piers):
            bx('bal', (.48, .50, 1.46), (x, 8.42, .73), stone, bev=.02); bx('bal', (.58, .60, .09), (x, 8.42, 1.49), stone, bev=.02); bx('bal', (.56, .58, .14), (x, 8.42, .07), stone, bev=.02)
            if k % 2 == 0: lantern('bal', x, 8.42, 1.535, 1.35); live('bal', x, 8.42, 1.8, .6, .8, 'breathe', .9 + k * .07 + (s > 0) * .05)
            else: lathe('bal', [(.12, 1.53), (.07, 1.6), (.20, 1.76), (.25, 1.92), (.19, 1.97), (.22, 2.03), (0, 2.0)], (x, 8.42, 0), stone, 24)

    # ---- on the court: a brass refractor on its pier, an orrery, two statues, a little old snow along the wall
    x, y = -7.3, 5.3; lathe('near', [(.52, 0), (.52, .10), (.40, .14), (.34, .24), (.26, .9), (.30, .98), (.30, 1.06)], (x, y, 0), stone, 28); lathe('near', [(.11, 1.06), (.09, 1.14), (.075, 1.5), (.12, 1.54), (.12, 1.62)], (x, y, 0), iron, 20); d = V((.80, .12, .46)).normalized(); c = V((x, y - .02, 1.78)); navy = mk('tube', '#1f2b3c', .42, .2)
    rod('near', [c - d * .86, c + d * .92], .115, navy, 28); rod('near', [c + d * .90, c + d * 1.22], .142, navy, 28); [rod('near', [c + d * a, c + d * (a + w)], q, brass, 28) for a, w, q in ((-.88, .05, .128), (-.30, .07, .126), (.18, .07, .126), (.88, .04, .150), (1.20, .035, .152))]; rod('near', [c - d * 1.02, c - d * .86], .075, brass, 20); rod('near', [c - d * 1.16, c - d * 1.02], .045, brass, 16); rod('near', [c - d * 1.24, c - d * 1.16], .056, iron, 16); u = V((0, -.05, .17)); rod('near', [c + u - d * .9, c + u - d * .25], .028, brass, 12); rod('near', [(x, y - .30, 1.60), (x, y + .5, 1.66)], .045, steel, 12); add('near', setm(cyl('cw', .13, .16, (x, y + .52, 1.66), (math.pi / 2, 0, 0), 24), iron)); add('near', setm(torus('whl', .17, .012, (x, y - .32, 1.52), 36, 6, rot=(math.pi / 2, 0, 0)), brass)); [rod('near', [(x - .17 * math.cos(a), y - .32, 1.52 - .17 * math.sin(a)), (x + .17 * math.cos(a), y - .32, 1.52 + .17 * math.sin(a))], .007, brass, 5) for a in (0, 1.05, 2.1)]
    x, y, z = 7.5, 5.3, 1.86; lathe('near', [(.55, 0), (.55, .10), (.42, .15), (.36, .24), (.27, .78), (.36, .88), (.38, .96)], (x, y, 0), stone, 28); lathe('near', [(.10, .96), (.05, 1.04), (.035, 1.42)], (x, y, 0), brass, 16); add('near', setm(torus('o', .80, .020, (x, y, z), 72, 8, rot=(math.pi / 2, 0, 0)), brass)); add('near', setm(torus('o2', .80, .016, (x, y, z), 72, 8, rot=(.28, .2, 0)), brass)); rod('near', [(x, y, 1.0), (x, y, 1.08)], .06, brass, 16)
    add('orb', setm(sphere('sun', .105, (x, y - .05, z), 24, 14), mk('sun', '#ffb95e', .4, 0, 2.6))); lamp((x, y - .5, z), 10, '#ffc060', .1)
    for r, a, q, c in ((.28, 20, .036, '#8a9ab0'), (.45, 150, .055, '#9a6a4a'), (.64, 265, .068, '#5f8a84')): a = math.radians(a); p = (x + r * math.cos(a), y - .05, z + r * math.sin(a)); rod('orb', [(x, y - .05, z), p], .008, brass, 6); add('orb', setm(sphere('pl', q, p, 18, 12), mk('pl' + c, c, .5)))
    for s in (-1, 1): x = s * 11.6; bx('near', (1.05, 1.05, .74), (x, 5.5, .37), stone, bev=.03); bx('near', (1.2, 1.2, .14), (x, 5.5, .07), stone, bev=.02); bx('near', (1.16, 1.16, .09), (x, 5.5, .76), stone, bev=.02); o = put('near', 'gothic_statue', (x, 5.5, .80), 2.0, -s * .35); setm(o, grime(tx('plastered_wall', 1.2, '#c3cbdd', bump=.6), .45, size=.5, low=.01, col='#1c2028')); lamp((x - s * 1.5, 4.2, .25), 30, '#ffc592', .12)
    sn = mk('snow', '#9fa9bd', .95)
    for i, (x, w) in enumerate(((-13.0, 2.9), (-5.6, 1.6), (10.3, 2.5))):                                   # what the sun has not reached
        def drift(u, v): a = (u - .5) * 2; e = (1 - a * a) ** .7 * (.75 + .5 * noise.noise(V((u * 5 + i * 3, 0, 1)))); return (x + a * w, 8.20 - v * .55 * e, (.24 * e * (1 - v) ** 1.5 * (.7 + .8 * abs(noise.noise(V((u * 9 + i, v * 2, 4.))))) + .05 * noise.noise(V((u * 22, v * 6, i)))) * min(1, (1 - abs(a)) * 6) - .012)
        add('bal', setm(sheet('dr', 60, 12, drift), sn))
    c = Cast('evening', 9, seed=5); [q.update(u) for q, u in zip(c, (dict(act='rail', kit='coat', top='#39414e', trim='#8a5a4a', hat='beanie', beard=.5, sex='male'), dict(act='fold', kit='coat', top='#6d5a45', sex='female', do='long', hat=None, beard=0), dict(act='pocket', kit='jacket', top='#4a5a5a', shirt='#9a9fa8'), dict(act='stand', kit='knit', top='#7c7464', print=None), dict(act='clap', kit='coat', top='#5a2f34', sex='female', do='bob', hat=None, beard=0), dict(act='phone', kit='hoodie', top='#37404a'), dict(act='hips', kit='coat', top='#8a8678', hat='cap'), dict(act='clap', kit='jacket', top='#2e3644', do='afro'), dict(act='rail', kit='knit', top='#4c5f74', sex='female', do='bun', beard=0)))]
    crowd(key, c, [(-12.6, -2.5, 9.2, .45, 9), (3.1, 12.6, 9.2, .45, 8), (-1.9, 2.5, 9.6, .45, 3), (-11.5, -3.2, 10.2, .45, 4), (3.6, 11.5, 10.2, .45, 4)], lite=12, mid=.7, lum=.066)
    end_walls('balustrade', stone); shards('stone', ('#767c8c', '#5b6170', '#8a90a0')); air(0, 9.0, .3, 30, .7, 'mist', '#a8b4cc', alpha=.06)
    for a in (-.30, -.17, -.04, .09, .22, .35, .48): o = setm(cyl('gob', .42, 7.4, (20 * math.sin(a) - 2., -8.6 + 20 - 20 * math.cos(a), 3.7), (0, 0, 0), 20), stone); o.visible_camera = o.visible_glossy = o.visible_diffuse = False; KIT['proxy'].append(o)      # the other half of the circle stands behind the camera: its columns lay long shadows over the chart
    sky('rogland_clear_night', .35, .6, tint=(.62, .74, 1.05)); sun(key, 2.7, '#cdd9ff', elev=36, size=.035); lamp((-9, -6, 9), 210, '#d4dcf2', 6, 'AREA', (0, 6, 1)); lamp((9, -5, 8), 150, '#dfe3ee', 6, 'AREA', (2, 7, 1)); lamp((-16, 6, 20), 2600, '#c4d0f4', 7, 'AREA', (4, 28, 3)); lamp((-30, 30, 40), 24000, '#c0ccf0', 14, 'AREA', (0, 70, 6))
    return dict(far=dict(y=90, soft=0, w=2000, q=60), star=dict(y=88, w=1200, soft=0, move=dict(mode='pass', x0=34, x1=-26, every=29, dur=.9)), peaks=dict(y=66, w=1700, q=54, soft=.3), town=dict(y=52, w=1700, q=58, soft=.3), woods=dict(y=40, w=1700, q=52, soft=.3), dome=dict(y=27, w=2100, q=66, soft=.3), col=dict(y=12, w=2400, q=62, soft=.15), bal=dict(y=8.5, w=2400, q=64), near=dict(y=5.3, w=2600, q=76, hi=.30), orb=dict(y=5.2, w=2600, q=76, hi=.30, move=dict(mode='spin', piv=(7.5, 5.25, 1.86), rate=.012)), ground=0)

def mast(x, y, h):
    m, k = pm('mst', '#3a3f48', .4, .8), pm('mstl', '#fff2d8', .4, 0, 14)
    for a in (-.7, 0, .7): rod('near', [(x, y, h * .35), (x + a, y + (.5 if a == 0 else -.2), 0)], .035, m, 8)
    rod('near', [(x, y, .2), (x, y, h)], .05, m, 10); rod('near', [(x - .8, y, h), (x + .8, y, h)], .04, m, 8)
    for q in (-.6, 0, .6): bx('near', (.46, .22, .36), (x + q, y - .05, h + .22), m, (.25, 0, 0), .03); bx('near', (.38, .02, .28), (x + q, y - .175, h + .19), k, (.25, 0, 0))
    lamp((x, y - .8, h), 220, '#ffe8c8', .4)
def delete_low(o, z):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < z], context='FACES'); bm.to_mesh(o.data); bm.free()

def launchpad():
    """GK-9: a working Mars base at low sun. Left a hall with its workshop open, right the rocket on its table and the service tower, between them a dusty gap to the mesas."""
    tube_ = tube; key = 'launchpad'; rr = random.Random(11); pi = math.pi; Eul = __import__('mathutils').Euler
    # ---- node helpers: M = one math node on numbers or sockets, over = paint a colour on top of what a material has
    def M(t, op, a, b=0., c=None):
        n = t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b) if c is None else (a, b, c)): (t.links.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v))
        return n.outputs[0]
    def mr(t, v, a, b, c=0., d=1.): n = t.nodes.new('ShaderNodeMapRange'); t.links.new(v, n.inputs['Value']); [setattr(n.inputs[k], 'default_value', q) for k, q in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d))]; return n.outputs[0]
    def wpos(t): g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], s.inputs[0]); return g.outputs['Position'], s.outputs
    def nz(t, p, scale, k=(1, 1, 1), detail=6): mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = k; t.links.new(p, mp.inputs[0]); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; t.links.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def over(m, fac, col, rough=None, metal=None):
        t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        for k, v in (('Base Color', col), ('Roughness', rough), ('Metallic', metal)):
            if v is None: continue
            s = b.inputs[k]; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA' if k == 'Base Color' else 'FLOAT'; i, j, o = (6, 7, 2) if k == 'Base Color' else (2, 3, 0); (t.links.new(s.links[0].from_socket, x.inputs[i]) if s.links else setattr(x.inputs[i], 'default_value', s.default_value)); (t.links.new(v, x.inputs[j]) if hasattr(v, 'links') else setattr(x.inputs[j], 'default_value', (*hexc(v), 1) if k == 'Base Color' else v)); t.links.new(fac, x.inputs[0]); t.links.new(x.outputs[o], s)
        return m
    def dusty(m, k, z1, col='#c4a084', e=.62):                               # air between us and far things: always k, more near the ground
        t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket; p, x = wpos(t); f = M(t, 'ADD', x[2], M(t, 'MULTIPLY', nz(t, p, .05), z1 * .8)); f = mr(t, f, 0, z1 * 1.4, 1., k); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*hexc(col), 1); em.inputs[1].default_value = e; mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(f, mx.inputs[0]); t.links.new(s, mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m
    def sanded(m, h=.5, k=.8): t = m.node_tree; p, x = wpos(t); return over(m, mr(t, M(t, 'ADD', x[2], M(t, 'MULTIPLY', nz(t, p, 2.2), h)), h * .35, h * 1.3, k, 0), '#a8623e', .95, 0.)   # rust-red dust on everything near the ground
    def hull(name, cx, cy, n, ring, col='#b9b4ac', soot=None, frost=None, metal=.85, rough=.46):
        """Steel skin of a round tank: rings and n panels round, each a little different, welds, streaks; burnt below soot, iced in the band frost."""
        m, t, b = nt(name); p, x = wpos(t); a = M(t, 'MULTIPLY', M(t, 'ARCTAN2', M(t, 'SUBTRACT', x[1], cy), M(t, 'SUBTRACT', x[0], cx)), n / (2 * pi)); v = M(t, 'DIVIDE', x[2], ring); fv = M(t, 'FLOOR', v); a = M(t, 'ADD', a, M(t, 'MULTIPLY', fv, .5)); cb = t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(M(t, 'FLOOR', a), cb.inputs[0]); t.links.new(fv, cb.inputs[1]); w = t.nodes.new('ShaderNodeTexWhiteNoise'); t.links.new(cb.outputs[0], w.inputs['Vector']); w = w.outputs['Value']
        b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Metallic'].default_value = metal; t.links.new(M(t, 'ADD', M(t, 'MULTIPLY', w, .16), M(t, 'ADD', M(t, 'MULTIPLY', nz(t, p, 1.5, (1, 1, .2)), .3), rough - .2)), b.inputs['Roughness'])
        over(m, mr(t, w, 0, 1, 0, .45), '#6e6a66'); over(m, mr(t, nz(t, p, 2.4, (1, 1, .10)), .5, .75, 0, .5), '#4a3c34')
        half = lambda u, k: M(t, 'MULTIPLY', M(t, 'ABSOLUTE', M(t, 'SUBTRACT', M(t, 'FRACT', u), .5)), k); sc_ = 1.; eu = mr(t, half(a, 1), .488, .5); ev = mr(t, half(v, 1), .488, .5); e = M(t, 'MAXIMUM', eu, ev); over(m, M(t, 'MULTIPLY', e, .75), '#2a2422', .7); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .6; bp.inputs['Distance'].default_value = .03; t.links.new(M(t, 'ADD', M(t, 'MULTIPLY', e, -1), M(t, 'MULTIPLY', nz(t, p, .9), .8)), bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
        if soot: f = M(t, 'ADD', x[2], M(t, 'MULTIPLY', nz(t, p, 1.3, (1.6, 1.6, .16)), 3.2)); over(m, mr(t, f, soot[0] + 1.6, soot[1] + 1.6, .92, 0), '#3b2a22', .62, .5)
        if frost: q = M(t, 'MULTIPLY', nz(t, p, 2.2, (1.8, 1.8, .2)), 2.4); f = M(t, 'MULTIPLY', mr(t, M(t, 'ADD', x[2], q), frost[0] + 1.1, frost[0] + 1.7), mr(t, M(t, 'ADD', x[2], M(t, 'MULTIPLY', nz(t, p, 6), .5)), frost[1], frost[1] + .35, 1, 0)); over(m, M(t, 'MULTIPLY', f, .8), '#c9cdd0', .85, 0.)
        return m
    def wrap(o, cx, cy, r, a0):                                              # bends flat lettering round an upright cylinder; a0 = where its middle sits
        p = co(o); a = a0 + p[:, 0] / r; q = r + .015 - p[:, 1]; set_co(o, np.stack([cx + np.cos(a) * q, cy + np.sin(a) * q, p[:, 2]], 1)); return o
    def put_at(o, loc, rot): o.matrix_world = Matrix.Translation(loc) @ Eul(rot).to_matrix().to_4x4(); return bake(o)
    def hlathe(layer, prof, loc, m, rot=(0, pi / 2, 0), seg=28): return put_at(lathe(layer, prof, (0, 0, 0), m, seg), loc, rot)
    def bar(layer, p, q, w, m): return rod(layer, [p, q], w * .7, m, 4)        # square section
    def pipe(layer, pts, r, m, every=2.4):                                   # a pipe with flanges
        P = [V(p) for p in pts]; [rod(layer, [a, b], r, m, 14) for a, b in zip(P, P[1:])]; [add(layer, setm(sphere('el', r * 1.04, tuple(q), 14, 8), m)) for q in P[1:-1]]      # straight lengths and elbows: one swept tube would pinch in the corners
        for a, b in zip(P, P[1:]):
            L = (b - a).length; d = (b - a) / max(L, 1e-4)
            if L < .8: continue
            for i in range(1, max(2, int(L / every))): c = a + d * (i * L / max(2, int(L / every))); rod(layer, [c - d * .025, c + d * .025], r * 1.5, m, 14)
    def wheelv(layer, c, r, m): add(layer, setm(torus('vw', r, .018, c, 20, 6, (pi / 2, 0, 0)), m)); [rod(layer, [(c[0] + math.cos(a) * r, c[1], c[2] + math.sin(a) * r), (c[0] - math.cos(a) * r, c[1], c[2] - math.sin(a) * r)], .010, m, 5) for a in (.4, 1.5, 2.6)]; rod(layer, [c, (c[0], c[1] + .22, c[2])], .016, m, 6)

    # ---- materials
    conc = sanded(grime(tx('concrete_wall_008', 2.6, '#a89a8e'), .55)); clad = grime(tx('corrugated_iron_03', 2.2, '#a39686', gloss=(.45, .8)), .55, 1.6, 1.0, '#3a2418'); roofm = tx('corrugated_iron_02', 2., '#8a7c70', gloss=(.45, .8)); rust = tx('rusty_metal_04', 2.2, '#b5a69a', metal=.25, gloss=(.5, .9)); plate = grime(tx('metal_plate_02', 2.6, '#c8b8a8', metal=.35, gloss=(.4, .75)), .4); shut = grime(tx('painted_metal_shutter', 1.9, '#9a8f84', gloss=(.45, .75)), .6, .8, 1.2, '#3a2418')
    steel = grime(pm('stl', '#6f6861', .45, .75), .5, .6, .6, '#3a2418'); dark = pm('dks', '#2a2624', .6, .4); galv = pm('glv', '#9a958e', .42, .85, vary=.5); white = grime(pm('wht', '#bdb4a8', .55, .1, vary=.35), .6, .9, .8, '#4a2c1c'); oxide = grime(pm('oxd', '#8a3a26', .6, .1, vary=.4), .5, .7, .6, '#2a1610'); ochre = grime(pm('och', '#a87a2c', .6, .1, vary=.4), .5, .7, .5, '#2a1c10'); hose = pm('hos', '#1c1a1a', .6); foil = pm('foi', '#a8987c', .42, .85, vary=.5); lit = pm('tub', '#fff0d8', .4, 0, 8)

    # ---- floor: poured slabs, sand drifting in from the back, a worn landing mark
    drift = lambda X, Y: np.clip((vnoise(X, Y * 1.9, 3.4, 5, 4) - (.83 - .095 * np.clip(Y - .5, 0, 5.2) - .05 * np.clip(abs(X) - 6.5, 0, 5))) / .10, 0, 1)
    floor('hangar_concrete_floor', 4., '#fff0e0', gloss=.03, relief=.012, stain=.26, mark='crack', far=0, b=dict(name='red_sand', size=2.6, tint='#a08a7a', sat=.5, gloss=0, relief=.02, where=drift))
    for i in range(-3, 4): line(i * 5. + 1.2, -6, i * 5. + 1.2, 11, .022, '#75655a', .0)
    for y in (-2.6, 1.9, 6.4): line(-20, y, 20, y, .022, '#75655a', .0)
    hoop(0, .1, 2.6, .17, '#b3a594'); hoop(0, .1, 2.22, .05, '#b3a594'); [line(math.cos(a) * 2.85, .1 + math.sin(a) * 2.85, math.cos(a) * 3.35, .1 + math.sin(a) * 3.35, .15, '#b3a594') for a in (0, pi / 2, pi, 1.5 * pi)]; [letters(*q, '#b3a594') or bpy.context.view_layer.update() for q in (('GK-9', 0, -.05, 1.25), ('PAD 2', -5.9, 2.55, .55), ('KEEP CLEAR', 6.3, 2.55, .45))]
    for i in range(-22, 23): x = i * .62; paint([(x, 3.3), (x + .31, 3.3), (x + .53, 3.58), (x + .22, 3.58)], '#a8803a')
    for o in (0, 1.02):                                                     # one set of wheel tracks swings out of the hall door and across to the rocket
        Q = [(-9.5 + 1.0 * i, 6.3 + o * .95 - 4.6 * math.exp(-((i - 9.) / 5.2) ** 2)) for i in range(21)]; [paint([(a[0], a[1] - .09), (b[0], b[1] - .09), (b[0], b[1] + .09), (a[0], a[1] + .09)], '#6e5a4c') for a, b in zip(Q, Q[1:])]

    # ---- far: sky, mesas, the next pad
    def strata(name, k, z1):
        m, t, b = nt(name); p, x = wpos(t); b.inputs['Roughness'].default_value = .95; b.inputs['Base Color'].default_value = (*hexc('#96583a'), 1); wv = M(t, 'ADD', M(t, 'MULTIPLY', x[2], 1.), M(t, 'MULTIPLY', nz(t, p, .08), 5)); cb = t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(wv, cb.inputs[2]); n = nz(t, cb.outputs[0], .55, detail=3); over(m, mr(t, n, .42, .6), '#6e3a28'); over(m, mr(t, nz(t, cb.outputs[0], 1.4, detail=2), .55, .7, 0, .7), '#b9835c'); g = nz(t, p, .35, detail=9); over(m, mr(t, g, .5, .72, 0, .6), '#4f2c20'); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 1; bp.inputs['Distance'].default_value = 1.2; t.links.new(g, bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); return dusty(m, k, z1)
    def mesa(layer, y, h, seed, m, x=78, cut=.5, n=620):
        nn = lambda a, b=0.: noise.noise(V((a, b + seed * 3.7, seed)))
        def f(u, v):
            X = (u - .5) * 2 * x; top = smoothstep(-.10, .10, nn(X * .035) + .25 * nn(X * .11, 5)); pk = .30 + .70 * top + .10 * nn(X * .3, 9) + .03 * nn(X * 1.4, 2); g = abs(nn(X * .22, 3)) * 1.7 + abs(nn(X * .7, 6)) * .6; H = h * pk; c = H * (.45 + .1 * nn(X * .5, 8))
            if v < .55: q = v / .55; z = c * q ** 1.25; d = h * 1.1 * (1 - q)
            elif v < .8: q = (v - .55) / .25; z = c + (H - c) * q; d = -h * .10 * q
            else: q = (v - .8) / .2; z = H + .05 * h * nn(X * .2, q); d = -h * (.1 + q)
            gy = g * h * .30 * (1 if v < .8 else .6) * min(1, .25 + v * 1.4); return (X + .6 * nn(X * .5, v * 4), y - d + gy, z - .4 + .25 * nn(X * .9, v * 9))
        return add(layer, setm(sheet('mesa', n, 46, f), m))
    mesa('ridge', 84, 17, 2.3, strata('str2', .62, 14)); mesa('base', 62, 7.5, 5.1, strata('str1', .34, 5.5))
    dune = dusty(grime(tx('red_sand', 6, '#a8684a'), .25, 6, 0, '#5a3022', False), .25, .6); add('base', setm(sheet('dune', 200, 30, lambda u, v: ((u - .5) * 130, 40 + v * 18, -.5 + v * 1.5 + .55 * noise.noise(V((u * 15, v * 4, 2))) + .12 * noise.noise(V((u * 60, v * 14, 7))))), dune))
    fm, fd = dusty(pm('farw', '#a89a8c', .6, .2), .34, 4), dusty(pm('fard', '#4a3c36', .7, .3), .34, 4)
    lathe('base', [(.5, 1.6), (1.3, 1.9), (1.3, 15), (1.15, 17), (.75, 19), (0, 20.5)], (-8.6, 57, 0), fm, 30); bx('base', (5, 4, 1.6), (-8.6, 57, .8), fd); [lathe('base', [(1.32, z), (1.32, z + .5)], (-8.6, 57, 0), fd, 30) for z in (6, 11.5)]
    for a in (-1, 1): [rod('base', [(-11.6 + a * .8, 57 + b * .8, 0), (-11.6 + a * .8, 57 + b * .8, 20)], .11, fd, 4) for b in (-1, 1)]
    for i in range(10): bx('base', (1.9, 1.9, .12), (-11.6, 57, 2 * i + 2), fd); [rod('base', [(-11.6 - a * .8, 56.2, 2 * i), (-11.6 + a * .8, 56.2, 2 * i + 2)], .07, fd, 4) for a in (-1, 1)]
    bx('base', (2.2, .5, .4), (-10.4, 57, 12.4), fd)
    for x, y, r in ((3.6, 52, 2.6), (8.2, 54, 3.4), (-2.4, 55, 2.0)): add('base', setm(sphere('dm', r, (x, y, 0), 36, 20, (1, 1, .78)), fm)); [add('base', setm(torus('dr', r * 1.005, .07, (x, y, 0), 40, 6, (pi / 2, 0, a)), fd)) for a in (0, pi / 3, -pi / 3)]; bx('base', (1.3, 1.6, 1.5), (x - r * .9, y - r * .55, .7), fm, (0, 0, -.5), .15)
    rod('base', [(5.9, 52.5, .9), (4.6, 52.3, .9)], .7, fm, 14); rod('base', [(14, 54, 0), (14, 54, 3.4)], .2, fd, 8); put_at(lathe('base', [(0, 0), (1.3, .32), (2.3, 1.0), (2.34, 1.0), (1.3, .25), (0, -.1)], (0, 0, 0), fm, 30), (14, 54, 4.2), (.75, .4, 0)); rod('base', [(14, 54, 4.2), (14.6, 52.6, 5.6)], .06, fd, 5)
    m, t, b = nt('marssky'); t.nodes.remove(b); o_ = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); em = t.nodes.new('ShaderNodeEmission'); t.links.new(em.outputs[0], o_.inputs[0]); p, x = wpos(t); rp = t.nodes.new('ShaderNodeValToRGB'); z_ = M(t, 'ADD', x[2], M(t, 'MULTIPLY', M(t, 'SUBTRACT', nz(t, p, .012, (1, 1, 5)), .5), 60)); t.links.new(mr(t, z_, 0, 130), rp.inputs[0]); cr = rp.color_ramp; cr.elements[0].color = (*hexc('#e0c6ac'), 1); cr.elements[1].color = (*hexc('#8a6656'), 1); e1 = cr.elements.new(.28); e1.color = (*hexc('#cfa584'), 1); e2 = cr.elements.new(.6); e2.color = (*hexc('#ab8068'), 1)
    t.links.new(rp.outputs[0], em.inputs[0]); cl = nz(t, p, .016, (1, 1, 3.4), 9); t.links.new(mr(t, cl, .36, .78, .60, .92), em.inputs[1]); add('far', setm(from_data('bd', [(-420, 330, -20), (420, 330, -20), (420, 330, 320), (-420, 330, 320)], [(0, 1, 2, 3)], False), m)); add('far', setm(sphere('moon', 3.2, (52, 300, 118), 24, 16, (1.15, 1, .9)), dusty(pm('moon', '#a08a78', .9, vary=.6), .6, 1)))

    # ---- the rocket on its table
    X, Y, Rk = 11.6, 27., 2.; sk = hull('sk', X, Y, 24, 1.25, '#b4aea6', (3, 8.5), (14.2, 17.5)); skirt = grime(tx('rusty_metal_04', 2.4, '#8a7468', metal=.4, gloss=(.5, .9)), .5)
    prof = [(Rk, 3.0)];
    for i in range(14): z = 3.0 + i * 1.25; prof += [(Rk + .018, z + .03), (Rk + .018, z + .09), (Rk, z + .11), (Rk, z + 1.23)]
    lathe('rocket', prof + [(Rk, 21), (Rk * .94, 23), (Rk * .76, 25), (Rk * .45, 26.8), (0, 28)], (X, Y, 0), sk, 96)
    lathe('rocket', [(Rk * .80, 2.5), (Rk * 1.05, 2.55), (Rk * 1.05, 3.2), (Rk, 3.3)], (X, Y, 0), skirt, 72); lathe('rocket', [(0, 2.62), (Rk * .9, 2.62)], (X, Y, 0), dark, 40)
    for k in range(6):                                                      # engine bells with cooling ribs
        a = k * pi / 3 + .25; c = (X + math.cos(a) * 1.15, Y + math.sin(a) * 1.15, 0); q = [(.16, 2.75), (.20, 2.5), (.30, 2.2), (.40, 1.85), (.46, 1.5)]; lathe('rocket', q + [(.43, 1.5), (.14, 2.7)], c, rust, 26); [lathe('rocket', [(r_ + .0, z), (r_ + .03, z + .02), (r_ + .0, z + .05)], c, steel, 22) for r_, z in ((.445, 1.58), (.405, 1.82), (.345, 2.04), (.275, 2.28))]
    for k in range(4):                                                      # fins: thin plates with a fairing at the root
        a = k * pi / 2 + .42; c, s = math.cos(a), math.sin(a); W = lambda r, z: (X + c * r, Y + s * r, z); add('rocket', setm(solidify(from_data('fin', [W(Rk * .98, 2.9), W(Rk * 1.72, 2.5), W(Rk * 1.72, 4.2), W(Rk * .98, 7.4)], [(0, 1, 2, 3)], False), .07, 0), oxide)); rod('rocket', [W(Rk * 1.0, 2.9), W(Rk * 1.03, 5.4), W(Rk * .99, 7.6)], .13, sk, 8); rod('rocket', [W(Rk * 1.72, 2.45), W(Rk * 1.72, 4.25)], .05, steel, 6); [rod('rocket', [W(Rk, 3.2 + i * .9), W(Rk * 1.72, 2.9 + i * .42)], .045, oxide, 5) for i in range(4)]
    for i in range(72): a = i * pi / 36; rod('rocket', [(X + math.cos(a) * (Rk + .02), Y + math.sin(a) * (Rk + .02), 8.1), (X + math.cos(a) * (Rk + .02), Y + math.sin(a) * (Rk + .02), 9.25)], .035, sk, 4)
    for i in range(20):                                                     # roll pattern
        for j in range(2):
            a0 = i * pi / 10; P = [(X + math.cos(a0 + q * pi / 50) * (Rk + .022), Y + math.sin(a0 + q * pi / 50) * (Rk + .022), 12.9 + j * .55 + h_ * .55) for h_ in (0, 1) for q in range(6)]; (add('rocket', setm(from_data('rl', P, [(q, q + 1, q + 7, q + 6) for q in range(5)], True), oxide if False else dark)) if (i + j) % 2 else None)
    for s_, z in (('G', 12.1), ('K', 11.1), ('-', 10.42), ('9', 9.85)): wrap(text('rocket', s_, (0, 0, z), 1.15, oxide, depth=.005, font='Oswald.ttf'), X, Y, Rk, -1.72)
    for a, w_ in ((-2.35, .16), (-.95, .10)): c, s = math.cos(a), math.sin(a); rod('rocket', [(X + c * (Rk + .05), Y + s * (Rk + .05), 3.4), (X + c * (Rk + .05), Y + s * (Rk + .05), 20)], w_, sk, 4); [rod('rocket', [(X + c * (Rk + .05) - s * .22, Y + s * (Rk + .05) + c * .22, z), (X + c * (Rk + .1) + s * .22, Y + s * (Rk + .1) - c * .22, z)], .05, dark, 4) for z in np.arange(4, 19, 1.25)]      # cable trays
    c_ = (X + math.cos(-1.16) * Rk, Y + math.sin(-1.16) * Rk, 7.2); add('rocket', setm(torus('ht', .46, .05, c_, 30, 8, (pi / 2, 0, -1.16 + pi / 2)), steel))
    bx('rocket', (8.2, 6.6, .9), (X, Y, .45), conc, bev=.08); lathe('rocket', [(2.0, .9), (2.9, .9), (2.9, 1.25), (2.0, 1.25)], (X, Y, 0), rust, 40)
    for k in range(6): a = k * pi / 3 + .78; c, s = math.cos(a), math.sin(a); bar('rocket', (X + c * 2.5, Y + s * 2.5, 1.2), (X + c * 2.12, Y + s * 2.12, 3.1), .22, steel); bar('rocket', (X + c * 2.9, Y + s * 2.9, 1.2), (X + c * 2.2, Y + s * 2.2, 2.6), .10, steel)
    # service tower: square tube, grating floors, rails, stairs, lift shaft, pipes, two arms
    gx, gy, w, fh, N = 6.1, 27.2, 1.65, 2.55, 8; H = fh * N; stw = grime(pm('stw', '#85675a', .6, .3, vary=.4), .5, .7, .6, '#2a1610')
    bx('rocket', (4.4, 4.4, .5), (gx, gy, .25), conc, bev=.05); [bx('rocket', (.28, .28, H), (gx + a * w, gy + b_ * w, H / 2 + .4), stw) for a in (-1, 1) for b_ in (-1, 1)]
    for i in range(N + 1):
        z = .5 + i * fh
        for b_ in (-1, 1): qb('rocket', (2 * w, .14, .22), (gx, gy + b_ * w, z), stw); qb('rocket', (.14, 2 * w, .22), (gx + b_ * w, gy, z), stw)
        if i: 
            qb('rocket', (2 * w + .5, 2 * w + .5, .05), (gx, gy, z + .14), dark)
            for b_ in (-1, 1): [rod('rocket', [(gx - w - .22, gy + b_ * (w + .22), z + q), (gx + w + .22, gy + b_ * (w + .22), z + q)], .024, galv, 5) for q in (.68, 1.2)]; [rod('rocket', [(gx + b_ * (w + .22), gy - w - .22, z + q), (gx + b_ * (w + .22), gy + w + .22, z + q)], .024, galv, 5) for q in (.68, 1.2)]
            [rod('rocket', [(gx + a * (w + .22), gy - w - .22, z + .1), (gx + a * (w + .22), gy - w - .22, z + 1.2)], .026, galv, 5) for a in (-1, -.5, 0, .5, 1)]
        if i < N:
            s = 1 if i % 2 else -1; bar('rocket', (gx - w, gy + w, z), (gx, gy + w, z + fh), .11, stw); bar('rocket', (gx + w, gy + w, z), (gx, gy + w, z + fh), .11, stw); bar('rocket', (gx - w, gy - w, z), (gx - w, gy + w, z + fh), .11, stw); bar('rocket', (gx + w, gy + w, z), (gx + w, gy - w, z + fh), .11, stw)
            for q in (-.36, .36): bar('rocket', (gx - s * 1.2, gy - .9 + q, z + .15), (gx + s * 1.2, gy - .9 + q, z + fh + .15), .05, galv)
            [qb('rocket', (.20, .72, .03), (gx - s * 1.2 + s * 2.4 * (k + .5) / 12, gy - .9, z + .15 + fh * (k + .5) / 12), galv) for k in range(12)]; rod('rocket', [(gx - s * 1.2, gy - 1.28, z + 1.1), (gx + s * 1.2, gy - 1.28, z + fh + 1.1)], .022, galv, 5)
            if i in (1, 3, 4): qb('rocket', (.5, .07, .07), (gx - .7 * s, gy - w - .02, z + fh - .2), lit); lamp((gx - .5 * s, gy - w + .3, z + fh - .5), 55, '#ffd9a8', .2)
    for q, r_, mm in ((-.5, .13, foil), (-.1, .09, white), (.2, .09, oxide), (.55, .15, galv)): pipe('rocket', [(gx + w + .35, gy + q, .6), (gx + w + .35, gy + q, H)], r_, mm, 2.55)
    bx('rocket', (1.5, 1.3, H), (gx - .4, gy + .9, H / 2 + .4), grime(pm('shft', '#6a5a50', .7, .3), .5))
    for z, ln in ((6.9, 3.3), (14.3, 3.3)):                                  # swing arms: a box truss with hoses sagging to the hull
        x0 = gx + w; x1 = x0 + ln - .55
        for a, b_ in ((0, -.5), (0, .5), (1.3, -.5), (1.3, .5)): bar('rocket', (x0, gy + b_, z + a), (x1, gy + b_, z + a), .11, stw)
        n = 4; [bar('rocket', (x0 + (x1 - x0) * i / n, gy - .5, z + 1.3 * (i % 2)), (x0 + (x1 - x0) * (i + 1) / n, gy - .5, z + 1.3 * ((i + 1) % 2)), .07, stw) for i in range(n)]; [bar('rocket', (x0 + (x1 - x0) * i / n, gy - .5, z), (x0 + (x1 - x0) * i / n, gy - .5, z + 1.3), .07, stw) for i in range(n + 1)]; qb('rocket', (x1 - x0, 1.0, .05), ((x0 + x1) / 2, gy, z + .05), dark); bx('rocket', (.5, 1.1, 1.1), (x1, gy, z + .65), white, bev=.05)
        for q, d in ((-.55, .7), (-.35, 1.05), (.2, .85)): rod('rocket', [(x0 + .1 + (x1 + .5 - x0) * u, gy + q - .1, z - .1 - d * math.sin(pi * u) + .3 * u) for u in np.linspace(0, 1, 15)], .05, hose, 7)
    add('rocket', setm(sphere('bcn', .17, (gx - w, gy - w, .5 + 5 * fh + 1.35), 12, 8), pm('bcn', '#ff3a22', .5, 0, 16))); live('rocket', gx - w, gy - w, .5 + 5 * fh + 1.35, 1.2, 1.2, 'blink', .8)
    # ground pipes from the hall to the pad, with a loop over the road
    for i, (r_, mm, q) in enumerate(((.20, foil, 0), (.13, white, .5), (.13, oxide, .85))):
        y = 20.5 + q; z = .62; pipe('rocket', [(-13, y, z), (1.2, y, z), (1.2, y, 3.5 + i * .02), (4.0, y, 3.5 + i * .02), (4.0, y, z), (9.4, y, z), (10.2, y + 1.6, z), (10.2, 24.5, 1.0)], r_, mm, 2.6)
    for x in np.arange(-12, 9, 2.1): (qb('rocket', (.18, 1.5, .40), (x, 20.9, .2), conc) if not .9 < x < 4.3 else None)
    for x in (1.2, 4.0): [bx('rocket', (.16, .16, 3.5), (x + .3 * (1 if x > 2 else -1), 20.3 + q, 1.75), steel) for q in (0, 1.2)]

    def rover(layer, cx, cy, deg):
        with turned(layer, cx, cy, deg):
            G = lambda x, y_, z: (cx + x, cy + y_, z)
            for s in (-1, 1):
                for x in (-1.25, -.05, 1.2):
                    c = G(x, s * .92, .42); put_at(lathe(layer, [(.14, -.15), (.30, -.16), (.385, -.15), (.40, -.10), (.40, .10), (.385, .15), (.30, .16), (.14, .15)], (0, 0, 0), hose, 30), c, (pi / 2, 0, 0)); put_at(lathe(layer, [(0, -.12), (.10, -.12), (.14, -.05), (.27, -.02), (.29, -.13)], (0, 0, 0), galv, 24), c, (pi / 2, 0, 0) if s < 0 else (-pi / 2, 0, 0))
                    for k in range(20): a = k * pi / 10; qb(layer, (.05, .31, .045), (c[0] + math.cos(a) * .405, c[1], c[2] + math.sin(a) * .405), hose, math.atan2(-math.cos(a), -math.sin(a)))
                    rod(layer, [G(x, s * .70, .42), G(x, s * .56, .44)], .07, steel, 10)
                bar(layer, G(-1.25, s * .62, .46), G(-.65, s * .62, .86), .09, steel); bar(layer, G(-.05, s * .62, .46), G(-.65, s * .62, .86), .09, steel); bar(layer, G(-.65, s * .62, .86), G(1.2, s * .62, .50), .10, steel)
            bx(layer, (3.1, 1.15, .34), G(0, 0, .86), dark, bev=.05); P = [(-1.45, 1.0), (1.35, 1.0), (1.62, 1.28), (1.42, 1.62), (.95, 2.02), (-1.25, 2.02), (-1.55, 1.75)]; n = len(P); o = from_data('cab', [G(a, s * .68, b_) for s in (-1, 1) for a, b_ in P], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], False); bevel(o, .06, 3); add(layer, setm(face_out(o), white))
            gl = pm('rvg', '#15130f', .08, .2); o = from_data('ws', [G(a, s * .56, b_) for s in (-1, 1) for a, b_ in ((1.455, 1.60), (1.02, 1.98))], [(0, 1, 3, 2)], False); [v for v in [solidify(o, .03, 0)]]; add(layer, setm(o, gl))
            for a, l_ in ((.55, .62), (-.25, .62)): bx(layer, (l_, 1.40, .36), G(a, 0, 1.70), gl, bev=.03)
            bx(layer, (.03, 1.385, .8), G(.15, 0, 1.45), dark); bx(layer, (2.9, 1.39, .11), G(-.02, 0, 1.27), oxide, bev=.005); text(layer, 'GK-9', G(-1.02, -.70, 1.55), .24, oxide, depth=.004, font='Oswald.ttf')
            bx(layer, (1.9, 1.1, .05), G(-.35, 0, 2.16), steel, bev=.01); [rod(layer, [G(a, s * .5, 2.0), G(a, s * .5, 2.16)], .02, steel, 5) for a in (-1.1, .4) for s in (-1, 1)]; bx(layer, (.62, .5, .3), G(-.9, .1, 2.33), ochre, bev=.03); bx(layer, (.5, .42, .24), G(-.2, -.15, 2.30), dark, bev=.03); rod(layer, [G(-1.3, .4, 2.1), G(-1.35, .4, 3.3)], .012, dark, 4); hlathe(layer, [(.11, -.5), (.13, -.45), (.13, .45), (.11, .5)], G(.35, .3, 2.31), foil)
            for s in (-.45, .45): put_at(lathe(layer, [(.0, .0), (.08, .0), (.09, .07), (.07, .07)], (0, 0, 0), galv, 16), G(1.62, s, 1.12), (0, pi / 2, 0)); put_at(lathe(layer, [(0, 0), (.065, 0)], (0, 0, 0), pm('hl', '#ffe8c8', .3, 0, 3.), 14), G(1.695, s, 1.12), (0, pi / 2, 0))
    rod('sock', [(.8, 20, .0), (.8, 20, 6.6)], .05, galv, 8); add('sock', setm(torus('so', .27, .02, (.98, 20, 6.35), 20, 6, (0, pi / 2, 0)), steel))      # windsock
    for i in range(5): u = [V((1. + .36 * (i + q), 20 - .05 * (i + q), 6.35 - .018 * (i + q) ** 2)) for q in (0, .5, 1)]; add('sock', setm(tube_('ws', u, [.27 - .035 * (i + q) for q in (0, .5, 1)]), white if i % 2 else oxide))
    # ---- the hall, turned so that its end runs back into the gap
    lay = 'hall'; x0, x1, y, h = -19., -3.6, 13., 5.9
    with turned(lay, -4, 13, 17):
        holes = [(-9.6, 2.15, 5.0, 3.7), (-5.0, 1.45, 1.1, 2.3)]; wall(lay, x0, x1, .3, h, y, .25, clad, holes); bx(lay, (x1 - x0, 9, .25), ((x0 + x1) / 2, y + 4.6, h + .05), roofm); bx(lay, (.25, 9, h), (x1 - .12, y + 4.6, h / 2), clad)
        for a, b_ in ((x0, -12.1), (-7.1, -5.55), (-4.45, x1)): bx(lay, (b_ - a, .36, .55), ((a + b_) / 2, y - .02, .27), conc, bev=.03)
        for x in np.arange(x0 + .1, x1 + .1, 3.05):
            if not -12 < x < -7.2: qb(lay, (.22, .05, h), (x, y - .17, h / 2), steel); qb(lay, (.05, .2, h), (x, y - .09, h / 2), steel); qb(lay, (.34, .16, .05), (x, y - .1, .58), steel)
        for x in (-12.25, -6.95): bx(lay, (.32, .42, 4.15), (x, y - .1, 2.08), ochre, bev=.02); [qb(lay, (.325, .43, .28), (x, y - .1, .4 + k * .6), dark) for k in range(3)]
        bx(lay, (5.6, .5, .55), (-9.6, y - .14, 4.25), steel, bev=.03); bx(lay, (5.0, .06, 1.35), (-9.6, y + .05, 3.4), shut); bx(lay, (5.0, .09, .14), (-9.6, y + .05, 2.74), ochre, bev=.01)
        wk, wf = grime(pm('wkw', '#857868', .9, vary=.3), .5), pm('wkf', '#3c332c', .6, vary=.4); [bx(lay, d, c, m_) for d, c, m_ in (((6.4, .1, 4.4), (-9.6, y + 7.6, 2.2), wk), ((.1, 7.4, 4.4), (-12.8, y + 3.9, 2.2), wk), ((.1, 7.4, 4.4), (-6.4, y + 3.9, 2.2), wk), ((6.4, 7.4, .1), (-9.6, y + 3.9, 4.45), dark), ((6.4, 7.4, .1), (-9.6, y + 3.9, .0), wf))]
        for q in (1.6, 4.6): [qb(lay, (1.5, .14, .07), (-9.6 + e, y + q, 4.2), lit) for e in (-1.5, 1.5)]; lamp((-9.6, y + q, 3.9), 75, '#ffe0b4', .9)
        for z_ in (.55, 1.25, 1.95, 2.65): qb(lay, (4.6, .5, .05), (-9.9, y + 7.25, z_), steel); [qb(lay, (rr.uniform(.14, .42), .4, rr.uniform(.14, .46)), (-12. + k * .46, y + 7.2, z_ + .2), rr.choice((ochre, oxide, galv, white, dark, steel))) for k in range(10) if rr.random() < .8]
        [qb(lay, (.07, .5, 3), (x, y + 7.25, 1.5), steel) for x in (-12.2, -9.9, -7.6)]; qb(lay, (6.3, .22, .3), (-9.6, y + 2.6, 3.75), ochre); rod(lay, [(-8.1, y + 2.6, 3.6), (-8.1, y + 2.6, 2.5)], .015, dark, 5); bx(lay, (.26, .2, .34), (-8.1, y + 2.6, 2.4), ochre, bev=.03); bx(lay, (1.6, .7, .9), (-7.3, y + 1.3, .5), oxide, bev=.02); bx(lay, (.7, .5, .5), (-7.4, y + 1.3, 1.2), steel, bev=.03); rover(lay, -10.1, y + 3.4, 62)
        bx(lay, (1.1, .07, 2.2), (-5.0, y + .12, 1.4), oxide, bev=.01); bx(lay, (.34, .03, .42), (-5.0, y + .07, 1.95), pm('dw', '#c8a878', .3, 0, 1.0)); qb(lay, (.03, .08, .2), (-4.62, y + .05, 1.35), galv); bx(lay, (1.5, .8, .07), (-5.0, y - .4, 2.85), steel, (.1, 0, 0)); bx(lay, (1.5, 1.0, .28), (-5.0, y - .5, .14), conc, bev=.02)
        text(lay, 'MEGACLUSTER', (-9.6, y - .09, 5.16), .78, pm('sgn', '#b8ab98', .7), depth=.03, font='Oswald.ttf'); text(lay, '09', (-14.3, y - .06, 3.2), 2.1, pm('sgo', '#8a5a40', .8), depth=.01, font='Oswald.ttf')
        qb(lay, (x1 - x0 + .3, .24, .2), ((x0 + x1) / 2, y - .14, h + .02), steel); [pipe(lay, [(x, y - .14, h - .1), (x, y - .14, .5), (x + .3, y - .3, .25)], .07, galv, 1.8) for x in (-16.9, -4.05)]
        for z_, mm in ((4.72, galv), (4.62, hose)): rod(lay, [(-7.0, y - .22, z_ - .3), (-3.7, y - .22, z_ - .3)], .04, mm, 6)
        qb(lay, (3.2, .22, .05), (-5.3, y - .2, 4.25), galv); rod(lay, [(-6.3, y - .1, 4.2), (-6.3, y - .1, 1.8)], .03, hose, 5); bx(lay, (.55, .26, .75), (-6.3, y - .13, 1.55), white, bev=.02); bx(lay, (.4, .2, .5), (-13.1, y - .13, 1.5), oxide, bev=.02)
        for x in (-16.4, -14.9): put(lay, 'exterior_aircon_unit', (x, y - .45, 1.0 if x < -16 else 1.0), .95, 0)
        for x in (-12.9, -6.3): rod(lay, [(x, y - .05, 4.0), (x, y - .5, 4.15)], .025, steel, 6); lathe(lay, [(.04, .15), (.20, .0), (.19, -.01), (.02, .1)], (x, y - .5, 4.02), dark, 16); add(lay, setm(sphere('wb', .07, (x, y - .5, 4.0), 12, 8), lit)); lamp((x, y - .55, 3.85), 70, '#ffcf98', .15)
        # roof: vents, a duct, rail, whip aerials
        for x, r_ in ((-17, .45), (-12.6, .38), (-8.2, .45)): lathe(lay, [(r_ * .7, h), (r_ * .7, h + .5), (r_, h + .62), (r_ * 1.05, h + .85), (r_ * .8, h + 1.1), (0, h + 1.2)], (x, y + 2.2, 0), galv, 20)
        bx(lay, (3.2, 2, 1.5), (-5.4, y + 3.2, h + .8), plate, bev=.04); [qb(lay, (.95, .05, .09), (-6.4 + k % 3 * 1.02, y + 2.17, h + .45 + k // 3 * .16), dark) for k in range(18)]; pipe(lay, [(-7, y + 3, h + .8), (-10.6, y + 3, h + .8), (-10.6, y + 3, h + .1)], .28, galv, 1.2)
        [rod(lay, [(x0, y + .1, h + q), (x1, y + .1, h + q)], .022, galv, 5) for q in (.6, 1.1)]; [rod(lay, [(x, y + .1, h), (x, y + .1, h + 1.1)], .024, galv, 5) for x in np.arange(x0, x1, 1.5)]; rod(lay, [(-4.2, y + 1, h), (-4.2, y + 1, h + 5)], .035, steel, 6); [rod(lay, [(-4.2 - q, y + 1, h + 3.4 + q), (-4.2 + q, y + 1, h + 3.4 + q)], .015, galv, 4) for q in (.3, .5, .7)]
        for s in (-.22, .22): rod(lay, [(-3.9 + s - .5, y - .3, .6), (-3.9 + s - .5, y - .3, h + .9)], .022, ochre, 5)
        [rod(lay, [(-4.62, y - .3, .8 + k * .3), (-4.18, y - .3, .8 + k * .3)], .014, ochre, 4) for k in range(19)]
    # ---- cryo tanks on the right edge
    for cx, cy, r_, hh in ((15.2, 16.5, 1.45, 5.6), (18.9, 16.9, 1.45, 5.6)):
        tk = hull('tk%d' % cx, cx, cy, 10, 1.4, '#b0a89c', metal=.25, rough=.5); lathe(lay, [(.0, .95), (r_ * .6, 1.02), (r_ * .93, 1.25), (r_, 1.6), (r_, hh), (r_ * .93, hh + .35), (r_ * .6, hh + .58), (0, hh + .66)], (cx, cy, 0), tk, 56)
        for k in range(6): a = k * pi / 3 + .3; c, s = math.cos(a), math.sin(a); bar(lay, (cx + c * r_ * .98, cy + s * r_ * .98, 2.0), (cx + c * r_ * 1.02, cy + s * r_ * 1.02, 0), .16, steel); bx(lay, (.45, .45, .18), (cx + c * r_ * 1.02, cy + s * r_ * 1.02, .09), conc)
        for z_ in (2.1, 4.9): add(lay, setm(torus('tr', r_ + .02, .05, (cx, cy, z_), 48, 8), steel))
        add(lay, setm(torus('tr', r_ + .25, .025, (cx, cy, hh + 1.0), 40, 6), ochre)); [rod(lay, [(cx + math.cos(a) * (r_ + .1), cy + math.sin(a) * (r_ + .1), hh), (cx + math.cos(a) * (r_ + .25), cy + math.sin(a) * (r_ + .25), hh + 1.0)], .02, ochre, 4) for a in np.arange(0, 6.2, .52)]
        pipe(lay, [(cx + 1.1, cy - 1.25, hh + .5), (cx + 1.1, cy - 1.25, .8), (cx - .6, cy - 1.9, .6)], .09, galv, 1.3); wheelv(lay, (cx + 1.1, cy - 1.6, 1.5), .2, oxide)
    wrap(text(lay, 'FUEL: TOKENS', (0, 0, 3.6), .42, oxide, depth=.004, font='Oswald.ttf'), 15.2, 16.5, 1.45, -2.08); pipe(lay, [(16.4, 15.6, 1.2), (17.8, 15.6, 1.2)], .12, foil)

    # ---- the yard: rover, container, lamp mast, generator
    rover('yard', 7.9, 9.0, 205)
    cont = grime(tx('worn_corrugated_iron', 2.6, '#a87460', gloss=(.5, .85)), .5, 1, .8, '#2a1610')
    with turned('yard', -13.8, 7.7, 20):
        bx('yard', (6.0, 2.4, 2.45), (-13.8, 7.7, 1.36), cont, bev=.02); [bx('yard', (.16, .16, 2.6), (-13.8 + a * 2.98, 7.7 + b_ * 1.18, 1.35), oxide, bev=.01) for a in (-1, 1) for b_ in (-1, 1)]; [qb('yard', (6.0, .14, .16), (-13.8, 6.52, z_), oxide) for z_ in (.16, 2.6)]
        bx('yard', (1.6, 1.2, .9), (-12.4, 7.6, 3.1), ochre, bev=.03)
    def mast_(x, y_, hh, m=steel):                                          # lamp mast on a trailer frame
        for a, b_ in ((-.8, -.5), (.8, -.5), (-.8, .5), (.8, .5)): rod('yard', [(x, y_, .5), (x + a, y_ + b_, .06)], .03, m, 6); lathe('yard', [(.13, 0), (.13, .03), (.03, .07)], (x + a, y_ + b_, 0), m, 12)
        for z0, z1, r_ in ((.3, hh * .5, .065), (hh * .48, hh, .045)): rod('yard', [(x, y_, z0), (x, y_, z1)], r_, galv, 12)
        bx('yard', (.34, .3, .5), (x, y_ - .05, .75), ochre, bev=.03); rod('yard', [(x - .75, y_, hh), (x + .75, y_, hh)], .03, m, 6)
        for q in (-.56, 0, .56): bx('yard', (.44, .16, .32), (x + q, y_ - .07, hh + .2), dark, (.35, 0, 0), .02); bx('yard', (.37, .015, .25), (x + q, y_ - .155, hh + .17), pm('fl3', '#ffe6c0', .4, 0, 6), (.35, 0, 0)); [qb('yard', (.02, .14, .28), (x + q + e, y_ + .06, hh + .22), dark) for e in (-.14, 0, .14)]
        rod('yard', [(x + .05 * math.sin(k), y_ + .07, hh - k * hh / 14) for k in range(14)], .012, hose, 5); lamp((x, y_ - .8, hh), 60, '#ffe0b8', .5)
    mast_(-11.6, 9.0, 4.6); mast_(11.6, 9.4, 4.8)
    put('yard', 'portable_generator', (-5.0, 8.6, 0), .95, .5); rod('yard', [(-5.3, 8.4, .1), (-5.8, 8.1, .02), (-7.6, 8.3, .02), (-10.4, 8.1, .02), (-11.5, 8.8, .5)], .02, hose, 5); put('yard', 'old_military_crate', (4.3, 9.4, 0), .7, .5); put('yard', 'old_military_crate', (4.5, 9.6, .66), .55, -.2); put('yard', 'small_lpg_tank', (5.3, 8.6, 0), .85, 1); put('yard', 'small_lpg_tank', (5.68, 8.75, 0), .85, 2.2)
    for a, k, c_ in (('concrete_road_barrier', .62, '#574538'), ('old_military_crate', .45, '#6e5442'), ('tool_cart', .5, '#4a4440'), ('portable_generator', .3, '#6a4c3c'), ('small_lpg_tank', .4, '#8a6a54')):   # the scans come clean and colourful: one coat of the same dust
        for m in asset(a).data.materials: sanded(over(m, mr(m.node_tree, nz(m.node_tree, wpos(m.node_tree)[0], 1.7), .3, .7, k * .6, min(1, k * 1.4)), c_), .35, .7)
    # ---- near: what the crew stands behind, dark things at the ends
    for x, y_, r_, s in ((-6.7, 5.5, .22, .86), (-4.9, 5.75, -.12, .83), (5.1, 5.6, -.28, .86)): put('near', 'concrete_road_barrier', (x, y_, 0), s, r_)
    put('near', 'tool_cart', (7.1, 5.5, 0), .95, .55); put('near', 'old_military_crate', (-9.0, 5.6, 0), .62, -.35); put('near', 'old_military_crate', (-9.2, 5.7, .6), .5, .2); rocks_ = [(-12.4, 5.9, 1.1, 1), (11.9, 6.1, 1.0, 4), (-10.9, 6.2, .5, 2), (13.4, 5.8, .6, 5)]; [put('near', ('namaqualand_boulder_02', 'namaqualand_boulder_05', 'boulder_01')[k % 3], (x, y_, -.08), h_, k) for x, y_, h_, k in rocks_]
    with turned('near', 9.6, 5.8, -24):                                      # a valve stand
        for k, (r_, mm) in enumerate(((.13, foil), (.10, white), (.10, oxide))): x = 8.9 + k * .55; pipe('near', [(x, 5.8, 0), (x, 5.8, 1.15), (x, 6.3, 1.45), (x, 6.9, 1.45)], r_, mm, .55); bx('near', (.26, .26, .22), (x, 5.78, .72), dark, bev=.03); wheelv('near', (x, 5.5, .72), .15, ochre)
        [qb('near', (2.1, .1, .12), (9.45, 5.95, z_), steel) for z_ in (.3, 1.32)]; [bx('near', (.12, .12, 1.7), (x, 5.95, .85), steel, bev=.01) for x in (8.4, 10.5)]
    for s, xs in ((-1, (-3.9, -2.55)), (1, (2.7, 3.9))): [rod('near', [(x, 5.6, 0), (x, 5.6, 1.0)], .025, ochre, 8) or lathe('near', [(.17, 0), (.17, .04), (.04, .07)], (x, 5.6, 0), dark, 16) for x in xs]; rod('near', [(xs[0] + (xs[1] - xs[0]) * u, 5.6, .94 - .16 * math.sin(pi * u)) for u in np.linspace(0, 1, 9)], .014, oxide, 5)
    # people: suits only, no faces
    C = Cast('crew', 8, 4); C[7].update(act='sit', pose=dict(drop=.40)); C[5].update(act='phone'); C[6].update(act='hips', prop='lamp'); C[1].update(act='fold'); [c.update(top='#8a5a44') for c in C[::4]]; [c.update(pose=dict(drop=-.03)) for c in C[:7]]
    crowd(key, C, [(-9, -3., 6.7, -.03, 7, dict(rows=[0, 1, 2, 3, 4, 5, 6])), (2.8, 9.4, 6.7, -.03, 6, dict(rows=[0, 1, 2, 3, 4, 5, 6])), (-7.4, -5.2, 10.8, 0, 2, dict(rows=[0, 3, 4])), (4.1, 4.5, 9.0, .20, 1, dict(rows=[7]))], lite=9, lum=.045, rim=.5)
    end_walls('barrier', grime(tx('concrete_wall_008', 2.5, '#a08a7a'), .6)); shards('stone', ('#9a8474', '#77604f', '#b39a86'), sparks=True)
    air(11.6, 24, .8, 3.4, 4.2, 'steam', '#d8c8b8', .13); air(13.2, 14.5, .5, 1.3, 2.6, 'steam', '#d8cfc6', .12); [air(x, y, 0, w_, h_, 'mist', '#cfa68a', a) for x, y, w_, h_, a in ((0, 7.2, 30, .8, .08), (3, 12, 42, 1.1, .16), (-4, 19, 56, 1.8, .22), (2, 30, 80, 3.2, .30))]
    sky('kloofendal_48d_partly_cloudy_puresky', .55, 2.4, tint=(1.35, .80, .55)); sun(key, 4.6, '#ffd0a0', elev=24, size=.009); lamp((-8, -8, 7), 260, '#d8dcff', 7, 'AREA', (-3, 8, 1))
    return dict(far=90, ridge=78, base=52, rocket=dict(y=26, q=62), sock=dict(y=20, sway=(.09, 2.2, 4.8, 6.6)), hall=dict(y=14, q=62), yard=dict(y=8.8, q=70), near=dict(y=5.5, q=70), ground=0)

def plaza():
    """A sunken square between tall houses at blue hour, just after rain: wide stone steps with people, cherry trees in lit planters, big screens with an endless feed on steel trusses above the heads, an avenue that runs off towards the last light."""
    key = 'plaza'; G0 = .9; U = R.uniform; hexs = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    def posts():
        """Six posts for the big screens, drawn here: our own pictures, 1024 x 512 each, linear-looking gradients, no brand. Returns float arrays 0..1."""
        from PIL import Image, ImageDraw, ImageFilter
        W, H = 1024, 512; PW_, PH2 = 964, 346; lerp = lambda a, b, t: np.array(hexs(a)) + (np.array(hexs(b)) - np.array(hexs(a))) * t[..., None]
        U_, V_ = np.meshgrid(np.linspace(0, PW_ / PH2, PW_), np.linspace(0, 1, PH2)); rs = np.random.RandomState(5)
        def n1(x, k, s): r = np.random.RandomState(s).rand(400); q = x * k + 20; i = q.astype(int); f = q - i; f = f * f * (3 - 2 * f); return r[i] * (1 - f) + r[i + 1] * f
        def grad(*st): t = V_; out = np.zeros((PH2, PW_, 3)); [np.copyto(out, lerp(c0, c1, np.clip((t - a) / (b - a), 0, 1)), where=(t >= a)[..., None]) for (a, c0), (b, c1) in zip(st, st[1:])]; return out
        def over(im, m, col): m = m[..., None]; c = np.array(hexs(col)) if isinstance(col, str) else col; return im * (1 - m) + c * m
        disc = lambda x, y, r, soft=.006, k=1.: np.clip((r - np.hypot((U_ - x), (V_ - y) * k)) / soft, 0, 1)
        def hills():
            im = grad((0, '#27406e'), (.45, '#a86a80'), (.62, '#e8a070'), (1., '#e8a070')); d = np.hypot(U_ - 1.9, V_ - .50); im += np.exp(-d * 5)[..., None] * np.array((.35, .2, .08)); im = over(im, disc(1.9, .50, .075), '#ffe2ac')
            for i, (b, a, k, c, c2) in enumerate(((.58, .16, 2.2, '#8a5c80', '#b07a86'), (.66, .15, 3., '#4e4470', '#7a5a7c'), (.74, .12, 4., '#272c50', '#423f66'))): h = b - a * (n1(U_, k, i) - .5) * 1.7 - .03 * n1(U_, k * 5, i + 9); im = over(im, np.clip((V_ - h) / .006, 0, 1), lerp(c, c2, np.clip((V_ - h) * 5, 0, 1)))
            w = np.clip((V_ - .80) / .006, 0, 1); ref = im[::-1][np.clip((PH2 * .42 - (np.arange(PH2) - PH2 * .80) * 1.6).astype(int) % PH2, 0, PH2 - 1)] * .0 + lerp('#8a5a70', '#232846', np.clip((V_ - .8) * 5, 0, 1)); g = np.exp(-((U_ - 1.9) / (.05 + (V_ - .8) * .9)) ** 2) * (.5 + .5 * np.sin(V_ * 260 + 3 * n1(U_, 9, 3))); return over(im, w, ref + g[..., None] * np.array((.55, .34, .18)))
        def noodles():
            im = lerp('#4a2c20', '#2a1712', V_) * (.85 + .3 * n1(V_ + .02 * np.sin(U_ * 3), 26, 2))[..., None]; x, y = 1.42, .54; im = over(im, disc(x + .03, y + .05, .47, .09, 1.05) * .7, '#0c0605')
            im = over(im, disc(x, y, .46, .006, 1.05), '#23508a'); im = over(im, disc(x, y, .435, .006, 1.05), '#dfe3e2'); b = disc(x, y, .375, .008, 1.05); im = over(im, b, lerp('#c97a34', '#8a4318', np.clip(np.hypot(U_ - x + .08, V_ - y + .08) * 2.2, 0, 1)))
            a = np.arctan2(V_ - y + .04, U_ - x + .02); r = np.hypot(U_ - x, V_ - y); s = np.sin(95 * (r + .05 * np.sin(a * 3 + 1) + .03 * np.sin(a * 7))); m = b * np.clip(.34 - r, 0, .04) / .04 * np.clip(s * 1.6 + .5, 0, 1); im = over(im, m * .92, lerp('#a8702c', '#f2cf84', np.clip(s * .7 + .35, 0, 1)))
            for q, p in ((-.15, -.10), (.02, -.19)): im = over(im, disc(x + q, y + p, .105, .006, 1.2), '#f4ead6'); im = over(im, disc(x + q + .004, y + p, .058, .012, 1.2), '#f09a2c')
            for q, p in ((.19, .04), (.17, .11), (.22, -.04)): im = over(im, disc(x + q, y + p, .085, .006, 1.3), '#b06a4c'); im = over(im, disc(x + q, y + p, .07, .006, 1.3) * np.clip(np.sin((U_ + V_ * .5) * 120), 0, 1), '#e0b090')
            for _ in range(38): t, q = rs.rand() * 6.3, rs.rand() ** .5 * .3; c = disc(x + np.cos(t) * q, y + np.sin(t) * q, .016, .004) - disc(x + np.cos(t) * q, y + np.sin(t) * q, .008, .004); im = over(im, c, '#7cb04a')
            st = np.exp(-((U_ - x - .25 * np.sin(V_ * 5)) / .3) ** 2) * n1(U_ * 2 + V_, 3, 4) * np.clip(.8 - V_, 0, 1) * .45; im = over(im, st, '#f0e4d8')
            for o_ in (.0, .05): d = np.abs((V_ - .16 - o_) - (U_ - 2.05) * .22); im = over(im, np.clip((.011 - d) / .004, 0, 1) * (U_ > 1.95), '#a8542c')
            return im
        def cat():
            im = lerp('#d98a4c', '#6a3040', np.clip(np.hypot(U_ - .9, V_ - .3) * .55, 0, 1)); fr = sum(np.clip((.10 - np.abs(((U_ - .55 - V_ * .35) % .34) - .12)) / .02, 0, 1) * (U_ > .55 + V_ * .35) * (U_ < 1.24 + V_ * .35) for _ in (0,)); im += (fr * .16 * np.clip(1 - V_, 0, 1))[..., None]; im = over(im, np.clip((V_ - .84) / .01, 0, 1), lerp('#7a3c3a', '#3c1c28', np.clip((V_ - .84) * 6, 0, 1)))
            x, y = 1.72, .42; fur = '#2c2230'; fl = .006 * np.sin(np.arctan2(V_ - y, U_ - x) * 90)
            body = np.maximum(disc(x - .32, .72, .37, .008, 1.55), disc(x - .06, .66, .22, .008, .8)); tail = np.clip((.05 - np.abs(np.hypot((U_ - x + .66), (V_ - .70) * 1.1) - .20)) / .008, 0, 1) * ((U_ < x - .62) | (V_ > .8)); ears = sum(np.clip((.17 - (np.abs(U_ - x - s * .115) * 1.35 + np.abs(V_ - y + .155) * 1.) ) / .01, 0, 1) for s in (-1, 1)); head = disc(x, y, .185 , .008, 1.12)
            rim = lambda m: np.clip(np.roll(np.roll(m, -7, 1), 7, 0) * 0 + m - np.roll(np.roll(m, 8, 1), 6, 0), 0, 1)
            for m in (np.clip(tail, 0, 1), body, np.clip(ears, 0, 1), head): im = over(im, m, lerp('#4a3444', '#1c141e', np.clip(V_ * 1.15, 0, 1))); im = over(im, rim(m) * .75, '#f0a868')
            for s in (-1, 1): im = over(im, disc(x + s * .075, y + .005, .036, .005, 1.25), '#e8d06a'); im = over(im, np.clip((.010 - np.abs(U_ - x - s * .075)) / .004, 0, 1) * disc(x + s * .075, y + .005, .032, .005, 1.1), '#14100c'); [im := over(im, np.clip((.0035 - np.abs((V_ - y - .075) - s * (U_ - x) * q)) / .002, 0, 1) * (s * (U_ - x) > .05) * (s * (U_ - x) < .25) * .6, '#d8c0b0') for q in (-.12, .06, .22)]
            return over(im, disc(x, y + .065, .018, .005, 1.4), '#c87a7a')
        def waves():
            f = np.sin(U_ * 2.1 + 1.6 * np.sin(V_ * 3.1 + U_ * 1.1)); g = np.sin(V_ * 5.2 + 2.1 * f + U_ * 1.4); h = np.sin(g * 2.4 + f * 1.7 + 1); im = lerp('#1c2a66', '#c8507c', g * .5 + .5); im = over(im, np.clip(h, 0, 1) ** 1.5, lerp('#4a9cc4', '#f0a868', f * .5 + .5)); gy, gx = np.gradient(h); return np.clip(im * (.82 + np.clip((gx - gy) * 9, -.35, .5))[..., None], 0, 1)
        def coffee():
            im = lerp('#b9a894', '#8a7868', V_) * (.94 + .12 * n1(U_ + V_ * .2, 30, 7))[..., None]; x, y = 1.25, .52; im = over(im, disc(x + .05, y + .05, .44, .10) * .55, '#3a2a24'); im = over(im, disc(x, y, .42), '#e8e4de'); im = over(im, disc(x, y, .30) - disc(x, y, .29) * 0, '#cfc8c0'); im = over(im, disc(x, y, .285), '#f2eee8'); im = over(im, np.clip((.035 - np.abs(V_ - y - (U_ - x) * .3)) / .006, 0, 1) * (U_ > x + .27) * (U_ < x + .40), '#f2eee8'); im = over(im, disc(x, y, .262, .01), lerp('#8a5230', '#b47a48', np.clip(.5 + (U_ - x) * 2, 0, 1)))
            for k in range(3): hx, hy = (U_ - x) / (.17 - .05 * k), -(V_ - y - .005) / (.17 - .05 * k); d = (hx ** 2 + hy ** 2 - .75) ** 3 - hx ** 2 * np.clip(hy, -2, 2) ** 3; im = over(im, np.clip(-d * 14, 0, 1), ('#f0dcc0', '#b47a48', '#f0dcc0')[k])
            for _ in range(9): q, p, t = 2.15 + rs.rand() * .5, .2 + rs.rand() * .6, rs.rand() * 3; dx, dy = (U_ - q) * np.cos(t) + (V_ - p) * np.sin(t), (V_ - p) * np.cos(t) - (U_ - q) * np.sin(t); m = np.clip((.05 - np.hypot(dx, dy * 1.6)) / .006, 0, 1); im = over(im, m, '#5a3420'); im = over(im, m * np.clip((.005 - np.abs(dy - .008 * np.sin(dx * 60))) / .003, 0, 1), '#2a1610')
            return im
        def sea():
            im = grad((0, '#0e1c40'), (.55, '#3a5a8c'), (.60, '#7a90b0'), (1, '#7a90b0')); im += (np.exp(-np.hypot(U_ - .8, V_ - .26) * 4.5) * .35)[..., None] * np.array((.9, .95, 1.)); im = over(im, disc(.8, .26, .085), '#f2ecd8')
            for _ in range(60): im = over(im, disc(rs.rand() * 2.8, rs.rand() * .5, .004, .003) * .8, '#d8e0f0')
            im = over(im, np.clip((V_ - .6) / .004, 0, 1), lerp('#34587e', '#0c1c38', np.clip((V_ - .6) * 2.5, 0, 1))); gl = np.exp(-((U_ - .8) / (.04 + (V_ - .6) * .5)) ** 2) * (np.sin(V_ * 190 + 5 * n1(U_, 8, 6)) > -.1); im = over(im, np.clip(gl, 0, 1) * (V_ > .6) * .8, '#e8dcc0')
            h = .60 - .10 * np.clip(1 - np.abs(U_ - 2.2) / .5, 0, 1) ** .6; im = over(im, np.clip((V_ - h) / .005, 0, 1) * (V_ < .62) * (np.abs(U_ - 2.2) < .5), '#0e1830'); im = over(im, (np.abs(U_ - 2.3) < .016 + (V_ - .3) * .02) * np.clip((V_ - .30) / .005, 0, 1) * (V_ < .52), '#b8c0cc'); im = over(im, disc(2.3, .295, .02), '#ffe0a0'); return im + (np.exp(-np.hypot(U_ - 2.3, V_ - .295) * 12) * .5)[..., None] * np.array((1, .8, .5))
        out = []
        for k, f in enumerate((hills, noodles, cat, waves, coffee, sea)):
            c = Image.new('RGB', (W, H), '#1b1a26'); d = ImageDraw.Draw(c); col = ('#d88a6a', '#c8a050', '#b06a8a', '#6a8ac8', '#8aa878', '#8a7ac0')[k]; d.ellipse((30, 20, 82, 72), fill=col); d.ellipse((47, 29, 65, 47), fill='#ece6e0'); d.pieslice((40, 48, 72, 80), 180, 360, fill='#ece6e0'); d.rounded_rectangle((100, 26, 100 + (210, 170, 250, 190, 230, 160)[k], 42), 8, fill='#cfcad8'); d.rounded_rectangle((100, 52, 220, 62), 5, fill='#6a667c'); [d.ellipse((946 + i * 18, 42, 954 + i * 18, 50), fill='#8a869c') for i in range(3)]
            p = Image.fromarray((np.clip(f(), 0, 1) * 255).astype('uint8')); m = Image.new('L', p.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW_ - 1, PH2 - 1), 14, fill=255); c.paste(p, (30, 88), m)
            t = np.linspace(0, 6.283, 40); d.polygon([(52 + 1.25 * 16 * math.sin(a) ** 3, 470 - 1.25 * (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a))) for a in t], fill='#e0607c'); d.rounded_rectangle((92, 462, 92 + 44 + k * 9, 478), 7, fill='#cfcad8'); d.ellipse((190, 450, 230, 486), outline='#cfcad8', width=5); d.rounded_rectangle((244, 462, 300, 478), 7, fill='#8a869c'); d.polygon([(338, 484), (372, 468), (338, 452), (346, 468)], fill='#cfcad8'); d.rounded_rectangle((800, 460, 994, 480), 9, fill='#3a3750')
            out.append(np.asarray(c).astype('f4') / 255)
        return out
    # ---- floor: wet granite slabs, a drain, thin light lines that start behind the fight
    q_ = random.Random(4); far_x = lambda X: smoothstep(7.5, 11, abs(X))
    floor('granite_tile_03', 1.8, '#949089', gloss=lambda X, Y: .40 + .08 * vnoise(X, Y, 2.5, 9), puddles=[(-4.7, 1.5, 1.5, 1), (2.7, -1.0, 1.1, .9), (6.2, 2.5, 1.9, 1), (-8.3, -.7, 1.3, .9), (.2, 3.4, 1.5, .85), (-2.4, 6.6, 1.9, 1), (4.6, 7.2, 1.5, .9)], cover=.03, mark='crack', sat=.3, relief=.007, stain=.3, cap=35)
    line(-14, 3.9, 14, 3.9, .20, '#2c2d34', gloss=.25); [line(-9.5 + i * .25, 3.83, -9.5 + i * .25, 3.97, .11, '#0c0c10', gloss=.1) for i in range(77)]                # the drain
    led, ledw = pm('ledl', '#a79cf0', .4, 0, 1.7), pm('ledw', '#ffcf9c', .4, 0, 2.6); inl = '#8d86c4'
    for x in (-9.6, -3.2, 3.2, 9.6): bx('ground', (.035, 5.4, .004), (x, 6.9, .004), pm('ledf', '#a79cf0', .4, 0, .3)); line(x, 4.05, x, 9.3, .03, '#4c4a62', gloss=.06)
    for i in range(170):                                                     # petals the rain has glued to the stone, thick along the drain and the steps
        k = i % 3; x, y = q_.uniform(-10, 10) if k else q_.choice((-8.6, 8.6)) + q_.gauss(0, 1.8), (3.9 - abs(q_.gauss(0, .9)), 9.4 - abs(q_.gauss(0, 1.3)), q_.uniform(-2.5, 4))[k]; a, r = q_.random() * 6.3, q_.uniform(.012, .022); paint([(x + math.cos(a + t) * r * s, y + math.sin(a + t) * r * s) for t, s in ((0, 1), (1.57, .6), (3.14, 1), (4.71, .6))], q_.choice(('#a8808c', '#b8929c', '#8f6a78')))
    # ---- materials
    stone = grime(tx('granite_tile_03', 2.4, '#dcdae0', gloss=(.35, .7), bump=.5), .45); cap_ = grime(tx('granite_tile_03', 2.4, '#ffffff', gloss=(.3, .6), bump=.5), .3); conc = grime(tx('concrete_wall_008', 3.2, '#8b8a92'), .6); tile = grime(tx('concrete_tile_facade', 2.6, '#e8e6ea'), .5); pan = grime(tx('concrete_panels', 4.5, '#8a8a90', bump=.5), .5); brick = grime(tx('rectangular_facade_tiles_02', 3.4, '#8c8084'), .5); plas = grime(tx('plastered_wall', 3, '#8e8880'), .65)
    steel, dark, iron, night = pm('steel', '#9a9fa8', .36, .9), pm('dark', '#343740', .5, .5), pm('iron', '#15161b', .5, .5), pm('night', '#0c0d12', .6); slat = tx('oak_veneer_03', 1.2, '#a08870', gloss=(.4, .7)); white = pm('whit', '#b8b6b2', .5); bulb = pm('bulb', '#ffca92', .4, 0, 8); cool = pm('coolt', '#d4e2ff', .4, 0, 7)
    rb = pm('grid', '#33363f', .4, .7)
    def raw(l, m, P, F): vs, fs = BOX.setdefault((l, m.name), (m, [], []))[1:]; i = len(vs); vs.extend(map(tuple, P)); fs.extend(tuple(i + q for q in f) for f in F)
    def quad(l, m, P): raw(l, m, P, [(0, 1, 2, 3)])
    # ---- steps: two high seat walls, with low stairs in the middle and at both sides, wood on some of the seats
    St = ((-1.9, 1.9), (-11.2, -9.2), (9.2, 11.2)); inst = lambda x: any(a - .01 < x < b + .01 for a, b in St)
    for y, z in ((10.05, .45), (11.15, .9)):
        xs = sorted({-30., 30., *[v for s in St for v in s]})
        for a, b in zip(xs, xs[1:]):
            if inst((a + b) / 2):                                            # stairs: three treads
                for k in range(3): bx('stp', (b - a, .34, .15), ((a + b) / 2, y - .68 + k * .34 + .0, z - .45 + .15 * k + .075), cap_, bev=.012)
                bx('stp', (b - a, 2.0, .44), ((a + b) / 2, y + 1.34, z - .23), stone); continue
            n = max(1, round((b - a) / 1.5)); u = (b - a) / n
            for i in range(n):
                x = a + (i + .5) * u; bx('stp', (u - .012, 1.3, .36), (x, y + .66, z - .27), stone, bev=.01); bx('stp', (u - .008, 1.34, .09), (x, y + .63, z - .045), cap_, bev=.014)
                if abs(x) < 17 and (i * 7 + int(y)) % 5 < 2: [qb('stp', (u - .1, .075, .035), (x, y + .06 + k * .09, z + .02), slat) for k in range(5)]
            qb('stp', (b - a, .012, .018), ((a + b) / 2, y + .012 - .03, z - .105), ledw if y < 11 else led)
    for s in St:
        for x in s: P = [(x, 9.2, 0), (x, 9.2, .95), (x, 12.1, 1.85), (x, 12.1, .9)]; rod('stp', P, .024, steel, 8); [rod('stp', [(x, y, z), (x, y, z + .93)], .018, steel, 6) for y, z in ((10.2, .45), (11.3, .9))]
    bx('stp', (60, 1.6, .1), (0, 12.9, .85), stone)
    for i in range(520): x, y, z = U(-14, 14), *R.choice(((9.9, .002), (10.3, .452), (11.4, .902), (10.0, .002))); y += U(-.15, .15); a, r = U(0, 6), U(.014, .024); quad('stp', R.choice((pm('pe0', '#b98a98', .7), pm('pe1', '#cfaab2', .7))), [(x + math.cos(a + t) * r, y + math.sin(a + t) * r, z + .004) for t in (0, 1.57, 3.14, 4.71)])
    L0 = {o for o in bpy.data.objects if o.type == 'LIGHT'}; lifted = ('ave', 'bld', 'scr', 'tree')           # everything behind the steps stands on street level and is raised at the end
    # ---- houses
    def box5(l, cx, y, w, h, d, z, wm, fm, cm):
        P = lambda a, b, c: (cx + a * w / 2, y + b * d, z + c * h)
        for q, m in (((P(-1, 1, 0), P(1, 1, 0), P(1, 1, 1), P(-1, 1, 1)), wm), ((P(-1, 0, 0), P(-1, 1, 0), P(-1, 1, 1), P(-1, 0, 1)), wm), ((P(1, 1, 0), P(1, 0, 0), P(1, 0, 1), P(1, 1, 1)), wm), ((P(-1, 0, 0), P(1, 0, 0), P(1, 1, 0), P(-1, 1, 0)), fm), ((P(-1, 1, 1), P(1, 1, 1), P(1, 0, 1), P(-1, 0, 1)), cm)): quad(l, m, q)
    def shop(l, cx, y, w, kind, sg=None, h=2.75, light=1.7, canopy=True, d=2.4):
        """Ground floor: a deep lit room behind steel mullions, a thin canopy with down lights, the name above it."""
        interior(l, cx, y + .2, w, h - .15, d, kind, z=.15, light=light); bx(l, (w, .2, .15), (cx, y + .2, .075), conc); k = max(2, round(w / 1.3)); [qb(l, (.06, .12, h - .1), (cx - w / 2 + i * w / k, y + .16, h / 2 + .05), iron) for i in range(k + 1)]; qb(l, (w, .1, .05), (cx, y + .16, 2.2), iron); x = cx + w / 2 - w / k / 2; rod(l, [(x - .35, y + .04, 1.0), (x - .35, y + .04, 1.5)], .014, steel, 6)
        bx(l, (w + .1, .2, 1.0), (cx, y + .24, h + .45), dark)
        if canopy: bx(l, (w + .3, 1.3, .1), (cx, y - .45, h + .1), dark, bev=.02); [(lathe(l, [(0, 0), (.05, 0), (.05, .02), (0, .02)], (cx - w / 2 + (i + .5) * w / k, y - .6, h + .03), bulb, 10), lamp((cx - w / 2 + (i + .5) * w / k, y - .6, h - .1), 9, '#ffcf9c', .06)) for i in range(k)]
        sg and sg(l, cx, y - .32, h + .36)
    def office(l, cx, y, w, h, deg, shops, fin='#2c3038', lit=.55, g=4.1, fh=3.3, tone='#cfd8e6'):
        """Glass front: floors with real rooms behind them, some dark, some at work."""
        with turned(l, cx, y, deg):
            fm = pm('fin' + fin, fin, .4, .7); wl, fl, cl = pm('ow', '#8e8c88', .9), pm('of', '#35343a', .7), pm('oc', '#9a9a98', .9); dk = pm('odk', '#14161c', .5); un = w / len(shops); G = glasspane('opane', .07); n = round(w / 1.3)
            for i, (kd, sg) in enumerate(shops): shop(l, cx - w / 2 + (i + .5) * un, y, un - .5, kd, sg)
            for i in range(len(shops) + 1): bx(l, (.5, .6, g), (cx - w / 2 + i * un, y + .25, g / 2), tile, bev=.02)
            bx(l, (w + .1, .5, .75), (cx, y + .3, g - .3), tile, bev=.02); z = g
            while z < h:
                x = cx - w / 2
                while x < cx + w / 2 - .2:
                    m = min(R.choice((2, 3, 3, 4)) * w / n, cx + w / 2 - x); on = R.random() < lit; xc = x + m / 2
                    box5(l, xc, y + .15, m, fh - .35, 3.6, z + .3, wl if on else dk, fl, cl if on else dk)
                    if on:
                        [qb(l, (.9, .16, .03), (x + (i + .5) * m / max(1, int(m / 1.6)), y + yy, z + fh - .1), cool) for i in range(max(1, int(m / 1.6))) for yy in (1.2, 2.6)]; lamp((xc, y + 1.4, z + fh - .5), 30 * m / 2.6, tone, .4)
                        for i in range(int(m / 1.5)): a = x + .8 + i * 1.5; qb(l, (1.2, .6, .04), (a, y + 1.3, z + 1.02), pm('od', '#6a5a4c', .6)); qb(l, (.46, .03, .3), (a, y + 1.2, z + 1.3), dk); qb(l, (.06, .06, .9), (a - .5, y + 1.3, z + .6), dk); qb(l, (.4, .08, .5), (a + .1, y + .85, z + .95), dk)
                        if R.random() < .4: qb(l, (.9, .35, 1.9), (xc + U(-.3, .3) * m, y + 3.4, z + 1.3), pm('ocab', '#4a5260', .6))
                        if R.random() < .35: figure(l, xc + U(-.3, .3) * m, y + 1.0, z + .3, rz=U(-1, 1))
                        if R.random() < .45: b = U(.4, 1.5); [qb(l, (m - .1, .01, .05), (xc, y + .2, z + fh - .1 - i * .075), pm('obl', '#b0aca4', .8)) for i in range(int(b / .075))]
                    x += m
                quad(l, G, [(cx - w / 2, y + .1, z), (cx + w / 2, y + .1, z), (cx + w / 2, y + .1, z + fh), (cx - w / 2, y + .1, z + fh)]); bx(l, (w, .34, .42), (cx, y + .12, z + .1), fm, bev=.01); z += fh
            [qb(l, (.06, .26, h - g), (cx - w / 2 + i * w / n, y, (h + g) / 2), fm) for i in range(n + 1)]; bx(l, (w, 6, h - g), (cx, y + 7, (h + g) / 2), fm); bx(l, (w + .2, .7, .5), (cx, y + .2, h), fm, bev=.02)
    def flats(l, cx, y, w, h, m, shops, deg=0, n=4, g=4.1, fh=3.1, lit=.42, balc=True, trim=conc, d=7):
        """Flats: deep window openings, balconies with glass, plants, somebody at home."""
        with turned(l, cx, y, deg):
            u = w / n; W = [(cx - w / 2 + (i + .5) * u, z, min(1.5, u * .62), 1.95) for z in np.arange(g + 1.55, h - 1.2, fh) for i in range(n)]; wall(l, cx - w / 2, cx + w / 2, g, h, y, .32, m, W); bx(l, (w - .04, d - .7, h - g), (cx, y + d / 2 + .3, (h + g) / 2), m); un = w / max(1, len(shops))
            for i, (kd, sg) in enumerate(shops): shop(l, cx - w / 2 + (i + .5) * un, y, un - .55, kd, sg)
            for i in range(len(shops) + 1): bx(l, (.55, .7, g), (cx - w / 2 + .1 + i * (w - .2) / max(1, len(shops)), y + .3, g / 2), trim, bev=.02)
            if not shops: bx(l, (w, .5, g), (cx, y + .3, g / 2), trim)
            bx(l, (w + .1, .55, .6), (cx, y + .22, g - .2), trim, bev=.03); bx(l, (w + .2, .7, .4), (cx, y + .1, h), trim, bev=.03)
            for k, (a, z, b, c) in enumerate(W):
                flatwin(l, a, y, z, b, c, lit); i, j = k % n, k // n; qb(l, (b + .2, .2, .08), (a, y - .04, z - c / 2 - .04), trim)
                if balc and (i + j) % 2 == 0:
                    s = z - c / 2 - .1; bw = u * .92; bx(l, (bw, 1.15, .14), (a, y - .55, s), trim, bev=.015); quad(l, glasspane('bpane', .12), [(a - bw / 2, y - 1.1, s + .1), (a + bw / 2, y - 1.1, s + .1), (a + bw / 2, y - 1.1, s + 1.0), (a - bw / 2, y - 1.1, s + 1.0)]); rod(l, [(a - bw / 2, y, s + 1.05), (a - bw / 2, y - 1.1, s + 1.05), (a + bw / 2, y - 1.1, s + 1.05), (a + bw / 2, y, s + 1.05)], .022, steel, 6); [rod(l, [(a + q * bw / 2, y - 1.1, s), (a + q * bw / 2, y - 1.1, s + 1.05)], .016, steel, 5) for q in (-1, 0, 1)]
                    if R.random() < .6: xx = a + R.choice((-1, 1)) * bw * .33; lathe(l, [(0, 0), (.13, 0), (.17, .3), (.15, .3), (0, .26)], (xx, y - .75, s + .07), pm('pot', '#6a5248', .8), 12); leaves(l, [(xx, y - .75, s + .75, .26, .26, .38)], 260, leaf, .07, int(k + cx * 10) % 997)
                    if R.random() < .25: figure(l, a - .2, y - .5, s + .07, rz=U(-.6, .6))
    def leaves(l, blobs, n, mats, s=.05, seed=1):
        r = np.random.default_rng(seed); k = len(mats)
        for m in mats:
            P = []
            for (cx, cy, cz, rx, ry, rz) in blobs: d = r.normal(size=(n // k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P.append(d * (r.random((n // k, 1)) ** .45) * (rx, ry, rz) + (cx, cy, cz))
            P = np.vstack(P); u = r.normal(size=P.shape); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, r.normal(size=P.shape)); v /= np.linalg.norm(v, axis=1)[:, None]; z = s * r.uniform(.6, 1.2, (len(P), 1)); Q = np.stack([P - u * z, P + v * z * .5, P + u * z, P - v * z * .5], 1).reshape(-1, 3); raw(l, m, Q, np.arange(len(Q)).reshape(-1, 4))
    leaf = [pm('lf%d' % i, c, .7) for i, c in enumerate(('#3c5234', '#2c4028', '#4c6038'))]
    box = lambda s, size, c, b, lit=1.4, f='Oswald.ttf': lambda l, x, y, z: box_sign(l, s, (x, y, z), size, c, b, f, lit=lit)
    office('bld', -16.6, 17.2, 10.4, 14, 17, [('server', box('BUFFERING', .40, '#aeb8c8', '#1c2430', 0)), ('arcade', lambda l, x, y, z: tube_sign(l, 'Scroll Bar', (x, y, z + .1), .70, '#ff7a9a', buzz=True))])
    flats('bld', -7.1, 18.2, 7.0, 13.6, brick, [('cafe', box('HALF-BAKED', .40, '#2a1a18', '#d0b894', 1.3)), ('florist', box('FRESH PROMPTS', .32, '#dcd4c4', '#2f4a3e', 0))], n=4)
    flats('bld', 9.0, 17.6, 8.0, 13, pan, [('noodle', lambda l, x, y, z: tube_sign(l, 'Slurp', (x, y, z + .1), .72, '#ff9a5a', buzz=True)), ('cafe', box('LIKE & CO', .42, '#1e2a3a', '#c4ccd4', 1.3))], n=4, lit=.5)
    office('bld', 18.6, 16.6, 10, 14, -20, [('library', box('LONG READS', .40, '#d8ccb4', '#4a2c34', 0)), ('workshop', box('UNDO', .46, '#1a1c24', '#b8c8c0', 1.3))], fin='#3a3436', lit=.5)
    flats('bld', -3.55, 23.4, 9.6, 12.5, brick, [], deg=90, n=5, balc=False); flats('bld', 4.95, 22.9, 10, 12, plas, [], deg=-90, n=5, balc=True, lit=.5)               # the sides of both corner houses along the avenue
    # ---- the avenue: trees, lamps and lower houses that run off towards the light
    wet = tx('granite_tile_03', 2.4, '#8a8894', gloss=(.12, .35), bump=.4); quad('ave', wet, [(-40, 12.9, .0), (40, 12.9, .0), (40, 70, .0), (-40, 70, .0)])
    for y, s, h, m in ((32, -1, 11, plas), (40.5, -1, 14, tile), (33, 1, 13, brick), (42, 1, 10, pan)):
        x = -5.0 if s < 0 else 6.4
        with turned('ave', x, y, 90 if s < 0 else -90): W = [(x - 3.2 + i * 1.6, z, .95, 1.5) for z in np.arange(1.8, h - 1, 2.9) for i in range(5)]; wall('ave', x - 4, x + 4, 0, h, y, .3, m, W); bx('ave', (8, 5, h), (x, y + 3.0, h / 2), m); [flatwin('ave', a, y, z, b, c, .5) for a, z, b, c in W]; bx('ave', (8.2, .6, .3), (x, y + .1, h), conc)
    for y in (21.5, 27.5, 34, 42):
        for x in (-2.7, 4.0): rod('ave', [(x, y, 0), (x, y, 4.4), (x + (.5 if x < 0 else -.5), y, 4.7)], .05, iron, 7); x += .5 if x < 0 else -.5; qb('ave', (.5, .2, .06), (x, y, 4.67), pm('led', '#ffdcae', .4, 0, 9)); lamp((x, y, 4.4), 90, '#ffcf9a', .2)
    for x, y, c in ((-.9, 30, '#394250'), (2.3, 37, '#4a3034')): bx('ave', (1.7, 3.9, .6), (x, y, .6), pm('car' + c, c, .25, .5, coat=.6), bev=.15); bx('ave', (1.4, 2.0, .5), (x, y + .1, 1.12), pm('carg', '#0c0e12', .08), bev=.16); [qb('ave', (.28, .03, .1), (x + q * .6, y - 1.97, .7), pm('tail', '#ff3424', .4, 0, 2.6)) for q in (-1, 1)]
    bx('ave', (8.6, .5, .5), (.7, 25, 6.6), dark, bev=.02); [bx('ave', (.34, .4, 6.9), (x, 25, 3.45), dark, bev=.02) for x in (-3.3, 4.6)]; bx('ave', (6.6, .2, 1.15), (.7, 24.68, 6.6), night, bev=.02); text('ave', 'INFINITE FEED PLAZA', (.7, 24.56, 6.6), .82, pm('gant', '#cfc6ee', .4, 0, 1.5), depth=.01, font='Oswald.ttf')
    # ---- cherry trees
    bark = tx('sakura_bark', .9, '#8a7468'); pet = []
    for i, c in enumerate(('#e4a9bc', '#eec6d0', '#cf8ba4', '#f2dae0')):
        m = bpy.data.materials.new('petal%d' % i); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; o_, mx, a, b = N('ShaderNodeOutputMaterial'), N('ShaderNodeMixShader'), N('ShaderNodeBsdfDiffuse'), N('ShaderNodeBsdfTranslucent'); mx.inputs[0].default_value = .42; [n.inputs[0].__setattr__('default_value', (*hexc(c), 1)) for n in (a, b)]; t.links.new(a.outputs[0], mx.inputs[1]); t.links.new(b.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o_.inputs[0]); pet.append(m)
    def tree(l, x, y, h, seed, nb=42000, w=1., sm=1.):
        """A cherry tree: a short trunk, limbs that rise and then bow out, five-petal blossoms in tufts along the outer twigs, holes of sky between them."""
        r = random.Random(seed); tw = []
        def br(p, d, L, t, k):
            n = 5; P = [p]; dd = V(d)
            for i in range(n): dd = (dd + V((r.gauss(0, .13), r.gauss(0, .13), r.gauss(0, .07) + (.05 if k > 2 else -.05 * (3 - k))))).normalized(); P.append(P[-1] + dd * L / n)
            rod(l, P, [t * (1 - .45 * i / n) for i in range(n + 1)], bark, 9 if k > 2 else 5)
            if k <= 2: tw.extend((P[i], P[i + 1], k) for i in range(1 if k == 2 else 0, n))
            if k:
                for j in range(3): a = r.uniform(0, 6.28) if k < 4 else j * 2.1 + r.uniform(-.4, .4); s = (.62, .75, .8, .62, .62)[min(k, 4)]; q = V((math.cos(a) * s, math.sin(a) * s * .8, .0)); br(P[-1 - (j % 2 if k < 4 else 0)], (dd + q).normalized(), L * r.uniform(.70, .88), t * .56, k - 1)
        br(V((x, y, .35)), (r.uniform(-.1, .1), 0, 1), h * .30, .15 * w, 4); g = np.random.default_rng(seed); A = np.array([a for a, b, k in tw]); B = np.array([b for a, b, k in tw]); K_ = np.array([k for a, b, k in tw]); pr = np.where(K_ == 0, 1., np.where(K_ == 1, .55, .12)); cl = nb // 26; i = g.choice(len(A), cl, p=pr / pr.sum()); C_ = A[i] + (B[i] - A[i]) * g.random((cl, 1)) + g.normal(0, .035, (cl, 3))
        P = np.repeat(C_, 26, 0) + g.normal(0, .078, (cl * 26, 3)); n = len(P); nr = P - np.repeat(C_, 26, 0) + g.normal(0, .03, P.shape); nr /= np.linalg.norm(nr, axis=1)[:, None]; u = np.cross(nr, g.normal(size=P.shape)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(nr, u); R0 = g.uniform(.015, .024, (n, 1)) * sm; an = [2 * math.pi * q / 10 for q in range(10)]; S = np.stack([P + (u * math.cos(a) + v * math.sin(a)) * R0 * (1.15 if q % 2 == 0 else .62) + nr * R0 * (.25 if q % 2 == 0 else 0) for q, a in enumerate(an)], 1); ci = np.repeat(g.choice(4, cl, p=(.34, .32, .14, .20)), 26); ci = np.where(g.random(n) < .25, g.integers(0, 4, n), ci)
        for q in range(4): Z = S[ci == q].reshape(-1, 3); raw(l, pet[q], Z, np.arange(len(Z)).reshape(-1, 10))
        lo = C_[g.choice(cl, 90)]; [raw(l, pm('ylf', '#6a4a38', .6), [c + (a - .02, 0, 0), c + (a, .01, .03), c + (a + .02, 0, -.02), c + (a, -.01, -.03)], [(0, 1, 2, 3)]) for c in lo for a in (0, .05)]
    for i, (x, y, h) in enumerate(((-12.6, 13.0, 5.4), (-3.9, 13.3, 5.0), (4.9, 13.1, 5.3), (13.6, 13.2, 5.1), (-20.2, 13.4, 5.2), (21, 13.3, 5.4))):
        tree('tree', x, y, h, i + 3); rr = 1.05; lathe('tree', [(rr - .12, 0), (rr, .02), (rr, .36), (rr + .06, .38), (rr + .06, .46), (rr - .16, .46), (rr - .16, .38), (0, .40)], (x, y, 0), cap_, 40); add('tree', setm(torus('rg', rr + .012, .014, (x, y, .345), 48, 6), ledw)); leaves('tree', [(x + math.cos(a) * .6, y + math.sin(a) * .6, .50, .32, .32, .13) for a in np.linspace(0, 5.6, 7)], 150, leaf, .05, i); [lathe('tree', [(0, 0), (.05, 0), (.06, .1), (0, .1)], (x + q * .55, y - .55, .44), dark, 10) for q in (-1, 1)]; [lamp((x + q * .55, y - .62, .62), 34, '#ffc4a8', .05, 'SPOT', (x + q * .2, y - .25, 3.6), blur=.95) for q in (-1, 1)]
    for i, (x, y) in enumerate(((-2.0, 20), (3.5, 21), (-2.3, 26), (3.3, 29), (-2.2, 33), (3.3, 38))): tree('ave', x - (.9 if x < 0 else -.9), y, 4.6, i + 20, 3600, .8, 1.9)
    # ---- the screens
    PO = posts()
    def feed(ids):
        """Two posts under each other, cut into .6 m panels: thin seams, every panel a hair different, one row of dots a little tired."""
        k = tuple(ids); a = np.vstack([PO[i] for i in ids]); a = a * .965 + .012; r = np.random.RandomState(sum(ids)); m = 128
        for j in range(8):
            for i in range(8): a[j * m:(j + 1) * m, i * m:(i + 1) * m] *= r.uniform(.95, 1.03)
        for q in range(0, 1024, m): a[q:q + 3] *= .55; a[:, q:q + 3] *= .55
        im = bpy.data.images.new('feed%d%d' % k, 1024, 1024, alpha=False); im.pixels.foreach_set(np.dstack([a[::-1], np.ones((1024, 1024), 'f4')]).astype('f').ravel()); im.pack(); mt = bpy.data.materials.new('feed%d%d' % k); mt.use_nodes = True; t = mt.node_tree; t.nodes.clear(); N = t.nodes.new; o_, e, tx_, g_, ad = N('ShaderNodeOutputMaterial'), N('ShaderNodeEmission'), N('ShaderNodeTexImage'), N('ShaderNodeBsdfGlossy'), N('ShaderNodeAddShader'); tx_.image = im; e.inputs[1].default_value = 1.05; g_.inputs[0].default_value = (.03, .03, .035, 1); g_.inputs[1].default_value = .35; t.links.new(tx_.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], ad.inputs[0]); t.links.new(g_.outputs[0], ad.inputs[1]); t.links.new(ad.outputs[0], o_.inputs[0]); return mt, (a ** 2.2).mean((0, 1))
    def truss(l, a, b, w=.3, n=None):
        a, b = V(a), V(b); d = b - a; n = n or max(2, int(d.length / .45)); u = V((1, 0, 0)) if abs(d.z) > abs(d.x) else V((0, 0, 1)); v = V((0, 1, 0)); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; C = [[a + d * i / n + u * p * w / 2 + v * q * w / 2 for p, q in c] for i in range(n + 1)]
        for k in range(4): rod(l, [C[0][k], C[-1][k]], .024, steel, 7); [rod(l, [C[i][(k + i) % 2 + 0 if k == 0 else k], C[i + 1][(k + 1) % 4]], .011, steel, 5) for i in range(n) if k in (0, 1)]
        [rod(l, [C[i][0], C[i][1]], .011, steel, 5) for i in range(n + 1)]
    def screen(x, y, z0, s, ids, deg=0, phase=0., feet=True):
        mt, mean = feed(ids); w = h = s
        with turned('scr', x, y, deg):
            o = from_data('led', [(x - w / 2, y, z0), (x + w / 2, y, z0), (x + w / 2, y, z0 + h), (x - w / 2, y, z0 + h)], [(0, 1, 2, 3)], False); uv = o.data.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', [0, 0, 1, 0, 1, 1, 0, 1]); add('scr', setm(o, mt)); bx('scr', (w + .1, .22, h + .1), (x, y + .13, z0 + h / 2), iron)
            for a, b, c, d in ((w + .2, .09, 0, h / 2 + .045), (w + .2, .09, 0, -h / 2 - .045), (.09, h, -w / 2 - .045, 0), (.09, h, w / 2 + .045, 0)): bx('scr', (a, .32, b), (x + c, y + .10, z0 + h / 2 + d), dark, bev=.012)
            for q in (-1, 1):
                X = x + q * (w / 2 + .32)
                if feet: truss('scr', (X, y + .25, 0), (X, y + .25, z0 + h + .55)); bx('scr', (1.0, 1.3, .5), (X, y + .25, .25), conc, bev=.03); [rod('scr', [(X, y + .25, z0 - .6 + i * 1.6), (X - q * .3, y + .2, z0 - .6 + i * 1.6)], .02, steel, 6) for i in range(1, 4)]
            if feet: truss('scr', (x - w / 2 - .47, y + .25, z0 + h + .40), (x + w / 2 + .47, y + .25, z0 + h + .40)); rod('scr', [(x - w / 2 - .2, y + .3, .3), (x - w / 2 - .25, y + .3, z0 + .2)], .022, night, 6); [bx('scr', (.34, .3, .5), (x + q * (w / 2 - .5), y - .05, z0 - .38), iron, bev=.03) for q in (-1, 1)]
            live('scr', x, y, z0 + h / 2, w, h, 'breathe', .6, phase, .06) if deg else live('scr', x, y, z0 + h / 2, w, h, 'scroll', 1., phase, h / 2)
            c = mean / max(mean.max(), 1e-4); lamp((x, y - .35, z0 + h / 2), 75 * mean.mean() * s * s / 6, '#%02x%02x%02x' % tuple(int(255 * v ** .45) for v in c), w * .8, 'AREA', (x, y - 6, 0), h * .8)
    screen(-8.2, 14, 3.0, 4.2, (0, 2), phase=.1); screen(9.1, 14, 3.0, 4.2, (5, 1), phase=.45); screen(-16.2, 14.2, 3.1, 4.2, (3, 4), 24, .3); screen(17.2, 14.2, 3.0, 4.2, (2, 3), -26, .7)
    flush(); bpy.context.view_layer.update(); M = Matrix.Translation((0, 0, G0)); [setattr(o, 'matrix_world', M @ o.matrix_world) for l in lifted for o in LAY.get(l, [])]; [setattr(o, 'matrix_world', M @ o.matrix_world) for o in bpy.data.objects if o.type == 'LIGHT' and o not in L0]; KIT['live'].update({l: [(v[0], v[1], v[2] + G0, *v[3:]) for v in KIT['live'][l]] for l in lifted if l in KIT['live']})
    # ---- mid and far: towers with their offices half empty, a mountain in the gap, the last light
    gl = [pm('g%d' % i, c, .5, 0, e) for i, (c, e) in enumerate((('#ffc98c', .5), ('#f0d4a8', .36), ('#a8bcd8', .34), ('#c4ccd8', .26), ('#e8a070', .4)))]; tw, tw2 = pm('tw', '#2a3040', .35, .4), pm('tw2', '#3a3644', .4, .3)
    for i in range(12): x = -36 + i * 6.4 + U(-1, 1); gap = -7 < x < 9.5; h = U(14, 28); gap or tower('tow', x, 52 + U(-5, 5), U(4, 5.8), 5, h, R.choice((tw, tw2)), gl, .95, .3, cols=7)
    for i in range(26): x = -78 + i * 6.3 + U(-1.5, 1.5); gap = -14 < x < 16; tower('far', x, 92 + U(-6, 6), U(4.5, 8), 5, U(3, 6) if gap else U(16, 46), tw, gl, 1.35, .3, cols=7, top=not gap)
    ridge('far', 118, 15, pm('mt', '#4c4a68', .9, 0, .05), 4.4, x=120)
    m, t, b = nt('skyback'); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.010, .010, .055); n = N('ShaderNodeTexNoise'); n.inputs['Detail'].default_value = 7; n.inputs['Scale'].default_value = 1.7; n.inputs['Distortion'].default_value = .6; sp = N('ShaderNodeSeparateXYZ'); q = N('ShaderNodeMapRange'); q.inputs['From Min'].default_value = 4; q.inputs['From Max'].default_value = 92; ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .50; cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .24, (.80, .40, .25, 1); e[1].position, e[1].color = 1.1, (.022, .036, .100, 1)
    for p_, c_ in ((.36, (.52, .25, .25, 1)), (.50, (.25, .17, .30, 1)), (.70, (.085, .105, .250, 1))): k = e.new(p_); k.color = c_
    L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(g.outputs['Position'], sp.inputs[0]); L(sp.outputs[2], q.inputs['Value']); L(n.outputs[0], ad.inputs[0]); L(q.outputs[0], ad.inputs[2]); L(ad.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .9; b.inputs['Base Color'].default_value = (0, 0, 0, 1); o = from_data('sky', [(-260, 150, -5), (260, 150, -5), (260, 150, 160), (-260, 150, 160)], [(0, 1, 2, 3)], False); o.visible_diffuse = False; add('far', setm(o, m))
    # ---- on the square itself: the hug stand, the balloon cart, benches, planters, lamp posts
    x, y = 8.7, 8.3; kw, kh = 3.0, 2.75
    bx('mid', (kw, 1.9, .12), (x, y, .06), conc, bev=.02); [qb('mid', (.055, .05, .92), (x - kw / 2 + .05 + i * .0725, y - .93, .58), slat) for i in range(41)]; bx('mid', (kw + .1, .5, .05), (x, y - .85, 1.07), slat, bev=.01); [bx('mid', (.09, .09, kh), (x + a * (kw / 2 - .05), y + b * .9, kh / 2), dark) for a in (-1, 1) for b in (-1, 1)]; sage = grime(pm('sage', '#5f7a74', .55, vary=.3), .4); bx('mid', (kw, .06, kh), (x, y + .92, kh / 2), sage); [bx('mid', (.05, 1.8, kh), (x + s * kw / 2, y, kh / 2), sage) for s in (-1, 1)]; bx('mid', (kw + .5, 2.6, .12), (x, y - .15, kh + .06), dark, bev=.03); bx('mid', (kw - .3, .3, .03), (x, y + .75, 1.75), slat)
    for i in range(11): a = x - 1.25 + i * .25; h = U(.1, .24); qb('mid', (.14, .14, h), (a, y + .75, 1.765 + h / 2), pm('jar%d' % (i % 4), ('#8a5a64', '#5a7080', '#a08a5c', '#c0b8ac')[i % 4], .4))
    for a in (-.9, 0, .9): rod('mid', [(x + a, y - .5, kh), (x + a, y - .5, 2.35)], .006, iron, 4); lathe('mid', [(.02, .12), (.13, 0), (.12, 0), (.01, .1)], (x + a, y - .5, 2.26), dark, 14); add('mid', setm(sphere('kb', .045, (x + a, y - .5, 2.28), 10, 8), bulb)); lamp((x + a, y - .5, 2.18), 24, '#ffca92', .06); lamp((x + a, y - 1.3, 2.5), 16, '#ffd6a8', .1)
    box_sign('mid', 'FREE HUGS', (x, y - 1.38, kh + .38), .44, '#5a2438', '#e0c4b8', lit=1.2); figure('mid', x - .4, y - .1, .12, rz=.1, seed=14); lathe('mid', [(.02, 0), (.17, 0), (.17, .02), (.02, .03), (.02, .7), (.17, .71), (.17, .76), (0, .77)], (x - .8, y - 1.5, 0), dark, 16); lathe('mid', [(.02, 0), (.17, 0), (.17, .02), (.02, .03), (.02, .7), (.17, .71), (.17, .76), (0, .77)], (x + .1, y - 1.55, 0), dark, 16)
    with turned('mid', x + 2.1, y - .9, -18): bx('mid', (.62, .05, 1.0), (x + 2.1, y - .9, .55), slat, (-.16, 0, 0), .01); bx('mid', (.54, .02, .86), (x + 2.1, y - .94, .57), night, (-.16, 0, 0)); text('mid', 'hugs\n0.00', (x + 2.1, y - .955, .62), .2, white, rot=(math.pi / 2 - .16, 0, 0), depth=.001, font='PermanentMarker-Regular.ttf')
    x, y = -9.4, 7.4; bx('mid', (1.25, .7, .62), (x, y, .72), pm('cart', '#54707a', .5, .1), bev=.05); bx('mid', (1.32, .78, .05), (x, y, 1.06), slat, bev=.01)
    for s in (-1, 1): [add('mid', setm(torus('wh', .30, .022, (x + s * .38, y - .38, .31), 36, 8, rot=(math.pi / 2, 0, 0)), night))]; [rod('mid', [(x + s * .38, y - .38, .31), (x + s * .38 + math.cos(a) * .3, y - .38, .31 + math.sin(a) * .3)], .006, steel, 4) for a in np.linspace(0, 6.28, 13)[:-1]]
    rod('mid', [(x + .62, y, .95), (x + .95, y, 1.05), (x + 1.0, y, 1.05)], .018, steel, 7); lathe('mid', [(0, 0), (.1, 0), (.1, .5), (.05, .58), (.03, .66), (0, .66)], (x - .4, y + .05, 1.085), pm('gas', '#8a4a50', .35, .5), 18); lathe('mid', [(0, 0), (.1, 0), (.1, .5), (.05, .58), (.03, .66), (0, .66)], (x - .15, y + .1, 1.085), pm('gas2', '#8a8a92', .35, .5), 18)
    def heart(l, c, s, m, rz):
        """A foil balloon: two sheets welded at the rim, blown up, with creases that run in from the seam."""
        n, k = 72, 12; A = np.linspace(0, 2 * math.pi, n, endpoint=False); O = np.stack([16 * np.sin(A) ** 3 / 17, (13 * np.cos(A) - 5 * np.cos(2 * A) - 2 * np.cos(3 * A) - np.cos(4 * A)) / 17], 1); O[:, 1] += .12; cr = .5 + .5 * np.sin(A * 23 + 2 * np.sin(A * 5)); P = []; F = []
        for side in (-1, 1):
            b = len(P)
            for j in range(k + 1): f = 1 - j / k * .999; t = .40 * (max(0, 1 - f ** 2.6)) ** .55 * (1 - .22 * cr * f ** 5); P += [(x_ * f * s, side * v * s, z_ * f * s) for (x_, z_), v in zip(O, t if hasattr(t, '__len__') else [t] * n)]
            F += [(b + j * n + i, b + j * n + (i + 1) % n, b + (j + 1) * n + (i + 1) % n, b + (j + 1) * n + i)[::side] for j in range(k) for i in range(n)]
        o = from_data('ht', P, F); o.matrix_world = Matrix.Translation(c) @ Matrix.Rotation(rz, 4, 'Z') @ Matrix.Rotation(U(-.14, .14), 4, 'Y'); return add(l, setm(o, m))
    for i, (a, z, b, s, c) in enumerate(((-.75, 3.25, .1, .36, '#a84a62'), (-.15, 3.75, -.1, .40, '#8c84b4'), (.55, 3.35, .15, .35, '#b08a50'), (.95, 4.05, 0, .36, '#a84a62'), (.25, 4.45, .2, .34, '#6a8cac'), (-.6, 4.2, .25, .35, '#b07a94'))): heart('bal', (x + a, y + b, z), s, pm('foil' + c, c, .16, .85), U(-.5, .5)); P = [(x + .5 + (a - .5) * t ** .7, y + b * t, 1.05 + (z - s * .95 - 1.05) * t) for t in np.linspace(0, 1, 7)]; rod('bal', P, .004, white, 4)
    for x, r in ((-12.9, 1), (11.9, 2)):                                     # long stone planters with a bench on the street side
        bx('near', (3.2, .9, .5), (x, 5.9, .27), stone, bev=.02); bx('near', (3.3, 1.0, .07), (x, 5.9, .54), cap_, bev=.015); qb('near', (3.1, .01, .02), (x, 5.44, .06), ledw); leaves('near', [(x - 1.4 + i * .28 + U(-.1, .1), 5.9 + U(-.2, .2), .74 + U(-.04, .12), .30, .32, .26) for i in range(11)], 620, leaf, .045, r); [put('near', 'shrub_02', (x + q, 5.9, .5), .75, q * 3 + r) for q in (-.9, .8)]
    for x in (-3.4, 5.7):                                                    # slim benches, slats on steel feet
        [bx('near', (2.1, .085, .04), (x, 5.5 + k * .105, .46), slat, bev=.006) for k in range(5)]; [bx('near', d_, (x + s * .8, 5.71, z_), steel) for s in (-1, 1) for d_, z_ in (((.06, .5, .03), .425), ((.06, .09, .42), .21), ((.06, .46, .02), .01))]; qb('near', (1.5, .03, .015), (x, 5.72, .405), led)
    for x, s, flag in ((-6.9, -1, 0), (3.95, -1, 1), (-13.6, 1, 1), (13.9, -1, 1)):              # lamp posts with a cloth banner
        lathe('near', [(.14, 0), (.14, .04), (.075, .06), (.065, 1.1), (.05, 1.14)], (x, 5.1, 0), dark, 18); rod('near', [(x, 5.1, 1.1), (x, 5.1, 4.9)], .046, dark, 12); bx('near', (1.25, .16, .07), (x + s * .5, 5.1, 4.93), dark, bev=.02); qb('near', (.9, .11, .02), (x + s * .6, 5.1, 4.89), pm('led', '#ffdcae', .4, 0, 9)); lamp((x + s * .6, 5.1, 4.75), 120, '#ffd2a0', .25)
        if not flag: continue
        o = sheet('ban', 7, 22, lambda u, v: (x + s * (.10 + u * .52), 5.1 + .035 * math.sin(v * 7 + u * 2) * v, 4.45 - v * 1.35)); solidify(o, .004, 0); add('near', setm(o, pm('bann', '#57344e', .85, vary=.35))); A = np.linspace(0, 2 * math.pi, 40)[:-1]; h_ = from_data('bh', [(x + s * .36 + 16 * math.sin(a) ** 3 / 17 * .15, 5.1 - .045 - .0, 3.85 + (13 * math.cos(a) - 5 * math.cos(2 * a) - 2 * math.cos(3 * a) - math.cos(4 * a)) / 17 * .15) for a in A], [tuple(range(39))], False); add('near', setm(h_, pm('banh', '#c8b0b4', .8))); rod('near', [(x, 5.1, 4.47), (x + s * .68, 5.1, 4.47)], .012, steel, 6); rod('near', [(x, 5.1, 3.1), (x + s * .68, 5.1, 3.1)], .010, steel, 6)
    for x in (-8.2, -4.9, 5.4, 8.6): lathe('near', [(.075, 0), (.075, .78), (.06, .80), (.06, .84), (.075, .85), (.07, .90), (0, .91)], (x, 5.0, 0), steel, 20); lathe('near', [(.058, .80), (.062, .805), (.062, .838), (.058, .84)], (x, 5.0, 0), ledw, 16)
    with turned('near', 1.3, 6.0, 24):                                       # a small delivery robot waits for its customer
        x, y = 1.3, 6.0; bx('near', (.62, .46, .34), (x, y, .36), white, bev=.07); bx('near', (.56, .42, .05), (x, y, .55), dark, bev=.02); bx('near', (.40, .02, .13), (x, y - .228, .40), night, bev=.006); [add('near', setm(sphere('re', .014, (x + s * .08, y - .242, .40), 8, 6), pm('reye', '#9fd8ff', .4, 0, 5))) for s in (-1, 1)]; [add('near', setm(cyl('rw', .10, .07, (x + a * .22, y + s * .25, .10), (math.pi / 2, 0, 0), 20), night)) for a in (-1, 0, 1) for s in (-1, 1)]; rod('near', [(x + .26, y + .15, .5), (x + .26, y + .15, 1.25)], .006, steel, 5); quad('near', pm('flag', '#b0603c', .8), [(x + .26, y + .15, 1.25), (x + .44, y + .15, 1.19), (x + .26, y + .15, 1.12), (x + .26, y + .15, 1.2)])
    lathe('near', [(0, 0), (.2, 0), (.22, .05), (.22, .78), (.24, .80), (.24, .86), (.12, .90), (0, .90)], (7.6, 5.6, 0), pm('bin', '#5a5e66', .45, .5), 24); lathe('near', [(0, 0), (.2, 0), (.22, .05), (.22, .78), (.24, .80), (.24, .86), (.12, .90), (0, .90)], (-5.9, 5.8, 0), pm('bin', '#5a5e66', .45, .5), 24)
    # ---- people
    c = Cast('tech', 9, seed=6); [q.update(u) for q, u in zip(c, (dict(act='phone'), dict(act='fold', top='#8e8a84'), dict(act='hips', sex='female', do='long', hat=None, beard=0, top='#7a4a58'), dict(act='pocket', kit='coat', top='#3c4454', hat='beanie', trim='#8a5a4a'), dict(act='clap', top='#a09a8c'), dict(act='phone', sex='female', do='bob', hat=None, beard=0, kit='coat', top='#8a7458'), dict(act='stand', kit='hoodie', hat='hood', top='#4a5a5c'), dict(act='fold', do='afro', top='#6a5a7c'), dict(act='sit', kit='jacket', top='#6a5040', low='#3a4656')))]; up = list(range(8))
    crowd(key, c, [(-12.8, 7.0, 9.3, 0, 8, dict(rows=up)), (-13.5, 13.5, 10.75, .45, 12, dict(rows=up)), (-14.5, 14.5, 11.8, .9, 13, dict(rows=up)), (-8.8, -2.4, 9.9, 0, 3, dict(rows=[8])), (2.4, 8.8, 11.0, .45, 3, dict(rows=[8])), (-8.2, -6.2, 7.3, 0, 2, dict(rows=up))], lite=22, mid=.55, lum=.06, cap=64)
    end_walls('rail', pm('wst2', '#9aa0ac', .35, .85), pm('wbd', '#2e2c46', .5)); A = np.linspace(0, 2 * math.pi, 21)[:-1]; wh_, wl_ = pm('wht', '#b0647c', .6, 0, .2), pm('wln', '#b8a8ee', .4, 0, 1.2)
    for a, b, pt in ((-3.2, -.8, 'fixed'), (-.8, .8, 'mid'), (.8, 2.9, 'fixed'), (2.9, 5., 'fixed')):       # boards of the barrier: a light line and hearts, which may be mirrored
        X = -8.712; wall_add(setm(from_data('wl', [(X, a + .1, .985), (X, b - .1, .985), (X, b - .1, 1.005), (X, a + .1, 1.005)], [(0, 1, 2, 3)], False), wl_), pt); n = 2 if pt == 'mid' else 3
        for i in range(n): cy = a + (i + .5) * (b - a) / n; wall_add(setm(from_data('wh', [(X, cy - 16 * math.sin(t) ** 3 / 17 * .15, .70 + (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17 * .15) for t in A], [tuple(range(20))], False), wh_), pt)
    shards('glass', ('#4a4478', '#8a8ea0', '#6a6a9a'), sparks=True)
    air(0, 9.0, 0, 30, .8, 'mist', '#b8b4d0', .08); air(1, 14, .9, 34, 1.4, 'mist', '#c8b0bc', .12); air(9.6, 9.0, 2.7, .9, 1.8, 'steam', alpha=.10)
    sky('belfast_sunset_puresky', .42, 2.2, tint=(.72, .78, 1.15)); sun(key, .9, '#cdd4f6', size=1.1); lamp((-9, -6, 9), 800, '#dcdff2', 6, 'AREA', (0, 6, 1)); lamp((9, -5, 8), 740, '#dce2f4', 6, 'AREA', (2, 7, 1)); [lamp((x, 15.4, 3.5), 210, '#ffb478', 5, 'AREA', (x * .9, 6, 0), .6) for x in (-8, 8.6)]; lamp((0, 6, 16), 2400, '#a8b4e4', 8, 'AREA', (0, 17, 4)); lamp((0, 24, 34), 9000, '#a8b0d8', 16, 'AREA', (0, 52, 10))
    return dict(far=dict(y=92, soft=1.2, w=1300, q=66), tow=dict(y=50, soft=.9, w=1500, q=62), ave=dict(y=27, q=66, w=1900), bld=dict(y=18, q=66, soft=.5), scr=dict(y=14, q=64, w=2300, soft=.3, hot=.5), tree=dict(y=13.2, q=58, soft=.3, sway=(.03, .9, 2.6, 6.5)), stp=dict(y=12, q=68), mid=dict(y=8, w=2400, q=72), bal=dict(y=7.4, w=2200, q=72, sway=(.045, 1.1, 1.2, 4.6)), near=dict(y=5.4, w=2700, q=72, hi=.46), ground=0)

def runway():
    """Cloud Nine Runway: an apron on a hazy morning. Left our own twin-jet, 37 m long, nose turned to the fight; right HANGAR 365 with its doors half open; between them a pale gap with tower and terminal."""
    key = 'runway'; rr = random.Random(9); pi = math.pi; Eul = __import__('mathutils').Euler; from scipy.interpolate import PchipInterpolator as Pch
    # ---- node helpers: M = one math node on numbers or sockets, over = paint a colour on top of what a material has
    def M(t, op, a, b=0., c=None):
        n = t.nodes.new('ShaderNodeMath'); n.operation = op
        for i, v in enumerate((a, b) if c is None else (a, b, c)): (t.links.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v))
        return n.outputs[0]
    def mr(t, v, a, b, c=0., d=1.): n = t.nodes.new('ShaderNodeMapRange'); t.links.new(v, n.inputs['Value']); [setattr(n.inputs[k], 'default_value', q) for k, q in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b, c, d))]; return n.outputs[0]
    def pos(t, own=False): g = t.nodes.new('ShaderNodeTexCoord' if own else 'ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); o = g.outputs['Object' if own else 'Position']; t.links.new(o, s.inputs[0]); return o, s.outputs        # own: the thing's own metres, before it was turned
    def nz(t, p, scale, k=(1, 1, 1), detail=6): mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = k; t.links.new(p, mp.inputs[0]); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; t.links.new(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def over(m, fac, col, rough=None, metal=None):
        t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
        for k, v in (('Base Color', col), ('Roughness', rough), ('Metallic', metal)):
            if v is None: continue
            s = b.inputs[k]; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA' if k == 'Base Color' else 'FLOAT'; i, j, o = (6, 7, 2) if k == 'Base Color' else (2, 3, 0); (t.links.new(s.links[0].from_socket, x.inputs[i]) if s.links else setattr(x.inputs[i], 'default_value', s.default_value)); x.inputs[j].default_value = (*hexc(v), 1) if k == 'Base Color' else v; t.links.new(fac, x.inputs[0]); t.links.new(x.outputs[o], s)
        return m
    def bump(m, h, d=.01, k=.6): t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = k; bp.inputs['Distance'].default_value = d; t.links.new(h, bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); return m
    HAZE = '#c3c4c2'
    def dusty(m, k, z1=8., low=.30, e=.62, col=None):                                  # morning air between us and far things: always k, a little more near the ground
        if m.get('dust'): return m
        m['dust'] = 1; t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); s = o.inputs[0].links[0].from_socket; p, x = pos(t); f = mr(t, x[2], 0, z1, min(.97, k + low), k); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*hexc(col or HAZE), 1); em.inputs[1].default_value = e; mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(f, mx.inputs[0]); t.links.new(s, mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0]); return m
    def put_at(o, loc, rot): o.matrix_world = Matrix.Translation(loc) @ Eul(rot).to_matrix().to_4x4(); return bake(o)
    def hlathe(layer, prof, loc, m, rot=(0, pi / 2, 0), seg=28): return put_at(lathe(layer, prof, (0, 0, 0), m, seg), loc, rot)
    def bar(layer, p, q, w, m): return rod(layer, [p, q], w * .7, m, 4)
    def grid(layer, f, nu, nv, m): return add(layer, setm(sheet('g', nu, nv, f), m))

    # ---- materials
    conc = grime(tx('concrete_wall_008', 2.6, '#a8a8a6'), .55); steel = grime(pm('stl', '#6a7076', .45, .75), .5, .6, .6); dark = pm('dks', '#22262b', .55, .4); galv = pm('glv', '#8f959a', .42, .85, vary=.5); rubb = pm('rub', '#17181a', .85); chrome = pm('chr', '#c4c8cc', .16, 1.); black = pm('blk', '#08090b', .7); glass = pm('gls', '#10161c', .07, .3, coat=.5)
    blue = grime(pm('blu', '#2c527e', .38, .1, coat=.3, vary=.25), .35, 1.4, .5, '#15181c'); ochre = grime(pm('och', '#97782e', .55, .1, vary=.5), .7, .6, .6, '#1e1a14'); white = grime(pm('wht', '#a9adaf', .5, .1, vary=.3), .5, .8, .6, '#3a352e'); oxide = grime(pm('oxd', '#8a3e2c', .6, .1, vary=.35), .45, .7, .5); lit = pm('tub', '#f2f6ff', .4, 0, 8)

    # ---- floor: asphalt under the fight, poured slabs behind it, tar joints, rubber, a faded stand number
    slab = lambda X, Y: rect(X, Y, -99, 99, 3.55, 99, .02); damp = lambda X, Y: .05 + .24 * smoothstep(.56, .74, vnoise(X, Y * 1.7, 2.6, 7))
    floor('asphalt_pit_lane', 4., '#c0d2ec', gloss=damp, relief=.014, stain=.24, mark='crack', cloud=.14, far=.05, cap=40, puddles=[(-7.6, 2.6, 1.3, .55), (5.6, 3.0, 1.1, .5)], b=dict(name='asphalt_04', size=4.5, tint='#7e858c', gloss=.04, relief=.008, cap=18, where=slab))
    tar, yel, wht = '#505357', '#a8862c', '#a9adaf'; upd = bpy.context.view_layer.update
    line(-40, 3.55, 40, 3.55, .05, tar, .0); [line(-60, y, 60, y, .035, tar, .0) for y in (8.1, 12.6, 17.1, 21.6, 27, 33)]; [line(x * 5.2 + 1.9, 3.55, x * 5.2 + 1.9, 46, .035, tar, .0) for x in range(-8, 9)]
    for k, (x0, y0, x1) in enumerate(((-14, -1.35, -2.2), (1.4, 1.75, 13.5), (-9.5, 2.35, -1.2))):           # mended cracks: a wandering band of tar
        P = [(x0 + (x1 - x0) * i / 26, y0 + .22 * noise.noise(V((i * .35, k * 7., 1))) + .08 * noise.noise(V((i * 1.1, k * 3., 4)))) for i in range(27)]; [line(*a, *b, rr.uniform(.035, .075), '#4a4c4f', .12) for a, b in zip(P, P[1:])]
    path = [(-22 + .6 * i, 2.45 + 7.2 / (1 + math.exp((-22 + .6 * i + 11.2) * -.62)) - 7.2) for i in range(34)]
    line(-24, 2.72, 24, 2.72, .15, yel); [line(-24, 2.72 + s * .135, 24, 2.72 + s * .135, .05, '#5a5c5f') for s in (-1, 1)]; line(-4.1, 2.72, -4.1, 15.2, .15, yel)     # taxi line with its dark edge, and the stand's lead-in line under the nose
    [hoop(-4.1 - 1.6, 2.72 + 1.6, 1.6, .15, yel, a0=-90, a1=0, n=24)]
    for r_, n_ in ((1.02, 48),): hoop(0, .15, 2.5, .09, wht, n=96)
    letters('365', 0, -.28, 1.9, wht, 'Oswald.ttf'); upd(); letters('STAND', 0, 1.12, .42, wht, 'Oswald.ttf'); upd(); letters('HOLD', -8.2, 2.02, .55, yel, 'Oswald.ttf'); upd(); letters('NO ENTRY', 8.0, 2.02, .42, yel, 'Oswald.ttf'); upd()
    for i in range(-24, 25): x = i * .9; paint([(x, 3.72), (x + .45, 3.72), (x + .62, 3.94), (x + .17, 3.94)], '#8a4438')                                            # red edge of the safe zone
    for x0, y0, bend, w in ((-13, .55, 1.5, .24), (-13, 1.35, 1.5, .24), (-3, -2.3, 1.9, .17), (-3, -1.5, 1.9, .17)): P = [(x0 + i * .8, y0 + bend * math.sin(i / 20 * 2.2)) for i in range(20)]; [line(*a, *b, w, '#676a6c') for a, b in zip(P, P[1:])]
    for x, y, r in ((-5.2, -1.3, .24), (-4.9, -1.15, .1), (3.9, .9, .30), (6.9, -.7, .2), (7.2, -.55, .08), (-1.9, 2.1, .16)): paint([(x + math.cos(a) * r * (1 + .35 * noise.noise(V((math.cos(a) * 1.3, math.sin(a) * 1.3, x)))), y + .8 * math.sin(a) * r * (1 + .35 * noise.noise(V((math.cos(a) * 1.3, math.sin(a) * 1.3, x + 5))))) for a in np.linspace(0, 2 * pi, 22)[:-1]], '#55565a', .14)

    # ---- an airliner of our own. Modelled with the nose tip at the origin, tail along -x, our side -y; then turned, scaled and placed
    def skin(name, base, tail, belly, k=1., dust=0.):
        """Painted aluminium: panels with rivet rows, belly grey, a blue rear, streaks running back, grime underneath."""
        if ('skin', name) in MATS: return MATS['skin', name]
        m, t, b = nt(name); p, x = pos(t, True); b.inputs['Base Color'].default_value = (*hexc(base), 1); b.inputs['Coat Weight'].default_value = .35; b.inputs['Coat Roughness'].default_value = .12; t.links.new(mr(t, nz(t, p, .9), .3, .7, .30, .48), b.inputs['Roughness'])
        arc = M(t, 'MULTIPLY', M(t, 'ARCTAN2', M(t, 'SUBTRACT', x[2], 3.9), M(t, 'MULTIPLY', x[1], -1.)), 1.97); near = lambda v, per: M(t, 'MULTIPLY', M(t, 'ABSOLUTE', M(t, 'SUBTRACT', M(t, 'FRACT', M(t, 'DIVIDE', v, per)), .5)), per)       # distance to the seam, half a panel away from its middle
        cell = lambda v, per: M(t, 'FLOOR', M(t, 'DIVIDE', v, per)); cb = t.nodes.new('ShaderNodeCombineXYZ'); t.links.new(M(t, 'FLOOR', M(t, 'ADD', M(t, 'DIVIDE', x[0], 1.9), .5)), cb.inputs[0]); t.links.new(M(t, 'FLOOR', M(t, 'ADD', M(t, 'DIVIDE', arc, 1.24), .5)), cb.inputs[1]); w = t.nodes.new('ShaderNodeTexWhiteNoise'); t.links.new(cb.outputs[0], w.inputs['Vector']); over(m, mr(t, w.outputs['Value'], 0, 1, 0, .16), '#6c747a')
        dx, da = near(x[0], 1.9), near(arc, 1.24)                            # seams: round the body every 1.9 m, along it every 1.24 m
        dot = lambda u, v, per: M(t, 'SQRT', M(t, 'ADD', M(t, 'POWER', M(t, 'SUBTRACT', u, .07), 2.), M(t, 'POWER', near(v, per), 2.)))
        riv = M(t, 'MAXIMUM', mr(t, dot(dx, arc, .12), .012, .026, 1, 0), mr(t, dot(da, x[0], .12), .012, .026, 1, 0)); sm = M(t, 'MINIMUM', dx, da); seam = mr(t, sm, .006, .016, 1, 0)
        swp = M(t, 'ADD', M(t, 'ADD', x[0], 21.5), M(t, 'MULTIPLY', M(t, 'SUBTRACT', x[2], 3.9), -1.5)); over(m, mr(t, M(t, 'ADD', x[2], M(t, 'MULTIPLY', x[0], .004)), 2.96, 2.98, 1, 0), belly, .5); over(m, M(t, 'MULTIPLY', mr(t, M(t, 'ABSOLUTE', M(t, 'SUBTRACT', x[2], 3.10)), .050, .058, 1, 0), .9), tail, .35)
        over(m, mr(t, swp, -.03, .0, 1, 0), tail, .32); over(m, M(t, 'MULTIPLY', mr(t, M(t, 'ABSOLUTE', M(t, 'SUBTRACT', swp, .55)), .16, .17, 1, 0), .9), tail, .32)
        over(m, M(t, 'MULTIPLY', mr(t, nz(t, p, 1.7, (.16, 1, 1), 9), .48, .74), .28), '#4c4a46', .6); over(m, M(t, 'MULTIPLY', mr(t, nz(t, p, 2.6, (1, 1, .14), 7), .55, .78), mr(t, x[2], 2.2, 4.2, .5, .06)), '#3c3934', .65); over(m, M(t, 'MULTIPLY', mr(t, x[2], 2.0, 2.6, 1, 0), .5), '#35322e', .7); over(m, M(t, 'MULTIPLY', seam, .62), '#2c3034', .7); over(m, M(t, 'MULTIPLY', riv, .30), '#3a3e42', .6)
        bump(m, M(t, 'ADD', M(t, 'MULTIPLY', seam, -1.), M(t, 'ADD', M(t, 'MULTIPLY', riv, .5), M(t, 'MULTIPLY', nz(t, p, .8, (1, 1, 1), 2), 1.4))), .012, .5); MATS['skin', name] = m
        return dusty(m, *dust) if dust else m
    sS = (0, .12, .4, .9, 1.5, 2.2, 2.9, 3.6, 4.6, 6.2, 23.5, 27, 30.5, 34, 37); TOP = Pch(sS, (3.32, 3.66, 3.98, 4.28, 4.60, 5.10, 5.50, 5.71, 5.84, 5.90, 5.90, 5.88, 5.78, 5.45, 4.95)); BOT = Pch(sS, (3.30, 3.00, 2.76, 2.50, 2.29, 2.13, 2.03, 1.96, 1.92, 1.90, 1.90, 2.35, 3.10, 3.95, 4.55)); WID = Pch(sS, (.01, .36, .72, 1.08, 1.39, 1.62, 1.78, 1.88, 1.95, 1.975, 1.975, 1.84, 1.45, .84, .16))
    def S(s, a, off=0.):                                                     # a point on the skin: s metres behind the nose, a = angle up from our side, off = how far it stands proud
        t_, b_, w_ = float(TOP(s)), float(BOT(s)), float(WID(s)); zm, h_ = (t_ + b_) / 2, max(.01, (t_ - b_) / 2); c, q = math.cos(a), math.sin(a); n = V((0, -c / max(w_, .05), q / h_)).normalized(); return V((-s, -w_ * c, zm + h_ * q)) + n * off
    def Sz(s, z, off=0., side=1): t_, b_ = float(TOP(s)), float(BOT(s)); a = math.asin(max(-1, min(1, (z - (t_ + b_) / 2) / ((t_ - b_) / 2)))); return S(s, a if side > 0 else pi - a, off)
    def plane(layer, nx, ny, deg, sk, mb, k=1., z0=0., full=True, gear=True, name='CLOUD NINE', ink=None, mats=None):
        flush(); n0 = len(LAY.get(layer, [])); met, drk, gl, lip, eng = mats or (galv, dark, glass, chrome, mb)
        L = layer; s_ = np.concatenate([np.linspace(0, 1, 9) ** 2 * 1.2, np.linspace(1.4, 6.5, 20), np.linspace(7.2, 23.5, 20), np.linspace(24.3, 37, 18)]); o = ring_sheet('fus', 72 if full else 36, len(s_), lambda a, v: S(float(s_[int(round(v * (len(s_) - 1)))]), a)); add(L, setm(face_out(o), sk)); add(L, setm(sphere('fair', 1., (-15.6, 0, 2.2), 30, 16, (5.2, 1.75, .78)), sk))
        def pane(q, off, m, side=1, g=1.):                                   # four corners (s, degrees) filled with a bent patch
            c = [sum(p_[i] for p_ in q) / 4 for i in (0, 1)]; q = [(c[0] + (a - c[0]) * g, c[1] + (b - c[1]) * g) for a, b in q]; r_ = lambda a: math.radians(a if side > 0 else 180 - a)
            grid(L, lambda u, v: S((q[0][0] * (1 - u) + q[1][0] * u) * (1 - v) + (q[3][0] * (1 - u) + q[2][0] * u) * v, r_((q[0][1] * (1 - u) + q[1][1] * u) * (1 - v) + (q[3][1] * (1 - u) + q[2][1] * u) * v), off), 12, 12, m)
        for sd in (1, -1):
            for q in (((1.62, 86.5), (1.98, 46), (2.68, 57), (2.40, 87)), ((2.06, 42), (3.02, 34), (3.26, 49), (2.76, 54)), ((3.13, 33.5), (3.72, 32), (3.80, 45), (3.37, 48.5))): pane(q, .012, drk, sd, 1.11); pane(q, .022, gl, sd)
        if full:
            sh = pm('pbl', '#8d9294', .7); rim = pm('prm', '#8a9196', .35, .6)
            for i in range(41):                                              # cabin windows, one every 53 cm, some blinds down
                s = 7.0 + i * .53
                if 10.5 < s < 10.6: continue
                for w_, h_, off, m_, dz in ((.155, .225, .006, rim, 0), (.118, .185, .011, gl, 0)) + (((.112, .09, .014, sh, .085),) if rr.random() < .33 else ()): P = [(s + math.copysign(abs(math.cos(a)) ** .55, math.cos(a)) * w_, 4.34 + dz + math.copysign(abs(math.sin(a)) ** .55, math.sin(a)) * h_) for a in np.linspace(0, 2 * pi, 21)[:-1]]; o = from_data('pw', [Sz(a, b_, off) for a, b_ in P], [tuple(range(20))], False); add(L, setm(o, m_))
            def outline(s0, s1, z0_, z1_, r=.16, w=.014, m=drk):
                P = [(sx + math.cos(a) * r, zz + math.sin(a) * r) for sx, zz, a0 in ((s1 - r, z1_ - r, 0), (s0 + r, z1_ - r, pi / 2), (s0 + r, z0_ + r, pi), (s1 - r, z0_ + r, 1.5 * pi)) for a in np.linspace(a0, a0 + pi / 2, 5)]; rod(L, [Sz(a, b_, .004) for a, b_ in P + P[:1]], w, m, 5)
            outline(5.15, 5.98, 2.98, 4.86); outline(8.1, 10.0, 2.14, 3.36, .1); outline(3.95, 4.5, 2.2, 2.7, .05, .010); outline(6.5, 7.0, 2.2, 2.55, .05, .010)
            bx(L, (.34, .05, .09), Sz(5.72, 3.86, .0), met, bev=.01); o = from_data('pw', [Sz(5.56 + math.cos(a) * .10, 4.45 + math.sin(a) * .14, .01) for a in np.linspace(0, 2 * pi, 17)[:-1]], [tuple(range(16))], False); add(L, setm(o, gl)); [bx(L, (.16, .04, .05), Sz(x, 2.24, 0), met) for x in (8.4, 9.05, 9.7)]
            for s, z_ in ((2.35, 3.05), (2.62, 2.78)): p = Sz(s, z_); rod(L, [p, p + V((-.02, -.13, 0)), p + V((.16, -.15, 0))], .014, met, 6)                  # pitot tubes, aerials, drains, a beacon
            [add(L, setm(solidify(from_data('ae', [(-s, 0, z_ - .02), (-s - .42, 0, z_ - .02), (-s - .46, 0, z_ + u * .38), (-s - .26, 0, z_ + u * .38)], [(0, 1, 2, 3)], False), .03, 0), met)) for s, z_, u in ((9.5, 5.9, 1), (7.6, 1.92, -1), (17, 5.9, 1))]
            t_ = text(L, name, (0, 0, 0), 1.2, ink, rot=(0, 0, 0), depth=0, font='Oswald.ttf'); bm = bmesh.new(); bm.from_mesh(t_.data); [bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, h_, 0), plane_no=(0, 1, 0)) for h_ in np.arange(-.7, .71, .07)]; bm.to_mesh(t_.data); bm.free(); q = co(t_); set_co(t_, np.array([S(10.8 - x, math.asin(max(-1, min(1, (5.17 - 3.9) / 2.))) + (y_ + .0) / 1.99, .008) for x, y_, _ in q]))
        # wings: sections of a real profile, swept 25 degrees and bent up a little
        up = [(1, 0), (.9, .020), (.7, .052), (.5, .072), (.3, .076), (.15, .062), (.05, .038), (.0, .0), (.03, -.022), (.12, -.036), (.3, -.042), (.55, -.030), (.8, -.010)]
        def foil(secs, m, vert=False):
            vs = [(le - c * u, y_, z_ + v * c * f) if not vert else (le - c * u, v * c * f, z_) for le, c, y_, z_, f in secs for u, v in up]; n = len(up); o = from_data('wg', vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(len(secs) - 1) for i in range(n)] + [tuple(range(n)), tuple(range(len(vs) - 1, len(vs) - n - 1, -1))], True); return add(L, setm(face_out(o), m))
        wm = grime(pm('wng' + str(k) + sk.name, '#9aa0a5' if full else '#8f9aa4', .42, .25, vary=.3), .3, 1.6, 0) if not mats else met
        for sd in (-1, 1):
            foil([(-11.6, 7.0, sd * 1.5, 2.45, 1.), (-14.3, 3.9, sd * 6.4, 2.95, .95), (-19.6, 1.6, sd * 17., 3.95, .8), (-20.6, .9, sd * 17.5, 4.9, .7), (-21.3, .5, sd * 17.7, 5.7, .6)], wm)
            for y_ in (4.3, 8.2, 11.6): x_ = -12.6 - y_ * .5 - (2.9 if y_ < 8 else 2.2); add(L, setm(sphere('ff', 1., (x_, sd * y_, 2.52 + .10 * y_), 12, 8, (1.5, .16, .2)), wm))
            foil([(-32.6, 2.9, sd * .7, 5.1, .9), (-35.4, 1.2, sd * 5.9, 5.6, .8)], wm)
            # engine: nacelle with a bare metal lip, 24 blades, spinner, pylon
            C = lambda f, y_=0., z_=0.: (-9.9 + f, sd * 5.75 + y_, 1.84 + z_); hlathe(L, [(.99, .05), (1.06, .0), (1.11, -.12)], C(0), lip, seg=64); hlathe(L, [(1.11, -.12), (1.18, -.6), (1.20, -1.3), (1.17, -2.1), (1.04, -3.0), (.90, -3.6), (.86, -3.6)], C(0), eng, seg=64); hlathe(L, [(.99, .05), (.94, .0), (.90, -.16), (.89, -.9)], C(0), lip if full else drk, seg=64)
            hlathe(L, [(0, -1.02), (.92, -1.0)], C(0), black, seg=40); hlathe(L, [(.62, -3.4), (.55, -4.0), (.44, -4.3), (.40, -4.3)], C(0), met, seg=40); hlathe(L, [(0, -4.9), (.16, -4.6), (.30, -4.2), (.34, -3.9)], C(0), met, seg=30); [hlathe(L, [(1.182 + .022 * (f > -2), f), (1.196 + .022 * (f > -2), f - .012), (1.182 + .022 * (f > -2), f - .024)], C(0), drk, seg=64) for f in (-.62, -1.95)] if full else None
            hlathe(L, [(0, -.28), (.10, -.34), (.20, -.48), (.28, -.68), (.31, -.9)], C(0), drk, seg=30)
            for i in range(24):
                a0 = i * pi / 12
                def bl(u, v, a0=a0): r_ = .29 + .60 * v; tw = .55 + .5 * v; c_ = .15 + .10 * v; e = (u - .5) * c_; a = a0 + e * math.sin(tw) / r_ + .18 * v * v; return C(-.78 - e * math.cos(tw) - .05 * v * v, math.cos(a) * r_, math.sin(a) * r_)
                grid(L, bl, 4, 7, pm('fan', '#565c62', .32, .9))
            if full: rod(L, [C(-.30 - .5 * (u ** 1.3), math.cos(u * 5.) * .27 * u, math.sin(u * 5.) * .27 * u) for u in np.linspace(.12, 1, 18)], .018, pm('spw', '#a8acae', .5), 5)
            o = from_data('pyl', [(-10.9, sd * 5.75 + e, 2.95) for e in (-.12, .12)] + [(-13.9, sd * 5.75 + e, 2.9) for e in (-.16, .16)] + [(-15.6, sd * 5.75 + e, 2.95) for e in (-.05, .05)] + [(-12.9, sd * 5.75 + e, 3.20) for e in (-.10, .10)], [(0, 1, 7, 6), (0, 2, 3, 1), (2, 4, 5, 3), (4, 6, 7, 5), (0, 6, 2), (6, 4, 2), (1, 3, 7), (7, 3, 5)], False); add(L, setm(o, wm))
        foil([(-29.5, 6.2, 0, 5.5, 1.), (-31.3, 5.0, 0, 7.2, 1.), (-35.3, 2.2, 0, 11.8, 1.)], mb, True)
        if gear:
            for x, y_, r_, w_, zt in ((-5.0, 0, .38, .30, 2.1), (-17.7, 3.8, .58, .44, 2.6), (-17.7, -3.8, .58, .44, 2.6)):
                rod(L, [(x, y_, r_), (x - .05, y_, zt)], .085 if r_ < .5 else .13, met, 14); rod(L, [(x, y_, r_ + .5), (x - .04, y_, zt)], .12 if r_ < .5 else .17, white if full else met, 14); rod(L, [(x, y_ - w_ - .1, r_), (x, y_ + w_ + .1, r_)], .05, met, 10); rod(L, [(x + .1, y_, r_ + .25), (x + .32, y_, r_ + .55), (x + .1, y_, r_ + .9)], .03, met, 6); rod(L, [(x - .1, y_, r_ + 1.), (x - 1.1, y_, zt + .1)], .045, met, 8)
                for e in (-1, 1): c = (x, y_ + e * w_, r_); put_at(lathe(L, [(r_ * .52, -.13), (r_ * .9, -.14), (r_, -.08), (r_, .08), (r_ * .9, .14), (r_ * .52, .13)], (0, 0, 0), rubb, 36), c, (pi / 2, 0, 0)); put_at(lathe(L, [(0, .06), (r_ * .2, .07), (r_ * .25, .02), (r_ * .44, .03), (r_ * .54, .12)], (0, 0, 0), white if full else met, 24), c, (pi / 2, 0, 0) if e < 0 else (-pi / 2, 0, 0)); put_at(lathe(L, [(0, .05), (r_ * .54, .05)], (0, 0, 0), drk, 20), c, (-pi / 2 if e < 0 else pi / 2, 0, 0))
            for e in (-1, 1): bx(L, (1.5, .05, .62), (-4.9, e * .42, 1.78), sk, (e * .18, 0, 0), .01)
            if full: [put_at(lathe(L, [(0, .0), (.075, .0), (.085, .05), (.06, .09)], (0, 0, 0), chrome, 16), (-4.88, e, 1.55), (0, pi / 2, 0)) for e in (-.13, .13)]
        flush(); upd(); T = Matrix.Translation((nx, ny, z0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Scale(k, 4)
        for o in LAY[layer][n0:]: o.matrix_world = T @ o.matrix_world
        return lambda x, y_, z_: tuple(T @ V((x, y_, z_)))

    # ---- far: pale sky, two lines of hills, the terminal, the tower, one parked jet
    hz = lambda n, c, k, r=.8, mt=0.: dusty(pm(n, c, r, mt, vary=.3), k)
    def hills(y_, h, x_, seed, m): nn = lambda a, b=0.: noise.noise(V((a, b + seed * 3.1, seed))); H = lambda X: h * max(.12, .52 + .55 * nn(X * .011) + .22 * nn(X * .031, 4) + .07 * nn(X * .11, 7) + .03 * nn(X * .4, 2)); add('far', setm(sheet('hl', 420, 18, lambda u, v: ((u - .5) * 2 * x_, y_ + 60 * v + 8 * nn((u - .5) * 2 * x_ * .05, v * 2), -1 + (H((u - .5) * 2 * x_) + 1 + 1.2 * nn((u - .5) * 2 * x_ * .2, v * 6)) * math.sin(v * pi / 2))), m))
    hzb = lambda m, k, z1, low: dusty(m, k, z1, low, .58, '#a3b2c0'); hills(235, 27, 290, 4.4, hzb(pm('hl1', '#4d6070', .95, vary=.5), .80, 30, .14)); hills(155, 11, 210, 2.3, hzb(pm('hl2', '#3f5148', .95, vary=.7), .62, 11, .28))
    fw, fd, fg, fr_ = hz('farw', '#99a0a4', .36, .6), hz('fard', '#4c565e', .36, .6), dusty(pm('farg', '#33434f', .12, .5), .30), hz('farr', '#77503f', .36)
    X0, X1, Y = -42, 26, 62.; n = int((X1 - X0) / 3.2)                       # terminal: a long glass front under a wing-shaped roof, lit halls behind it
    bx('base', (X1 - X0, 14, 3.6), ((X0 + X1) / 2, Y + 8, 1.8), fw); bx('base', (X1 - X0, .3, 4.6), ((X0 + X1) / 2, Y + 1.0, 6.2), fg); qb('base', (X1 - X0, 2.2, .5), ((X0 + X1) / 2, Y + .2, 3.8), fd)
    for i in range(n + 1): x = X0 + i * (X1 - X0) / n; qb('base', (.16, .5, 4.8), (x, Y + .7, 6.2), fw); rod('base', [(x, Y + .6, 4), (x, Y - 1.8, 8.6)], .09, fw, 6); qb('base', (.5, .5, 3.6), (x, Y + .6, 1.8), fd)
    for z in (5.3, 6.9): qb('base', (X1 - X0, .24, .09), ((X0 + X1) / 2, Y + .75, z), fw)
    for i in range(n): x = X0 + (i + .5) * (X1 - X0) / n; (qb('base', (1.6, .3, .10), (x, Y + .8, 8.1), pm('farl', '#ffe9c4', .5, 0, 1.1)) if i % 3 else None); qb('base', (2.2, .2, rr.choice((2.2, 2.6, 1.6))), (x, Y + .9, 1.3), rr.choice((fd, fd, fr_, fw)))
    o = sheet('rf', 60, 14, lambda u, v: (X0 - 2 + u * (X1 - X0 + 4), Y - 3.4 + v * 20, 8.7 + .9 * math.sin(v * 2.6) + .5 * math.sin(u * 9.4))); solidify(o, .5); add('base', setm(o, fw))
    for x, d in ((-15.5, -.3), (10.8, .25)):                                 # jet bridges
        bx('base', (3., 3., 4.2), (x, Y - 1.5, 4.9), fw); bx('base', (2.1, 9., 2.5), (x + d * 8, Y - 7, 4.7), fw, (0, 0, d)); [bx('base', (2.14, .5, 1.1), (x + d * (2 + 1.15 * q) * 1.0 + d * 3.4, Y - 3.4 - 1.15 * q, 4.9), fg, (0, 0, d)) for q in range(6)]; bx('base', (2.7, 2.2, 3.), (x + d * 14, Y - 12.2, 4.7), fd, (0, 0, d)); [rod('base', [(x + d * 11 + e, Y - 10, 0), (x + d * 11 + e, Y - 10, 3.6)], .16, fd, 8) for e in (-.8, .8)]
    tx_, ty = 5.2, 76.; lathe('base', [(1.9, 0), (1.5, 1.5), (1.3, 13.5), (1.7, 15), (2.9, 16.4)], (tx_, ty, 0), fw, 32); lathe('base', [(2.7, 16.4), (3.3, 19.2)], (tx_, ty, 0), fg, 12); lathe('base', [(3.15, 16.2), (3.15, 16.6), (2.7, 16.6)], (tx_, ty, 0), fd, 32); lathe('base', [(3.7, 19.2), (3.8, 19.5), (2.9, 20.0), (0, 20.2)], (tx_, ty, 0), fw, 32); [rod('base', [(tx_ + math.cos(a) * 2.75, ty + math.sin(a) * 2.75, 16.4), (tx_ + math.cos(a) * 3.35, ty + math.sin(a) * 3.35, 19.2)], .07, fd, 5) for a in np.linspace(0, 2 * pi, 13)[:-1]]; [rod('base', [(tx_ + a, ty, 20), (tx_ + a, ty, h)], .06, fd, 5) for a, h in ((0, 25), (1.2, 22.5), (-1.4, 22))]; [qb('base', (.5, .1, .8), (tx_, ty - 1.45 + z * .01, z), fd) for z in (4, 7, 10)]
    add('base', setm(sphere('bcn', .22, (tx_, ty, 25.1), 10, 6), pm('bcn', '#ff4a34', .5, 0, 9))); live('base', tx_, ty, 25.1, 2., 2., 'blink', .7)
    fk = (hz('fmet', '#8a9298', .30, .4, .4), hz('fdrk', '#2c343a', .30), dusty(pm('fgls', '#1a242c', .15, .3), .30), hz('flip', '#a8aeb2', .30, .3, .5), hz('fe', '#33587e', .30)); plane('base', 31., 44., -15, skin('sk2', '#a9adae', '#33587e', '#7f888e', dust=(.30,)), fk[4], full=False, mats=fk)
    plane('air', 0, 100, 180, skin('sk3', '#a9adae', '#2c527e', '#7f888e', dust=(.42, 8, 0.)), fk[0], k=.62, z0=27, full=False, mats=fk)      # one climbs out, far away
    # haze: the sky is pale near the ground
    m = bpy.data.materials.new('hzw'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); oo = t.nodes.new('ShaderNodeOutputMaterial'); mx = t.nodes.new('ShaderNodeMixShader'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); em = t.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*hexc('#d6cdbf'), 1); em.inputs[1].default_value = .92; p, x = pos(t); t.links.new(mr(t, x[2], -5, 120, .96, .0), mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], oo.inputs[0]); add('far', setm(from_data('hw', [(-420, 320, -20), (420, 320, -20), (420, 320, 330), (-420, 320, 330)], [(0, 1, 2, 3)], False), m))
    rod('sock', [(1.2, 25, 0), (1.2, 25, 6.8)], .08, white, 8); add('sock', setm(torus('so', .29, .02, (1.38, 25, 6.55), 20, 6, (0, pi / 2, 0)), steel))
    for i in range(5): u = [V((1.4 + .38 * (i + q), 25 - .05 * (i + q), 6.55 - .02 * (i + q) ** 2)) for q in (0, .5, 1)]; add('sock', setm(tube('ws', u, [.29 - .035 * (i + q) for q in (0, .5, 1)]), pm('wsw', '#a9a8a2', .9) if i % 2 else pm('wso', '#a8532c', .9)))

    # ---- our jet on its stand, tug at the nose wheel
    ink = pm('ink', '#24456c', .4); jet = plane('jet', -2.9, 15.6, -42, skin('sk1', '#adb1b3', '#2c527e', '#7c858c'), blue, ink=ink)
    def wheel(L, c, r, w, hub=white, tread=True):                            # tyre with blocks, rim, nuts; its axle along y
        put_at(lathe(L, [(r * .55, -w * .42), (r * .9, -w * .5), (r, -w * .36), (r, w * .36), (r * .9, w * .5), (r * .55, w * .42)], (0, 0, 0), rubb, 32), c, (pi / 2, 0, 0))
        for s in (-1, 1): put_at(lathe(L, [(0, w * .32), (r * .2, w * .34), (r * .26, w * .18), (r * .46, w * .2), (r * .56, w * .44)], (0, 0, 0), hub, 20), c, (pi / 2, 0, 0) if s < 0 else (-pi / 2, 0, 0)); [qb(L, (.022, .02, .022), (c[0] + math.cos(a) * r * .34, c[1] + s * (w * .24), c[2] + math.sin(a) * r * .34), steel) for a in np.linspace(0, 6.28, 7)[:-1]]
        if tread: [qb(L, (.035, w * .8, .02), (c[0] + math.cos(a) * r * 1.004, c[1], c[2] + math.sin(a) * r * 1.004), rubb, math.atan2(-math.cos(a), -math.sin(a))) for a in np.linspace(0, 2 * pi, 25)[:-1]]
    def local(layer, fn, loc, deg):                                          # builds fn(G) round the origin, then stands it at loc
        flush(); n0 = len(LAY.get(layer, [])); fn(layer); flush(); upd(); T = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(deg), 4, 'Z')
        for o in LAY[layer][n0:]: o.matrix_world = T @ o.matrix_world
    def side(L, pts, w, m, b=.04, y=0.): n = len(pts); o = from_data('sd', [(a, y + s * w / 2, z) for s in (-1, 1) for a, z in pts], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], False); bevel(o, b, 2); return add(L, setm(face_out(o), m))
    def beacon(L, x, y, z): lathe(L, [(.07, 0), (.07, .04), (0, .04)], (x, y, z), dark, 14); add(L, setm(sphere('bc', .06, (x, y, z + .09), 12, 8, (1, 1, 1.2)), pm('amb', '#ff9a2a', .4, 0, 5)))
    def tug(L):                                                              # push-back tug: a low steel slab with a glazed cab at one corner
        slt = grime(pm('slt', '#39434b', .45, .2, vary=.3), .5, .6, .6); side(L, [(-2.3, .32), (-2.3, 1.0), (-.9, 1.12), (1.5, 1.12), (2.12, .98), (2.2, .32)], 2.35, slt); bx(L, (4.2, 2.0, .16), (-.05, 0, .26), dark); side(L, [(.1, 1.1), (.32, 1.86), (1.42, 1.86), (1.75, 1.1)], 1.9, slt, .03); [bx(L, (.9, .03, .52), (.9, s * .955, 1.50), glass, bev=.01) for s in (-1, 1)]; o = from_data('ws', [(1.735, -.84, 1.20), (1.735, .84, 1.20), (1.475, .84, 1.80), (1.475, -.84, 1.80)], [(0, 1, 2, 3)], False); add(L, setm(o, glass))
        for x in (-1.45, 1.45): [wheel(L, (x, s * 1.07, .44), .44, .30) for s in (-1, 1)]; [side(L, [(x - .62, .40), (x - .5, .84), (x - .25, 1.0), (x + .25, 1.0), (x + .5, .84), (x + .62, .40)], .05, black, .005, s * 1.16) for s in (-1, 1)]
        [qb(L, (.20, .03, .13), (-2.1 + i * .4, s * 1.18, .93), ochre) for i in range(2) for s in (-1, 1)]; [qb(L, (.03, .22, .13), (2.19, -1. + i * .44, .50), ochre) for i in range(5)]; bx(L, (.12, 2.2, .24), (2.2, 0, .26), rubb, bev=.03); [rod(L, [(1.52, s * .98, 1.5), (1.62, s * 1.16, 1.55)], .012, dark, 5) or bx(L, (.03, .13, .2), (1.62, s * 1.18, 1.5), dark, bev=.01) for s in (-1, 1)]; [rod(L, [(-2.2, s * 1.05, 1.0), (-2.2, s * 1.05, 1.45), (-1.5, s * 1.05, 1.45), (-1.5, s * 1.05, 1.1)], .02, ochre, 6) for s in (-1, 1)]; [qb(L, (.03, .16, .1), (2.17, s * .9, .74), pm('hl', '#e8ecf0', .3, 0, 1.2)) for s in (-1, 1)]; bx(L, (1.2, 1.6, .1), (-1.5, 0, 1.13), dark); beacon(L, .9, 0, 1.87); text(L, '9', (-.3, -1.19, .78), .34, blue, depth=.004, font='Oswald.ttf')
    with_ = jet(1.3, 0, 0); local('tug', tug, with_, -42); a, b_ = jet(-4.9, 0, .42), jet(-1.0, 0, .55); rod('jet', [a, b_], .05, ochre, 10); rod('jet', [jet(-4.9, -.3, .4), jet(-4.9, .3, .4)], .04, ochre, 8); [put_at(bx('jet', (.5, .16, .16), (0, 0, 0), ochre, bev=.02), jet(-17.7 + dx, y_, .08), (0, 0, math.radians(-42))) for dx in (-.75, .75) for y_ in (-4.25, -3.4)]
    gp = jet(-5.2, -4.6, 0)                                                  # ground power unit, its cable up to the nose
    def gpu(L): bx(L, (2.4, 1.25, 1.05), (0, 0, .95), blue, bev=.05); bx(L, (2.5, 1.3, .1), (0, 0, .42), dark); [qb(L, (.5, .02, .03), (-.6, -.64, .7 + i * .07), dark) for i in range(8)]; bx(L, (.5, .03, .34), (.65, -.63, 1.15), dark); [wheel(L, (x, s * .55, .24), .24, .16, tread=False) for x in (-.8, .8) for s in (-1, 1)]; rod(L, [(1.2, 0, .45), (1.9, 0, .2)], .03, steel, 6); lathe(L, [(.05, 1.45), (.05, 1.75), (.07, 1.77)], (-.9, .3, 0), steel, 10)
    local('jet', gpu, gp, 20); q = jet(-4.3, -.55, 2.15); rod('jet', [tuple(V(gp) * (1 - u) + V(q) * u - V((0, 0, .9 * math.sin(pi * min(1, u * 1.25)) * (u < .8))) + V((0, 0, .9 * (1 - u)))) for u in np.linspace(0, 1, 13)], .035, rubb, 7)
    lamp(jet(-9, -9, 5), 90, '#dfe8f4', 3)

    # ---- HANGAR 365: arched steel hall, doors half open, a small jet on jacks inside
    def clad_(name, col, per=.25, hue='#3c444a'):                             # ribbed sheet metal: ribs, sheets of 1 m, screws, streaks
        m, t, b = nt(name); p, x = pos(t, True); b.inputs['Base Color'].default_value = (*hexc(col), 1); b.inputs['Roughness'].default_value = .5; b.inputs['Metallic'].default_value = .3; u = M(t, 'FRACT', M(t, 'DIVIDE', x[0], per)); rib = M(t, 'MULTIPLY', mr(t, u, .0, .14), mr(t, u, .36, .5, 1, 0)); w = t.nodes.new('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '1D'; t.links.new(M(t, 'FLOOR', M(t, 'DIVIDE', x[0], per * 4)), w.inputs['W']); over(m, mr(t, w.outputs['Value'], 0, 1, 0, .28), hue); edge = mr(t, M(t, 'ABSOLUTE', M(t, 'SUBTRACT', u, .25)), .13, .24, 0, 1); over(m, M(t, 'MULTIPLY', M(t, 'SUBTRACT', 1., rib), .32), '#1e2428'); lap = mr(t, M(t, 'ABSOLUTE', M(t, 'SUBTRACT', M(t, 'FRACT', M(t, 'DIVIDE', x[2], 2.7)), .5)), .004, .010, .8, 0); over(m, lap, '#14181b'); over(m, M(t, 'MULTIPLY', mr(t, nz(t, p, 1.5, (1, 1, .10), 8), .52, .78), .6), '#3a2e24', .8, 0.); over(m, mr(t, M(t, 'ADD', x[2], M(t, 'MULTIPLY', nz(t, p, 2.), .8)), .5, 1.5, .55, 0), '#2a2622', .85, 0.); return bump(m, rib, .03, .8)
    cl, cl2 = clad_('cla', '#5d6d79'), clad_('clb', '#7b858b', .30); lay = 'hangar'; A, B, y, oh = 3.6, 25.6, 18., 6.3; mid = (A + B) / 2; hw = (B - A) / 2; top = lambda x: 5.3 + 4.9 * (1 - ((x - mid) / hw) ** 2) ** .8; oa, ob = 6.5, 22.7
    with turned(lay, 14, 18, -17):
        xs = np.linspace(A, B, 89); vs, fs = [], []
        for x in xs: vs += [(x, y, oh if oa < x < ob else 0), (x, y, top(x) if A < x < B else 5.3)]
        for i in range(len(xs) - 1):
            a, b_ = xs[i], xs[i + 1]; lo = oh if oa <= (a + b_) / 2 <= ob else 0; j = len(vs); vs += [(a, y, lo), (b_, y, lo), (b_, y, top(min(b_, B - 1e-4))), (a, y, top(max(a, A + 1e-4)))]; fs.append((j, j + 1, j + 2, j + 3))
        add(lay, setm(from_data('fac', vs, fs, False), cl)); o = sheet('roof', 60, 2, lambda u, v: (A - .35 + u * (B - A + .7), y - .7 + v * 27, top(min(max(A + u * (B - A), A + 1e-3), B - 1e-3)) + .12)); solidify(o, .16, 1); add(lay, setm(o, galv))
        rod(lay, [(x, y - .55, top(min(max(x, A + 1e-3), B - 1e-3)) + .1) for x in np.linspace(A - .3, B + .3, 60)], .17, blue, 8); [qb(lay, (.24, 27, 5.4), (x, y + 13.5, 2.7), cl2) for x in (A, B)]
        [bx(lay, d, c, m_, bev=.02) for d, c, m_ in (((ob - oa + 1.2, .5, .55), (mid, y - .12, oh + .18), steel), ((ob - oa + .9, .9, .16), (mid, y - .42, oh - .16), dark), ((.45, .5, oh), (oa - .22, y - .1, oh / 2), steel), ((.45, .5, oh), (ob + .22, y - .1, oh / 2), steel))]
        bx(lay, (oa - A - .3, .34, .8), ((oa + A) / 2, y - .1, .4), conc, bev=.03); bx(lay, (B - ob - .3, .34, .8), ((ob + B) / 2, y - .1, .4), conc, bev=.03); line_ = [(x, .0) for x in (oa, ob)]
        for k_, (x, dy) in enumerate(((7.75, .22), (8.5, .44), (20.3, .22), (21.4, .44))):                                                                  # sliding doors, each on its own rail
            bx(lay, (2.5, .10, oh - .2), (x, y + dy, oh / 2), cl2, bev=.01); [qb(lay, (2.5, .14, .10), (x, y + dy, z), steel) for z in (.16, 2.2, 4.2, oh - .25)]; [qb(lay, (.10, .14, oh - .2), (x + s * 1.2, y + dy, oh / 2), steel) for s in (-1, 1)]; [bx(lay, (.85, .12, .55), (x + s * .52, y + dy - .01, 3.3), glass, bev=.01) for s in (-1, 1)]; [qb(lay, (.24, .13, .26), (x - 1.08 + i * .24 * 2, y + dy - .01, .36), ochre) for i in range(5)]
        sg = pm('sgn', '#c2c6c5', .6); t_ = text(lay, 'HANGAR 365', (10.9, y - .16, 7.75), 1.4, sg, depth=.05, font='Oswald.ttf'); [qb(lay, (6.9, .05, .05), (10.9, y - .05, z), dark) for z in (7.4, 8.1)]
        for x in (oa + 1.2, mid, ob - 1.2): rod(lay, [(x, y - .1, 7.0), (x, y - .75, 7.15)], .03, dark, 6); bx(lay, (.5, .22, .12), (x, y - .85, 7.1), dark, (.5, 0, 0), .02); bx(lay, (.42, .16, .02), (x, y - .88, 7.03), lit, (.5, 0, 0)); 
        bx(lay, (1.05, .08, 2.2), (A + 1.45, y - .05, 1.25), oxide, bev=.01); bx(lay, (1.3, .7, .06), (A + 1.45, y - .4, 2.6), steel, (.12, 0, 0)); bx(lay, (.34, .03, .4), (A + 1.45, y - .1, 1.9), glass); bx(lay, (.55, .26, .8), (A + 2.45, y - .14, 1.7), white, bev=.02); rod(lay, [(A + 2.45, y - .1, 2.1), (A + 2.45, y - .1, 5.6)], .03, galv, 6); text(lay, '3', (B - 1.45, y - .05, 3.5), 1.7, sg, depth=.01, font='Oswald.ttf')
        # inside: floor, back wall with a band of windows, arched trusses, lamps, racks
        bw = clad_('clc', '#454d52', .4); add(lay, setm(from_data('bw', [(A, y + 24, 0), (B, y + 24, 0), (B, y + 24, 11), (A, y + 24, 11)], [(0, 1, 2, 3)], False), bw)); [qb(lay, (1.5, .1, 1.5), (A + 1.6 + i * 1.9, y + 23.9, 5.6), pm('day', '#b4c6d2', .5, 0, .30)) for i in range(11)]; bx(lay, (6., .2, 3.9), (mid - 2, y + 23.8, 1.95), cl2)
        for q in (3.5, 8.5, 13.5, 18.5):
            T_ = lambda x, d: (x, y + q, top(min(max(x, A + .05), B - .05)) - d); X_ = np.linspace(A + .4, B - .4, 23); rod(lay, [T_(x, .3) for x in X_], .09, steel, 6); rod(lay, [T_(x, 1.15) for x in X_], .07, steel, 6); [rod(lay, [T_(X_[i], .3 if i % 2 else 1.15), T_(X_[i + 1], 1.15 if i % 2 else .3)], .04, steel, 5) for i in range(22)]; [bx(lay, (.3, .4, 5.6), (x, y + q, 2.8), steel) for x in (A + .4, B - .4)]
            for x in (mid - 5.5, mid, mid + 5.5): z = top(x) - 1.9; rod(lay, [(x, y + q, z + .9), (x, y + q, z + .25)], .015, dark, 4); lathe(lay, [(.08, .3), (.34, .0), (.33, -.02), (.06, .26)], (x, y + q, z), dark, 18); lathe(lay, [(0, .05), (.27, .03)], (x, y + q, z), pm('hb', '#f4f6ff', .4, 0, 6), 18); lamp((x, y + q, z - .3), 150 if x > mid - 1 else 70, '#eef2ff', .4)
        for i in range(-4, 5): x = mid + i * 2.3; rod(lay, [(x, y + .5, top(x) - .25), (x, y + 24, top(x) - .25)], .05, steel, 5)
        pal = (ochre, blue, white, dark, oxide, galv)
        for z in (.5, 1.3, 2.1): qb(lay, (6., .7, .06), (mid + 5.5, y + 23.2, z), steel); [qb(lay, (rr.uniform(.25, .6), .5, rr.uniform(.2, .55)), (mid + 2.9 + k_ * .62, y + 23.1, z + .28), rr.choice(pal)) for k_ in range(9)]
        bx(lay, (2.2, .8, .95), (mid + 6.6, y + 7.5, .5), oxide, bev=.03); bx(lay, (1.5, .8, .5), (mid + 6.4, y + 7.5, 1.25), steel, bev=.03); rod(lay, [(mid + 5.2, y + 9, 0), (mid + 5.2, y + 9, 3.4)], .05, ochre, 8); rod(lay, [(mid + 5.2, y + 9, 3.4), (mid + 3.9, y + 9, 3.7)], .05, ochre, 8)
        figure(lay, mid - 3.9, y + 6.3, 1.89, rz=.9, seed=12); figure(lay, mid + 3.6, y + 5.4, 0, rz=-.6, seed=31)
        # steps with a platform beside the jet
        for a in (-.5, .5): [rod(lay, [(mid - 3.9 + a, y + 6.2 + b_, 0), (mid - 3.9 + a, y + 6.2 + b_, 2.9)], .035, ochre, 6) for b_ in (-.5, .5)]
        qb(lay, (1.2, 1.2, .08), (mid - 3.9, y + 6.2, 1.85), dark); [rod(lay, [(mid - 4.4, y + 5.7, z), (mid - 3.4, y + 5.7, z)], .03, ochre, 6) for z in (2.4, 2.9)]; [qb(lay, (.9, .22, .04), (mid - 3.9, y + 5.6 - .24 * i, 1.7 - .22 * i), dark) for i in range(8)]
    C17 = Matrix.Translation((14, 18, 0)) @ Matrix.Rotation(math.radians(-17), 4, 'Z') @ Matrix.Translation((-14, -18, 0)); hp = C17 @ V((mid + 1.6, y + 4.6, .35)); sj = plane(lay, hp.x, hp.y, -60, skin('sk4', '#a4a9ab', '#7c3a30', '#7c858c'), oxide, k=.46, z0=.35, full=False, mats=(galv, dark, glass, chrome, white)); [rod(lay, [sj(x, y_, .0), sj(x, y_, 2.3)], .07, ochre, 8) for x, y_ in ((-7, 0), (-17, 3), (-17, -3))]

    # ---- the yard: baggage train, mobile stairs, cable rail, a light mast
    def tractor(L):
        side(L, [(-1.35, .30), (-1.35, .78), (-.1, .80), (.15, .98), (1.25, .92), (1.42, .72), (1.42, .30)], 1.32, ochre); bx(L, (2.5, 1.0, .14), (0, 0, .28), dark); [wheel(L, (x, s * .60, r), r, w) for x, r, w in ((-.85, .36, .24), (.92, .32, .20)) for s in (-1, 1)]
        bx(L, (.52, 1.0, .14), (-.72, 0, .86), dark, bev=.04); bx(L, (.14, 1.0, .5), (-1.0, 0, 1.12), dark, (0, -.15, 0), .04); rod(L, [(.02, .25, .95), (-.22, .25, 1.25)], .018, dark, 6); add(L, setm(torus('sw', .17, .015, (-.24, .25, 1.27), 20, 6, (0, -.9, 0)), dark)); [rod(L, [(x, s * .58, .8), (x + (.06 if x < 0 else -.16), s * .56, 1.86)], .025, dark, 6) for x in (-1.2, .2) for s in (-1, 1)]; bx(L, (1.55, 1.24, .06), (-.56, 0, 1.88), ochre, bev=.02); beacon(L, -.56, 0, 1.91)
        [put_at(lathe(L, [(0, .0), (.07, .0), (.085, -.05)], (0, 0, 0), pm('hl', '#e8ecf0', .3, 0, 1.2), 14), (1.43, s * .46, .66), (0, pi / 2, 0)) for s in (-1, 1)]; [qb(L, (.03, .2, .08), (1.43, 0, .5 + i * .1), dark) for i in range(2)]; text(L, 'CN 12', (.05, -.668, .60), .19, dark, depth=.004, font='Oswald.ttf'); bx(L, (2.5, .05, .1), (0, -.655, .33), dark, bev=.01); bx(L, (.5, .24, .05), (.02, -.72, .36), steel, bev=.01); bx(L, (.12, 1.36, .16), (1.46, 0, .36), rubb, bev=.03); bx(L, (.25, .9, .28), (.05, 0, .96), dark, (0, .25, 0), .03); [qb(L, (.012, .02, .36), (x, -.663, .58), dark) for x in (-.30, .42, .62)]; [qb(L, (.22, .012, .018), (.52, -.665, .60 + i * .05), dark) for i in range(4)]; [bx(L, (.03, .12, .18), (.22, s * .70, 1.42), dark, bev=.01) for s in (-1, 1)]; bx(L, (.04, .1, .07), (-1.36, -.5, .66), oxide, bev=.01)
    def cart(L, seed=1, cover=True):
        r = random.Random(seed); bx(L, (2.7, 1.4, .1), (0, 0, .52), steel, bev=.01); [wheel(L, (x, s * .52, .21), .21, .13, tread=False) for x in (-.95, .95) for s in (-1, 1)]; rod(L, [(1.35, 0, .45), (2.1, 0, .40)], .03, steel, 6); [rod(L, [(x, s * .66, .55), (x, s * .66, 1.72)], .025, galv, 6) for x in (-1.3, 0, 1.3) for s in (-1, 1)]; (bx(L, (2.8, 1.46, .05), (0, 0, 1.75), cov, bev=.01) if cover else None); [rod(L, [(-1.3, .66, z), (1.3, .66, z)], .015, galv, 5) for z in (.9, 1.3)]
        cs = [pm('cs%d' % i, c, .5, vary=.3) for i, c in enumerate(('#23272e', '#4a2624', '#273c4c', '#4f4e49', '#323c2e', '#5c4428', '#1b1d20'))]; z = [.57, .57, .57, .57]
        for i in range(9):                                                   # cases: shells with ribs, zip, handle and wheels; soft bags with straps
            j = i % 4; w_, h_ = r.uniform(.46, .60), r.uniform(.24, .46)
            if z[j] + h_ > 1.66: continue
            x, y_, d_, m_ = -.98 + j * .65 + r.uniform(-.03, .03), -.16 + r.uniform(-.09, .05), r.uniform(.55, .9), r.choice(cs); c_ = z[j] + h_ / 2; f_ = y_ - d_ / 2 - .004; soft = r.random() < .3; bx(L, (w_, d_, h_), (x, y_, c_), m_, (0, 0, 0), .07 if soft else .035); z[j] += h_ + .005; [qb(L, (w_ * .96, .012, .012), (x, f_, c_ + (e - .5) * h_ * .62), dark) for e in ((.5,) if soft else (0, .25, .5, .75, 1))]; rod(L, [(x - .09, f_, c_ + h_ * .1), (x - .08, f_ - .035, c_ + h_ * .1), (x + .08, f_ - .035, c_ + h_ * .1), (x + .09, f_, c_ + h_ * .1)], .012, dark, 6); [qb(L, (.05, .03, .05), (x + e * (w_ / 2 - .05), f_ - .005, z[j] - h_ + .03), rubb) for e in (-1, 1)]; (qb(L, (.05, .006, .09), (x + .12, f_ - .012, c_ - .03), white) if r.random() < .6 else None); ([qb(L, (.04, .014, h_ * .96), (x + e * w_ * .27, f_ - .002, c_), dark) for e in (-1, 1)] if soft else None)
        if cover: grid(L, lambda u, v: (-1.33 + .85 * u, -.70 + .03 * math.sin(u * 19 + 1), 1.74 - v * 1.05 + .0), 24, 8, cov)
    cov = grime(pm('cov', '#3d4f60', .8, vary=.3), .4)
    Pt = [(-6.1, 9.3, 9), (-9.35, 8.95, 4), (-12.75, 8.75, 3)]; local('yard', tractor, (*Pt[0][:2], 0), Pt[0][2]); local('yard', lambda L: cart(L, 1), (*Pt[1][:2], 0), Pt[1][2]); local('yard', lambda L: cart(L, 5, False), (*Pt[2][:2], 0), Pt[2][2])
    def stairs(L):                                                           # passenger steps on wheels
        for s in (-.62, .62): bar(L, (-2.4, s, .55), (1.1, s, 2.75), .14, white); rod(L, [(-2.4, s, .55), (-2.4, s, 1.5), (1.1, s, 3.75), (2.1, s, 3.75), (2.1, s, 2.75)], .03, galv, 7); rod(L, [(-2.4, s, 1.05), (1.1, s, 3.25), (2.1, s, 3.25)], .02, galv, 6); [rod(L, [(x, s, 2.65), (x, s, .5)], .05, white, 8) for x in (1.2, 2.0)]; rod(L, [(1.2, s, .6), (2.0, s, 2.6)], .03, white, 6)
        [qb(L, (.27, 1.2, .05), (-2.3 + i * .27, 0, .66 + i * .17), dark) for i in range(13)]; qb(L, (1.1, 1.3, .08), (1.6, 0, 2.74), dark); bx(L, (4.6, 1.2, .2), (-.1, 0, .45), white, bev=.02); [wheel(L, (x, s * .62, .3), .3, .2) for x in (-1.6, 1.7) for s in (-1, 1)]; bx(L, (.9, 1.1, .6), (-2.2, 0, .7), blue, bev=.05)
    local('yard', stairs, (11.9, 11.4, 0), 158)
    px = [4.0 + i * 1.62 for i in range(5)]; py = lambda x: 7.9 + (x - 4) * .05      # rail with steel cables, 1.1 m
    for i, x in enumerate(px): qb('yard', (.07, .07, 1.16), (x, py(x), .58), galv); qb('yard', (.2, .2, .03), (x, py(x), .015), steel)
    for a, b_ in zip(px, px[1:]): rod('yard', [(a, py(a), 1.15), (b_, py(b_), 1.15)], .034, galv, 8); [rod('yard', [(a, py(a), z), (b_, py(b_), z)], .010, steel, 5) for z in (.14, .34, .54, .74, .94)]
    def mast_(L, x, y_, hh):
        for a, b_ in ((-.7, -.4), (.7, -.4), (-.7, .4), (.7, .4)): rod(L, [(x, y_, .5), (x + a, y_ + b_, .05)], .03, steel, 6)
        rod(L, [(x, y_, .2), (x, y_, hh)], .055, galv, 12); bx(L, (.36, .3, .55), (x, y_ - .05, .8), ochre, bev=.03); rod(L, [(x - .7, y_, hh), (x + .7, y_, hh)], .03, steel, 6); [bx(L, (.44, .16, .32), (x + q_, y_ - .07, hh + .2), dark, (.35, 0, 0), .02) for q_ in (-.5, 0, .5)]; [bx(L, (.37, .015, .25), (x + q_, y_ - .155, hh + .17), pm('flo', '#9aa4aa', .2, .4), (.35, 0, 0)) for q_ in (-.5, 0, .5)]
    mast_('yard', -14.6, 10.2, 5.2)

    # ---- near: small true things at the edge of the fight, dark freight at both ends
    for x, y_, tl in ((-5.3, 5.3, 0), (4.6, 5.0, 0), (7.9, 5.7, 1)):
        if tl: o = lathe('near', [(.03, .7), (.05, .68), (.15, .06), (.15, .0)], (0, 0, 0), oxide, 20); put_at(o, (x, y_, .14), (1.42, 0, .8)); continue
        bx('near', (.36, .36, .035), (x, y_, .018), rubb, bev=.01); lathe('near', [(.145, .035), (.125, .04), (.032, .70), (.018, .71), (0, .71)], (x, y_, 0), pm('cn', '#a84a22', .65, vary=.3), 24); [lathe('near', [(r0 + .003, z), (r1 + .003, z + h_)], (x, y_, 0), pm('cnw', '#a9aaa6', .5), 24) for z, h_, r0, r1 in ((.26, .13, .094, .075), (.48, .09, .062, .049))]
    for i, x in enumerate((-12.3, -8.1, -3.9, .3, 4.5 + 1.1, 9.0, 12.9)): lathe('near', [(.105, 0), (.10, .035), (.065, .05), (.062, .07)], (x, 4.75, 0), steel, 20); add('near', setm(sphere('rl', .040, (x, 4.75, .078), 14, 8, (1, 1, .9)), pm('rl', '#5fa4e8', .2, 0, 3.2)))
    def reel(L): [add(L, setm(torus('rw', .42, .03, (0, s * .28, .55), 32, 8, (pi / 2, 0, 0)), steel)) for s in (-1, 1)]; [rod(L, [(math.cos(a) * .42, s * .28, .55 + math.sin(a) * .42), (-math.cos(a) * .42, s * .28, .55 - math.sin(a) * .42)], .016, steel, 5) for s in (-1, 1) for a in (.3, 1.35, 2.4)]; [add(L, setm(torus('ho', .30 + .035 * (i % 2), .032, (0, -.22 + i * .063, .55), 28, 8, (pi / 2, 0, 0)), rubb)) for i in range(8)]; [rod(L, [(0, s * .36, .55), (s2 * .38, s * .36, .03)], .026, steel, 6) for s in (-1, 1) for s2 in (-1, 1)]; rod(L, [(.3, -.1, .42), (.55, -.3, .05), (1.1, -.35, .035), (1.7, -.1, .035), (2.2, -.25, .035)], .030, rubb, 8)
    local('near', reel, (-7.6, 5.7, 0), 24)
    uld = clad_('uld', '#4b5358', .16); nav = grime(pm('nvy', '#1e2b3a', .5, .2), .5, .6, .6)
    def box_(L, m_): side(L, [(-.95, .18), (-1.18, .62), (-1.18, 1.62), (1.0, 1.62), (1.0, .18)], 1.5, m_, .02); [rod(L, [(a, s * .76, .18), (b_, s * .76, 1.62)], .022, galv, 5) for a, b_ in ((-.95, -1.18), (1.0, 1.0), (.1, .1)) for s in (-1, 1)]; bx(L, (2.3, 1.6, .1), (0, 0, .12), dark); [qb(L, (.7, .02, .9), (.55, -.765, .9), dark)]
    for x, y_, d, m_ in ((-11.7, 5.9, 18, nav), (11.9, 6.0, -24, uld)): local('near', lambda L: box_(L, m_), (x, y_, 0), d)
    for x in (7.0, 7.45): bx('near', (.34, .12, .12), (x, 5.2 + (x - 7) * .5, .06), ochre, (0, 0, .5), .02)

    # people: ground staff and two pilots left, travellers behind the rail right, two fitters on the steps
    C = Cast('ground', 3, 3) + Cast('smart', 2, 8) + Cast('street', 5, 5)
    [c.update(top=t_, trim='#b9bcb0') for c, t_ in zip(C[:3], ('#8e4e26', '#7c7c34', '#8e4e26'))]; C[1].update(act='fold'); C[2].update(act='hips', cheer='raise', prop='lamp'); C[0].update(cheer='wave', prop='lamp', act='stand')
    [c.update(kit='jacket', top='#1a2236', low='#181c28', hat='cap', shirt='#b9bcc0', tie='#15181f', open=.04, trim='#b08a3a', act=a) for c, a in zip(C[3:5], ('stand', 'pocket'))]; [c.update(act=a, cheer=h, top=t_) for c, a, h, t_ in zip(C[5:], ('phone', 'rail', 'stand', 'fold', 'pocket'), ('phone', 'clap', 'pump', 'fists', 'wave'), ('#5e2c2a', '#7c766a', '#31423e', '#46526a', '#6a5440'))]; [c.update(h=c['h'] * .99) for c in C]
    crowd(key, C, [(-9.2, -7.2, 7.3, -.02, 2, dict(rows=[0, 1])), (-5.2, -3.6, 7.5, -.02, 2, dict(rows=[2, 1])), (-3.4, -2.4, 10.6, -.02, 2, dict(rows=[3, 4])), (4.2, 6.1, 8.7, -.02, 3, dict(rows=[5, 6, 7])), (7.5, 10.1, 8.5, -.02, 4, dict(rows=[8, 9, 5, 6, 7])), (10.8, 13.2, 8.2, -.02, 2, dict(rows=[0, 1]))], lite=9, lum=.05, rim=.45, cap=74)

    # ends of the stage: a jet blast fence, bent steel slats one can see through
    X = WALL_X; Yw = [-3.2, -.8, .8, 2.9, 5.]; sl = grime(pm('bfs', '#8b9195', .62, .15, vary=.3), .5, .5, .4, '#2c241c'); ps = grime(pm('bfp', '#55606a', .6, .15), .4); rdw = oxide
    sec = lambda i, a, b_, s_: [o for k_ in range(6) for o in (lambda z, x, t_: _wlb((.035, b_ - a, .20), (-X - x, (a + b_) / 2, z), rdw if k_ == 5 and i % 2 == 0 else s_, (0, t_, 0)))(.22 + .25 * k_, .10 + .045 * k_ ** 1.6, -.12 - .13 * k_)]
    def _wlb(d, c, m_, rot=(0, 0, 0)): n0 = len(LAY.get('_w', [])); bx('_w', d, c, m_, rot); o = LAY['_w'][n0:]; del LAY['_w'][n0:]; return o
    for i in range(4):
        a, b_ = Yw[i] + .02, Yw[i + 1] - .02; wall_add(sec(i, a, b_, sl), 'mid' if i == 1 else 'fixed'); wall_add(_wlb((.9, b_ - a, .12), (-X - .45, (a + b_) / 2, .06), conc), 'fixed')
        for y_ in ((a + .12, b_ - .12) if i != 1 else ()):
            for k_ in range(5): wall_add(_wlb((.09, .07, .30), (-X - .17 - .045 * (k_ + .5) ** 1.6, y_, .28 + .25 * k_ + .06), ps, (0, -.12 - .13 * k_, 0)), 'fixed')
            wall_add(_wlb((.07, .07, 1.45), (-X - .55, y_, .72), ps, (0, .42, 0)), 'fixed')
    wall_add([o for y_, t_, z in ((-.5, .5, .25), (.1, -.35, .42), (.5, .9, .16), (-.15, 1.2, .1)) for o in _wlb((.035, 1.3, .20), (-X - .35 - z * .3, y_, z), sl, (.5 * t_, 1.1, t_))], 'broken'); shards('metal', ('#8b9195', '#55606a', '#8a3e2c'), 22, sparks=True)

    [air(x, y_, z, w, h, 'mist', '#c2ccd2', a) for x, y_, z, w, h, a in ((0, 13, 0, 46, .9, .05), (4, 24, 0, 70, 1.6, .12), (0, 36, 0, 90, 2.6, .20))]
    sky('kloofendal_48d_partly_cloudy_puresky', .70, .2, vis=1.5, tint=(.93, 1., 1.13)); sun(key, 7., '#ffdcb4', elev=33, size=.03); lamp((-9, -7, 7), 220, '#e4ecf8', 7, 'AREA', (-4, 9, 1)); lamp((9, -7, 7), 120, '#f0ece4', 6, 'AREA', (8, 10, 1))
    return dict(far=90, air=dict(y=100, move=dict(mode='pass', x0=84, x1=-84, every=47, dur=17, phase=9)), base=dict(y=56, sway=(.028, 5.5, -2, -1)), sock=dict(y=25, sway=(.09, 2.2, 4.8, 6.9)), jet=dict(y=17, q=64, w=2800, soft=.35), hangar=dict(y=18.5, q=58, hx=1.24, w=2800), tug=dict(y=14.4, q=64, w=2800), yard=dict(y=9, q=62), near=dict(y=5.4, q=68), ground=0)

def trench():
    """A drowned data hall in a deep-sea trench: cliffs on both sides, pale light from the gap above, a wrecked research submarine, kelp, corals, divers and a shoal."""
    import stagekit as sk
    rr = random.Random(41); nr = np.random.RandomState(5); MM = {}; U = lambda a, b: rr.uniform(a, b); ss = smoothstep; rid = lambda X, Z, s, q, o=3: 1 - abs(vnoise(X, Z, s, q, o) * 2 - 1)
    def sea(m, moss=.55, col='#3d4f34', silt='#7d8f8a', ca=.55, lo=.25, tint=None):
        """What the sea does to any surface: silt and growth on everything that faces up, ripples of light from above."""
        if m.get('sea'): return m
        m['sea'] = 1; t = m.node_tree; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); nz = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], nz.inputs[0])
        def ns(sc, det=5, off=0.): mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (off, off * .7, 0); L(g.outputs['Position'], mp.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
        def rg(v, a, b_, c, d): r = N('ShaderNodeMapRange'); [setattr(r.inputs[k], 'default_value', x) for k, x in zip(('From Min', 'From Max', 'To Min', 'To Max'), (a, b_, c, d))]; L(v, r.inputs['Value']); return r.outputs[0]
        def ma(op, a, b_): q = N('ShaderNodeMath'); q.operation = op; L(a, q.inputs[0]); (q.inputs[1].__setattr__('default_value', b_) if isinstance(b_, (int, float)) else L(b_, q.inputs[1])); return q.outputs[0]
        def mix(f, a, c, mode='MIX'): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = mode; x.clamp_result = False; L(f, x.inputs[0]) if not isinstance(f, (int, float)) else x.inputs[0].__setattr__('default_value', f); (L(a, x.inputs[6]) if not isinstance(a, tuple) else x.inputs[6].__setattr__('default_value', a)); (L(c, x.inputs[7]) if not isinstance(c, tuple) else x.inputs[7].__setattr__('default_value', c)); return x.outputs[2]
        bc = b.inputs['Base Color']; src = bc.links[0].from_socket if bc.links else tuple(bc.default_value); src = mix(1., src, (*tint, 1), 'MULTIPLY') if tint else src; up = rg(nz.outputs[2], lo, .8, 0, 1); patch = rg(ns(1.1), .36, .58, 0, 1); src = mix(ma('MULTIPLY', ma('MULTIPLY', up, patch), min(1, moss * 1.5)), src, (*hexc(col), 1)); src = mix(ma('MULTIPLY', ma('MULTIPLY', up, rg(ns(.7, 5, 9.), .42, .6, 0, 1)), moss), src, (*hexc(silt), 1)); film = rg(ns(2.3, 7, 4.), .5, .7, 0, .45); src = mix(film, src, (*hexc('#2c3a30'), 1))
        if ca: d = N('ShaderNodeMath'); d.operation = 'SUBTRACT'; L(ns(.95, 1, 2.), d.inputs[0]); L(ns(.8, 1, 31.), d.inputs[1]); a = N('ShaderNodeMath'); a.operation = 'ABSOLUTE'; L(d.outputs[0], a.inputs[0]); k = ma('MULTIPLY', rg(a.outputs[0], 0, .085, 1, 0), rg(nz.outputs[2], -.3, .5, 0, 1)); k = rg(k, 0, 1, 1 - .25 * ca, 1 + 1.9 * ca); cx = N('ShaderNodeCombineColor'); [L(k, cx.inputs[i]) for i in range(3)]; src = mix(1., src, cx.outputs[0], 'MULTIPLY')
        L(src, bc); return m
    def acc(layer, m, P, F): q = MM.setdefault((layer, m.name), (m, [], [], [0])); q[1].append(np.asarray(P, float)); q[2].extend([tuple(int(i) + q[3][0] for i in f) for f in F]); q[3][0] += len(P)
    def spill():
        for (l, _), (m, P, F, _n) in MM.items(): add(l, setm(from_data('acc', np.vstack(P), F), m))
        MM.clear()
    def grp(layer, M, fn):
        """Builds at the origin, then places the whole piece."""
        flush(); spill(); n = len(LAY.get(layer, [])); li = {o for o in bpy.data.objects if o.type == 'LIGHT'}; fn(); flush(); spill(); bpy.context.view_layer.update(); new = LAY.get(layer, [])[n:]
        for o in new + [o for o in bpy.data.objects if o.type == 'LIGHT' and o not in li]: o.matrix_world = M @ o.matrix_world
        return new
    T, Rz, Rx, Ry = (lambda *p: Matrix.Translation(p)), (lambda a: Matrix.Rotation(math.radians(a), 4, 'Z')), (lambda a: Matrix.Rotation(math.radians(a), 4, 'X')), (lambda a: Matrix.Rotation(math.radians(a), 4, 'Y'))
    def grow(layer, obs, n, size=1., up=.3, zmax=99, seed=0):
        """Barnacles, sponges and tufts on everything that faces up."""
        r = np.random.RandomState(seed + 3); C, Nn, A = [], [], []; bpy.context.view_layer.update()
        for o in obs: me = o.data; k = len(me.polygons); c, nn, a = np.empty(k * 3, 'f'), np.empty(k * 3, 'f'), np.empty(k, 'f'); me.polygons.foreach_get('center', c); me.polygons.foreach_get('normal', nn); me.polygons.foreach_get('area', a); M = np.array(o.matrix_world); C.append(c.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]); q = nn.reshape(-1, 3) @ M[:3, :3].T; Nn.append(q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-6)); A.append(a)
        C, Nn, A = np.vstack(C), np.vstack(Nn), np.concatenate(A); w = A * np.clip(Nn[:, 2] - up, 0, 1) * (C[:, 2] < zmax) * (C[:, 2] > .05); w = w * (.1 + vnoise(C[:, 0], C[:, 1] + C[:, 2], .9, seed) ** 2)
        if w.sum() <= 0: return
        for i in r.choice(len(w), n, p=w / w.sum()):
            e = math.sqrt(A[i]) * .5; c = C[i] + np.append(r.uniform(-e, e, 2) * min(1, .4 / max(e, .01)), 0); k = r.rand(); s = size * r.uniform(.5, 1.3) * (1.6 if r.rand() < .12 else 1); m = GM[r.randint(len(GM))]; nv = Nn[i] * .6 + np.array([0, 0, .4])
            if k < .45: acc(layer, m, LUMP * [s * .07, s * .07, s * .05] * r.uniform(.7, 1.3, 3) + c, LF)
            elif k < .72:                                                       # tufts
                for _ in range(5): a = r.uniform(0, 6.28); h = s * r.uniform(.10, .26); d = np.array([math.cos(a), math.sin(a), 0]); q = np.array([-d[1], d[0], 0]) * .011 * s; acc(layer, GM[0] if k < .6 else m, [c - q, c + q, c + d * h * .25 + [0, 0, h * .7] + q * .8, c + d * h * .25 + [0, 0, h * .7] - q * .8, c + d * h * .6 + [0, 0, h]], [(0, 1, 2, 3), (3, 2, 4)])
            else:                                                               # tube sponges
                for _ in range(r.randint(2, 5)): p = c + np.append(r.uniform(-.06, .06, 2) * s, 0); h = s * r.uniform(.06, .2); R_ = s * r.uniform(.016, .03); th = np.linspace(0, 2 * math.pi, 8)[:-1]; ring = lambda rad, z: np.c_[np.cos(th) * rad, np.sin(th) * rad, 0 * th] + p + nv * z; acc(layer, m, np.vstack([ring(R_ * .8, -.02), ring(R_ * 1.15, h), ring(R_ * .6, h), ring(R_ * .5, h * .5)]), [(a + 7 * j, (a + 1) % 7 + 7 * j, (a + 1) % 7 + 7 * (j + 1), a + 7 * (j + 1)) for j in range(3) for a in range(7)])
    th_ = np.linspace(0, 2 * math.pi, 9)[:-1]; LUMP = np.vstack([np.c_[np.cos(th_) * r_, np.sin(th_) * r_, 0 * th_ + z_] for r_, z_ in ((1, -.3), (1.05, .25), (.72, .75))] + [[[0, 0, 1]]]); LF = [(a + 8 * j, (a + 1) % 8 + 8 * j, (a + 1) % 8 + 8 * (j + 1), a + 8 * (j + 1)) for j in range(2) for a in range(8)] + [(16 + a, 16 + (a + 1) % 8, 24) for a in range(8)]
    GM = [pm('alga', '#4c5a34', .9), pm('crust1', '#8a6a5c', .9), pm('crust2', '#8f8460', .9), pm('crust3', '#6f7f78', .9), pm('crust4', '#7a5563', .9)]
    # ---- floor: rippled sand, the old hall floor showing through on the left
    def seabed(N=1024):
        """A seamless scan-like tile of our own: sand ripples with shell grit in the troughs. Kept with the other scans."""
        from PIL import Image; from scipy.ndimage import gaussian_filter as gf
        r = np.random.RandomState(12); pn = lambda s_: (lambda a: a / np.abs(a).max())(gf(r.randn(N, N), s_ * N, mode='wrap')); rd = lambda n, f, k: np.asarray(Image.open(f'{PH}/{n}/{f}.jpg').convert(k).resize((N, N), Image.LANCZOS)).astype(float) / 255; hp = lambda a, q_: a - gf(a, q_, mode='wrap')
        v, u = np.meshgrid(np.arange(N) / N, np.arange(N) / N, indexing='ij'); ph = 2 * math.pi * (10 * v + 1.25 * pn(.13) + .55 * pn(.05) + .16 * pn(.02)); amp = np.clip(.52 + .85 * pn(.11), .06, 1); rip = (np.sin(ph) + .28 * np.sin(2 * ph + .9)) * amp; grit = np.zeros((N, N)); tone = np.zeros((N, N)); yy, xx = np.mgrid[-14:15, -14:15]
        for _ in range(900):
            x, y = r.randint(0, N, 2)
            if rip[y, x] > -.15 and r.rand() > .25: continue
            a, b_, t_ = (1.5 + 4.2 * r.rand() ** 3) * (1.8 if r.rand() < .05 else 1), r.uniform(.5, .95), r.uniform(0, 3.14); q_ = np.clip(1.25 - np.hypot((xx * math.cos(t_) + yy * math.sin(t_)) / a, (yy * math.cos(t_) - xx * math.sin(t_)) / (a * b_)), 0, 1); ix = np.ix_((y + yy[:, 0]) % N, (x + xx[0]) % N); grit[ix] = np.maximum(grit[ix], q_ * min(1, a / 6)); tone[ix] = np.where(q_ > .25, r.choice((-.5, -.3, .35, .6)), tone[ix])
        g_ = hp(rd('coast_sand_03', 'd', 'L'), 9); d_ = LIN(rd('sand_03', 'd', 'RGB')); d_ = d_ / d_.mean((0, 1)) * np.array((.205, .190, .165)); d_ = d_ * np.clip(1 + .17 * rip + .10 * pn(.06) + 1.5 * g_ + .5 * tone, .25, 2.4)[..., None]; h_ = .40 * rip + .9 * grit * .35 + .9 * hp(rd('coast_sand_03', 'h', 'L'), 8); h_ = (h_ - h_.min()) / np.ptp(h_); os.makedirs(f'{PH}/trench_sand', exist_ok=True)
        for f_, a in (('d', SRGB(d_)), ('h', h_), ('r', .9 + 0 * h_)): Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).save(f'{PH}/trench_sand/{f_}.jpg', quality=93)
    if not os.path.exists(f'{PH}/trench_sand/d.jpg'): seabed()
    rock = sea(tx('aerial_rocks_02', 5, '#7f8f92'), .6); rock2 = sea(tx('aerial_rocks_02', 10, '#6f858c'), .5, ca=.2); rock3 = sea(tx('aerial_rocks_02', 16, '#6f858c'), .4, ca=0); conc = sea(grime(tx('concrete_wall_008', 3, '#8496a8'), .75, 1.6, .9, '#232c28'), .7); sandm = sea(tx('trench_sand', 2.4, '#aec0ce', bump=1.2), 0.); steel = sea(tx('rusty_metal_04', 2.2, '#7f8886', gloss=(.45, .8)), .5); dark = sea(pm('dkm', '#20282b', .55, .2, vary=.4), .55); black = pm('void', '#050809', .8); hose = pm('hose', '#171d20', .7); amber, cyan = pm('ledA', '#ffae4a', .4, 0, 5), pm('ledC', '#5fd8e8', .4, 0, 3.2)
    bare = lambda X, Y: ss(.46, .74, vnoise(X, Y, 2.3, 31, 4) + .30 * rect(X, Y, -11, -2.2, 1.6, 12, 1.5) - .22 * (1 - rect(X, Y, -12, -1, .4, 12, 1.5)))
    floor('trench_sand', 2.4, '#97a9b5', gloss=0., caustic=.22, mark='scuff', relief=.024, stain=.26, soak=.8, cap=52, b=dict(name='concrete_wall_008', size=2.6, cap=16, tint='#6e7d98', gloss=.0, where=bare))
    # ---- water: painted light falling through the gap
    W_, H_ = 1200, 620; X, Z = np.meshgrid(np.linspace(-86, 86, W_), np.linspace(-20, 53, H_)); cx0 = 5; g = np.exp(-(((X - cx0) / 34) ** 2 + ((Z - 56) / 27) ** 2)); g2 = np.exp(-(((X - cx0) / 52) ** 2 + ((Z - 56) / 44) ** 2)); an = np.arctan2(X - cx0, 92 - Z); ray = .6 * vnoise(an * 10, 0 * an, .55, 3, 3) + .4 * vnoise(an * 10, 0 * an, .17, 8, 2); ray = ss(.35, .8, ray); mur = vnoise(X, Z * 1.6, 26, 6, 4)
    C_ = np.array(hexc('#06222e')) + (np.array(hexc('#175a6e')) - hexc('#06222e')) * (ss(-4, 46, Z) * .8 * np.exp(-((X - cx0) / 62) ** 2) + .12)[..., None]; C_ = C_ * (.8 + .4 * mur)[..., None] + np.array(hexc('#9fe2ea')) * (.84 * g ** 1.3 + .46 * g2 * ray * ss(0, 30, Z))[..., None]
    im = bpy.data.images.new('water', W_, H_, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([C_, np.ones_like(X)]).astype('f').ravel()); im.pack(); m, t, b = nt('water'); q = t.nodes.new('ShaderNodeTexImage'); q.image = im; em = t.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = 1.; t.links.new(q.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0]); o = from_data('water', [(-86, 70, -20), (86, 70, -20), (86, 70, 53), (-86, 70, 53)], [(0, 1, 2, 3)], False); uv = o.data.uv_layers.new(name='u'); [setattr(uv.uv[i], 'vector', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; add('water', setm(o, m))
    # ---- cliffs on both sides of the gap
    def cliff(layer, y, xr, hf, m, s, seed, nx=460, nz=170):
        u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz)); X = -xr + 2 * xr * u; H = hf(X); H = np.maximum(H + s * (3.4 * (vnoise(X, 0 * X, s * 5, seed, 4) - .5) + 1.5 * .5 * (rid(X, 0 * X, s * 1.6, seed + 1, 3) - .5)), .4); Z = -2 + (H + 2) * v; wob = vnoise(X, Z, s * 4, seed + 2) * s * 2.2; led = ((Z + wob) / (s * 2.3)) % 1; dy = s * (2.6 * rid(X + Z * .15, Z * .4, s * 5.2, seed + 3) + 1.15 * rid(X, Z * .7, s * 1.9, seed + 4) + .5 * vnoise(X, Z, s * .55, seed + 5) + .30 * (1 - led) ** 1.6 * ss(0, .12, led)); Y = y + H * v * .30 - dy; X = X + s * .5 * (vnoise(X, Z, s * 1.2, seed + 6) - .5)
        P = np.dstack([X, Y, Z]).reshape(-1, 3); return add(layer, setm(from_data('cliff', P, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]), m))
    for n_, k in (('mountainside', (.50, .62, .66)), ('namaqualand_cliff_02', (.60, .66, .66)), ('coast_rocks_05', (.55, .66, .66))): [sea(m, .35, tint=k, ca=.12, silt='#6d807c') for m in asset(n_).data.materials if m]
    def crag(layer, n_, x, y, h, a, flip=1, z=-1.5, tl=0.): o = put(layer, n_, (x, y, z), h, math.radians(a), tilt=(0, math.radians(tl))); o.matrix_world = o.matrix_world @ Matrix.Diagonal((flip, 1, 1, 1)); o.data = o.data.copy(); p = co(o); hw, ht = np.abs(p[:, 0]).max(), p[:, 2].max(); u_, t_ = p[:, 0] / hw, p[:, 2] / ht; f_ = 1 - .62 * np.abs(u_ + .25 * math.sin(x)) ** 2.2 + .30 * (vnoise(u_ * 2.2 + x, 0 * u_ + y, 1., int(abs(x) * 7), 2) - .5); p[:, 2] *= np.clip(f_, .18, 1.2); p[:, 0] *= 1.12 - .30 * t_; set_co(o, p); return o        # a scan ends in square corners: this one becomes a crag
    cliff('wall2', 62, 52, lambda X: 4 + 32 * ss(4, 30, abs(X - 7)), rock3, 2.6, 11)
    for q in ((-44, 52, 38, 12, 1, 3), (-26, 54, 30, -14, -1, -4), (-13.5, 55, 17, 8, 1, 2), (21, 55, 17, -20, 1, 3), (32, 53, 30, 10, -1, 4), (47, 52, 38, -12, 1, -3)): crag('wall2', 'mountainside', *q[:5], tl=q[5])
    for q in ((-33, 29, 25, 20, -1, -2), (-20.5, 31, 15.5, -12, 1, 5), (-12.5, 32, 7.5, 18, -1, 3), (15.5, 32, 9.5, 15, -1, -5), (24.5, 30, 18, -16, 1, 2), (36, 29, 25, 8, -1, 0)): crag('wall1', 'mountainside', *q[:5], tl=q[5])
    for q in ((-13, 30, 3.6, 10, 1), (-2, 33, 2.0, -25, -1), (9.5, 31, 3.4, 14, 1)): crag('wall1', 'namaqualand_cliff_02', *q, z=-.7)
    # ---- life that passes by in the distance
    def body(layer, m, L, r, n=40, k=20, yz=(1, 1)):
        return add(layer, setm(ring_sheet('bd', k, n, lambda a, v: V((L * (v - .5), math.cos(a) * r(v) * yz[0], math.sin(a) * r(v) * yz[1] * (1 if math.sin(a) > 0 else 1.15)))), m))
    shade = pm('shade', '#23323a', .8)
    def whale():
        body('whale', shade, 15, lambda v: 1.75 * math.sin(math.pi * min(1, v * 1.02 + .02) ** .62) ** .8 * (1 - .25 * v) + .05)
        for s in (-1, 1): add('whale', setm(sheet('fl', 8, 12, lambda u, v: V((-3.9 + v * 3.1 + 1.1 * v * v + (u - .5) * 1.25 * (1 - v) ** .6, s * (1.1 + v * 1.6), -.9 - v * 2.5 + .5 * v * v))), shade)); add('whale', setm(sheet('tl', 8, 12, lambda u, v: V((7.0 + 1.3 * v ** 1.6 + (u - .5) * 1.5 * (1 - v) ** .7, s * v * 2.3, .1 + .35 * v * v))), shade))
    grp('whale', T(0, 44, 15.5) @ Rz(14) @ Ry(-7) @ Rx(24), whale)
    def manta(s=1.):
        for e in (-1, 1): add('ray', setm(sheet('mw', 22, 26, lambda u, v: V(((u - .5) * 1.7 * (1 - v) ** .75 * s + v * .55 * s, e * v * .8 * s, (e * .2 + 1) * v ** 1.5 * .95 * s * (1 if e > 0 else -.55) + .12 * s * math.sin(u * math.pi) * (1 - v) ** 2))), shade))
        rod('ray', [(.8 * s, 0, 0), (1.6 * s, .05, -.03), (2.6 * s, 0, .05)], .02 * s, shade, 6); [rod('ray', [(-.8 * s, e * .18, 0), (-1.05 * s, e * .2, -.08 * s)], .05 * s, shade, 6) for e in (-1, 1)]
    grp('ray', T(-3, 21, 7.6) @ Rz(-12) @ Ry(-8), lambda: manta(1.25)); grp('ray', T(2.2, 22, 6.3) @ Rz(-6) @ Ry(-4), lambda: manta(.9))
    # ---- the drowned hall
    def srv(layer, h=2.1, door=None, lit=0., w=.72, d=.95, miss=.14):
        for a in (-1, 1): [qb(layer, (.06, .06, h), (a * (w / 2 - .03), y_, h / 2), dark) for y_ in (.03, d - .03)]; qb(layer, (.02, d - .1, h - .1), (a * (w / 2 - .01), d / 2, h / 2), dark)
        qb(layer, (w, d, .06), (0, d / 2, .05), dark); qb(layer, (w + .03, d + .03, .05), (0, d / 2, h), dark); qb(layer, (w - .1, .02, h - .1), (0, d - .03, h / 2), black); z = .12
        while z < h - .14:
            u_ = rr.choice((.045, .09, .09, .135, .18)); u_ = min(u_, h - .08 - z)
            if rr.random() > miss:
                out = U(.08, .3) if rr.random() < .09 else U(0, .012); m = rr.choice((FC[0], FC[0], FC[1], FC[2])); qb(layer, (w - .13, d - .2, u_ - .008), (0, .07 + (d - .2) / 2 - out, z + u_ / 2), m, U(-.03, .03) if rr.random() < .1 else 0); yy = .068 - out
                n_ = rr.choice((0, 5, 7)); x0 = U(-.18, .0); [qb(layer, (.026, .004, u_ * .62), (x0 + i * .036, yy, z + u_ / 2), black) for i in range(n_)]; [qb(layer, (.02, .03, u_ * .7), (a * (w / 2 - .09), yy - .012, z + u_ / 2), steel) for a in (-1, 1)]
                if rr.random() < lit: [qb(layer, (.022, .006, .016), (-.22 + i * .034, yy - .004, z + u_ * .72), amber if rr.random() < .7 else cyan) for i in range(rr.randint(1, 4))]
            z += u_
        if door is not None:                                                    # perforated door, hanging open
            def dr(): [qb(layer, (.045, .03, h - .1), (x_, 0, h / 2), dark) for x_ in (.02, w - .03)]; [qb(layer, (w, .03, .05), (w / 2, 0, z_), dark) for z_ in (.07, h * .5, h - .06)]; [qb(layer, (w - .06, .008, .020), (w / 2, 0, .12 + i * .034), FC[0]) for i in range(int((h - .2) / .034))]
            grp(layer, T(-w / 2, -.02, 0) @ Rz(-door), dr)
    FC = [sea(pm('fc0', '#2b3438', .5, .3), .3), sea(pm('fc1', '#3e4a4c', .5, .3), .3), sea(pm('fc2', '#4a4a40', .6, .2), .3)]
    def slab(layer, x0, x1, y0, y1, th, m, seed, cut=.5, n=46):
        """A concrete plate with broken edges, its bars showing."""
        r = random.Random(seed); P = []; per = [(x0 + (x1 - x0) * i / n, y0, 0, -1) for i in range(n)] + [(x1, y0 + (y1 - y0) * i / n, 1, 0) for i in range(n)] + [(x1 - (x1 - x0) * i / n, y1, 0, 1) for i in range(n)] + [(x0, y1 - (y1 - y0) * i / n, -1, 0) for i in range(n)]
        for i, (x, y, a, b_) in enumerate(per): k = cut * (abs(noise.noise(V((x * .9 + seed, y * .9, 0)))) * 1.3 + .25 * r.random()); P.append((x - a * k, y - b_ * k))
        k = len(P); o = from_data('slab', [(x, y, 0) for x, y in P] + [(x + .04 * r.uniform(-1, 1), y + .04 * r.uniform(-1, 1), -th) for x, y in P], [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))] + [(i, k + i, k + (i + 1) % k, (i + 1) % k) for i in range(k)], False); add(layer, setm(o, m))
        for i in range(3, k, 9): x, y = P[i]; a, b_ = per[i][2:]; rod(layer, [(x - a * .2, y - b_ * .2, -th / 2), (x + a * .22, y + b_ * .22, -th / 2 + r.uniform(-.04, .04)), (x + a * .5, y + b_ * .5, -th / 2 - r.uniform(.05, .4))], .014, steel, 5)
        return o
    def col(layer, x, y, h, s=.5, broke=False):
        bx(layer, (s, s, h), (x, y, h / 2), conc, bev=.03); bx(layer, (s + .16, s + .16, .3), (x, y, .1), conc, bev=.03)
        if broke: acc(layer, conc, LUMP * [s * .6, s * .6, .28] + [x, y, h], LF); [rod(layer, [(x + a * .16, y + b_ * .16, h - .1), (x + a * .19, y + b_ * .18, h + .35), (x + a * U(.2, .5), y + b_ * .3, h + U(.55, .9))], .016, steel, 5) for a in (-1, 1) for b_ in (-1, 1)]
    def hall():
        L = 'hall'
        for x, h0, h1 in ((-7, 8.3, 8.3), (-2.6, 8.3, 4.6), (1.8, 4.6, 4.6), (6.2, 2.1, 3.1)): col(L, x, 0, h0, broke=h0 < 4 or h0 > 8); col(L, x, 5, h1, broke=h1 < 4 or h1 > 8)
        for y in (0, 5): bx(L, (9.4, .42, .62), (-2.6, y, 4.45), conc, bev=.03)
        for x in (-7, -2.6, 1.8): bx(L, (.42, 5.2, .55), (x, 2.5, 4.4), conc, bev=.03)
        bx(L, (4.8, .4, .5), (-4.8, 0, 8.1), conc, bev=.03); slab(L, -7.6, 2.4, -.7, 5.6, .32, conc, 3, .7).matrix_world = T(0, 0, 5.05)
        grp(L, T(1.9, 0, 4.95) @ Ry(39), lambda: slab(L, 0, 6.2, -.6, 5.4, .32, conc, 7, .9)); grp(L, T(-7.3, 0, 8.55) @ Ry(7), lambda: slab(L, 0, 4.3, -.6, 5.0, .28, conc, 11, .9))
        wall(L, -7, 1.8, 0, 4.2, 5, .25, conc, [(-5.6, 2.3, 1.7, 1.5), (-3.2, 2.3, 1.7, 1.5), (-.4, 1.4, 1.9, 2.9)]); bx(L, (9.6, 6, .22), (-2.6, 2.5, .03), conc)
        for i, (x, y, a, door, lit) in enumerate(((-6.1, 1.0, 4, None, .0), (-5.3, 1.02, -3, 105, .55), (-4.5, 1.0, 2, None, .0), (-3.7, 1.05, 0, 70, .0), (-1.7, .9, 7, None, .5), (-.9, .95, -5, 120, 0), (-.1, 1.0, 3, None, .28), (-6, 3.4, 0, None, .2), (-5.2, 3.4, 0, None, 0), (-1.2, 3.5, 0, None, .3), (-.4, 3.5, 0, None, 0))): grp(L, T(x, y, .14) @ Rz(a) @ (Ry(-5) if i == 5 else Ry(0)), lambda: srv(L, 2.15, door, lit))
        grp(L, T(3.0, -.3, .30) @ Rz(24) @ Ry(77) @ Rz(-10), lambda: srv(L, 2.15, 40, 0, miss=.3)); grp(L, T(-5.6, 2.4, 5.1) @ Rz(-14), lambda: srv(L, 1.9, 60, .0, miss=.4)); grp(L, T(-3.9, 2.2, 5.12) @ Rz(20) @ Ry(13), lambda: srv(L, 1.9, None, .25, miss=.3))
        for x, y, z, e, s in ((-6.4, -.1, 4.2, (-2.9, -.3, 3.0), 1), (-3.2, -.2, 4.25, (1.2, -.3, 2.7), 2), (.2, -.2, 4.1, (1.9, -.4, .2), 3), (-7.2, -.2, 7.8, (-7.8, -.5, .2), 4), (-2.4, -.3, 7.9, (-1.2, -.5, 5.2), 5)):
            r = random.Random(s)
            for k in range(6): d = r.uniform(-.14, .14); mid = ((x + e[0]) / 2 + d * 2, y - .2 + d, min(z, e[2]) - r.uniform(.0, .9) * (1 if s < 3 else .1)); rod(L, spline([(x + d, y, z), mid, (e[0] + d * 2, e[1] + d, e[2] - (r.uniform(0, 1.2) if s in (2, 5) else 0))], 16), r.uniform(.022, .05), hose, 6)
        grp(L, T(-2.5, -.42, 3.92) @ Ry(7), lambda: box_sign(L, 'ABYSS DATA HALL 3', (0, 0, 0), .46, '#b9b49c', '#27424a', lit=0))
        lamp((-5.2, .35, 1.5), 26, '#ffb060', .25); lamp((-1.4, .3, 1.6), 22, '#ffb060', .25); lamp((-3, 2.6, 3.6), 130, '#8fdce4', .5); lamp((-4.6, 2, 7.4), 60, '#8fdce4', .5)
    H_M = T(-10.6, 13.4, 0) @ Rz(17); ho = grp('hall', H_M, hall)
    def pipe(pts, r_, n=70):
        P = spline(pts, n); rod('hall', P, r_, steel, 20); [rod('hall', [P[i] - (P[i + 1] - P[i]).normalized() * .07, P[i] + (P[i + 1] - P[i]).normalized() * .07], r_ * 1.16, steel, 20) for i in range(2, n - 2, 5)]; return P
    P = pipe([(-4.4, 14.6, .5), (-1.5, 16.2, .30), (2., 17.2, .22), (6., 18.6, .1), (11, 20, -.2)], .42); [rod('hall', [P[0], P[0] + V((-.5, -.2, U(-.1, .2))), P[0] + V((U(-1.3, -.8), U(-.7, .1), U(-.3, .3)))], .035, rr.choice((hose, hose, GM[2])), 6) for _ in range(14)]; add('hall', setm(sphere('pv', .38, P[0], 16, 10), black))
    for x, y, h, s in ((5.0, 18.4, 2.9, 1), (5.9, 18.9, 4.1, 2), (6.7, 18.2, 2.2, 3), (4.4, 18.9, 1.5, 4)):     # vent chimneys
        add('hall', setm(ring_sheet('vent', 30, 50, lambda a, v: (lambda q: V((x + math.cos(a) * q + .25 * noise.noise(V((v * 3, s, 0))), y + math.sin(a) * q, h * v - .1)))((.62 * (1 - v) ** 1.5 + .17 + .03 * math.sin(v * 9 + s)) * (1 + .5 * noise.noise(V((math.cos(a) * 1.3 + s, math.sin(a) * 1.3, v * h * 1.6)))))), rock))
    for x, n_, h, a in ((-20.5, 'namaqualand_cliff_02', 3.4, 1.), (16.5, 'namaqualand_cliff_02', 4.2, 2.6), (21, 'coast_rocks_05', 2.6, .4), (10.5, 'coast_rocks_05', 1.7, 4.)): put('hall', n_, (x, 17.5, -.5), h, a)
    # ---- the wreck of a research submarine
    def sub():
        L = 'wreck'; rad = lambda x: 1.22 * (ss(-3.9, -2.9, x) ** .5 * .98 + .02) * (1 - .78 * ss(1.1, 4.2, x)) if x > -3.4 else 1.22 * math.sqrt(max(0, 1 - ((x + 2.85) / 1.02) ** 2)) * .99; n, k = 150, 96; vs, fs = [], []
        for i in range(n):
            x = -3.4 + 7.6 * i / (n - 1)
            for j in range(k): a = 2 * math.pi * j / k; q = rad(max(x, -3.39)) * (1 - .010 * (abs((x * 1.1) % 1 - .5) > .475)) * (1 + .018 * noise.noise(V((x * 1.1, math.cos(a) * 1.5, math.sin(a) * 1.5)))); hole = ((x - .55) / 1.05) ** 2 + ((a - 2.95) / .50) ** 2 + .55 * noise.noise(V((x * 2.2, a * 2.5, 3))); q *= 1 + .10 * ss(1.5, 1.05, hole) * (.5 + noise.noise(V((x * 4, a * 4, 1)))); vs.append((x, math.cos(a) * q, math.sin(a) * q)); 
            if i: fs += [(k * (i - 1) + j, k * (i - 1) + (j + 1) % k, k * i + (j + 1) % k, k * i + j) for j in range(k) if ((x - .55) / 1.05) ** 2 + ((2 * math.pi * j / k - 2.95) / .50) ** 2 + .55 * noise.noise(V((x * 2.2, 2 * math.pi * j / k * 2.5, 3))) > 1]
        h_ = from_data('hull', vs, fs); solidify(h_, .035, -1); add(L, setm(h_, hullm))
        for i in range(6): x = -.5 + i * .42; add(L, setm(torus('rb', rad(x) - .10, .035, (x, 0, 0), 48, 6, rot=(0, math.pi / 2, 0)), steel))
        bx(L, (2.6, 1.5, .05), (.5, 0, -.45), dark); [bx(L, (.3, .5, .9), (-.2 + i * .55, .5, 0.), FC[i % 3], bev=.02) for i in range(3)]
        add(L, setm(sphere('dome', .98, (-3.05, 0, 0), 40, 24, (.9, 1, 1)), glassm)); [add(L, setm(torus('dr', r_, .05, (x_, 0, 0), 56, 8, rot=(0, math.pi / 2, 0)), steel)) for x_, r_ in ((-3.05, 1.0), (-2.95, 1.14), (-3.75, .62))]; [rod(L, [(-3.05 - .9 * math.sin(t_), .99 * math.cos(t_) * math.cos(a), .99 * math.cos(t_) * math.sin(a)) for t_ in np.linspace(0, 1.45, 9)], .03, steel, 6) for a in np.arange(6) * math.pi / 3]
        tw = ring_sheet('tw', 48, 10, lambda a, v: V((-.9 + (1.05 - .16 * v) * (abs(math.cos(a)) ** .8) * (1 if math.cos(a) > 0 else -1), (.42 - .05 * v) * (abs(math.sin(a)) ** .8) * (1 if math.sin(a) > 0 else -1), 1.0 + 1.15 * v))); add(L, setm(tw, hullm)); bx(L, (1.75, .7, .05), (-.9, 0, 2.15), hullm, bev=.02); add(L, setm(torus('ht', .27, .05, (-.9, 0, 2.2), 30, 8), steel)); grp(L, T(-.62, 0, 2.24) @ Ry(-62), lambda: lathe(L, [(0, .06), (.2, .05), (.29, 0), (.0, 0)], (-.28, 0, 0), steel, 24))
        rod(L, [(-.2, .1, 2.1), (-.2, .1, 3.25), (-.36, .1, 3.3)], .04, steel, 8); rod(L, [(-1.5, -.1, 2.1), (-1.53, -.12, 2.9)], .02, steel, 6); [rod(L, [(-1.7, e * .36, 2.15), (-1.72, e * .36, 2.5), (-.1, e * .36, 2.52), (-.1, e * .36, 2.15)], .018, steel, 6) for e in (-1, 1)]
        for a in (0, 90, 180, 270): grp(L, Matrix.Rotation(math.radians(a + 45), 4, 'X'), lambda: add(L, setm((lambda o: (solidify(o, .05, 0), o)[1])(from_data('fin', [(2.7, 0, .35), (3.95, 0, .25), (4.15, 0, 1.25), (3.35, 0, 1.25)], [(0, 1, 2, 3)], False)), hullm)))
        add(L, setm(ring_sheet('dc', 48, 4, lambda a, v: V((4.0 + (.0, .5, .5, .0)[round(v * 3)], math.cos(a) * (.78, .74, .70, .70)[round(v * 3)], math.sin(a) * (.78, .74, .70, .70)[round(v * 3)]))), steel)); [grp(L, Matrix.Rotation(a * 2 * math.pi / 5, 4, 'X') @ T(4.25, 0, 0), lambda: add(L, setm(sheet('bl', 4, 8, lambda u, v: V(((u - .5) * .22 * (1 - .6 * v), (u - .5) * .30, .1 + v * .55))), steel))) for a in range(5)]
        for e in (-1, 1): bx(L, (1.15, 1.0, .07), (-1.9, e * 1.6, .1), hullm, (0, .1 * e, 0), bev=.02); rod(L, [(-2.6, e * .62, -1.28), (2.1, e * .62, -1.22)], .09, steel, 10); rod(L, [(-2.35, e * .95, .86), (-2.6, e * 1.05, 1.1)], .04, steel, 6); lathe(L, [(.13, 0), (.15, .2), (.05, .26)], (-2.6, e * 1.05, 1.05), steel, 16)
        for x in np.arange(-2.6, 3.4, .9):                                     # bolts along the hoops
            for a in np.arange(0, 2 * math.pi, .2): q = rad(x) + .004; qb(L, (.035, .035, .035), (x + .06, math.cos(a) * q, math.sin(a) * q), steel)
        grp(L, T(-1.72, -.46, 1.62) @ Rz(-52) @ Rx(-4), lambda: box_sign(L, 'KRILL 7', (0, 0, 0), .27, '#c9c4a8', '#5c2f22', lit=0))
    hullm = sea(grime(tx('rusty_metal_04', 2.6, '#a89a6a', gloss=(.45, .8)), .8, 1.4, .8, '#2a1a12'), .75); glassm = pm('dome', '#0c1a1e', .38, .2); wo = grp('wreck', T(12.2, 11.6, .78) @ Rz(24) @ Rx(9) @ Ry(7), sub)
    lamp((11.6, 7.2, 5.4), 230, '#cdeef0', .6, 'SPOT', (12, 11.6, .8), blur=1.1); lamp((12.2, 11.3, 1.0), 10, '#ffb060', .15)
    # ---- kelp: stalks with long wavy blades, leaning with the current
    def kelp(layer, x, y, h, m, seed):
        r = random.Random(seed); lean = r.uniform(.05, .13); P = [V((x + lean * z * z * .35 + .18 * math.sin(z * .9 + seed), y + .1 * math.sin(z * .7 + seed * 2), z)) for z in np.linspace(-.05, h, 26)]; o = tube('st', P, [.020 * (1 - .6 * i / 25) for i in range(26)], 6); add(layer, setm(o, m)); z = .5
        while z < h:
            i = min(24, int(z / h * 25)); p = P[i].lerp(P[i + 1], z / h * 25 - i); a = r.gauss(0, .8) + (math.pi if r.random() < .25 else 0); L = r.uniform(.65, 1.25) * (1 - .3 * z / h); w = r.uniform(.035, .06); f = r.uniform(0, 6); dx, dy = math.cos(a), math.sin(a) * .7; n_ = 12; V_ = []; rise = r.uniform(.5, 1.05); sag = r.uniform(.1, .6)
            for j in range(n_): t_ = j / (n_ - 1); q = np.array([p.x + dx * L * .55 * t_ + .35 * L * t_ * t_, p.y + dy * L * .55 * t_, p.z + L * (rise * t_ - sag * t_ * t_) + .045 * math.sin(t_ * 7 + f)]); ww = w * math.sin(math.pi * min(1, t_ * .90 + .10)) ** .6 * (1 + .2 * math.sin(t_ * 19 + f)); tw_ = f + t_ * 2.6; e = np.array([.75 * math.cos(tw_), .4 * math.sin(tw_), .45]) * ww; V_ += [q - e, q + e]
            acc(layer, m, V_, [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(n_ - 1)]); acc(layer, m, LUMP * [.022, .022, .035] + [p.x + dx * .03, p.y, p.z], LF); z += r.uniform(.10, .24)
    kp = [pm('kelp%d' % i, c, .55, vary=.5) for i, c in enumerate(('#56562a', '#6a5a2e', '#454f2a'))]
    for i, (x, n_, h) in enumerate(((-16.5, 5, 7.5), (-13.6, 3, 5.5), (-5.1, 3, 4.6), (7.3, 4, 6.4), (15.6, 6, 8.2), (18.4, 3, 6))): [kelp('weed', x + U(-.7, .7), 8.8 + U(-.7, .7), h * U(.6, 1), rr.choice(kp), i * 10 + k) for k in range(n_)]
    def grass(layer, x, y, n, h, sp=.35):
        for _ in range(n): a, p, hh, b_ = U(0, 6.28), np.array([x + rr.gauss(0, sp), y + rr.gauss(0, sp * .5), -.02]), h * U(.5, 1.1), U(.1, .5); d = np.array([math.cos(a), math.sin(a) * .6, 0]); e = np.array([.010, .002, 0]) * (1 + h); V_ = []; [V_.extend([p + d * hh * b_ * t_ ** 2 + [.12 * hh * t_, 0, hh * t_ * (1 - .2 * b_ * t_)] - e * (1.02 - t_), p + d * hh * b_ * t_ ** 2 + [.12 * hh * t_, 0, hh * t_ * (1 - .2 * b_ * t_)] + e * (1.02 - t_)]) for t_ in (0, .35, .7, 1)]; acc(layer, rr.choice(kp[::2]), V_, [(0, 1, 3, 2), (2, 3, 5, 4), (4, 5, 7, 6)])
    for x in (-15, -12.4, -4.6, 7.8, 14.6, 17): grass('weed', x, 8.5, 70, .75, .6)
    # ---- near: sand heaps, rocks, six kinds of coral, a rack that fell out of the hall
    def heap(layer, x, y, rx, ry, h, seed): return add(layer, setm(sheet('hp', 60, 30, lambda u, v: (lambda a, b_, q: V((x + a * rx, y + b_ * ry, h * max(0, 1 - q * q) ** 1.5 * (1 + .5 * noise.noise(V((a * 2, b_ * 2, seed)))) - .03)))((u - .5) * 2, (v - .5) * 2, min(1, math.hypot((u - .5) * 2, (v - .5) * 2)))), sandm))
    def stone(layer, x, y, r_, seed, k=(1, .8, .8), m=None): o = sphere('st', r_, (0, 0, 0), 64, 40, k); p = co(o); q = np.array([(1 + .42 * noise.noise(V(c) * (1.1 / r_) + V((seed * 3.1, 0, 0))) + .16 * (1 - abs(noise.noise(V(c) * (2.6 / r_) + V((seed, 9, 0)))) * 2) + .05 * noise.noise(V(c) * (8 / r_)))for c in p]); set_co(o, p * q[:, None] + [x, y, r_ * .25]); return add(layer, setm(o, m or rock))
    cc = lambda n, c: pm(n, c, .85, vary=.35)
    def brain(x, y, r_, c, sd): o = sphere('bc', r_, (0, 0, 0), 120, 70, (1, .95, .72)); p = co(o); set_co(o, p * np.array([1 + .045 * ss(-.35, .35, math.sin(14 * noise.noise(V(q) * (1.25 / r_) + V((sd, 0, 0))) + 9 * noise.noise(V(q) * (2.2 / r_) + V((0, sd, 0))))) for q in p])[:, None] + [x, y, r_ * .1]); add('near', setm(o, cc('brain' + c, c)))
    def branch(x, y, l, w, c, sd, flat=False, lv=5, tip='#b8a894'):
        r = random.Random(sd); m, mt = cc('br' + c, c), cc('tp' + c, tip)
        def br(p, d, L_, w_, k):
            q = p + d * L_; add('near', setm(tube('b', [p, (p + q) / 2 + V((r.uniform(-.1, .1), 0, r.uniform(-.02, .06))) * L_, q], [w_, w_ * .88, w_ * .76], 7), m if k > 1 else mt))
            if k: [br(q, V((d.x + e * r.uniform(.45, .95), (d.y + r.uniform(-.08, .08)) if flat else d.y + r.uniform(-.75, .75), d.z + r.uniform(.05, .35))).normalized(), L_ * r.uniform(.70, .88), w_ * .74, k - 1) for e in ((-1, 1) if r.random() < .75 else (-1, .1, 1))]
        for a in ((-.25, .2) if flat else (-.5, .05, .55)): br(V((x + a * l * .3, y, -.03)), V((a, 0 if flat else r.uniform(-.3, .3), 1)).normalized(), l, w, lv)
    def tubes(x, y, n, h, c, sd):
        r = random.Random(sd)
        for _ in range(n): R_ = r.uniform(.035, .062); hh = h * r.uniform(.4, 1); a, b_ = r.gauss(0, .15), r.gauss(0, .1); grp('near', T(x + a, y + b_, -.03) @ Ry(a * 130) @ Rx(-b_ * 90), lambda: lathe('near', [(R_ * .6, 0), (R_ * .9, hh * .3), (R_ * .85, hh * .7), (R_ * 1.15, hh), (R_ * 1.0, hh * 1.02), (R_ * .72, hh * .96), (R_ * .6, hh * .5)], (0, 0, 0), cc('tb' + c, c), 16))
    def table(x, y, r_, h, c, sd):
        lathe('near', [(.10, -.05), (.06, h * .5), (.14, h * .85), (r_ * .7, h * .97), (r_, h * 1.05), (r_ * .98, h * 1.1), (0, h * 1.06)], (x, y, 0), cc('ta' + c, c), 40); r = np.random.RandomState(sd)
        for _ in range(420): a, q = r.uniform(0, 6.28), r_ * math.sqrt(r.rand()); hh = r.uniform(.03, .07); acc('near', cc('ta' + c, c), LUMP * [.013, .013, hh] + [x + math.cos(a) * q, y + math.sin(a) * q, h * 1.07], LF)
    def anem(x, y, s, c, sd):
        r = random.Random(sd); lathe('near', [(.12 * s, 0), (.09 * s, .1 * s), (.13 * s, .2 * s), (0, .2 * s)], (x, y, 0), cc('an0', '#6a4a44'), 20)
        for i in range(70): a = r.uniform(0, 6.28); q = .11 * s * math.sqrt(r.random()); d = V((math.cos(a) * (.3 + q * 5), math.sin(a) * (.3 + q * 5), 1)).normalized(); p = V((x + math.cos(a) * q, y + math.sin(a) * q, .19 * s)); L_ = s * r.uniform(.14, .24); add('near', setm(tube('t', [p, p + d * L_ * .5, p + d * L_ + V((.05 * s, 0, -.03 * s))], [.011 * s, .010 * s, .007 * s], 6), cc('an' + c, c)))
    Y = 5.7; no = []
    for n_, k in (('namaqualand_boulder_02', (.36, .50, .66)), ('namaqualand_boulder_05', (.46, .58, .66)), ('boulder_01', (.48, .60, .66)), ('moon_rock_02', (.8, .85, .85))): [sea(m, .45, tint=k, ca=.5) for m in asset(n_).data.materials if m]
    for n_, x, y, h, a in (('boulder_01', -11.7, 6.2, 1.75, .5), ('namaqualand_boulder_02', -13.6, 5.6, 1.15, 2.2), ('namaqualand_boulder_05', -6.5, 6.0, .50, .4), ('moon_rock_02', -3.1, 6.1, .30, 1.), ('namaqualand_boulder_05', 4.7, 6.1, .42, 3.6), ('moon_rock_02', 5.5, 5.8, .22, 4.), ('namaqualand_boulder_02', 10.6, 6.3, .78, .2), ('boulder_01', 14.6, 5.8, 1.5, 3.5), ('namaqualand_boulder_05', 8.7, 5.9, .62, 5.), ('moon_rock_02', 1.4, 6.2, .18, 2.), ('boulder_01', -15.8, 5.8, 1.7, 4.4), ('namaqualand_boulder_02', 16.4, 5.9, 1.5, 3.)): no.append(put('near', n_, (x, y, -.10 - .06 * h), h * 1.1, a))
    for i, (x, y, a, b_, h) in enumerate(((-9.2, 5.9, 2.6, 1., .42), (-12.5, 5.8, 2.8, .95, .35), (-5.7, 5.9, 1.9, .9, .20), (-2.6, 6.1, 1.9, .8, .13), (4.9, 5.9, 2.1, .9, .22), (1.6, 6.3, 1.7, .8, .10), (9.6, 5.8, 3.2, 1., .40), (14.2, 5.8, 2.8, 1., .4), (-16, 5.8, 2.2, 1., .3), (17, 5.8, 2.2, 1., .3))): heap('near', x, y, a, b_, h, i)
    ro = grp('near', T(-9.0, 5.5, -.28) @ Rz(-20) @ Ry(27) @ Rx(-9), lambda: srv('near', 2.1, 75, .16, miss=.25)); [rod('near', spline([(-8.6 + U(-.1, .1), 5.3, U(.3, 1.)), (-7.6, 5.1 + U(-.2, .2), .1), (-6.9 + U(-.4, .5), 5.2 + U(-.3, .3), .03), (-5.6 + U(-.9, .9), 5.3 + U(-.3, .3), .02)], 20), .018, hose, 6) for _ in range(7)]; spill(); grow('near', no + ro, 420, 1., .25)
    brain(-6.6, 5.5, .34, '#8a7a58', 1); brain(9.3, 5.25, .42, '#7f8a62', 2); brain(13, 5.0, .3, '#8a6a5a', 3); branch(-10.8, 5.0, .21, .030, '#84506a', 4, True, 6, '#a07a8a'); branch(5.1, 5.7, .15, .020, '#84506a', 9, True, 5, '#a07a8a'); branch(12.2, 5.1, .24, .034, '#9a6a4e', 5, True, 6, '#b89a7c'); branch(8.1, 5.4, .17, .032, '#8c8468', 6, False, 4); branch(-12.6, 4.9, .2, .038, '#5f7f84', 7, False, 4, '#a8b8b4'); branch(-5.7, 5.6, .12, .024, '#a07a50', 8, False, 3)
    tubes(-7.4, 5.3, 13, .62, '#9a7a44', 1); tubes(10.4, 5.0, 11, .55, '#8a5a66', 2); tubes(4.2, 5.8, 7, .32, '#9a7a44', 3); table(7.2, 5.7, .42, .36, '#7a6a72', 1); table(-13.6, 4.9, .5, .45, '#6f7a5a', 2); anem(-6.0, 5.2, .9, '#a88a92', 1); anem(8.9, 4.9, 1., '#8aa08a', 2); anem(-3.5, 5.9, .55, '#a88a92', 3)
    for x, n_, h in ((-8.0, 60, .5), (-5.1, 36, .3), (-1.9, 16, .18), (5.9, 40, .34), (9.9, 60, .5), (-14, 60, .6), (14.6, 60, .6), (2.1, 12, .15)): grass('near', x, 5.5, n_, h, .4)
    for _ in range(420):                                                       # pebbles, shells, broken tiles
        x = U(-17, 17); c = U(.015, .05) * (2. if rr.random() < .06 else 1); acc('near', rr.choice((GM[3], GM[2], GM[1], conc)), LUMP * [c * U(.8, 1.5), c, c * .6] + [x, 5.5 + U(-.7, .7), .0], LF)
    spill(); grow('hall', ho, 900, 1.5, .3); grow('wreck', wo, 420, 1.2, .35, seed=4); [heap('wreck', x, y, a, b_, h, i + 20) for i, (x, y, a, b_, h) in enumerate(((11.2, 10.6, 4.2, 1.3, .55), (15.2, 11, 2.6, 1.2, .6), (8.6, 10.9, 1.8, .9, .3)))]; [heap('hall', x, y, a, b_, h, i + 30) for i, (x, y, a, b_, h) in enumerate(((-16, 12.3, 3.4, 1.4, .6), (-9.4, 13.2, 3., 1., .35), (-4.6, 15, 3., 1.4, .7), (5.6, 18, 3.2, 1.3, .5)))]; spill()
    # ---- divers at work and one shoal that swims through
    c = Cast('diver', 4, 2); [q.update(act=a, prop='lamp', propcol='#ffb060', cheer=e, rest=0) for q, a, e in zip(c, ('work', 'hips', 'work', 'stand'), ('raise', 'wave', 'pump', 'wave'))]; f = Cast('fish', 3, 5); [q.update(col=k) for q, k in zip(f, ('#8fa8b0', '#a8a07a', '#7f98a8'))]
    pl = crowd('trench', c + f, [(-12.5, -6.2, 11.4, .0, 2, dict(rows=[0, 1])), (8.0, 9.2, 8.9, .0, 1, dict(rows=[2])), (14.6, 16.2, 8.9, 0, 1, dict(rows=[3])), (-3, 3, 9.6, 3.9, 46, dict(rows=[4, 5, 6], roam=(.62, 21), gap=.01)), (-15, 15, 6.6, 1.0, 9, dict(rows=[4, 5], scale=.42, roam=(.16, 1.2), tall=.5, deep=.3))], lite=26, rim=.25, hop=False, mid=1., rest=0., lum=.045, cap=58); r = random.Random(9)
    for p in pl:
        if p[7] and p[7][1] > 5: a, b_ = r.gauss(0, 1), r.gauss(0, 1); p[0] = round(a * 1.8, 2); p[1] = round(9.2 + r.gauss(0, .8), 2); p[2] = round(4.0 + b_ * .48 - .10 * a * a * .5 + .12 * a, 2); p[3] = round(r.uniform(.42, .72), 3); p[5] = -1; p[7] = [round(.62 * r.uniform(.97, 1.03), 3), 21]
    pl.sort(key=lambda p: 0 if not p[7] else 1)
    # ---- end walls: a broken piece of the hall's outer wall among rocks
    Xw = sk.WALL_X; cw = sea(tx('concrete_floor_damaged_01', 2, '#98a29c'), .6, ca=0); rw = sea(tx('aerial_rocks_02', 2.4, '#8a9896'), .6, ca=0)
    def low(n_, tr, y_, h, a, part, x=Xw - .04):                              # a scanned boulder, reduced; its own picture is baked onto it
        o = link(bpy.data.objects.new('wr', asset(n_).data.copy())); k = h / asset(n_)['dim'][2]; o.data.transform(Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(k, 4)); weld(o, 1e-4 * h); decimate(o, tr / max(1, sum(len(p.vertices) - 2 for p in o.data.polygons))); p = co(o); set_co(o, p + [-x - p[:, 0].max(), y_ - p[:, 1].mean(), -.10 * h]); o.data.shade_smooth(); wall_add(o, part)
    for q in (('namaqualand_boulder_02', 165, -2.75, .95, 80, 'fixed'), ('boulder_01', 190, -1.45, 1.35, 20, 'fixed'), ('namaqualand_boulder_05', 130, -.30, 1.05, 95, 'mid'), ('boulder_01', 130, .50, .95, 200, 'mid'), ('boulder_01', 190, 1.65, 1.45, 130, 'fixed'), ('namaqualand_boulder_02', 160, 3.0, 1.10, 100, 'fixed'), ('namaqualand_boulder_05', 104, 4.35, 1.35, 70, 'fixed')): low(*q)
    wall_add([o for y_, a, t_ in ((-2.1, .5, .5), (2.35, -.4, -.42)) for o in sk._wl(bx, (.42, .42, 2.3), (-Xw - .62, y_, .72), cw, (t_, .28, a), .03)], 'fixed'); [wall_add(setm(tube('rb', [V((-Xw - .7 + .1 * k, y_, 1.55)), V((-Xw - .72 + .12 * k, y_ + .05, 1.95)), V((-Xw - .6 + .2 * k, y_ + .25 * k, 2.15))], .016, 4), steel), 'fixed') for y_ in (-2.65, 2.85) for k in (-1, 1)]
    [wall_add(setm(sk._rock((-Xw - U(.05, .5), U(-.7, .7), U(.05, .2)), U(.1, .24), q + 20), rw), 'broken') for q in range(7)]; shards('stone', ('#7c8a86', '#5f6d6a', '#93a09a'))
    # ---- light: one pale sun from the side of the game's key, a cool glow from the gap behind, blue water all around
    sun('trench', 3.0, '#d8f2f2', size=.12); sky(None, .5, col='#1f6a80'); lamp((4, 30, 30), 9000, '#a8e6f0', 14, 'AREA', (-1, 10, 0)); lamp((3, 74, 62), 60000, '#a8e6f0', 26, 'AREA', (3, 50, 4)); lamp((-9, -6, 8), 260, '#d6f0f0', 6, 'AREA', (-4, 7, 1)); lamp((9, -6, 8), 260, '#d6f0f0', 6, 'AREA', (4, 7, 1))
    for x, y, w, h, al, sh in ((-7.5, 20, 3.2, 15, .050, 1.1), (-1.5, 24, 4.5, 17, .055, .6), (4.5, 22, 2.6, 16, .060, .1), (9.5, 16, 3.4, 14, .045, -.5), (1.5, 8, 2.2, 10, .030, .4)): air(x, y, 0, w, h, 'shaft', '#a6dfe6', al, sh)
    air(0, 5.0, 0, 30, .8, 'mist', '#6f98a0', .10); air(5.9, 18.3, 3.9, 2.0, 5., 'steam', '#31444a', .30); air(5.0, 18.2, 2.7, 1.5, 4., 'steam', '#31444a', .24); air(-15.3, 11.8, 0, .9, 3.4, 'steam', '#a8c8cc', .08)
    live('hall', *(H_M @ V((-5.3, 1, 1.2))), .9, 2.2, 'blink', .5); live('hall', *(H_M @ V((-1.7, 1, 1.2))), .9, 2.2, 'breathe', 1.4); live('hall', *(H_M @ V((-.1, 1, 1.2))), .8, 2.2, 'window', 2.)
    return dict(water=dict(y=70, w=1200, q=66), wall2=dict(y=52, w=1200, q=64), whale=dict(y=44, w=1200, q=50, soft=2.5, move=dict(mode='pass', x0=58, x1=-58, every=80, dur=46)), wall1=dict(y=26, w=1500, q=66), ray=dict(y=21, w=1600, q=60, soft=1., move=dict(mode='pass', x0=32, x1=-32, every=55, dur=34)), hall=dict(y=12, w=2040, q=68), wreck=dict(y=9.4, q=74), weed=dict(y=8., w=1600, q=60, sway=(.10, 1., 0., 5.)), near=dict(y=4.7, q=70), ground=0)

def paris():
    """A small square at dusk just after rain: the cafe on a cut corner with its terrace, a street that bends away uphill towards an iron tower in the haze, shops on the other side."""
    from mathutils import Euler
    key = 'paris'; iron = pm('iron', '#16181c', .45, .6); brass = pm('brass', '#a8813c', .3, 1); gilt = pm('gilt', '#c8a050', .38, .7); cream = pm('cream', '#a59b88', .6); glas = pm('ware', '#c8ccd0', .08); white = pm('white', '#b8b4ac', .5); wood = pm('wood', '#5a4030', .55, vary=.5); marb = tx('marble_01', 1.2, '#b8b4ac', gloss=(.2, .4)); green = pm('green', '#1e352c', .4, .2, vary=.4)
    stone = [grime(tx('beige_wall_001', 3.2, c), k) for c, k in (('#c0bab2', .5), ('#aaa39c', .6), ('#a2a0a0', .55), ('#bcb0a2', .65))]; old = grime(tx('plastered_wall', 2.2, '#a89c8c'), .75); trim = grime(tx('plastered_wall', 3, '#b4aa9c', bump=.5), .5); kerb = grime(tx('concrete_wall_008', 2.5, '#a09a98'), .5); zinc = grime(pm('zinc', '#565b64', .45, .3, vary=.45), .5); pot = grime(pm('pot', '#8a5a44', .85), .5); joint = pm('joint', '#4a433c', .9); joinery = pm('join', '#8f8a7e', .55)
    street = lambda X, Y: rect(X, Y, -1.55, 4.15, 4.3, 99, .05)
    floor('cobblestone_floor_08', 2.15, '#8b8c8a', gloss=.5, puddles=[(-4.7, 1.4, 1.5, 1), (2.9, -1.0, 1.2, .9), (6.1, 2.2, 1.9, 1), (-8.4, -.6, 1.3, .9), (.3, 3.5, 1.5, .9), (1.6, 7.6, 1.7, 1), (-2.3, -1.6, 1.1, .8), (.2, 5.6, 1.2, .9)], cover=.08, mark='crack', relief=.03, sat=.45,
          b=dict(name='square_concrete_pavers', size=2.4, sat=.35, tint='#8a8684', gloss=.42, where=lambda X, Y: rect(X, Y, -99, 99, 4.45, 99) * (1 - street(X, Y))))
    for cx, cy in ((1.3, 1.9), (-6.6, 2.9)): hoop(cx, cy, .33, .05, '#3c3c40', gloss=.5); hoop(cx, cy, .20, .03, '#3c3c40', gloss=.5); hoop(cx, cy, .08, .03, '#3c3c40', gloss=.5)
    for x in (-3.6, 7.9): [paint([(x + i * .07, 4.1), (x + i * .07 + .035, 4.1), (x + i * .07 + .035, 4.32), (x + i * .07, 4.32)], '#1c1c1e', gloss=.3) for i in range(9)]                  # drains at the kerb
    for x in (-1.62, 4.22): [line(x, y, x, y + .98, .17, c_, gloss=.25) for y, c_ in zip(np.arange(4.72, 15, 1.), ('#77726e', '#7f7a76', '#726d6a') * 4)]           # granite edge of the side street
    q_ = random.Random(4)
    for i in range(260):                                                         # petals lying in the joints, thick at the kerb under the trees
        s = i % 2 * 2 - 1; x, y = s * 8.6 + q_.gauss(0, 2.8), min(4.3, 4.3 - abs(q_.gauss(0, 1.1))); a = q_.random() * 6.3; r = q_.uniform(.012, .022); paint([(x + math.cos(a + t) * r * k, y + math.sin(a + t) * r * k) for t, k in ((0, 1), (1.57, .6), (3.14, 1), (4.71, .6))], q_.choice(('#9a7078', '#a88488', '#8a6068')))

    # many thousand small pieces: boxes with a broken edge, rods and balls go straight into one mesh per material, so the set builds in seconds
    def raw(l, m, P, F): vs, fs = BOX.setdefault((l, m.name), (m, [], []))[1:]; i = len(vs); vs.extend(map(tuple, P)); fs.extend(tuple(i + q for q in f_) for f_ in F)
    SG = [(a, b, c) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; BF = []
    for ax in range(3):
        o1, o2 = [q for q in range(3) if q != ax]
        for s in (-1, 1): BF.append([next(i for i, c in enumerate(SG) if c[ax] == s and c[o1] == u and c[o2] == v) * 3 + ax for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        for u in (-1, 1):
            for v in (-1, 1): i, j = [next(i for i, c in enumerate(SG) if c[ax] == s and c[o1] == u and c[o2] == v) for s in (-1, 1)]; BF.append([i * 3 + o1, j * 3 + o1, j * 3 + o2, i * 3 + o2])
    BF += [[i * 3, i * 3 + 1, i * 3 + 2] for i in range(8)]; C0 = np.array([[c[k] * (1 if k == ax else .8) for k in range(3)] for c in SG for ax in range(3)], float); BF = [f_ if np.dot(np.cross(C0[f_[1]] - C0[f_[0]], C0[f_[2]] - C0[f_[1]]), C0[f_].mean(0)) > 0 else f_[::-1] for f_ in BF]
    def bx(l, dims, loc, m, rot=None, bev=0.):
        if not bev and not rot: return qb(l, dims, loc, m)
        h = np.array(dims, float) / 2; b = min(bev, h.min() * .9); P = np.array([[c[k] * (h[k] - (0 if k == ax else b)) for k in range(3)] for c in SG for ax in range(3)])
        if rot: P = P @ np.array(Euler(rot).to_matrix()).T
        raw(l, m, P + np.array(loc), BF)
    def rod(l, pts, r, m, seg=8):
        P = np.array([tuple(p) for p in pts], float); n = len(P); T = np.zeros_like(P); T[1:-1] = P[2:] - P[:-2]; T[0] = P[1] - P[0]; T[-1] = P[-1] - P[-2]; T /= np.maximum(np.linalg.norm(T, axis=1)[:, None], 1e-9); A = np.linspace(0, 2 * math.pi, seg, endpoint=False); R_ = list(r) if hasattr(r, '__len__') else [r] * n; out = []; u = np.array((0, 0, 1.))
        for p, t_, r_ in zip(P, T, R_): s = np.cross(t_, u); s = s if np.linalg.norm(s) > 1e-3 else np.cross(t_, (1, 0, 0)); s = s / np.linalg.norm(s); u = np.cross(s, t_); out.append(p + (np.cos(A)[:, None] * s + np.sin(A)[:, None] * u) * r_)
        raw(l, m, np.vstack(out), [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))])
    def ball(l, r, c, m, k=(1, 1, 1), sg=10, rg=7): raw(l, m, [(c[0] + math.cos(a) * math.sin(b) * r * k[0], c[1] + math.sin(a) * math.sin(b) * r * k[1], c[2] + math.cos(b) * r * k[2]) for b in np.linspace(.02, math.pi - .02, rg) for a in np.linspace(0, 2 * math.pi, sg, endpoint=False)], [((j + 1) * sg + i, (j + 1) * sg + (i + 1) % sg, j * sg + (i + 1) % sg, j * sg + i) for j in range(rg - 1) for i in range(sg)])
    def loop(l, r, t, c, m, n=12, seg=4): rod(l, [(c[0] + math.cos(a) * r, c[1], c[2] + math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, n + 1)], t, m, seg)
    def leaves(l, blobs, n, mats, s=.05, seed=1):
        """Clouds of small leaves, in as many materials as given."""
        r = np.random.default_rng(seed); k = len(mats)
        for j, m in enumerate(mats):
            P = []
            for (cx, cy, cz, rx, ry, rz) in blobs: d = r.normal(size=(n // k, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; P.append(d * (r.random((n // k, 1)) ** .45) * (rx, ry, rz) + (cx, cy, cz))
            P = np.vstack(P); u = r.normal(size=P.shape); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(u, r.normal(size=P.shape)); v /= np.linalg.norm(v, axis=1)[:, None]; z = s * r.uniform(.6, 1.2, (len(P), 1)); Q = np.stack([P - u * z, P + v * z * .6, P + u * z, P - v * z * .6], 1).reshape(-1, 3); add(l, setm(from_data('lf', Q, np.arange(len(Q)).reshape(-1, 4), False), m))
    leaf = [pm('lf%d' % i, c, .7) for i, c in enumerate(('#3c5234', '#2c4028', '#4c6038'))]; flo = [pm('fl' + c, c, .7) for c in ('#8a3a40', '#a8707a', '#b0a294')]; blos = [pm('bl%d' % i, c, .75) for i, c in enumerate(('#a87a84', '#8c5c68', '#b8949a', '#4a5638'))]

    def bistro(l, x, y, rz, c='#7a2c30', z=.13):
        """A woven cafe chair facing the camera at rz 0."""
        M = lambda a, b, h: (x + a * math.cos(rz) - b * math.sin(rz), y + a * math.sin(rz) + b * math.cos(rz), z + h); ra = pm('rattan', '#8a6844', .6); wv = pm('weave' + c, c, .6, vary=.6)
        for a, b in ((-.17, -.16), (.17, -.16)): rod(l, [M(a * 1.15, b * 1.15, 0), M(a, b, .45)], .013, ra, 6)
        rod(l, [M(-.20, .22, 0), M(-.19, .17, .45), M(-.19, .22, .72), M(-.12, .25, .90), M(0, .26, .94), M(.12, .25, .90), M(.19, .22, .72), M(.19, .17, .45), M(.20, .22, 0)], .014, ra, 7); rod(l, [M(-.17, -.16, .22), M(.17, -.16, .22)], .008, ra, 5)
        o = sheet('st', 9, 5, lambda u, v: M((u - .5) * .38, (v - .5) * .36, .45 + .015 * abs(u - .5))); add(l, setm(o, wv)); o = sheet('bk', 9, 7, lambda u, v: M((u - .5) * (.37 - .14 * max(0, v - .6) / .4), .19 + .06 * v, .52 + v * .38 * (1 - .25 * abs(2 * u - 1) ** 2))); add(l, setm(o, wv))
    def table(l, x, y, kind=0, z=.13):
        """Marble top, iron foot, and what stands on it."""
        lathe(l, [(.0, .735), (.31, .735), (.315, .745), (.315, .762), (.30, .77), (0, .77)], (x, y, z), marb, 40); add(l, setm(torus('tr', .316, .009, (x, y, z + .752), 40, 6), brass)); lathe(l, [(.20, 0), (.19, .025), (.05, .07), (.028, .14), (.022, .4), (.035, .5), (.022, .55), (.03, .7), (.09, .735)], (x, y, z), iron, 16); t = z + .77
        cup = lambda a, b: (lathe(l, [(0, 0), (.055, .004), (.062, .012)], (x + a, y + b, t), white, 16), lathe(l, [(.0, .012), (.022, .012), (.036, .035), (.038, .065), (.034, .065), (.0, .05)], (x + a, y + b, t), white, 16))
        def wine(a, b, c): lathe(l, [(0, 0), (.032, .003), (.004, .01), (.004, .085), (.026, .11), (.034, .145), (.028, .185)], (x + a, y + b, t), glas, 14); lathe(l, [(0, .1), (.022, .112), (.030, .14), (0, .141)], (x + a, y + b, t), pm('wine' + c, c, .15), 12)
        if kind == 0: cup(-.15, -.05); cup(.14, .06); lathe(l, [(.045, 0), (.05, .1), (.03, .19), (.035, .22)], (x + .02, y - .1, t), glas, 14)
        if kind == 1: wine(-.14, 0, '#5a1420'); wine(.15, -.04, '#5a1420'); lathe(l, [(0, 0), (.037, 0), (.038, .2), (.015, .25), (.014, .31), (0, .31)], (x, y + .1, t), pm('btl', '#16261a', .1), 14)
        if kind == 2: lathe(l, [(.07, 0), (.095, .2), (.1, .21), (.09, .2), (0, .17)], (x - .05, y + .02, t), pm('cool', '#a0a4a8', .25, 1), 20); wine(.15, -.08, '#a88c40'); o = lathe(l, [(0, .15), (.03, .2), (.015, .33), (0, .34)], (x - .06, y + .02, t), pm('btl', '#16261a', .1), 12)
        lathe(l, [(.0, 0), (.035, 0), (.036, .055), (.033, .055)], (x + .03, y - .17, t), pm('vot', '#a8762c', .2, 0, .8), 12); ball(l, .011, (x + .03, y - .17, t + .05), pm('flame', '#ffc070', .4, 0, 9), (1, 1, 1.9)); lamp((x + .03, y - .2, t + .16), 2.2, '#ffb060', .04)
    def post(l, x, y, h=4.1, z=0):
        """Cast-iron lantern of the old kind: fluted foot, slim shaft, four panes."""
        lathe(l, [(.17, 0), (.17, .10), (.13, .14), (.12, .5), (.15, .56), (.10, .62), (.055, .75), (.045, 1.2), (.06, 1.24), (.042, 1.3), (.032, h - .95), (.07, h - .88), (.03, h - .82), (.03, h - .72), (.10, h - .66)], (x, y, z), iron, 16); rod(l, [(x - .28, y, z + h - 1.05), (x + .28, y, z + h - 1.05)], .013, iron, 6); a, b, z0, z1 = .11, .20, z + h - .66, z + h - .18
        [rod(l, [(x + s * a, y + q * a, z0), (x + s * b, y + q * b, z1)], .011, iron, 5) for s in (-1, 1) for q in (-1, 1)]; lathe(l, [(.30, 0), (.27, .03), (.13, .17), (.10, .22), (.03, .24), (.03, .30), (.0, .33)], (x, y, z1), iron, 4)
        for s, q in ((0, -1), (-1, 0), (1, 0)): u = (1, 0) if q else (0, 1); add(l, setm(from_data('pn', [(x + s * a - u[0] * a, y + q * a - u[1] * a, z0), (x + s * a + u[0] * a, y + q * a + u[1] * a, z0), (x + s * b + u[0] * b, y + q * b + u[1] * b, z1), (x + s * b - u[0] * b, y + q * b - u[1] * b, z1)], [(0, 1, 2, 3)], False), pm('milk', '#e0a868', .4, 0, .5)))
        ball(l, .055, (x, y - .17, (z0 + z1) / 2), pm('gas', '#ffc888', .4, 0, 9), (1, .6, 1.5)); lamp((x, y - .35, (z0 + z1) / 2 - .05), 95, '#ffbe84', .12)
    def balcony(l, x0, x1, y, z, dep=.32, h=.92):
        """Wrought iron: rails, bars, a scroll in every third field, on a thin stone slab."""
        bx(l, (x1 - x0 + .1, dep + .08, .09), ((x0 + x1) / 2, y - dep / 2, z - .05), trim, bev=.02); f = y - dep; n = max(4, int((x1 - x0) / .105))
        for zz, r in ((.06, .009), (h * .78, .008), (h, .017)): rod(l, [(x0, y, z + zz), (x0, f, z + zz), (x1, f, z + zz), (x1, y, z + zz)], r, iron, 6)
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n; rod(l, [(x, f, z + .06), (x, f, z + h)], .0065, iron, 4)
            if i < n and i % 3 == 1: loop(l, .036, .006, (x + (x1 - x0) / n / 2, f, z + h * .89), iron); loop(l, .045, .006, (x + (x1 - x0) / n / 2, f, z + h * .42), iron)
    def flowers(l, x0, x1, y, z, seed):
        bx(l, (x1 - x0, .17, .15), ((x0 + x1) / 2, y, z), pot, bev=.01); k = max(1, int((x1 - x0) / .3)); B = [(x0 + (i + .5) * (x1 - x0) / k, y - .02, z + .13 + .03 * (i % 2), .2, .12, .13) for i in range(k)]; leaves(l, B, 90, leaf[:2], .035, seed); leaves(l, B, 36, [flo[seed % 3]], .026, seed + 50)
    SH = [pm('sh%d' % i, c, .65, vary=.3) for i, c in enumerate(('#6a7a80', '#8a8678', '#56645c'))]
    def house(l, cx, y, w, h, m, deg=0, shop=None, name=None, col='#1e2c44', awn=None, n=3, g=3.55, roof=2.3, fh=2.85, lit=.34, long_=0, d=3.4, dorm=True, size=.34, idep=2.2, shut=.7, seed=0, stack=1):
        """One town house: painted timber shop front, cut stone above with real window openings, iron balconies, zinc mansard with dormers and chimney stacks. Everything turns about the middle of its front."""
        with turned(l, cx, y, deg):
            x0, x1 = cx - w / 2, cx + w / 2; k = max(1, int((h - g) / fh + .15)); W = [(x0 + (i + .5) * w / n, g + 1.36 + j * fh, min(1.0, w / n * .46), 2.1 - .12 * j) for j in range(k) for i in range(n)]; wall(l, x0, x1, g, h, y, .3, m, W); bx(l, (w - .02, d - .34, h - g), (cx, y + .34 + (d - .34) / 2, (h + g) / 2), m)
            for j in range(k): bx(l, (w + .1, .42, .15), (cx, y, g + j * fh), trim, bev=.03)
            for z in np.arange(g + .5, h - .3, .48):                            # courses of cut stone: thin shadow lines between the windows
                X = [x0] + [v for a, zz, b, c in W if abs(z - zz) < c / 2 + .1 for v in (a - b / 2 - .14, a + b / 2 + .14)] + [x1]; [qb(l, (b - a, .012, .014), ((a + b) / 2, y - .002, z), joint) for a, b in zip(X[::2], X[1::2]) if b - a > .1]
            bx(l, (w + .12, .62, .16), (cx, y - .06, h - .02), trim, bev=.04); bx(l, (w + .04, .4, .14), (cx, y - .02, h - .17), trim, bev=.03); [qb(l, (.11, .2, .12), (x0 + (i + .5) * w / int(w / .3), y - .19, h - .17), trim) for i in range(int(w / .3))]
            for i, (a, z, b, c) in enumerate(W):
                flatwin(l, a, y + .05, z, b, c, lit, joinery); [qb(l, (b, .05, .035), (a, y + .05, z + q * c), joinery) for q in (-.14, .18)]; qb(l, (.07, .06, c), (a, y + .05, z), joinery)
                [bx(l, (.13, .10, c + .1), (a + s * (b / 2 + .065), y - .03, z), trim, bev=.015) for s in (-1, 1)]; bx(l, (b + .4, .16, .17), (a, y - .05, z + c / 2 + .10), trim, bev=.03); bx(l, (.2, .2, .24), (a, y - .06, z + c / 2 + .09), trim, bev=.03)
                if R.random() < shut:
                    for s in (-1, 1):
                        sw = min(b / 2, (w / n - b) / 2 - .17); o = bx(l, (sw, .045, c - .04), (a + s * (b / 2 + .15 + sw / 2), y - .07, z), SH[seed % 3], bev=.006); [qb(l, (sw * .8, .02, .018), (a + s * (b / 2 + .15 + sw / 2), y - .098, z - c / 2 + .14 + q * .085), pm('shl%d' % (seed % 3), ('#4c5a60', '#6a675c', '#3e4a44')[seed % 3], .7)) for q in range(int((c - .2) / .085))]
                j = i // n
                if not (long_ and j == 0): balcony(l, a - b / 2 - .08, a + b / 2 + .08, y, z - c / 2 + .02, .16, .8)
                if R.random() < .42: flowers(l, a - b / 2, a + b / 2, y - (.16 if not (long_ and j == 0) else .46) - .02, z - c / 2 + .14, i + seed * 7)
            if long_: balcony(l, x0 + .25, x1 - .25, y, g + .31, .62, .95); [bx(l, (.14, .5, .3), (x0 + .5 + i * (w - 1) / n, y - .22, g + .1), trim, bev=.04) for i in range(n + 1)]
            # roof: a steep zinc front with standing seams, dormers, party walls, chimneys
            y1, z0, z1 = y + .95, h + .06, h + roof; add(l, setm(from_data('mans', [(x0, y - .12, z0), (x1, y - .12, z0), (x1, y1, z1), (x0, y1, z1), (x1, y + d, z1 + .25), (x0, y + d, z1 + .25)], [(0, 1, 2, 3), (3, 2, 4, 5)], False), zinc)); [rod(l, [(x0 + (i + .5) * w / int(w / .55), y - .14, z0), (x0 + (i + .5) * w / int(w / .55), y1 - .02, z1)], .016, zinc, 4) for i in range(int(w / .55))]; rod(l, [(x0, y1, z1), (x1, y1, z1)], .05, zinc, 8)
            if dorm:
                for i in range(n):
                    a = x0 + (i + .5) * w / n; bx(l, (.98, 1.1, 1.5), (a, y + .55, h + .92), trim, bev=.03); bx(l, (1.14, 1.2, .1), (a, y + .5, h + 1.70), zinc, bev=.03); [bx(l, (.11, .1, 1.35), (a + s * .36, y - .03, h + .9), trim, bev=.015) for s in (-1, 1)]; on = R.random() < lit; bx(l, (.62, .04, 1.16), (a, y - .01, h + .92), pm('dorm1', '#a87c50', .4, 0, .35) if on else pm('dorm0', '#10141c', .12), bev=0); [qb(l, (.62, .04, .03), (a, y - .04, h + .92 + q), joinery) for q in (-.2, .2)]; qb(l, (.04, .04, 1.16), (a, y - .04, h + .92), joinery)
            for s in ((-1, 1) if stack else ()):
                X = cx + s * (w / 2 - .17); bx(l, (.34, d - .2, roof + .5), (X, y + d / 2 + .2, h + roof / 2 + .25), old, bev=.02)
                if stack == 1 and s < 0: continue
                bx(l, (.5, 1.5, 1.0), (X, y + 1.5, z1 + .75), pm('brk', '#7a5a4c', .9, vary=.5), bev=.02); bx(l, (.58, 1.6, .1), (X, y + 1.5, z1 + 1.28), trim, bev=.02); [lathe(l, [(.10, 0), (.085, .3), (.11, .32), (.1, .36), (.07, .36)], (X, y + 1.0 + q * .33, z1 + 1.32), pot, 12) for q in range(4)]
            x = x0 + .14; rod(l, [(x, y - .1, .1), (x, y - .1, h - .25)], .05, pm('pipe', '#5a6068', .5, .5), 8); [qb(l, (.16, .11, .045), (x, y - .09, z), iron) for z in np.arange(.9, h, 1.5)]
            if not shop:                                                       # plain ground floor: stone, a door, a barred window
                H_ = [(x0 + (i + .5) * w / n, 1.25 if i % 2 else 1.85, .95, 2.5 if i % 2 else 1.3) for i in range(n)]; wall(l, x0, x1, 0, g, y, .3, m, H_); [qb(l, (w, .012, .016), (cx, y - .002, z), joint) for z in (.5, 3.0)]
                for i, (a, z, b, c) in enumerate(H_):
                    if i % 2: bx(l, (b, .06, c), (a, y + .16, z), pm('door%d' % (i + seed), ('#33463c', '#4a2a2c', '#2c3a50')[(i + seed) % 3], .4, vary=.3), bev=.01); [bx(l, (.3, .03, .8), (a + s * .22, y + .12, z + q), pm('door%d' % (i + seed), '#333333'), bev=.015) for s in (-1, 1) for q in (-.6, .45)]
                    else: flatwin(l, a, y + .05, z, b, c, lit, joinery)
                return
            p1, p2 = pm('pt' + col, col, .32, 0, 0, .35, .3), pm('ptd' + col, '#%02x%02x%02x' % tuple(int(int(col[i:i + 2], 16) * .6) for i in (1, 3, 5)), .4); iw = w - .5; bw = iw / max(2, round(iw / 1.15)); kb = max(2, round(iw / 1.15)); dr = kb // 2 if kb > 2 else 0
            for s in (-1, 1): bx(l, (.25, .5, g - .1), (cx + s * (w / 2 - .125), y + .2, (g - .1) / 2), trim, bev=.02); bx(l, (.2, .16, 2.85), (cx + s * (iw / 2 - .06), y - .05, 1.5), p1, bev=.015); bx(l, (.10, .03, 2.2), (cx + s * (iw / 2 - .06), y - .13, 1.55), p2, bev=.01); bx(l, (.24, .2, .22), (cx + s * (iw / 2 - .06), y - .05, .2), p1, bev=.02)
            interior(l, cx, y + .14, iw - .2, 2.7, idep, shop, z=.12, light=2.6)
            bx(l, (iw + .1, .2, .62), (cx, y - .04, 3.16), p1, bev=.015); bx(l, (iw + .2, .34, .09), (cx, y - .08, 3.50), p1, bev=.025); bx(l, (iw + .1, .26, .06), (cx, y - .06, 2.86), p1, bev=.02)
            if name: text(l, name, (cx, y - .145, 3.16), size, gilt, depth=.012, font='PlayfairDisplaySC-Bold.ttf'); [qb(l, (iw - .3, .012, .012), (cx, y - .146, z), gilt) for z in (2.95, 3.38)]
            for i in range(kb):
                a = cx - iw / 2 + (i + .5) * bw; door = i == dr
                if not door: bx(l, (bw - .04, .14, .56), (a, y + .05, .38), p1, bev=.01); bx(l, (bw - .3, .03, .32), (a, y - .03, .40), p2, bev=.012)
                else: bx(l, (bw - .1, .05, .72), (a, y + .12, .5), p1, bev=.01); bx(l, (bw - .4, .03, .46), (a, y + .08, .5), p2, bev=.012); rod(l, [(a - bw / 2 + .18, y + .04, 1.05), (a - bw / 2 + .18, y + .04, 1.4)], .013, brass, 6); bx(l, (bw, .5, .12), (a, y - .1, .06), trim, bev=.02)
                [qb(l, (.06, .1, 2.7), (a + s * bw / 2, y + .06, 1.5), p1) for s in (-1, 1)]; [qb(l, (bw, .09, .055), (a, y + .06, z), p1) for z in (2.2, 2.8)]
            lamp((cx, y - .9, 2.3), 48, '#ffc080', .15)
            if awn:
                wl = 'awn' if l == 'shop' else l
                a0, a1, N_ = cx - iw / 2 - .05, cx + iw / 2 + .05, max(6, int(iw / .34)); N_ += 1 - N_ % 2
                for i in range(N_):
                    u0, u1 = a0 + (a1 - a0) * i / N_, a0 + (a1 - a0) * (i + 1) / N_; F = lambda u, t: (u, y - .2 - 1.15 * t, 2.84 - .46 * t - .05 * math.sin(math.pi * t)); mt = pm('aw' + awn[i % 2], awn[i % 2], .85, vary=.4); o = sheet('aw', 2, 7, lambda a, b: F(u0 + (u1 - u0) * a, b)); add(wl, setm(o, mt)); um = (u0 + u1) / 2
                    o = from_data('va', [(u0, y - 1.355, 2.38), (u1, y - 1.355, 2.38), (u1, y - 1.36, 2.2), (um + (u1 - um) * .6, y - 1.36, 2.15), (um, y - 1.36, 2.13), (um - (u1 - um) * .6, y - 1.36, 2.15), (u0, y - 1.36, 2.2)], [(0, 1, 2, 3, 4, 5, 6)], False); add(wl, setm(o, mt))
                [rod(wl, [(x, y - .02, 2.2), (x, y - 1.33, 2.37)], .012, iron, 5) for x in (a0 + .04, a1 - .04)]
            x = cx + w / 2 - .2                                                 # bracket lamp: washes the stone beside the shop
            rod(l, [(x, y, g + .55), (x, y - .25, g + .72), (x, y - .42, g + .6)], .014, iron, 6); lathe(l, [(.02, .1), (.12, 0), (.11, 0), (.0, .08)], (x, y - .42, g + .48), iron, 14); ball(l, .038, (x, y - .42, g + .49), pm('wl', '#ffc98c', .4, 0, 6)); lamp((x, y - .5, g + .42), 20, '#ffbe84', .06)

    burg, navy, moss, plum = '#4c1a22', '#1c2a44', '#22382e', '#3a2a3c'; AWB, AWN, AWG = ('#6a2a2e', '#8a7f6c'), ('#2c3c58', '#8a7f6c'), ('#2e4a3c', '#867d6c')
    # left: the cafe, its corner cut, the wall running back along the street; beyond it a taller house that comes towards us
    house('shop', -8.0, 11.2, 7.0, 6.5, stone[0], 0, 'cafe', 'CAFÉ DU MISTRAL', burg, AWB, n=4, long_=1, lit=.4, size=.40, idep=2.6, stack=0)
    house('shop', -3.5, 12.2, 2.83, 6.5, stone[0], 45, 'cafe', 'CAFÉ', burg, None, n=1, lit=.4, size=.36, idep=1.3, d=2.2, long_=1, stack=0, seed=1)
    house('shop', -2.5, 15.3, 4.2, 6.5, stone[0], 90, None, None, n=2, lit=.4, d=2.4, seed=1, stack=1)
    for x in (-10.2, -8.7, -7.2): bx('shop', (1.3, .05, 1.25), (x, 13.6, 2.05), brass, bev=.02); bx('shop', (1.2, .05, 1.15), (x, 13.58, 2.05), pm('mirror', '#8a8272', .34, 1))                     # mirrors and bottles behind the bar
    for i in range(44): x = -10.85 + i * .099; lathe('shop', [(0, 0), (.032, .004), (.033, .17), (.012, .22), (.011, .28), (0, .285)], (x, 13.45 - .05 * (i % 2), 1.40), pm('btl%d' % (i * 7 % 4), ('#1c3422', '#6a3a14', '#5a5444', '#3a1418')[i * 7 % 4], .12), 8)
    bx('shop', (4.6, .2, .03), (-8.7, 13.42, 1.385), wood); rod('shop', [(-10.9, 12.55, 1.24), (-6.6, 12.55, 1.24)], .015, brass, 6)
    for x, r, k in ((-10.3, .5, 3), (-7.2, -.4, 4), (-5.6, .2, 11)): figure('shop', x, 12.6, .13, rz=r, seed=k)
    with turned('shop', -11.5, 11.2, 14), turned('awn', -11.5, 11.2, 14): house('shop', -14.3, 11.2, 5.6, 9.4, stone[1], 0, 'florist', 'FROMAGES', navy, AWN, n=3, seed=2, stack=2, size=.34)
    # right: bookshop on the corner, florist, bakery; the row comes a little towards us
    with turned('shop', 7, 11.6, -9), turned('awn', 7, 11.6, -9):
        house('shop', 6.0, 12.6, 2.83, 6.35, old, -45, 'library', 'LIVRES', moss, None, n=1, d=2., idep=1.3, size=.32, stack=0, seed=5)
        house('shop', 9.6, 11.6, 5.2, 6.35, stone[3], 0, 'library', 'LE PETIT MODÈLE', moss, AWG, n=3, size=.34, seed=5, stack=1)
        house('shop', 14.9, 11.6, 5.4, 9.3, stone[2], 0, 'noodle', 'TOKENS & FILS', plum, AWB, n=3, size=.36, seed=3, stack=2)
        house('shop', 5.0, 16.4, 5.4, 6.35, old, -90, None, None, n=3, d=2.2, seed=5, stack=1)
    # the street: bends to the right, uphill, every front a little more turned to us
    house('side', -2.3, 20.6, 6.0, 7.4, stone[2], 86, None, None, n=3, seed=0, d=3, roof=2.0); house('side', -1.7, 26.4, 5.6, 6.3, stone[3], 82, 'cafe', None, moss, AWG, n=3, seed=2, d=3)
    house('side', 6.6, 23.0, 6.5, 7.8, stone[1], -88, 'noodle', None, navy, AWN, n=3, seed=1, d=3)
    house('end', -.6, 32.4, 6.2, 6.6, stone[0], 72, None, None, n=3, seed=2, d=3, roof=1.9); house('end', 2.9, 38.6, 5.8, 5.9, stone[3], 30, 'florist', None, burg, AWB, n=3, seed=1, d=3, roof=1.7); house('end', 9.6, 38.6, 6.4, 5.6, stone[2], -6, None, None, n=3, seed=5, d=3, stack=1, roof=1.7)
    for x, y, z in ((-.6, 23.2, 4.3), (4.9, 20.6, 4.2), (3.2, 33.5, 4.2)): l = 'side' if y < 28 else 'end'; post(l, x, y, 3.7)
    def gable(xa, xb, y, h, m):                                                 # blind side walls: seen only when the camera stands far to one side
        W = [(a, z, .95, 1.5) for a in np.arange(xa + 1.5, xb - .6, 2.1) for z in (2.0, 5.3)]; wall('side', xa, xb, 0, h, y, .25, m, W); bx('side', (xb - xa, .5, .2), ((xa + xb) / 2, y, h), trim, bev=.04); bx('side', (xb - xa, .36, .14), ((xa + xb) / 2, y, 3.6), trim, bev=.03); [flatwin('side', a, y, z, b, c, .5, joinery) for a, z, b, c in W]; [qb('side', (xb - xa, .012, .014), ((xa + xb) / 2, y - .002, z), joint) for z in np.arange(.5, h - .3, .48)]; lamp((xa + 1.3 if xa > 0 else xb - 1.3, y - 2.6, 4.4), 230, '#f0d0b4', .2).data.use_shadow = False
    gable(7.0, 14.5, 19.5, 7.7, stone[1]); gable(-10.2, -2.75, 17.5, 7.2, stone[2])
    # roofs behind, then the tower, then the far hill
    for i in range(17):
        x = -44 + i * 5.6 + R.uniform(-1, 1); h = R.uniform(5.5, 9.5) if not 0 < x < 14 else R.uniform(4., 5.4); y = 50 + R.uniform(-4, 4); m = R.choice(stone); bx('roofs', (5.7, 5, h), (x, y, h / 2), m); add('roofs', setm(from_data('rf', [(x - 2.9, y - 2.6, h), (x + 2.9, y - 2.6, h), (x + 2.8, y - 1.5, h + 1.8), (x - 2.8, y - 1.5, h + 1.8), (x + 2.8, y + 2, h + 2.2), (x - 2.8, y + 2, h + 2.2)], [(0, 1, 2, 3), (3, 2, 4, 5)], False), zinc))
        for q in range(4): [qb('roofs', (.75, .1, 1.3), (x - 2.1 + q * 1.4, y - 2.52, z), pm('rw1', '#c08a58', .5, 0, .42) if R.random() < .26 else pm('rw0', '#2c3038', .3)) for z in np.arange(1.2, h - .6, 2.1)]
        bx('roofs', (.5, 1.8, 2.0), (x + 2.6, y - .2, h + 2.0), old); [lathe('roofs', [(.13, 0), (.11, .5), (.09, .5)], (x + 2.6, y - .8 + q * .5, h + 3), pot, 8) for q in range(3)]
    tw = pm('tower', '#4a3c38', .7, .2); H_ = 27.5; TX = 7.6; T = lambda z: 6.4 * (1 - z / (H_ + 1.2)) ** 2.05 + .26; A_ = lambda z: V((TX, 78, z))
    for s in (-1, 1):
        for d in (-1, 1):
            Z = np.linspace(0, H_ - 2, 24); rod('tower', [(TX + s * T(z), 78 + d * T(z), z) for z in Z], .17, tw, 5); inn = [z for z in Z if z < 16]; rod('tower', [(TX + s * T(z) * (.5 + .4 * (1 - z / 16) * .2), 78 + d * T(z), z) for z in inn], .11, tw, 4)
        for d in (-1, 1):
            zs = [(H_ - 2) * (i / 26) ** .92 for i in range(27)]
            for a, b in zip(zs, zs[1:]):
                if b < 16: [rod('tower', [(TX + s * T(a) * u, 78 + d * T(a), a), (TX + s * T(b) * v, 78 + d * T(b), b)], .05, tw, 4) for u, v in ((1, .56), (.56, 1))]
                else: rod('tower', [(TX - s * T(a), 78 + d * T(a), a), (TX + s * T(b), 78 + d * T(b), b)], .05, tw, 4)
                rod('tower', [(TX + s * T(b), 78 + d * T(b), b), (TX + s * T(b) * (.56 if b < 16 else -1), 78 + d * T(b), b)], .045, tw, 4)
    for z, k in ((6.0, 1.25), (13.0, 1.35), (24.6, 1.9)): bx('tower', (T(z) * 2 * k, T(z) * 2 * k, .42), (TX, 78, z), tw, bev=.05); bx('tower', (T(z) * 2 * k * 1.06, T(z) * 2 * k * 1.06, .12), (TX, 78, z + .34), tw)
    rod('tower', [(TX + math.cos(a) * 4.3, 78 - T(3.5), 1.3 + math.sin(a) * 4.0) for a in np.linspace(.15, math.pi - .15, 20)], .16, tw, 5); lathe('tower', [(.42, 0), (.42, .7), (.25, 1.0), (.1, 1.2), (.06, 3.2), (0, 3.4)], (TX, 78, H_ - 2.2), tw, 10)
    for i in range(46): x = -84 + i * 3.8 + R.uniform(-1, 1); h = R.uniform(3, 6.5) + 5 * math.exp(-((x + 26) / 20) ** 2); bx('far', (R.uniform(3, 5), 3, h), (x, 92 + R.uniform(-2, 2), h / 2), stone[i % 4])
    for dx, r, z in ((0, 2.5, 13.), (-4, 1.2, 11.5), (4, 1.2, 11.5)): x = -27 + dx; bx('far', (r * 1.9, 3, z), (x, 90, z / 2), stone[0]); lathe('far', [(r, 0), (r * .98, r * .9), (r * .75, r * 1.9), (r * .35, r * 2.6), (r * .12, r * 2.75), (r * .12, r * 3.1), (0, r * 3.3)], (x, 90, z), stone[0], 20)                 # a white church of our own on the far hill
    m, t, b = nt('skyback'); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.010, .01, .045); ns = N('ShaderNodeTexNoise'); ns.inputs['Detail'].default_value = 7; ns.inputs['Scale'].default_value = 2.0; sp = N('ShaderNodeSeparateXYZ'); q = N('ShaderNodeMapRange'); q.inputs['From Min'].default_value = 4; q.inputs['From Max'].default_value = 58; ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = .62; su = N('ShaderNodeMath'); su.operation = 'SUBTRACT'; su.inputs[1].default_value = .30; cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position, e[0].color = .0, (.95, .50, .25, 1); e[1].position, e[1].color = 1., (.060, .066, .135, 1)
    for p, c in ((.27, (.68, .33, .22, 1)), (.52, (.33, .19, .21, 1)), (.76, (.14, .115, .19, 1))): k = e.new(p); k.color = c
    L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], ns.inputs['Vector']); L(g.outputs['Position'], sp.inputs[0]); L(sp.outputs[2], q.inputs['Value']); L(ns.outputs[0], ad.inputs[0]); L(q.outputs[0], ad.inputs[2]); L(ad.outputs[0], su.inputs[0]); L(su.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.45; b.inputs['Base Color'].default_value = (0, 0, 0, 1); o = from_data('sky', [(-220, 130, -5), (220, 130, -5), (220, 130, 140), (-220, 130, 140)], [(0, 1, 2, 3)], False); o.visible_diffuse = False; add('far', setm(o, m))
    for k in range(7): x, z = 9 + k * .9 * (1 if k % 2 else -.8), 8.8 + (k * 37 % 7) * .22; [add('bird', setm(from_data('bd', [(x, 26, z), (x + s * .12, 26.05, z + .05 + .02 * (k % 3)), (x + s * .30, 26, z + .03 + .05 * (k % 3 - 1)), (x + s * .13, 26, z - .03)], [(0, 1, 2, 3)], False), pm('bird', '#2a2a30', .8))) for s in (-1, 1)]; ball('bird', .05, (x, 26, z - .01), pm('bird', '#2a2a30', .8), (.8, 2.2, .8))

    # terrace: second row of tables, chairs of the guests, parasols
    def parasol(x, y, open_=True, c=('#6a2a2e', '#9c907c')):
        rod('ter', [(x, y, .14), (x, y, 2.95 if not open_ else 2.6)], .02, wood, 8); lathe('ter', [(.24, .14), (.24, .2), (.05, .24), (.04, .4)], (x, y, 0), iron, 20)
        if open_:
            for i in range(8): a0, a1 = [(i + e) * math.pi / 4 + .2 for e in (0, 1)]; f = lambda u, v: (x + (math.cos(a0) * (1 - u) + math.cos(a1) * u) * 1.42 * v, y + (math.sin(a0) * (1 - u) + math.sin(a1) * u) * 1.42 * v, 2.57 - .42 * v ** 1.25 - .05 * v * math.sin(math.pi * u)); o = sheet('ps', 7, 7, f); add('ter', setm(o, pm('ps' + c[0], c[0], .85, vary=.4))); o = sheet('pv', 7, 2, lambda u, v: (lambda p: (p[0], p[1], p[2] - v * (.13 + .03 * math.sin(math.pi * u * 3))))(f(u, 1.))); add('ter', setm(o, pm('ps' + c[1], c[1], .85, vary=.4)))
        else: o = sheet('pc', 33, 9, lambda u, v: (x + math.cos(u * 6.283) * (.05 + .10 * v * (1 - .55 * v) * (1.1 + .4 * math.sin(u * 50))), y + math.sin(u * 6.283) * (.05 + .10 * v * (1 - .55 * v) * (1.1 + .4 * math.sin(u * 50))), 2.95 - 1.75 * v)); add('ter', setm(o, pm('ps' + c[0], c[0], .85, vary=.4)))
    lamp((-9.3, 7.2, 2.2), 14, '#ffc080', .3); lamp((-5.5, 8.4, 2.5), 14, '#ffc080', .3); parasol(-9.3, 7.7); parasol(-12.0, 8.3, False); parasol(-4.1, 8.0, False, ('#8c826e', '#6a2a2e'))
    seats = [(-9.45, 6.55, 0), (-6.75, 6.45, 1), (-4.15, 6.6, 2)]
    for x, y, k in seats: table('near', x, y - .25, k); bistro('ter', x - .66, y + .12, 1.25); bistro('ter', x + .66, y + .12, -1.25)
    for x, y, r in ((-8.2, 8.3, .3), (-5.6, 8.6, -.4)): table('ter', x, y, 0); bistro('ter', x - .55, y + .15, .9 + r); bistro('ter', x + .5, y + .25, -.8 + r)
    table('near', 7.35, 6.3, 1); bistro('ter', 6.7, 6.75, 1.1, '#2e4a3c'); bistro('ter', 7.95, 6.7, -1.2, '#2e4a3c')
    # in front of the shops: flower stand, bread crates, a poster column of our own, a bookseller's green box
    for i in range(3): bx('ter', (1.9, .34, .05), (9.0, 9.6 + i * .32, .45 + i * .26), wood, bev=.01)
    for i in range(12): x, j = 8.25 + (i % 4) * .5, i // 4; lathe('ter', [(.10, 0), (.13, .26), (.14, .27), (.12, .25)], (x, 9.6 + j * .32, .48 + j * .26), pm('zn', '#7a8088', .4, .8), 14); leaves('ter', [(x, 9.6 + j * .32, .92 + j * .26, .17, .14, .15)], 60, leaf[:1], .04, i); leaves('ter', [(x, 9.58 + j * .32, .98 + j * .26, .17, .13, .11)], 60, [flo[i % 3]], .034, i + 30)
    X, Y = 9.9, 7.7; lathe('ter', [(.66, .13), (.66, .3), (.60, .34), (.58, .7), (.56, .74), (.56, 2.72), (.62, 2.76), (.62, 2.84)], (X, Y, 0), green, 12); lathe('ter', [(.86, 2.84), (.84, 2.96), (.66, 3.06), (.60, 3.14), (.58, 3.3), (.42, 3.55), (.16, 3.72), (.06, 3.76), (.05, 3.9), (.08, 3.95), (.0, 4.1)], (X, Y, 0), green, 24); [lathe('ter', [(.0, 0), (.045, .02), (.05, .1), (0, .16)], (X + math.cos(a) * .8, Y + math.sin(a) * .8, 2.94), green, 8) for a in np.linspace(0, 6.283, 13)[:-1]]
    def poster(a, w, z0, z1, back, lines):
        r = .568; f = lambda u, v: (X + math.sin(a + (u - .5) * w / r) * r, Y - math.cos(a + (u - .5) * w / r) * r, z0 + (z1 - z0) * v); add('ter', setm(sheet('po', 13, 2, f), pm('po' + back, back, .75, vary=.4)))
        for s, z, sz, c, fo in lines: o = text('ter', s, (0, 0, z), sz, pm('pt' + c, c, .7), depth=0, font=fo); p = co(o); th = a + p[:, 0] / r; set_co(o, np.stack([X + np.sin(th) * (r + .006), Y - np.cos(th) * (r + .006), p[:, 2]], 1))
    O_, B_, P_ = 'Oswald.ttf', 'BebasNeue-Regular.ttf', 'PlayfairDisplaySC-Bold.ttf'; poster(-.95, .62, 1.0, 2.5, '#8c6a3a', [('BAL', 2.2, .30, '#2a1a20', P_), ('DES', 1.9, .16, '#2a1a20', P_), ('BOTS', 1.6, .24, '#5a1c20', P_), ('samedi', 1.2, .11, '#2a1a20', P_)]); poster(.22, .62, .9, 2.55, '#24384a', [('GRAND', 2.25, .2, '#a89a80', B_), ('TOURNOI', 2.0, .185, '#a89a80', B_), ('5', 1.55, .5, '#a0523a', B_), ('SEPT', 1.12, .18, '#a89a80', B_)]); poster(1.35, .6, 1., 2.4, '#5a2a30', [('OPÉRA', 2.1, .2, '#b0a48c', P_), ('0/1', 1.6, .3, '#b0a48c', P_)])
    lamp((X - .5, Y - 1.1, 2.9), 12, '#ffcf9a', .1)
    X2, Y2 = -12.9, 6.5; bx('ter', (2.1, .7, .55), (X2, Y2, 1.1), green, bev=.02); bx('ter', (2.14, .06, .62), (X2, Y2 + .42, 1.72), green, (-.35, 0, 0), .015); [bx('ter', (.07, .07, .85), (X2 + s * .95, Y2 + q * .26, .5), iron) for s in (-1, 1) for q in (-1, 1)]; books('ter', X2 - .98, X2 + .98, 1.38, Y2 + .2, .22, .30, [pm('bq%d' % i, c, .7) for i, c in enumerate(('#6a2a2a', '#2c4058', '#8a7a58', '#3c5040', '#9a8e78'))]); [bx('ter', (.3, .015, .42), (X2 - .7 + i * .48, Y2 - .36, 1.1), pm('pr%d' % i, c, .8), bev=0) for i, c in enumerate(('#8c8068', '#6a4a3c', '#54686c', '#8a7048'))]

    # front row: kerb, hedge boxes, bollards and a chain, lamps, bicycle, menu board, fountain, trees
    bx('near', (40, .3, .15), (-21.55, 4.55, .055), kerb, bev=.02); bx('near', (40, .3, .15), (24.15, 4.55, .055), kerb, bev=.02); [qb('near', (.008, .31, .155), (x, 4.55, .055), joint) for x in np.arange(-14.5, 15, 1.03) if not -1.6 < x < 4.2]
    for x, w in ((-10.9, 1.5), (-8.05, 1.3), (-5.45, 1.1)):
        bx('near', (w, .42, .46), (x, 5.45, .36), pm('box', '#2a3a34', .5, .1, vary=.3), bev=.02); [bx('near', (.05, .46, .5), (x + s * w / 2, 5.45, .38), pm('boxd', '#1c2824', .5), bev=.01) for s in (-1, 1)]; B = [(x - w / 2 + (i + .5) * w / 5, 5.45, .76, w / 7, .17, .17) for i in range(5)]; leaves('near', B, 520, leaf, .030, int(-x)); leaves('near', B, 26, [flo[1]], .024, int(-x) + 9)
    B = [x for x in (-12.4, -10.1, -7.8, -5.5, -3.75, 5.6, 7.9, 10.2, 12.5)]; [lathe('near', [(.075, .12), (.075, .2), (.05, .24), (.045, .78), (.06, .81), (.045, .84), (.062, .92), (.04, .99), (0, 1.0)], (x, 4.85, 0), iron, 14) for x in B]
    for a, b_ in zip(B, B[1:]): (b_ - a < 3) and rod('near', [(a + (b_ - a) * t, 4.85, .80 - .22 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 15)], .012, iron, 5)
    for x, y in ((-2.35, 5.0), (4.95, 5.0), (-13.1, 5.0), (13.4, 5.)): post('near', x, y, 4.1, .12)
    put('near', 'standing_chalkboard_01', (-3.02, 5.35, .13), 1.05, .35)
    with turned('near', -3.02, 5.35, 20): [text('near', s_, (-3.02, 5.35 - .235 + (z - .55) * .30, z), sz, pm('chalk', '#c0bcb0', .9), rot=(math.pi / 2 - .29, 0, 0), depth=0, font='PermanentMarker-Regular.ttf') for s_, z, sz in (('plat du jour', .98, .085), ('soupe 7', .84, .07), ('tarte 5', .73, .07), ('vin 4', .62, .07))]
    def bike(x, y, c, tilt=.10):
        Q = lambda a, h: (x + a, y + h * tilt, .13 + h); fr = pm('bk' + c, c, .3, .3, coat=.5); blk = pm('blk', '#141416', .6)
        for a in (-.52, .52): o = add('near', setm(torus('wh', .33, .016, (0, 0, 0), 40, 8, rot=(math.pi / 2, 0, 0)), blk)); o.matrix_world = Matrix.Translation(Q(a, .345)) @ Matrix.Rotation(-tilt, 4, 'X'); [rod('near', [Q(a + math.cos(t) * .31, .345 + math.sin(t) * .31), Q(a - math.cos(t) * .31, .345 - math.sin(t) * .31)], .0022, pm('spk', '#9a9ca0', .3, .9), 3) for t in np.linspace(0, math.pi, 10)[:-1]]
        for a, b in (((-.52, .345), (-.10, .30)), ((-.10, .30), (-.20, .80)), ((-.52, .345), (-.19, .74)), ((-.10, .30), (.36, .72)), ((-.19, .74), (.34, .80)), ((.33, .88), (.40, .64)), ((.40, .64), (.52, .345))): rod('near', [Q(*a), Q(*b)], .014, fr, 7)
        rod('near', [Q(-.20, .80), Q(-.22, .90)], .011, brass, 6); bx('near', (.25, .13, .06), Q(-.23, .93), pm('sad', '#4a2c1c', .5), bev=.025); rod('near', [Q(.33, .88), Q(.32, .98)], .011, brass, 6); [rod('near', [(x + .32, y + .098 + s * .02, 1.11), (x + .36, y + .098 + s * .20, 1.13), (x + .24, y + .098 + s * .25, 1.12)], .011, blk, 6) for s in (-1, 1)]; add('near', setm(torus('cr', .09, .008, Q(-.10, .30), 24, 6, rot=(math.pi / 2, 0, 0)), brass)); bx('near', (.30, .30, .22), (x + .52, y + .09, .99), pm('bask', '#7a5a38', .8, vary=.6), bev=.03); leaves('near', [(x + .52, y + .07, 1.16, .17, .14, .11)], 110, [leaf[0], flo[2]], .035, 5)
    bike(8.9, 5.2, '#3c5a58')
    X, Y = 6.35, 5.35; lathe('near', [(.36, .12), (.36, .2), (.28, .24), (.26, .55), (.30, .6), (.42, .74), (.43, .80), (.38, .80), (.2, .74), (0, .73)], (X, Y, 0), green, 8); [lathe('near', [(.04, .78), (.03, .86), (.028, 1.5), (.045, 1.58)], (X + math.cos(a) * .2, Y + math.sin(a) * .2, 0), green, 10) for a in np.linspace(.78, 7.06, 5)[:-1]]; lathe('near', [(.32, 1.58), (.33, 1.66), (.25, 1.74), (.24, 1.84), (.14, 2.02), (.05, 2.10), (.05, 2.2), (.07, 2.25), (0, 2.36)], (X, Y, 0), green, 16); rod('near', [(X, Y, 1.58), (X, Y, .76)], .008, pm('water', '#a8b4b8', .1), 6)                         # a drinking fountain of our own design
    for x, s in ((-10.6, 1), (12.0, -1)):                                        # two blossoming trees, one on each side
        y = 6.2; bark = grime(pm('bark', '#3a302a', .9, vary=.6), .5); P0 = V((x, y, .05)); rod('tree', [(x, y, .05), (x + .02, y, .4), (x - .05 * s, y, 1.4), (x + .05 * s, y, 2.5), (x + .12 * s, y, 3.2)], [.17, .12, .105, .095, .08], bark, 12); r = random.Random(3 + s); C = []
        for i in range(9): a = i * 2.4; ln = r.uniform(.9, 1.7); e = V((x + .1 * s + math.cos(a) * ln, y + math.sin(a) * ln * .6, 3.5 + r.uniform(.1, 1.7))); rod('tree', [(x + .08 * s, y, 2.6 + i * .07), (x + .1 * s + math.cos(a) * ln * .5, y + math.sin(a) * ln * .3, 3.1 + i * .06), tuple(e)], [.05, .035, .012], bark, 7); C.append((e.x, e.y, e.z + .1, r.uniform(.5, .8), r.uniform(.45, .7), r.uniform(.32, .5)))
        leaves('tree', C, 760, blos, .052, 7 + s)
    def bulbs(a, b, sag, n):
        P = [V(a).lerp(V(b), t) - V((0, 0, sag * 4 * t * (1 - t))) for t in np.linspace(0, 1, n)]; rod('tree', P, .012, iron, 4); [(ball('tree', .036, (p.x, p.y, p.z - .07), pm('bulb', '#ffc078', .4, 0, 3.4), (1, 1, 1.25)), rod('tree', [p, p - V((0, 0, .04))], .012, iron, 5)) for p in P[1:-1]]
    bulbs((-10.5, 6.2, 4.6), (-2.35, 6.0, 4.5), .62, 20); bulbs((-2.35, 6.0, 4.5), (4.95, 6.0, 4.5), .55, 17); bulbs((4.95, 6.0, 4.5), (11.9, 6.2, 4.7), .5, 16)
    for x in (-9, -5, -1, 3, 7): lamp((x, 6.3, 3.9), 9, '#ffc080', .6)

    # people: guests at the tables, a waiter, couples, neighbours at the shops
    c = Cast('evening', 10, seed=5); sit = {'drop': .44, 'thigh.L': (.16, -1, -.06), 'thigh.R': (-.16, -1, -.02), 'shin.L': (.02, .06, -1), 'shin.R': (-.02, -.1, -1)}; S_ = dict(act='work', pose=sit); [q.update(u) for q, u in zip(c, (
        dict(act='work', kit='shirt', sex='male', do='quiff', hat=None, top='#a8a49a', low='#17181c', print=None, beard=.35, skin='#c68f6c', yaw=.3), dict(act='fold', kit='jacket', sex='male', top='#232e48', do='short', hat=None, yaw=-.3), dict(act='phone', kit='coat', sex='female', top='#8a6c48', do='bob', hat=None, beard=0, yaw=.25),
        dict(act='hips', kit='skirt', sex='female', top='#5a222c', do='long', hat=None, beard=0), dict(act='pocket', kit='coat', sex='male', top='#3c3f46', hat='beanie', trim='#4a2a2c', beard=.85), dict(act='clap', kit='knit', sex='female', top='#9a907c', do='bun', hat=None, beard=0, print='stripe'),
        dict(S_, kit='jacket', sex='male', top='#2a3448', do='short', hat=None, cheer='clap', yaw=.95), dict(S_, act='phone', kit='coat', sex='female', top='#8c7048', do='long', hat=None, beard=0, cheer='phone', yaw=.9), dict(S_, kit='knit', sex='male', top='#5a2a30', do='afro', hat=None, cheer='fists', yaw=.75), dict(S_, kit='jacket', sex='female', top='#7a7468', do='bob', hat=None, beard=0, cheer='clap', yaw=.85)))]
    up = list(range(6)); pl = crowd(key, c, [(-10.5, -2.6, 8.9, .13, 7, dict(rows=up)), (-1.2, .2, 9.6, 0, 2, dict(rows=[1, 2, 4])), (8.9, 13, 6.6, .13, 5, dict(rows=up)), (5.6, 13, 8.6, .13, 5, dict(rows=up))], lite=14, mid=.6, lum=.060, cap=70)
    for (x, y, k), (a, b_) in zip(seats + [(7.33, 6.6, 0)], ((6, 7), (8, 9), (9, 6), (8, 7))): pl[:0] = [[round(x - .62, 2), y + .05, .13, 1., a, 1, .95, 0], [round(x + .62, 2), y + .05, .13, .98, b_, -1, 1.02, 0]]
    # end walls: park railings on a low stone wall, with a box of flowers
    def own(fn, *a, **k): flush(); n = len(LAY.get('_w', [])); fn('_w', *a, **k); flush(); o = LAY['_w'][n:]; del LAY['_w'][n:]; return o
    st = grime(tx('beige_wall_001', 2.4, '#b4a898'), .6); X = WALL_X
    for a, b_, p in ((-3.2, -.8, 'fixed'), (-.8, .8, 'mid'), (.8, 2.9, 'fixed'), (2.9, 5., 'fixed')):
        cc, ln = (a + b_) / 2, b_ - a; wall_add(own(bx, (.34, ln - .01, .40), (-X - .2, cc, .20), st), 'fixed'); wall_add(own(bx, (.42, ln - .01, .09), (-X - .2, cc, .445), st), p)
        n = round(ln / .3); [wall_add(own(rod, [(-X - .2, a + (i + .5) * ln / n, .47), (-X - .2, a + (i + .5) * ln / n, 1.55)], .014, green, 3), p) for i in range(n)]; [wall_add(own(rod, [(-X - .2, a, z), (-X - .2, b_, z)], .018, green, 4), p) for z in (.58, 1.38)]; [wall_add(own(lathe, [(.03, 0), (0, .12)], (-X - .2, a + (i + .5) * ln / n, 1.54), green, 3), p) for i in range(n)]
    for y in (-3.1, -.86, .86, 2.9, 4.9): wall_add(own(bx, (.46, .34, 1.35), (-X - .2, y, .675), st, bev=.03), 'fixed'); wall_add(own(bx, (.56, .44, .12), (-X - .2, y, 1.40), st), 'fixed'); wall_add(setm(from_data('cap', [(-X + .06, y - .2, 1.46), (-X + .06, y + .2, 1.46), (-X - .46, y + .2, 1.46), (-X - .46, y - .2, 1.46), (-X - .2, y, 1.64)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], False), st), 'fixed')
    r = random.Random(5); wall_add([setm(sphere('rk', r.uniform(.07, .16), (-X - r.uniform(.05, .5), r.uniform(-.7, .7), r.uniform(.05, .16)), 6, 4, (1, 1.3, .8)), st) for q in range(6)], 'broken'); wall_add([o for k in range(6) for o in own(rod, [(-X - .2, -.6 + k * .24, .47), (-X - .26 - .1 * (k % 2), -.6 + k * .24, .75), (-X - .2 - r.uniform(.2, .5), -.6 + k * .24 + r.uniform(-.2, .2), .9 + r.uniform(0, .2))], .012, green, 4)], 'broken'); shards('stone', ('#b4a898', '#8a7e70', '#1e352c'), 24)
    air(-6.2, 10.2, 2.9, 1.2, 2.2, 'steam', '#c8b4a8', .07); air(1.4, 24, 0, 7, 1.6, 'mist', '#c8a89c', .07); air(0, 10.4, 0, 30, .7, 'mist', '#b8a098', .05)
    for x, y, k in seats[:2]: live('near', x + .03, y - .42, .96, .16, .2, 'flame')
    live('near', -2.35, 4.9, 3.8, .7, .7, 'breathe', .7, amt=.08)
    sky('belfast_sunset_puresky', .62, 2.6, tint=(.72, .80, 1.10)); sun(key, 1.0, '#ffe2c4', size=.5); lamp((-9, -6, 9), 460, '#b4c0ec', 6, 'AREA', (-2, 7, 1)); lamp((9, -5, 8), 480, '#e8dce4', 6, 'AREA', (2, 7, 1)); lamp((3, 30, 26), 4200, '#ffb890', 10, 'AREA', (2, 20, 2)); lamp((3, 66, 40), 30000, '#ffb088', 20, 'AREA', (0, 48, 4))
    return dict(far=dict(y=92, soft=1.6, w=1500), tower=dict(y=78, soft=.9, w=1500), roofs=dict(y=49, soft=1., w=1500, q=62), end=dict(y=35, w=1700, q=64), bird=dict(y=26, w=1500, q=60, move=dict(mode='pass', x0=-34, x1=26, every=34, dur=16)), side=dict(y=20, q=66, soft=.5), shop=dict(y=11.8, q=74, soft=.3), awn=dict(y=10.3, w=2300, q=68, sway=(.015, 1.8, 1.2, 2.4)), ter=dict(y=7.8, w=2400, q=70), tree=dict(y=6.2, w=2400, q=64, sway=(.035, 1.1, 2.4, 5.)), near=dict(y=5.2, w=2700, q=74, hi=.44), ground=0)

def core_space(W=2400, L=4., cx=5., cz=18., rs=2.3):
    """The sky of the core: a black hole with its thin disc, traced ray by ray through bent space (Schwarzschild, rs = 1), over dust and stars. Linear picture of the plane x -78..78, z -26..66, top row first. L = light of the disc at its inner edge."""
    from scipy.ndimage import map_coordinates
    H = int(W * 92 / 156); S = 2; x, y = [((np.arange(n * S) + .5) / (n * S)) for n in (W, H)]; X, Y = np.meshgrid((x * 156 - 78 - cx) / rs, (66 - y * 92 - cz) / rs); sh = X.shape; X, Y = X.ravel(), Y.ravel(); b = np.hypot(X, Y) + 1e-6; k = np.maximum(0, 1 - 24 / b ** 2); SX, SY = X * k, Y * k; seen = np.ones(len(X)); col = np.zeros((len(X), 3)); ro, el = math.radians(-13), math.radians(7.5); n = np.array([-math.sin(ro) * math.cos(el), math.cos(ro) * math.cos(el), -math.sin(el)]); e1 = np.cross(n, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
    i = np.where(b < 17)[0]; p = np.stack([X[i], Y[i], np.full(len(i), -30.)], 1); v = np.zeros_like(p); v[:, 2] = 1; h2 = (np.cross(p, v) ** 2).sum(1); T = np.ones(len(i)); C = np.zeros((len(i), 3)); live_ = np.arange(len(i)); dark = np.zeros(len(i), bool)
    for q in range(460):                                                  # every ray walks until it falls in or leaves again
        P, v_ = p[live_], v[live_]; r = np.sqrt((P * P).sum(1)); dt = np.clip(.055 * r, .03, 1.)[:, None]; f = lambda P: -1.5 * h2[live_][:, None] * P / ((P * P).sum(1)[:, None] ** 2.5); m = P + v_ * dt / 2; v_ = v_ + f(m) * dt; N = m + v_ * dt / 2; a, c = P @ n, N @ n; hit = np.where(a * c < 0)[0]
        if len(hit):
            t = (a[hit] / (a[hit] - c[hit]))[:, None]; Q = P[hit] * (1 - t) + N[hit] * t; R_ = np.sqrt((Q * Q).sum(1)); on = (R_ > 2.55) & (R_ < 15.5); hit, Q, R_ = hit[on], Q[on], R_[on]; g = live_[hit]; d = v_[hit]; d = d / np.linalg.norm(d, axis=1)[:, None]; be = np.sqrt(.5 / (R_ - 1)); w = (np.cross(n, Q) / R_[:, None] * d).sum(1) * be; G = np.sqrt(np.maximum(.05, 1 - 1.5 / R_)) / (1 - w) * 1.25; ph = np.arctan2(Q @ e2, Q @ e1)
            def tex(ph, s): a_ = ph + 2.6 * np.log(R_); return vnoise(R_ * 1. + 40, a_ * .42 + 9, .42, s, 4) * .62 + vnoise(R_ * 1. + 7, a_ * .3 + 5, .13, s + 3, 3) * .38
            u = (ph + math.pi) / (2 * math.pi); z = np.clip((u - .86) / .14, 0, 1); tx_ = tex(ph, 4) * (1 - z) + tex(ph - 2 * math.pi, 4) * z; st = np.clip((tx_ - .30) / .42, 0, 1); al = np.clip((R_ - 2.55) / .22, 0, 1) * np.clip((15.5 - R_) / 11., 0, 1) ** 1.4 * (.22 + .78 * st ** 1.2); tp = np.clip((2.9 / R_) ** .62 * G ** .55, 0, 1.25)
            ramp = np.stack([np.interp(tp, [.2, .42, .62, .85, 1.1], [c_[j_] for c_ in ((.10, .012, .03), (.50, .06, .05), (1, .27, .085), (1, .60, .28), (1, .86, .66))]) for j_ in range(3)], 1); I = L * (2.9 / R_) ** 1.45 * np.clip(G, .3, 2) ** 1.5 * (.5 + .7 * st); C[g] += (T[g] * al * I)[:, None] * ramp; T[g] *= 1 - al * .88
        p[live_], v[live_] = N, v_; r = np.sqrt((N * N).sum(1)); fell = r < 1.03; dark[live_[fell]] = True; live_ = live_[~fell & ~((r > 30) & ((N * v_).sum(1) > 0))]
        if not len(live_): break
    dark[live_] = True; vz = v[:, 2]; ok = (vz > .02) & ~dark; seen[i] = T * ok; SX[i] = X[i] + np.where(ok, v[:, 0] / np.maximum(vz, .02), 0) * 12; SY[i] = Y[i] + np.where(ok, v[:, 1] / np.maximum(vz, .02), 0) * 12; col[i] = C
    r_ = np.random.RandomState(12); D = 2400; stars = np.zeros((D, D, 3)); ns = 2600; pos = r_.randint(3, D - 3, (ns, 2)); mag = np.minimum(.12 * r_.rand(ns) ** -.62, 3.2); tint = np.array([(1, .86, .74), (.86, .92, 1), (1, 1, 1), (1, .74, .6)])[r_.randint(0, 4, ns)]
    for (a, c), m, t in zip(pos, mag, tint): big = m > 1.; s = 1.5 if big else .95; yy, xx = np.mgrid[-3:4, -3:4]; stars[a - 3:a + 4, c - 3:c + 4][:] += (np.exp(-(yy ** 2 + xx ** 2) / (2 * s * s)) * m)[:7, :7, None] * t if a < D - 4 and c < D - 4 else 0
    look_ = lambda im, k: map_coordinates(im, [(SY * k + D / 2) % (D - 1), (SX * k + D / 2) % (D - 1)], order=1); K = D / 78.; out = np.zeros_like(col)
    sx, sz = SX * rs + cx, SY * rs + cz; n1, n2, n3 = vnoise(sx + .35 * sz, sz * 1.5, 34, 3, 5), vnoise(sx, sz * 1.3, 15, 8, 5), vnoise(sx - .5 * sz, sz * 1.7, 22, 15, 5); lane = smoothstep(.42, .72, n3); cl = smoothstep(.34, .82, n1) * (.55 + .45 * n2); low = np.exp(-np.maximum(sz + 2, 0) / 13.); near_ = np.exp(-np.hypot((sx - cx) * .62, sz - cz) / 11.)
    for j in range(3): dust = cl * (.036, .033, .066)[j] + low * (.070, .046, .056)[j] + near_ * (.110, .046, .030)[j] + (.006, .007, .014)[j]; out[:, j] = (dust * (1 - .55 * lane) + look_(stars[..., j], K) * .55 * (1 - .8 * cl)) * seen + col[:, j]
    return out.reshape(*sh, 3).reshape(H, S, W, S, 3).mean((1, 3))

def core():
    """The boss hall: a containment deck of an old space station, open to a black hole at its far end. Ribs, plated walls, a dead ring gate, server stacks, and small machines that came to watch."""
    rr = random.Random(77); U = rr.uniform; cs, sn = math.cos, math.sin
    # ---- materials: painted and bare steel, all worn, no neon
    def steel(name, scan, mm, tint, me, gl, k=.55, **q): m = tx(scan, mm, tint, metal=me, gloss=gl); return grime(m, k, **q) if k else m
    hull = steel('hull', 'concrete_floor_worn_001', 2.2, '#c4cbe0', .45, (.34, .62), .75, size=1.6); dark = steel('dark', 'hangar_concrete_floor', 2., '#9a9cb4', .7, (.28, .55), .5); lite = steel('lite', 'concrete_wall_008', 3.4, '#8f93a6', .25, (.42, .7), .7, size=1.1); worn = steel('worn', 'metal_plate_02', 3.1, '#b3b2c8', .6, (.3, .6), .5); tread = steel('tread', 'metal_plate', 1.1, '#8c8a9c', .7, (.3, .55), 0)
    oxide = steel('oxide', 'rusty_painted_metal', 2.4, '#b08a92', .3, (.45, .7), .4); blk = pm('blk', '#0c0c12', .45, .4); rub = pm('rub', '#101014', .55); bolt = pm('bolt', '#6a6c78', .32, 1.); brass = pm('brass', '#7a5a34', .34, 1.); ochre = grime(pm('ochre', '#8a6428', .6, .1), .8, .5); void_ = pm('vd', '#020204', .9)
    warm, rose, cyan, slit = pm('warm', '#ffd2a0', .4, 0, 7), pm('rose', '#f0707c', .4, 0, 2.), pm('cyan', '#6cc4d8', .4, 0, 1.9), pm('slit', '#ffb98a', .5, 0, 1.5); ledr, ledg, leda = pm('ledr', '#ff4a50', .4, 0, 4), pm('ledg', '#58ffc0', .4, 0, 3), pm('leda', '#ffb040', .4, 0, 4)
    hull3 = (hull, hull, dark, worn, lite)
    # ---- helpers. Thousands of small parts go into one mesh per layer and material; `spin` turns what is built inside it
    BAT, TM = {}, [None]
    def put_(l, m, P, F, smooth=False): vs, fs, c = BAT.setdefault((l, m.name, smooth), ([], [], m))[:3]; n = len(vs); P = [TM[0] @ V(p) for p in P] if TM[0] else P; vs.extend([tuple(p) for p in P]); fs.extend([tuple(i + n for i in f) for f in F])
    class spin:
        def __init__(s, x, y, deg): s.m = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-x, -y, 0))
        def __enter__(s): s.o = TM[0]; TM[0] = s.m
        def __exit__(s, *e): TM[0] = s.o
    Eu = __import__('mathutils').Euler
    def bx(l, dims, loc, m, rot=(0, 0, 0), bev=0.):
        x, y, z = [d / 2 for d in dims]; c = min(bev, x * .45, y * .45, z * .45); M = Eu(rot).to_matrix(); o = V(loc); sg = [(a, b_, d) for d in (-1, 1) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        if c <= 0: return put_(l, m, [o + M @ V((a * x, b_ * y, d * z)) for a, b_, d in sg], [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
        P = [o + M @ V((a * (x - c * (k != 0)), b_ * (y - c * (k != 1)), d * (z - c * (k != 2)))) for a, b_, d in sg for k in range(3)]; I = lambda i, k: i * 3 + k; F = [[I(i, 2) for i in (3, 2, 1, 0)], [I(i, 2) for i in (4, 5, 6, 7)], [I(i, 1) for i in (0, 1, 5, 4)], [I(i, 0) for i in (1, 2, 6, 5)], [I(i, 1) for i in (2, 3, 7, 6)], [I(i, 0) for i in (3, 0, 4, 7)]]
        for i, j, a, b_ in ((0, 1, 1, 2), (1, 2, 0, 2), (2, 3, 1, 2), (3, 0, 0, 2), (4, 5, 1, 2), (5, 6, 0, 2), (6, 7, 1, 2), (7, 4, 0, 2), (0, 4, 0, 1), (1, 5, 0, 1), (2, 6, 0, 1), (3, 7, 0, 1)): F.append((I(i, a), I(j, a), I(j, b_), I(i, b_)))
        F += [(I(i, 0), I(i, 1), I(i, 2)) for i in range(8)]; put_(l, m, P, F)
    qb = lambda l, dims, loc, m: bx(l, dims, loc, m)
    def rod(l, pts, r, m, seg=10):
        pts = [V(p) for p in pts]; n = len(pts); P, F = [], []; d0 = (pts[1] - pts[0]).normalized(); u = d0.cross(V((0, 0, 1)) if abs(d0.z) < .9 else V((1, 0, 0))).normalized()
        for i, p in enumerate(pts): d = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized(); u = (u - d * u.dot(d)).normalized(); w = d.cross(u); P += [p + (u * cs(2 * math.pi * k / seg) + w * sn(2 * math.pi * k / seg)) * r for k in range(seg)]
        F = [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for i in range(n - 1) for k in range(seg)] + [tuple(range(seg))[::-1], tuple(range((n - 1) * seg, n * seg))]; put_(l, m, P, F, True)
    def dot(l, r, p, m, a=8, b_=5): p = V(p); P = [p + V((cs(2 * math.pi * k / a) * sn(math.pi * j / b_), sn(2 * math.pi * k / a) * sn(math.pi * j / b_), cs(math.pi * j / b_))) * r for j in range(b_ + 1) for k in range(a)]; put_(l, m, P, [(j * a + k, (j + 1) * a + k, (j + 1) * a + (k + 1) % a, j * a + (k + 1) % a) for j in range(b_) for k in range(a)], True)
    def sew():
        for (l, _, sm), (vs, fs, m) in BAT.items():
            o = from_data('bat', vs, fs, False); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); (o.data.polygons.foreach_set('use_smooth', [True] * len(fs)) if sm else None); add(l, setm(o, m))
        BAT.clear()
    def bar(l, a, b, w, d, m, bev=.02, ex=0.): a, b = V(a), V(b); L_ = (b - a).length + ex; return bx(l, (L_, d, w), tuple((a + b) / 2), m, (0, -math.atan2(b.z - a.z, b.x - a.x), 0), bev)        # a beam in the picture plane
    def pipe(l, pts, r, m, clamp=0.): [rod(l, [a, b], r, m, 10) for a, b in zip(pts, pts[1:])]; [dot(l, r * 1.12, p, m, 12, 8) for p in pts[1:-1]]; [[rod(l, [V(a).lerp(V(b), t - .012 / max(.1, (V(b) - V(a)).length)), V(a).lerp(V(b), t + .05 / max(.1, (V(b) - V(a)).length))], r * 1.35, bolt, 10) for t in np.arange(.5 * clamp, (V(b) - V(a)).length, clamp) / (V(b) - V(a)).length] for a, b in zip(pts, pts[1:]) if clamp]
    def hang(l, a, b, sag, r, m, n=12): a, b = V(a), V(b); return rod(l, [a.lerp(b, i / n) - V((0, 0, sag * 4 * (i / n) * (1 - i / n))) for i in range(n + 1)], r, m, 8)
    def ladder(l, x, y, z0, z1, m=bolt, w=.4): [rod(l, [(x + s * w / 2, y, z0), (x + s * w / 2, y, z1)], .022, m, 6) for s in (-1, 1)]; [rod(l, [(x - w / 2, y, z), (x + w / 2, y, z)], .014, m, 5) for z in np.arange(z0 + .2, z1, .3)]
    def rail(l, x0, x1, y, z, h=1.05, m=bolt): [rod(l, [(x0, y, z + q), (x1, y, z + q)], .024 if q == h else .014, m, 7) for q in (h, h * .66, h * .33)]; [rod(l, [(x, y, z), (x, y, z + h)], .022, m, 6) for x in np.linspace(x0, x1, max(2, int(abs(x1 - x0) / 1.3) + 1))]
    def vent(l, x, y, z, w, h, n=7, m=blk): qb(l, (w, .03, h), (x, y + .03, z), void_); [bx(l, (w, .05, .025), (x, y, z - h / 2 + (i + .5) * h / n), m, (.6, 0, 0)) for i in range(n)]; [qb(l, d, c, bolt) for d, c in (((w + .08, .07, .04), (x, y, z + h / 2 + .02)), ((w + .08, .07, .04), (x, y, z - h / 2 - .02)), ((.04, .07, h), (x - w / 2 - .02, y, z)), ((.04, .07, h), (x + w / 2 + .02, y, z)))]
    # ---- sky: emission only the camera sees; real lamps stand in for its light
    a = core_space(KIT.get('sky_w', 2400)); h_, w_ = a.shape[:2]; im = bpy.data.images.new('space', w_, h_, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.dstack([a[::-1], np.ones((h_, w_))]).astype('f').ravel()); im.pack(); ms, t, b_ = nt('space'); t.nodes.remove(b_); em, ti, g_ = t.nodes.new('ShaderNodeEmission'), t.nodes.new('ShaderNodeTexImage'), t.nodes.new('ShaderNodeNewGeometry'); ti.image = im; ti.extension = 'EXTEND'
    sp, cb = t.nodes.new('ShaderNodeSeparateXYZ'), t.nodes.new('ShaderNodeCombineXYZ'); fx = [t.nodes.new('ShaderNodeMapRange') for _ in range(2)]; [setattr(f.inputs[k], 'default_value', v) for f, (lo, hi) in zip(fx, ((-78, 78), (-26, 66))) for k, v in (('From Min', lo), ('From Max', hi))]; L = t.links.new; L(g_.outputs['Position'], sp.inputs[0]); L(sp.outputs[0], fx[0].inputs['Value']); L(sp.outputs[2], fx[1].inputs['Value']); L(fx[0].outputs[0], cb.inputs[0]); L(fx[1].outputs[0], cb.inputs[1]); L(cb.outputs[0], ti.inputs[0]); L(ti.outputs[0], em.inputs[0]); L(em.outputs[0], next(q for q in t.nodes if q.type == 'OUTPUT_MATERIAL').inputs[0]); o = add('far', setm(from_data('spc', [(-78, 95, -26), (78, 95, -26), (78, 95, 66), (-78, 95, 66)], [(0, 1, 2, 3)], False), ms)); o.visible_diffuse = False; o.visible_shadow = False
    live('far', 5, 95, 18, 62, 26, 'react', .6, amt=.55); live('far', -6, 95, 20, 24, 12, 'flame', .25, amt=.10)
    # ---- falling rock and a broken cradle round the hole
    names = ['moon_rock_01', 'moon_rock_02', 'moon_rock_03', 'moon_rock_05']
    for i in range(46):
        t_ = U(0, 1); an = math.radians(200 + 150 * t_ + U(-7, 7)); q = U(19, 25) + 5 * abs(t_ - .5); s = U(.5, 1.3) if i % 6 else U(1.8, 3.2); put('rock', names[i % 4], (4 + q * 1.15 * cs(an), 58 + U(-5, 5), 15 + q * .78 * sn(an)), h=s, rz=U(0, 6.28), tilt=(U(0, 6.28), U(0, 6.28)))
    def cradle(l, c, R_, a0, a1, w, d, n=16):
        for i in range(n):
            p = [math.radians(a0 + (a1 - a0) * (i + e) / n) for e in (.04, .96)]; A, B = [V((c[0] + R_ * cs(q), c[1], c[2] + R_ * sn(q))) for q in p]; k = rr.random(); bar(l, A, B, w, d, hull if k < .7 else dark, .08, .1); nrm = (V(c) - (A + B) / 2).normalized(); M_ = (A + B) / 2
            if k > .25: bar(l, A + nrm * w * .62, B + nrm * w * .62, w * .3, d * .6, worn, .04, -.7)
            bar(l, A - nrm * w * .7, B - nrm * w * .7, w * .18, d * .4, blk, 0, -.3); [qb(l, (.16, .04, .1), tuple(A.lerp(B, .2 + .15 * j) + V((0, -d / 2 - .03, 0))), slit) for j in range(5) if rr.random() < .3]
    cradle('rock', (4, 58, 20), 27, 196, 262, 1.5, 2.2, 13); cradle('rock', (4, 58, 20), 27, 284, 350, 1.5, 2.2, 13)
    # ---- ribs: box girders with plates, collars, bolts and cables
    def arch(hw, spring, top, n=18): return [V((-hw * 1.05, 0, 0)), V((-hw * 1.02, 0, spring * .5))] + [V((-hw * cs(q), 0, spring + (top - spring) * sn(q) ** .92)) for q in np.linspace(0, math.pi, n)] + [V((hw * 1.02, 0, spring * .5)), V((hw * 1.05, 0, 0))]
    def rib(l, y, hw, spring, top, th, d, n=16):
        P = [p + V((0, y, 0)) for p in arch(hw, spring, top, n)]; c = V((0, y, spring * .7))
        for i, (A, B) in enumerate(zip(P, P[1:])):
            T_ = (B - A).normalized(); N_ = V((-T_.z, 0, T_.x)); N_ = N_ if N_.dot(A - c) > 0 else -N_; f = V((0, -d / 2, 0)); bar(l, A, B, th * .72, d, dark, .03, .15); [bar(l, A + N_ * s * th * .46, B + N_ * s * th * .46, th * .12, d * 1.16, hull, .02, .1) for s in (-1, 1)]                # web and two flanges
            pl = rr.random(); m = lite if pl < .3 else worn if pl < .55 else hull; L_ = (B - A).length
            if pl < .85: bar(l, A + f * 1.03, B + f * 1.03, th * .58, .1, m, .025, -.5)
            else: [bar(l, A.lerp(B, q) + f * 1.02 - N_ * th * .3, A.lerp(B, q) + f * 1.02 + N_ * th * .3, .07, .06, blk, 0) for q in np.linspace(.15, .85, 7)]
            bar(l, B - T_ * .22, B + T_ * .22, th * 1.16, d * 1.1, hull if i % 2 else worn, .04); [dot(l, th * .05, B + T_ * u * .13 + N_ * v * th * .46 + f * 1.13, bolt) for u in (-1, 1) for v in (-1, -.35, .35, 1)]
            [rod(l, [A + f * 1.25 + N_ * th * q, B + f * 1.25 + N_ * th * q], .06 * th, blk, 7) for q in (-.12, .02)]
            if i % 4 == 2: p = (A + B) / 2 - N_ * th * .66; bar(l, p - T_ * .5, p + T_ * .5, .14, d * .3, blk, .01); bar(l, p - T_ * .42 - N_ * .08 + f * .2, p + T_ * .42 - N_ * .08 + f * .2, .05, d * .25, warm, 0); lamp(tuple(p - N_ * .6), 130 * th, '#ffd9b0', .5)
    rib('bay', 46, 20.5, 8.5, 20., 1.9, 2.2, 18); rib('nave', 27, 15.6, 7.5, 17., 1.5, 1.6, 16)
    # ---- side walls between the ribs, seen at a slant
    def side(l, s, y0, y1, x0, x1, top, seed):
        r = random.Random(seed); ny = int((y1 - y0) / 1.9); dy = (y1 - y0) / ny; at = lambda y: s * (x0 + (x1 - x0) * (y - y0) / (y1 - y0)); tl = -s * (x1 - x0) / (y1 - y0)
        for i in range(ny):
            y, z = y0 + (i + .5) * dy, 0.
            while z < top:
                hh = r.choice((1.4, 2.1, 2.8)); k = r.random(); o_ = r.uniform(-.10, .10); m = r.choice(hull3); x = at(y) + s * .4
                if k < .12: bx(l, (.3, dy, hh), (x + s * .5, y, z + hh / 2), void_); [bx(l, (.10, dy - .1, .06), (x - .0, y, z + (j + .5) * hh / 9), blk, (0, .5 * s, 0)) for j in range(9)]
                elif k < .19 and z > 1: bx(l, (.3, dy - .05, hh - .05), (x + s * .15, y, z + hh / 2), dark); bx(l, (.05, dy * .5, .12), (x - s * .04, y, z + hh * .6), slit)
                else: bx(l, (.35, dy - .05, hh - .05), (x + o_, y, z + hh / 2), m, bev=.03); (bx(l, (.1, dy * .6, hh * .5), (x + o_ - s * .2, y, z + hh * .5), r.choice(hull3), bev=.02) if r.random() < .4 else None)
                z += hh
            if r.random() < .5: pipe(l, [(at(y) + s * .05, y, 0), (at(y) + s * .05, y, top)], r.choice((.07, .11, .16)), r.choice((dark, oxide, bolt)), 2.)
        for z, rd, m in ((2.9, .16, dark), (3.35, .1, oxide), (7.2, .22, hull)): pipe(l, [(at(y0) - s * .1, y0, z), (at(y1) - s * .1, y1, z)], rd, m, 3.)
        for z in (4.6,): A, B = V((at(y0) - s * .7, y0, z)), V((at(y1) - s * .7, y1, z)); add(l, setm(from_data('cw', [A - V((s * .7, 0, 0)), A + V((s * 1.1, 0, 0)), B + V((s * 1.1, 0, 0)), B - V((s * .7, 0, 0))], [(0, 1, 2, 3)], False), tread)); [rod(l, [A - V((s * .7, 0, -q)), B - V((s * .7, 0, -q))], .03, bolt, 6) for q in (0, .55, 1.1)]; [rod(l, [A.lerp(B, t_) - V((s * .7, 0, 0)), A.lerp(B, t_) - V((s * .7, 0, -1.1))], .025, bolt, 6) for t_ in np.linspace(0, 1, 9)]
    for s in (-1, 1): side('bay', s, 28.5, 45, 16.2, 20, 9.8, 5 + s); side('nave', s, 20.5, 26, 14.3, 15.4, 9.1, 15 + s)
    for s in (-1, 1):                                                       # long beams lead the eye to the hole
        for a_, rd in ((28, .3), (52, .24)): q = math.radians(a_); pipe('bay', [(s * 15.6 * cs(q), 28, 7.5 + 9.5 * sn(q)), (s * 20.5 * cs(q), 45.2, 8.5 + 11.5 * sn(q))], rd, hull)
        lamp((s * 17, 37, 9), 420, '#ffc79a', 2.); lamp((s * 13, 23, 8), 200, ('#8fd8ff', '#ffa8a0')[s < 0], 2.)
    for s in (-1, 1):
        for i in range(5):
            x, z = 15.9 + i * 2., 0.
            while z < 9.6 - i * .6: hh = rr.choice((1.6, 2.2, 2.9)); bx('nave', (1.94, .5, hh - .06), (s * x, 20.6 + U(-.08, .08), z + hh / 2), rr.choice(hull3), bev=.04); (bx('nave', (1.2, .1, hh * .5), (s * x, 20.3, z + hh / 2), rr.choice(hull3), bev=.03) if rr.random() < .6 else None); z += hh
        pipe('nave', [(s * 15.2, 20.2, 0), (s * 15.2, 20.2, 9.4)], .2, oxide, 2.); lamp((s * 17, 15, 9), 300, '#c8d0f0', 1.)
    for k, (a_, b2, sg_) in enumerate(((118, 150, 1.6), (112, 146, 2.3), (35, 66, 1.9), (30, 60, 1.2))): q, w = math.radians(a_), math.radians(b2); hang('nave', (15 * cs(q), 26.4, 7.5 + 8.9 * sn(q)), (15 * cs(w), 26.4, 7.5 + 8.9 * sn(w)), sg_, .07, rub, 14)
    # ---- far parapet: hides the floor's end, hazard paint, two stairs
    for i in range(15): x = (i - 7) * 2.6; h = 1.5 + .12 * (i % 3 == 1); bx('nave', (2.5, .5, h), (x, 26.6, h / 2), (hull, worn, dark)[i % 3], bev=.05); bx('nave', (2.1, .06, .62), (x, 26.3, h * .62), (lite, hull)[i % 2], bev=.02); qb('nave', (.5, .05, .07), (x, 26.3, .32), (ledr if i % 5 == 0 else blk))
    bx('nave', (5.0, .08, .74), (0, 26.22, 1.02), worn, bev=.02); [bx('nave', (.07, .03, .62), (e * 2.38, 26.17, 1.02), ochre) for e in (-1, 1)]; text('nave', 'DO NOT CROSS THE HORIZON', (.0, 26.165, 1.02), .46, pm('let', '#a9a4a0', .8), depth=.004, font='BebasNeue-Regular.ttf')
    rail('nave', -18, 18, 26.5, 1.6, .8)
    # ---- the dead gate
    def gate(l, x, y, z, R_):
        c = V((x, y, z)); ring = lambda q, r_, yy=0.: c + V((cs(q) * r_, yy, sn(q) * r_)); N_ = 20
        for i in range(N_):
            a0, a1 = [2 * math.pi * (i + e) / N_ for e in (.02, .98)]; am = (a0 + a1) / 2; A, B = ring(a0, R_), ring(a1, R_); u = V((cs(am), 0, sn(am))); tt = V((-sn(am), 0, cs(am))); bar(l, A, B, .74, 1.0, dark, .05, .12); bar(l, A - u * .40, B - u * .40, .16, 1.2, worn, .03); bar(l, A + u * .42, B + u * .42, .14, 1.15, hull, .03, .1); kind = i % 5
            if kind in (0, 2): bar(l, A - V((0, .58, 0)), B - V((0, .58, 0)), .58, .2, lite if kind == 0 else hull, .05, -.25); [dot(l, .05, ring(am + e, R_ + f_, -.72), bolt) for e in (-.09, .09) for f_ in (-.2, .2)]
            elif kind in (1, 3): [bar(l, ring(am + e, R_ - .32, -.62), ring(am + e, R_ + .36, -.62), .05, .34, bolt, 0) for e in np.linspace(-.11, .11, 9)]                                                       # cooling fins
            else: [rod(l, [ring(am + e, R_ - .34, -.5), ring(am + e, R_ - .30, -.66), ring(am + e, R_ + .30, -.66), ring(am + e, R_ + .36, -.5)], .035, brass, 7) for e in np.linspace(-.12, .12, 9)]                     # bare coil
            if i % 5 == 0: bar(l, ring(am, R_ - .62, -.1), ring(am, R_ + .78, -.1), .62, 1.5, hull, .06); bar(l, ring(am, R_ + .5, -.9), ring(am, R_ + .95, -.9), .3, .3, ochre, .03); qb(l, (.07, .04, .07), tuple(ring(am, R_ + .05, -.88)), leda)
        rod(l, [c + V((cs(q) * (R_ - .52), -.42, sn(q) * (R_ - .52))) for q in np.linspace(0, 2 * math.pi, 97)], .024, rose, 8)
        for s in (-1, 1):                                                   # cradle, struts, cables
            f = V((x + s * 3.1, y, 0)); bx(l, (2.2, 2.6, .5), (f.x, y, .25), dark, bev=.06); bx(l, (1.5, 2., .9), (f.x - s * .1, y, .9), hull, bev=.06); hub = ring(-math.pi / 2 + s * .72, R_ + .3); foot = V((x + s * 5.0, y - .4, .35)); el = ring(-math.pi / 2 + s * 1.42, R_ + .45, -.3); rod(l, [foot, foot.lerp(el, .55)], .2, hull, 14); rod(l, [foot.lerp(el, .5), el], .11, bolt, 12); [dot(l, .27, q, dark, 14, 10) for q in (foot, el)]; bx(l, (.9, 1.2, .35), (foot.x, y - .4, .17), dark, bev=.04)
            bar(l, (f.x, y, 1.2), tuple(hub), .8, 1.5, worn, .05); [hang(l, ring(math.pi / 2 - s * (1.15 + .1 * k), R_ + .5, .1 + .15 * k), (x + s * (6.2 + .5 * k), y + 1.2, 0), .7 + .15 * k, .10 - .015 * k, rub) for k in range(4)]
        ladder(l, x + 1.1, y - 1.3, .5, 1.9); bx(l, (3.2, 1.4, .1), (x, y - .9, 1.05), tread); rail(l, x - 1.6, x + 1.6, y - 1.55, 1.1)
    live('gate', -8.4, 16.5, 4.75, 8.6, 8.6, 'react', 1.1, amt=1.4)
    with spin(-8.4, 16.5, 24): gate('gate', -8.4, 16.5, 4.75, 4.1)
    lamp((-7.6, 13.2, 7.5), 150, '#ffd8b4', .6, 'SPOT', (-8.4, 16.5, 2.5), blur=1.5)
    # ---- server stacks and a cooling tower on the right
    def stack(l, x, y, w, d, h, deg, s, tr=False):
        r = random.Random(s)
        with spin(x, y, deg):
            bx(l, (w, d, h), (x, y, h / 2), dark, bev=.06); z = .25; f = y - d / 2; bx(l, (w + .24, d + .24, .25), (x, y, .125), blk, bev=.03); bx(l, (w + .14, d + .14, .18), (x, y, h + .05), hull, bev=.03)
            while z < h - .5:
                hh = min(r.choice((.7, 1.1, 1.6)), h - z); nx = r.choice((1, 2, 2)); wq = w / nx
                for j in range(nx):
                    px = x - w / 2 + (j + .5) * wq; k = r.random()
                    if k < .22: vent(l, px, f - .03, z + hh / 2, wq - .22, hh - .22, max(4, int(hh / .11)))
                    elif k < .30: qb(l, (wq - .1, .02, hh - .1), (px, f + .0, z + hh / 2), void_); [qb(l, (wq - .2, .05, .09), (px, f - .03, z + .12 + q * .17), (hull, blk, bolt)[q % 3]) for q in range(int((hh - .15) / .17))]; [qb(l, (.022, .03, .016), (px + r.uniform(-.4, .4) * wq, f - .07, z + .12 + q * .17), r.choice((ledg, ledg, leda))) for q in range(int((hh - .15) / .17)) if r.random() < .6]
                    else: bx(l, (wq - .05, .09, hh - .05), (px, f - .03 + r.uniform(-.02, .02), z + hh / 2), r.choice(hull3), bev=.02); [dot(l, .02, (px + a_ * (wq / 2 - .09), f - .085, z + hh / 2 + b2 * (hh / 2 - .09)), bolt, 6, 4) for a_ in (-1, 1) for b2 in (-1, 1)]; (qb(l, (.16, .05, .05), (px + wq * .2, f - .10, z + hh * .5), blk) if k > .8 else None)
                    for sd in (-1, 1): bx(l, (.08, d - .1, hh - .05), (x + sd * (w / 2 + .02), y, z + hh / 2), r.choice(hull3), bev=.02)
                z += hh
            pipe(l, [(x - w / 2 - .14, f + .2, 0), (x - w / 2 - .14, f + .2, h * .8), (x - w / 2 - .14, y, h * .8)], .07, oxide, 1.1); pipe(l, [(x + w * .32, f - .14, h), (x + w * .32, f - .14, h * .45), (x + w * .1, f - .14, h * .45), (x + w * .1, f - .14, 0)], .045, bolt, 1.)
            if tr:
                for q in range(3): px = x - w * .34 + q * .1; rod(l, [(px, f - .1, .6), (px, f - .1, h * (.45 + .1 * q)), (px + .35, f - .1, h * (.45 + .1 * q) + .35), (px + .35, f - .1, h * .86)], .008, cyan, 5)
    stack('gate', 9.6, 16.5, 2.2, 2., 5.6, -22, 3, True); stack('gate', 12.6, 15.2, 1.8, 1.8, 7.9, -16, 8); stack('gate', 15.6, 16.8, 2.4, 2., 6.4, -30, 12); stack('gate', -15.4, 17.6, 2.2, 2., 7.2, 26, 21, True); stack('gate', -18.6, 16.6, 1.9, 1.8, 5.4, 20, 23); stack('gate', 18.9, 15.6, 1.9, 1.8, 8.4, -24, 31)
    with spin(12.2, 19.6, -12):                                   # cooling tower behind the stacks
        lathe('gate', [(1.9, 0), (1.9, .5), (1.6, .6), (1.55, 3.2), (1.75, 3.3), (1.75, 3.6), (1.5, 3.7), (1.45, 7.4), (1.65, 7.5), (1.65, 7.9), (.9, 9.6), (.9, 10.4), (1.05, 10.5), (1.05, 10.8), (.0, 10.8)], (12.2, 19.6, 0), hull, 26); [rod('gate', [(12.2 + 1.72 * cs(q), 19.6 + 1.72 * sn(q), .5), (12.2 + 1.62 * cs(q), 19.6 + 1.62 * sn(q), 7.6)], .05, bolt, 6) for q in np.linspace(math.pi, 2 * math.pi, 9)]; ladder('gate', 11.5, 17.75, .5, 9.); pipe('gate', [(13.1, 18.4, 8.2), (15.6, 18.4, 8.2), (15.6, 18.4, 0)], .24, dark, 1.6)
    hang('gate', (10.2, 16, 5.6), (12.3, 15.4, 7.6), .9, .05, rub); hang('gate', (13.2, 15.2, 7.7), (15.2, 16.4, 6.3), .8, .06, rub); hang('gate', (15.8, 16.6, 6.3), (18.6, 15.6, 8.), 1.2, .05, rub); lamp((10.2, 12.6, 7.4), 170, '#d8e4ff', .6, 'SPOT', (12, 16.5, 2.5), blur=1.6)
    # ---- stands: three curved steps each side, a wall and a rail in front
    Yc, Rc = -45., 53.2; on = lambda x, q=0.: Yc + math.sqrt((Rc + q) ** 2 - x * x)
    TZ = (.42, .98, 1.54)
    for s in (-1, 1):
        xs = np.linspace(5.4, 14.2, 7)
        for i, (xa, xb) in enumerate(zip(xs, xs[1:])):
            xm = s * (xa + xb) / 2; deg = -math.degrees(math.asin(xm / (Rc + 1))); w = (xb - xa) * 1.03 / cs(math.radians(deg))
            for k, z in enumerate(TZ):
                y = on(xm, 1.3 * k + .8)
                with spin(xm, y, deg): bx('tier', (w, 1.3, .08), (xm, y, z - .04), tread, bev=.01); bx('tier', (w - .04, .08, .5), (xm, y - .62, z - .33), (hull, worn, dark)[(i + k) % 3], bev=.015); qb('tier', (w, .05, .03), (xm, y - .665, z - .03), ochre)
                if k:
                    with spin(xm, y, deg): rail('tier', xm - w / 2, xm + w / 2, y - .58, z, .9)
            y, hb = on(xm, 3 * 1.3 + .45), (2.5, 2.1, 2.1)[i % 3]
            with spin(xm, y, deg): bx('tier', (w - .05, .3, hb), (xm, y, hb / 2), (hull, worn, hull, lite)[(i * 3 + (s > 0)) % 4], bev=.04); bx('tier', (w - .05, .4, .1), (xm, y, hb + .03), dark, bev=.02); bx('tier', (.14, .5, hb + .5), (xm - s * w / 2, y, hb / 2 + .25), dark, bev=.03); qb('tier', (.06, .06, .06), (xm - s * w / 2, y - .28, hb + .36), (ledr, leda)[i % 2]); rod('tier', [(xm - w / 2, y, hb + .42), (xm + w / 2, y, hb + .42)], .02, bolt, 6)
            y = on(xm, -.15)
            with spin(xm, y, deg):
                bx('front', (w - .04, .22, .82), (xm, y, .41), (hull, worn, hull)[i % 3], bev=.03); bx('front', (w - .5, .08, .44), (xm, y - .12, .45), (dark, lite)[(i + (s > 0)) % 2], bev=.02); bx('front', (w, .3, .07), (xm, y, .85), dark, bev=.02); rail('front', xm - w / 2, xm + w / 2, y, .88, .34); bx('front', (.12, .36, .9), (xm - w / 2, y, .45), blk, bev=.02); qb('front', (w * .5, .03, .018), (xm, y - .165, .74), (rose if s < 0 else cyan))
        lamp((s * 8.5, 5.6, 5.2), 260, ('#ffd2c0', '#d4ecff')[s > 0], .5, 'SPOT', (s * 9.2, 9.8, 1.), blur=2.1)
    # ---- near, dark: column feet at the edges of the picture, cables, a cart, cases, two floodlights
    for s, sd in ((-1, 3), (1, 9)):
        r = random.Random(sd); x = s * 9.9
        with spin(x, 5.3, -s * 14):
            lean = s * .075; at = lambda u, y, z: (x + u + lean * z, y, z); bx('near', (2.1, 1.2, .3), (x, 5.3, .15), dark, bev=.05); bx('near', (1.7, 1., .22), (x, 5.3, .40), hull, bev=.04); [dot('near', .05, (x + e * .85, 4.72, .33), bolt) for e in (-1, -.5, .5, 1)]
            bx('near', (1.2, .7, 7.6), at(0, 5.3, 4.2), dark, (0, lean, 0), .05); [bx('near', (.13, 1., 7.6), at(e * .66, 5.3, 4.2), hull, (0, lean, 0), .03) for e in (-1, 1)]; [bx('near', (1.24, .88, .07), at(0, 5.3, z), hull, (0, lean, 0), .015) for z in np.arange(1.0, 7.9, .92)]
            for q, z in enumerate(np.arange(1.0, 7.2, .92)):
                zc = z + .46; k = (q + sd) % 4
                if k == 1: [bx('near', (1.0, .05, .05), at(0, 4.93, z + .14 + j * .09), blk, (.6, lean, 0)) for j in range(8)]
                elif k == 3: [bx('near', (.40, .07, .70), at(e * .25, 4.93, zc), (worn, hull)[e > 0], (0, lean, 0), .02) for e in (-1, 1)]; bx('near', (.09, .05, .05), at(-.25, 4.88, zc + .2), leda)
                else: bx('near', (1.0, .07, .72), at(0, 4.93, zc), (hull, lite)[k // 2], (0, lean, 0), .025); [dot('near', .022, at(a_ * .43, 4.885, zc + b2 * .29), bolt, 6, 4) for a_ in (-1, 1) for b2 in (-1, 1)]; (bx('near', (.5, .05, .22), at(0, 4.885, zc), (ochre, dark)[q > 1], (0, lean, 0), .01))
            rod('near', [at(-s * .95, 5.0, .5), at(-s * .9, 5.0, 2.6)], .13, hull, 14); rod('near', [at(-s * .9, 5.0, 2.6), at(-s * .72, 5.1, 4.6)], .07, bolt, 12); rod('near', [at(-s * .9, 5.0, 2.5), at(-s * .9, 5.0, 2.7)], .16, dark, 14); dot('near', .17, at(-s * .95, 5., .5), dark, 12, 8); pipe('near', [at(s * .80, 4.84, .3), at(s * .80, 4.84, 7.6)], .05, oxide, 1.2); pipe('near', [at(s * .92, 4.9, .3), at(s * .92, 4.9, 7.6)], .03, bolt, 1.)
        [hang('near', (x - s * (.2 + .2 * k), 4.9 - .1 * k, .5), (x - s * (2.3 + .5 * k), 5.5 - .2 * k, .06), .12, .06 - .008 * k, rub) for k in range(4)]; rod('near', [(x - s * (2.3 + .25 * k), 5.5 - .1 * k + .1 * sn(k), .06) for k in range(9)], .06, rub, 8)
    for x, y, w, d, h, dg, m in ((-7.7, 5.6, 1.1, .6, .48, 14, hull), (-11.9, 5.0, .9, .6, .7, -18, worn), (-12.9, 5.3, .7, .6, 1.0, 9, hull), (7.3, 5.6, .9, .6, .62, -20, worn), (7.25, 5.6, .6, .42, 1.0, -8, hull), (12.2, 5.1, 1.2, .6, .55, 16, hull), (13.2, 5.3, .7, .6, .95, -12, lite)):       # flight cases
        with spin(x, y, dg): bx('near', (w, d, h), (x, y, h / 2), m, bev=.02); [bx('near', (.05, d + .03, h + .02), (x + e * w * .32, y, h / 2), dark, bev=.008) for e in (-1, 1)]; bx('near', (w + .02, d + .02, .03), (x, y, h * .72), blk); [bx('near', (.10, .03, .08), (x + e * w * .14, y - d / 2 - .01, h * .72), bolt, bev=.01) for e in (-1, 1)]
    # ---- floor: dark steel slabs in a brick bond, a worn engraved ring, few thin lights
    floor('metal_plate_02', 4.8, '#868a9c', gloss=lambda X, Y: np.clip(.36 + .34 * (vnoise(X, Y, 2.6, 4) - .4) + .12 * smoothstep(3.4, 2.6, np.hypot(X, Y * 1.0)), .12, .62), cover=0., relief=.016, soak=.5, mark='scuff', stain=.30, sat=.10, seed=9, cap=54)
    j_ = '#08080b'
    for i, y in enumerate(np.arange(-3.2, 11.3, 1.6)): line(-15, y, 15, y, .016, j_, .05); [line(x, y, x, y + 1.6, .014, j_, .05) for x in np.arange(-14.4 + 1.2 * (i % 2), 15, 2.4)]; [paint([(x + e * .12 + .022 * cs(q), y + f_ + .022 * sn(q)) for q in np.linspace(0, 2 * math.pi, 7)[:-1]], '#1a1a20', .5) for x in np.arange(-9.6 + 1.2 * (i % 2), 10, 2.4) for e in (-1, 1) for f_ in (.12, 1.48)]
    hoop(0, 0, 3.0, .05, '#8d8794'); hoop(0, 0, 2.78, .016, '#8d8794'); hoop(0, 0, 1.15, .03, '#837d8b'); [line(cs(q) * r0, sn(q) * r0, cs(q) * 2.96, sn(q) * 2.96, .016 if r0 > 2.8 else .03, '#8d8794') for i, q in enumerate(np.linspace(0, 2 * math.pi, 73)[:-1]) for r0 in ((2.6,) if i % 6 == 0 else (2.86,))]; [hoop(0, 0, 2.2, .20, '#5d5868', None, a_ + 8, a_ + 52, 16) for a_ in range(0, 360, 60)]
    for s_, x, y, sz in (('HALL 09', -5.6, 2.9, .5), ('HALL 09', 5.9, -1.1, .42)): letters(s_, x, y, sz, '#8d8794', 'BebasNeue-Regular.ttf'); bpy.context.view_layer.update()
    for s in (-1, 1): [paint([(s * 7.3 + k * 0, -2.6 + i * .5), (s * 7.55, -2.6 + i * .5), (s * 7.55, -2.35 + i * .5), (s * 7.3, -2.35 + i * .5)], '#8a6a34') for k in (0,) for i in range(16)]
    sr, sc = pm('sr', '#f0707c', .4, 0, .9), pm('scy', '#6cc4d8', .4, 0, .8)
    for x0, x1, m, c_ in ((-7.1, -5.1, sr, '#d8808c'), (-12.5, -10.5, sr, '#d8808c'), (5.1, 7.1, sc, '#88c0cc'), (10.5, 12.5, sc, '#88c0cc')): bx('ground', (abs(x1 - x0), .02, .006), ((x0 + x1) / 2, 4.8, .003), m); line(x0 - .06, 4.8, x1 + .06, 4.8, .07, '#0a0a0d', .1); line(x0, 4.8, x1, 4.8, .022, c_, .2)
    # ---- who watches
    C = Cast('bots', 6, seed=2) + Cast('crew', 3, seed=4); [c.update(col=q) for c, q in zip(C, ('#8f95a2', '#5d6472', '#3e444f', '#96846a', '#6f7684', '#7a4a44'))]; bands = []
    for s in (-1, 1):
        for k, z in enumerate(TZ):
            for x in np.linspace(5.9, 13.3, 7) + (k % 2) * .5:
                if rr.random() < .84: e = s * (x + U(-.15, .15)); f = 18.8 / (on(e, 1.3 * k + .75) + 9.2); bands.append((e * f - .05, e * f + .05, 8.86 + .28 * k, 1.42 + (z - 1.42) * f, 1, dict(rows=[rr.randrange(6) if rr.random() < .8 else 6 + rr.randrange(3)], scale=f)))      # all on one depth, or the card would cut through the back row
                else: U(0, 1)
    crowd('core', C, bands, lite=12, lum=.026, rest=.05, mid=1., cap=70)
    sew()
    # ---- end walls: armoured bulwark that buckles
    X = WALL_X; Yw = [-3.2, -.8, .8, 2.9, 5.0]; own = lambda fn, *a, **k: [fn('_o', *a, **k), sew(), LAY.pop('_o')][2]
    for i in range(4):
        a_, b_ = Yw[i] + .02, Yw[i + 1] - .02; c, w, pt = (a_ + b_) / 2, b_ - a_, 'mid' if i == 1 else 'fixed'; o = from_data('bw', [(-X - q, y_, z) for y_ in (a_, b_) for q, z in ((0, 0), (0, .22), (.10, .34), (.20, 1.12), (.30, 1.2), (.5, 1.2), (.62, 0))], [tuple(range(7)), tuple(range(13, 6, -1))] + [(k, (k + 1) % 7, 7 + (k + 1) % 7, 7 + k) for k in range(6)], False); bevel(o, .02, 1); wall_add(setm(o, hull), pt); n_ = max(1, round(w / .8))
        for k in range(n_): yy = a_ + (k + .5) * w / n_; wall_add(own(bx, (.05, w / n_ - .12, .5), (-X - .135, yy, .74), (worn, lite, dark)[(i + k) % 3], (0, .128, 0), .012), pt); wall_add(own(bx, (.16, .07, .98), (-X - .10, a_ + k * w / n_, .58), dark, (0, .10, 0), 0), pt)
        wall_add(own(rod, [(-X - .4, a_, 1.52), (-X - .4, b_, 1.52)], .03, bolt, 6), pt); wall_add(own(rod, [(-X - .4, a_ + .1, 1.18), (-X - .4, a_ + .1, 1.52)], .025, bolt, 6), 'fixed'); wall_add(own(bx, (.06, w, .05), (-X - .02, c, .26), ochre), pt)
    r = random.Random(5); wall_add([o for q in range(6) for o in own(bx, (r.uniform(.25, .6), r.uniform(.2, .5), .04), (-X - r.uniform(.0, .55), r.uniform(-.6, .6), r.uniform(.08, .5)), (hull, dark, worn)[q % 3], (r.uniform(-.8, .8), r.uniform(-.9, .9), r.uniform(0, 3)))], 'broken'); wall_add([o for k in range(5) for o in own(rod, [(-X - .3, -.7 + k * .34, .05), (-X - .25 + .1 * (k % 2), -.7 + k * .34, .35), (-X - .1 - r.uniform(0, .4), -.7 + k * .34 + r.uniform(-.2, .2), .6 + r.uniform(0, .3))], .018, rub, 4)], 'broken'); shards('metal', ('#8a8fa2', '#4a4c58', '#a08a78'), 24, sparks=True)
    # ---- air and light
    air(1.5, 24, 0, 30, 3., 'mist', '#9a7c84', .15); air(0, 6.2, 0, 26, .8, 'mist', '#8a8298', .05); air(11., 14.2, 0, 1.3, 4.2, 'steam', '#b8b4c0', .08); air(-5.3, 14.6, 0, 1.1, 2.8, 'steam', '#c0b0a8', .07)
    sky(None, .8, col='#4c4a5c'); sun('core', 1.5, '#eef0ff', size=.35); lamp((5, 84, 22), 90000, '#ffae80', 22, 'AREA', (0, 30, 3)); lamp((3, 40, 15), 1500, '#ffb890', 7, 'AREA', (0, 14, 1)); lamp((-9, -6, 9), 800, '#b9c0ea', 6, 'AREA', (-3, 9, 2)); lamp((9, -5, 8), 760, '#dfe2f4', 6, 'AREA', (3, 9, 2)); lamp((-12, 4, 12), 1200, '#a8b2e0', 5, 'AREA', (-9, 17, 4)); lamp((12, 4, 12), 1200, '#b8c4e8', 5, 'AREA', (12, 17, 4)); [lamp((s * 6, 14, 17), 2600, '#a9b0dc', 8, 'AREA', (s * 14, 32, 8)) for s in (-1, 1)]
    return dict(far=dict(y=95, w=2400, soft=.25, q=66, hot=.9), rock=dict(y=58, w=1900, soft=.5, q=66, move=dict(mode='bob', ax=.06, deg=.25, rate=.25)), bay=dict(y=39, w=2100, q=58, soft=.5), nave=dict(y=26, w=2100, q=58, soft=.5), gate=dict(y=16.8, w=2400, q=62, soft=.3), tier=dict(y=9.6, w=2300, q=70, soft=.2), front=dict(y=7.0, w=2500, q=72, hi=.16), near=dict(y=5.2, w=2700, q=60), ground=0)

if __name__ == '__main__':
    # a set may live in its own file tools/forge/st_<key>.py with a function of that name; it wins over the one above. only=near,crowd redoes those parts of the last run
    a = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=') for x in sys.argv[1:] if '=' in x); key, out = a[0], a[1]; spp = int(a[2]) if len(a) > 2 else 40; w = int(a[3]) if len(a) > 3 else 2400; t = time.time(); start(); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'st_{key}.py'); os.makedirs(out, exist_ok=True)
    build = getattr(__import__('st_' + key), key) if os.path.exists(f) else globals()[key]; order = build(); print('built', round(time.time() - t), 's'); sys.stdout.flush(); render_layers(key, out, order, spp, width=w, only=kw['only'].split(',') if 'only' in kw else None); print('done', key, round(time.time() - t), 's')
