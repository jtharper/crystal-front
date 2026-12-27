"""Ground textures, modelled and rendered from above: every blade, stone, leaf and crystal is real geometry.
  python blender/ground.py [names...] [--fast]
Each texture repeats without a seam (whatever crosses one edge comes back in on the other) and covers S game units.
  tex/ground/NAME_c.webp  colour with soft shading
  tex/ground/NAME_h.webp  height (the game derives the surface normals from it and lets high parts win where two grounds meet)
roads and decals are sheets with alpha, laid over the ground: roads = three strips of 64 units (asphalt, dirt track, plain asphalt
for crossings) that repeat along y; decals = nine squares of 64 units"""
import math, os, sys, time
import numpy as np
import bpy
from mathutils import Vector
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter, map_coordinates

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'tex', 'ground')
S, N, M = 192., 1024, 14.          # size in game units, pixels, margin built around the tile
FAST = '--fast' in sys.argv
TAU = 2 * math.pi


# ------------------------------------------------------------------------------------------------ fields that repeat
def spec(beta, seed, lo=1., hi=1e9, n=None):
    """fractal noise 0..1 (about half above .5); beta: 1 rough .. 3 soft, lo/hi: waves per tile"""
    n = n or N; g = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; r = np.hypot(*np.meshgrid(f, f)); r[0, 0] = 1
    a = np.where((r >= lo) & (r <= hi), r ** (-beta / 2 - .5), 0) * np.exp(1j * g.uniform(0, TAU, (n, n))); a[0, 0] = 0
    h = np.fft.ifft2(a).real; h = (h - h.mean()) / h.std(); return np.clip(h * .23 + .5, 0, 1)


def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def grid(n=None): n = n or N; a = (np.arange(n) + .5) / n * S; return np.meshgrid(a, a)       # x to the right, y down the rows


def cells(count, seed, warp=None, sx=1., sy=1., n=None):
    """scattered cells: distance to the nearest and second nearest centre, which cell, offset from its centre"""
    n = n or N; g = np.random.default_rng(seed); k = max(1, int(math.sqrt(count * S * sx / (S * sy)))); q = max(1, round(count / k)); P = np.stack([(np.tile(np.arange(k), q) + g.uniform(.08, .92, k * q)) / k * S * sx, (np.repeat(np.arange(q), k) + g.uniform(.08, .92, k * q)) / q * S * sy], 1)
    x, y = grid(n); x, y = x * sx, y * sy
    if warp is not None: x, y = x + warp[0], y + warp[1]
    B = np.array([S * sx, S * sy]); T = cKDTree(P % B, boxsize=B); d, i = T.query(np.stack([x.ravel() % B[0], y.ravel() % B[1]], 1), k=2)
    c = P[i[:, 0]] % B; o = np.stack([x.ravel() % B[0], y.ravel() % B[1]], 1) - c; o -= np.round(o / B) * B; sh = (n, n)
    return d[:, 0].reshape(sh), d[:, 1].reshape(sh), i[:, 0].reshape(sh), o[:, 0].reshape(sh), o[:, 1].reshape(sh), len(P)


def mix(a, b, t): t = t[..., None] if isinstance(t, np.ndarray) else t; return np.asarray(a) * (1 - t) + np.asarray(b) * t


def blur(a, s): return gaussian_filter(a, s, mode='wrap')


def at(f, x, y):
    """field value at positions (game units)"""
    return map_coordinates(f, [np.asarray(y) / S * f.shape[0] - .5, np.asarray(x) / S * f.shape[1] - .5], order=1, mode='grid-wrap')


# ------------------------------------------------------------------------------------------------ scene
def clear():
    for b in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.images, bpy.data.lights, bpy.data.cameras):
        for q in list(b): b.remove(q)


def make(name, V, F, cols=None, k=None, rough=.9, img=None, uv=None, emit=0., smooth=False):
    """mesh from arrays; F: (n, 3 or 4) indices; cols: colour per vertex"""
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); F = np.asarray(F, np.int32); q = F.shape[1]
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(0, F.size, q, dtype=np.int32)); me.update(calc_edges=True)
    if smooth: me.shade_smooth()
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; p.inputs['Roughness'].default_value = rough; p.inputs['Specular IOR Level'].default_value = .25
    if cols is not None:
        a = me.attributes.new('col', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.concatenate([np.asarray(cols, np.float32), np.ones((len(V), 1), np.float32)], 1).ravel()); n = t.nodes.new('ShaderNodeAttribute'); n.attribute_name = 'col'; src = n.outputs['Color']
    else:
        im = bpy.data.images.new(name, img.shape[1], img.shape[0], float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([img[::-1], np.ones(img.shape[:2] + (1,))], -1).astype(np.float32).ravel())
        lay = me.uv_layers.new(name='uv'); lay.data.foreach_set('uv', np.asarray(uv, np.float32)[F.ravel()].ravel()); n = t.nodes.new('ShaderNodeTexImage'); n.image = im; n.interpolation = 'Cubic'; src = n.outputs['Color']
    t.links.new(src, p.inputs['Base Color'])
    if emit: t.links.new(src, p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = emit
    me.materials.append(m); o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def lin(c): return np.clip(np.asarray(c, np.float64), 0, 1) ** 2.2


def ground(H, C, n=640, rough=.95):
    """the soil itself: height field H (units) with colours C (as seen on screen)"""
    m = int(math.ceil(M / S * n)); i = np.arange(-m, n + m + 1); p = i / n * S; X, Y = np.meshgrid(p, p); Z = at(H, X, Y); k = len(i)
    a = np.arange((k - 1) * k).reshape(k - 1, k)[:, :-1].ravel(); F = np.stack([a, a + k, a + k + 1, a + 1], 1); return make('soil', np.stack([X.ravel(), -Y.ravel(), Z.ravel()], 1), F, img=lin(C), uv=np.stack([X.ravel() / S, 1 - Y.ravel() / S], 1), rough=rough, smooth=True)


def rots(a, tx=None, ty=None):
    """rotation matrices: turn a about z, then tilt tx, ty (radians)"""
    c, s = np.cos(a), np.sin(a); o, z = np.ones_like(a), np.zeros_like(a); Z = np.stack([np.stack([c, -s, z], -1), np.stack([s, c, z], -1), np.stack([z, z, o], -1)], -2)
    if tx is None: return Z
    c, s = np.cos(tx), np.sin(tx); X_ = np.stack([np.stack([o, z, z], -1), np.stack([z, c, -s], -1), np.stack([z, s, c], -1)], -2); c, s = np.cos(ty), np.sin(ty); Y_ = np.stack([np.stack([c, z, s], -1), np.stack([z, o, z], -1), np.stack([-s, z, c], -1)], -2)
    return X_ @ Y_ @ Z


def scatter(name, shapes, x, y, z, R_, sc, cols, g, shade=None, rad=4., rough=.85, emit=0., smooth=True):
    """copies of a few shapes at x, y (repeating over the edges). shapes: list of (V, F); cols: one colour each; shade: per shape vertex factor"""
    n = len(x); sc = np.broadcast_to(np.asarray(sc, float).reshape(n, -1), (n, 3)); pick = g.integers(0, len(shapes), n); VV, FF, CC, o = [], [], [], 0
    idx, dx, dy = [np.arange(n)], [np.zeros(n)], [np.zeros(n)]
    for ax in (-1, 0, 1):
        for ay in (-1, 0, 1):
            if ax or ay: q = np.nonzero((x + ax * S > -M - rad) & (x + ax * S < S + M + rad) & (y + ay * S > -M - rad) & (y + ay * S < S + M + rad))[0]; idx.append(q); dx.append(np.full(len(q), ax * S)); dy.append(np.full(len(q), ay * S))
    idx, dx, dy = map(np.concatenate, (idx, dx, dy)); pos = np.stack([x[idx] + dx, -(y[idx] + dy), z[idx]], 1)
    for k, (V, F) in enumerate(shapes):
        q = np.nonzero(pick[idx] == k)[0]
        if not len(q): continue
        V, F = np.asarray(V, float), np.asarray(F); w = np.einsum('nij,nvj->nvi', R_[idx[q]], V[None] * sc[idx[q]][:, None]) + pos[q][:, None]; c = np.repeat(cols[idx[q]][:, None], len(V), 1)
        if shade is not None: c = c * np.asarray(shade[k])[None, :, None]
        VV.append(w.reshape(-1, 3)); CC.append(c.reshape(-1, 3)); FF.append((F[None] + (np.arange(len(q)) * len(V))[:, None, None] + o).reshape(-1, F.shape[1])); o += len(q) * len(V)
    return make(name, np.concatenate(VV), np.concatenate(FF), lin(np.concatenate(CC)), rough=rough, emit=emit, smooth=smooth)


def spots(n, g, mask=None):
    """n random places, denser where mask (0..1) is high"""
    if mask is None: return g.uniform(0, S, n), g.uniform(0, S, n)
    X, Y = [], []; have = 0
    while have < n: x, y = g.uniform(0, S, n * 2), g.uniform(0, S, n * 2); k = g.uniform(0, 1, n * 2) < at(mask, x, y); X.append(x[k]); Y.append(y[k]); have += k.sum()
    return np.concatenate(X)[:n], np.concatenate(Y)[:n]


# ------------------------------------------------------------------------------------------------ shapes
def ico(g, lumps=.3, flat=.6, lvl=2):
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=lvl, radius=1.); V = np.array([v.co[:] for v in bm.verts]); F = np.array([[v.index for v in f.verts] for f in bm.faces]); bm.free()
    # cut by a few random planes: broken stone instead of a ball
    for _ in range(9): d = g.normal(size=3); d /= np.linalg.norm(d); h = g.uniform(.55, .92); k = V @ d; V -= np.outer(np.maximum(k - h, 0), d)
    V *= 1 + g.normal(size=(len(V), 1)) * .02; V *= np.array([1, g.uniform(.65, 1), flat * g.uniform(.8, 1.2)]); return V * (1 + lumps * .0), F


def tuft(g, blades=18, l=(2.2, 4.2), w=.26, spread=.75, bend=.8):
    """grass clump: every blade a bent strip of three quads; returns shape and root-to-tip shading"""
    V, F, C = [], [], []
    for _ in range(blades):
        a = g.uniform(0, TAU); d = np.array([math.cos(a), math.sin(a), 0]); s = np.array([-d[1], d[0], 0]); L = g.uniform(*l); lean = g.uniform(.25, 1) * bend; r = d * g.uniform(0, spread) + s * g.uniform(-spread, spread) * .5; o = len(V)
        for i in range(4): t = i / 3; p = r + d * L * lean * t ** 1.6 + np.array([0, 0, L * (1 - .45 * lean) * (t - .3 * lean * t * t)]); ww = w * (1 - t * .85) * (1 if i else .7); V += [p - s * ww, p + s * ww]; C += [.42 + .62 * t] * 2
        F += [[o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2] for i in range(3)]
    return (V, F), C


def leaf(g, l=1.7, w=.55):
    c = g.uniform(-.25, .35); V = [(-l / 2, 0, .1), (-l * .2, -w, .05 + c * .3), (l * .22, -w * .8, .1 + c * .4), (l / 2, 0, .12 + c), (l * .22, w * .8, .1 + c * .4), (-l * .2, w, .05 + c * .3), (0, 0, -.02 + c * .1)]; return (V, [[0, 1, 6, 5], [1, 2, 3, 6], [6, 3, 4, 5]]), [.85, 1, 1, .9, 1, 1, .8]


def twig(g, l=7, r=.13):
    n, V, F, p, a = 5, [], [], np.zeros(3), 0.
    for i in range(n):
        q = np.array([l * (i / (n - 1) - .5), math.sin(i * 1.7) * l * .05 * g.uniform(.4, 1.6), .15]); rr = r * (1 - i / n * .6)
        for k in range(4): V.append(q + np.array([0, math.cos(TAU * k / 4) * rr, math.sin(TAU * k / 4) * rr]))
        if i: F += [[(i - 1) * 4 + k, (i - 1) * 4 + (k + 1) % 4, i * 4 + (k + 1) % 4, i * 4 + k] for k in range(4)]
    return (V, F), [1.] * len(V)


def shard(g, h=4., r=.8):
    """six-sided crystal with a pointed tip"""
    V = [(r * .8 * math.cos(TAU * k / 6), r * .8 * math.sin(TAU * k / 6), -.6) for k in range(6)] + [(r * math.cos(TAU * k / 6), r * math.sin(TAU * k / 6), h * .66) for k in range(6)]; tip = (r * .2, 0, h); V += [tip] * 2
    F = [[k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k] for k in range(6)] + [[6 + k, 6 + (k + 1) % 6, 12, 13] for k in range(6)]; return (V, F), [.45] * 6 + [1.] * 6 + [1.25] * 2


def vary(base, g, n, v=.12, h=.05):
    c = np.repeat(np.asarray(base, float)[None], n, 0) if np.ndim(base) == 1 else np.asarray(base, float); return np.clip(c * (1 + g.normal(size=(n, 1)) * v) * (1 + g.normal(size=(n, 3)) * h), .01, .98)


def stones(g, n, H, r=(.4, 1.5), cols=((.50, .47, .43), (.40, .37, .33), (.58, .54, .48)), mask=None, sink=.35, name='stones', flat=.65, pw=2.2, rough=.85, tint=.025):
    sh = [ico(g, flat=flat) for _ in range(7)]; x, y = spots(n, g, mask); q = r[0] + (r[1] - r[0]) * g.uniform(0, 1, n) ** pw; R_ = rots(g.uniform(0, TAU, n), g.normal(size=n) * .18, g.normal(size=n) * .18); C = vary(np.asarray(cols)[g.integers(0, len(cols), n)], g, n, .10, tint)
    return scatter(name, sh, x, y, at(H, x, y) + q * (flat * .9 - sink), R_, q, C, g, rad=r[1], rough=rough)


def grassy(g, n, H, c0, c1, tone, mask=None, l=(2.2, 4.2), size=(.7, 1.25), dry=None, pdry=.08, name='grass', blades=18, w=.26, bend=.8):
    T = [tuft(g, blades, l, w, bend=bend) for _ in range(6)]; x, y = spots(n, g, mask); t = np.clip(at(tone, x, y) + g.normal(size=n) * .16, 0, 1); C = mix(c0, c1, t); 
    if dry is not None: k = g.uniform(0, 1, n) < pdry; C[k] = dry
    return scatter(name, [a for a, _ in T], x, y, at(H, x, y) - .15, rots(g.uniform(0, TAU, n), g.normal(size=n) * .15, g.normal(size=n) * .15), g.uniform(*size, n), vary(C, g, n, .12, .04), g, [b for _, b in T], rad=5, rough=.8)


# ------------------------------------------------------------------------------------------------ the grounds
def grass(g):
    n1, n2, n3 = spec(2.4, 1, 1, 14), spec(1.4, 2, 6), spec(2., 3, 2, 30); H = n1 * 2.4 + n2 * .8; C = mix(mix((.21, .175, .11), (.27, .22, .14), n2), (.17, .20, .085), step(.35, .7, n3)); ground(H, C)
    bare = spec(1.8, 4, 4, 30); grassy(g, 12500, H, (.225, .27, .115), (.415, .42, .195), n3, step(.12, .36, bare * .6 + n2 * .4), dry=(.56, .50, .28), pdry=.11); grassy(g, 700, H, (.20, .29, .125), (.33, .39, .17), n1, step(.55, .8, spec(2., 5, 3, 20)), l=(3.4, 5.6), w=.36, name='weeds'); stones(g, 260, H, (.35, 1.5)); return .335


def dry(g):
    n1, n2, n3 = spec(2.2, 11, 1, 16), spec(1.3, 12, 5), spec(2., 13, 2, 30); H = n1 * 2.2 + n2 * .9; C = mix(mix((.36, .285, .185), (.46, .375, .25), n2), (.29, .25, .145), step(.4, .75, n3)); ground(H, C)
    grassy(g, 7200, H, (.45, .405, .205), (.65, .57, .345), n3, step(.36, .60, spec(1.8, 14, 3, 30) * .6 + n2 * .4), dry=(.35, .365, .18), pdry=.16, l=(1.9, 3.8)); stones(g, 1500, H, (.25, 1.25), ((.47, .41, .33), (.38, .33, .27), (.56, .50, .41))); return .405


def dirt(g):
    n1, n2, n3 = spec(2.3, 21, 1, 18), spec(1.2, 22, 5), spec(1.8, 23, 2, 40); d1, d2, i, *_ = cells(900, 24, (blur(n2, 3) * 22, blur(n3, 3) * 22)); ck = step(.0, .8, d2 - d1); H = n1 * 2.6 + n2 * 1.5 - (1 - ck) * .55 * step(.45, .7, n3)
    C = mix((.315, .245, .165), (.475, .385, .27), n2 * .7 + n1 * .3); C = mix(C, (.235, .18, .12), (1 - ck) * .55 * step(.45, .7, n3)); C = mix(C, (.52, .435, .32), step(.62, .9, n3) * .5); ground(H, C)
    stones(g, 9000, H, (.14, .62), ((.38, .30, .21), (.44, .355, .25), (.31, .245, .17)), step(.3, .7, n2), .25, 'clods', .8, 1.6, .95); stones(g, 1100, H, (.3, 1.9), pw=3.); T = [twig(g) for _ in range(4)]; x, y = spots(90, g)
    scatter('twigs', [a for a, _ in T], x, y, at(H, x, y) + .1, rots(g.uniform(0, TAU, 90), g.normal(size=90) * .08, g.normal(size=90) * .08), g.uniform(.4, 1.1, 90), vary((.33, .25, .17), g, 90), g, rad=5); return .40


def gravel(g):
    """crushed rock in its own dust: the stones are only a little lighter than the soil, so that units stay easy to see on it"""
    n1, n2 = spec(2.2, 31, 1, 18), spec(1.3, 32, 4); H = n1 * 2. + n2 * .8; ground(H, mix((.29, .26, .22), (.395, .355, .30), n2)); C = ((.43, .405, .365), (.365, .34, .305), (.48, .45, .405), (.32, .295, .265), (.415, .37, .31))
    stones(g, 15000, H, (.3, 1.0), C, None, .3, 'fine', .7, 1.6, tint=.010); n3 = spec(1.6, 33, 4, 30); stones(g, 3000, H + .3, (.7, 2.4), C, step(.3, .65, n3), .4, 'mid', .65, 2.6, tint=.012); stones(g, 80, H, (2.2, 4.), C, step(.5, .7, n3), .45, 'big', .6, 1.8, tint=.012); return .435


def sand(g):
    n1, n2, n3 = spec(2.6, 41, 1, 8), spec(1.2, 42, 20), spec(2.4, 43, 2, 14); x, y = grid(); w = (x * 24 + y * 9) / S * TAU + (n3 - .5) * 11 + (n1 - .5) * 6; r = np.sin(w) * .5 + .5; r = r ** .7 * (1 - .25 * np.cos(w * 1.0 + 1.2)); r = r * (.25 + .75 * step(.2, .6, spec(2., 44, 3, 14)))
    H = n1 * 3.4 + r * .95 + n2 * .18; C = mix((.60, .485, .335), (.755, .64, .465), np.clip(r * .6 + n1 * .4, 0, 1)); C = mix(C, (.52, .41, .28), step(.6, .95, n2) * .35); ground(H, C)
    stones(g, 420, H, (.2, 1.3), ((.55, .46, .35), (.46, .38, .30), (.64, .56, .45)), pw=3.); return .60


def crack(g):
    n1, n2, n3 = spec(2.4, 51, 1, 12), spec(1.2, 52, 8), spec(2., 53, 3, 30); W = ((n3 - .5) * 11, (spec(2., 54, 3, 30) - .5) * 11); a1, a2, i, ox, oy, k = cells(420, 55, W); b1, b2, j, px, py, m = cells(2400, 56, W); e, f = a2 - a1, b2 - b1; h = np.random.default_rng(57)
    w = .45 + .75 * n1; plate = step(.10 * w, .95 * w, e); curl = np.exp(-((e - 1.4) / 1.3) ** 2) * .55; ti, tj = h.uniform(-1, 1, (k, 3)), h.uniform(-1, 1, (m, 3)); fine = step(.1, .55, f); fm = step(.42, .62, n1)
    H = plate * 1.7 + curl * plate + (ox * ti[i, 0] + oy * ti[i, 1]) * .035 * plate + ti[i, 2] * .3 * plate - (1 - fine) * .5 * fm * plate + n2 * .22 + n1 * 1.2
    C = mix((.50, .395, .28), (.655, .54, .40), np.clip(.5 + ti[i, 2] * .28 + (n2 - .5) * .8, 0, 1)); C = mix(C, (.70, .60, .465), curl * .5 * plate); C = mix(C, (.25, .19, .135), (1 - plate) * .80); C = mix(C, (.40, .31, .22), (1 - fine) * fm * .55); C = mix(C, (.60, .50, .37), step(.52, .80, n3 * .55 + n1 * .5) * .75 * plate); ground(H, C, 900)
    stones(g, 700, H, (.2, 1.4), ((.54, .45, .35), (.45, .37, .29)), pw=3.); return .50


def snow(g):
    n1, n2, n3 = spec(2.7, 61, 1, 9), spec(1.1, 62, 24), spec(2.3, 63, 3, 26); x, y = grid(); w = (x * 13 - y * 9) / S * TAU + (n3 - .5) * 16; r = (np.sin(w) * .5 + .5) ** 1.6 * step(.4, .7, spec(2.4, 64, 1, 8)); H = n1 * 4.6 + n3 * 1.3 + r * .7 + n2 * .16
    C = mix((.745, .785, .84), (.93, .945, .96), np.clip(n3 * .5 + n1 * .5 + r * .2, 0, 1)); ground(H, C); low = step(.40, .22, spec(1.8, 65, 4, 26)); stones(g, 330, H, (.3, 1.6), ((.40, .41, .43), (.32, .33, .35)), low, .3, pw=2.8)
    grassy(g, 520, H, (.45, .41, .30), (.58, .53, .40), n3, low * .9 + .03, l=(1.6, 3.2), blades=11); return .80


def mud(g):
    n1, n2, n3 = spec(2.5, 71, 1, 14), spec(1.3, 72, 6), spec(2., 73, 2, 26); H = np.maximum(n1, .36) * 3. + n2 * .5; wet = step(.44, .30, spec(2., 74, 3, 22)); C = mix(mix((.235, .195, .14), (.345, .29, .21), n2), (.165, .145, .11), wet * .8); C = mix(C, (.24, .245, .15), step(.55, .85, n3) * .5); ground(H, C, rough=.6)
    stones(g, 3200, H, (.25, 1.5), ((.36, .33, .28), (.29, .27, .235), (.44, .41, .35)), step(.25, .6, n3), .35, pw=2.4, rough=.6); return .285


def forest(g):
    n1, n2, n3 = spec(2.2, 81, 1, 16), spec(1.3, 82, 5), spec(2., 83, 2, 30); H = n1 * 2.6 + n2 * .9; ground(H, mix((.165, .135, .09), (.255, .20, .13), n2)); L = [leaf(g, g.uniform(1.3, 2.3), g.uniform(.4, .7)) for _ in range(8)]; n = 15000; x, y = spots(n, g, step(.1, .5, n2)); pal = np.array([(.42, .27, .13), (.34, .215, .11), (.50, .36, .17), (.28, .20, .115), (.36, .33, .15), (.55, .42, .22)])
    scatter('leaves', [a for a, _ in L], x, y, at(H, x, y) + g.uniform(.05, .7, n), rots(g.uniform(0, TAU, n), g.normal(size=n) * .42, g.normal(size=n) * .42), g.uniform(.7, 1.3, n), vary(pal[g.integers(0, 6, n)], g, n, .16), g, [b for _, b in L], rad=2); T = [twig(g, 9, .17) for _ in range(5)]; n = 520; x, y = spots(n, g)
    scatter('twigs', [a for a, _ in T], x, y, at(H, x, y) + .55, rots(g.uniform(0, TAU, n), g.normal(size=n) * .1, g.normal(size=n) * .1), g.uniform(.4, 1.2, n), vary((.29, .22, .155), g, n), g, rad=6); grassy(g, 2300, H, (.17, .25, .08), (.33, .38, .14), n3, step(.5, .7, n3), l=(1.8, 3.6)); return .265


def conc(g):
    """worn slabs, 48 units a side (the game lays them at two thirds of that), cracked here and there, weeds in the joints"""
    n0, n1, n2, n3, n4 = spec(2.6, 91, 1, 7), spec(2.2, 97, 1, 14), spec(1.1, 92, 8), spec(1.9, 93, 3, 42), spec(2.1, 98, 2, 20); x, y = grid(); q = 4; T = S / q; h = np.random.default_rng(94); i, j = (x // T).astype(int), (y // T).astype(int); u, v = x % T, y % T; e = np.minimum(np.minimum(u, T - u), np.minimum(v, T - v)) + (n3 - .5) * .7 + (n2 - .5) * .6
    a1, a2, *_ = cells(20, 95, ((n4 - .5) * 15 + (n3 - .5) * 7, (n1 - .5) * 15 + (n3 - .5) * 6)); f = a2 - a1; t = h.uniform(-1, 1, (q, q, 5))[j, i]; broken = (h.uniform(0, 1, (q, q)) < .45)[j, i]; ck = (1 - step(.10, .85, f + (n2 - .5) * .7)) * np.where(broken, 1., step(.60, .66, n0)); jo = (1 - step(.22, .85, e)) * step(.18, .55, n4); chip = (1 - step(.6, 3.6, e + (n2 - .5) * 7 + (n3 - .5) * 4)) * step(.44, .64, n4)
    H = 3 + t[..., 0] * .28 + ((u / T - .5) * t[..., 1] + (v / T - .5) * t[..., 2]) * .6 + n2 * .20 + (n3 - .5) * .22 - jo * .85 - chip * .32 - ck * .62; C = mix((.445, .43, .40), (.625, .61, .575), np.clip(.5 + t[..., 3] * .22 + (n2 - .5) * .95 + (n4 - .5) * .35, 0, 1)); C = C * np.stack([1 + t[..., 4] * .02, np.ones_like(u), 1 - t[..., 4] * .03], -1)
    C = mix(C, (.365, .335, .285), step(.50, .85, n0) * .40); C = mix(C, (.29, .27, .24), step(.58, .88, n1) * .38); C = mix(C, (.36, .33, .285), np.exp(-(np.maximum(e, 0) / 2.6) ** 2) * (.12 + .5 * n1)); C = mix(C, (.42, .405, .375), chip * .55); C = mix(C, (.30, .285, .26), step(.70, .84, spec(.7, 99, 30)) * .55)
    for _ in range(7): a, b, r = h.uniform(0, S), h.uniform(0, S), h.uniform(3, 8); dx, dy = np.abs(x - a), np.abs(y - b); dd = np.hypot(np.minimum(dx, S - dx), np.minimum(dy, S - dy)); C = mix(C, (.15, .14, .13), (1 - step(r * .3, r, dd + (n3 - .5) * r + (n4 - .5) * r)) * .50)
    C = mix(C, (.215, .195, .165), np.maximum(jo * .60, ck * .74)); ground(H, C, 900); grassy(g, 420, H, (.27, .29, .12), (.50, .46, .23), n3, np.maximum(jo, ck) * step(.35, .7, n1) + .0004, l=(1.4, 3.2), size=(.5, 1.), blades=10); stones(g, 560, H, (.15, .9), ((.52, .505, .47), (.42, .405, .375), (.36, .335, .30)), np.maximum(chip, ck) + .03, .2, pw=2.6); return .455


def rock(g):
    """cliff face: blocks of rock in broken layers (y runs down the face)"""
    n1, n2, n3 = spec(2.4, 101, 1, 12), spec(1.2, 102, 8), spec(2., 103, 3, 40); H = np.zeros((N, N)); h = np.random.default_rng(104); W = ((n3 - .5) * 16, (n1 - .5) * 14); E = np.full((N, N), 9.); T = np.zeros((N, N))
    for cnt, amp, tilt, sy in ((46, 9., .22, 1.7), (300, 4., .28, 1.6), (1100, 1.3, .24, 1.4)):
        d1, d2, i, ox, oy, k = cells(cnt, 105 + cnt, W, 1., sy); r = h.uniform(-1, 1, (k, 4)); H += amp * r[i, 0] * .5 + (ox * r[i, 1] + oy * (r[i, 2] - .25)) * tilt; e = (d2 - d1) * {46: 1.5, 300: 2.6, 1100: 7.}[cnt] + (n2 - .5) * 1.4; E = np.minimum(E, e); T += r[i, 3] * (.5 if cnt < 1000 else .3)
    x, y = grid(); la = np.sin(y / S * TAU * 9 + (n1 - .5) * 9 + (n3 - .5) * 4); rg = 1 - np.abs(spec(1.5, 109, 6, 90) * 2 - 1); H = blur(H, 1.3) + n2 * 1.6 + la * .6 + rg * 1.3; gr = 1 - step(.0, 1.5, E); H -= gr * 2.4; cv = np.clip((H - blur(H, 7)) * .22 + .5, 0, 1)
    C = mix((.36, .335, .305), (.62, .585, .54), np.clip(cv * .95 + T * .13 + (n2 - .5) * .45, 0, 1)); C = mix(C, (.50, .44, .375), step(.2, .9, la) * .30); C = mix(C, (.13, .115, .10), gr * .72); C = mix(C, (.33, .33, .22), step(.6, .85, n1) * step(.45, .8, cv) * .28); ground(H, C, 1000); return .42


def infest(g):
    """ground eaten by crystal: scorched crust, glowing cracks, first shards breaking through"""
    n1, n2, n3 = spec(2.3, 111, 1, 14), spec(1.2, 112, 6), spec(2., 113, 3, 34); W = ((n3 - .5) * 15, (spec(2., 114, 3, 34) - .5) * 15); a1, a2, i, *_ = cells(170, 115, W); b1, b2, *_ = cells(900, 116, W); e, f = a2 - a1, b2 - b1; v1 = 1 - step(.05, .95, e + (n2 - .5) * 1.2); v2 = (1 - step(.02, .4, f)) * step(.5, .7, n1)
    H = n1 * 2.4 + n2 * 1.1 - v1 * 1.1 - v2 * .5 + np.exp(-((e - 1.7) / 1.2) ** 2) * .5; C = mix((.13, .14, .115), (.25, .25, .205), n2); C = mix(C, (.12, .30, .15), np.exp(-(e / 2.6) ** 2) * .55); C = mix(C, (.10, .86, .32), v1 * .95); C = mix(C, (.09, .55, .22), v2 * .8); ground(H, C)
    X = [shard(g, g.uniform(2.6, 5.4), g.uniform(.45, .95)) for _ in range(6)]; n = 620; k = step(.55, .8, n1) * .8 + v1 * .5 + .01; x, y = spots(n, g, np.clip(k, 0, 1)); scatter('shards', [a for a, _ in X], x, y, at(H, x, y), rots(g.uniform(0, TAU, n), g.normal(size=n) * .5, g.normal(size=n) * .5), g.uniform(.45, 1.15, n), vary((.12, .72, .30), g, n, .2), g, [b for _, b in X], rad=5, rough=.25, emit=.35, smooth=False)
    stones(g, 1500, H, (.2, 1.3), ((.24, .24, .21), (.17, .175, .15)), pw=2.6); return .24


def wav(n1, a, b, amp, x): return step(a, b, x + (n1 - .5) * amp)        # soft edge with a wandering outline


def asphalt(x, y, n1, n2, n3, h, lines):
    """x across the road, y along it. Returns height, colour, distance of the broken edge"""
    d1, d2, *_ = cells(150, 125, ((n3 - .5) * 13, (n1 - .5) * 13)); c1, c2, *_ = cells(1500, 126, ((n3 - .5) * 7, (n2 - .5) * 7)); al = step(.50, .72, spec(2., 127, 2, 20)); ck = np.maximum((1 - step(.05, .5, d2 - d1)) * step(.42, .60, n1), (1 - step(.02, .35, c2 - c1)) * al)
    C = mix((.265, .262, .26), (.375, .37, .355), np.clip(.5 + (n2 - .5) * 1.5 + (n1 - .5) * .8, 0, 1)); a = np.abs(x); C = mix(C, (.42, .41, .39), np.exp(-((a - 6.2) / 1.9) ** 2) * .22 + np.exp(-((a - 15.4) / 1.9) ** 2) * .22); C = mix(C, (.18, .176, .172), np.exp(-((a - 10.8) / 2.2) ** 2) * .35 * n1); H = np.full(x.shape, 1.) + n2 * .10
    for _ in range(7):                                                              # repairs: darker rectangles, a little higher
        u, v, w, l = h.uniform(-16, 16), h.uniform(0, S), h.uniform(4, 9), h.uniform(5, 16); dy = np.abs(y - v); dy = np.minimum(dy, S - dy); e = np.maximum(np.abs(x - u) - w / 2, dy - l / 2) + (n3 - .5) * .9; m = 1 - step(-.1, .25, e); C = mix(C, np.array((.215, .213, .212)) * h.uniform(.85, 1.35), m * .8); H = H + m * .14; C = mix(C, (.12, .118, .115), np.exp(-(e / .35) ** 2) * .45 * step(.3, .6, n3))
    if lines:
        wr = step(.30, .52, spec(1.3, 128, 6)) * step(.18, .4, n1); da = step(.0, .4, np.abs((y % 24) - 12) - 5.4) * 0 + (np.abs((y % 24) - 12) < 5.6); C = mix(C, (.80, .62, .20), step(.95, .7, a) * da * (.35 + .65 * wr) * .92); C = mix(C, (.76, .755, .72), step(.75, .5, np.abs(a - 19.4)) * (.25 + .75 * wr) * .85)
    C = mix(C, (.095, .09, .085), ck * .85); H = H - ck * .55; C = mix(C, (.46, .41, .33), step(.60, .85, n1) * .25); return H, C


def roads(g):
    n1, n2, n3 = spec(2.2, 121, 1, 14), spec(1.1, 122, 8), spec(1.9, 123, 3, 44); x, y = grid(); k = (x // 64).astype(int); u = x % 64 - 32; a = np.abs(u); h = np.random.default_rng(124); soil = mix((.33, .285, .22), (.45, .40, .32), n2)
    Ha, Ca = asphalt(u, y, n1, n2, n3, h, True); hb = a + (n3 - .5) * 6 + (n2 - .5) * 2.2; e = step(23.2, 22., hb); H0 = mix(n1[..., None] * .7 + n2[..., None] * .5, Ha[..., None], e)[..., 0]; C0 = mix(mix(soil, (.21, .19, .16), step(26, 22.5, hb) * .5), Ca, e); A0 = step(31., 24.5, a + (n1 - .5) * 9 + (n2 - .5) * 6)
    # dirt track: two ruts with tyre prints, a strip of rougher ground between them
    m = u + np.sin(y / S * TAU * 2) * 1.2 + (n1 - .5) * 3; r = np.exp(-((np.abs(m) - 8.) / 2.9) ** 4); pr = r * step(.48, .62, spec(2., 129, 2, 12)) * (np.sin((y + np.abs(np.abs(m) - 8) * 1.3) * TAU * 80 / S) > .2); H1 = n1 * 1.3 + n2 * .9 - r * 1.5 - pr * .28; C1 = mix(mix((.37, .30, .21), (.51, .425, .31), n2), (.42, .345, .245), r * .7); C1 = mix(C1, (.30, .24, .17), np.exp(-((np.abs(np.abs(m) - 8) - 3.3) / .9) ** 2) * .5 + pr * .4); A1 = step(27, 13., a + (n1 - .5) * 15 + (n2 - .5) * 9) * .96
    Hc, Cc = asphalt(u * .001 + 40, y, n1, n2, n3, h, False); H = np.choose(k, (H0, H1, Hc)); C = np.where(k[..., None] == 0, C0, np.where(k[..., None] == 1, C1, Cc)); A = np.choose(k, (A0, A1, np.ones_like(A0))); ground(H, C, 1000)
    sh = np.choose(k, (step(20.5, 24., a) * (1 - e * .85), step(9, 14, a) * .35 + np.exp(-(m / 3.5) ** 2) * .3, np.zeros_like(a))); stones(g, 5200, H, (.18, 1.0), ((.47, .43, .37), (.38, .345, .30), (.55, .51, .45)), sh, .25, pw=2.2); stones(g, 500, H, (.12, .5), ((.45, .42, .37), (.35, .33, .30)), None, .2, 'loose', pw=2.)
    w = np.choose(k, (step(22, 25, hb) * .7 + step(.6, .8, n1) * .02, np.exp(-(m / 3.) ** 2) * .30, np.zeros_like(a))); grassy(g, 420, H, (.33, .33, .15), (.55, .50, .27), n3, w + 1e-4, l=(1.6, 3.4), blades=11); return .37, A


def asphalt_plain(g):
    """road surface without markings, for crossings"""
    n1, n2, n3 = spec(2.2, 121, 1, 14), spec(1.1, 122, 8), spec(1.9, 123, 3, 44); x, y = grid(); H, C = asphalt(x * 0 + 40., y, n1, n2, n3, np.random.default_rng(124), False); ground(H, C, 1000)
    stones(g, 900, H, (.12, .5), ((.45, .42, .37), (.35, .33, .30)), None, .2, 'loose', pw=2.); return .355


asphalt_plain.name = 'asphalt'


def decals(g):
    n1, n2, n3 = spec(2.2, 131, 2, 18), spec(1.1, 132, 8), spec(1.9, 133, 4, 46); x, y = grid(); i, j = (x // 64).astype(int), (y // 64).astype(int); k = j * 3 + i; u, v = x % 64 - 32, y % 64 - 32; r, t = np.hypot(u, v), np.arctan2(v, u); H = n1 * .8 + n2 * .5; soil = mix((.24, .195, .14), (.40, .33, .24), n2); C = soil.copy(); A = np.zeros((N, N)); deb = np.zeros((N, N)); lim = step(31.5, 27.5, np.maximum(np.abs(u), np.abs(v)))
    def rays(cx, cy, sd): return at(spec(1.5, sd, 3, 34), (np.arctan2(v - cy, u - cx) / TAU + .5) * S, np.full_like(t, 60.)) - .5
    def crater(q, cx, cy, R, dep, burn=.55, sd=134):
        """bowl with a raised, crumbling rim and thrown-out soil"""
        nonlocal H, C, A, deb
        w = k == q; e = np.hypot(u - cx, v - cy); d = e + (n1 - .5) * R * .50 + (n3 - .5) * R * .22; b = np.clip(1 - (d / R) ** 2, 0, 1); rim = np.exp(-((d - R * 1.05) / (R * .20)) ** 2); th = step(R * 2.1, R * 1.1, d + rays(cx, cy, sd) * R * 1.5)
        H = np.where(w, H - b * dep + rim * dep * (.40 + (n2 - .5) * .5) + (n3 - .5) * 1.1 * step(R * 1.6, R, d), H); c = mix(mix((.20, .16, .115), (.33, .27, .19), n2), (.47, .39, .285), rim * .75); c = mix(c, (.095, .08, .065), step(R * .85, R * .1, d) * burn); C = np.where((w & (e < R * 2.4))[..., None], c, C); A = np.where(w, np.maximum(A, np.maximum(step(R * 1.5, R * 1.18, d), th * (.35 + .5 * n2))), A); deb = np.where(w, np.maximum(deb, rim * .9 + th * .22), deb)
    crater(0, 0, 0, 15., 8.); crater(1, -13, -11, 7.6, 4.6, .45, 141); crater(1, 13, -3, 6.2, 3.8, .45, 142); crater(1, -4, 15, 5.2, 3.2, .35, 143)
    w = k == 2; d = r + rays(0, 0, 135) * 17 + (n1 - .5) * 17 + (n3 - .5) * 5; b = step(27, 4, d); C = np.where(w[..., None], mix((.13, .11, .09), (.04, .036, .033), step(15, 2, d)), C); A = np.where(w, b * (.62 + .36 * n2), A); H = np.where(w, H - step(12, 2, r) * .8, H); deb = np.where(w, b * .12, deb)      # burnt ground
    def treads(q, m, along, fade):
        nonlocal H, C, A
        w = k == q; m = m + (n1 - .5) * 1.6; f = np.clip(1 - (np.abs(np.abs(m) - 9.5) / (3.5 + (n3 - .5) * 1.5)) ** 6, 0, 1); cl = (np.sin((along + (n3 - .5) * .5) * TAU / 2.13) * .5 + .5) ** .8 * step(.22, .5, spec(1.6, 138, 3, 30)); H = np.where(w, H - f * .7 - f * cl * .8 + np.exp(-((np.abs(np.abs(m) - 9.5) - 4.5) / .9) ** 2) * .9 * n2, H)
        C = np.where(w[..., None], mix(mix((.33, .27, .19), (.255, .205, .145), cl), (.44, .365, .265), 1 - f), C); A = np.where(w, step(.05, .7, f + .25 * np.exp(-((np.abs(np.abs(m) - 9.5) - 4.5) / .9) ** 2)) * (.42 + .34 * cl) * step(.20, .75, fade * (.35 + n1 * 1.3)), A)
    treads(3, u, v, step(32, 14, np.abs(v)) * lim); R = np.hypot(u + 34, v + 34); treads(4, R - 36, np.arctan2(v + 34, u + 34) * 36, lim * step(32, 14, np.maximum(np.abs(u), np.abs(v))))      # tank tracks: straight, turning
    d1, d2, *_ = cells(420, 136, ((n3 - .5) * 9, (n1 - .5) * 9)); f = d2 - d1; w = k == 5; ck = (1 - step(.10, .75, f)) * step(29, 12, r + (n1 - .5) * 20); H = np.where(w, H - ck * 1.7 + np.exp(-((f - 1.1) / .7) ** 2) * .3, H); C = np.where(w[..., None], mix(soil, (.07, .058, .045), ck), C); A = np.where(w, np.clip(ck * 1.1 + step(26, 6, r + (n1 - .5) * 20) * .22, 0, 1), A)                    # cracked ground
    w = k == 6; b = step(29, 8, r + (n1 - .5) * 26); C = np.where(w[..., None], mix((.43, .405, .37), (.53, .50, .455), n2), C); A = np.where(w, b * .8, A); deb = np.where(w, b * 3., deb)                                                      # rubble dust
    w = k == 7; b = np.zeros((N, N)); h = np.random.default_rng(137)
    for _ in range(6): a, q, z = h.uniform(-15, 15), h.uniform(-15, 15), h.uniform(4, 9); b = np.maximum(b, step(z, z * .35, np.hypot(u - a, v - q) + (n1 - .5) * z * 2. + (n3 - .5) * 3.4) * h.uniform(.5, 1))
    C = np.where(w[..., None], mix((.13, .12, .11), (.075, .07, .066), step(.4, 1, b)), C); A = np.where(w, b * .72, A); H = np.where(w, H * .3, H)                                                                                                # oil
    w = k == 8; b = step(28, 14, r + (n1 - .5) * 22 + (n3 - .5) * 7); C = np.where(w[..., None], soil * .92, C); A = np.where(w, b * .9, A); H = np.where(w, H + b * .8 + (n3 - .5) * 1.2 * b, H); deb = np.where(w, b * .5, deb)                                                       # bare earth
    A = A * lim; ground(H, C, 1100); stones(g, 2600, H, (.2, 1.3), ((.33, .28, .21), (.26, .215, .16), (.42, .36, .28)), np.clip(deb, 0, 1) * (k != 6) + 1e-5, .3, 'clods', .8, 2.2, .95); m = (k == 6) * np.clip(A * 1.3, 0, 1) ** 1.6 + 1e-5
    stones(g, 900, H, (.35, 2.5), ((.50, .485, .455), (.42, .405, .38), (.40, .235, .17), (.56, .54, .50)), m, .15, 'bits', .75, 2.); T = [twig(g, 8, .14) for _ in range(4)]; n = 46; x, y = spots(n, g, m); scatter('bars', [a for a, _ in T], x, y, at(H, x, y) + 1.1, rots(g.uniform(0, TAU, n), g.normal(size=n) * .2, g.normal(size=n) * .2), g.uniform(.6, 1.3, n), vary((.30, .19, .13), g, n), g, rad=6)
    return .25, A


def box(X, Y, a, b, r):
    """distance to a rectangle with half sides a, b and rounded corners, negative inside"""
    p, q = np.abs(X) - a + r, np.abs(Y) - b + r; return np.hypot(np.maximum(p, 0), np.maximum(q, 0)) + np.minimum(np.maximum(p, q), 0) - r


def letters(items):
    """painted lettering: (text, x, y, height, degrees) on a sheet of N pixels, 0..1"""
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, HERE); from cfart import font_path
    im = Image.new('L', (N, N)); f = font_path()
    for t, a, b, z, turn in items:
        k = N / S; w = Image.new('L', (int(z * k * (len(t) * .7 + 1)), int(z * k * 1.6))); d = ImageDraw.Draw(w); d.text((w.width / 2, w.height / 2), t, 255, ImageFont.truetype(f, int(z * k * 1.45)) if f else None, anchor='mm'); w = w.rotate(turn, Image.BICUBIC, True); im.paste(255, (int(a * k - w.width / 2), int(b * k - w.height / 2)), w)
    return np.asarray(im, np.float64) / 255


def plaza(g):
    """the yard of a base, 384 units a side: large slabs laid long ago, some broken up, some mended, with worn paint, oil, tyre marks and weeds.
    Alpha: how much of the concrete is left"""
    n0, n1, n2, n3, n4 = spec(2.7, 151, 1, 9), spec(2.2, 152, 2, 26), spec(1.1, 153, 16), spec(1.9, 154, 6, 84), spec(2.1, 160, 3, 40); x, y = grid(); X, Y = x - S / 2, y - S / 2; h = np.random.default_rng(155); T, q = 48., 8
    i, j, u, v = (x // T).astype(int), (y // T).astype(int), x % T, y % T; e = np.minimum(np.minimum(u, T - u), np.minimum(v, T - v)) + (n3 - .5) * .7 + (n2 - .5) * .6; m = (np.arange(q) + .5) * T - S / 2; far = np.maximum(np.abs(m)[None, :] - 118, np.abs(m)[:, None] - 100)
    p = h.uniform(0, 1, (q, q)); kind = np.zeros((q, q), int); kind[p < .30 + .2 * (far > 0)] = 1; kind[p > .95 - .16 * (far > 0)] = 2; kind[(p > .70) & (p < .765)] = 3; kind[(p > .62) & (p < .70)] = 4; K = kind[j, i]          # 1 cracked, 2 in pieces, 3 mended with asphalt, 4 newer
    W = ((n4 - .5) * 15 + (n3 - .5) * 7, (n1 - .5) * 15 + (n3 - .5) * 6); a1, a2, *_ = cells(70, 156, W); b1, b2, ic, ox, oy, k = cells(400, 157, ((n3 - .5) * 5, (n4 - .5) * 6)); d1, d2, *_ = cells(2600, 164, ((n3 - .5) * 4, (n2 - .5) * 3)); f1, f2 = a2 - a1, b2 - b1; r = h.uniform(-1, 1, (k, 4)); br = np.clip((K == 2) + step(.70, .78, n1 * .55 + n3 * .45), 0, 1); f2 = np.minimum(f2, np.where(step(.56, .60, n4 * .6 + n3 * .4) > .5, d2 - d1, 9.))
    ck = np.maximum((1 - step(.10, .85, f1 + (n2 - .5) * .7)) * np.where(K == 1, 1., step(.60, .66, n0) * .9), (1 - step(.10, .7, f2 + (n2 - .5) * .5)) * br); jo = (1 - step(.22, .85, e)) * step(.18, .55, spec(2., 163, 3, 30)); chip = (1 - step(.6, 3.6, e + (n2 - .5) * 7 + (n3 - .5) * 4)) * step(.42, .62, n4); t = h.uniform(-1, 1, (q, q, 6))[j, i]
    # height and bare concrete
    H = 3 + t[..., 0] * .30 + ((u / T - .5) * t[..., 1] + (v / T - .5) * t[..., 2]) * .7 + n2 * .20 + (n3 - .5) * .22 + br * (r[ic, 0] * .55 + (ox * r[ic, 1] + oy * r[ic, 2]) * .07 - .35) - jo * .85 - chip * .32 - ck * .62
    C = mix((.445, .43, .40), (.625, .61, .575), np.clip(.5 + t[..., 3] * .30 + (n2 - .5) * .95 + (n4 - .5) * .35, 0, 1)); C = C * np.stack([1 + t[..., 4] * .025, np.ones_like(u), 1 - t[..., 4] * .035], -1); C = np.where((K == 4)[..., None], mix(C, (.66, .65, .62), .55), C)
    ag = mix((.225, .222, .22), (.36, .355, .345), np.clip(.5 + (n2 - .5) * 1.6 + (n4 - .5) * .5, 0, 1)); C = np.where((K == 3)[..., None], ag, C); H = np.where(K == 3, H + .10 - (n1 - .5) * .5, H)
    C = mix(C, (.365, .335, .285), step(.46, .82, n0) * .50); C = mix(C, (.29, .27, .24), step(.56, .86, n1) * .42); C = mix(C, (.36, .33, .285), np.exp(-(np.maximum(e, 0) / 2.6) ** 2) * (.12 + .5 * n1)); C = mix(C, (.42, .405, .375), chip * .55); C = mix(C, (.30, .285, .26), step(.70, .84, spec(.7, 158, 60)) * .55)
    # paint, worn by weather and wheels
    wr = np.clip(step(.30, .56, n2 * .5 + n3 * .5) * .85 + .15, 0, 1) * step(.10, .40, n4) * (1 - .8 * np.maximum(ck, br * .4)); ln = lambda d, w: step(w + .28, w - .28, d + (n2 - .5) * .5); ye, wh = (.80, .60, .15), (.80, .795, .765)
    L = ln(np.abs(box(X, Y, 152, 133, 16)), 1.25); c1 = np.hypot(X - 101, Y + 80); L = np.maximum(L, ln(np.abs(c1 - 35), 1.5)); d = np.abs(np.hypot(X - 101, Y + 5) - 40.); L = np.maximum(L, ln(d, .8) * (X > 101) * (Y > -45) * (Y < 35)); L = np.maximum(L, ln(np.abs(X + 60), .8) * (Y > 40) * (np.abs((y % 18) - 9) < 5.5))
    z = box(X - 40, Y - 121, 52, 9, 1.); L = np.maximum(L, np.where(z < 0, step(-.12, .12, np.sin((X + Y) * TAU / 11.)), 0) * (z < -1.8)); L = np.maximum(L, ln(np.abs(z), .7))
    P = np.zeros_like(X)
    for a in range(6): P = np.maximum(P, ln(np.abs(Y + 104 - a * 38), .9) * (X > -146) * (X < -100))
    P = np.maximum(P, ln(np.abs(X + 146), .9) * (Y > -104) * (Y < 86)); P = np.maximum(P, ln(np.abs(c1 - 28.5), .7) * (np.abs(((np.arctan2(Y + 80, X - 101) / TAU * 12) % 1) - .5) < .30))
    P = np.maximum(P, letters([(str(a + 1), S / 2 - 137, S / 2 - 85 + a * 38, 9, 90) for a in range(5)] + [('07', S / 2 + 101, S / 2 - 80, 24, 0), ('KEEP CLEAR', S / 2 + 40, S / 2 + 104, 9, 0)]))
    C = mix(C, ye, L * wr * .88); C = mix(C, wh, P * wr * .82)
    # rubber from wheels, mud from tracks
    for a in range(26):
        R, w0, s0, l = h.uniform(46, 210), h.uniform(0, TAU), h.uniform(5.2, 7.4), h.uniform(.5, 1.5); px, py = h.uniform(-120, 120), h.uniform(-105, 105); cx, cy = px + math.cos(w0) * R, py + math.sin(w0) * R; an = (np.arctan2(Y - cy, X - cx) - w0 - math.pi + math.pi) % TAU - math.pi; an = (an + TAU) % TAU - math.pi; d = np.hypot(X - cx, Y - cy) - R + (n1 - .5) * 3.
        along = step(l * 90 / R, l * 55 / R, np.abs(an)); b = np.clip(1 - (np.abs(np.abs(d) - s0) / (1.7 + (n3 - .5) * .9)) ** 4, 0, 1) * along * step(.22, .62, n4 * .6 + n3 * .4); C = mix(C, (.155, .15, .145), b * h.uniform(.22, .55))
    for a in range(7):
        R, w0, l = h.uniform(90, 300), h.uniform(0, TAU), h.uniform(90, 190); px, py = h.uniform(-130, 130), h.uniform(-110, 110); cx, cy = px + math.cos(w0) * R, py + math.sin(w0) * R; an = ((np.arctan2(Y - cy, X - cx) - w0) % TAU) - math.pi; d = np.hypot(X - cx, Y - cy) - R + (n1 - .5) * 2.
        b = np.clip(1 - (np.abs(np.abs(d) - 9.5) / (2.7 + (n3 - .5) * 1.4)) ** 6, 0, 1) * step(l / R, l * .45 / R, np.abs(an)) * step(.34, .66, n1 * .5 + n3 * .5); cl = (np.sin(an * R * TAU / 1.75 + (n3 - .5) * 3) * .5 + .5) ** .7; C = mix(C, mix((.36, .315, .25), (.27, .235, .185), cl), b * (.26 + .26 * cl)); H = H + b * (.06 - cl * .10)
    # oil, burnt spots, puddle rims
    for a in range(30):
        px, py = (h.uniform(-140, 140), h.uniform(-120, 120)) if a > 11 else (h.uniform(-138, -108), -85 + (a % 5) * 38 + h.uniform(-6, 6)); z = h.uniform(2.5, 7.5); d = np.hypot((X - px) * h.uniform(.8, 1.25), Y - py) + (n4 - .5) * z * 1.9 + (n3 - .5) * z * .9; b = step(z, z * .45, d); C = mix(C, (.135, .125, .112), b * h.uniform(.35, .75)); C = mix(C, (.30, .28, .25), np.exp(-((d - z * 1.05) / (z * .16)) ** 2) * .25)
    for px, py, z in ((-30, 96, 17.), (128, 62, 21.), (-88, -118, 14.)): d = np.hypot(X - px, Y - py) + (n1 - .5) * z * 1.5 + (n3 - .5) * z * .9; C = mix(C, (.075, .07, .066), step(z * 1.25, z * .2, d) * .82)
    # joints: earth in some, tar in others; cracks sealed with tar long ago
    ta = step(.50, .56, spec(2.2, 159, 2, 14)); sn = spec(3.2, 161, 2, 11); gy, gx = np.gradient(sn, S / N); dn = np.abs(sn - .5) / (np.hypot(gx, gy) + 1e-4) + (n2 - .5) * .7; tar = (1 - step(.7, 1.15, dn)) * step(.54, .60, spec(2.4, 162, 1, 10)); jt = (1 - step(.55, 1.35, e)) * ta
    C = mix(C, (.215, .195, .165), np.maximum(jo * (1 - ta) * .60, ck * .74)); C = mix(C, (.105, .10, .096), np.maximum(tar, jt) * .86); H = H + np.maximum(tar, jt * .8) * .22
    # drains along one joint, covers of shafts
    z = box(X + 48, Y - 48, 48, 1.7, .3); C = np.where((z < 0)[..., None], mix((.185, .175, .16), (.05, .047, .043), step(.0, .5, np.sin(X * TAU / 2.4)) * (np.abs(Y - 48) < 1.1)), C); H = np.where(z < 0, 2.95 - step(.0, .5, np.sin(X * TAU / 2.4)) * .9 * (np.abs(Y - 48) < 1.1), H); H = H - np.exp(-((z - .5) / .5) ** 2) * .5
    for px, py in ((-72, -20), (58, 30), (118, 100), (10, -112), (-120, 112)):
        d = np.hypot(X - px, Y - py); m_ = d < 3.9; gr = (np.sin(X * TAU / 1.5) * np.sin(Y * TAU / 1.5) > .1) * (d < 3.1); C = np.where(m_[..., None], mix(mix((.235, .215, .19), (.30, .20, .13), step(.5, .8, n3)), (.13, .12, .11), gr * .7), C); H = np.where(m_, 3.05 - gr * .18, H) - np.exp(-((d - 4.05) / .35) ** 2) * .8; C = mix(C, (.12, .11, .10), np.exp(-((d - 4.05) / .4) ** 2) * .8)
    # what is left of it: ragged borders, some slabs at the rim gone, earth between the pieces
    out = box(X, Y, 172, 153, 34) + (n1 - .5) * 40 + (n3 - .5) * 11; gone = (np.where((far > 14) & (h.uniform(0, 1, (q, q)) < .34), 1., 0.))[j, i]; A = step(5, -5, out); A = A * (1 - gone * step(.5, 3.5, e + (n3 - .5) * 9) * step(.30, .42, n3 * .5 + n4 * .5)); gap = np.maximum(ck * br, (1 - step(.35, 1.5, f2 + (n2 - .5))) * br); A = A * (1 - gap * .75); A = A * (1 - step(.66, .74, n1 * .5 + n3 * .5) * step(-60, 0, out) * .8)
    lo = 1 - A; soil = mix((.30, .255, .195), (.42, .37, .29), n2); C = mix(C, soil, step(.2, .7, lo) * .9); H = H - step(.15, .8, lo) * 1.5
    ground(H, C, 1700, .9); rim = np.clip(step(.1, .5, lo) * step(1., .75, lo) + br * .35 + chip * .25 + ck * .3, 0, 1); grassy(g, 1500, H, (.27, .29, .12), (.50, .46, .23), n3, np.clip(np.maximum(jo * (1 - ta), ck) * step(.42, .75, n1) * .8 + rim * .10 + step(-70, 5, out) * jo, 0, 1) + .0004, l=(1.4, 3.2), size=(.5, 1.), blades=10)
    cc = ((.52, .505, .47), (.42, .405, .375), (.36, .335, .30)); stones(g, 2600, H, (.15, .9), cc, rim + .015, .2, pw=2.6); stones(g, 260, H, (.8, 2.6), cc, np.clip(br * .5 + gone * .4 + step(.1, .5, lo) * step(1., .8, lo), 0, 1) + 1e-4, .3, 'lumps', .55, 1.8); return .455, np.clip(A, 0, 1)


SHEETS = [roads, decals, plaza]
SIZES = {'plaza': (384., 2048)}          # sheets that cover more ground than the others
GROUNDS = [grass, dry, dirt, gravel, sand, crack, snow, mud, forest, conc, rock, infest, asphalt_plain]


# ------------------------------------------------------------------------------------------------ render
def render(name, mean, spp=48, alpha=None):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_adaptive_sampling = False; c.max_bounces = 3; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.3; res = N // 2 if FAST else N
    sc.render.resolution_x = sc.render.resolution_y = res; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'; sc.render.image_settings.compression = 15; sc.render.dither_intensity = 0
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; b = w.node_tree.nodes['Background']; b.inputs[0].default_value = (.93, .96, 1, 1); b.inputs[1].default_value = .85
    su = bpy.data.lights.new('sun', 'SUN'); su.energy = 1.5; su.angle = .25; su.color = (1, .96, .88); so = bpy.data.objects.new('sun', su); bpy.context.collection.objects.link(so); so.rotation_euler = Vector((-300, -260, 650)).to_track_quat('Z', 'Y').to_euler()
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = S; cam.clip_end = 400; co = bpy.data.objects.new('c', cam); co.location = (S / 2, -S / 2, 150); bpy.context.collection.objects.link(co); sc.camera = co
    vl = bpy.context.view_layer; vl.material_override = None; c.samples = 16 if FAST else spp; c.use_denoising = True; f = os.path.join('/tmp', f'g_{name}_%s.png'); sc.render.filepath = f % 'c'; bpy.ops.render.render(write_still=True)
    # height of everything as a grey picture
    m = bpy.data.materials.new('h'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); em = t.nodes.new('ShaderNodeEmission'); ge = t.nodes.new('ShaderNodeNewGeometry'); se = t.nodes.new('ShaderNodeSeparateXYZ'); mr = t.nodes.new('ShaderNodeMapRange')
    hi = max((max((ob.matrix_world @ Vector(q)).z for q in ob.bound_box) for ob in bpy.data.objects if ob.type == 'MESH')); lo = min((min((ob.matrix_world @ Vector(q)).z for q in ob.bound_box) for ob in bpy.data.objects if ob.type == 'MESH')); mr.inputs[1].default_value, mr.inputs[2].default_value = lo, hi
    t.links.new(ge.outputs['Position'], se.inputs[0]); t.links.new(se.outputs[2], mr.inputs[0]); t.links.new(mr.outputs[0], em.inputs[0]); t.links.new(em.outputs[0], o.inputs[0]); vl.material_override = m; sc.view_settings.view_transform = 'Raw'; c.samples = 8; c.use_denoising = False; sc.render.image_settings.color_depth = '16'; sc.render.filepath = f % 'h'; bpy.ops.render.render(write_still=True); sc.render.image_settings.color_depth = '8'; vl.material_override = None
    from PIL import Image
    a = np.asarray(Image.open(f % 'c').convert('RGB'), np.float32) / 255; im = bpy.data.images.load(f % 'h'); im.colorspace_settings.name = 'Non-Color'; px = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(px); z = px.reshape(res, res, 4)[::-1, :, 0] * (hi - lo)
    # even out large light and dark patches (they would show as a pattern when repeated), set the mean, sharpen a little
    if alpha is not None:       # a sheet: keep the colours as they are, add the alpha channel
        al = blur(alpha, .6); al = np.asarray(Image.fromarray((np.clip(al, 0, 1) * 255 + .5).astype(np.uint8)).resize((res, res), Image.LANCZOS)); l = a.mean(-1, keepdims=True); a = a + (l - blur(l[..., 0], 1.2)[..., None]) * .5; k = al[..., None] > 40; a = a * (mean / a[k[..., 0]].mean()); p0, p1 = np.percentile(z[al > 40], (.2, 99.8)); z = np.clip((z - p0) / (p1 - p0), 0, 1); p = os.path.join(OUT, name)
        Image.fromarray(np.dstack([(np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), al])).save(p + '_c.webp', quality=86, method=6, exact=True); Image.fromarray((z * 255 + .5).astype(np.uint8)).save(p + '_h.webp', quality=84, method=6); return p1 - p0
    l = a.mean(-1, keepdims=True); big = blur(l[..., 0], res / 9)[..., None]; a = a * (l.mean() / big) ** .6; l = a.mean(-1, keepdims=True); a = a + (l - blur(l[..., 0], 1.2)[..., None]) * .5; a = a * (mean / a.mean())
    z = z - blur(z, res / 6) * .7; p0, p1 = np.percentile(z, (.3, 99.7)); scale = p1 - p0; z = np.clip((z - p0) / scale, 0, 1); os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, name)
    Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(p + '_c.webp', quality=84, method=6); Image.fromarray((z * 255 + .5).astype(np.uint8)).save(p + '_h.webp', quality=82, method=6); return scale


if __name__ == '__main__':
    names = [q for q in sys.argv[1:] if not q.startswith('--')]
    for i, fn in enumerate(GROUNDS + SHEETS):
        nm = getattr(fn, 'name', fn.__name__)
        if names and nm not in names: continue
        S, N = SIZES.get(nm, (192., 1024)); t = time.time(); clear(); mean = fn(np.random.default_rng(1000 + i)); mean, al = mean if isinstance(mean, tuple) else (mean, None); sc = render(nm, mean, alpha=al); print(f'{nm}: height range {sc:.2f} units, {time.time() - t:.0f}s, {os.path.getsize(os.path.join(OUT, nm + "_c.webp")) // 1024} + {os.path.getsize(os.path.join(OUT, nm + "_h.webp")) // 1024} KB', flush=True)
