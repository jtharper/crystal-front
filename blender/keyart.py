"""The picture behind the main menu (tex/menu/*.webp), made of the game's own models.
python blender/keyart.py [sky] [scene] [mix] [logo] [--draft] [--spp N] [--raw DIR]      no step named = all
sky: clouds and smoke, light marched through a volume (numba); scene: the models in Cycles; mix: haze, light shafts, glow, colour;
logo: the title in metal.
Lengths are game units, y points away from the camera."""
import importlib, math, os, sys, time
import numpy as np
from numba import njit, prange
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
sys.path[:0] = [HERE, os.path.join(HERE, 'models')]
av = sys.argv[1:]; DRAFT = '--draft' in av


def opt(k, d):
    return av[av.index(k) + 1] if k in av else d


RAW = opt('--raw', '/tmp/cf-key'); os.makedirs(RAW, exist_ok=True)
W, H = (960, 540) if DRAFT else (2048, 1152)
LENS, SENS, SHIFT = 29., 36., .12                       # focal length and width of the picture on the film, mm; everything moved right by this part of the width: the menu stands on the left
CAM = np.array([0., 0., 12.5]); PITCH = math.radians(2.2)   # height of a soldier's eyes, looking a little upward
SUN = np.array([math.sin(math.radians(-3.2)), math.cos(math.radians(-3.2)), math.tan(math.radians(8.2))]); SUN /= np.linalg.norm(SUN)


def rays():
    """direction through every pixel"""
    k = SENS / LENS; u = (np.arange(W) + .5) / W - .5 - SHIFT; v = .5 - (np.arange(H) + .5) / H
    x = np.broadcast_to(u * k, (H, W)); z = np.broadcast_to((v * k * H / W)[:, None], (H, W)); y = np.ones((H, W))
    c, s = math.cos(PITCH), math.sin(PITCH); d = np.stack([x, y * c - z * s, y * s + z * c], -1); return d / np.linalg.norm(d, axis=-1, keepdims=True)


# ---------------------------------------------------------------------------------------------------------------------
# noise volumes that repeat at their borders
@njit(cache=False)
def _h(x, y, z, s):
    n = (x * 374761393 + y * 668265263 + z * 2147483647 + s * 1274126177) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; n = ((n ^ (n >> 16)) * 2246822519) & 0xffffffff
    return ((n ^ (n >> 15)) & 0xffffff) / 16777216.


@njit(parallel=True, fastmath=True, cache=False)
def worley(N, p, s):
    """1 = at a scattered point, 0 = far from all of them"""
    o = np.empty((N, N, N), np.float32)
    for k in prange(N):
        for j in range(N):
            for i in range(N):
                x, y, z = i * p / N, j * p / N, k * p / N; a, b, c = int(x), int(y), int(z); m = 9.
                for dz in range(-1, 2):
                    for dy in range(-1, 2):
                        for dx in range(-1, 2):
                            q, r, t = (a + dx) % p, (b + dy) % p, (c + dz) % p
                            d = (a + dx + _h(q, r, t, s) - x) ** 2 + (b + dy + _h(q, r, t, s + 1) - y) ** 2 + (c + dz + _h(q, r, t, s + 2) - z) ** 2
                            if d < m: m = d
                o[k, j, i] = 1. - min(1., math.sqrt(m))
    return o


@njit(parallel=True, fastmath=True, cache=False)
def value(N, p, s):
    o = np.empty((N, N, N), np.float32)
    for k in prange(N):
        for j in range(N):
            for i in range(N):
                x, y, z = i * p / N, j * p / N, k * p / N; a, b, c = int(x), int(y), int(z); u, v, w = x - a, y - b, z - c
                u, v, w = u * u * (3 - 2 * u), v * v * (3 - 2 * v), w * w * (3 - 2 * w); t = 0.
                for q in range(8):
                    e, f, g = q & 1, q >> 1 & 1, q >> 2
                    t += _h((a + e) % p, (b + f) % p, (c + g) % p, s) * (u if e else 1 - u) * (v if f else 1 - v) * (w if g else 1 - w)
                o[k, j, i] = t
    return o


def volumes():
    N = 96 if DRAFT else 128
    fb = sum(value(N, 4 << i, 5 + i) * .5 ** i for i in range(5)) / 1.9375
    wo = worley(N, 5, 31) * .625 + worley(N, 10, 41) * .25 + worley(N, 20, 51) * .125
    fine = worley(64, 6, 61) * .55 + worley(64, 12, 71) * .30 + value(64, 16, 81) * .15
    base = np.clip((fb - (1 - wo) * .62) / (1 - (1 - wo) * .62) + .18, 0, 1).astype(np.float32)   # billows with soft fringes
    return base, fine.astype(np.float32), fb.astype(np.float32)


@njit(fastmath=True, cache=False)
def tri(T, x, y, z):
    N = T.shape[0]; x = (x - math.floor(x)) * N; y = (y - math.floor(y)) * N; z = (z - math.floor(z)) * N
    a, b, c = int(x), int(y), int(z); u, v, w = x - a, y - b, z - c; a %= N; b %= N; c %= N; e, f, g = (a + 1) % N, (b + 1) % N, (c + 1) % N
    return (((T[c, b, a] * (1 - u) + T[c, b, e] * u) * (1 - v) + (T[c, f, a] * (1 - u) + T[c, f, e] * u) * v) * (1 - w)
            + ((T[g, b, a] * (1 - u) + T[g, b, e] * u) * (1 - v) + (T[g, f, a] * (1 - u) + T[g, f, e] * u) * v) * w)


H0, H1 = 5200., 11500.          # the storm: height of its base and top


@njit(fastmath=True, cache=False)
def cloud(B, F, L, x, y, z, fine):
    h = (z - H0) / (H1 - H0)
    if h <= 0. or h >= 1.: return 0.
    cov = tri(L, x / 97000. + .13, y / 97000. + .47, .3) * .9 + tri(L, x / 37000. + .7, y / 37000., .6) * .35
    cov = min(1., max(0., (cov - .34) * 2.9))
    pro = min(1., h / .10) * min(1., (1. - h) / .45)
    b = tri(B, x / 26000., y / 26000., z / 15000.) * pro; d = (b - (1. - cov)) / max(.05, cov)
    if d <= 0.: return 0.
    if fine: d -= (1. - tri(F, x / 3600., y / 3600., z / 3000.)) * .38 * (1. - .6 * min(1., d))
    return max(0., min(1., d * 1.6))


# smoke rising from fires in the town: x, y of the foot, first radius, growth, lean, strength
PLUMES = np.array([[-560., 1500., 26., .20, .30, 1.], [310., 1900., 34., .23, .26, 1.], [-1350., 2700., 50., .26, .30, .9], [1250., 2500., 46., .25, .24, .9]])


@njit(fastmath=True, cache=False)
def plume(B, F, P, x, y, z, fine):
    s = 0.
    if z < 0. or z > 1150.: return 0.
    for k in range(P.shape[0]):
        cx = P[k, 0] + P[k, 4] * z + 24. * math.sin(z / 105. + k * 2.) * min(1., z / 220.); cy = P[k, 1] + .10 * z; r = P[k, 2] + P[k, 3] * z
        q = math.hypot(x - cx, y - cy) / r
        if q > 1.7: continue
        n = tri(B, x / 330. + k * .37 - z * P[k, 4] / 330., y / 330., (z - 60. * k) / 420.); d = 1.18 - q * 1.05 + (n - .42) * 1.9
        if d <= 0.: continue
        if fine: d -= (1. - tri(F, x / 58., y / 58., z / 66.)) * .50 * min(1., q + .2)
        s = max(s, min(1., d * 2.2) * P[k, 5] * max(0., 1. - z / 1150.) ** .8)
    return max(0., s)


@njit(parallel=True, fastmath=True, cache=False)
def march(B, F, L, P, D, Z, sun, jit, nc, np_):
    """light and cover of clouds (0..3) and of smoke (4..7) along every ray; Z: where the scene hides the smoke"""
    h, w, _ = D.shape; O = np.zeros((h, w, 8), np.float32)
    ss = np.array([1.00, .56, .27]) * 4.6; amb = np.array([.080, .112, .128]); glow = np.array([1., .30, .06])
    for j in prange(h):
        for i in range(w):
            dx, dy, dz = D[j, i]; mu = dx * sun[0] + dy * sun[1] + dz * sun[2]
            g = .80; p1 = (1 - g * g) / (1 + g * g - 2 * g * mu) ** 1.5 * .0796; g = .25; p2 = (1 - g * g) / (1 + g * g - 2 * g * mu) ** 1.5 * .0796; ph = p1 * .62 + p2 * .55
            if dz > .012:
                t0 = H0 / dz; t1 = min(H1 / dz, t0 + 52000.); n = nc; st = (t1 - t0) / n; T = 1.; c0 = c1 = c2 = 0.; dist = 0.
                for k in range(n):
                    t = t0 + (k + jit[j % 64, i % 64]) * st; x, y, z = dx * t, dy * t, dz * t; d = cloud(B, F, L, x, y, z, True)
                    if d <= 0.: continue
                    od = 0.; s = 260.
                    for q in range(6): od += cloud(B, F, L, x + sun[0] * s, y + sun[1] * s, z + sun[2] * s, q < 2) * s * .8; s *= 1.85
                    e = d * .00115; li = math.exp(-od * .00085) * .80 + math.exp(-od * .00022) * .20; li *= 1. - .72 * math.exp(-d * 5.); hh = (z - H0) / (H1 - H0); a = 1. - math.exp(-e * st)
                    c0 += T * a * (ss[0] * li * ph + amb[0] * (.30 + 1.0 * hh)); c1 += T * a * (ss[1] * li * ph + amb[1] * (.30 + 1.0 * hh)); c2 += T * a * (ss[2] * li * ph + amb[2] * (.30 + 1.0 * hh)); dist += T * a * t; T *= 1. - a
                    if T < .01: break
                O[j, i, 0], O[j, i, 1], O[j, i, 2], O[j, i, 3] = c0, c1, c2, 1. - T
            if np_ and dy > .2:
                T = 1.; c0 = c1 = c2 = 0.; tz = 3400. / dy; t0 = 1150. / dy; n = np_; st = (tz - t0) / n
                for k in range(n):
                    t = t0 + (k + jit[(j + 17) % 64, (i + 5) % 64]) * st
                    if t > Z[j, i]: break
                    x, y, z = dx * t, dy * t, dz * t + 12.5; d = plume(B, F, P, x, y, z, True)
                    if d <= 0.: continue
                    od = 0.; s = 14.
                    for q in range(5): od += plume(B, F, P, x + sun[0] * s, y + sun[1] * s, z + sun[2] * s, False) * s * .8; s *= 1.8
                    li = math.exp(-od * .030) * .85 + math.exp(-od * .007) * .15; a = 1. - math.exp(-d * .055 * st); f = math.exp(-max(0., z) / 42.) * 1.6
                    c0 += T * a * (.055 + ss[0] * li * ph * .30 + glow[0] * f); c1 += T * a * (.056 + ss[1] * li * ph * .30 + glow[1] * f); c2 += T * a * (.058 + ss[2] * li * ph * .30 + glow[2] * f); T *= 1. - a
                    if T < .01: break
                O[j, i, 4], O[j, i, 5], O[j, i, 6], O[j, i, 7] = c0, c1, c2, 1. - T
    return O


def air(D):
    """the clear air behind the clouds: dark and greenish above, burning at the horizon, brightest at the sun"""
    z = np.clip(D[..., 2], 0, 1); mu = np.clip(D @ SUN, -1, 1); az = np.clip(D[..., :2] @ (SUN[:2] / np.linalg.norm(SUN[:2])) / np.maximum(1e-3, np.linalg.norm(D[..., :2], axis=-1)), -1, 1)
    up = np.exp(-z / .20)[..., None]; near = (.5 + .5 * az)[..., None] ** 3
    c = np.array([.055, .095, .115]) * (1 - up) + up * (np.array([.17, .150, .125]) * (1 - near) + np.array([1.05, .50, .19]) * near)
    a = np.arccos(mu)[..., None]
    return c + np.array([1., .62, .30]) * (np.exp(-a / .16) * .9 + np.exp(-a / .040) * 2.6) + np.array([1., .86, .62]) * 38 * np.clip((.0125 - a) / .003, 0, 1)


def sky():
    t = time.time(); B, F, L = volumes(); rng = np.random.default_rng(3); jit = rng.random((64, 64)); q = 1 if DRAFT else 1
    D = rays(); O = march(B, F, L, PLUMES, D, np.full(D.shape[:2], 1e9), SUN, jit, 64 if DRAFT else 128, 70 if DRAFT else 150)
    np.savez(os.path.join(RAW, 'sky.npz'), O=O.astype(np.float16))
    # all around, for the light on the models
    n = 128; la = ((np.arange(n) + .5) / n - .5) * math.pi; lo = ((np.arange(2 * n) + .5) / (2 * n) - .5) * 2 * math.pi      # rows from below, as Blender counts them
    E = np.stack([-np.cos(la)[:, None] * np.cos(lo)[None], np.cos(la)[:, None] * np.sin(lo)[None], np.broadcast_to(np.sin(la)[:, None], (n, 2 * n))], -1)
    M = march(B, F, L, PLUMES, E, np.full(E.shape[:2], 1e9), SUN, jit, 64, 0); a = M[..., 3:4]; bg = air(E); bg = np.minimum(bg, 6.) * (1 - a) + M[..., :3]
    lowr = np.array([.055, .044, .032]); bg = np.where(E[..., 2:3] < 0, lowr, bg); np.save(os.path.join(RAW, 'env.npy'), bg.astype(np.float32)); print('sky', round(time.time() - t, 1), 's', flush=True)


# ---------------------------------------------------------------------------------------------------------------------
# the ground: churned earth with ruts, craters and puddles
HERO = (27., 121., 233.)                                # the heavy tank: x, y, heading
WATER = -1.0


@njit(fastmath=True, cache=False)
def seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay; l = math.hypot(vx, vy); t = ((px - ax) * vx + (py - ay) * vy) / (l * l); u = min(1., max(0., t)); return math.hypot(px - ax - u * vx, py - ay - u * vy), t * l, l


@njit(parallel=True, fastmath=True, cache=False)
def relief(V, L, X, Y, R, C, F):
    """V, L: noise volumes. R: ruts (ax, ay, bx, by, half width, depth), C: craters (x, y, radius, depth), F: places levelled for a vehicle (x, y, radius)"""
    o = np.empty(X.shape, np.float32)
    for j in prange(X.shape[0]):
        for i in range(X.shape[1]):
            x, y = X[j, i], Y[j, i]; far = min(1., max(0., (y - 260.) / 500.))
            big = (tri(L, x / 610. + .2, y / 610. + .1, .1) - .5) * (7. + 46. * far); mid = (tri(L, x / 150., y / 150., .37) - .5) * 5.2
            k = 1.
            for q in range(F.shape[0]):
                d = math.hypot(x - F[q, 0], y - F[q, 1]) / F[q, 2]
                if d < 1.6: k = min(k, max(0., (d - .75) / .85))
            h = (big + mid) * (.12 + .88 * k)
            lump = abs(tri(L, x / 47., y / 47., .71) - .5) * 2.; cl = tri(V, x / 21., y / 21., .23); h += (lump * 1.5 - .5) * (.35 + .65 * k) + (cl - .5) * 1.0 + (tri(V, x / 7.3, y / 7.3, .53) - .5) * .50 + (tri(L, x / 9.1, y / 9.1, .11) - .5) * .55
            for q in range(C.shape[0]):
                d = math.hypot(x - C[q, 0], y - C[q, 1]) / C[q, 2] + (tri(L, x / 60., y / 60., .9) - .5) * .5
                if d < 2.2: h += -C[q, 3] * max(0., 1. - d * d) + C[q, 3] * .42 * math.exp(-((d - 1.12) / .24) ** 2)
            for q in range(R.shape[0]):
                d, a, l = seg(x, y, R[q, 0], R[q, 1], R[q, 2], R[q, 3])
                if d > R[q, 4] * 2.2: continue
                w = R[q, 4]; e = (tri(L, x / 35., y / 35., .2) - .5) * 1.1; u = (d + e) / w; bed = 1. - min(1., max(0., (u - .72) / .34)); bed *= min(1., max(0., a / 6. + 1.)) * min(1., max(0., (l - a) / 6. + 1.))
                tr = abs(((a / 2.6) % 1.) - .5) * 2.; h += bed * (-R[q, 5] * .8 - (cl - .5) * .7 + (tr - .5) * .55) + R[q, 5] * .42 * math.exp(-((u - 1.22) / .20) ** 2) * (.5 + tri(V, x / 9., y / 9., .4))
            o[j, i] = h
    return o


def ruts():
    def along(x, y, a, L, half, w, d, lead=16.):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return [[x - s * o + c * lead, y + c * o + s * lead, x - s * o - c * L, y + c * o - s * L, w, d] for o in (-half, half)]
    r = along(*HERO, 330, 15.2, 5.4, 1.9) + along(-62., 196., 214., 260, 9.5, 3.4, 1.4) + along(-150., 60., 200., 330, 9.5, 3.4, 1.5, 60.) + along(70., 40., 158., 40, 9.5, 3.4, 1.2, 150.)
    return np.array(r)


CRATERS = np.array([[-34., 74., 13., 3.0], [66., 62., 11., 2.8], [-86., 128., 22., 4.4], [8., 214., 26., 5.], [150., 190., 30., 6.], [-12., 40., 6.5, 1.7]])


def render():
    """the scene in Cycles, saved as EXR with the distance of every pixel"""
    import bpy, addon_utils, random
    from mathutils import Matrix, Vector
    import cfart, cfbake
    t0 = time.time(); cfart.reset(); addon_utils.enable('io_scene_gltf2'); sc = cfbake.scene_setup(); rnd = random.Random(11); link = bpy.context.collection.objects.link
    V, F, L = volumes(); R = ruts(); lev = np.array([[HERO[0], HERO[1], 34.], [-62., 196., 26.], [122., 232., 30.], [-6., 300., 26.]])
    ht = lambda x, y: float(relief(V, L, np.array([[x]]), np.array([[y]]), R, CRATERS, lev)[0, 0])

    # --- materials ---
    def newmat(name):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = cfbake.NT(m.node_tree)
        for n in list(t.n): t.n.remove(n)
        p = t.new('ShaderNodeBsdfPrincipled'); t.l.new(p.outputs[0], t.new('ShaderNodeOutputMaterial').inputs[0]); return m, t, p

    def objspace(m):
        """patterns stay fixed to the model wherever it stands and however it is turned"""
        t = m.node_tree
        for n in [n for n in t.nodes if n.bl_idname == 'ShaderNodeNewGeometry']:
            tc = t.nodes.new('ShaderNodeTexCoord'); vt = t.nodes.new('ShaderNodeVectorTransform'); vt.vector_type = 'NORMAL'; vt.convert_from, vt.convert_to = 'WORLD', 'OBJECT'
            a = [l.to_socket for l in n.outputs['Position'].links]; b = [l.to_socket for l in n.outputs['True Normal'].links]; t.links.new(n.outputs['True Normal'], vt.inputs[0])
            for q in a: t.links.new(tc.outputs['Object'], q)
            for q in b: t.links.new(vt.outputs[0], q)

    def fine(m):
        """the kit's preview shader is meant for a quick look: turn it into a proper one"""
        for n in m.node_tree.nodes:
            if n.bl_idname in ('ShaderNodeBevel', 'ShaderNodeAmbientOcclusion'): n.samples = 3 if DRAFT else 4

    done = set()

    def model(fn):
        """the detailed version of a model: part -> (mesh object, pivot)"""
        A = fn(); O = {}
        for part in A.parts:
            v, f, mi, rn, smo, mats = cfbake.world_mesh(A, part, False)
            if not len(f): continue
            ms = [cfbake.smart(m, A.fac, A.zdust) for m in mats]
            for m in ms:
                if m.name not in done: done.add(m.name); objspace(m); fine(m)
            o = cfbake.mesh_obj(A.name + '_' + part, v, f, ms, mi, rn, None, A.smooth, smo); bpy.context.collection.objects.unlink(o); O[part] = (o, A.parts[part].copy())
        return O

    CHAIN = {'shinL': 'legL', 'shinR': 'legR'}

    def put(O, x, y, a, z=None, sc_=1., pose={}, tilt=(0, 0)):
        M = Matrix.Translation((x, y, ht(x, y) if z is None else z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Rotation(math.radians(tilt[0]), 4, 'X') @ Matrix.Rotation(math.radians(tilt[1]), 4, 'Y') @ Matrix.Scale(sc_, 4)
        turn = lambda k: Matrix.Translation(O[k][1]) @ Matrix.Rotation(math.radians(pose[k][1]), 4, pose[k][0]) @ Matrix.Translation(-O[k][1]) if k in pose else Matrix()
        for k, (o, _) in O.items():
            c = o.copy(); link(c); c.matrix_world = M @ (turn(CHAIN[k]) if k in CHAIN else Matrix()) @ turn(k)

    glb = {}

    def baked(name, x, y, a, z=None, s=1., team=(.30, .30, .28)):
        """a finished game model with its textures, for the distance"""
        if name not in glb:
            old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(ROOT, 'models', name + '.glb')); new = [o for o in bpy.data.objects if o not in old]
            m, t, p = newmat('G_' + name); im = lambda f, raw=0: t.new('ShaderNodeTexImage', image=pic(f, raw)); C = im(name + '_c.webp'); N = im(name + '_n.jpg', 1); E = im(name + '_e.webp'); a_ = C.outputs[1]
            tm = t.math('SUBTRACT', t.mul(a_, 2.), 1., clamp=True); t.put(p.inputs['Base Color'], t.mix(tm, C.outputs[0], t.mix(1., C.outputs[0], tuple(q ** 2.2 * 1.6 for q in team), 'MULTIPLY')))
            r, g, b = t.new('ShaderNodeSeparateColor', {0: N.outputs[0]}).outputs[:3]; t.put(p.inputs['Metallic'], t.math('SUBTRACT', 1., t.mul(a_, 2.), clamp=True)); t.put(p.inputs['Roughness'], b)
            nm = t.new('ShaderNodeNormalMap'); t.l.new(t.new('ShaderNodeCombineColor', {0: r, 1: g, 2: 1.}).outputs[0], nm.inputs['Color']); t.l.new(nm.outputs[0], p.inputs['Normal'])
            t.put(p.inputs['Emission Color'], E.outputs[0]); t.put(p.inputs['Emission Strength'], .45)
            keep = [o for o in new if o.type == 'MESH' and not o.name.startswith('lo_')]
            for o in keep: o.data.materials.clear(); o.data.materials.append(m)
            for o in new: bpy.context.collection.objects.unlink(o)
            glb[name] = [(o, o.matrix_world.copy()) for o in keep]
        M = Matrix.Translation((x, y, ht(x, y) - 1. if z is None else z)) @ Matrix.Rotation(math.radians(a), 4, 'Z') @ Matrix.Scale(s, 4)
        for o, m0 in glb[name]: c = o.copy(); link(c); c.matrix_world = M @ m0

    def pic(f, raw):
        i = bpy.data.images.load(os.path.join(ROOT, 'models', f)); i.colorspace_settings.name = 'Non-Color' if raw else 'sRGB'; i.alpha_mode = 'CHANNEL_PACKED'; return i

    # --- ground: a sheet that is fine near the camera and coarse far away ---
    nx, ny = (700, 520) if DRAFT else (1500, 1150); y = 15. * (1500. / 15.) ** (np.arange(ny) / (ny - 1.)); u = np.linspace(-.90, .60, nx); X = u[None] * (y[:, None] + 14); Y = np.broadcast_to(y[:, None], X.shape)
    Z = relief(V, L, X, Y.copy(), R, CRATERS, lev); q = np.arange(nx * ny).reshape(ny, nx); fc = np.stack([q[:-1, :-1], q[:-1, 1:], q[1:, 1:], q[1:, :-1]], -1).reshape(-1, 4)
    me = bpy.data.meshes.new('ground'); me.vertices.add(nx * ny); me.vertices.foreach_set('co', np.stack([X, Y, Z], -1).astype(np.float32).ravel()); me.loops.add(fc.size); me.loops.foreach_set('vertex_index', fc.ravel().astype(np.int32)); me.polygons.add(len(fc)); me.polygons.foreach_set('loop_start', np.arange(0, fc.size, 4, dtype=np.int32)); me.update(calc_edges=True); me.shade_smooth()
    g = bpy.data.objects.new('ground', me); link(g); m, t, p = newmat('soil'); P = t.new('ShaderNodeNewGeometry').outputs['Position']; z = t.sep(P)[2]
    n1, n2, n3 = t.noise(P, .035, 4), t.noise(P, .33, 6, .65), t.noise(P, 2.4, 6, .7); wet = t.math('MULTIPLY', t.inv(t.ramp(z, WATER + .1, WATER + 1.7)), 1., clamp=True)
    c = t.mix(t.ramp(n1, .35, .65), (.105, .073, .046), (.060, .047, .033)); c = t.mix(t.ramp(n2, .42, .70), c, (.165, .118, .074)); c = t.mix(t.mul(t.ramp(n3, .5, .75), .45), c, (.20, .155, .105)); c = t.mix(t.mul(wet, .75), c, (.022, .017, .012))
    t.put(p.inputs['Base Color'], c); t.put(p.inputs['Roughness'], t.mixf(wet, t.mixf(n2, .82, .98), .30)); t.put(p.inputs['Normal'], t.new('ShaderNodeBump', {'Strength': .9, 'Distance': .32, 'Height': t.add(t.mul(n3, .6), t.mul(n2, .5))}).outputs[0]); me.materials.append(m)
    w_ = cfbake.mesh_obj('water', [(-900, 10, WATER), (900, 10, WATER), (900, 900, WATER), (-900, 900, WATER)], [(0, 1, 2, 3)]); m, t, p = newmat('water'); P = t.new('ShaderNodeNewGeometry').outputs['Position']
    t.put(p.inputs['Base Color'], (.012, .011, .009)); p.inputs['Roughness'].default_value = .06; p.inputs['IOR'].default_value = 1.33; t.put(p.inputs['Normal'], t.new('ShaderNodeBump', {'Strength': .25, 'Distance': .10, 'Height': t.noise(P, .55, 3)}).outputs[0]); w_.data.materials.append(m)

    # --- stones and dry grass ---
    import bmesh
    from mathutils import noise as mnoise
    m, t, p = newmat('stone'); P = t.new('ShaderNodeTexCoord').outputs['Object']; k = t.new('ShaderNodeObjectInfo').outputs['Random']; t.put(p.inputs['Base Color'], t.mix(k, (.050, .042, .034), (.125, .105, .082))); p.inputs['Roughness'].default_value = .9; rocks = []
    for i in range(7):
        b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=5, radius=1.); r2 = np.random.default_rng(i); pl = r2.normal(size=(9, 3)); pl /= np.linalg.norm(pl, axis=1)[:, None]; di = r2.uniform(.55, .95, 9)
        for v in b.verts:
            c = np.array(v.co)
            for a, d in zip(pl, di): c -= a * max(0., c @ a - d)            # flat broken sides
            q = Vector(c); v.co = Vector(c * (1, .8, .62)) * (1. + .16 * mnoise.fractal(q * 2.1 + Vector((i * 7., 0, 0)), .7, 2., 4) + .05 * mnoise.fractal(q * 7., .8, 2., 3))
        me = bpy.data.meshes.new('stone'); b.to_mesh(me); b.free(); me.materials.append(m); rocks.append(me)
    m, t, p = newmat('straw'); k = t.new('ShaderNodeObjectInfo').outputs['Random']; t.put(p.inputs['Base Color'], t.mix(k, (.20, .15, .065), (.075, .085, .030))); p.inputs['Roughness'].default_value = .7; tr = t.new('ShaderNodeBsdfTranslucent', {0: (.36, .27, .10)}); mx = t.new('ShaderNodeMixShader', {0: .45}); o_ = [n for n in t.n if n.bl_idname == 'ShaderNodeOutputMaterial'][0]; t.l.new(p.outputs[0], mx.inputs[1]); t.l.new(tr.outputs[0], mx.inputs[2]); t.l.new(mx.outputs[0], o_.inputs[0]); tufts = []
    for i in range(5):
        r2 = random.Random(i); v, f = [], []
        for _ in range(46):
            a, r, l = r2.uniform(0, 6.28), abs(r2.gauss(0, .55)), r2.uniform(1.2, 3.6); b, le, w = a + r2.uniform(-.9, .9), r2.uniform(.15, .75), r2.uniform(.035, .075); x, y_ = r * math.cos(a), r * math.sin(a); sx, sy = -math.sin(b) * w, math.cos(b) * w; n = len(v)
            for s_ in range(5): u = s_ / 4.; q = le * u * u * l; zz = l * u * (1 - .28 * le * u); v += [(x + math.cos(b) * q - sx * (1 - u), y_ + math.sin(b) * q - sy * (1 - u), zz), (x + math.cos(b) * q + sx * (1 - u), y_ + math.sin(b) * q + sy * (1 - u), zz)]
            f += [(n + 2 * s_, n + 2 * s_ + 1, n + 2 * s_ + 3, n + 2 * s_ + 2) for s_ in range(4)]
        me = bpy.data.meshes.new('tuft'); me.from_pydata(v, [], f); me.materials.append(m); me.shade_smooth(); tufts.append(me)
    N = 1500 if DRAFT else 4200; pts = []
    for i in range(N * 2): d = 17. * (700. / 17.) ** (rnd.random() ** 1.25); pts.append((rnd.uniform(-.86, .56) * (d + 10), d))
    zs = relief(V, L, np.array([[a for a, b in pts]]), np.array([[b for a, b in pts]]), R, CRATERS, lev)[0]; dens = [tri(L, a / 190. + .3, b / 190., .77) for a, b in pts]
    for i, ((x, d), z) in enumerate(zip(pts, zs)):
        if z < WATER + .25: continue
        if i < N: s_ = .16 * rnd.random() ** -.55 * (1. + d / 160.); s_ = min(s_, 2.6 if d > 40 else 1.1); o = bpy.data.objects.new('r', rocks[i % 7]); o.scale = (s_,) * 3; o.location = (x, d, z + s_ * .12); o.rotation_euler = (rnd.uniform(-.4, .4), rnd.uniform(-.4, .4), rnd.uniform(0, 6.28)); link(o)
        elif dens[i] > .53 and math.hypot(x - HERO[0], d - HERO[1]) > 30: s_ = rnd.uniform(.6, 1.25); o = bpy.data.objects.new('t', tufts[i % 5]); o.scale = (s_, s_, s_ * rnd.uniform(.8, 1.2)); o.location = (x, d, z - .1); o.rotation_euler = (rnd.uniform(-.15, .15), rnd.uniform(-.15, .15), rnd.uniform(0, 6.28)); link(o)

    # --- crystals: upright six-sided columns with cut tips, cloudy inside, light gathering in the edges and points ---
    m, t, p = newmat('crys'); geo = t.new('ShaderNodeNewGeometry'); P = geo.outputs['Position']; hh = t.new('ShaderNodeAttribute', attribute_name='hh').outputs['Fac']; be = t.new('ShaderNodeBevel', {'Radius': .22}, samples=4).outputs[0]; ed = t.ramp(t.inv(t.vec('DOT_PRODUCT', be, geo.outputs['Normal'])), .01, .12)
    v1, v2 = t.noise(P, .22, 5, .6, 1.2), t.noise(t.vec('MULTIPLY', P, (1., 1., .22)), .9, 5, .7, .6); lw = t.new('ShaderNodeLayerWeight', {'Blend': .35}).outputs['Facing']
    b_ = t.mul(t.add(t.mul(t.math('POWER', t.ramp(hh, .10, 1.05), 1.8), .62), t.mul(t.ramp(v1, .50, .72), .60)), t.ramp(v2, .34, .72, .10, 1.5)); em = t.add(t.add(t.mul(b_, .62), t.mul(t.mul(ed, t.ramp(hh, .0, .8, .25, 1.)), .95)), t.mul(t.math('POWER', lw, 3.), .30))
    t.put(p.inputs['Base Color'], t.mix(t.ramp(v2, .35, .7), (.003, .030, .014), (.012, .17, .05))); p.inputs['Roughness'].default_value = .09; p.inputs['Coat Weight'].default_value = .8; p.inputs['Coat Roughness'].default_value = .04
    t.put(p.inputs['Emission Color'], t.mix(t.math('MULTIPLY', em, .42, clamp=True), (.012, .52, .075), (.40, 1., .34))); t.put(p.inputs['Emission Strength'], t.mul(em, .80)); t.put(p.inputs['Normal'], t.new('ShaderNodeBump', {'Strength': .35, 'Distance': .25, 'Height': v2}).outputs[0])

    def cluster(cx, cy, n, size, spread, seed, power):
        r2 = random.Random(seed); v, f, hv = [], [], []
        for i in range(n):
            k = 0. if i == 0 else r2.random() ** .75; a = r2.uniform(0, 6.28); x, y_ = cx + math.cos(a) * k * spread, cy + math.sin(a) * k * spread * .8; hgt = size * (1. - .62 * k) * r2.uniform(.55, 1.05); rad = hgt * r2.uniform(.060, .105) + .22; le = .07 + .46 * k * r2.uniform(.5, 1.2)
            ax = Vector((math.cos(a) * le + r2.uniform(-.1, .1), math.sin(a) * le + r2.uniform(-.1, .1), 1.)).normalized(); e1 = ax.cross(Vector((0, 1, 0))).normalized(); e2 = ax.cross(e1); b = len(v); z0 = ht(x, y_) - 1.5; ph = r2.uniform(0, 6.28); sl = [r2.uniform(-.10, .10) for _ in range(6)]; ir = [r2.uniform(.82, 1.12) for _ in range(6)]
            tip = Vector((x, y_, z0)) + ax * hgt + e1 * rad * r2.uniform(-.35, .35) + e2 * rad * r2.uniform(-.35, .35)
            for ring, (q, w) in enumerate(((0, 1.05), (.42, 1.), (.76, .93))):
                for s_ in range(6): an = ph + s_ * math.pi / 3; v.append(Vector((x, y_, z0)) + ax * hgt * (q + (sl[s_] if ring == 2 else 0)) + (e1 * math.cos(an) + e2 * math.sin(an)) * rad * w * ir[s_]); hv.append(q)
            v.append(tip); hv.append(1.)
            for ring in (0, 1): f += [(b + ring * 6 + s_, b + ring * 6 + (s_ + 1) % 6, b + ring * 6 + 6 + (s_ + 1) % 6, b + ring * 6 + 6 + s_) for s_ in range(6)]
            f += [(b + 12 + s_, b + 12 + (s_ + 1) % 6, b + 18) for s_ in range(6)]
        me = bpy.data.meshes.new('crystal'); me.from_pydata([tuple(q) for q in v], [], f); me.attributes.new('hh', 'FLOAT', 'POINT').data.foreach_set('value', np.array(hv, np.float32)); me.materials.append(m); me.update(); link(bpy.data.objects.new('crystal', me))
        l = bpy.data.lights.new('cl', 'POINT'); l.energy = power; l.shadow_soft_size = size * .35; l.color = (.10, 1., .24); o = bpy.data.objects.new('cl', l); link(o); o.location = (cx, cy - spread * .2, ht(cx, cy) + size * .55); o.visible_camera = False

    cluster(-38., 69., 60, 23., 15., 5, 20000); cluster(-61., 96., 40, 20., 13., 7, 12000); cluster(-21., 60., 16, 7.5, 5., 9, 2600); cluster(39., 52., 20, 8.5, 6., 12, 6000)
    cluster(-120., 215., 60, 34., 26., 14, 90000); cluster(-86., 262., 40, 26., 18., 15, 52000); cluster(-168., 300., 60, 38., 28., 16, 90000); cluster(96., 250., 40, 24., 17., 17, 42000)

    # --- the army ---
    import vehicles_v, infantry, air
    blue = (.085, .170, .300); ht_v, tk_v, ri, ro, gu = model(vehicles_v.htank_v), model(vehicles_v.tank_v), model(infantry.rifle_v), model(infantry.rocket_v), model(air.gunship_v)
    put(ht_v, *HERO, pose={'turret': ('Z', -13)}); put(tk_v, -62., 196., 214., pose={'turret': ('Z', 18)}); put(ht_v, 122., 232., 224., pose={'turret': ('Z', 6)}); put(tk_v, -6., 300., 236., pose={'turret': ('Z', -20)})
    walk = lambda p_, g_=0: {'legL': ('Y', -26 * p_), 'shinL': ('Y', 30 * max(0, -p_) + 6), 'legR': ('Y', 26 * p_), 'shinR': ('Y', 30 * max(0, p_) + 6), 'gun': ('Z', g_)}
    for k, x, y, a, ps, g_ in ((ri, -11., 104., 238., 1., 8), (ri, -21., 121., 226., -.8, -10), (ro, -6., 137., 232., .7, 0), (ri, -31., 143., 240., .9, 14), (ri, -17., 160., 230., -1., 0), (ri, -42., 166., 222., .8, 6), (ri, 66., 158., 236., -.7, 0), (ri, 78., 172., 228., 1., 10)): put(k, x, y, a, pose=walk(ps, g_))
    put(gu, -4., 330., 226., z=92., tilt=(-9, 7)); put(gu, 74., 520., 222., z=150., tilt=(-7, 6))
    for x, y, a in ((-60., 420., 232.), (40., 455., 228.), (-128., 470., 224.), (110., 520., 230.)): baked('tank_v', x, y, a, team=blue)
    # the town in the distance, what is left of it
    for n, x, y, a, s in (('c_tower', 214., 640., 12., 1.35), ('c_ruin', 120., 690., 190., 1.4), ('c_flats', 330., 700., 185., 1.4), ('c_tower', -262., 760., 200., 1.5), ('c_office', -150., 820., 8., 1.4), ('c_ruin', -365., 800., 20., 1.5), ('n_flats', 30., 760., 5., 1.4), ('c_flats', -70., 1000., 182., 1.6), ('c_tower', 60., 1080., 95., 1.7), ('c_office', 470., 930., 185., 1.6), ('c_tower', -520., 1050., 10., 1.7), ('p_remains', 172., 470., 40., 1.3), ('p_remains', -190., 520., 220., 1.3), ('n_corner', 252., 520., 190., 1.3), ('p_water_tower', -248., 560., 0., 1.4), ('p_traps', 74., 176., 20., 1.), ('p_traps', -100., 158., 60., 1.),
                          ('c_flats', -455., 690., 6., 1.4), ('c_ruin', -590., 780., 30., 1.5), ('c_tower', -690., 930., 5., 1.6), ('c_office', -860., 1080., 190., 1.7), ('c_works', -500., 560., 12., 1.3), ('n_corner', -385., 545., 200., 1.3), ('n_shops', -300., 505., 186., 1.3), ('p_remains', -330., 430., 90., 1.3),
                          ('p_wreck_tank', -146., 238., 40., 1.), ('p_wreck_truck', -205., 340., 120., 1.), ('p_wreck_cars', 26., 392., 30., 1.), ('p_pole', -128., 300., 20., 1.3), ('p_pole', -190., 410., 20., 1.3), ('p_pole', 158., 330., 20., 1.3)): baked(n, x, y, a, s=s)
    for k, (m, t, *_) in cfbake.PASS.items(): t.n['TEAMC'].outputs[0].default_value = (*blue, 1)
    cfbake.use_pass('V')

    # --- light ---
    E = np.load(os.path.join(RAW, 'env.npy')); im = bpy.data.images.new('env', E.shape[1], E.shape[0], float_buffer=True, alpha=False); im.colorspace_settings.name = 'Linear Rec.709'; im.pixels.foreach_set(np.concatenate([E, np.ones_like(E[..., :1])], -1).astype(np.float32).ravel())
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    sc.world.use_nodes = True; wt = sc.world.node_tree; bg = [n for n in wt.nodes if n.bl_idname == 'ShaderNodeBackground'][0]; ev = wt.nodes.new('ShaderNodeTexEnvironment'); ev.image = im; wt.links.new(ev.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = 1.25
    def lamp(kind, pos, to, e, col, size):
        l = bpy.data.lights.new('l', kind); l.energy = e; l.color = col; o = bpy.data.objects.new('l', l); link(o); d = Vector(pos) - Vector(to); o.location = pos; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False
        if kind == 'SUN': l.angle = size
        else: l.size = size
    lamp('SUN', tuple(SUN * 1000), (0, 0, 0), 14., (1., .56, .27), .022)
    lamp('AREA', (-120., 10., 95.), (20., 120., 12.), 170000, (.55, .74, 1.), 80.); lamp('AREA', (150., 40., 60.), (40., 120., 14.), 26000, (1., .66, .40), 60.)

    # --- camera and output ---
    cam = bpy.data.cameras.new('c'); cam.lens = LENS; cam.sensor_width = SENS; cam.shift_x = -SHIFT; cam.clip_start = 2.; cam.clip_end = 9000.; co = bpy.data.objects.new('c', cam); link(co); sc.camera = co; co.location = CAM; co.rotation_euler = (math.pi / 2 + PITCH, 0, 0)
    cam.dof.use_dof = True; cam.dof.focus_distance = 108.; cam.dof.aperture_fstop = LENS / 1000. / (2 * .20)      # a lens .4 units wide
    c = sc.cycles; c.samples = int(opt('--spp', 12 if DRAFT else 96)); c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.sample_clamp_indirect = 4.; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    sc.render.film_transparent = True; vl = bpy.context.view_layer; vl.use_pass_mist = True; sc.world.mist_settings.start = 0; sc.world.mist_settings.depth = 3000; sc.world.mist_settings.falloff = 'LINEAR'
    r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; st = r.image_settings
    if hasattr(st, 'media_type'): st.media_type = 'MULTI_LAYER_IMAGE'
    st.file_format = 'OPEN_EXR_MULTILAYER'; st.color_depth = '32'; st.exr_codec = 'NONE'; r.filepath = os.path.join(RAW, 'scene.exr')
    print('built', round(time.time() - t0, 1), 's', flush=True); t1 = time.time(); bpy.ops.render.render(write_still=True); print('rendered', round(time.time() - t1, 1), 's', flush=True)


def exr(p):
    """the pictures of a plain, uncompressed EXR in several parts: {channel: array}"""
    d = open(p, 'rb').read(); i = 8; parts = []; out = {}
    while d[i]:
        ch, n = [], 0
        while d[i]:
            e = d.index(b'\0', i); t = d.index(b'\0', e + 1); k = d[i:e].decode(); z = int.from_bytes(d[t + 1:t + 5], 'little'); v = d[t + 5:t + 5 + z]; i = t + 5 + z
            if k == 'channels':
                j = 0
                while v[j]: e = v.index(b'\0', j); ch.append((v[j:e].decode(), {1: '<f2', 2: '<f4'}[v[e + 1]])); j = e + 17
            elif k == 'chunkCount': n = int.from_bytes(v, 'little')
            elif k == 'compression' and v[0]: raise ValueError('compressed EXR')
        parts.append((ch, n)); i += 1
    i += 1
    for ch, n in parts:
        for c, _ in ch: out[c] = np.empty((n, W), np.float32)
        for o in np.frombuffer(d, '<u8', n, i):
            y = int.from_bytes(d[int(o) + 4:int(o) + 8], 'little'); q = int(o) + 12
            for c, t in ch: out[c][y] = np.frombuffer(d, t, W, q); q += W * int(t[2])
        i += 8 * n
    return out


# ---------------------------------------------------------------------------------------------------------------------
# fireballs between the houses, from the gas simulation of fx.py seen level: x, y, height, half width, moment, mirrored
BLASTS = ((-207., 660., 116., 84., 1, -1), (-180., 610., 60., 88., 0, 1), (176., 640., 30., 46., 0, -1))


def fireball():
    """two moments of an explosion, larger than the films of the game and with the sun behind it"""
    import fx
    t0 = time.time(); keep = {8: None, 15: None}; n = [0]; shoot = fx.shoot; fx.SUN = np.array([.16, .78, .60]) / np.linalg.norm([.16, .78, .60])

    class Done(Exception): pass

    def one(g, emis, size, half, h0, ks, kl, pitch=0):
        i = n[0]; n[0] += 1
        if i in keep: keep[i] = shoot(g, emis, 320 if DRAFT else 640, half, h0, ks, kl, math.radians(4.))
        if i >= max(keep): raise Done
        return np.zeros((2, 2, 4), np.float32)
    fx.shoot = one
    try: fx.blast(96 if DRAFT else 208, 64, seed=31, jets=20, reach=1.1, grow=2.05, churn=15., rise=1.7, half=1.24, ce=.66)
    except Done: pass
    np.savez(os.path.join(RAW, 'blast.npz'), *keep.values()); print('fireball', round(time.time() - t0, 1), 's', flush=True)


def mix():
    from PIL import Image
    from scipy.ndimage import gaussian_filter, map_coordinates, median_filter, zoom
    t0 = time.time(); A = exr(os.path.join(RAW, 'scene.exr')); c = np.stack([A['ViewLayer.Combined.' + k] for k in 'RGB'], -1); a = np.clip(A['ViewLayer.Combined.A'], 0, 1)[..., None]
    dist = np.clip((A['ViewLayer.Mist.Z'][..., None] - (1 - a)) / np.maximum(a, .02), 0, 1) * 3000.; D = rays(); O = np.load(os.path.join(RAW, 'sky.npz'))['O'].astype(np.float32); O = np.stack([gaussian_filter(median_filter(O[..., k], 3), W / 1100) for k in range(8)], -1); V, F, L = volumes(); rng = np.random.default_rng(5); jit = rng.random((64, 64))
    blur = lambda q, s: np.stack([gaussian_filter(q[..., k], s) for k in range(q.shape[-1])], -1)

    def wide(q, s):
        """a wide blur, done on a small copy"""
        f = max(1, int(s / 4)); h, w = q.shape[0] // f * f, q.shape[1] // f * f; m = q[:h, :w].reshape(h // f, f, w // f, f, -1).mean((1, 3)); m = blur(m, s / f); m = np.stack([zoom(m[..., k], (q.shape[0] / m.shape[0], q.shape[1] / m.shape[1]), order=1) for k in range(m.shape[-1])], -1); return m[:q.shape[0], :q.shape[1]]

    # haze: thick near the ground, thinner above, golden toward the sun
    mu = np.clip(D @ SUN, -1, 1)[..., None]; hz = np.array([.118, .124, .116]) + np.array([1., .60, .28]) * (.23 * np.clip(mu, 0, 1) ** 7 + .52 * np.clip(mu, 0, 1) ** 40 + .8 * np.exp(-np.arccos(mu) / .055))
    rho, Hs = 1 / 1050., 190.; dz = D[..., 2:3]; k = np.where(np.abs(dz) < 1e-4, 1e-4, dz)
    thick = lambda t: rho * Hs / k * (1 - np.exp(-np.clip(k * t / Hs, -4, 60)))
    # drifting patches of mist between the vehicles
    pt = np.minimum(dist, 900.) * .5; patch = np.empty(dist.shape[:2], np.float32); px, py = D[..., 0] * pt[..., 0], D[..., 1] * pt[..., 0]
    patch = sample(L, px / 260. + .1, py / 260. + .6, np.full_like(px, .4)); patch = np.clip(.45 + (patch[..., None] - .35) * 2.0, .3, 1.7)
    bg = air(D); bg = bg * (1 - O[..., 3:4]) + O[..., :3]; Ts = np.exp(-np.where(dz > 0, rho * Hs / np.maximum(dz, 1e-3), 99.) * .16); bg = bg * Ts + hz * 1.15 * (1 - Ts); Tp = np.exp(-thick(1700.) * .55); bg = bg * (1 - O[..., 7:8]) + (O[..., 4:7] * Tp + hz * (1 - Tp) * O[..., 7:8])
    fi = np.zeros((H, W, 4), np.float32); film = list(np.load(os.path.join(RAW, 'blast.npz')).values()); cp, sp = math.cos(PITCH), math.sin(PITCH); foc = LENS / SENS * W
    for x, y, z, r, k_, mir in BLASTS:
        q = film[k_]; z = z - CAM[2]; yy, zz = y * cp + z * sp, -y * sp + z * cp; cx, cy, R = W * (.5 + SHIFT) + x / yy * foc, H / 2 - zz / yy * foc, r / yy * foc; n = q.shape[0]
        gy, gx = np.mgrid[:H, :W].astype(np.float32); u = ((gx - cx) / R * mir * .5 + .5) * n - .5; v = ((gy - cy) / R * .5 + .5) * n - .5; m = [map_coordinates(q[..., i], [v, u], order=1, mode='constant') for i in range(4)]; e = np.clip((1 - np.maximum(np.abs(gx - cx), np.abs(gy - cy)) / R) / .08, 0, 1)
        e = e * np.clip((.77 - (v + .5) / n + .03 * np.sin(u * 23 / n) + .02 * np.sin(u * 61 / n + 1)) / .13, 0, 1); al = np.clip(m[3], 0, 1) * e; f_ = (1 - np.exp(-m[0]))[..., None] * e[..., None]; so = np.minimum(m[1], 1.)[..., None]; sk = np.minimum(m[2], 1.)[..., None]
        col = np.array([1., .62, .34]) * so * .62 * e[..., None] + np.array([.085, .092, .095]) * sk * e[..., None] + np.concatenate([f_ * 3.3, f_ ** 1.8 * 2.3, f_ ** 3.6 * 1.7], -1)
        fi[..., :3] = fi[..., :3] * (1 - al[..., None]) + col; fi[..., 3] = fi[..., 3] * (1 - al) + al
    Tb = np.exp(-thick(620.) * .8); bl = fi[..., :3] * Tb + hz * (1 - Tb) * fi[..., 3:4]
    T = np.exp(-thick(dist) * patch); sc = c * T + hz * a * (1 - T); im = sc + bg * (1 - a); near = gaussian_filter(((dist < 600) & (a > .5)).astype(np.float32)[..., 0], .7)[..., None]
    im = im * (1 - fi[..., 3:4] * (1 - near)) + bl * (1 - near)
    # shafts of light: the bright sky smeared away from the sun
    over = lambda q, lim: q * np.clip((q * [.27, .67, .06]).sum(-1, keepdims=True) - lim, 0, 6) / np.maximum((q * [.27, .67, .06]).sum(-1, keepdims=True), 1e-3)
    s = SUN / SUN[1]; yy, zz = s[1] * cp + s[2] * sp, -s[1] * sp + s[2] * cp; sx = (.5 + SHIFT + s[0] / yy * LENS / SENS) * W; sy = (.5 - zz / yy * LENS / SENS * W / H) * H
    src = over(bg, .75) * (1 - a) * np.exp(-(((np.arange(W)[None] - sx) ** 2 + (np.arange(H)[:, None] - sy) ** 2) ** .5 / (W * .16)))[..., None]; f = 4; m = src[:H // f * f, :W // f * f].reshape(H // f, f, W // f, f, 3).mean((1, 3)); gy, gx = np.mgrid[:H // f, :W // f].astype(np.float32); acc = np.zeros_like(m); wt = 0.
    for i in range(70):
        q = 1 - i / 70. * .92; w = .968 ** i; acc += w * np.stack([map_coordinates(m[..., k_], [(gy - sy / f) * q + sy / f, (gx - sx / f) * q + sx / f], order=1, mode='constant') for k_ in range(3)], -1); wt += w
    acc = blur(acc / wt, 1.2); im += .50 * np.stack([zoom(acc[..., k_], f, order=1) for k_ in range(3)], -1)[:H, :W]
    # sparks and ash in the air
    e = np.zeros((H, W, 3), np.float32); r = np.random.default_rng(8)
    for i in range(95):
        x, y = r.uniform(0, W), H * (1 - r.random() ** 1.3 * .95); z = r.random() ** 3; ln = (2 + 9 * z) * W / 1920; th = r.uniform(-2.0, -.9); wdt = (.45 + .9 * z) * W / 1920; pw = r.uniform(.5, 2.2)
        x0, x1, y0, y1 = int(max(0, x - ln - 8)), int(min(W, x + ln + 8)), int(max(0, y - ln - 8)), int(min(H, y + ln + 8))
        if x1 <= x0 or y1 <= y0: continue
        gy, gx = np.mgrid[y0:y1, x0:x1]; u = (gx - x) * math.cos(th) + (gy - y) * math.sin(th); v = -(gx - x) * math.sin(th) + (gy - y) * math.cos(th); q = np.exp(-(np.maximum(np.abs(u) - ln * .5, 0) / wdt) ** 2 - (v / wdt) ** 2) * pw; e[y0:y1, x0:x1] += q[..., None] * np.array([1., .42, .10])
    im += e
    # glow of everything brighter than white
    br = over(im, .80); im += .16 * wide(br, W / 480) + .11 * wide(br, W / 120) + .07 * wide(br, W / 34)
    # lens and film
    yy, xx = np.mgrid[:H, :W]; rr = (((xx / W - .5) * 1.0) ** 2 + ((yy / H - .5) * .75) ** 2)[..., None]; im *= 1 - .95 * np.clip(rr - .05, 0, 1) * 1.55
    x = np.maximum(im, 0) * EXPO; lum = (x * [.27, .67, .06]).sum(-1, keepdims=True); x = lum + (x - lum) * .98; x = (x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14); x = np.clip(x, 0, 1) ** (1 / 2.2)
    lum = (x * [.3, .59, .11]).sum(-1, keepdims=True); x = x + (1 - lum) ** 3 * np.array([-.012, .004, .014]) + lum * (1 - lum) * np.array([.030, .004, -.026]); x = np.clip((x - .022) / .978, 0, 1); x = x + (x * x * (3 - 2 * x) - x) * .52
    x += (rng.normal(0, 1, (H, W, 1)) * .5 + gaussian_filter(rng.normal(0, 1, (H, W)), .8)[..., None]) * .010 * (1 - lum * .6)
    out = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8)); out.save(os.path.join(RAW, 'key.png')); print('mixed', round(time.time() - t0, 1), 's', flush=True)
    if DRAFT: return
    d = os.path.join(ROOT, 'tex', 'menu'); os.makedirs(d, exist_ok=True); out.resize((1920, 1080), Image.LANCZOS).save(os.path.join(d, 'key.webp'), quality=84, method=6); out.resize((1280, 720), Image.LANCZOS).save(os.path.join(d, 'key2.webp'), quality=80, method=6)


EXPO = 1.0


@njit(parallel=True, fastmath=True, cache=False)
def sample(T, x, y, z):
    o = np.empty(x.shape, np.float32)
    for j in prange(x.shape[0]):
        for i in range(x.shape[1]): o[j, i] = tri(T, x[j, i], y[j, i], z[j, i])
    return o


def logo():
    """the title in steel and brass, with its crystal (tex/menu/logo.webp). Measures follow the drawing in index.html: 520 x 150"""
    import bpy
    from mathutils import Vector
    from PIL import Image
    import cfart, cfbake
    cfart.reset(); sc = cfbake.scene_setup(); link = bpy.context.collection.objects.link; font = bpy.data.fonts.load(cfart.font_path()); B = bpy.data

    from fontTools.ttLib import TTFont
    f = TTFont(cfart.font_path()); cm, hm, up = f.getBestCmap(), f['hmtx'], f['head'].unitsPerEm; adv = {ch: hm[cm[ord(ch)]][0] / up for ch in 'CRYSTALFONT'}; k = up / (f['hhea'].ascent - f['hhea'].descent); cap = f['OS/2'].sCapHeight / up

    def metal(name, col, dark, rough, scr, band=None):
        """worn metal. band: y of the foot and the top of a line of letters; their faces are tilted a little from foot to top, so they mirror sky above and ground below"""
        m = B.materials.new(name); m.use_nodes = True; t = cfbake.NT(m.node_tree)
        for n in list(t.n): t.n.remove(n)
        p = t.new('ShaderNodeBsdfPrincipled'); t.l.new(p.outputs[0], t.new('ShaderNodeOutputMaterial').inputs[0]); g = t.new('ShaderNodeNewGeometry'); P = g.outputs['Position']; be = t.new('ShaderNodeBevel', {'Radius': .45}, samples=8).outputs[0]
        ed = t.ramp(t.inv(t.vec('DOT_PRODUCT', be, g.outputs['Normal'])), .01, .12); br = t.noise(t.vec('MULTIPLY', P, (.055, 2.6, 1.)), 1.5, 4, .75); pt = t.noise(P, .030, 4, .6); sp = t.noise(P, .55, 5, .72)
        ln = t.noise(t.vec('MULTIPLY', t.comb(t.vec('DOT_PRODUCT', P, (.92, .39, 0.)), t.vec('DOT_PRODUCT', P, (-.39, .92, 0.))), (.05, 2.2, 1.)), .8, 3, .6); sc_ = t.ramp(ln, .655, .69)                 # long thin scratches
        ch = t.math('MULTIPLY', t.ramp(sp, .60, .64), t.ramp(pt, .46, .60), clamp=True); c = t.mix(t.ramp(pt, .35, .70, 0., .55), col, dark); c = t.mix(t.mul(ch, .70), c, tuple(q * .25 for q in dark)); c = t.mix(t.math('MAXIMUM', t.mul(ed, .7), t.mul(sc_, .45)), c, tuple(min(1, q * 1.4 + .10) for q in col))
        N_ = be
        if band:
            y = t.sep(P)[1]; f = t.math('MULTIPLY', t.math('SUBTRACT', y, (band[0] + band[1]) / 2), 2. / (band[1] - band[0])); flat = t.ramp(t.sep(be)[2], .90, .995); N_ = t.vec('NORMALIZE', t.vec('ADD', be, t.comb(0., t.math('MULTIPLY', t.math('MULTIPLY', f, .34), flat))))
        t.put(p.inputs['Base Color'], c); p.inputs['Metallic'].default_value = 1.; t.put(p.inputs['Roughness'], t.math('ADD', t.mixf(br, rough - .07, rough + .10), t.sub(t.mul(ch, .3), t.mul(ed, .08)), clamp=True))
        t.put(p.inputs['Normal'], t.new('ShaderNodeBump', {'Strength': scr, 'Distance': .4, 'Height': t.sub(t.sub(t.mul(br, .30), t.mul(ch, .8)), t.mul(sc_, .5)), 'Normal': N_}).outputs[0]); return m

    steel, brass, black = metal('steel', (.66, .68, .70), (.40, .415, .43), .24, .35), metal('brass', (.86, .53, .16), (.52, .29, .075), .24, .35), metal('black', (.060, .066, .066), (.030, .034, .034), .40, .4)
    s1, s2 = metal('steel1', (.66, .68, .70), (.40, .415, .43), .20, .35, (-72., -72. + 64 * cap)), metal('brass1', (.88, .54, .16), (.54, .30, .075), .20, .35, (-134., -134. + 56 * cap))

    def text(txt, x, y, size, m, depth, to=504):
        """letters set one by one, spaced so the word fills the line from x to `to`; a wide flat bevel all round"""
        side = lambda ch: f['hmtx'][cm[ord(ch)]][1] / up * size; tail = (hm[cm[ord(txt[-1])]][0] - f['glyf'][cm[ord(txt[-1])]].xMax) / up * size if 'glyf' in f else side(txt[-1])
        px = x - side(txt[0]); space = (to - px + tail - sum(adv[ch] for ch in txt) * size) / (len(txt) - 1)
        for ch in txt:
            c = B.curves.new('t', 'FONT'); c.body = ch; c.font = font; c.size = size / k; c.extrude = depth; c.bevel_depth = 1.9; c.bevel_resolution = 0; c.offset = -1.45; o = B.objects.new(ch, c); link(o); bpy.context.view_layer.update(); o.location = (px, -y, depth); c.materials.append(m)
            px += adv[ch] * size + space
        return px

    text('CRYSTAL', 168, 72, 64, s1, 5.); text('FRONT', 168, 134, 56, s2, 5.)

    def slab(pts, z0, z1, m, ch=0., hole=None):
        a = cfart.Art('x'); a.prism([(q[0], -q[1]) for q in pts], z1 - z0, at=(0, 0, (z0 + z1) / 2), ax='z', mat='steel', ch=ch, seg=2); v, fc, mi, rn, smo, _ = cfbake.world_mesh(a, 'body', False); o = cfbake.mesh_obj('slab', v, fc, [m], None, None, None, 30, smo); return o

    def ring(pts, k_, z, d, m):
        cx, cy = 75, 75; inn = [((x - cx) * k_ + cx, (y - cy) * k_ + cy) for x, y in pts]; n = len(pts); v = []
        for q, h in ((pts, z), (pts, z + d), (inn, z + d), (inn, z)): v += [(x, -y, h) for x, y in q]
        fc = []
        for a in range(4):
            b_ = (a + 1) % 4; fc += [(a * n + i, b_ * n + i, b_ * n + (i + 1) % n, a * n + (i + 1) % n) for i in range(n)]
        o = cfbake.mesh_obj('ring', v, fc, [m], None, None, None, 30, None); md = o.modifiers.new('b', 'BEVEL'); md.width = 1.1; md.segments = 3; return o

    sh = [(75, 8), (142, 34), (128, 112), (75, 142), (22, 112), (8, 34)]
    slab(sh, 0, 4, black); ring(sh, .905, 0, 11, brass); ring([((x - 75) * .80 + 75, (y - 75) * .80 + 75) for x, y in sh], .955, 3, 4, steel)
    a_ = [(168, 84), (504, 84), (504, 87.4), (168, 87.4)]; slab(a_, 0, 6, brass)

    # the crystal: three cut columns, light inside
    m = B.materials.new('crystal'); m.use_nodes = True; t = cfbake.NT(m.node_tree)
    for n in list(t.n): t.n.remove(n)
    p = t.new('ShaderNodeBsdfPrincipled'); t.l.new(p.outputs[0], t.new('ShaderNodeOutputMaterial').inputs[0]); g = t.new('ShaderNodeNewGeometry'); P = g.outputs['Position']; be = t.new('ShaderNodeBevel', {'Radius': .7}, samples=8).outputs[0]; N0 = g.outputs['Normal']; ed = t.ramp(t.inv(t.vec('DOT_PRODUCT', be, N0)), .01, .14)
    # every cut face has its own brightness, veins and clouds inside, bright edges
    f = t.ramp(t.vec('DOT_PRODUCT', N0, (-.80, .36, .48)), .05, 1.02); up_ = t.ramp(t.sep(P)[1], -130., -40., .45, 1.12); v1, v2 = t.noise(t.vec('MULTIPLY', P, (1., .30, 1.)), .085, 4, .62, 1.8), t.noise(t.vec('MULTIPLY', P, (1., .16, 1.)), .40, 4, .75, .6)
    cr = t.new('ShaderNodeTexVoronoi', {'Vector': t.vec('ADD', t.vec('MULTIPLY', P, (.13, .055, .13)), t.vec('SCALE', t.comb(v1, v2), scale=.8))}, feature='DISTANCE_TO_EDGE').outputs[0]
    em = t.math('MULTIPLY', t.math('ADD', t.mul(f, .84), t.math('ADD', t.mul(t.ramp(v1, .46, .66), .13), t.mul(t.inv(t.ramp(cr, .0, .05)), .10))), up_); em = t.math('ADD', em, t.math('ADD', t.mul(t.ramp(v2, .60, .74), .10), t.mul(ed, .60)), clamp=True)
    t.put(p.inputs['Base Color'], (.08, .010, .18)); p.inputs['Roughness'].default_value = .12
    lo = t.mix(t.math('MULTIPLY', em, 2., clamp=True), (.022, .001, .075), (.25, .022, .72)); t.put(p.inputs['Emission Color'], t.mix(t.math('SUBTRACT', t.mul(em, 2.), 1., clamp=True), lo, (.90, .58, 1.))); p.inputs['Emission Strength'].default_value = 1.

    def column(x, y0, y1, r, zc, tip, turn, lean=0.):
        """a six-sided column from y1 (foot) up to y0 (point)"""
        v, L = [], y1 - y0
        for q, w in ((0., .0), (.10, .74), (.30, 1.), (.70, .96), (1., 0.)):
            for i in range(6):
                a = math.radians(turn + 60 * i); xx = x + math.cos(a) * r * w + lean * q + (tip if q == 1. else 0); v.append((xx, -(y1 - L * q) + (2.4 * math.sin(a * 2 + 1) * w if .2 < q < .9 else 0), zc + math.sin(a) * r * w))
        fc = [(j * 6 + i, j * 6 + (i + 1) % 6, j * 6 + 6 + (i + 1) % 6, j * 6 + 6 + i) for j in range(4) for i in range(6)]; cfbake.mesh_obj('crystal', v, fc, [m], None, None, None, 5, None)

    column(75, 24, 128, 19.5, 14, 1.5, 12); column(47, 66, 112, 9.5, 11, -2., 28, -3.); column(104, 64, 111, 9.5, 11, 2., 5, 3.)

    # what the metal mirrors: sky that darkens upwards, a glowing horizon, dark ground that gets lighter towards the viewer
    if not sc.world: sc.world = B.worlds.new('w')
    sc.world.use_nodes = True; w = cfbake.NT(sc.world.node_tree)
    for n in list(w.n): w.n.remove(n)
    bg = w.new('ShaderNodeBackground'); w.l.new(bg.outputs[0], w.new('ShaderNodeOutputWorld').inputs[0]); D = w.new('ShaderNodeTexCoord').outputs['Generated']; y = w.math('ADD', w.sep(D)[1], w.mul(w.noise(D, 3.5, 4, .6), .10), None)
    r_ = w.n.new('ShaderNodeValToRGB'); e = r_.color_ramp.elements
    for i, (q, c) in enumerate(((.0, (.30, .20, .12)), (.26, (.20, .135, .085)), (.46, (.030, .026, .024)), (.53, (.050, .045, .042)), (.555, (1.9, 1.62, 1.28)), (.66, (.80, .84, .90)), (.82, (.26, .32, .40)), (1., (.07, .09, .12)))):
        k = e[i] if i < 2 else e.new(q); k.position = q; k.color = (*c, 1)
    w.put(r_.inputs[0], w.math('ADD', w.mul(y, .5), .475)); w.put(bg.inputs[0], r_.outputs[0]); bg.inputs[1].default_value = 1.
    def lamp(pos, to, e, col, sx, sy):
        l = B.lights.new('l', 'AREA'); l.shape = 'RECTANGLE'; l.size, l.size_y = sx, sy; l.energy = e; l.color = col; o = B.objects.new('l', l); link(o); o.location = pos; o.rotation_euler = (Vector(pos) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False; return o
    lamp((60, 260, 330), (240, -60, 0), 3.2e6, (.90, .95, 1.), 300, 60); lamp((640, -60, 150), (300, -80, 0), 1.6e6, (1., .60, .28), 60, 260).visible_glossy = False
    cam = B.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 520; cam.clip_end = 2000; co = B.objects.new('c', cam); link(co); sc.camera = co; co.location = (260, -75, 600)
    c = sc.cycles; c.samples = 32 if DRAFT else 160; c.max_bounces = 4; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; r = sc.render; r.film_transparent = True; r.resolution_x, r.resolution_y = (780, 225) if DRAFT else (1560, 450); r.resolution_percentage = 100
    vt = sc.view_settings; vt.view_transform = 'AgX'; vt.look = 'AgX - High Contrast'; vt.exposure = .25
    r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; q = os.path.join(RAW, 'logo.png'); r.filepath = q; bpy.ops.render.render(write_still=True)
    if DRAFT: return
    d = os.path.join(ROOT, 'tex', 'menu'); os.makedirs(d, exist_ok=True); Image.open(q).resize((1300, 375), Image.LANCZOS).save(os.path.join(d, 'logo.webp'), quality=88, method=6)


STEPS = [a for a in av if a in ('sky', 'blast', 'scene', 'mix', 'logo')] or ['sky', 'blast', 'scene', 'mix', 'logo']
if 'sky' in STEPS: sky()
if 'blast' in STEPS: fireball()
if 'scene' in STEPS: render()
if 'mix' in STEPS: mix()
if 'logo' in STEPS: logo()
