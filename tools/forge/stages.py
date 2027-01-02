"""stages.py <key> <outdir> [spp] [width]: the nine arenas."""
import sys, os, time
sys.path.insert(0, os.path.dirname(__file__))
from stagekit import *

def library():
    wood, dark = tx('dark_wood', 1.6, '#c98a5a', gloss=(.25, .6)), tx('dark_wood', 1.4, '#7a4a30', gloss=(.3, .65)); gold = pm('gold', '#d8a23e', .28, 1); stone = tx('plastered_wall', 3, '#c9a98a'); marb = tx('marble_01', 2.5, '#e8dccb', gloss=(.12, .4))
    ground(tx('herringbone_parquet', 2.2, '#d9a273', gloss=(.12, .42), bump=.5)); pal = [pm(f'bk{i}', c, .55) for i, c in enumerate(('#6e1f1f', '#1f3a5c', '#254d33', '#7a5a22', '#3a2350', '#8a3b1e', '#21404a', '#cdb48a', '#4a1b2c', '#2b2b38'))]
    # carpet under the duel
    bx('ground', (44, 3.6, .012), (0, -.2, .004), pm('carpet', '#6d1420', .95, vary=.5)); [bx('ground', (44, .07, .014), (0, -.2 + s * 1.62, .005), gold) for s in (-1, 1)]; [bx('ground', (44, .03, .014), (0, -.2 + s * 1.48, .005), gold) for s in (-1, 1)]
    for i in range(-14, 15): o = bx('ground', (.36, .36, .0135), (i * 1.5, -.2, .005), pm('cg', '#b07a2e', .9), (0, 0, math.pi / 4)); bx('ground', (.2, .2, .0145), (i * 1.5, -.2, .005), pm('carpet2', '#3c0c16', .95), (0, 0, math.pi / 4))
    Y = 11; B = 7.2
    for k in range(-3, 4):                                              # window bays
        cx = k * B; oc = arch_wall('mid', cx - B / 2, cx + B / 2, 12.5, cx, 1.95, 1.2, 6.6, Y, .7, stone, trim=marb, tr=.14); bar = pm('lead', '#1c1512', .5, .6)
        for x in (-1.3, -.65, 0, .65, 1.3): rod('mid', [(cx + x, Y, 1.2), (cx + x, Y, 6.6 + math.sqrt(1.95 ** 2 - x * x))], .035, bar, 6)
        for z in (2.3, 3.4, 4.5, 5.6, 6.6): rod('mid', [(cx - 1.95, Y, z), (cx + 1.95, Y, z)], .03, bar, 6)
        bx('mid', (4.3, .9, .16), (cx, Y - .3, 1.14), marb, bev=.03)
        if R.random() < .7: put('mid', 'potted_plant_02', (cx + R.uniform(-1, 1), Y - .5, 1.22), .8, R.random() * 6)
    for k in range(-4, 4):                                              # bookcases two storeys high between the windows
        cx = (k + .5) * B; w = 2.9; x0 = cx - w / 2
        for z0, zh, yy in ((.0, 4.3, Y - .9), (4.75, 4.2, Y - .55)):
            bx('case', (w + .24, .08, zh), (cx, yy + .34, z0 + zh / 2), dark)
            for sx in (-1, 0, 1): bx('case', (.12, .62, zh), (cx + sx * (w / 2 + .05), yy + .05, z0 + zh / 2), wood, bev=.015)
            bx('case', (w + .5, .8, .16), (cx, yy, z0 + zh + .05), wood, bev=.03); bx('case', (w + .3, .7, .22), (cx, yy, z0 + .11), wood, bev=.03); n = 8
            for i in range(n):
                z = z0 + .24 + i * (zh - .3) / n; bx('case', (w, .5, .035), (cx, yy + .05, z - .02), wood)
                for s in (-1, 1): a = cx - w / 2 + .05 if s < 0 else cx + .07; books('case', a, a + w / 2 - .12, z, yy + .28, .36, (zh - .3) / n - .06, pal)
        for zz, hh in ((4.3, .5),): bx('rail', (B - 3.9 + .6, 1.5, .18), (cx, Y - 1.3, zz + .32), dark, bev=.03)
        for i in range(12): x = cx - w / 2 - .2 + (w + .4) * i / 11; lathe('rail', [(.02, 4.7), (.045, 4.85), (.02, 5.0), (.03, 5.35), (.02, 5.5)], (x, Y - 2.0, 0), gold, 10)
        rod('rail', [(cx - w / 2 - .3, Y - 2.0, 5.53), (cx + w / 2 + .3, Y - 2.0, 5.53)], .045, wood, 12)
        for s in (-1, 1): lathe('rail', [(.34, 0), (.34, .25), (.25, .35), (.24, .5), (.21, 4.0), (.27, 4.1), (.33, 4.25), (.33, 4.5)], (cx + s * (w / 2 + .35), Y - 1.9, 0), marb, 28)
    for s, x in ((1, -3.4), (-1, 11)):                                  # rolling ladders
        for q in (-.24, .24): rod('rail', [(x + q, Y - 2.5, .05), (x + q, Y - 1.45, 4.3)], .028, wood, 8)
        for i in range(13): t = (i + .6) / 13.5; rod('rail', [(x - .24, Y - 2.5 + 1.05 * t, 4.3 * t), (x + .24, Y - 2.5 + 1.05 * t, 4.3 * t)], .02, wood, 8)
    for i in range(-6, 7): bx('mid', (.35, 14, .5), (i * 3.6, 5, 11.9), dark, bev=.04)
    for j in range(3): bx('mid', (50, .35, .5), (0, 2 + j * 4, 11.8), dark, bev=.04)
    bx('mid', (50, 16, .2), (0, 4, 12.3), dark)
    # reading hall between the wall and the fight
    for x in (-10.8, -3.6, 3.6, 10.8): put('lamp', 'lantern_chandelier_01', (x, 6.5, 6.0), 1.5); rod('lamp', [(x, 6.5, 7.4), (x, 6.5, 12)], .02, gold, 6); lamp((x, 6.5, 6.5), 160, '#ffb066', .25)
    for x, a in ((-13.5, 'gothic_statue'), (-6.9, 'marble_bust_01'), (0.0, 'vintage_grandfather_clock_01'), (6.9, 'marble_bust_01'), (13.5, 'horse_statue_01')):
        y = 5.2; h = {'marble_bust_01': .95, 'gothic_statue': 1.9, 'horse_statue_01': 1.3}.get(a, 2.5); b = 0 if 'clock' in a else 1.25
        if b: lathe('near', [(.5, 0), (.5, .12), (.40, .2), (.38, 1.0), (.46, 1.12), (.46, 1.25)], (x, y, 0), marb, 8)
        put('near', a, (x, y, b), h, 0 if 'horse' not in a else .6)
    for x in (-10.3, -3.5, 3.5, 10.3):                                  # lamp-lit desks stacked with reading
        bx('near', (2.5, .95, .08), (x, 4.9, .86), wood, bev=.02); [bx('near', (.12, .8, .84), (x + s * 1.1, 4.9, .42), dark, bev=.02) for s in (-1, 1)]; bx('near', (2.1, .06, .5), (x, 4.8, .58), dark)
        for q in range(5): put('near', 'book_encyclopedia_set_01', (x + R.uniform(-.95, .95), 4.9 + R.uniform(-.2, .2), .9), None, R.random() * 6, s=1.15)
        g = pm('shade', '#1f8a55', .2, 0, .5); lx = x + .55; lathe('near', [(.11, .9), (.1, .93), (.018, .95), (.018, 1.28)], (lx, 4.75, 0), gold, 20); o = add('near', setm(sphere('sh', .18, (lx, 4.75, 1.3), 24, 12, (1.35, .7, .55)), g)); lamp((lx, 4.6, 1.18), 14, '#ffd89a', .06)
    sky('belfast_sunset_puresky', 1.2, 1.6, vis=1.1, tint=(1.5, .82, .42)); 
    for k in range(-3, 4): lamp((k * B, Y + 2.2, 5.2), 900, '#ff9a4e', 3.6, 'AREA', (k * B * .9, 0, .3), 6)
    lamp((-8, -7, 9), 620, '#ffd9b0', 5, 'AREA', (0, 5, 2)); lamp((9, -6, 8), 300, '#a8b4ff', 5, 'AREA', (2, 6, 2))
    return dict(far=60, mid=11, case=9.9, rail=8.9, lamp=6.5, near=5, ground=0)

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
    floor('asphalt_02', 3.2, '#8b8994', gloss=.32, puddles=[(-4.9, 1.2, 1.5, 1), (2.6, -1.0, 1.15, .9), (6.4, 2.4, 1.8, 1), (-8.6, -.7, 1.3, .9), (-.4, 3.2, 1.5, .85), (3.4, 6.6, 1.6, 1)], cover=.05, rain=1, mark='crack', relief=.014,
          b=dict(name='slate_floor', size=2.4, tint='#9a98a2', gloss=.28, where=lambda X, Y: rect(X, Y, -99, 99, 4.4, 99) * (1 - road(X, Y))))
    for i in range(-6, 7): line(i * 2.6 - .7, 3.3, i * 2.6 + .7, 3.3, .12, '#b9b4a4')
    for x in (-7.4, 7.4): [paint([(x + q - .22, -1.4), (x + q + .22, -1.4), (x + q + .22, 2.3), (x + q - .22, 2.3)], '#b4b0a2') for q in (-1.1, -.37, .37, 1.1)]
    hoop(1.0, 1.7, .33, .05, '#4a4b50', gloss=.5); hoop(1.0, 1.7, .18, .04, '#4a4b50', gloss=.5); paint([(-3.3, -1.9), (-1.5, -1.7), (-1.55, .5), (-3.25, .35)], '#3a3a40', gloss=.3)
    conc, kerb = grime(tx('concrete_wall_008', 3.5, '#85838a'), .7), grime(tx('concrete_wall_008', 2.5, '#8f8c94'), .6); brick, dark = grime(tx('brick_wall_10', 2.4, '#b08a7a'), .55), grime(tx('brick_wall_10', 2.2, '#77706e'), .6); tile, plas, tin = grime(tx('concrete_tile_facade', 3., '#9aa0a8'), .6), grime(tx('plastered_wall', 3, '#8f8672'), .75), grime(tx('corrugated_iron_02', 2., '#8a8f94'), .6)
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
                interior(l, cx, y + .26, iw, 2.6, d, kind, z=.34); bx(l, (iw, .22, .34), (cx, y + .22, .17), trim, bev=.01); k = max(3, int(iw / 1.05)); [qb(l, (.06, .1, 2.62), (cx - iw / 2 + i * iw / k, y + .22, 1.64), iron) for i in range(k + 1)]; [qb(l, (iw, .1, .06), (cx, y + .22, z), iron) for z in (.36, 2.35, 2.95)]; dx = cx + iw / 2 - iw / k / 2; qb(l, (iw / k - .08, .05, .3), (dx, y + .2, .55), iron); rod(l, [(dx - .3, y + .1, 1.1), (dx - .3, y + .1, 1.55)], .014, steel, 6)
                lamp((cx, y - .9, 2.5), 16, '#ffd9ac', .5)                                                                                    # the shop's light falls on the pavement and on backs
            if awn:
                a0, a1, N_ = cx - iw / 2 - .1, cx + iw / 2 + .1, 12
                for i in range(N_): u0, u1 = a0 + (a1 - a0) * i / N_, a0 + (a1 - a0) * (i + 1) / N_; um = (u0 + u1) / 2; o = from_data('aw', [(u0, y - .05, 3.12), (u1, y - .05, 3.12), (u1, y - .62, 2.84), (u0, y - .62, 2.84), (u1, y - 1.15, 2.62), (u0, y - 1.15, 2.62), (u1, y - 1.16, 2.45), (um, y - 1.16, 2.38), (u0, y - 1.16, 2.45)], [(0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7, 8)], False); solidify(o, .008, 0); add(l, setm(o, pm('aw' + awn[i % 2], awn[i % 2], .85, vary=.5)))
                [rod(l, [(x, y, 2.5), (x, y - 1.12, 2.6)], .014, iron, 5) for x in (a0 + .05, a1 - .05)]
            for a, z, b, c in W: flatwin(l, a, y, z, b, c, lit); bx(l, (b + .26, .22, .09), (a, y - .05, z - c / 2 - .06), trim, bev=.01); bx(l, (b + .3, .1, .2), (a, y - .02, z + c / 2 + .1), trim, bev=.01)
            for a, z, b, c in W:
                if R.random() < .24: put(l, 'exterior_aircon_unit', (a + R.choice((-.1, .1)), y - .32, z - c / 2 - .72), .52, 0)
            if pipe: x = cx - w / 2 + .5; rod(l, [(x, y - .1, .1), (x, y - .1, h - .4)], .055, iron, 8); [qb(l, (.18, .12, .05), (x, y - .08, z), iron) for z in np.arange(1., h, 1.6)]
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
    house('shop', 7.4, 12.8, 3.39, 11.5, brick, 'cafe', lambda l, x, y, z: tube_sign(l, 'open late', (x, y, z + .02), .56, '#ffb070'), deg=-45, n=2, d=1.3, pipe=False)
    house('shop', 11.2, 11.6, 5.2, 11.5, brick, 'cafe', deli, n=3, awn=('#3a3040', '#9a8c78'))
    house('shop', 16.1, 11.6, 4.6, 7.4, conc, 'server', lambda l, x, y, z: tube_sign(l, '24/7', (x, y, z + .02), .62, '#66c4ff', 'Monoton-Regular.ttf', buzz=True), n=2); house('shop', 20.6, 11.6, 4.4, 11, tile, 'shut', box('CACHE REPAIRS', .34, '#5a2420', '#b8b2a4', 0), tag=('hello world', '#5a7a8a', .6))
    for i, z in enumerate((4.1, 7.1, 10.1)):                                 # fire escape on the corner house
        bx('shop', (2.9, .95, .05), (11.4, 11.05, z), iron); [rod('shop', [(9.95 + k * .242, 10.6, z), (9.95 + k * .242, 10.6, z + .95)], .010, iron, 4) for k in range(13)]; rod('shop', [(9.95, 11.5, z + .95), (9.95, 10.6, z + .95), (12.85, 10.6, z + .95), (12.85, 11.5, z + .95)], .02, iron, 6)
        if i < 2: [rod('shop', [(10.3 + (i % 2) * 2, yy, z), (12.3 - (i % 2) * 2, yy, z + 3)], .03, iron, 5) for yy in (10.75, 11.2)]; [qb('shop', (.24, .45, .03), (10.3 + (i % 2) * 2 + (k + .5) * .2 * (1 - 2 * (i % 2)), 10.97, z + (k + .5) * .3), iron) for k in range(10)]
    for a, b, z0, z1, y in ((-14, -3, 5.9, 6.6, 10.2), (-3, 8, 7.2, 6.9, 11.4), (8, 19, 6.3, 6.0, 10.6)): [rod('shop', [(a + (b - a) * t, y, z0 + (z1 - z0) * t - (.55 + .12 * q) * 4 * t * (1 - t) + q * .22) for t in np.linspace(0, 1, 13)], .016, pm('cable', '#0b0b0e', .8), 5) for q in range(2)]
    # the side street: fronts run back on the right, a house steps out on the left, signs hang over it one behind the other
    house('side', 6.25, 17.3, 6.4, 10.5, brick, 'noodle', None, deg=-90, n=4, awn=('#5a4a2c', '#8f8672'), d=1.8); house('side', 6.05, 23.6, 6.0, 13, plas, 'workshop', None, deg=-90, n=3, d=1.8); house('side', -1.1, 20.5, 6.6, 12, tile, 'flat', box('LOCAL HOST HOTEL', .34, '#e8dcc4', '#3a2430', 0), n=5, lit=.45)
    blade('side', 'NOODLES', 5.35, 15.6, 5.2, .42, '#2a1a14', '#d09a52', 1.7); blade('side', 'AGENT', 5.3, 18.8, 6.4, .46, '#e8e2d4', '#2c4a5c', 1.5); blade('side', 'BOOKS', 5.1, 22.2, 5.0, .5, '#d8d0bc', '#5a2c34', 1.5); blade('side', 'ROOMS', 2.6, 20.0, 6.6, .42, '#2a2420', '#b8b09a', 1.5)
    for y, z in ((14.6, 5.6), (19.5, 6.0)):                                  # bulbs on a cable across the street
        P = [(1.4 + 4.7 * t, y, z - .5 * 4 * t * (1 - t)) for t in np.linspace(0, 1, 12)]; rod('side', P, .012, night, 4); [add('side', setm(sphere('bb', .05, (a, b, c - .08), 8, 6), pm('bulb', '#ffc98c', .4, 0, 8))) for a, b, c in P[1:-1]]; lamp((3.7, y, z - 1), 60, '#ffc890', .5)
    for y in (17, 24): x = 1.9; rod('side', [(x, y, 0), (x, y, 5.2), (x + .9, y, 5.5)], .05, iron, 7); qb('side', (.5, .2, .06), (x + .9, y, 5.46), pm('led', '#ffe2b8', .4, 0, 12)); lamp((x + .9, y, 5.2), 130, '#ffcf9a', .3)
    for x, y in ((2.1, 15.6), (5.0, 21.5)): bx('side', (1.5, 3.6, .55), (x, y, .55), pm('car%d' % int(y), ('#39424c', '#4a2e30')[int(y) % 2], .25, .5, coat=.6), bev=.14); bx('side', (1.3, 1.9, .5), (x, y + .1, 1.05), pm('carg', '#0c0e12', .08), bev=.16); [bx('side', (.26, .03, .1), (x + s * .55, y - 1.81, .66), pm('tail', '#ff3020', .4, 0, 3)) for s in (-1, 1)]; [add('side', setm(cyl('wh', .3, .2, (x + s * .7, y + q, .3), (0, math.pi / 2, 0), 18), night)) for s in (-1, 1) for q in (-1.15, 1.15)]
    # elevated line across the end of the street, with a train of its own
    for z in (6.1, 7.5): bx('via', (60, .3, .22), (0, 30, z), iron)
    for i in range(36): x = -30 + i * 1.7; rod('via', [(x, 29.9, 6.1), (x + .85, 29.9, 7.5), (x + 1.7, 29.9, 6.1)], .06, iron, 5); qb('via', (.08, .1, 1.3), (x, 29.85, 6.8), iron)
    bx('via', (60, 4, .3), (0, 32, 6.1), iron); [bx('via', (.5, .5, 6), (x, 30.2, 3), iron, bev=.03) for x in (-12, -3.4, 1.0, 7.2, 15)]; [bx('via', (1.5, .7, .5), (x, 30.2, 5.8), iron, bev=.05) for x in (1.0, 7.2)]
    for c in range(3):
        x = c * 9.4 - 9.4; bx('tram', (9.1, 2.4, 2.7), (x, 33, 8.9), pm('tr', '#7c8288', .35, .6), bev=.12); bx('tram', (9.12, 2.42, .22), (x, 33, 8.05), pm('trb', '#8a3a34', .4, .2)); [bx('tram', (1.25, .05, .95), (x + (q - 2.5) * 1.45, 31.78, 9.15), pm('trw', '#ffe0b0', .4, 0, 2.2), bev=.02) for q in range(6)]; [lathe('tram', [(.0, 0), (.15, .02), (.2, .3), (.06, .42), (.1, .52), (.08, .66), (0, .7)], (x + R.uniform(-3.8, 3.8), 31.75, 8.72), night, 10) for _ in range(4)]
    # mid and far city: real window grids, mostly dark
    gl = [pm('g%d' % i, c, .5, 0, e) for i, (c, e) in enumerate((('#ffc27a', 1.1), ('#ffd9a8', .8), ('#9fb8d8', .7), ('#c8d4e0', .55), ('#ff9f6a', .9)))]
    for i in range(12): x = -34 + i * 6.2 + R.uniform(-1, 1); tower('tow', x, 50 + R.uniform(-5, 5), R.uniform(4, 5.8), 5, R.uniform(13, 27) * (.8 if 3 < x < 9 else 1), tw, gl, 1.25, .26)
    for i in range(24): x = -74 + i * 6.4 + R.uniform(-1.5, 1.5); tower('far', x, 88 + R.uniform(-6, 6), R.uniform(4.5, 8), 5, R.uniform(18, 52), tw, gl, 1.7, .22)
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
    for x, r in ((2.5, .1), (4.55, -.12)): put('near', 'concrete_road_barrier', (x, 5.5, 0), .82, r); add('near', setm(sphere('hz', .07, (x, 5.5, .96), 12, 8), pm('hazard', '#ff9a30', .4, 0, 7))); lathe('near', [(.09, .8), (.09, .9), (.05, .9)], (x, 5.5, 0), night, 12); live('near', x, 5.5, .96, .3, .3, 'blink', .8 + x * .05)
    for x, s in ((-10.9, 1), (11.9, -1)): rod('near', [(x, 5, 0), (x, 5, 4.5), (x + .15 * s, 5, 4.85), (x + .9 * s, 5, 4.98)], .05, iron, 10); lathe('near', [(.13, 0), (.13, .5), (.075, .62), (.05, .64)], (x, 5, 0), iron, 14); bx('near', (.62, .24, .09), (x + 1.1 * s, 5, 4.97), iron, bev=.02); qb('near', (.5, .18, .03), (x + 1.1 * s, 5, 4.915), pm('led', '#ffe2b8', .4, 0, 12)); lamp((x + 1.1 * s, 5, 4.75), 170, '#ffcf9a', .25)
    x = 6.35; rod('near', [(x, 4.9, .1), (x, 4.9, 3.6)], .05, iron, 10); lathe('near', [(.11, .1), (.11, .5), (.06, .6)], (x, 4.9, 0), iron, 12); bx('near', (.3, .24, .86), (x, 4.78, 3.2), night, bev=.03)      # traffic light at the corner
    for k, (c, e_) in enumerate((('#ff3a28', 6), ('#3a2c14', 0), ('#14301f', 0))): add('near', setm(cyl('tl', .09, .04, (x, 4.65, 3.47 - k * .27), (math.pi / 2, 0, 0), 20), pm('tl' + c, c, .4, 0, e_))); lathe('near', [(.0, 0), (.115, .0), (.115, .02), (0, .02)], (x, 4.72, 3.57 - k * .27), night, 16)
    bx('near', (.62, .03, .18), (x + .05, 4.84, 2.62), pm('stn', '#2c4a5c', .5)); text('near', 'LATENT ST', (x + .05, 4.82, 2.62), .11, pm('stt', '#c8ccc8', .6), depth=.001, font='Oswald.ttf')
    put('near', 'fire_hydrant', (-3.4, 4.95, .12), .78, .5); put('near', 'metal_trash_can', (7.3, 4.95, .12), .95, .4); [put('near', 'trashbag', (a, b, .12), c, r) for a, b, c, r in ((7.95, 5.0, .5, .3), (8.4, 5.1, .42, 2.1), (-8.5, 4.95, .46, 1.))]; put('near', 'cardboard_box_01', (-9.1, 5.0, .12), .34, .6); put('near', 'utility_box_01', (-7.3, 5.05, .12), 1.1, 0)
    c = Cast('street', 10, seed=3); [q.update(act=a) for q, a in zip(c, ('stand', 'fold', 'phone', 'rail', 'stand', 'clap', 'pocket', 'rail', 'fold', 'phone'))]
    crowd(key, c, [(-12.3, 1.2, 6.2, .12, 13), (5.9, 12.5, 6.2, .12, 7), (1.9, 5.2, 6.6, 0, 3), (-12.5, 1.0, 7.2, .12, 9), (6.1, 12.8, 7.3, .12, 5)], lite=16, mid=.6, lum=.05)
    end_walls('barrier'); air(3.3, 13.2, 0, 1.5, 3.4, 'steam', alpha=.13); air(-9.2, 9.6, 2.6, 1.0, 2.0, 'steam', alpha=.10); air(0, 9.4, 0, 30, .8, 'mist', alpha=.07)
    sky('shanghai_bund', .30, 2.2, tint=(.75, .74, 1.0)); sun(key, 1.8, '#c8d2f4', size=.3); lamp((-9, -6, 9), 560, '#cfccf4', 6, 'AREA', (0, 6, 1)); lamp((9, -5, 8), 520, '#c8e0f8', 6, 'AREA', (2, 7, 1)); lamp((3.5, 9, 14), 900, '#aeb8e0', 5, 'AREA', (4, 22, 2)); lamp((0, 20, 34), 9000, '#8f94c8', 16, 'AREA', (0, 50, 10))
    return dict(far=dict(y=88, soft=1.2), tow=dict(y=50, soft=1.2), tram=dict(y=33, move=dict(mode='pass', x0=42, x1=-42, every=25, dur=7)), via=30, side=19, shop=12, mid=8.6, near=5, ground=0)

def observatory():
    marb = tx('marble_01', 2.4, '#b9bede', gloss=(.1, .4)); stone = tx('slate_floor', 3.2, '#9aa0c8', gloss=(.12, .5)); ground(stone); brass = pm('brass', '#c99a45', .25, 1); white = tx('plastered_wall', 3, '#c9cdea', bump=.4); roof = pm('domem', '#b8c2e6', .28, .75); rockm = tx('aerial_rocks_02', 9, '#7a80a8'); glow = room('wglow', '#ffbe6a', 5, .5)
    for r, w in ((3.1, .1), (2.2, .06), (4.0, .05)):                      # brass star chart set into the floor
        for cx in (-9, 0, 9): o = add('ground', setm(torus('ring', r, w / 2, (cx, 1.2, .0), 64, 6), brass))
    for cx in (-9, 0, 9): [bx('ground', (.035, 6.2, .01), (cx, 1.2, .004), brass, (0, 0, a * math.pi / 8)) for a in range(8)]
    ridge('ridge2', 70, 17, rockm, 3.3); ridge('ridge1', 42, 7.5, rockm, 8.1)
    def obs(x, y, r, s):
        lathe('dome', [(r * 1.08, 0), (r * 1.08, .5), (r, .6), (r, r * .8), (r * 1.06, r * .84), (r * 1.06, r * .95)], (x, y, 0), white, 48); d = sphere('d', r, (x, y, r * .95), 48, 24); delete_low(d, r * .95); add('dome', setm(d, roof)); add('dome', setm(torus('rr', r * 1.01, .09, (x, y, r * .97), 48, 8), brass))
        for k in range(14): a = -math.pi / 2 + (k - 6.5) * .22; bx('dome', (.06, .06, r * .86), (x + math.cos(a) * r * 1.0, y + math.sin(a) * r * 1.0, r * .36), white)
        for k in range(-3, 4): a = -math.pi / 2 + k * .36; bx('dome', (.55, .1, 1.3), (x + math.cos(a) * r, y + math.sin(a) * r, r * .42), glow, (0, 0, a + math.pi / 2))
        sl = [(x + s * math.sin(t) * .45 * r * 1.01, y - math.cos(t) * r * 1.01 * .9, r * .95 + math.sin(t) * r) for t in np.linspace(.1, 1.45, 14)]; rod('dome', sl, .42 * r / 4, pm('slit', '#0a0c1c', .6), 8)
        a = V((s * .42, -.62, .66)).normalized(); c = V((x, y, r * 1.1)); rod('dome', [c + a * r * .5, c + a * r * 1.45], r * .17, pm('tube', '#e8ebff', .25, .3), 24); rod('dome', [c + a * r * 1.38, c + a * r * 1.47], r * .19, brass, 24); rod('dome', [c + a * r * .9, c + a * r * .96], r * .185, brass, 24); lamp((x, y - r - 2.5, 1.5), 260, '#ffc070', .6)
    obs(-15, 27, 6.2, 1); obs(14, 29, 7.4, -1); obs(.5, 36, 4.6, 1)
    for i in range(-5, 6):                                              # colonnade with an iron star ring over every bay
        x = i * 4.6 + 2.3; lathe('col', [(.52, 0), (.52, .25), (.42, .34), (.36, .5), (.31, 5.2), (.38, 5.3), (.5, 5.5), (.5, 5.7)], (x, 11, 0), marb, 32)
    bx('col', (60, 1.1, .55), (0, 11, 5.98), marb, bev=.04); bx('col', (60, 1.4, .18), (0, 11, 6.33), marb, bev=.04)
    for i in range(-5, 6): lx = i * 4.6; rod('col', [(lx, 11, 5.7), (lx, 11, 4.9)], .02, brass, 6); add('col', setm(sphere('lg', .2, (lx, 11, 4.72), 16, 10), pm('lg', '#ffd9a0', .4, 0, 10))); add('col', setm(torus('lr', .27, .02, (lx, 11, 4.72), 24, 6, rot=(math.pi / 2, 0, 0)), brass)); lamp((lx, 10.4, 4.6), 70, '#ffc27a', .2)
    for x in np.arange(-27, 27, .42): lathe('bal', [(.05, .2), (.1, .3), (.05, .42), (.07, .75), (.05, .86)], (x, 9, 0), marb, 10)
    bx('bal', (56, .3, .16), (0, 9, .95), marb, bev=.03); bx('bal', (56, .34, .2), (0, 9, .1), marb, bev=.03)
    for cx, s in ((-6.6, 1), (6.6, -1)):                                 # brass telescopes
        rod('near', [(cx, 5, 1.55), (cx + .55, 4.7, 0)], .05, brass, 8); rod('near', [(cx, 5, 1.55), (cx - .55, 4.7, 0)], .05, brass, 8); rod('near', [(cx, 5, 1.55), (cx, 5.6, 0)], .05, brass, 8); d = V((s * .8, 0, .55)).normalized(); c = V((cx, 5, 1.72)); rod('near', [c - d * .8, c + d * 1.15], .14, pm('tube2', '#1f2a5a', .3, .5), 20); rod('near', [c + d * 1.0, c + d * 1.3], .18, brass, 20); rod('near', [c - d * 1.05, c - d * .75], .07, brass, 14)
    lathe('near', [(.7, 0), (.7, .15), (.5, .25), (.3, .9), (.45, 1.05)], (0, 5.4, 0), marb, 28); add('near', setm(sphere('sun', .26, (0, 5.4, 1.9), 24, 14), pm('sun', '#ffc45a', .4, 0, 9))); lamp((0, 4.8, 1.9), 60, '#ffc060', .2)   # orrery
    for r, t, c in ((.55, .3, '#8fb4ff'), (.85, -.35, '#e08a5a'), (1.2, .2, '#9fe0c0')): add('near', setm(torus('o', r, .014, (0, 5.4, 1.9), 48, 6, rot=(t, t * .7, 0)), brass)); add('near', setm(sphere('p', .085 + r * .04, (r * .9, 5.1, 1.9 - t * r * .5), 16, 10), pm('pl' + c, c, .5)))
    for x in (-11.5, 11.5): put('near', 'gothic_statue', (x, 5.2, .6), 2.1, 0); bx('near', (1, 1, .6), (x, 5.2, .3), marb, bev=.04)
    sky('rogland_clear_night', .6, .6, vis=1.5, tint=(.28, .42, 1.15)); lamp((-18, -8, 22), 9000, '#a8bcff', 8, 'AREA', (4, 14, 0)); lamp((8, -6, 8), 260, '#ffd9a0', 5, 'AREA', (2, 7, 1)); lamp((-40, 20, 40), 60000, '#8fa4ff', 20, 'AREA', (0, 60, 5))
    return dict(far=90, ridge2=68, ridge1=40, dome=25, col=11, bal=9, near=5, ground=0)

def mast(x, y, h):
    m, k = pm('mst', '#3a3f48', .4, .8), pm('mstl', '#fff2d8', .4, 0, 14)
    for a in (-.7, 0, .7): rod('near', [(x, y, h * .35), (x + a, y + (.5 if a == 0 else -.2), 0)], .035, m, 8)
    rod('near', [(x, y, .2), (x, y, h)], .05, m, 10); rod('near', [(x - .8, y, h), (x + .8, y, h)], .04, m, 8)
    for q in (-.6, 0, .6): bx('near', (.46, .22, .36), (x + q, y - .05, h + .22), m, (.25, 0, 0), .03); bx('near', (.38, .02, .28), (x + q, y - .175, h + .19), k, (.25, 0, 0))
    lamp((x, y - .8, h), 220, '#ffe8c8', .4)
def delete_low(o, z):
    bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.calc_center_median().z < z], context='FACES'); bm.to_mesh(o.data); bm.free()

def launchpad():
    sand = tx('red_sand', 3.2, '#e08a58'); ground(tx('concrete_floor_worn_001', 4, '#c98a66', gloss=(.45, .9))); met = tx('metal_plate', 1.8, '#a89a90', metal=.7, gloss=(.3, .6)); dark = pm('dk', '#2b2422', .5, .6); white = tx('plastered_wall', 4, '#f2ece2', bump=.15); red = pm('rd', '#c8341e', .45); steel = pm('st', '#8a7a70', .4, .8); cliff = tx('aerial_rocks_02', 10, '#c8683c'); hz = pm('hz', '#f0b020', .6)
    for i in range(-20, 21): bx('ground', (1.0, .22, .01), (i * 1.5, 3.4, .004), hz if i % 2 else dark, (0, 0, 0))
    for cx in (-8, 0, 8): add('ground', setm(torus('r', 2.6, .09, (cx, .2, 0), 64, 6), pm('mk', '#e8dccb', .8))); bx('ground', (.2, 1.5, .01), (cx, .2, .004), pm('mk', '#e8dccb', .8)); bx('ground', (1.5, .2, .01), (cx, .2, .004), pm('mk', '#e8dccb', .8))
    ridge('ridge2', 75, 15, cliff, 1.7); ridge('ridge1', 45, 6, cliff, 5.2, rough=1.4); add('ridge1', setm(sheet('dune', 120, 20, lambda u, v: ((u - .5) * 130, 30 + v * 20, -.4 + v * 1.6 + .5 * noise.noise(V((u * 14, v * 3, 2))))), sand))
    def rocket(layer, x, y, h, r):
        lathe(layer, [(r * .55, 1.2), (r, 2.2), (r, h * .72), (r * .97, h * .78), (r * .8, h * .87), (r * .45, h * .95), (r * .12, h * .995), (0, h)], (x, y, 0), white, 48)
        for z in (.34, .36, .6, .72): lathe(layer, [(r * 1.012, h * z), (r * 1.012, h * z + (.5 if z in (.34, .6) else .15))], (x, y, 0), red if z in (.34, .6) else dark, 48)
        for k in range(4): a = k * math.pi / 2 + .5; c, s = math.cos(a), math.sin(a); add(layer, setm(solidify(from_data('fin', [(x + c * r * .9, y + s * r * .9, 1.0), (x + c * r * 2.1, y + s * r * 2.1, .5), (x + c * r * 2.1, y + s * r * 2.1, 2.3), (x + c * r * .95, y + s * r * .95, 5)], [(0, 1, 2, 3)], False), .16, 0), red))
        for k in range(5): a = k * 1.256; lathe(layer, [(.18, 1.5), (.42, .55)], (x + math.cos(a) * r * .5, y + math.sin(a) * r * .5, 0), dark, 18)
        for i in range(5): add(layer, setm(sphere('w', .2, (x - r * .02, y - r * .98, h * (.66 + .016 * i) - i * .1 + i * .55), 14, 10, (1, .35, 1)), pm('port', '#ffd9a0', .2, 0, 4))) if i < 3 else None
    def gantry(layer, x, y, h, w):
        for a in (-1, 1):
            for b in (-1, 1): rod(layer, [(x + a * w, y + b * w, 0), (x + a * w, y + b * w, h)], .12, steel, 6)
        n = int(h / (w * 1.9))
        for i in range(n):
            z0, z1 = i * h / n, (i + 1) * h / n
            for b in (-1, 1): rod(layer, [(x - w, y + b * w, z0), (x + w, y + b * w, z1)], .06, steel, 5); rod(layer, [(x + w, y + b * w, z0), (x - w, y + b * w, z1)], .06, steel, 5)
            bx(layer, (w * 2.2, w * 2.2, .12), (x, y, z1), dark); add(layer, setm(sphere('l', .11, (x - w, y - w, z1 - .3), 8, 6), pm('gl', '#ffe2b0', .4, 0, 22)))
        for z in (.45, .78): bx(layer, (5, .6, .5), (x + 2.6 * (1 if x < 0 else -1), y, h * z), steel)
        add(layer, setm(sphere('bc', .25, (x, y, h + .4), 12, 8), pm('beacon', '#ff2030', .5, 0, 30)))
    gantry('rocket', 9.2, 27, 21, 1.6); rocket('rocket', 14.4, 27, 23, 1.9); rocket('rocket', -25, 30, 17, 1.4)
    for x, w, h, n in ((-9.5, 13, 5.4, 'MEGACLUSTER'), (19.5, 8, 4.2, 'FUEL: TOKENS')):   # bunker halls
        y = 13.2; bx('hall', (w, 4, h), (x, y + 2, h / 2), met, bev=.1); bx('hall', (w + .5, 4.6, .35), (x, y + 2, h), dark, bev=.05)
        for i in range(int(w / 1.3)): bx('hall', (.18, .25, h), (x - w / 2 + (i + .5) * 1.3, y - .05, h / 2), dark, bev=.03)
        text('hall', n, (x, y - .22, h - .85), 1.0 if w > 10 else .62, pm('let', '#fff2e0', .4, 0, 5)); bx('hall', (w * .36, .2, h * .55), (x, y - .1, h * .275), pm('door', '#3a2c26', .5, .5)); [bx('hall', (w * .36, .04, .08), (x, y - .22, .35 + q * .5), hz) for q in range(int(h * .5 / .5))]
        for s in (-1, 1): add('hall', setm(bx('hall', (.5, .1, .3), (x + s * w * .3, y - .3, h * .62), pm('fl', '#ffdca8', .4, 0, 14)), pm('fl', '#ffdca8', .4, 0, 14))); lamp((x + s * w * .3, y - 1.2, h * .6), 220, '#ffc890', .4)
    for x in (4.3, 6.1): lathe('hall', [(1.0, 0), (1.05, .1), (1.05, 3.4), (.9, 3.8), (.45, 4.1), (0, 4.15)], (x, 14, .5), white, 32); [bx('hall', (.1, .1, .6), (x + q * .7, 13.4, .3), dark) for q in (-1, 1)]; lathe('hall', [(1.06, 2), (1.06, 2.35)], (x, 14, .5), red, 32)
    rod('hall', [(-3, 13, 1), (1, 13, 1), (3.2, 13.4, 1.2)], .16, steel, 10); rod('hall', [(-3, 13, 1.5), (1.4, 13, 1.5), (3.2, 13.4, 1.8)], .1, red, 10)
    for x in (-13, 13): mast(x, 6, 4.2)
    for x in (-8.3, -6, 6, 8.3): put('near', 'concrete_road_barrier', (x, 5.6, 0), .85, 0)
    rocks('near', ['namaqualand_boulder_02', 'namaqualand_boulder_05', 'boulder_01'], (-17, -10.8, 10.8, 17), 6.2, (.7, 1.3), seed=4)
    for x in (-3.6, -2.7, 3.2): lathe('near', [(.3, 0), (.32, .05), (.3, .1), (.3, .45), (.32, .5), (.3, .55), (.3, .88), (0, .9)], (x, 5.4, 0), red if x > 0 else pm('brl', '#3a5a6a', .5, .3), 22)
    sky('kloofendal_48d_partly_cloudy_puresky', .75, 2.4, vis=1.35, tint=(1.5, .72, .42)); lamp((-30, -14, 22), 6., '#ffc08a', .03, 'SUN', (4, 12, 0))
    return dict(far=90, ridge2=73, ridge1=40, rocket=26, hall=13.2, near=5.6, ground=0)

def plaza():
    tile = tx('marble_01', 2.2, '#8a6fa8', gloss=(.05, .3)); ground(tile); pk, cy, vi = pm('np', '#ff4fa0', .4, 0, 7), pm('nc', '#4fd8ff', .4, 0, 6), pm('nv', '#9a6bff', .4, 0, 6); fr = pm('fr', '#1a1430', .2, .7); conc = tx('concrete_wall_008', 3, '#b79fd0'); m1 = tx('aerial_rocks_02', 9, '#6a4a8a')
    for i in range(-14, 15): bx('ground', (.035, 40, .008), (i * 1.6, 12, .003), pk)
    for z in (-2.2, -.6, 1.0, 2.6, 4.2, 6, 8, 10.5): bx('ground', (60, .035, .008), (0, z, .003), pk)
    ridge('ridge2', 72, 15, m1, 2.2); ridge('ridge1', 44, 6.5, m1, 6.6)
    def heart(layer, c, s, m, d=.14):
        p = [(16 * math.sin(t) ** 3 / 17, (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)) / 17) for t in np.linspace(0, 2 * math.pi, 33)[:-1]]; o = from_data('h', [(c[0] + a * s, c[1], c[2] + b * s) for a, b in p], [tuple(range(32))], False); solidify(o, d, 0); return add(layer, setm(o, m))
    def phone(layer, x, y, w, h, tilt, kind, z=0):
        M = Matrix.Translation((x, y, z)) @ Matrix.Rotation(tilt, 4, 'Z'); st = {l: len(o) for l, o in LAY.items()}.get(layer, 0); bx(layer, (w, .3, h), (0, 0, h / 2), fr, bev=.1); bx(layer, (w * .93, .02, h * .95), (0, -.16, h / 2), pm('scr', '#2a1450', .3, 0, 1.2)); g = [pm('pg%d' % i, c, .4, 0, 2.6) for i, c in enumerate(('#ff6a9a', '#7a6bff', '#4fc8ff', '#ffb45a'))]
        for q in range(8): bx(layer, (w * .84, .02, h * .052), (0, -.18, h * (.50 + .052 * q)), pm('grad%s%d' % (kind, q), '#' + ''.join('%02x' % int(a + (b - a) * q / 7) for a, b in zip(*[((255, 122, 90), (160, 60, 220)), ((70, 200, 255), (90, 70, 230)), ((255, 90, 160), (255, 190, 90))][kind])), .4, 0, 2.4))
        if kind == 0: add(layer, setm(sphere('sn', w * .17, (0, -.2, h * .68), 24, 12, (1, .1, 1)), pm('sn', '#fff0b0', .4, 0, 5)))
        elif kind == 1: add(layer, setm(torus('inf', w * .12, w * .028, (-w * .13, -.22, h * .7), 32, 8, rot=(math.pi / 2, 0, 0)), pm('wh', '#ffffff', .4, 0, 5))); add(layer, setm(torus('inf', w * .12, w * .028, (w * .13, -.22, h * .7), 32, 8, rot=(math.pi / 2, 0, 0)), pm('wh', '#ffffff', .4, 0, 5)))
        else: heart(layer, (0, -.25, h * .7), w * .2, pm('wh', '#ffffff', .4, 0, 5), .05)
        for i, ww in enumerate((.7, .55, .62)): bx(layer, (w * ww, .02, h * .022), (-w * (.84 - ww) / 2, -.18, h * (.43 - .05 * i)), pm('tx', '#e0d0ff', .4, 0, 2))
        heart(layer, (-w * .32, -.2, h * .2), w * .065, pk, .05); text(layer, ('404K', '1.2M', '999+')[kind], (w * .02, -.2, h * .2), w * .15, pm('wh', '#ffffff', .4, 0, 5), depth=.01); rod(layer, [(-w / 2 - .03, -.17, .12), (-w / 2 - .03, -.17, h - .1), (w / 2 + .03, -.17, h - .1), (w / 2 + .03, -.17, .12)], .035, [pk, cy, vi][kind], 6)
        for o in LAY[layer][st:]: o.matrix_world = M @ o.matrix_world
        lamp((x, y - 2, h * .6), 420, ['#ff6a9a', '#5fb8ff', '#ff8a70'][kind], 1.2)
    for i, (x, h, z) in enumerate(((-19, 8.4, 0), (-10.6, 7.2, 0), (-1.6, 9.6, 0), (7.4, 7.6, 0), (16.4, 9, 0))): phone('phone', x, 15 + (i % 2) * 1.2, h * .5, h, (-.12, .1, 0, -.1, .14)[i], i % 3); bx('phone', (h * .7, 2, .5), (x, 15 + (i % 2) * 1.2, .25), conc, bev=.06)
    for x, z, s, m in ((-14.6, 8.8, .8, pk), (3.1, 10.2, .6, pk), (11.9, 8.2, .9, cy), (-6.2, 9.4, .5, vi)): heart('heart', (x, 11, z), s, m, .3)
    def tree(layer, x, y, h, s):
        bark = tx('dark_wood', 1, '#5a3a4a'); r = random.Random(s); tips = []
        def br(p, d, l, w, k):
            q = p + d * l; rod(layer, [p, p + d * l * .5 + V((r.uniform(-.08, .08), 0, 0)), q], w, bark, 7); tips.append(q) if k < 2 else None
            if k: [br(q, (d + V((r.uniform(-.8, .8), r.uniform(-.6, .6), r.uniform(-.1, .5)))).normalized(), l * .72, w * .62, k - 1) for _ in range(3)]
        br(V((x, y, 0)), V((.05, 0, 1)), h * .36, .15, 3); P = []; F = []; 
        for t in tips:
            for _ in range(95):
                c = t + V((r.gauss(0, .30), r.gauss(0, .28), r.gauss(0, .22))); u = V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(); v = u.cross(V((.3, .9, .2))).normalized() * .06; u *= .06; i = len(P); P += [c - u - v, c + u - v, c + u + v, c - u + v]; F.append((i, i + 1, i + 2, i + 3))
        add(layer, setm(from_data('bl', P, F, False), pm('blossom', '#ff9ac4', .7, 0, .35)))
    for i, x in enumerate((-12.6, -4.6, 4.9, 12.8)): tree('tree', x, 8, 4.6, i + 3); lathe('tree', [(1.0, 0), (1.1, .1), (1.1, .5), (.95, .55), (.9, .45)], (x, 8, 0), conc, 32); add('tree', setm(torus('rg', 1.11, .03, (x, 8, .3), 48, 6), vi)); lamp((x, 7, .6), 130, '#ff8ac0', .6)
    for x in (-8.4, 0.2, 8.6): bx('near', (2.4, .6, .12), (x, 5, .48), conc, bev=.04); [bx('near', (.2, .5, .44), (x + s * .9, 5, .22), fr, bev=.02) for s in (-1, 1)]; bx('near', (2.3, .02, .04), (x, 4.69, .48), cy)
    for x in (-10.8, -4.4, 4.4, 10.8): rod('near', [(x, 5, 0), (x, 5, 3.3), (x + .15, 5, 3.6), (x + .5, 5, 3.7)], .05, fr, 10); add('near', setm(sphere('bl', .2, (x + .62, 5, 3.55), 20, 12), pm('lampw', '#ffd0e8', .4, 0, 10))); lamp((x + .6, 4.6, 3.4), 90, '#ffb0d8', .2)
    sky('the_sky_is_on_fire', .7, 2.9, vis=.75, tint=(1.25, .75, 1.25)); lamp((-9, -6, 9), 420, '#ffc0e0', 6, 'AREA', (0, 6, 1)); lamp((30, 20, 30), 26000, '#ff7ab0', 20, 'AREA', (0, 60, 5))
    return dict(far=90, ridge2=70, ridge1=42, phone=15, heart=11, tree=8, near=5, ground=0)

def runway():
    asp = tx('asphalt_02', 4, '#a8b0bc', gloss=(.3, .8), bump=.6); ground(asp); wh = pm('pw', '#f4f4f0', .6); yl = pm('py', '#f5b81e', .6); cor = pm('cor', '#c8d2de', .35, .6); dk = pm('dkm', '#28323f', .4, .5); glass = pm('glass', '#274a6a', .08, .6); body = pm('body', '#f4f7fb', .2, .1, coat=.6); blue = pm('blu', '#2a78d8', .25, .1, coat=.6); conc = tx('concrete_wall_008', 4, '#d8dce4'); hill = tx('aerial_rocks_02', 10, '#8aa890')
    for i in range(-9, 10): bx('ground', (2.0, .3, .01), (i * 3.6, 1.9, .003), wh)
    bx('ground', (80, .14, .01), (0, 4.2, .003), yl); bx('ground', (80, .14, .01), (0, 4.5, .003), yl)
    for cx in (-9, 9): [bx('ground', (.28, 2.4, .01), (cx + q * .55, -.6, .003), wh) for q in range(-3, 4)]
    text('ground', '365', (0, -.5, .004), 2.2, wh, rot=(0, 0, 0), depth=.002)
    ridge('ridge1', 75, 8, hill, 4.4, rough=.7)
    lathe('tower', [(1.7, 0), (1.35, 1), (1.2, 11), (1.9, 12.4), (2.9, 13)], (-16, 34, 0), conc, 40); lathe('tower', [(2.9, 13), (3.5, 15.4)], (-16, 34, 0), glass, 12); lathe('tower', [(3.8, 15.4), (3.9, 15.8), (2.5, 16.2), (0, 16.4)], (-16, 34, 0), conc, 40); rod('tower', [(-16, 34, 16), (-16, 34, 21)], .1, dk, 6); [bx('tower', (.12, .12, 2.5), (-16 + math.cos(a) * 3.2, 34 + math.sin(a) * 3.2, 14.2), dk) for a in np.linspace(0, 6.28, 13)]
    def hangar(layer, x, y, r, d, name):
        n = 36; arc = lambda a, rr: (x + math.cos(a) * rr, math.sin(a) * rr * .72)
        for k in range(n): a0, a1 = math.pi * k / n, math.pi * (k + 1) / n; p, q, s, t = arc(a0, r), arc(a1, r), arc(a1, r + .25), arc(a0, r + .25); add(layer, setm(from_data('h', [(p[0], y, p[1]), (q[0], y, q[1]), (q[0], y + d, q[1]), (p[0], y + d, p[1]), (t[0], y, t[1]), (s[0], y, s[1]), (s[0], y + d, s[1]), (t[0], y + d, t[1])], [(0, 1, 2, 3), (7, 6, 5, 4), (4, 5, 1, 0)], False), cor))
        rod(layer, [(arc(a, r + .1)[0], y, arc(a, r + .1)[1]) for a in np.linspace(0, math.pi, 41)], .22, blue, 10); add(layer, setm(from_data('back', [(x, y + d, 0)] + [(arc(a, r)[0], y + d, arc(a, r)[1]) for a in np.linspace(0, math.pi, 25)], [(0, i, i + 1) for i in range(1, 25)], False), dk))
        for q in range(1, 5): rod(layer, [(arc(a, r - .1)[0], y + d * q / 5, arc(a, r - .1)[1]) for a in np.linspace(0, math.pi, 31)], .1, dk, 6)
        hz = r * .72; bx(layer, (r * .95, .25, 1.15), (x, y - .25, hz + .75), blue, bev=.05); text(layer, name, (x, y - .42, hz + .75), .8, pm('lw', '#ffffff', .4, 0, 1.5)); [rod(layer, [(x + s * r * .35, y - .1, hz - .2), (x + s * r * .35, y - .1, hz + .4)], .07, dk, 6) for s in (-1, 1)]
        for s in (-.5, 0, .5): bx(layer, (1.6, .3, .1), (x + s * r, y + 3, hz - .9 - abs(s)), pm('tube', '#eaf4ff', .4, 0, 12)); lamp((x + s * r, y + 3, hz - 1.5), 300, '#e8f2ff', .6)
    hangar('hangar', 11, 17, 7, 10, 'HANGAR 365'); hangar('hangar', -24, 19, 6, 9, 'CO-PILOTS')
    def plane(layer, x, y, z, s, k=1.):
        P = lambda a, b, c: (x + s * a * k, y + b * k, z + c * k); L = [(-5.2, .05, 1.05), (-4.6, .3, .95), (-3, .72, .75), (-1, .92, .7), (2, .92, .7), (4.3, .78, .72), (5.4, .5, .62), (6.0, .2, .52), (6.15, .02, .48)]; o = ring_sheet('f', 28, len(L), lambda a, v: P(L[int(round(v * (len(L) - 1)))][0], math.cos(a) * L[int(round(v * (len(L) - 1)))][1], 1.5 + L[int(round(v * (len(L) - 1)))][2] * 1. + math.sin(a) * L[int(round(v * (len(L) - 1)))][1])); add(layer, setm(face_out(o), body))
        for b in (-1, 1): add(layer, setm(solidify(from_data('w', [P(1.9, b * .6, 1.75), P(-.4, b * .6, 1.75), P(-2.5, b * 6.2, 2.25), P(-1.5, b * 6.2, 2.25)], [(0, 1, 2, 3)], False), .16 * k, 0), body)); rod(layer, [P(1.3, b * 2.2, 1.3), P(-.9, b * 2.2, 1.35)], .48 * k, blue, 20); add(layer, setm(solidify(from_data('t', [P(-3.8, b * .2, 2.6), P(-4.9, b * .2, 2.6), P(-5.6, b * 2.2, 2.8), P(-5.0, b * 2.2, 2.8)], [(0, 1, 2, 3)], False), .1 * k, 0), body))
        add(layer, setm(solidify(from_data('v', [P(-3.1, 0, 3.0), P(-5.0, 0, 2.8), P(-6.0, 0, 5.0), P(-5.1, 0, 5.0)], [(0, 1, 2, 3)], False), .12 * k, 0), blue)); bx(layer, (1.1 * k, 1.3 * k, .32 * k), P(5.15, 0, 2.5), glass, (0, -.2 * s, 0), bev=.05)
        for i in range(13): bx(layer, (.2 * k, .05, .26 * k), P(-2.7 + i * .52, -.915, 2.45), glass)
        bx(layer, (8 * k, .03, .12 * k), P(.4, -.935, 2.12), blue); [(rod(layer, [P(a, b, 1.5), P(a, b, .35)], .07 * k, dk, 8), add(layer, setm(torus('wh', .22 * k, .13 * k, P(a, b, .32), 20, 10, rot=(math.pi / 2, 0, 0)), pm('tyre', '#15171b', .8)))) for a, b in ((4.3, 0), (-.6, -1.1), (-.6, 1.1))]
    plane('plane', -7.5, 15.5, 0, 1, .92); plane('sky1', 16, 60, 24, -1, 1.1)
    for x in (-14.5, 3.4): bx('near', (2.5, 1.2, .6), (x, 6.4, .55), yl, bev=.08); bx('near', (.9, 1.1, .75), (x + .7, 6.4, 1.2), yl, bev=.06); bx('near', (.7, 1.12, .45), (x + .72, 6.4, 1.28), glass); [add('near', setm(torus('wh', .2, .12, (x + a, 5.85, .3), 20, 10, rot=(math.pi / 2, 0, 0)), pm('tyre', '#15171b', .8))) for a in (-.8, .8)]; [bx('near', (.6, .5, .42), (x - .8 + q * .62, 6.4, 1.06), R.choice([blue, dk, pm('bag', '#b04a3a', .6)]), bev=.05) for q in range(2)]
    for x in (-9.6, -5.8, -1.6, 6.9, 10.3): lathe('near', [(.2, 0), (.2, .05), (.15, .06), (.03, .62), (0, .63)], (x, 5.2, 0), pm('cone', '#ff6a1e', .6), 16); lathe('near', [(.113, .24), (.077, .4)], (x, 5.2, 0), pm('pw', '#f4f4f0', .6), 16)
    for x in (-11.8, 12.6): mast(x, 6.6, 4.4)
    for i in range(-10, 11): add('near', setm(sphere('rl', .09, (i * 1.7, 5.0, .07), 12, 8), pm('rl', '#4fb0ff', .3, 0, 12)))
    sky('kloofendal_48d_partly_cloudy_puresky', .9, .2, vis=1.5, tint=(.9, 1, 1.12)); lamp((-20, -25, 32), 5., '#fff0d8', .02, 'SUN', (4, 12, 0))
    return dict(far=95, sky1=60, ridge1=72, tower=33, hangar=17, plane=14.5, near=5.6, ground=0)

def trench():
    sand = tx('sand_03', 3, '#9fc0c8'); ground(sand); rk = tx('aerial_rocks_02', 5, '#5a8aa0'); m2 = tx('aerial_rocks_02', 9, '#3a6a88'); kelp = pm('kelp', '#2f7a4a', .6, vary=.5); kelp2 = pm('kelp2', '#1f5a48', .6, vary=.5); cy = pm('cyl', '#3fe0ff', .4, 0, 10)
    ridge('ridge2', 55, 15, m2, 9.3, rough=1.6); ridge('ridge1', 30, 7, m2, 3.9, rough=1.8)
    for x in (-17.5, -16.2, -14.9, -5.8, -4.5, -3.2, 6.6, 7.9, 9.2, 18, 19.3): rack('rack', x, 14 + R.uniform(-.2, .2), R.uniform(3.4, 4.8), 1.2)   # drowned data centre
    for x in (-9.9, 2.0, 13.4): rack('rack', x, 14.4, 3.2, 1.2); LAY['rack'][-1].matrix_world
    for a, b in ((-14.5, -5.8), (-3, 6.6), (9.3, 18)): rod('rack', [(a, 14, 2.6), (a * .7 + b * .3, 13.6, 1.0), (a * .3 + b * .7, 13.6, 1.2), (b, 14, 2.9)], .07, pm('hose', '#1a2a34', .6), 8); rod('rack', [(a, 14, 1.9), (a * .6 + b * .4, 13.3, .25), (b, 14, 2.0)], .05, cy, 8)
    for x in (-22, -11.8, -.6, 11.4, 22): put('rack', R.choice(['namaqualand_cliff_02', 'coast_rocks_05']), (x, 18.5, -.6), R.uniform(2.2, 3.2), R.random() * 6)
    def weed(layer, x, y, h, m, s):
        r = random.Random(s)
        for q in range(r.randint(3, 6)):
            a, hh, p0 = r.uniform(0, 6), h * r.uniform(.55, 1), (x + r.uniform(-.4, .4), y + r.uniform(-.3, .3)); w = .3; f = lambda u, v: (p0[0] + math.sin(v * hh * 1.1 + a) * .22 * v * 2 + (u - .5) * w * math.cos(v * 5 + a) * (1.1 - v) * (1 + .5 * math.sin(v * hh * 9)), p0[1] + (u - .5) * w * math.sin(v * 5 + a) + .1 * math.cos(v * 4), v * hh); add(layer, setm(sheet('kw', 3, 46, f), m))
    for i, x in enumerate((-20, -12.9, -7.6, .6, 4.6, 11.2, 16)): weed('weed', x, 9.5, R.uniform(4, 7.5), R.choice([kelp, kelp2]), i)
    def coral(layer, x, y, s, c, sd):
        r = random.Random(sd); m = pm('coral' + c, c, .6, 0, .25)
        def br(p, d, l, w, k): q = p + d * l; rod(layer, [p, (p + q) / 2 + V((r.uniform(-.04, .04), 0, .02)), q], w, m, 7); [br(q, (d + V((r.uniform(-.8, .8), r.uniform(-.4, .4), r.uniform(0, .5)))).normalized(), l * .76, w * .74, k - 1) for _ in range(r.choice((2, 3)))] if k else add(layer, setm(sphere('tip', w * 1.5, q, 8, 6), pm('tip' + c, c, .5, 0, 2.5)))
        br(V((x, y, -.05)), V((0, 0, 1)), .36 * s, .075 * s, 3)
    for i, (x, c) in enumerate(((-13.2, '#ff7a9a'), (-8.2, '#ffb05a'), (-2.9, '#c07aff'), (4.2, '#ff7a9a'), (8.8, '#5affc8'), (13.6, '#ffb05a'))): coral('near', x, 5.3, 1.7, c, i + 2); coral('near', x + .7, 5.5, 1.2, ('#ffb05a', '#ff7a9a', '#5affc8')[i % 3], i + 12); coral('near', x - .6, 5.6, 1.0, ('#c07aff', '#5affc8', '#ff7a9a')[i % 3], i + 22); lamp((x, 4.6, .8), 18, c, .3)
    rocks('near', ['moon_rock_01', 'moon_rock_02', 'moon_rock_03', 'moon_rock_05'], (-15, -10.6, -5.4, 1.4, 6.4, 11.4, 15.4), 5.6, (.5, 1.1), seed=8)
    lathe('near', [(.0, .0), (.28, .02), (.36, .3), (.3, .62), (.14, .8), (.15, .95), (.2, 1.0)], (-.6, 5.6, -.05), tx('roof_slates_02', 1, '#c08a5a'), 24)
    sky(None, 1.5, col='#1a7aa8', vis=.55)
    lamp((-6, 4, 30), 5.5, '#a8f0ff', .12, 'SUN', (4, 16, 0)); [lamp((x, 10, 13), 6000, '#6fe0ff', .5, 'SPOT', (x + 1.5, 13, 0), blur=.55) for x in (-15, -4.4, 8, 19)]; lamp((6, -6, 7), 260, '#70d0ff', 6, 'AREA', (0, 6, 1)); lamp((0, 6, 8), 500, '#3fe0ff', 8, 'AREA', (0, 14, 2))
    return dict(far=70, ridge2=52, ridge1=28, rack=14, weed=9.5, near=5.3, ground=0)

def paris():
    cob = tx('cobblestone_floor_04', 2.6, '#b8a8a0', gloss=(.1, .55), bump=1.2); ground(cob); wall = [tx('beige_wall_001', 3.2, c) for c in ('#f0dcc0', '#e6ccb4', '#eedfd0')]; trim = tx('plastered_wall', 3, '#f4e8d6', bump=.3); zinc = tx('roof_slates_02', 2, '#7a88a8'); iron = pm('iron', '#15161c', .4, .7); lit = [room('win%d' % i, c, e * 1.25, .55) for i, (c, e) in enumerate((('#ffc878', 3.2), ('#ffb060', 2.2), ('#ffe0a8', 2.6)))]; dkw = pm('dw', '#1d2636', .1, .3); navy = pm('navy', '#1c2c56', .35, 0, 0, .5); burg = pm('burg', '#6a1a28', .35, 0, 0, .5); gold = pm('gold', '#d8a23e', .28, 1); leaf = pm('leaf', '#3f6a35', .7, vary=.5)
    bx('ground', (80, 8, .16), (0, 9.4, .0), tx('slate_floor', 2.4, '#b8aca8', gloss=(.2, .6)), bev=.02)
    T = lambda z: 7.2 * (1 - z / 40) ** 2.1 + .5                        # lattice tower on the skyline
    for s in (-1, 1):
        for d in (-1, 1):
            rod('tower', [(7 + s * T(z), 78 + d * T(z), z) for z in np.linspace(0, 38, 16)], .4, iron, 6)
            for i in range(22): z0, z1 = 37 * (i / 22) ** .9, 37 * ((i + 1) / 22) ** .9; rod('tower', [(7 - T(z0), 78 + d * T(z0), z0), (7 + T(z1), 78 + d * T(z1), z1)], .13, iron, 4); rod('tower', [(7 + T(z0), 78 + d * T(z0), z0), (7 - T(z1), 78 + d * T(z1), z1)], .13, iron, 4)
    for z in (9, 17, 37): bx('tower', (T(z) * 2.5, T(z) * 2.5, .9), (7, 78, z), iron)
    rod('tower', [(7, 78, 38), (7, 78, 43)], .2, iron, 6)
    for z in np.linspace(1, 37, 26): [add('tower', setm(sphere('tl', .24, (7 + s * T(z), 78 - T(z) - .3, z), 6, 5), pm('tl', '#ffc860', .4, 0, 14))) for s in (-1, 1)]
    for i in range(14): x = -48 + i * 7.2; h = R.uniform(5, 9); bx('roofs', (7, 6, h), (x, 45, h / 2), R.choice(wall)); add('roofs', setm(from_data('rf', [(x - 3.6, 42, h), (x + 3.6, 42, h), (x + 3, 44, h + 2), (x - 3, 44, h + 2)], [(0, 1, 2, 3)], False), zinc)); [qb('roofs', (.8, .1, 1.3), (x - 2.4 + q * 1.6, 41.95, z), R.choice(lit + [dkw])) for q in range(4) for z in np.arange(1.5, h - 1, 2)]; [bx('roofs', (.5, .5, 1.3), (x + q, 46, h + 2.2), pm('chim', '#a8604a', .8)) for q in (-1.5, .2, 1.8)]
    def house(x, w, m, shop, name, aw):
        Y = 12; cx = x + w / 2; H = 9.6; bx('fac', (w, 3, H), (cx, Y + 1.5, H / 2), m); n = max(2, int(w / 2.0)); nx = lambda q: x + (q + .5) * w / n
        for z in (3.55, 6.5, 9.5): bx('fac', (w + .16, .5, .2), (cx, Y - .05, z), trim, bev=.04)
        for q in range(-1, 2, 2): [bx('fac', (.42, .14, .44), (cx + q * (w / 2 - .22), Y - .04, z), trim, bev=.03) for z in np.arange(3.95, 9.3, .52)]
        for fz in (5.0, 7.95):
            for q in range(n):
                X = nx(q); on = R.random() < .62; bx('fac', (.92, .06, 1.9), (X, Y - .02, fz), R.choice(lit) if on else dkw); [bx('fac', (a, .1, b), (X + c, Y - .06, fz + d), trim) for a, b, c, d in ((.05, 1.9, 0, 0), (.92, .05, 0, .45), (.92, .05, 0, -.3), (.1, 2.06, -.5, 0), (.1, 2.06, .5, 0))]; bx('fac', (1.3, .22, .16), (X, Y - .08, fz + 1.08), trim, bev=.03)
                for s in (-1, 1): bx('fac', (.48, .07, 1.9), (X + s * .8, Y - .05, fz), pm('shut', '#8fa8b8', .6)); [qb('fac', (.4, .02, .03), (X + s * .8, Y - .095, fz - .85 + k * .1), pm('shut2', '#6f8898', .6)) for k in range(18)]
                [rod('rail', [(X - .62 + k * .124, Y - .42, fz - .95), (X - .62 + k * .124, Y - .42, fz - .3)], .012, iron, 4) for k in range(11)]; rod('rail', [(X - .64, Y - .05, fz - .3), (X - .64, Y - .42, fz - .3), (X + .64, Y - .42, fz - .3), (X + .64, Y - .05, fz - .3)], .024, iron, 6); bx('rail', (1.34, .42, .07), (X, Y - .24, fz - .98), trim)
                if R.random() < .6:
                    P = []; F = []
                    for _ in range(170): c = V((X + R.uniform(-.58, .58), Y - .46 + R.gauss(0, .07), fz - .38 + R.gauss(.04, .11))); u = V((R.uniform(-1, 1), R.uniform(-1, 1), R.uniform(-1, 1))).normalized() * .055; v = u.cross(V((.2, .9, .3))).normalized() * .055; i = len(P); P += [c - u - v, c + u - v, c + u + v, c - u + v]; F.append((i, i + 1, i + 2, i + 3))
                    add('rail', setm(from_data('fl', P[:400], F[:100], False), leaf)); add('rail', setm(from_data('fl2', P, F[100:], False), pm('ger' + str(q % 2), ('#e0384a', '#f08ab0')[q % 2], .6)))
        add('fac', setm(from_data('mans', [(x - .05, Y - .1, H), (x + w + .05, Y - .1, H), (x + w - .1, Y + 1.1, H + 2.6), (x + .1, Y + 1.1, H + 2.6)], [(0, 1, 2, 3)], False), zinc)); [(bx('fac', (1.0, 1, 1.5), (nx(q), Y + .35, H + .95), trim, bev=.03), bx('fac', (.7, .04, 1.1), (nx(q), Y - .17, H + .95), R.choice(lit))) for q in range(n)]
        pc = navy if aw == '#1f3a78' else burg; bx('fac', (w - .1, .3, 3.3), (cx, Y - .06, 1.75), pc, bev=.02); k = max(3, int(w / 1.35))
        for q in range(k): X = x + (q + .5) * w / k; bx('fac', (w / k * .8, .05, 2.0), (X, Y - .22, 1.65), lit[q % 3] if q != k // 2 else lit[2]); [bx('fac', (.045, .08, 2.0), (X + o, Y - .25, 1.65), pc) for o in (-.2, .2)]; bx('fac', (w / k * .8, .08, .05), (X, Y - .25, 2.15), pc)
        bx('fac', (w - .1, .14, .62), (cx, Y - .26, 3.12), pc, bev=.03); text('fac', name, (cx, Y - .36, 3.12), .46, pm('glt', '#ffd070', .3, .4, 2.4)); nn = int(w / .36)
        for q in range(nn): a, b = x + .1 + q * (w - .2) / nn, x + .1 + (q + 1) * (w - .2) / nn; add('awn', setm(from_data('aw', [(a, Y - .3, 2.78), (b, Y - .3, 2.78), (b, Y - 1.75, 2.28), (a, Y - 1.75, 2.28), (b, Y - 1.76, 2.06), ((a + b) / 2, Y - 1.76, 1.99), (a, Y - 1.76, 2.06)], [(0, 1, 2, 3), (3, 2, 4, 5, 6)], False), pm('a' + (aw if q % 2 else 'w'), aw if q % 2 else '#f6ecdc', .8)))
        lamp((cx - w * .25, Y - 1.2, 1.9), 120, '#ffb868', .6); lamp((cx + w * .25, Y - 1.2, 1.9), 120, '#ffb868', .6)
    x = -29.4
    for i, (w, nm, aw) in enumerate(((8.4, 'BOULANGERIE', '#1f3a78'), (9.4, 'LA FENÊTRE', '#b01f2c'), (10.6, 'CAFÉ DU MISTRAL', '#b01f2c'), (8.8, 'LE PETIT MODÈLE', '#1f3a78'), (9.4, 'TOKENS & FILS', '#b01f2c'), (8.6, 'FROMAGES', '#1f3a78'))):
        house(x, w, wall[i % 3], i, nm, aw); x += w + (.0 if i != 2 else 4.4)
    for x in (-12.6, -8.4, -4.2, 4.4, 8.8, 13): put('ter', 'outdoor_table_chair_set_01', (x, 8.2, .08), .95, R.uniform(-.5, .5)); lathe('ter', [(.03, .8), (.03, .9), (.045, .92), (0, 1.0)], (x, 8.2, .08), pm('cndl', '#ffd080', .4, 0, 14), 8); lamp((x, 7.9, 1.25), 12, '#ffb060', .1)
    for x in (-10.5, 10.9): rod('ter', [(x, 8.6, .1), (x, 8.6, 2.7)], .035, trim, 8); add('ter', setm(from_data('par', [(x, 8.6, 3.0)] + [(x + math.cos(a) * 1.5, 8.6 + math.sin(a) * 1.5, 2.45) for a in np.linspace(0, 2 * math.pi, 9)[:-1]], [(0, i, i % 8 + 1) for i in range(1, 9)], False), pm('parc', '#c02a34', .8)))
    for x in (-14.8, -6.4, 2.2, 6.6, 15): put('ter', 'planter_box_01', (x, 7.4, .08), .55, 0); P = []; F = []; [(lambda c, u, v: (P.extend([c - u - v, c + u - v, c + u + v, c - u + v]), F.append((len(P) - 4, len(P) - 3, len(P) - 2, len(P) - 1))))(V((x + R.gauss(0, .3), 7.4 + R.gauss(0, .2), .95 + R.gauss(0, .2))), V((.06, .01, .03)), V((.01, .03, .06))) for _ in range(420)]; add('ter', setm(from_data('bush', P, F, False), leaf))
    for x in (-9.2, -.6, 8.4): put('near', 'street_lamp_01', (x, 5, 0), 4.3, 0); lamp((x, 4.6, 3.8), 190, '#ffbe78', .2)
    for i in range(7): a = -24 + i * 7; c = [(a + 7 * t, 7.0, 5.6 - 1.1 * math.sin(math.pi * t)) for t in np.linspace(0, 1, 13)]; rod('bulb', c, .012, iron, 4); [add('bulb', setm(sphere('bb', .065, (p[0], p[1], p[2] - .09), 10, 8), pm('bulb', '#ffcf80', .4, 0, 24))) for p in c]
    sky('belfast_sunset_puresky', .8, 2.6, vis=.42, tint=(1.15, .72, .95)); lamp((14, -9, 11), 900, '#ffb080', 6, 'AREA', (0, 10, 2)); lamp((-12, -7, 9), 420, '#90a0ff', 6, 'AREA', (0, 10, 2))
    return dict(far=95, tower=78, roofs=42, fac=12, rail=11.6, awn=10.4, ter=8, bulb=7, near=5, ground=0)

def core():
    plate = tx('metal_plate', 2.6, '#4a3a6a', metal=.85, gloss=(.1, .4)); ground(plate); blk = pm('blk', '#0b0812', .18, .7); hot, cy, vi = pm('hot', '#ff2f6a', .4, 0, 9), pm('cyc', '#3fe0ff', .4, 0, 8), pm('vio', '#9a4fff', .4, 0, 8); met = tx('metal_plate', 1.6, '#6a5a8a', metal=.8, gloss=(.15, .5))
    for i in range(-12, 13): bx('ground', (.03, 40, .008), (i * 2, 12, .003), vi)
    for z in (-2, 0.0, 2, 4, 6, 9, 12): bx('ground', (60, .03, .008), (0, z, .003), vi)
    for r, m in ((3.3, hot), (3.0, cy), (1.2, hot)): add('ground', setm(torus('gr', r, .035, (0, .6, 0), 96, 6), m))
    # the singularity: black sphere, photon ring, tilted accretion disc
    c = V((0, 70, 21)); add('hole', setm(sphere('bh', 9, c, 64, 40), pm('void', '#000000', 1)))
    m, t, b = nt('disc'); t.nodes.remove(b); em = t.nodes.new('ShaderNodeEmission'); tr = t.nodes.new('ShaderNodeBsdfTransparent'); mx = t.nodes.new('ShaderNodeMixShader'); g = t.nodes.new('ShaderNodeNewGeometry'); sub = t.nodes.new('ShaderNodeVectorMath'); sub.operation = 'DISTANCE'; sub.inputs[1].default_value = c; rp = t.nodes.new('ShaderNodeValToRGB'); mr = t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 11; mr.inputs['From Max'].default_value = 27; t.links.new(g.outputs['Position'], sub.inputs[0]); t.links.new(sub.outputs['Value'], mr.inputs['Value'])
    n = t.nodes.new('ShaderNodeTexNoise'); n.noise_dimensions = '1D'; n.inputs['Scale'].default_value = 1.1; n.inputs['Detail'].default_value = 9; t.links.new(sub.outputs['Value'], n.inputs['W']); t.links.new(mr.outputs[0], rp.inputs[0]); e = rp.color_ramp.elements; e[0].color = (1, .75, .6, 1); e[1].color = (.12, .0, .3, 1); q = rp.color_ramp.elements.new(.3); q.color = (1, .08, .25, 1); t.links.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 3
    ml = t.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; fa = t.nodes.new('ShaderNodeMapRange'); fa.inputs['From Min'].default_value = 27; fa.inputs['From Max'].default_value = 13; cn = t.nodes.new('ShaderNodeMapRange'); cn.inputs['From Min'].default_value = .35; cn.inputs['From Max'].default_value = .62; t.links.new(sub.outputs['Value'], fa.inputs['Value']); t.links.new(n.outputs[0], cn.inputs['Value']); t.links.new(fa.outputs[0], ml.inputs[0]); t.links.new(cn.outputs[0], ml.inputs[1]); t.links.new(ml.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], next(x for x in t.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
    d = ring_sheet('disc', 128, 24, lambda a, v: c + Matrix.Rotation(.2, 3, 'Y') @ (Matrix.Rotation(-.24, 3, 'X') @ V((math.cos(a) * (11 + 16 * v), math.sin(a) * (11 + 16 * v), 0)))); add('hole', setm(d, m)); add('hole', setm(torus('ph', 9.9, .22, c, 96, 10, rot=(math.pi / 2, 0, 0)), pm('phr', '#ffd0c0', .4, 0, 10)))
    for i in range(60): a = R.uniform(0, 6.28); r = R.uniform(16, 34); p = c + V((math.cos(a) * r, R.uniform(-9, 9), math.sin(a) * r * .7)); s = R.uniform(.3, 1.3); bx('hole', (s, s * R.uniform(.5, 1), s * R.uniform(.5, 2)), p, blk, (R.random() * 3, R.random() * 3, R.random() * 3))
    def mono(layer, x, y, w, h, s, tilt=0, z=0):
        r = random.Random(s); bx(layer, (w, w * .8, h), (x, y, z + h / 2), met if s % 2 else blk, (0, tilt, 0), bev=.05); f = y - w * .4 - .012; col = (hot, cy, vi)[s % 3]
        for k in range(int(w * 5)):                                      # circuit traces
            px, pz = x + r.uniform(-.42, .42) * w, z + r.uniform(.05, .3) * h; pts = [(px, f, pz)]
            for _ in range(r.randint(2, 5)): dz = r.uniform(.05, .2) * h; pts.append((pts[-1][0], f, min(z + h * .97, pts[-1][2] + dz))); dx = r.choice((-1, 1)) * r.uniform(.05, .2) * w; nx_ = max(x - w * .45, min(x + w * .45, pts[-1][0] + dx)); pts.append((nx_, f, min(z + h * .97, pts[-1][2] + abs(nx_ - pts[-1][0]))))
            if not tilt: [rod(layer, [a, b], .014, col, 4) for a, b in zip(pts, pts[1:])]; add(layer, setm(sphere('nd', .04, pts[-1], 8, 6), col))
        lamp((x, y - 1.4, z + h * .35), 90, ('#ff2f6a', '#3fe0ff', '#9a4fff')[s % 3], .5)
    for i in range(13): x = (i - 6) * 5.4 + R.uniform(-1, 1); mono('mono2', x, 32, R.uniform(1.8, 3), (4 + abs(i - 6) * 2.1) * R.uniform(.8, 1.2), i + 20)
    for i, (x, w, h) in enumerate(((-19, 2, 9), (-14.4, 1.5, 6.4), (-10.4, 1.8, 8.2), (10.2, 1.8, 7.6), (14.4, 1.5, 9), (18.6, 2.1, 6.8), (-6.9, 1.0, 3.6), (6.9, 1.0, 3.9))): mono('mono1', x, 14, w, h, i + 3)
    add('mono1', setm(torus('gate', 6.2, .34, (0, 15.5, 4.6), 96, 14, rot=(math.pi / 2, 0, 0)), met)); add('mono1', setm(torus('gate2', 5.82, .06, (0, 15.3, 4.6), 96, 8, rot=(math.pi / 2, 0, 0)), hot)); [bx('mono1', (.5, .5, 1.1), (math.cos(a) * 6.2, 15.4, 4.6 + math.sin(a) * 6.2), blk, (0, -a + math.pi / 2, 0), bev=.04) for a in np.linspace(0, 2 * math.pi, 13)[:-1]]
    for x in (-15.5, -11, -4.2, 4.2, 11, 15.5): lathe('near', [(.5, 0), (.5, .1), (.34, .16), (.28, .9), (.36, 1.0), (.36, 1.1)], (x, 5.4, 0), met, 6); o = lathe('near', [(0, 1.3), (.2, 1.62), (0, 2.1)], (x, 5.4, 0), (hot, cy)[int(x > 0)], 6); lamp((x, 4.7, 1.6), 60, ('#ff2f6a', '#3fe0ff')[int(x > 0)], .2)
    for a in (-7.6, 7.6): rod('near', [(a - 2, 5.6, .05), (a - .8, 5.3, .07), (a + .6, 5.7, .06), (a + 2.4, 5.4, .05)], .07, blk, 8); rod('near', [(a - 2, 5.3, .05), (a - .3, 5.0, .06), (a + 2.4, 5.1, .05)], .045, hot, 8)
    sky('rogland_clear_night', .3, 1.6, vis=.9, tint=(.5, .12, .9), rx=.75); lamp((0, 30, 20), 9000, '#ff3f7a', 10, 'AREA', (0, 8, 0)); lamp((-10, -6, 8), 420, '#7a50ff', 6, 'AREA', (0, 7, 1)); lamp((11, -6, 7), 360, '#3fb8ff', 6, 'AREA', (0, 7, 1))
    return dict(far=95, hole=68, mono2=32, mono1=14, near=5.3, ground=0)


if __name__ == '__main__':
    # a set may live in its own file tools/forge/st_<key>.py with a function of that name; it wins over the one above. only=near,crowd redoes those parts of the last run
    a = [x for x in sys.argv[1:] if '=' not in x]; kw = dict(x.split('=') for x in sys.argv[1:] if '=' in x); key, out = a[0], a[1]; spp = int(a[2]) if len(a) > 2 else 40; w = int(a[3]) if len(a) > 3 else 2400; t = time.time(); start(); f = os.path.join(os.path.dirname(os.path.abspath(__file__)), f'st_{key}.py'); os.makedirs(out, exist_ok=True)
    build = getattr(__import__('st_' + key), key) if os.path.exists(f) else globals()[key]; order = build(); print('built', round(time.time() - t), 's'); sys.stdout.flush(); render_layers(key, out, order, spp, width=w, only=kw['only'].split(',') if 'only' in kw else None); print('done', key, round(time.time() - t), 's')
