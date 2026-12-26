"""Rocks and cliffs, carved from noise at high detail and baked onto light game meshes. Neutral stone colour: the game tints it per map.
m_rocks:  r1..r3 one tile, b1 b2 two tiles across, m1 m2 three tiles across, s1..s3 loose stones
m_cliffs: h1..h3 wall pieces 30 high, l1 l2 wall pieces 17 high; +x faces downhill, the wall runs along y, 66 long, the plateau begins at x = 0
m_mesa:   t1..t3 walls of table mountains, 48 high, laid out the same way"""
import numpy as np
import bpy, bmesh
from cfart import *

_ICO = {}


def ico(lvl):
    if lvl not in _ICO:
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=lvl, radius=1.); _ICO[lvl] = np.array([v.co[:] for v in bm.verts]), [tuple(v.index for v in f.verts) for f in bm.faces], np.array([[v.index for v in e.verts] for e in bm.edges]); bm.free()
    return _ICO[lvl]


def step(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def pn(P, seed=0):
    """gradient noise -1..1 for many points at once"""
    P = np.asarray(P, float) + seed * 17.31; i = np.floor(P).astype(np.int64); f = P - i; u = f * f * f * (f * (f * 6 - 15) + 10); out = np.zeros(len(P))
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                x, y, z = i[:, 0] + a, i[:, 1] + b, i[:, 2] + c; h = (x * 374761393 + y * 668265263 + z * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h = h ^ (h >> 16)
                g = np.stack([((h >> s) & 1023) / 511.5 - 1 for s in (0, 10, 20)], 1); d = f - np.array([a, b, c]); w = (u[:, 0] if a else 1 - u[:, 0]) * (u[:, 1] if b else 1 - u[:, 1]) * (u[:, 2] if c else 1 - u[:, 2]); out += w * (g * d).sum(1)
    return out * 1.5


def fbm(P, k, seed, o=4): return sum(pn(P * k * 2 ** i, seed + i) * .5 ** i for i in range(o))


def cells(P, k, seed):
    """split space into irregular blocks: distance to the nearest joint, and a random number and tilt for each block"""
    Q = np.asarray(P) * k; i = np.floor(Q).astype(np.int64); n = len(Q); d1 = np.full(n, 9.); d2 = np.full(n, 9.); r = np.zeros((n, 4)); off = np.zeros((n, 3))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i + (dx, dy, dz); h = (c[:, 0] * 374761393 + c[:, 1] * 668265263 + c[:, 2] * 2147483647 + seed * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; h ^= h >> 16; g = ((h * 2654435761) & 0xffffffff) ^ (h >> 7)
                v = c + .12 + .76 * np.stack([(h >> t & 1023) / 1023. for t in (0, 10, 20)], 1) - Q; d = np.sqrt((v * v).sum(1)); w = d < d1; d2 = np.where(w, d1, np.minimum(d2, d)); d1 = np.where(w, d, d1)
                q = np.stack([(g >> t & 255) / 127.5 - 1 for t in (0, 8, 16, 24)], 1); r[w] = q[w]; off[w] = -v[w]
    return d2 - d1, r, off


def crag(g, sx, sy, sz, lvl=5, sharp=70, lean=(2, 20), flat=.10, rough=1., foot=5., n=(6, 9)):
    """block of rock: a many-sided stump with broken corners, split along a few joints and beds. Returns points (base around z = 0) and faces"""
    d, F, E = ico(lvl); k = int(g.integers(*n)); pl = [((g.normal() * flat, g.normal() * flat, 1.), g.uniform(.94, 1.04))]; a0 = g.uniform(0, TAU)
    for i in range(k): a = a0 + TAU * (i + g.uniform(-.36, .36)) / k; e = math.radians(g.uniform(*lean)); pl.append(((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)), g.uniform(.78, 1.04)))
    for i in range(7): a = a0 + TAU * (i + g.uniform(-.4, .4)) / 7; e = math.radians(g.uniform(26, 62)); pl.append(((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)), g.uniform(.86, 1.10)))
    pl.append(((0, 0, -1.), .5)); s = np.zeros(len(d))
    for v, h in pl: v = np.asarray(v) / np.linalg.norm(v); s += (np.maximum(d @ v, 0) / h) ** sharp
    P = d * (s ** (-1 / sharp))[:, None] * np.array([sx / 2, sy / 2, sz]); D = d * np.array([1 / sx, 1 / sy, 1 / sz]); D /= np.linalg.norm(D, axis=1)[:, None]; up = np.clip(D[:, 2], 0, 1); sd = int(g.integers(1, 9999)); A = min(1., (sx + sy) / 60) * rough
    W = P + np.stack([fbm(P, .05, sd + j, 2) for j in (1, 2, 3)], 1) * 2.2; W = W @ np.array([[1, 0, .12], [0, 1, -.09], [-.12, .09, 1]]).T; o = np.zeros(len(P))
    for kk, amp, tl in (((.052, .052, .066), 2.6, .20), ((.15, .15, .22), .75, .16)):   # blocks that stand out or sit back, each with its own tilt
        e, r, off = cells(W, np.array(kk), sd + int(amp * 100)); o += (amp * r[:, 0] + tl / kk[0] * (off * r[:, 1:4]).sum(1) * .5) * np.clip(e / .05, 0, 1)
    q = W[:, 2] * .12 + sd; l = q - np.floor(q); h = (np.sin(np.floor(q) * 12.9898) * 43758.5453) % 1.; o += (np.where(l < .12, l / .12, 1 - (l - .12) / .88 * .7) - .5) * (.3 + 1.5 * h) * (1 - up); c = np.bincount(E.ravel(), minlength=len(P))
    o = .7 * o + .3 * (np.bincount(E[:, 0], o[E[:, 1]], len(P)) + np.bincount(E[:, 1], o[E[:, 0]], len(P))) / c   # no torn teeth where a bed steps back
    o += fbm(P, .13, sd + 9, 3) * .85 - np.clip(.16 - np.abs(pn(W * (.10, .10, .035), sd + 5)), 0, 1) / .16 * 1.1 - np.clip(.12 - np.abs(pn(W * (.05, .05, .21), sd + 6)), 0, 1) / .12 * .8 + np.abs(pn(P * .5, sd + 12)) * .25
    P = P + D * (o * A)[:, None]; P[:, 2] = np.maximum(P[:, 2], -foot); return P, F


def decimate(V, F, n):
    """lighter copy with about n triangles"""
    me = bpy.data.meshes.new('d'); me.from_pydata([tuple(v) for v in V], [], F); o = bpy.data.objects.new('d', me); bpy.context.collection.objects.link(o); md = o.modifiers.new('d', 'DECIMATE'); md.ratio = n / len(F); md.use_collapse_triangulate = True
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); v, f = [tuple(q.co) for q in ev.vertices], [tuple(q.vertices) for q in ev.polygons]; bpy.data.objects.remove(o); bpy.data.meshes.remove(me); return np.array(v), f


def rock(a, g, sx, sy, sz, at=(0, 0, 0), rz=0., tilt=(0, 0), tris=150, lvl=5, **kw):
    V, F = crag(g, sx, sy, sz, lvl, **kw); v, f = decimate(V, F, tris)
    with a.at(*at, rx=tilt[0], ry=tilt[1], rz=rz): a.add([Vector(q) for q in V], F, 'stone', hi=True, smooth=60); a.add([Vector(q) for q in v], f, 'stone', lo=True, smooth=50)


TAU = 2 * math.pi


def outcrop(a, k):
    """r1..r3, b1 b2, m1 m2 around the origin"""
    if k < 3:
        g = np.random.default_rng(900 + k); sx, sy, sz = ((33, 29, 25), (36, 27, 34), (30, 34, 19))[k]; rock(a, g, sx, sy, sz, tris=210); rock(a, g, 13, 11, 9, (sx * .45, -sy * .36, -.6), g.uniform(0, 360), tris=70, lvl=4); rock(a, g, 9, 10, 6, (-sx * .42, sy * .42, -.6), g.uniform(0, 360), tris=50, lvl=4); return
    B = (((44, 38, 50, -7, 6, 10, 230), (36, 34, 36, 15, -9, 40, 170), (26, 24, 23, -17, -18, 70, 110), (24, 20, 16, 23, 17, 20, 90)), ((50, 30, 40, 0, 9, -24, 230), (32, 30, 54, -10, -7, 15, 190), (28, 26, 27, 19, -13, 50, 120), (18, 20, 14, -25, 17, 0, 80)),
         ((58, 50, 70, -4, 7, 20, 280), (46, 40, 52, 25, -11, 60, 200), (44, 36, 44, -30, -12, 0, 190), (36, 34, 32, 9, -33, 30, 140), (34, 30, 29, -24, 32, 80, 130), (30, 28, 22, 34, 28, 10, 110)), ((66, 44, 58, 5, 11, -30, 280), (42, 46, 76, -10, -9, 10, 240), (40, 36, 46, 28, -17, 40, 170), (40, 32, 34, -32, 21, 70, 150), (34, 32, 28, -25, -32, 20, 130), (28, 26, 20, 36, 27, 50, 100)))[k - 3]
    g = np.random.default_rng(917 + k)
    for sx, sy, sz, px, py, rz, t in B: rock(a, g, sx, sy, sz, (px, py, -1), rz, (g.normal() * 3, g.normal() * 3), tris=t)


def wallpiece(a, i):
    """one stretch of a cliff: a sheet from the scree at the foot up the broken face and back over the rim, where the plateau begins (x = 0). Both ends turn back so that neighbours close up"""
    H = (30, 30, 30, 17, 17)[i]; k = H / 30; g = np.random.default_rng(1180 + i); L = 66.; sd = 40 + 7 * i; nu, nv = 300, 210
    pr = np.array([(15 * k + 2, -8), (11 * k + 1, 1.5), (8.5 * k, H * .22), (6. * k, H * .62), (4.2 * k, H - 2.2), (1.6, H - .1), (-3, H + .8), (-8, H - .5), (-12, H - 4), (-13, H - 9)], float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; q = np.linspace(0, s[-1], nv); X, Z = np.interp(q, s, pr[:, 0]), np.interp(q, s, pr[:, 1])
    ker = np.exp(-np.linspace(-2, 2, 25) ** 2); ker /= ker.sum(); sm = lambda v: np.convolve(np.pad(v, 12, 'edge'), ker, 'valid'); X, Z = sm(X), sm(Z); tx, tz = np.gradient(X), np.gradient(Z); m = np.hypot(tx, tz); nx, nz = sm(tz / m), sm(-tx / m); y = np.linspace(-L / 2, L / 2, nu)
    x, yy, z = np.repeat(X, nu), np.tile(y, nv), np.repeat(Z, nu); N = np.stack([np.repeat(nx, nu), np.zeros(nu * nv), np.repeat(nz, nu)], 1); up = np.clip(N[:, 2], 0, 1); fa = 1 - step(.55, .95, up); P0 = np.stack([x, yy, z], 1)
    sway = (pn(np.stack([yy * .042, z * .012, yy * 0], 1), sd) * 5.2 + pn(np.stack([yy * .11, z * .02, yy * 0], 1), sd + 1) * 2.) * (.55 + .45 * k); end = np.clip((np.abs(yy) - L * .33) / (L * .17), 0, 1) ** 2 * 8 * k; x = x + (sway - end) * step(-14, -6, x)
    W = np.stack([x * .6, yy + fbm(P0, .05, sd + 2, 2) * 3.4, z + fbm(P0, .05, sd + 3, 2) * 3.], 1); o = np.zeros(len(x))
    for kk, amp, tl in (((.03, .070, .027), 4.4 * (.5 + .5 * k), .24), ((.06, .15, .085), 1.45, .20), ((.2, .42, .30), .42, .14)):
        e, r, off = cells(W, np.array(kk), sd + int(amp * 100)); j = np.clip(e / .06, 0, 1); o += (amp * r[:, 0] + tl / kk[1] * (off * r[:, 1:4]).sum(1) * .5) * j - (1 - j) * amp * .40
    b = W[:, 2] * .13 + sd + W[:, 1] * .006; l = b - np.floor(b); h = (np.sin(np.floor(b) * 12.9898) * 43758.5453) % 1.; o += (np.where(l < .10, l / .10, 1 - (l - .10) / .90 * .75) - .5) * (.4 + 2.4 * h)
    o += fbm(P0, .13, sd + 9, 3) * .9 - np.clip(.15 - np.abs(pn(W * (.10, .13, .035), sd + 5)), 0, 1) / .15 * 1.3 + np.abs(pn(P0 * .5, sd + 12)) * .25; o = o * (.16 + .84 * fa)
    o = o.reshape(nv, nu); o[1:-1, 1:-1] = o[1:-1, 1:-1] * .6 + .1 * (o[:-2, 1:-1] + o[2:, 1:-1] + o[1:-1, :-2] + o[1:-1, 2:]); o = o.ravel(); V = np.stack([x, yy, z], 1) + N * o[:, None]; F = [(r * nu + c, r * nu + c + 1, (r + 1) * nu + c + 1, (r + 1) * nu + c) for r in range(nv - 1) for c in range(nu - 1)]
    v, f = decimate(V, F, 460 if H > 20 else 340); a.add([Vector(t) for t in V], F, 'stone', hi=True, smooth=60); a.add([Vector(t) for t in v], f, 'stone', lo=True, smooth=50)
    for j in range(4): t = g.uniform(6, 12) * (.6 + .4 * k); rock(a, g, t, t * g.uniform(.7, 1), t * g.uniform(.5, .85), (13 * k + g.uniform(0, 7), (j - 1.5) * L * .23 + g.uniform(-5, 5), -1), g.uniform(0, 360), tris=44, lvl=4)


def mesawall(a, i):
    """one stretch of the wall of a table mountain, 48 high: heaped rubble at the foot, two bands of layered rock with a ledge between them, a rounded rim that carries on under the ground of the flat top. Laid out like wallpiece: the flat top begins at x = 0"""
    H = 48.; g = np.random.default_rng(2210 + i); L = 66.; sd = 90 + 11 * i; nu, nv = 330, 300
    zl = 25. + (-4, 3, 0)[i]   # height of the ledge
    pr = np.array([(27, -9), (23.5, -1), (18, 4.6), (13.4, 10), (11.6, 12.4), (10.2, zl - 1.5), (9.2, zl), (6.2, zl + 1.6), (5.2, zl + 3), (4.2, H - 5), (2.6, H - .8), (-1, H + .7), (-6, H + .8), (-12, H - .2), (-19, H - 1.7), (-27, H - 4.2), (-33, H - 9)], float)
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(pr, axis=0).T))]; q = np.linspace(0, s[-1], nv); X, Z = np.interp(q, s, pr[:, 0]), np.interp(q, s, pr[:, 1])
    ker = np.exp(-np.linspace(-2, 2, 15) ** 2); ker /= ker.sum(); sm = lambda v: np.convolve(np.pad(v, 7, 'edge'), ker, 'valid'); X, Z = sm(X), sm(Z); tx, tz = np.gradient(X), np.gradient(Z); m = np.hypot(tx, tz); nx, nz = sm(tz / m), sm(-tx / m); y = np.linspace(-L / 2, L / 2, nu)
    x, yy, z = np.repeat(X, nu), np.tile(y, nv), np.repeat(Z, nu); N = np.stack([np.repeat(nx, nu), np.zeros(nu * nv), np.repeat(nz, nu)], 1); up = np.clip(N[:, 2], 0, 1); fa = 1 - step(.45, .92, up); foot = 1 - step(9, 15, z); P0 = np.stack([x, yy, z], 1)
    sway = pn(np.stack([yy * .034, z * .006, yy * 0], 1), sd) * 5.4 + pn(np.stack([yy * .09, z * .014, yy * 0], 1), sd + 1) * 2.6 * fa; end = np.clip((np.abs(yy) - L * .34) / (L * .16), 0, 1) ** 2 * 7; z = z - end * .7 * step(H - 9, H - 1, z); x = x + (sway - end) * step(-32, -9, x)   # the ends dip under the ground on top
    W = np.stack([x * .5, yy + fbm(P0, .045, sd + 2, 2) * 3., z + fbm(P0, .04, sd + 3, 2) * 1.6], 1); o = np.zeros(len(x))
    # upright pillars, then slabs, then small breaks: each block stands out or sits back a little and is tilted its own way
    for kk, amp, tl in (((.02, .052, .021), 3.7, .17), ((.05, .105, .150), 1.35, .13), ((.2, .33, .48), .40, .12)):
        e, r, off = cells(W, np.array(kk), sd + int(amp * 100)); j = np.clip(e / .055, 0, 1); o += ((amp * r[:, 0] + tl / kk[1] * (off * r[:, 1:4]).sum(1) * .5) * j - (1 - j) * amp * .34) * (1 - foot * .6)
    # beds: hard layers stand out like shelves, soft ones are hollowed out
    b = W[:, 2] * .155 + sd + W[:, 1] * .003; k = np.floor(b); l = b - k; h = (np.sin(k * 12.9898 + sd) * 43758.5453) % 1.; o += (np.where(l < .16, l / .16, 1 - np.clip((l - .74) / .26, 0, 1) * .8) - .5) * (.3 + 3.1 * h * h) * (1 - foot)
    o += fbm(P0, .11, sd + 9, 3) * (.9 + foot * 1.6) - np.clip(.10 - np.abs(pn(W * (.05, .060, .012), sd + 5)), 0, 1) / .10 * 1.5 * (1 - foot) + np.abs(pn(P0 * .45, sd + 12)) * .3; o = o * (.12 + .88 * np.maximum(fa, foot))
    o = o.reshape(nv, nu); o[1:-1, 1:-1] = o[1:-1, 1:-1] * .55 + .1125 * (o[:-2, 1:-1] + o[2:, 1:-1] + o[1:-1, :-2] + o[1:-1, 2:]); o = o.ravel(); V = np.stack([x, yy, z], 1) + N * o[:, None]; F = [(r * nu + c, r * nu + c + 1, (r + 1) * nu + c + 1, (r + 1) * nu + c) for r in range(nv - 1) for c in range(nu - 1)]
    v, f = decimate(V, F, 700); a.add([Vector(t) for t in V], F, 'stone', hi=True, smooth=60); a.add([Vector(t) for t in v], f, 'stone', lo=True, smooth=50)
    for j in range(7): t = g.uniform(5, 13); rock(a, g, t, t * g.uniform(.7, 1), t * g.uniform(.5, .85), (17 + g.uniform(-2, 9), (j - 3) * L * .135 + g.uniform(-4, 4), g.uniform(-1, 1.5)), g.uniform(0, 360), tris=40, lvl=4)


def m_mesa():
    a = Art('m_mesa', 2048, ex=1.8, zdust=4); a.fac = 'n'
    for i, n in enumerate(('t1', 't2', 't3')):
        with a.part(n, 150 * i, 0, 0): mesawall(a, i)
    return a


def m_rocks():
    a = Art('m_rocks', 2048, ex=1.7, zdust=5); a.fac = 'n'
    for k, n in enumerate(('r1', 'r2', 'r3', 'b1', 'b2', 'm1', 'm2')):
        with a.part(n, 170 * k, 0, 0): outcrop(a, k)
    for i, (s, h) in enumerate(((7.4, 5.2), (5.4, 3.0), (3.4, 2.6))):
        with a.part(f's{i + 1}', 1200 + 40 * i, 0, 0): rock(a, np.random.default_rng(960 + i), s, s * .8, h, tris=46, lvl=3, rough=.8)
    return a


def m_cliffs():
    a = Art('m_cliffs', 2048, ex=1.8, zdust=4); a.fac = 'n'
    for i, n in enumerate(('h1', 'h2', 'h3', 'l1', 'l2')):
        with a.part(n, 130 * i, 0, 0): wallpiece(a, i)
    return a


ALL = [m_rocks, m_cliffs, m_mesa]
