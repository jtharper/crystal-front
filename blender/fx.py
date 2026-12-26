"""Explosions, dust, fire and smoke: a small gas simulation, photographed from the game's camera angle.
   python blender/fx.py [boom dirt fire smoke] [--n 96] [--sheet DIR]
Writes tex/fx/NAME.webp: 6 x 6 moments, four grey pictures below each other:
   fire (how brightly it glows), sunlight on the smoke, sky light on the smoke, how much it covers.
The gas solver: advection (MacCormack), swirl confinement, buoyancy, burning fuel that expands, exact projection by FFT.
Below the ground lies a mirror image, so the ground is a smooth floor."""
import os, sys, time
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy import fft
from scipy.ndimage import gaussian_filter, zoom

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tex', 'fx')
F = np.float32
PITCH = np.radians(54.)
SUN = np.array([-.50, -.42, .76]); SUN /= np.linalg.norm(SUN)


@njit(parallel=True, fastmath=True, cache=True)
def advect(q, u, v, w, dt, out, lo, hi):
    X, Y, Z = q.shape
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                x = min(max(i - dt * u[i, j, k], 0.), X - 1.001); y = min(max(j - dt * v[i, j, k], 0.), Y - 1.001); z = min(max(k - dt * w[i, j, k], 0.), Z - 1.001)
                a = int(x); b = int(y); c = int(z); fx = x - a; fy = y - b; fz = z - c
                q0 = q[a, b, c]; q1 = q[a + 1, b, c]; q2 = q[a, b + 1, c]; q3 = q[a + 1, b + 1, c]; q4 = q[a, b, c + 1]; q5 = q[a + 1, b, c + 1]; q6 = q[a, b + 1, c + 1]; q7 = q[a + 1, b + 1, c + 1]
                out[i, j, k] = ((q0 * (1 - fx) + q1 * fx) * (1 - fy) + (q2 * (1 - fx) + q3 * fx) * fy) * (1 - fz) + ((q4 * (1 - fx) + q5 * fx) * (1 - fy) + (q6 * (1 - fx) + q7 * fx) * fy) * fz
                lo[i, j, k] = min(q0, q1, q2, q3, q4, q5, q6, q7); hi[i, j, k] = max(q0, q1, q2, q3, q4, q5, q6, q7)


@njit(parallel=True, fastmath=True, cache=True)
def correct(q, q1, q2, lo, hi):
    X, Y, Z = q.shape
    for i in prange(X):
        for j in range(Y):
            for k in range(Z): q1[i, j, k] = min(max(q1[i, j, k] + .5 * (q[i, j, k] - q2[i, j, k]), lo[i, j, k]), hi[i, j, k])


@njit(parallel=True, fastmath=True, cache=True)
def confine(u, v, w, eps, dt):
    X, Y, Z = u.shape; a = np.zeros_like(u); b = np.zeros_like(u); c = np.zeros_like(u); m = np.zeros_like(u)
    for i in prange(1, X - 1):
        for j in range(1, Y - 1):
            for k in range(1, Z - 1):
                a[i, j, k] = .5 * ((w[i, j + 1, k] - w[i, j - 1, k]) - (v[i, j, k + 1] - v[i, j, k - 1])); b[i, j, k] = .5 * ((u[i, j, k + 1] - u[i, j, k - 1]) - (w[i + 1, j, k] - w[i - 1, j, k])); c[i, j, k] = .5 * ((v[i + 1, j, k] - v[i - 1, j, k]) - (u[i, j + 1, k] - u[i, j - 1, k]))
                m[i, j, k] = (a[i, j, k] ** 2 + b[i, j, k] ** 2 + c[i, j, k] ** 2) ** .5
    for i in prange(2, X - 2):
        for j in range(2, Y - 2):
            for k in range(2, Z - 2):
                gx = m[i + 1, j, k] - m[i - 1, j, k]; gy = m[i, j + 1, k] - m[i, j - 1, k]; gz = m[i, j, k + 1] - m[i, j, k - 1]; l = 1. / ((gx * gx + gy * gy + gz * gz) ** .5 + 1e-5); gx *= l; gy *= l; gz *= l
                u[i, j, k] += dt * eps * (gy * c[i, j, k] - gz * b[i, j, k]); v[i, j, k] += dt * eps * (gz * a[i, j, k] - gx * c[i, j, k]); w[i, j, k] += dt * eps * (gx * b[i, j, k] - gy * a[i, j, k])


@njit(parallel=True, fastmath=True, cache=True)
def shadow(d, sx, sy, sz, st, n, out):
    """how much light reaches every cell from direction s"""
    X, Y, Z = d.shape
    for i in prange(X):
        for j in range(Y):
            for k in range(Z):
                a = 0.; x = i + .5; y = j + .5; z = k + .5; h = st
                for t in range(n):
                    x += sx * h; y += sy * h; z += sz * h
                    p = int(x); q = int(y); r = int(z)
                    if p < 0 or q < 0 or p >= X or q >= Y or r >= Z: break
                    if r >= 0: a += d[p, q, r] * h
                    h *= 1.12
                out[i, j, k] = np.exp(-a)


@njit(parallel=True, fastmath=True, cache=True)
def march(s, e, ls, la, size, half, cx, cy, cz, cp, sp, Ks, out):
    """orthographic picture: size pixels across 2*half cells around (cx, cy, cz); the camera looks down at the pitch angle"""
    X, Y, Z = s.shape; R = int(half * 2.9)
    for py in prange(size):
        for px in range(size):
            a = (px + .5) / size * 2 - 1; b = 1 - (py + .5) / size * 2
            ox = cx + a * half; oy = cy + b * half * sp - cp * R * .5; oz = cz + b * half * cp + sp * R * .5
            T = 1.; f = 0.; g = 0.; h = 0.
            for t in range(R):
                x = ox; y = oy + cp * t; z = oz - sp * t
                if z < 0.: break
                if x < 0 or y < 0 or x > X - 1.01 or y > Y - 1.01 or z > Z - 1.01: continue
                i = int(x); j = int(y); k = int(z); fx = x - i; fy = y - j; fz = z - k; d = 0.; m = 0.; l1 = 0.; l2 = 0.
                for A in range(2):
                    for B in range(2):
                        for C in range(2):
                            wt = (fx if A else 1 - fx) * (fy if B else 1 - fy) * (fz if C else 1 - fz)
                            d += wt * s[i + A, j + B, k + C]; m += wt * e[i + A, j + B, k + C]; l1 += wt * ls[i + A, j + B, k + C]; l2 += wt * la[i + A, j + B, k + C]
                if d < 1e-4 and m < 1e-4: continue
                al = 1 - np.exp(-d * Ks); f += T * m; g += T * al * l1; h += T * al * l2; T *= 1 - al
                if T < .004: break
            out[py, px, 0] = f; out[py, px, 1] = g; out[py, px, 2] = h; out[py, px, 3] = 1 - T


class Gas:
    def __init__(s, N, Z, seed=1):
        s.N, s.Z = N, Z; s.rs = np.random.RandomState(seed); s.u, s.v, s.w, s.s, s.T, s.f = [np.zeros((N, N, Z), F) for _ in range(6)]; s.lo, s.hi, s.t2 = [np.zeros((N, N, Z), F) for _ in range(3)]
        k = 2 * np.pi * fft.fftfreq(N).astype(F); k[N // 2] = 0; kz = 2 * np.pi * fft.rfftfreq(2 * Z).astype(F); kz[-1] = 0
        s.kx, s.ky, s.kz = k[:, None, None], k[None, :, None], kz[None, None, :]; s.k2 = s.kx ** 2 + s.ky ** 2 + s.kz ** 2; s.k2[s.k2 == 0] = 1e9
        c = (np.arange(N) - N / 2 + .5) / (N / 2); s.x, s.y, s.z = c[:, None, None].astype(F), c[None, :, None].astype(F), ((np.arange(Z) + .5) / (N / 2))[None, None, :].astype(F)

    def noise(s, w0, w1, seed=None):
        """a smooth random field with bumps between w0 and w1 cells wide, standard deviation 1"""
        rs = np.random.RandomState(seed) if seed is not None else s.rs; a = rs.randn(s.N, s.N, s.Z).astype(F); q = gaussian_filter(a, w0 / 2.5, mode='wrap') ; q -= gaussian_filter(q, w1 / 2.5, mode='wrap'); return (q / q.std()).astype(F)

    def curl(s, w0, w1, seed):
        a, b, c = [s.noise(w0, w1, seed + i) for i in range(3)]; g = lambda q, ax: (np.roll(q, -1, ax) - np.roll(q, 1, ax)) * .5
        r = [g(c, 1) - g(b, 2), g(a, 2) - g(c, 0), g(b, 0) - g(a, 1)]; m = np.sqrt(sum((q ** 2).mean() for q in r) / 3); return [(q / m).astype(F) for q in r]

    def project(s, D=None):
        mir = lambda q, sg: np.concatenate([q, sg * q[:, :, ::-1]], 2); r = lambda q: fft.rfftn(q, workers=4)
        a, b, c = r(mir(s.u, 1)), r(mir(s.v, 1)), r(mir(s.w, -1)); d = (s.kx * a + s.ky * b + s.kz * c) / s.k2
        if D is not None: d = d + 1j * r(mir(D, 1)) / s.k2
        sh = (s.N, s.N, 2 * s.Z); i = lambda q: fft.irfftn(q, s=sh, workers=4)[:, :, :s.Z].astype(F)
        s.u, s.v, s.w = np.ascontiguousarray(i(a - s.kx * d)), np.ascontiguousarray(i(b - s.ky * d)), np.ascontiguousarray(i(c - s.kz * d))

    def move(s, q, dt, sharp=True):
        a = np.empty_like(q); advect(q, s.u, s.v, s.w, dt, a, s.lo, s.hi)
        if sharp:
            advect(a, s.u, s.v, s.w, -dt, s.t2, np.empty_like(q), np.empty_like(q)); correct(q, a, s.t2, s.lo, s.hi)
        return a

    def step(s, dt, buoy=1., weight=0., eps=.3, D=None, drag=0.):
        """dt in seconds; velocities are cells per second"""
        s.w += dt * (buoy * s.T - weight * s.s) * s.N
        if eps: confine(s.u, s.v, s.w, F(eps * s.N * .25), F(dt))
        s.project(D); U = [s.move(q, dt) for q in (s.u, s.v, s.w)]; S = [s.move(q, dt) for q in (s.s, s.T, s.f)]; s.u, s.v, s.w = U; s.s, s.T, s.f = S
        if drag: k = F(np.exp(-drag * dt)); s.u *= k; s.v *= k; s.w *= k


def shoot(g, emis, size, half, h0, Ks, Kl):
    """one picture: fire, sun, sky, cover"""
    d = g.s * F(Kl * 128. / g.N); ls = np.empty_like(d); la = np.empty_like(d); q = g.N / 128.
    shadow(d, *SUN, 1.1 * q, 26, ls); a = np.empty_like(d); shadow(d, 0., .25, .97, 1.6 * q, 18, la); shadow(d, .5, -.55, .67, 1.6 * q, 18, a); la = .6 * la + .4 * a
    o = np.zeros((size * 2, size * 2, 4), F); march(g.s, emis, ls, la, size * 2, half * g.N / 2, g.N / 2, g.N / 2, h0 * g.N / 2, np.cos(PITCH), np.sin(PITCH), F(Ks * 128. / g.N), o)
    o[..., 0] *= 128. / g.N; return o.reshape(size, 2, size, 2, 4).mean((1, 3))


def ball(g, r, z, rough, w0=.10, w1=.5, seed=3):
    """a lumpy ball, 1 inside, 0 outside"""
    d = np.sqrt(g.x ** 2 + g.y ** 2 + (g.z - z) ** 2) - r - rough * g.noise(w0 * g.N, w1 * g.N, seed) * .5; return np.clip(.5 - d * g.N / 5, 0, 1).astype(F)


def boom(N, size):
    """several charges go off one after the other, roll up into a fireball and cool into dark smoke"""
    g = Gas(N, int(N * .92), 5); rs = np.random.RandomState(8); n = g.noise(.06 * N, .26 * N, 11); g.f[:] = 0; late = np.zeros_like(g.s)
    for i, (x, y, z, r, d) in enumerate([(0, 0, .16, .115, 0.), (.12, .05, .13, .085, .03), (-.11, .07, .14, .08, .045), (-.05, -.12, .12, .078, .02), (.07, -.08, .22, .07, .075), (-.02, .02, .28, .06, .11)]):
        q = np.sqrt((g.x - x) ** 2 + (g.y - y) ** 2 + (g.z - z) ** 2); B = np.clip(.5 - (q - r * (1 + .30 * n)) * N / 5, 0, 1).astype(F); late = np.where(B > g.f, F(d), late); g.f = np.maximum(g.f, B); c = np.sqrt(g.x ** 2 + g.y ** 2 + (g.z - .06) ** 2) + .05
    k = g.f * np.clip(1. + .6 * n, .1, 3) * N * 1.7; g.u, g.v, g.w = (k * g.x / c).astype(F), (k * g.y / c).astype(F), (k * (g.z - .04) / c).astype(F)
    fr, t, dt = [], 0., 1 / 150.; C = g.curl(.05 * N, .16 * N, 21); times = [.012 + 1.6 * (i / 35) ** 1.35 for i in range(36)]
    while len(fr) < 36:
        g.f = np.maximum(g.f, 0); on = np.clip((t - late) * 40, 0, 1) * (.35 + .65 * g.f); b = np.minimum(g.f, F(dt * 17) * on * (g.f > .002)).astype(F); g.f -= b; g.T += b * 2.7; g.s += b * 1.7; D = b * F(4.6 / dt) if t < .5 else None
        k = np.minimum(g.T, 1.) * F(dt * N * 4.4 * np.exp(-t * 3.)) + np.minimum(g.s, 1.) * F(dt * N * .85 * np.exp(-t * .6)); sh = int(t * N * .5); g.u += k * np.roll(C[0], sh, 2); g.v += k * np.roll(C[1], sh, 2); g.w += k * np.roll(C[2], sh, 2)
        late = g.move(late.astype(F), dt, False); g.step(dt, .95, -.34 if t > .15 else 0., .26 * np.exp(-t * .7), D, 2.2 if t < .3 else .8); g.T = np.maximum(g.T - F(dt) * (1.0 * g.T + 1.9 * np.minimum(g.T, 1.5) ** 2 + .8), 0); g.s *= F(np.exp(-dt * (.10 + 2.1 * max(0, t - .5)))); t += dt
        while len(fr) < 36 and t >= times[len(fr)]:
            e = np.clip((g.T - .10) / .9, 0, 1.6) ** 1.7 * F(.13); fr.append(shoot(g, e, size, 1.0, .56, .30, .17))
    return fr


def dirt(N, size):
    """a shell hits the ground: fingers of earth shoot up and fall back, dust rolls off along the ground.
    Not a gas: a cloud of clods on ballistic paths, drawn with the same light"""
    g = Gas(N, int(N * .92), 9); rs = np.random.RandomState(6); P, V, W, K = [], [], [], []
    for i in range(26):
        h, e, v, m = i * 2.39996 + rs.rand() * .8, np.radians(rs.uniform(42, 88) if i % 3 else rs.uniform(18, 40)), rs.uniform(2.0, 5.6), 2600; d = np.array([np.cos(h) * np.cos(e), np.sin(h) * np.cos(e), np.sin(e)]); c = rs.randn(m, 3); u = rs.rand(m, 1) ** .75
        P.append(rs.randn(m, 3) * .03); V.append((d + c * (.022 + .085 * (1 - u))) * v * (.12 + .88 * u)); W.append(np.full(m, .8) * (1.25 - u[:, 0])); K.append(np.full(m, 3.6))
    m = 16000; h = rs.rand(m) * 6.283; v = rs.uniform(.7, 2.6, m); P.append(np.stack([np.cos(h) * .08, np.sin(h) * .08, rs.rand(m) * .03], 1)); V.append(np.stack([np.cos(h) * v, np.sin(h) * v, rs.rand(m) ** 2 * 1.1], 1)); W.append(np.full(m, .42)); K.append(np.full(m, 5.2))
    P, V, W, K = np.concatenate(P), np.concatenate(V), np.concatenate(W), np.concatenate(K); w = g.noise(.05 * N, .2 * N, 77); fr = []
    for i in range(36):
        t = .012 + 1.5 * (i / 35) ** 1.45; k = K[:, None]; p = P + V * (1 - np.exp(-k * t)) / k; p[:, 2] -= 1.9 * (t / K - (1 - np.exp(-K * t)) / K ** 2); up = p[:, 2] > 0; p[:, 2] = np.where(up, p[:, 2], .015 * rs.rand(len(p)))
        q = np.clip(((p + [1, 1, 0]) * N / 2).astype(int), 0, [N - 1, N - 1, g.Z - 1]); a = np.bincount(np.ravel_multi_index(q.T, g.s.shape), W * np.where(up, 1, .35), g.s.size).reshape(g.s.shape).astype(F); z = N / 96.
        a = .62 * gaussian_filter(a, (.52 + .8 * t) * z) + .42 * gaussian_filter(a, (1.4 + 4.0 * t) * z); a *= np.clip(1 + (.35 + .5 * t) * np.roll(w, int(t * N * .1), 2), .1, 3) * z ** 3 * .95 * np.exp(-1.1 * t); g.s = np.minimum(a, 2.6).astype(F); fr.append(shoot(g, g.T, size, 1.08, .48, .34, .15))
    return fr


def fire(N, size):
    """flames over a burning wreck, 36 moments that start over without a jump"""
    g = Gas(N, int(N * .98), 13); q = np.sqrt((g.x * 1.0) ** 2 + (g.y * 1.0) ** 2); C = g.curl(.06 * N, .22 * N, 51); n = [g.noise(.10 * N, .34 * N, 61 + i) for i in range(2)]
    fr, t, dt, k0 = [], 0., 1 / 120., 0; S0 = np.clip((.32 - q) * 7, 0, 1) * np.clip((.08 - g.z) * N / 4, 0, 1)
    while len(fr) < 46:
        S = S0 * np.clip(.12 + .95 * np.roll(n[0], int(t * N * .55), 0) + .55 * np.roll(n[1], int(t * N * .45), 1), 0, 1.5); g.f = np.minimum(g.f + S * F(dt * 9), 1.).astype(F)
        b = np.minimum(g.f, F(dt * 5.5) * (.2 + g.f)).astype(F); g.f -= b; g.T += b * 2.5; g.s += b * .42; k = np.minimum(g.T, 1.) * F(dt * N * 3.6); sh = int(t * N * .7); g.u += k * np.roll(C[0], sh, 2); g.v += k * np.roll(C[1], sh, 2); g.w += k * np.roll(C[2], sh, 2)
        g.step(dt, 4.6, -.3, .30, b * F(1.1 / dt), 1.7); g.T = np.maximum(g.T - F(dt) * (1.8 * g.T + 1.6 * np.minimum(g.T, 1.5) ** 2 + .9), 0); g.s *= F(np.exp(-dt * 1.5)); top = np.clip((1.62 - g.z) * 4, 0, 1); g.s *= top; g.T *= top; t += dt
        if t > 1.25 and t >= 1.25 + len(fr) * .034: e = np.clip((g.T - .08) / .9, 0, 1.5) ** 1.4 * F(.075); fr.append(shoot(g, e, size, .80, .50, .24, .14))
    return [fr[i] if i >= 10 else fr[i] * (i / 10.) + fr[36 + i] * (1 - i / 10.) for i in range(36)]


def smoke(N, size):
    """one puff that swells and thins out: smoke columns, trails, dust and steam are made of these"""
    g = Gas(N, int(N * .95), 17); n = g.noise(.06 * N, .30 * N, 71); g.s = np.clip(.5 - (np.sqrt(g.x ** 2 + g.y ** 2 + (g.z - .42) ** 2) - .22 * (1 + .34 * n)) * N / 9, 0, 1).astype(F); A, B = g.curl(.07 * N, .20 * N, 81), g.curl(.16 * N, .5 * N, 91)
    g.u, g.v, g.w = [(np.clip(g.s * 1.4, 0, 1) * N * (.10 * a + .13 * b)).astype(F) for a, b in zip(A, B)]; fr, t, dt, times = [], 0., 1 / 90., [.02 + 2.2 * (i / 35) ** 1.1 for i in range(36)]
    while len(fr) < 36:
        k = np.minimum(g.s, 1.) * F(dt * N * .55); sh = int(t * N * .2); g.u += k * np.roll(A[0], sh, 2); g.v += k * np.roll(A[1], sh, 2); g.w += k * np.roll(A[2], sh, 2)
        g.step(dt, 0., -.16, .14, np.minimum(g.s, 1.) * F(1.9 * np.exp(-t * 1.6)), .9); g.s *= F(np.exp(-dt * (.35 + .9 * max(0, t - .7)))); t += dt
        while len(fr) < 36 and t >= times[len(fr)]: fr.append(shoot(g, g.T, size, .72, .50, .26, .13))
    return fr


def finish(name, fr, size, sheet=None, fire=1., keep=1.):
    """scale the four channels to 0..1, fade the borders, lay the 36 moments out"""
    a = np.stack(fr); c = (np.arange(size) + .5) / size * 2 - 1; e = np.clip((1 - np.maximum(np.abs(c[:, None]), np.abs(c[None, :]))) / .10, 0, 1); e = (e * e * (3 - 2 * e))[None, :, :, None]
    al = np.clip(a[..., 3:] * keep, 0, 1); sun = a[..., 1:2] / np.maximum(a[..., 3:], .02); sky = a[..., 2:3] / np.maximum(a[..., 3:], .02); f = 1 - np.exp(-a[..., :1] * fire)
    print(name, 'fire', f.max().round(2), 'sun', np.percentile(sun[al > .3], (5, 50, 95)).round(2), 'sky', np.percentile(sky[al > .3], (5, 50, 95)).round(2), 'cover', al.reshape(36, -1).mean(1).round(2)[::7], 'edge', a[:, :, :3, 3].max().round(2), a[:, :3, :, 3].max().round(2))
    q = np.concatenate([f * e, np.clip(sun, 0, 1), np.clip(sky, 0, 1), al * e], -1); S = q.reshape(6, 6, size, size, 4).transpose(0, 2, 1, 3, 4).reshape(6 * size, 6 * size, 4)
    os.makedirs(OUT, exist_ok=True); Image.fromarray((np.concatenate([S[..., i] for i in range(4)], 0) * 255 + .5).astype(np.uint8), 'L').convert('RGB').save(os.path.join(OUT, name + '.webp'), quality=84, method=6)
    if sheet:
        f, s, k, al = [S[..., i:i + 1] for i in range(4)]; ramp = np.clip(np.concatenate([f * 3.2, f ** 1.7 * 2.6, f ** 3.4 * 1.9], -1), 0, 4); bg = np.array([.40, .35, .26]); smoke = np.array([.30, .28, .26]) * (s * 1.5 + k * .55)
        im = bg * (1 - al) + smoke * al + ramp; im = np.clip(im, 0, None); im = np.where(im > .8, .8 + .2 * (1 - np.exp(-(im - .8) / .2)), im); Image.fromarray((np.clip(im, 0, 1) * 255).astype(np.uint8)).save(os.path.join(sheet, 'fx_' + name + '.jpg'), quality=90)


if __name__ == '__main__':
    av = sys.argv[1:]; N = 192; sheet = None; size = 170
    if '--n' in av: i = av.index('--n'); N = int(av[i + 1]); del av[i:i + 2]
    if '--sheet' in av: i = av.index('--sheet'); sheet = av[i + 1]; del av[i:i + 2]
    for k in av or ['boom']:
        t = time.time(); fr = {'boom': boom, 'dirt': dirt, 'fire': fire, 'smoke': smoke}[k](N, size); finish(k, fr, size, sheet, {'boom': 1.1}.get(k, 1.)); print(k, round(time.time() - t), 's')
