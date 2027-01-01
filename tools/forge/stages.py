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

if __name__ == '__main__':
    key, out = sys.argv[1], sys.argv[2]; spp = int(sys.argv[3]) if len(sys.argv) > 3 else 40; w = int(sys.argv[4]) if len(sys.argv) > 4 else 2400; t = time.time(); start(); order = globals()[key](); print('built', round(time.time() - t), 's'); sys.stdout.flush(); render_layers(key, out, order, spp, width=w); print('done', key, round(time.time() - t), 's')
