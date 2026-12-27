"""Explosions, dust, fire and smoke: a small gas simulation, photographed from the game's camera angle.
   python blender/fx.py [boom boom2 hit muzzle dirt fire smoke] [--n 96] [--sheet DIR]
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


def shoot(g, emis, size, half, h0, Ks, Kl, pitch=PITCH):
    """one picture: fire, sun, sky, cover"""
    d = g.s * F(Kl * 128. / g.N); ls = np.empty_like(d); la = np.empty_like(d); q = g.N / 128.
    shadow(d, *SUN, 1.1 * q, 26, ls); a = np.empty_like(d); shadow(d, 0., .25, .97, 1.6 * q, 18, la); shadow(d, .5, -.55, .67, 1.6 * q, 18, a); la = .6 * la + .4 * a
    o = np.zeros((size * 2, size * 2, 4), F); march(g.s, emis, ls, la, size * 2, half * g.N / 2, g.N / 2, g.N / 2, h0 * g.N / 2, np.cos(pitch), np.sin(pitch), F(Ks * 128. / g.N), o)
    o[..., 0] *= 128. / g.N; return o.reshape(size, 2, size, 2, 4).mean((1, 3))


def capsule(X, o, d, L):
    """how far along (0..L) and how far away every cell is from a line that starts at o and runs in direction d"""
    p = [X[i] - o[i] for i in range(3)]; t = np.clip(sum(p[i] * d[i] for i in range(3)), 0, L); return t, np.sqrt(sum((p[i] - t * d[i]) ** 2 for i in range(3)))


def blast(N, size, seed=5, jets=26, reach=1.25, grow=1.95, churn=16., rise=1.3, core=.17, z0=.15, cool=1., soot=1., glow=.24, tend=1.30, half=1.0, ce=.60):
    """burning fuel flies apart in a ragged core and many fingers, rolls up and turns to soot from the outside in: the crust goes dark while
    the inside still glows through the cracks. grow: how much the burning gas swells, churn: how rough it gets, cool: how fast it goes out"""
    g = Gas(N, int(N * .98), seed); rs = np.random.RandomState(seed + 3); n, n2 = g.noise(.05 * N, .22 * N, seed + 6), g.noise(.022 * N, .075 * N, seed + 7); X = [np.ascontiguousarray(q) for q in np.broadcast_arrays(g.x, g.y, g.z)]
    d0 = np.sqrt(X[0] ** 2 + X[1] ** 2 + (X[2] - z0) ** 2); B = np.clip(.5 - (d0 - core * (1 + .55 * n + .30 * n2)) * N / 4, 0, 1) * np.clip(.35 + .9 * n2 + .6 * (1 - d0 / (core * 1.18)), 0, 1.3)
    r = np.sqrt(X[0] ** 2 + X[1] ** 2 + (X[2] - z0 + .12) ** 2) + .04; k = (B > 0) * np.clip(1 + .8 * n + .5 * n2, .1, 3.5) * N * 1.9; V = [k * X[0] / r, k * X[1] / r, k * (X[2] - z0 + .13) / r]
    for i in range(jets):
        h = i * 2.39996 + rs.rand() * .8; el = np.radians(rs.uniform(4, 34) if i % 5 < 2 else rs.uniform(30, 88)); d = (np.cos(h) * np.cos(el), np.sin(h) * np.cos(el), np.sin(el)); L = rs.uniform(.18, .42) * reach; w = rs.uniform(.014, .036); v = rs.uniform(1.6, 4.4) * reach
        t, m = capsule(X, (0, 0, z0 - .05), d, L); b = np.clip(.5 - (m - w * (1.2 - t / L * .7) * (1 + .7 * n2)) * N / 3.2, 0, 1); o = b * (b >= B * .6); q = v * N * (.35 + t / L); V = [a * (1 - o) + o * e * q for a, e in zip(V, d)]; B = np.maximum(B, b * np.clip(.6 + .6 * n2, 0, 1.2))
    g.f, g.T, g.s = B.astype(F), (B * .7).astype(F), (B * .5 * soot).astype(F); g.u, g.v, g.w = [np.ascontiguousarray(q).astype(F) for q in V]; g.project()
    mix = n2 * .7 + g.noise(.05 * N, .16 * N, seed + 9) * .7          # some of the gas burns rich and stays hot, some turns to soot at once
    A, C = g.curl(.022 * N, .08 * N, seed + 16), g.curl(.06 * N, .20 * N, seed + 26); fr, t, dt, it, times = [], 0., 1 / 170., 0, [.014 + tend * (i / 35) ** 1.5 for i in range(36)]
    while len(fr) < 36:
        g.f = np.maximum(g.f, 0); b = np.minimum(g.f, F(dt * 11) * (.3 + .7 * g.f) * (g.f > .002)).astype(F); g.f -= b; g.T += b * 3.1; g.s += b * F(soot) * np.clip(1.5 - .6 * mix, .3, 3); D = (b * np.clip(1 + .8 * mix, 0, 3) * F(grow / dt)).astype(F) if t < .5 else None
        hot = np.minimum(g.T, 1.) * F(dt * N); a1, a2 = F(churn * np.exp(-t * 7.) + 1.6 * np.exp(-t * 1.2)), F(5. * np.exp(-t * 2.6)); drift = np.minimum(g.s, 1.) * F(dt * N * .9 * np.exp(-t * .6)); sh = int(t * N * .5)
        for U, P, Q in zip((g.u, g.v, g.w), A, C): U += hot * a1 * np.roll(P, sh, 2) + (hot * a2 + drift) * np.roll(Q, sh, 2)
        mix = g.move(mix.astype(F), dt); g.step(dt, rise, -.34 if t > .15 else 0., .34 * np.exp(-t * .7), D, 3.6 * np.exp(-t * 5) + .8)
        if it % 3 == 0: out = np.clip(1.15 - gaussian_filter(np.minimum(g.s, 2.), 2.4 * N / 128, truncate=2.2) / .7, 0, 1).astype(F)          # 1 at the crust, 0 deep inside
        g.T = np.maximum(g.T - F(dt * cool) * (.7 * g.T + 1.2 * np.minimum(g.T, 1.5) ** 2 + .40 + out * (5.2 - 1.8 * np.clip(mix, -1.5, 1.5)) * np.minimum(g.T, 1.)), 0); g.s *= F(np.exp(-dt * (.10 + 2.1 * max(0, t - .5)))); t += dt; it += 1
        while len(fr) < 36 and t >= times[len(fr)]: e = np.clip((g.T * np.clip(1 + .30 * mix, .3, 1.9) - .10) / 1.35, 0, 1.5) ** 2.7 * F(glow); fr.append(shoot(g, e.astype(F), size, half, ce, .30, .17))
    return fr


def boom(N, size): return blast(N, size)
def boom2(N, size): return blast(N, size, seed=31, jets=18, reach=1.1, grow=2.1, churn=15., rise=1.7, half=1.24, ce=.66)
def hit(N, size):
    """a shell bursts on armour: long sharp fingers, over in a moment"""
    return blast(N, size, seed=14, jets=34, reach=1.5, grow=1.0, churn=18., cool=2.4, soot=.45, glow=.16, tend=.62, core=.13, z0=.42, half=1.05, ce=.62)


def muzzle(N, size, seed=9, v=8.5, L=.95, cool=9.):
    """burning gas leaves a barrel at the left edge: a ragged cone, and short lobes from the muzzle brake. Seen level, from the side"""
    g = Gas(N, N, seed); rs = np.random.RandomState(seed + 3); n, n2 = g.noise(.06 * N, .24 * N, seed + 6), g.noise(.020 * N, .075 * N, seed + 7); X = [np.ascontiguousarray(q) for q in np.broadcast_arrays(g.x + .84, g.y, g.z - 1.)]; s = np.clip(X[0] / L, 0, 1); q = np.sqrt(X[1] ** 2 + X[2] ** 2)
    R = .030 + .118 * s ** .62 * (1 - s) ** .60; B = np.clip(.5 - (q - R * (1 + (.12 + .60 * s) * n + (.10 + .52 * s) * n2)) * N / 3.5, 0, 1) * (X[0] > 0) * (X[0] < L) * np.clip(1.05 - .35 * s + (.25 + .65 * s) * n2 + .3 * (1 - q / (R + .01)), 0, 1.35); k = (B > 0) * N * v * np.clip(1 + .5 * n + .35 * n2, .1, 2.6)
    vr = k * .55 * (q / (R + .02)); V = [k * (.75 + .70 * s) * (1 - .55 * np.clip(q / (R + .02), 0, 1)), vr * X[1] / (q + .01), vr * X[2] / (q + .01)]
    for i in range(6):
        a = i * np.pi / 3 + rs.rand() * .5; d = np.array([-.28 + .25 * rs.rand(), np.cos(a), np.sin(a)]); d /= np.linalg.norm(d); l = rs.uniform(.12, .23); t, m = capsule(X, (.03, 0, 0), d, l); b = np.clip(.5 - (m - .028 * (1.1 - t / l * .6) * (1 + .6 * n2)) * N / 3.2, 0, 1); o = b * (b >= B * .6)
        V = [e * (1 - o) + o * c * v * N * (.3 + .9 * t / l) for e, c in zip(V, d)]; B = np.maximum(B, b * np.clip(.6 + .6 * n2, 0, 1.2))
    g.f, g.T, g.s = B.astype(F), (B * .8).astype(F), (B * .32).astype(F); g.u, g.v, g.w = [np.ascontiguousarray(e).astype(F) for e in V]; A, C = g.curl(.020 * N, .075 * N, seed + 16), g.curl(.05 * N, .18 * N, seed + 26); mix = n2 * .7 + n * .6; fr, t, dt, it, times = [], 0., 1 / 330., 0, [.004 + .26 * (i / 35) ** 1.35 for i in range(36)]
    while len(fr) < 36:
        g.f = np.maximum(g.f, 0); b = np.minimum(g.f, F(dt * 24) * (.3 + .7 * g.f) * (g.f > .002)).astype(F); g.f -= b; g.T += b * 2.9; g.s += b * F(.42) * np.clip(1.3 - .6 * mix, .3, 3); D = (b * np.clip(1 + .8 * mix, 0, 3) * F(.50 / dt)).astype(F)
        hot = np.minimum(g.T, 1.2) * F(dt * N); a1, a2 = F(30 * np.exp(-t * 9) + 3), F(18 * np.exp(-t * 7) + 2); sh = int(t * N * 1.5)
        for U, P, Q in zip((g.u, g.v, g.w), A, C): U += hot * a1 * np.roll(P, sh, 0) + hot * a2 * np.roll(Q, sh, 0)
        mix = g.move(mix.astype(F), dt); g.step(dt, .4, -.2, .4, D, 4.5)
        if it % 3 == 0: out = np.clip(1.15 - gaussian_filter(np.minimum(g.s * 2.2, 2.), 2.2 * N / 128, truncate=2.2) / .7, 0, 1).astype(F)
        g.T = np.maximum(g.T - F(dt * cool) * (.35 * g.T + .5 * np.minimum(g.T, 1.5) ** 2 + .12 + out * (2.2 - .7 * np.clip(mix, -1.5, 1.5)) * np.minimum(g.T, 1.)), 0); g.s *= F(np.exp(-dt * (1. + 9. * max(0, t - .10)))); t += dt; it += 1
        while len(fr) < 36 and t >= times[len(fr)]: e = np.clip((g.T * np.clip(1 + .30 * mix, .3, 1.9) - .10) / 1.3, 0, 1.6) ** 2.4 * F(.05); fr.append(shoot(g, e.astype(F), size, 1.0, 1.0, .24, .12, 0.))
    return fr


def dirt(N, size):
    """a shell hits the ground: dozens of thin fingers of earth shoot up, break into clods and fall back, dust rolls off along the ground.
    Not a gas: a cloud of clods on ballistic paths, drawn with the same light"""
    g = Gas(N, int(N * .92), 9); rs = np.random.RandomState(6); P, V, W, K = [], [], [], []
    for i in range(64):
        h, e, v, m = i * 2.39996 + rs.rand() * .9, np.radians(rs.uniform(48, 88) if i % 4 else rs.uniform(16, 42)), rs.uniform(1.8, 6.4) * (1. if i % 4 else .75), int(rs.uniform(1500, 5200)); d = np.array([np.cos(h) * np.cos(e), np.sin(h) * np.cos(e), np.sin(e)]); u = rs.rand(m, 1) ** .7
        P.append(rs.randn(m, 3) * .022); V.append((d + rs.randn(m, 3) * (.010 + .050 * (1 - u))) * v * (.10 + .90 * u)); W.append(np.full(m, .55) * (1.25 - u[:, 0]) * rs.uniform(.5, 1.6, m)); K.append(np.full(m, 3.4))
    m = 30000; h = rs.rand(m) * 6.283; v = rs.uniform(.6, 2.9, m) * (1 + .35 * np.sin(h * 7 + 2 * np.sin(h * 3))); P.append(np.stack([np.cos(h) * .07, np.sin(h) * .07, rs.rand(m) * .03], 1)); V.append(np.stack([np.cos(h) * v, np.sin(h) * v, rs.rand(m) ** 2 * 1.0], 1)); W.append(np.full(m, .20)); K.append(np.full(m, 5.2))
    P, V, W, K = np.concatenate(P), np.concatenate(V), np.concatenate(W), np.concatenate(K); w = g.noise(.03 * N, .14 * N, 77); fr = []; z = N / 96.
    for i in range(36):
        t = .010 + 1.5 * (i / 35) ** 1.55; k = K[:, None]; p = P + V * (1 - np.exp(-k * t)) / k; p[:, 2] -= 1.9 * (t / K - (1 - np.exp(-K * t)) / K ** 2); up = p[:, 2] > 0; p[:, 2] = np.where(up, p[:, 2], .015 * rs.rand(len(p)))
        q = np.clip(((p + [1, 1, 0]) * N / 2).astype(int), 0, [N - 1, N - 1, g.Z - 1]); a = np.bincount(np.ravel_multi_index(q.T, g.s.shape), W * np.where(up, 1, .30), g.s.size).reshape(g.s.shape).astype(F)
        a = .50 * gaussian_filter(a, (.30 + .28 * t) * z) + .42 * gaussian_filter(a, (.9 + 3.6 * t) * z); a *= np.clip(1 + (.5 + .6 * t) * np.roll(w, int(t * N * .1), 2), .05, 3) * z ** 3 * .95 * np.exp(-1.1 * t); g.s = np.minimum(a, 2.6).astype(F); fr.append(shoot(g, g.T, size, 1.02, .52, .36, .17))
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


# name: how it is made, cells across, pixels of one moment (the two big fireballs fill a good part of the screen)
FILMS = {'boom': (boom, 208, 256), 'boom2': (boom2, 208, 256), 'hit': (hit, 160, 170), 'muzzle': (muzzle, 144, 170), 'dirt': (dirt, 224, 170), 'fire': (fire, 192, 170), 'smoke': (smoke, 192, 170)}

if __name__ == '__main__':
    av = sys.argv[1:]; N = 0; sheet = None
    if '--n' in av: i = av.index('--n'); N = int(av[i + 1]); del av[i:i + 2]
    if '--sheet' in av: i = av.index('--sheet'); sheet = av[i + 1]; del av[i:i + 2]
    for k in av or FILMS:
        t = time.time(); f, n, size = FILMS[k]; finish(k, f(N or n, size), size, sheet); print(k, round(time.time() - t), 's', flush=True)
