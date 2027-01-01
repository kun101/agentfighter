"""Hair from cards: a strand atlas drawn with numpy, curved cards that follow a flow over the scalp, brow strips and lash strips.
Everything ends up in one mesh with the material `face_strand`: uv picks the tile (v = 0 root, 1 tip), vertex colour is DATA for the strand shader:
rgb = .5 + .5 * strand direction (game axes x, z, -y) * how open the hair lies (.25 to 1)."""
from core import *

# ---------------------------------------------------------------- strand atlas: 512 x 512, roots at the image top. Red tone, green depth (1 on top), blue tone of another seed, alpha cover
TILES = dict(dense=(0, 128), clumpA=(128, 80), clumpB=(208, 80), wisp=(288, 56), fine=(344, 56), stray=(400, 16), brow=(416, 48), lash=(464, 48))
def _stroke(img, zb, pts, w, tone, tone2, z):
    """One hair as a fat polyline into the 3x canvas, nearest depth wins. pts in canvas pixels, w half width along it."""
    P = np.asarray(pts, float); n = max(2, int(np.abs(np.diff(P, axis=0)).max(1).sum()) + 1); t = np.linspace(0, 1, n); s = np.linspace(0, 1, len(P)); X, Y = np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1]); W = np.interp(t, np.linspace(0, 1, len(w)), w); H, Wd = zb.shape
    steep = np.abs(P[-1, 1] - P[0, 1]) >= np.abs(P[-1, 0] - P[0, 0]); R = int(W.max() + 1)
    for d in range(-R, R + 1):
        ok = np.abs(d) <= W; x, y = (np.round(X + d), np.round(Y)) if steep else (np.round(X), np.round(Y + d)); x, y = x[ok].astype(int), y[ok].astype(int); k = (x >= 0) & (x < Wd) & (y >= 0) & (y < H); x, y = x[k], y[k]; u = zb[y, x] < z; x, y = x[u], y[u]
        sh = 1 - .35 * (abs(d) / (R + .5)) ** 2; zb[y, x] = z; img[y, x] = (tone * sh, z, tone2, 1)
def strand_atlas(out=None, n=512, ss=3):
    """Draws the tiles and saves them as out (PNG). Prints the cover of each tile over the first 60 % of its length."""
    from PIL import Image
    r = np.random.default_rng(7); big = []; prof = ([0, .05, .65, 1], [.75, 1, .9, .25]); wp = np.interp(np.linspace(0, 1, 14), *prof); A = np.zeros((n * ss, n * ss, 4), np.float32)
    def strands(tile, count, px, loss, jit, clumps=4):
        x0, w = TILES[tile]; m = 0 if tile == 'dense' else ss; W = w * ss; img = np.zeros((n * ss, W, 4), np.float32); zb = np.zeros((n * ss, W)); cl = np.sort(r.uniform(.12, .88, clumps)) * W; base = np.full(3, .0)
        for i in range(count):
            a = m + 1 + (W - 2 * m - 2) * (i + r.uniform(.1, .9)) / count; t0 = r.random() * jit; t1 = 1 - loss * r.random() ** 1.6; g = cl[np.argmin(np.abs(cl - a))] + r.normal(0, .025) * W; t = np.linspace(0, 1, 14); bow = r.normal(0, .05) * W
            x = a + (g - a) * .75 * t ** 1.4 * (1 if tile != 'dense' else .25) + bow * np.sin(np.pi * t) * (.4 if tile == 'dense' else 1); x = np.clip(x, m + px, W - m - px); z = r.uniform(.05, 1); _stroke(img, zb, np.stack([x, (t0 + (t1 - t0) * t) * n * ss], 1), wp * px * ss / 2, .15 + .85 * r.random() ** .9 * (.55 + .45 * z), r.random(), z)
        A[:, x0 * ss:(x0 + w) * ss] = img
    strands('dense', 260, 1.7, .06, 0, 9); strands('clumpA', 95, 1.7, .38, .03); strands('clumpB', 75, 1.7, .5, .04); strands('wisp', 26, 1.5, .6, .05, 3); strands('fine', 60, 1.2, .5, .16, 9); strands('stray', 2, 1.7, .3, .02, 1)
    x0, w = TILES['brow']; W = w * ss; img = np.zeros((n * ss, W, 4), np.float32); zb = np.zeros((n * ss, W))                     # brow: the long side of the brow runs down the image, hairs cross it, leaning towards the tail
    for i in range(190):
        y = r.uniform(.01, .97) * n * ss; k = y / (n * ss); ed = min(1, k / .10, (1 - k) / .22); L = r.uniform(60, 92) * ss * (.55 + .45 * max(ed, 0)); a = math.radians(r.uniform(20, 34) + 24 * (1 - smoothstep(0, .22, k))); x = W * (.5 + r.uniform(-.44, .30) * (.5 + .5 * ed)); t = np.linspace(0, 1, 8); z = r.uniform(.05, 1)
        px = x + np.sin(a) * L * t - .10 * L * t * t; py = y + np.cos(a) * L * (t + .15 * t * t); ok = (px > ss) & (px < W - ss)
        if ok.sum() > 3: _stroke(img, zb, np.stack([px[ok], py[ok]], 1), np.array([.5, 1, .9, .3]) * 1.5 * ss / 2, .2 + .8 * r.random(), r.random(), z)
    A[:, x0 * ss:(x0 + w) * ss] = img
    x0, w = TILES['lash']; W = w * ss; img = np.zeros((n * ss, W, 4), np.float32); zb = np.zeros((n * ss, W)); i = 0                 # lashes: root at the left edge, side by side down the image, meeting in twos and threes
    while i < 34:
        g = int(r.integers(2, 4)); tip = (i + g / 2) * 15.5 * ss + r.normal(0, 3) * ss
        for j in range(g):
            y0 = (i + j + .5) * 15 * ss; L = r.uniform(.62, .97) * (W - 2 * ss); t = np.linspace(0, 1, 9); _stroke(img, zb, np.stack([t * L, y0 + (tip - y0) * .8 * t ** 1.5 + 5 * ss * np.sin(t * 3)], 1), np.array([3.2, 2.8, 2., .8]) * ss / 2, .5, .5, r.uniform(.3, 1))
        i += g
    img[:, :4 * ss] = (.4, .6, .5, 1); A[:, x0 * ss:(x0 + w) * ss] = img
    a = A.reshape(n, ss, n, ss, 4); al = a[..., 3].mean((1, 3)); rgb = (a[..., :3] * a[..., 3:]).sum((1, 3)) / np.maximum(a[..., 3].sum((1, 3)), 1e-6)[..., None]
    for k, (x0, w) in TILES.items():                                            # empty texels take the mean of their tile, so mipmaps never go black at an edge
        s = slice(x0, x0 + w); m = al[:, s] > .5; rgb[:, s][al[:, s] <= 0] = rgb[:, s][m].mean(0); print('tile', k, 'cover %.2f' % al[:int(n * .6), s].mean(), end='; ')
    print(); im = np.dstack([rgb, al]); out and Image.fromarray((np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA').save(out); return im

# ---------------------------------------------------------------- the haircut: everything hangs on a scalp, a hairline and a flow
def vnoise(p, seed=0):
    """Smooth value noise, 0..1, for an (n, 3) array."""
    p = np.asarray(p, float); i = np.floor(p).astype(np.int64); f = p - i; f = f * f * (3 - 2 * f); out = 0
    def h(a): x = (a[:, 0] * 73856093) ^ (a[:, 1] * 19349663) ^ (a[:, 2] * 83492791) ^ (seed * 2654435761); x = (x ^ (x >> 13)) * 1274126177 & 0x7fffffff; return ((x ^ (x >> 16)) & 0xffff) / 65535.
    for c in range(8):
        k = np.array([c & 1, c >> 1 & 1, c >> 2]); w = np.where(k, f, 1 - f).prod(1); out = out + w * h(i + k)
    return out
unit = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-9)
class Cut:
    """A haircut in final head space. skull: bvh without ears; C: centre of the cranium; line: [(azimuth, elevation)] in degrees, 0 = front, both sides alike; part: x of the parting on his left; top: half width of the long hair.
    Heights are metres above the scalp."""
    def __init__(s, skull, C, line, part, seed=11):
        s.b, s.C, s.part = skull, np.array(C), part; s.K = np.array(line, float); s.r = random.Random(seed)
    def edge(s, a):
        """Hairline elevation (degrees) at azimuth a (degrees, + = his left): uneven, never repeating, the left corner a little lower."""
        a = (np.asarray(a, float) + 180) % 360 - 180; f = np.stack([a * .045, a * 0 + 3.3, a * 0], -1).reshape(-1, 3); g = np.stack([a * .16, a * 0 + 7.7, a * 0], -1).reshape(-1, 3)
        return np.interp(np.abs(a), s.K[:, 0], s.K[:, 1]) + 3.2 * (vnoise(f, 3).reshape(a.shape) - .5) + 1.8 * (vnoise(g, 5).reshape(a.shape) - .5) - 1.5 * smoothstep(15, 45, a) * smoothstep(70, 50, a)
    def polar(s, P): d = unit(np.asarray(P, float) - s.C); return np.degrees(np.arctan2(d[:, 0], -d[:, 1])), np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1)))
    def over(s, P): a, e = s.polar(P); return e - s.edge(a)                       # degrees behind the hairline
    def top(s, P): d = np.asarray(P, float) - s.C; return smoothstep(.030, .066, d[:, 2] - .25 * np.maximum(0, np.abs(d[:, 0]) - .05) + .10 * np.minimum(0, -d[:, 1])) # 1 where the long hair grows
    def flow(s, P):
        """Combed direction, not yet laid onto the scalp: across from the parting and back on top, down and back on the sides, down at the nape."""
        d = np.asarray(P, float) - s.C; w = lambda v: np.asarray(v, float)[None]; fr = smoothstep(.02, -.075, d[:, 1])[:, None]; t = s.top(P)[:, None]; sg = np.where(d[:, 0] > 0, 1., -1.)[:, None]
        over = w((-.35, .94, 0)) * (1 - fr) + w((-.84, .54, 0)) * fr; lf = smoothstep(-.003, .003, np.asarray(P)[:, 0] - s.part)[:, None]; over = over * (1 - lf) + w((.55, .80, -.25)) * lf
        na = smoothstep(.03, .075, d[:, 1])[:, None]; side = (w((0, .55, -.83)) * (1 - na) + w((0, .15, -.98)) * na); return unit(over * t + side * (1 - t))
    def height(s, P):
        """How far the finished outline stands off the scalp."""
        P = np.asarray(P, float); d = P - s.C; t = s.top(P); fr = smoothstep(.03, -.07, d[:, 1]); pr = np.exp(-((P[:, 0] - s.part) / .007) ** 2) * smoothstep(.05, .01, d[:, 1]); lf = smoothstep(0, .02, P[:, 0] - s.part); return (.0022 + t * (.011 + .013 * fr) * (1 - .45 * lf)) * (1 - .72 * pr * t)
    def near(s, p): h = s.b.find_nearest(V(p)); return np.array(h[0]), np.array(h[1])
    def spine(s, root, L, H, n, prof=(.15, .8, 1, .75, .35), yaw=0., fl=None):
        """Walks n steps over the scalp along the flow. Returns points, scalp normals."""
        p, nr = s.near(root); P, N = [], []; cy, sy = math.cos(yaw), math.sin(yaw)
        for i in range(n + 1):
            t = i / n; P.append(p + nr * max(.0008, H * float(np.interp(t, [0, .12, .38, .75, 1], prof)))); N.append(nr)
            d = s.flow(p[None])[0] if fl is None else np.asarray(fl, float); d = d - nr * d.dot(nr); d = d / max(np.linalg.norm(d), 1e-6); d = d * cy + np.cross(nr, d) * sy; p, nr = s.near(p + d * L / n); nr = unit(nr + N[-1] * .8)
        return np.array(P), np.array(N)
    def roots(s, gap, where, tries=9000):
        """Scattered roots: gap(p) metres apart, kept where where(P) is True."""
        g = np.random.default_rng(s.r.randrange(1 << 30)); z = g.uniform(-.85, 1, tries); a = g.uniform(0, 2 * np.pi, tries); q = np.sqrt(1 - z * z); D = np.stack([q * np.cos(a), q * np.sin(a), z], 1); P = []
        for d in D:
            h = s.b.ray_cast(V(s.C + d * .4), V(-d), .5)
            if h[0] is not None: P.append(tuple(h[0]))
        P = np.array(P); P = P[where(P)]; G = gap(P); out = []
        for i, p in enumerate(P):
            if all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 + (p[2] - q[2]) ** 2 > (.5 * (G[i] + w)) ** 2 for q, w in out): out.append((p, G[i]))
        return np.array([p for p, _ in out])

class Cards:
    """Collects curved ribbons into one mesh. solid=True: ribbons that narrow to a point, for a game without the strand shader; Col = (u, v, tone seed) is data for strand_paint().
    solid=False: wide cards with the strand atlas on them; Col = direction data for the strand shader."""
    def __init__(s, solid): s.solid = solid; s.v, s.f, s.uv, s.c, s.nrm, s.n = [], [], [], [], [], {}
    def add(s, layer, P, N, W, tile='clumpA', roof=.18, roll=0., shape=None, seed=0., open_=1., thin=False):
        n = len(P); t = np.linspace(0, 1, n); T = unit(np.gradient(P, axis=0)); S = unit(np.cross(T, N)); M = unit(np.cross(S, T)); S, M = S * math.cos(roll) + M * math.sin(roll), M * math.cos(roll) - S * math.sin(roll)
        w = W * np.interp(t, *(shape or (((0, .12, .5, .8, 1), (.5, 1, .92, .55, .03)) if s.solid else ((0, .15, .6, 1), (.7, 1, .85, .35))))) / 2; b = len(s.v); k = 2 if thin else 3
        U = (0, 1) if thin else (0, .5, 1); x0, tw = TILES[tile]; fl = seed > .5
        for i in range(n):
            for u in U:
                o = (u - .5) * 2; s.v.append(P[i] + S[i] * o * w[i] + M[i] * (roof * w[i] * 2 * (1 - abs(o)))); s.nrm.append(M[i])
                if s.solid: s.uv.append(((u - .5) * W, t[i] * .06)); s.c.append((u, t[i], seed, 1))
                else: q = 1 - u if fl else u; s.uv.append(((x0 + .5 + q * (tw - 1)) / 512, 1 - t[i])); d = T[i]; s.c.append((*(.5 + .5 * np.array((d[0], d[2], -d[1])) * open_), 1))
        for i in range(n - 1):
            for j in range(k - 1): a = b + i * k + j; s.f.append((a, a + 1, a + 1 + k, a + k))
        s.n[layer] = s.n.get(layer, 0) + 2 * (n - 1) * (k - 1)
    def mesh(s, name):
        o = from_data(name, s.v, s.f); me = o.data; l = np.empty(len(me.loops), np.int64); me.loops.foreach_get('vertex_index', l); y = me.uv_layers.new(name='UV'); y.data.foreach_set('uv', np.array(s.uv)[l].ravel())
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); at.data.foreach_set('color', np.array(s.c, dtype=float).ravel()); print('hair', {k: int(v) for k, v in s.n.items()}, 'total', sum(s.n.values())); o['uvkeep'] = 1; o['nocull'] = 1; return o

def groom(cut, solid):
    """The whole head of hair as (cap mesh, cards mesh)."""
    r = cut.r; C = cut.C; K = Cards(solid); J = lambda k=.2: r.uniform(1 - k, 1 + k)
    def cap(a, v):
        ad = (math.degrees(a) + 180) % 360 - 180; e = float(cut.edge(ad)) + 3; el = math.radians(e + (90 - e) * v ** .9); d = np.array((math.sin(a) * math.cos(el), -math.cos(a) * math.cos(el), math.sin(el))); h = cut.b.ray_cast(V(C + d * .4), V(-d), .5); p = np.array(h[0]) if h[0] is not None else C + d * .1
        return p + d * (float(smoothstep(0, .30, v)) * (.0012 + .50 * float(cut.height(p[None])[0])) - .0012 * (1 - float(smoothstep(0, .12, v))))
    cp = face_out(weld(ring_sheet('cap', 44, 15, cap), .0006)); top = lambda P: cut.top(P); ov = cut.over; X = lambda P: np.asarray(P)[:, 0]
    # long hair on top: under layer, main sweep, and a loose layer on it that breaks the shapes up
    for lay, gap, hk, wd, lk, ln, tile in (('under', .0178, .62, (.0155, .0195), .85, 4, 'dense'), ('sweep', .0132, .90, (.0112, .0160), 1.05, 7, 'clumpA'), ('loose', .0168, 1.06, (.0040, .0080), 1., 6, 'clumpB')):
        for p in cut.roots(lambda P: np.full(len(P), gap), lambda P: (top(P) > .55) & (ov(P) > 4)):
            d = p - C; fr = float(smoothstep(.03, -.07, d[1])); H = float(cut.height(p[None])[0]); left = p[0] > cut.part; L = (.056 + .034 * fr) * (.62 if left else 1) * lk * J(); H = max(H, .007 if left else .011 + .010 * fr)
            P, N = cut.spine(p, L, H * hk * J(.13), ln, (.10, .74, 1, .82, .40 if lay != 'loose' else r.uniform(.45, 1.0)), math.radians(r.gauss(0, 5 if lay != 'loose' else 11)))
            K.add(lay, P, N, r.uniform(*wd), tile if lay != 'loose' or r.random() < .6 else 'wisp', .16, math.radians(r.gauss(0, 6 if lay != 'loose' else 15)), seed=r.random())
    for i in range(15):                                                         # both banks of the parting, so no scalp or cap shows along it
        for sd in (1, -1):
            y = -.070 + .0075 * i + r.uniform(-.002, .002); q = cut.b.ray_cast(V((cut.part + sd * .0015, C[1] + y, C[2] + .2)), V((0, 0, -1)), .5); p = np.array(q[0]) if q[0] is not None else None
            if p is None or ov(p[None])[0] < 2: continue
            fr = float(smoothstep(.03, -.07, y)); P, N = cut.spine(p, (.036 if sd > 0 else .050 + .02 * fr) * J(), (.0065 if sd > 0 else .011 + .007 * fr) * J(.12), 6, (.04, .62, 1, .85, .4), math.radians(r.gauss(0, 7))); K.add('part', P, N, r.uniform(.009, .0125), 'clumpA', .16, math.radians(r.gauss(0, 6)), seed=r.random())
    # short sides and back: small, flat, shorter towards the edge
    for p in cut.roots(lambda P: np.full(len(P), .0098), lambda P: (top(P) <= .60) & (ov(P) > 1)):
        k = float(smoothstep(0, 26, ov(p[None])[0])); tt = float(top(p[None])[0]); P, N = cut.spine(p, (.015 + .019 * k + .020 * tt) * J(), (.0014 + .0014 * k + .008 * tt) * J(), 3, (.3, .9, 1, .8, .25), math.radians(r.gauss(0, 7))); K.add('sides', P, N, r.uniform(.0034, .0062) if solid else r.uniform(.0085, .012), 'fine' if r.random() < .6 else 'clumpB', 0, math.radians(r.gauss(0, 10)), thin=True, seed=r.random())
    # hairline: single thin hairs in three staggered rows that step off the skin
    for row in range(3):
        a = -74.
        while a < 74:
            e = math.radians(float(cut.edge(a)) + row * 3.0 + r.uniform(-1, .8)); q = math.radians(a + r.uniform(-1, 1)); d = np.array((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))); h = cut.b.ray_cast(V(C + d * .4), V(-d), .5); a += r.uniform(2.1, 3.4) if solid else 6.5
            if h[0] is None: continue
            p = np.array(h[0]); t = float(top(p[None])[0]); P, N = cut.spine(p, (.016 + .016 * t) * J(.3), (.0012 + (.004 + .0045 * row) * t) * J(.3), 3, (.05, .5, .9, 1, .85), math.radians(r.gauss(0, 12)))
            K.add('line', P, N, r.uniform(.0010, .0022) if solid else r.uniform(.006, .008), 'fine', .0, thin=True, seed=r.random())
    # strays over the outline, and a few wisps that fall onto the forehead on his right
    for p in cut.roots(lambda P: np.full(len(P), .024), lambda P: (top(P) > .5) & (ov(P) > 8)):
        H = float(cut.height(p[None])[0]) + r.uniform(.003, .0075); P, N = cut.spine(p, r.uniform(.04, .07), H, 6, (.1, .7, .95, 1, r.uniform(.8, 1.3)), math.radians(r.gauss(0, 16))); K.add('stray', P, N, r.uniform(.0008, .0013) if solid else .003, 'stray', 0, thin=True, seed=r.random())
    for i, (x, L, out, sx) in enumerate(((-.014, .034, .010, -.25), (-.021, .043, .012, -.45), (-.027, .037, .010, -.5), (-.036, .030, .008, -.7), (.004, .026, .008, -.35))):
        a = math.degrees(math.atan2(x, .075)); e = math.radians(float(cut.edge(a)) + 4); q = math.radians(a); d = np.array((math.sin(q) * math.cos(e), -math.cos(q) * math.cos(e), math.sin(e))); h = cut.b.ray_cast(V(C + d * .4), V(-d), .5); p = np.array(h[0])
        P, N = cut.spine(p, L, out, 7, (.1, .9, 1, .62, .25), fl=(sx, -.25, -1)); K.add('wisps', P, N, r.uniform(.003, .0046) if solid else .008, 'wisp', .15, seed=r.random())
    return cp, K.mesh('strand' if not solid else 'hair')

ATLAS = None
def strand_paint(c, rgb_root, rgb_mid, rgb_tip, tile='dense'):
    """Colour, roughness and height of solid ribbons from their data colour (u, v, seed): the strand atlas drawn along every ribbon, so single hairs show on a solid shape."""
    global ATLAS
    if ATLAS is None: ATLAS = strand_atlas()
    u, v, sd = np.clip(c[:, 0], 0, 1), np.clip(c[:, 1], 0, 1), np.clip(c[:, 2], 0, 1); x0, w = TILES[tile]; x = (sd * 997 % 1 * w + u * w * .42) % (w - 1); y = np.clip((v * .9 + sd * .1) * 511, 0, 510); xi, yi = x.astype(int), y.astype(int); f = (x - xi)[:, None]
    q = ATLAS[yi, x0 + xi] * (1 - f) + ATLAS[yi, x0 + np.minimum(xi + 1, w - 1)] * f; tone, dep = q[:, 0], q[:, 1]
    k = smoothstep(0, .45, v)[:, None]; m = smoothstep(.45, 1, v)[:, None]; col = (np.array(rgb_root) * (1 - k) + np.array(rgb_mid) * k) * (1 - m) + np.array(rgb_tip) * m; edge = smoothstep(0, .16, u) * smoothstep(1, .84, u)
    col = col * ((.45 + 1.15 * tone) * (.88 + .24 * (sd * 37 % 1)) * (.72 + .28 * edge))[:, None]; return col, .66 - .16 * tone + .08 * (1 - edge), (tone * .5 + dep * .5) * .00030 * (.3 + .7 * edge)

def ship(o, out):
    """Gets a card mesh through finish() unharmed: its UVs are put back after the unbaked parts lost theirs, it throws no baked shade on the skin, and the strand atlas is written beside the model as <who>_h.png."""
    import core
    mod(o, 'TRIANGULATE'); a = np.empty(len(o.data.loops) * 2); o.data.uv_layers[0].data.foreach_get('uv', a); nm = o.data.materials[0].name; old, atlas = core.link_color, bake.atlas; strand_atlas(out.replace('.glb', '_h.png'))
    def link(m):
        old(m); q = bpy.data.objects.get(nm)
        if m.name == nm and q and not q.data.uv_layers and len(q.data.loops) * 2 == len(a): q.data.uv_layers.new(name='UV').data.foreach_set('uv', a)
    core.link_color = link; bake.atlas = lambda parts, f: atlas([p for p in parts if not p.get('noao') or not bake.raw(p)], f); return o
