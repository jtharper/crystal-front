"""Trees, bushes and grass: leaf sprays modelled and rendered in Blender, then set onto branches as cut-out cards.
  python blender/trees.py [broad pine snow dead palm grass ...]
  models/t_NAME.glb     three different plants (meshes v1..v3), vertex colour = shading inside the crown
  models/t_NAME_c.webp  picture sheet: three sprays and the bark (lower right); alpha = cut-out"""
import json, math, os, struct, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import ground as G
from ground import TAU, leaf, lin, make, mix, rots, vary

OUT = os.path.join(G.HERE, '..', 'models'); Q = 512
rad = math.radians


# ------------------------------------------------------------------------------------------------ pictures of sprays
class Pic:
    """collects flat-lying geometry in the square -1..1 (x right, y up)"""
    def __init__(s, seed): s.g = np.random.default_rng(seed); s.V, s.F, s.C, s.n = [], [], [], 0

    def add(s, V, F, C):
        V = np.asarray(V, float); F = [list(f) + [f[-1]] * (4 - len(f)) for f in F]; s.V.append(V); s.F.append(np.asarray(F) + s.n); s.C.append(np.broadcast_to(np.asarray(C, float), (len(V), 3)).copy()); s.n += len(V)

    def leaf(s, p, a, l, w, c, z=0., tilt=.5):
        (V, F), sh = leaf(s.g, 1., w); M = rots(np.array([a]), s.g.normal(size=1) * tilt, s.g.normal(size=1) * tilt)[0]; V = (np.asarray(V) + [.5, 0, 0]) * l @ M.T + [p[0], p[1], z]; s.add(V, F, np.asarray(sh)[:, None] * vary(c, s.g, 1, .14, .05))

    def stem(s, P, r, r2, c, z=0.):
        P = np.asarray(P, float); n = len(P)
        for i in range(n):
            d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d) + 1e-9; q = np.array([-d[1], d[0]]); rr = r + (r2 - r) * i / (n - 1)
            if i == 0: ring = []
            ring.append([[*(P[i] + q * rr), z], [*P[i], z + rr], [*(P[i] - q * rr), z]])
        V = np.asarray(ring).reshape(-1, 3); F = [[3 * i + k, 3 * i + k + 1, 3 * i + k + 4, 3 * i + k + 3] for i in range(n - 1) for k in range(2)]; s.add(V, F, c)

    def blob(s, p, r, c, z=0., flat=.5):
        V, F = G.ico(s.g, flat=flat, lvl=1); s.add(V * r + [p[0], p[1], z], F, c)

    def render(s, w=Q, h=Q, half=(1., 1.), sun=1.1, sky=.9, spp=40):
        G.clear(); make('p', np.concatenate(s.V), np.concatenate(s.F), lin(np.concatenate(s.C)), rough=.75, smooth=False)
        sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = spp; c.use_adaptive_sampling = False; c.max_bounces = 4; c.use_denoising = False; sc.render.film_transparent = True; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'; sc.render.dither_intensity = 0
        wd = sc.world or bpy.data.worlds.new('w'); sc.world = wd; wd.use_nodes = True; b = wd.node_tree.nodes['Background']; b.inputs[0].default_value = (.93, .97, 1, 1); b.inputs[1].default_value = sky
        su = bpy.data.lights.new('sun', 'SUN'); su.energy = sun; su.angle = .3; so = bpy.data.objects.new('sun', su); bpy.context.collection.objects.link(so); so.rotation_euler = Vector((-.35, .55, .8)).to_track_quat('Z', 'Y').to_euler()
        cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2 * max(half); co = bpy.data.objects.new('c', cam); co.location = (0, 0, 20); bpy.context.collection.objects.link(co); sc.camera = co
        im = sc.render.image_settings; im.file_format = 'PNG'; im.color_mode = 'RGBA'; im.color_depth = '8'; f = f'/tmp/spray_{os.getpid()}.png'; sc.render.filepath = f; bpy.ops.render.render(write_still=True); sc.render.film_transparent = False; im.color_mode = 'RGB'
        from PIL import Image
        return np.asarray(Image.open(f).convert('RGBA'), np.float32) / 255


def spray_broad(seed, c0, c1, n=13, dens=1.):
    """bough of small leaves, stem coming in at the bottom: twigs fan out, the leaves sit in clumps at their ends with gaps between"""
    p = Pic(seed); g = p.g; tw = (.23, .18, .125); root = np.array([g.normal() * .05, -.98]); hub = np.array([g.normal() * .05, -.40]); p.stem([root, (root + hub) / 2 + g.normal(size=2) * .02, hub], .022, .013, tw)
    for i in range(n):
        q = i * 2.39996 + g.uniform(-.25, .25); d = .86 * math.sqrt((i + .4) / n) * g.uniform(.84, 1.08); e = np.array([math.cos(q) * d * .98, math.sin(q) * d * .93 + .03]); m = hub * .45 + e * .55 + g.normal(size=2) * .05; p.stem([hub + g.normal(size=2) * .02, m, e], .009, .003, tw, .02); a = math.atan2(*(e - hub)[::-1]); h0 = g.uniform(0, .20); r = g.uniform(.12, .21)
        for k in range(int(190 * r * dens)):
            o = g.normal(size=2) * r * .62; z = h0 + g.uniform(0, .24); aa = math.atan2(o[1], o[0]) * .5 + a * .5 + g.normal() * .8; w = e + o
            if max(abs(w[0]), abs(w[1])) < .93: p.leaf(w, aa, g.uniform(.052, .092), g.uniform(.36, .52), mix(c0, c1, np.clip(z * 2.4 + g.normal() * .17 - .02, 0, 1)), z, .5)
    return p


def spray_fir(seed, c0, c1, snow=0.):
    """fir branch: side twigs thick with needles"""
    p = Pic(seed); g = p.g; tw = (.23, .17, .12); main = [(.02 * math.sin(i + seed), -1 + 1.9 * i / 8) for i in range(9)]; p.stem(main, .028, .01, tw)
    def needles(P, L, n, z):
        P = np.asarray(P, float)
        for k in range(n):
            t = k / (n - 1) * (len(P) - 1); i = min(int(t), len(P) - 2); q = P[i] + (P[i + 1] - P[i]) * (t - i); d = P[i + 1] - P[i]; a = math.atan2(d[1], d[0])
            for s in (-1, 1): b = a + s * g.uniform(.55, .95); l = L * g.uniform(.75, 1.15); e = q + np.array([math.cos(b), math.sin(b)]) * l; w = np.array([-math.sin(b), math.cos(b)]) * .0105; zz = z + g.uniform(0, .05); c = mix(c0, c1, np.clip(g.normal(.5, .28), 0, 1)); p.add([[*(q - w), zz], [*(q + w), zz], [*(e + w * .4), zz + .02], [*(e - w * .4), zz + .02]], [[0, 1, 2, 3]], c)
    for i in range(15):
        t = .05 + .90 * i / 14; b = np.array([0, -1 + 1.9 * t]); sd = 1 if i % 2 else -1; a = rad(90 - sd * g.uniform(48, 60)); L = max(.14, .86 * (1 - t) ** .8 * g.uniform(.85, 1.1)); P = [b + np.array([math.cos(a + sd * .07 * k), math.sin(a + sd * .07 * k)]) * L * k / 5 for k in range(6)]; p.stem(P, .012, .004, tw, .015); needles(P, .115, int(10 + 52 * L), .02 + .01 * i)
        for k in range(1, 5):
            if L > .3: q = P[k]; aa = a + (1 if k % 2 else -1) * rad(42); l = L * .36 * (1 - k * .13); needles([q, q + np.array([math.cos(aa), math.sin(aa)]) * l], .095, int(6 + 44 * l), .03 + .01 * i)
        if snow:
            for k in range(int(26 * L)): s = g.uniform(.1, 1); q = np.array([np.interp(s * 5, range(6), [r[j] for r in P]) for j in (0, 1)]) + g.normal(size=2) * .035; p.blob(q, g.uniform(.035, .085) * snow, vary((.88, .91, .95), g, 1, .03, .01), .16 + g.uniform(0, .04), .45)
    needles(main, .12, 70, .2); return p


def spray_twigs(seed, col):
    """bare twigs"""
    p = Pic(seed); g = p.g
    def grow(b, a, L, r, d):
        P = [np.asarray(b, float)]; aa = a
        for k in range(5): aa += g.normal() * .16; P.append(P[-1] + np.array([math.cos(aa), math.sin(aa)]) * L / 5)
        p.stem(P, r, r * .45, vary(col, g, 1, .12, .03), g.uniform(0, .05))
        if d: [grow(P[k], a + g.choice((-1, 1)) * g.uniform(.45, .95), L * g.uniform(.45, .68), r * .55, d - 1) for k in (1, 2, 3, 4) if g.random() < .9]
    grow((0, -1), rad(90), 1.6, .034, 3); return p


def frond(seed, c0, c1):
    """palm leaf along x: 4 times as long as wide"""
    p = Pic(seed); g = p.g; p.stem([(-1 + 1.96 * i / 12, .012 * math.sin(i * .5)) for i in range(13)], .017, .004, (.50, .47, .22), .05)
    for i in range(66):
        t = (i + .5) / 66; x = -.90 + 1.86 * t; l = .235 * math.sin(math.pi * min(1, .16 + t * .92)) ** .55 * g.uniform(.86, 1.06)
        for s in (-1, 1): a = s * rad(64 - 30 * t + g.uniform(-6, 6)); e = np.array([x, 0]) + np.array([math.cos(a), math.sin(a)]) * l; w = .0135; z = g.uniform(0, .05); c = mix(c0, c1, np.clip(g.normal(.45, .3), 0, 1)); m = np.array([x, 0]) * .45 + e * .55; p.add([[x - w, 0, z], [x + w, 0, z], [m[0] + w * 1.1, m[1], z + .03], [m[0] - w * 1.1, m[1], z + .03], [*e, z]], [[0, 1, 2, 3], [3, 2, 4]], c)
    return p


def blades(seed, c0, c1, n=70, seedh=0):
    """standing grass seen from the side"""
    p = Pic(seed); g = p.g
    for k in range(n):
        x = g.normal() * .34; a = rad(90) - x * g.uniform(.2, 1.1) - g.normal() * .22; L = g.uniform(.8, 1.9) * (1 - .3 * abs(x)); w = g.uniform(.014, .028); P = [np.array([x * .75, -1.])]; aa = a
        for i in range(5): aa -= (math.copysign(1, x) * .10 + g.normal() * .03) * (i > 1); P.append(P[-1] + np.array([math.cos(aa), math.sin(aa)]) * L / 5)
        z = g.uniform(0, .4); c = vary(mix(c0, c1, np.clip(g.normal(.5, .3), 0, 1)), g, 1, .1, .03)[0]; V, C = [], []
        for i, q in enumerate(P): ww = w * (1 - (i / 5) ** 2 * .9); V += [[q[0] - ww, q[1], z], [q[0] + ww, q[1], z]]; C += [c * (.45 + .62 * i / 5)] * 2
        p.add(V, [[2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2] for i in range(5)], C)
        if seedh and k % 4 == 0: [p.blob(P[-1] + g.normal(size=2) * .02 + np.array([0, .03 * j]), .02, vary((.60, .50, .30), g, 1), z + .02, .6) for j in range(4)]
    return p


def bark(seed, c0, c1, rings=False):
    """bark that repeats up and down"""
    n = Q; h = G.spec(1.6, seed, 2, 60, n); w = G.spec(1.5, seed + 1, 1, 40, n); y, x = np.mgrid[0:n, 0:n] / n
    if rings: f = np.sin(y * TAU * 9 + (h - .5) * 2.2) * .5 + .5; H = f ** .6 * .7 + w * .3
    else: d1, d2, i, *_ = G.cells(120, seed, ((h - .5) * 14, (w - .5) * 60), 1., .22, n); H = G.step(0, 3.2, d2 - d1) * .7 + w * .3
    c = mix(c0, c1, np.clip(H * 1.1 - .05 + (h - .5) * .5, 0, 1)); return np.concatenate([np.clip(c, 0, 1), np.ones((n, n, 1))], -1).astype(np.float32)


# ------------------------------------------------------------------------------------------------ plants
class Plant:
    def __init__(s, seed): s.g = np.random.default_rng(seed); s.P, s.N, s.U, s.C, s.I = [], [], [], [], []

    def quad_strip(s, rows, nrm, uv, col):
        """rows of points (k rows of m), with normals, uv and shade per point"""
        o = len(s.P); k, m = len(rows), len(rows[0])
        for r, n, u, c in zip(rows, nrm, uv, col): s.P += [tuple(p) for p in r]; s.N += [tuple(np.asarray(q) / (np.linalg.norm(q) + 1e-9)) for q in n]; s.U += list(u); s.C += list(c)
        # the front of every face looks the way its normals point
        A = np.asarray(s.P[o:]).reshape(k, m, 3); back = (np.cross(A[1:, 1:] - A[:-1, :-1], A[1:, :-1] - A[:-1, 1:]) * np.asarray(s.N[o:]).reshape(k, m, 3)[:-1, :-1]).sum() < 0
        for i in range(k - 1):
            for j in range(m - 1): a = o + i * m + j; s.I += [(a, a + m + 1, a + 1), (a, a + m, a + m + 1)] if back else [(a, a + 1, a + m + 1), (a, a + m + 1, a + m)]

    def tube(s, pts, r, sides=6, rep=.09, ao=(1., 1.)):
        """branch with bark (lower right quarter of the sheet)"""
        P = [np.asarray(p, float) for p in pts]; n = len(P); rows, nrm, uv, col = [], [], [], []; L = 0; u = np.array([1., 0, 0])
        for i in range(n):
            d = P[min(i + 1, n - 1)] - P[max(i - 1, 0)]; d /= np.linalg.norm(d); u = u - d * (u @ d); u /= np.linalg.norm(u) + 1e-9; v = np.cross(d, u); L += np.linalg.norm(P[i] - P[i - 1]) if i else 0; rr = r[0] + (r[1] - r[0]) * (i / (n - 1)) ** .8; a = [TAU * k / sides for k in range(sides + 1)]; q = [math.cos(t) * u + math.sin(t) * v for t in a]
            rows.append([P[i] + w * rr for w in q]); nrm.append(q); vv = .5 + .012 + .476 * min(1, L * rep / 2); uv.append([(.512 + .476 * k / sides, vv) for k in range(sides + 1)]); col.append([ao[0] + (ao[1] - ao[0]) * i / (n - 1)] * (sides + 1))
        s.quad_strip(rows, nrm, uv, col)

    def card(s, base, up, side, h, w, pic, ctr, shade=1., droop=0., seg=1, nup=.5):
        """cut-out spray from its stem at `base` along `up`; ctr = middle of the crown for soft shading"""
        up, side = np.asarray(up, float), np.asarray(side, float); up /= np.linalg.norm(up); side = side - up * (side @ up); side /= np.linalg.norm(side) + 1e-9; u0, v0, uw, vh = pic; rows, nrm, uv, col = [], [], [], []; p = np.asarray(base, float)
        for i in range(seg + 1):
            t = i / seg; q = p + up * h * t + np.array([0, 0, -droop * h * t * t]); r = [q - side * w / 2, q + side * w / 2]; rows.append(r); nn = [(k - ctr) / (np.linalg.norm(k - ctr) + 1e-6) + np.array([0, 0, nup]) for k in r]; nrm.append(nn); uv.append([(u0, v0 + vh * (1 - t)), (u0 + uw, v0 + vh * (1 - t))]); col.append([shade * (.78 + .3 * t)] * 2)
        s.quad_strip(rows, nrm, uv, col)


def pad(t, c, o, tw, size, pic, ctr, shade, bend=.16, nup=.45):
    """bough lying on the outside of the crown: c middle, o outward direction, tw which way its tip points; the ends curl inwards"""
    o = np.asarray(o, float) / np.linalg.norm(o); u = np.asarray(tw, float); u = u - o * (u @ o); u /= np.linalg.norm(u) + 1e-9; s = np.cross(o, u); u0, v0, uw, vh = pic; rows, nrm, uv, col = [], [], [], []
    for i in range(3):
        k = i - 1; r = [c + u * size * .5 * k + s * size * .5 * j - o * bend * size * (k * k + j * j) for j in (-1, 0, 1)]; rows.append(r); nrm.append([(q - ctr) / (np.linalg.norm(q - ctr) + 1e-6) + np.array([0, 0, nup]) for q in r]); uv.append([(u0 + uw * (j + 1) / 2, v0 + vh * (1 - i / 2)) for j in (-1, 0, 1)]); col.append([shade * (.90 + .10 * i)] * 3)
    t.quad_strip(rows, nrm, uv, col)


m_ = .006; PICS = [(m_, m_, .5 - 2 * m_, .5 - 2 * m_), (.5 + m_, m_, .5 - 2 * m_, .5 - 2 * m_), (m_, .5 + m_, .5 - 2 * m_, .5 - 2 * m_)]


def rnd_dir(g, up=.2):
    d = g.normal(size=3); d /= np.linalg.norm(d); d[2] = abs(d[2]) * .8 + up if g.random() < .8 else d[2]; return d / np.linalg.norm(d)


def tuftpad(t, c, o, size, pic, cc, ctr, shade, up=.35):
    """one spray at a twig end: c middle, o the way it faces, cc middle of its clump, ctr middle of the crown. Light falls on it as on clump and crown together"""
    g = t.g; o = np.asarray(o, float) / np.linalg.norm(o); u = rnd_dir(g, .1); u = u - o * (u @ o); u /= np.linalg.norm(u) + 1e-9; s = np.cross(o, u); u0, v0, uw, vh = pic; rows, nrm, uv, col = [], [], [], []; bend = g.uniform(.10, .24); n0 = lambda q, m: (q - m) / (np.linalg.norm(q - m) + 1e-6)
    for i in range(3):
        k = i - 1; r = [c + u * size * .5 * k + s * size * .5 * j - o * bend * size * (k * k * .8 + j * j) for j in (-1, 0, 1)]; rows.append(r); nrm.append([n0(q, ctr) * .55 + n0(q, cc) * .55 + o * .25 + np.array([0, 0, up]) for q in r]); uv.append([(u0 + uw * (j + 1) / 2, v0 + vh * (1 - i / 2)) for j in (-1, 0, 1)]); col.append([shade * (.88 + .12 * i)] * 3)
    t.quad_strip(rows, nrm, uv, col)


def broad(seed, limbs=6, spread=1., tall=1.):
    """a free-standing tree: the limbs fork, every end carries a clump of sprays, and between the clumps one sees branches and shade"""
    t = Plant(seed); g = t.g; lean = g.normal(size=2) * .9; top = np.array([lean[0], lean[1], 10. * tall]); t.tube([(0, 0, -1.5), (lean[0] * .15, lean[1] * .15, 3.), (lean[0] * .55, lean[1] * .55, 7. * tall), top, top + [g.normal() * .8, g.normal() * .8, 5. * tall]], (1.25, .35), 6, ao=(.70, .40)); ends = [(top + np.array([g.normal() * 1., g.normal() * 1., 9.2 * tall]), 1.05)]
    for i in range(limbs):
        a = TAU * (i + g.uniform(-.30, .30)) / limbs; e = rad(g.uniform(18, 56)); z = g.uniform(5.2, 9.6) * tall; L = g.uniform(6.2, 9.4) * spread; b = np.array([lean[0] * z / 10, lean[1] * z / 10, z]); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); m = b + d * L * .55 + [0, 0, .5]; q = b + d * L + [0, 0, 1.2]; t.tube([b, m, q], (.50, .20), 4, ao=(.45, .40))
        ends.append((q, g.uniform(.86, 1.08)))
        for sg in (-1, 1, 0)[:3 if g.random() < .72 else 2]: aa = a + sg * g.uniform(.55, 1.0); ee = rad(g.uniform(10, 70)) if sg else rad(g.uniform(62, 86)); l = L * g.uniform(.36, .58); s = b + d * L * g.uniform(.45, .75) + [0, 0, .5]; w = s + np.array([math.cos(aa) * math.cos(ee), math.sin(aa) * math.cos(ee), math.sin(ee)]) * l; t.tube([s, w], (.24, .12), 3, ao=(.42, .40)); ends.append((w, g.uniform(.72, .98)))
    for k in range(3): a = TAU * (k + g.random()) / 3; s = top + [0, 0, 1.5]; w = top + np.array([math.cos(a) * 3.8 * spread, math.sin(a) * 3.8 * spread, g.uniform(4.2, 7.2) * tall]); t.tube([s, w], (.28, .12), 3, ao=(.42, .40)); ends.append((w, g.uniform(.84, 1.02)))
    zs = [q[2] for q, _ in ends]; z0, z1 = min(zs) - 1.5, max(zs) + 1.; ctr = np.array([top[0], top[1], z0 + (z1 - z0) * .30])
    for q, k in ends:
        o = q - ctr; o = o / (np.linalg.norm(o) + 1e-6); o[2] = max(o[2], -.1) + .45; o /= np.linalg.norm(o); R = 2.5 * k; f = np.clip((q[2] - z0) / (z1 - z0), 0, 1); far = np.clip(np.linalg.norm((q - ctr)[:2]) / 9., 0, 1); sh = (.36 + .46 * f + .16 * far) * g.uniform(.90, 1.10)
        for i in range(4):
            if i: a = TAU * (i + g.uniform(-.3, .3)) / 3; v = np.cross(o, [math.cos(a), math.sin(a), .2]); v /= np.linalg.norm(v) + 1e-6; d = o * g.uniform(.25, .75) + v; d /= np.linalg.norm(d)
            else: d = o
            tuftpad(t, q + d * R * (.55 if i else .62) + g.normal(size=3) * .25, d + g.normal(size=3) * .16, R * g.uniform(1.75, 2.25), PICS[g.integers(0, 3)], q - o * R * .4, ctr, sh * (1.10 if not i else .74 + .30 * max(d[2], 0)))
    return t


def pine(seed):
    """fir: many narrow boughs of uneven length, drooping below and rising towards the top, dark inside"""
    t = Plant(seed); g = t.g; H = g.uniform(26, 32); t.tube([(0, 0, -1.5), (0, 0, 7), (g.normal() * .3, g.normal() * .3, H * .94)], (.95, .10), 6, ao=(.7, .45)); n = 15
    for i in range(n):
        f = i / (n - 1); z = 3.4 + (H - 5.2) * f ** .94; L = 8.0 * (1 - f) ** .80 + 1.2; k = 9 if i < 5 else 8 if i < 9 else 6 if i < 12 else 4
        for j in range(k): a = TAU * (j + g.uniform(-.32, .32)) / k + i * .7; d = np.array([math.cos(a), math.sin(a), -.16 + .48 * f + g.normal() * .08]); l = L * g.uniform(.70, 1.14); sd = np.array([-math.sin(a), math.cos(a), g.uniform(-.35, .35)]); t.card([0, 0, z + g.uniform(-.8, .8)], d, sd, l, l * .64 + .5, PICS[g.integers(0, 3)], np.array([0, 0, z - 4.5]), (.42 + .56 * f) * g.uniform(.84, 1.12), .20 * (1 - f * .5), 2, .75)
    for j in range(3): a = TAU * j / 3 + 1; t.card([0, 0, H - 4.6], [math.cos(a) * .12, math.sin(a) * .12, 1], [-math.sin(a), math.cos(a), 0], 5, 2.4, PICS[j], np.array([0, 0, H - 8.]), 1.0)
    return t


def dead(seed):
    t = Plant(seed); g = t.g
    def grow(b, d, L, r, lv):
        P = [np.asarray(b, float)]; q = np.asarray(d, float)
        for k in range(3 if lv else 2): q = q + g.normal(size=3) * (.20 if lv < 2 else .3) + np.array([0, 0, .08]); q /= np.linalg.norm(q); P.append(P[-1] + q * L / (3 if lv else 2))
        t.tube(P, (r, r * .45), (7, 5, 4)[lv], ao=(.95, 1.))
        if lv < 2:
            for _ in range((6, 3)[lv]): i = g.integers(1, len(P)); a = g.uniform(0, TAU); e = q * .5 + np.array([math.cos(a), math.sin(a), g.uniform(.15, .8)]); s = P[i - 1] + (P[i] - P[i - 1]) * g.uniform(.45, 1) if lv or i > 1 else P[-1]; grow(s, e / np.linalg.norm(e), L * g.uniform(.42, .62), r * .46, lv + 1)
        if lv:
            for _ in range(2): sd = np.cross(q, rnd_dir(g)); l = L * g.uniform(.7, 1.1); t.card(P[-1] - q * l * .25, q + g.normal(size=3) * .25, sd, l, l * .9, PICS[g.integers(0, 3)], P[-1] - [0, 0, 6], 1., 0, 1, 1)
    grow((0, 0, -1.4), (g.normal() * .1, g.normal() * .1, 1), g.uniform(12, 15), g.uniform(1.0, 1.35), 0); return t


def palm(seed):
    t = Plant(seed); g = t.g; a = g.uniform(0, TAU); l = g.uniform(1.5, 5.); H = g.uniform(17, 22); P = [(math.cos(a) * l * k ** 1.7, math.sin(a) * l * k ** 1.7, -1.5 + (H + 1.5) * k) for k in (0, .12, .35, .6, .82, 1)]; t.tube(P, (1.05, .55), 7, .16, (.8, .8)); c = np.array(P[-1]); n = 13
    for i in range(n): b = TAU * (i + g.uniform(-.25, .25)) / n; e = (.62, .25, -.05)[i % 3] + g.uniform(-.1, .1); d = np.array([math.cos(b), math.sin(b), e]); L = g.uniform(10.4, 13.); side = np.array([-math.sin(b), math.cos(b), g.uniform(-.3, .3)]); fr = (m_, (i % 2) * .25 + m_, 1 - 2 * m_, .25 - 2 * m_); strip(t, c + [0, 0, -.2], d, side, L, L * .26, fr, c - [0, 0, 7], .85 + .15 * (e > .1), .52 + .2 * (e < .1))
    for k in range(6): b = TAU * k / 6 + .4; d = np.array([math.cos(b) * .5, math.sin(b) * .5, -1]); strip(t, c + [0, 0, -.3], d, np.array([-math.sin(b), math.cos(b), 0]), 5.4, 1.8, (m_, .25 * (k % 2) + m_, 1 - 2 * m_, .25 - 2 * m_), c, .5, 0.)
    return t


def strip(t, base, d, side, L, w, pic, ctr, shade, droop, seg=5):
    """long leaf whose picture runs along its length"""
    d = d / np.linalg.norm(d); side = side - d * (side @ d); side /= np.linalg.norm(side); u0, v0, uw, vh = pic; rows, nrm, uv, col = [], [], [], []
    for i in range(seg + 1): f = i / seg; q = np.asarray(base) + d * L * f + np.array([0, 0, -droop * L * f * f]); mid = q + np.array([0, 0, .1 * w]); r = [q - side * w / 2, mid, q + side * w / 2]; rows.append(r); nrm.append([(k - ctr) / np.linalg.norm(k - ctr) + np.array([0, 0, .8]) for k in r]); uv.append([(u0 + uw * f, v0), (u0 + uw * f, v0 + vh / 2), (u0 + uw * f, v0 + vh)]); col.append([shade * (.72 + .3 * f)] * 3)
    t.quad_strip(rows, nrm, uv, col)


def bush(seed, r=3.4, n=5):
    """shrub: a few clumps of different height close together"""
    t = Plant(seed); g = t.g; ctr = np.array([0, 0, -.6]); L = [(np.array([0, 0, r * .62]), 1.)]
    for i in range(n): a = TAU * (i + g.uniform(-.35, .35)) / n; k = g.uniform(.55, .95); L.append((np.array([math.cos(a) * r * k, math.sin(a) * r * k, r * g.uniform(.22, .50)]), g.uniform(.58, .92)))
    for q, k in L:
        o = q - ctr; o /= np.linalg.norm(o); R = r * .50 * k; t.tube([(q[0] * .25, q[1] * .25, -.6), q], (.13, .06), 3, ao=(.5, .45))
        for i in range(3):
            if i: a = TAU * (i / 2 + g.uniform(-.2, .2)); v = np.cross(o, [math.cos(a), math.sin(a), .1]); d = o * g.uniform(.2, .7) + v / (np.linalg.norm(v) + 1e-6); d /= np.linalg.norm(d)
            else: d = o
            tuftpad(t, q + d * R * .5, d + g.normal(size=3) * .18, R * g.uniform(1.9, 2.4), PICS[g.integers(0, 3)], q - o * R * .4, ctr, (.70 + .36 * max(d[2], 0)) * g.uniform(.88, 1.1), .7)
    return t


def tuft(seed, n=4):
    t = Plant(seed); g = t.g
    for i in range(n): a = math.pi * i / n + g.uniform(-.2, .2); d = np.array([g.normal() * .14, g.normal() * .14, 1]); h = g.uniform(3.2, 4.6); t.card([g.normal() * .4, g.normal() * .4, -.3], d, [math.cos(a), math.sin(a), 0], h, h * 1.15, PICS[g.integers(0, 3)], np.array([0, 0, -9.]), 1., 0, 1, 2)
    return t


# ------------------------------------------------------------------------------------------------ files
def sheet(quads):
    """four pictures as one sheet; colours run on under the cut-out so no dark fringe shows"""
    from scipy.ndimage import distance_transform_edt
    a = np.concatenate([np.concatenate(quads[:2], 1), np.concatenate(quads[2:], 1)], 0); al = a[..., 3]; m = al > .35; out = a.copy(); n = Q
    for y in (0, n):
        for x in (0, n):
            q = (slice(y, y + n), slice(x, x + n)); mm = m[q]
            if mm.any() and not mm.all(): i = distance_transform_edt(~mm, return_distances=False, return_indices=True); out[q][..., :3] = a[q][..., :3][i[0], i[1]]
    return out


def save(name, plants, img, q=86):
    from PIL import Image
    im = np.clip(img * 255 + .5, 0, 255).astype(np.uint8); Image.fromarray(im, 'RGBA').save(os.path.join(OUT, name + '_c.webp'), quality=q, alpha_quality=88, method=6, exact=True)
    views, accs, meshes, nodes, buf = [], [], [], [], b''; tris = []
    def put(a, tgt, ct, ty, norm=False, mm=False):
        nonlocal buf
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); views.append(dict(buffer=0, byteOffset=len(buf), byteLength=len(b), target=tgt)); buf += b; d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=ty)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(d); return len(accs) - 1
    for i, t in enumerate(plants):
        ax = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1); P, N_, U, C, I = np.asarray(t.P, float), np.asarray(t.N, float), np.asarray(t.U, float), np.asarray(t.C, float), np.asarray(t.I); at = dict(POSITION=put(ax(P).astype('<f4'), 34962, 5126, 'VEC3', mm=True)); nn = np.concatenate([np.round(np.clip(ax(N_), -1, 1) * 127), np.zeros((len(P), 1))], 1).astype(np.int8); at['NORMAL'] = put(nn, 34962, 5120, 'VEC3', True); views[-1]['byteStride'] = 4
        at['TEXCOORD_0'] = put(np.round(np.clip(U, 0, 1) * 65535).astype('<u2'), 34962, 5123, 'VEC2', True); cc = np.round(np.clip(C, 0, 1.2) / 1.2 * 255).astype(np.uint8); at['COLOR_0'] = put(np.stack([cc, cc, cc, np.full(len(cc), 255, np.uint8)], 1), 34962, 5121, 'VEC4', True); ix = put(I.astype('<u2').ravel(), 34963, 5123, 'SCALAR'); meshes.append(dict(name=f'v{i + 1}', primitives=[dict(attributes=at, indices=ix)])); nodes.append(dict(name=f'v{i + 1}', mesh=i)); tris.append(len(I))
    js = json.dumps(dict(asset=dict(version='2.0', generator='crystal-front art kit'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=accs, bufferViews=views, buffers=[dict(byteLength=len(buf))]), separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    with open(os.path.join(OUT, name + '.glb'), 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + buf)
    print(f'{name}: {tris} triangles, {os.path.getsize(os.path.join(OUT, name + "_c.webp")) // 1024} KB sheet', flush=True)


def do(k):
    B = bark
    if k == 'broad': im = sheet([spray_broad(i, (.12, .16, .055), (.42, .445, .185)).render() for i in (1, 2, 3)] + [B(5, (.13, .10, .075), (.40, .33, .25))]); save('t_broad', [broad(11), broad(12, 7, 1.10, .92), broad(13, 5, .88, 1.12), bush(14), bush(15, 2.6, 4)], im)
    if k == 'pine': im = sheet([spray_fir(i, (.080, .125, .062), (.25, .30, .15)).render() for i in (1, 2, 3)] + [B(6, (.12, .09, .07), (.36, .28, .21))]); save('t_pine', [pine(21), pine(22), pine(23), bush(24), bush(25, 2.6, 4)], im)
    if k == 'snow': im = sheet([spray_fir(i, (.08, .14, .10), (.20, .29, .20), 1.).render() for i in (1, 2, 3)] + [B(6, (.13, .11, .10), (.40, .36, .33))]); save('t_snow', [pine(21), pine(22), pine(23), bush(24), bush(25, 2.6, 4)], im)
    if k == 'dead': im = sheet([spray_twigs(i, (.36, .29, .215)).render() for i in (1, 2, 3)] + [B(7, (.20, .155, .115), (.52, .44, .35))]); save('t_dead', [dead(31), dead(32), dead(33), bush(34, 3.6, 5), bush(35, 2.8, 4)], im)
    if k == 'palm':
        f = [frond(i, (.20, .27, .08), (.48, .52, .20)).render(2 * Q, Q // 2, (1., .25)) for i in (1, 2)]; h = Q; a = np.concatenate([f[0], f[1]], 0); lo = np.concatenate([spray_broad(8, (.20, .26, .08), (.46, .48, .18), 12, .9).render(), B(9, (.25, .19, .13), (.56, .46, .34), True)], 1); im = sheet([a[:, :h], a[:, h:], lo[:, :h], lo[:, h:]]); PICS[:] = [PICS[2]] * 3; save('t_palm', [palm(41), palm(42), palm(43), bush(44), bush(45, 2.6, 4)], im)
    if k == 'grass': im = sheet([blades(1, (.22, .27, .10), (.52, .54, .24)).render(), blades(2, (.22, .27, .10), (.52, .54, .24), 46).render(), blades(3, (.24, .27, .11), (.55, .54, .26), 54, 1).render(), blades(4, (.24, .27, .11), (.55, .54, .26), 30, 1).render()]); save('t_grass', [tuft(51), tuft(52), tuft(53, 3)], im)


if __name__ == '__main__':
    for k in sys.argv[1:] or ['broad', 'pine', 'snow', 'dead', 'grass', 'palm']: t0 = time.time(); do(k); print(f'  {k}: {time.time() - t0:.0f}s', flush=True)
