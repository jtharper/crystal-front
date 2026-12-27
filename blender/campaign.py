"""The pictures of the campaign (tex/campaign/*.webp).
python blender/campaign.py [brandt] [sami] [kadlec] [lund] [echo] [front] [--draft] [--out DIR]      no name named = all
Characters: busts modelled as distance fields, meshed, and rendered in Cycles as if a camera stood in front of them.
front: the campaign map, a relief of the whole sector seen from above.
Characters are about a decimetre per unit: x to their left, y backwards, z up, the middle of the head at the origin."""
import math, os, sys, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); sys.path[:0] = [HERE]
av = sys.argv[1:]; DRAFT = '--draft' in av
OUT = av[av.index('--out') + 1] if '--out' in av else os.path.join(ROOT, 'tex', 'campaign')
SIZE = 460 if DRAFT else 900


# ---------------------------------------------------------------------------------------------------------------------
# distance fields. P: x, y, z arrays; every shape returns the distance to its surface, negative inside
def ln(*a): return np.sqrt(sum(q * q for q in a))
def ell(P, c, r):
    q = [(p - a) / b for p, a, b in zip(P, c, r)]; k = ln(*q); g = ln(*[a / b for a, b in zip(q, r)]); return k * (k - 1.) / np.maximum(g, 1e-6)
def box(P, c, h, r=.05):
    q = [np.abs(p - a) - b + r for p, a, b in zip(P, c, h)]; return ln(*[np.maximum(a, 0) for a in q]) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def cap(P, a, b, r0, r1=None):
    r1 = r0 if r1 is None else r1; a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(sum((p - u) * v for p, u, v in zip(P, a, d)) / (d @ d), 0, 1)
    return ln(*[p - u - t * v for p, u, v in zip(P, a, d)]) - r0 - (r1 - r0) * t
def cyl(P, a, b, r, e=.03):
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; t = sum((p - u) * v for p, u, v in zip(P, a, d)); q = ln(*[p - u - t * v for p, u, v in zip(P, a, d)])
    x, y = q - r + e, np.abs(t - L / 2) - L / 2 + e; return np.minimum(np.maximum(x, y), 0) + ln(np.maximum(x, 0), np.maximum(y, 0)) - e
def ring(P, c, R, r, ax=2, s=1.):
    """a torus around an axis; s flattens it across its second direction"""
    q = [p - a for p, a in zip(P, c)]; z = q.pop(ax); return ln(ln(q[0], q[1] / s) - R, z) - r
def tube(P, pts, r):
    d = None
    for a, b in zip(pts, pts[1:]): e = cap(P, a, b, r); d = e if d is None else np.minimum(d, e)
    return d
def U(*a): return np.minimum.reduce(a)
def I(*a): return np.maximum.reduce(a)
def su(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def cut(a, b, k=.0): return np.maximum(a, -b) if k == 0 else -su(-a, b, k)
def groove(d, g, w=.02, dep=.035):
    """a seam where the field g is zero, pressed into the skin of d"""
    return np.maximum(d, -np.maximum(np.abs(g) - w, np.abs(d) - dep))
def plate(d, region, t=.05, gap=.012):
    """an extra sheet lying on d inside a region"""
    return np.maximum(np.maximum(d - t, region), -(d + .06)) if gap is None else np.maximum(np.maximum(d - t, region), -(d + .04))
def rot(P, a, ax=2, o=(0, 0, 0)):
    a = math.radians(a); c, s = math.cos(a), math.sin(a); q = [p - u for p, u in zip(P, o)]; i, j = [(1, 2), (0, 2), (0, 1)][ax]; q[i], q[j] = c * q[i] + s * q[j], -s * q[i] + c * q[j]; return [p + u for p, u in zip(q, o)]
def rise(P, f=1., n=4, seed=0):
    """soft noise out of sines, for cloth"""
    r = np.random.default_rng(seed); o = 0
    for i in range(n): k = r.normal(size=3); k *= f * 1.7 ** i / np.linalg.norm(k); o = o + np.sin(P[0] * k[0] + P[1] * k[1] + P[2] * k[2] + r.uniform(0, 6.3) + (o if i else 0)) * .6 ** i
    return o


class Bust:
    def __init__(s, turn=0., tilt=0., sink=.42): s.parts, s.turn, s.tilt, s.sink = [], turn, tilt, sink       # sink: how deep the head sits between the shoulders
    def part(s, mat, lo, hi, fn, res=.022, head=False, mir=False):
        """mesh of fn inside the box lo..hi. head: turns with the head. mir: fn describes the side x > 0, both sides are made"""
        from skimage.measure import marching_cubes
        if DRAFT: res *= 1.7
        lo, hi = np.array(lo, float), np.array(hi, float); n = np.ceil((hi - lo) / res).astype(int) + 1
        P = list(np.meshgrid(*[lo[i] + np.arange(n[i], dtype=np.float32) * res for i in range(3)], indexing='ij')); P = [p.astype(np.float32) for p in P]
        if mir: P[0] = np.abs(P[0])
        d = np.asarray(fn(P), np.float32)
        for ax in range(3):                                     # closed at the borders of the box
            q = np.moveaxis(d, ax, 0); q[0] = np.maximum(q[0], res); q[-1] = np.maximum(q[-1], res)
        v, f, nr, _ = marching_cubes(d, 0., spacing=(res,) * 3); s.parts.append((mat, v + lo, f[:, ::-1], head))


# ---------------------------------------------------------------------------------------------------------------------
# pieces shared by several characters
def torso(P, w=2.35):
    d = ell(P, (0, .35, -4.4), (w, 1.25, 2.6)); d = su(d, cap(P, (-w + .55, .4, -2.75), (w - .55, .4, -2.75), .62), .7); return su(d, cap(P, (0, .3, -2.6), (0, .15, -1.2), .78, .66), .45)


def neck(B, mat='rubber'):
    B.part(mat, (-1, -.8, -2.5), (1, 1.2, -.7), lambda P: U(*[ring(P, (0, .2 - .05 * i * .3, -1.10 - .115 * i), .64 + .02 * i, .062, 2, .95) for i in range(12)], cyl(P, (0, .2, -2.6), (0, .2, -.8), .6)), .02)


def shoulders(B, mat, edge, x=2.32, steps=3, big=1.):
    """layered shoulder plates"""
    def f(P, k):
        q = rot(P, -20, 1, (x, .35, -2.75)); o = None
        for i in range(steps):
            e = ell(q, (x + .06 * i, .35, -2.72 - .36 * i), (.98 * big - .02 * i, 1.12 * big, .80 * big)); sh = np.maximum(np.abs(e + .05) - .05, -(q[2] + 2.80 + .36 * i)); sh = np.maximum(sh, (x - .95 - .0 * i) - q[0])
            rim = np.maximum(np.abs(e + .02) - .075, np.abs(q[2] + 2.76 + .36 * i) - .045); rim = np.maximum(rim, (x - .95) - q[0]); u = rim if k else sh; o = u if o is None else np.minimum(o, u)
        return o
    B.part(mat, (-x - 1.6, -1.2, -4.6), (x + 1.6, 1.9, -1.7), lambda P: f(P, 0), .026, mir=True); B.part(edge, (-x - 1.6, -1.2, -4.6), (x + 1.6, 1.9, -1.7), lambda P: f(P, 1), .024, mir=True)


def collar(P, lo=.95, hi=1.28, h=(-2.5, -1.15), gap=.42, y=.2, t=.05):
    """a stiff standing collar, open in front"""
    k = np.clip((P[2] - h[0]) / (h[1] - h[0]), 0, 1); R = lo + (hi - lo) * k; q = ln(P[0], (P[1] - y) * .95) - R; d = np.maximum(np.abs(q) - t, np.maximum(P[2] - h[1] + .22 * np.clip(-(P[1] - y), 0, 2) , h[0] - P[2]))
    return np.maximum(d, np.where(P[1] < y, gap * (1 + .8 * k) - np.abs(P[0]), -1.)) * .9


def vhead(P, big=1.):
    """the Vanguard helmet without its openings"""
    d = ell(P, (0, .14, .24), (1.10, 1.34, 1.20)); j = box(P, (0, -.42, -.74), (.70, .72, .48), .30); d = su(d, j, .42); ch = box(rot(P, -16, 0, (0, -1.05, -.80)), (0, -1.02, -.80), (.36, .24, .34), .12); return su(d, ch, .16)


def visor_band(P, z=.12, h=.27, drop=.34, wrap=1.05):
    """the field of a visor seen from the front: an angular band that dips at the nose"""
    x = np.abs(P[0]); top = P[2] - (z + h - .10 * x); bot = (z - h - drop * np.clip(1 - x / .55, 0, 1) + .10 * x) - P[2]; return np.maximum(np.maximum(top, bot), np.maximum(x - wrap, P[1] + .05)) * .9


def vhelmet(B, shell, trim, glass, glow, crest=True, seed=1):
    def sh(P):
        d = vhead(P); v = visor_band(P); d = cut(d, np.maximum(v, -(d + .17)), .02)
        d = groove(d, P[1] - .22 + .25 * P[2], .018, .05); d = groove(d, np.abs(P[0]) - .40, .014, .04) if crest else d
        d = groove(d, np.where(P[1] < .1, P[2] + .46 + .28 * np.abs(P[0]), 9.), .017, .05)
        for i in range(4): d = cut(d, box(rot([np.abs(P[0]), P[1], P[2]], 32, 2, (.62, -.95, -.8)), (.58, -1.0, -.66 - .12 * i), (.17, .22, .030), .02))
        return d
    B.part(shell, (-1.35, -1.6, -1.45), (1.35, 1.6, 1.6), sh, .0165, True)
    B.part(trim, (-1.3, -1.6, -.6), (1.3, .2, .8), lambda P: (lambda d, v: np.maximum(np.maximum(np.abs(v) - .035, np.abs(d - .005) - .045), P[1] + .08))(vhead(P), visor_band(P)), .0145, True)
    B.part(glass, (-1.2, -1.5, -.6), (1.2, .1, .8), lambda P: np.maximum(np.maximum(vhead(P) + .075, -(vhead(P) + .15)), visor_band(P) - .03), .016, True)
    if glow: B.part(glow, (-1.2, -1.6, -.2), (1.2, .1, .5), lambda P: np.maximum(np.maximum(np.abs(vhead(P) + .066) - .016, np.abs(P[2] - .13 + .06 * np.abs(P[0])) - .020), np.maximum(.16 - np.abs(P[0]), np.abs(P[0]) - .74)), .012, True)
    if crest: B.part(trim, (-.3, -1.6, .4), (.3, 1.6, 1.75), lambda P: np.maximum(np.maximum(np.abs(vhead(P) - .05) - .085, np.abs(P[0]) - .13 + .03 * (P[2] < .75)), .62 - P[2] - .55 * np.clip(P[1], 0, 9)), .017, True)
    # ear cups with an aerial
    B.part(trim, (-1.6, -.7, -.8), (1.6, .9, .6), lambda P: (lambda x: cut(U(cyl(x, (.95, .12, -.10), (1.26, .12, -.10), .40, .06), cyl(x, (1.2, .12, -.10), (1.34, .12, -.10), .25, .04)), cyl(x, (1.29, .12, -.10), (1.5, .12, -.10), .15)))([np.abs(P[0]), P[1], P[2]]), .017, True)
    B.part(shell, (-1.6, -.7, -.8), (1.6, .9, .6), lambda P: (lambda x: I(ring(x, (1.17, .12, -.10), .45, .085, 0), -(np.abs(x[1] - .12) - .10)))([np.abs(P[0]), P[1], P[2]]), .017, True)
    B.part(trim, (1.0, .1, -.2), (1.5, .8, 2.2), lambda P: U(cyl(P, (1.24, .34, .0), (1.24, .40, .55), .055), cyl(P, (1.24, .40, .5), (1.24, .56, 2.1), .020)), .012, True)


def pouches(B, mat, pts):
    for x, z, w, h in pts:
        y = -.85 - .28 * max(0, -3.0 - z) + .12 * abs(x)
        B.part(mat, (x - w - .1, y - .5, z - h - .1), (x + w + .1, y + .5, z + h + .15), lambda P: U(box(P, (x, y, z), (w, .20, h), .06), box(P, (x, y - .05, z + h * .55), (w + .03, .20, h * .45), .05), box(P, (x, y - .24, z + h * .25), (.05, .05, .09), .02)), .016)


# ---------------------------------------------------------------------------------------------------------------------
def brandt():
    B = Bust(-24, 3)
    B.part('coat', (-3.4, -1.5, -5.4), (3.4, 2.1, -1.2), lambda P: (lambda d: groove(d + .012 * rise(P, 1.6, 4, 3), P[0] - .10 - .03 * P[2], .018, .06))(torso(P, 2.45)), .026)
    neck(B, 'dark')
    B.part('coat', (-1.6, -1.6, -2.8), (1.6, 1.8, -.9), lambda P: collar(P, 1.02, 1.36, (-2.6, -1.30), .34, .2, .055), .018)
    B.part('gold', (-1.7, -1.7, -2.8), (1.7, 1.9, -.8), lambda P: (lambda d: np.maximum(np.abs(d) - .03, -(P[2] + 1.46 + .22 * np.clip(-(P[1] - .2), 0, 2))))(collar(P, 1.02, 1.36, (-2.6, -1.28), .32, .2, .07)), .017)
    # lapels, buttons, ribbons, cord
    B.part('blue', (-2.0, -1.7, -5.3), (2.0, .6, -1.9), lambda P: np.maximum(np.maximum(np.abs(torso(P, 2.45) - .05) - .045, np.abs(np.abs(P[0]) - .62 - .16 * (P[2] + 2.4)) - .30 - .05 * (P[2] + 2.6)), P[1] + .05), .02)
    B.part('gold', (-1.2, -1.7, -5.3), (1.2, 0, -2.2), lambda P: U(*[np.maximum(cyl(P, (s * .30, -1.6, -2.75 - .55 * i), (s * .30, -.4, -2.75 - .55 * i), .085, .03), np.abs(torso(P, 2.45) - .05) - .055) for s in (-1, 1) for i in range(5)]), .013)
    B.part('gold', (.7, -1.6, -3.9), (2.1, -.2, -3.0), lambda P: np.maximum(np.maximum(np.abs(torso(P, 2.45) - .075) - .05, box(P, (1.42, 0, -3.42), (.46, 3, .22), .02)), -U(*[box(P, (1.42 + i * .22 - .33, 0, -3.42 + j * .2 - .1), (.085, 3, .075), .01) for i in range(4) for j in range(2)])), .013)
    for n, (m, i, j) in enumerate([('red', 0, 0), ('white', 1, 0), ('blue', 2, 0), ('glowA', 3, 0), ('blue', 0, 1), ('gold', 1, 1), ('red', 2, 1), ('white', 3, 1)]):
        B.part(m, (.9 + i * .22, -1.7, -3.7 + j * .2), (1.3 + i * .22, -.2, -3.3 + j * .2), lambda P: np.maximum(np.abs(torso(P, 2.45) - .06) - .035, box(P, (1.42 + i * .22 - .33, 0, -3.42 + j * .2 - .1), (.085, 3, .075), .01)), .013)
    shoulders(B, 'steel', 'gold', 2.36, 3)
    c = [(-2.3 + .0 * i, -.6, -2.7) for i in range(1)]
    for k in range(3):
        pts = [(-2.35 + 1.75 * t, -.62 - .52 * math.sin(math.pi * min(1, t * 1.1)) - .10 * t, -2.75 - (1.15 + .32 * k) * math.sin(math.pi * t) ** .8 - .1 * t) for t in np.linspace(0, 1, 20)]
        B.part('cord', (-2.6, -1.7, -4.7), (-.3, .1, -2.4), lambda P: tube(P, pts, .055 + .012 * np.sin((P[0] + P[2]) * 42)), .017)
    vhelmet(B, 'navy', 'gold', 'glass', 'glowA')
    # the badge of rank on the brow
    B.part('gold', (-.4, -1.7, .4), (.4, -.6, 1.1), lambda P: np.maximum(np.abs(vhead(P) - .06) - .07, U(*[np.maximum(np.abs(P[2] - .62 - .13 * i - .55 * np.abs(P[0])) - .038, np.abs(P[0]) - .26 + .05 * i) for i in range(3)])), .012, True)
    return B


def sami():
    B = Bust(26, -5)
    B.part('canvas', (-3.4, -1.6, -5.4), (3.4, 2.1, -1.2), lambda P: torso(P, 2.2) + .030 * rise(P, 1.9, 5, 5), .026)
    # quilted scarf around the neck
    B.part('scarf', (-1.7, -1.7, -2.9), (1.7, 1.8, -1.0), lambda P: U(ring(P, (0, .18, -1.62), .92, .30, 2, .95), ring(P, (.06, .10, -2.02), 1.06, .32, 2, .92)) + .035 * rise(P, 3.4, 5, 8), .02)
    # hood lying on the back of the head, helmet, goggles, mask
    skull = lambda P: su(ell(P, (0, .14, .12), (.98, 1.14, 1.20)), box(P, (0, -.38, -.68), (.52, .56, .42), .30), .4)
    B.part('scarf', (-1.4, -1.4, -1.5), (1.4, 1.6, 1.2), lambda P: np.maximum(np.maximum(skull(P) - .10 + .018 * rise(P, 3.2, 4, 2), ell(P, (0, .14, .12), (3, 3, 3))), P[2] - .75), .019, True)
    hat = lambda P: ell(P, (0, .16, .48), (1.20, 1.34, 1.02))
    B.part('yellow', (-1.5, -1.9, .1), (1.5, 1.7, 1.75), lambda P: (lambda d: groove(groove(U(np.maximum(d, .34 - P[2]), np.maximum(np.maximum(ell(P, (0, .02, .40), (1.32, 1.72, .75)), np.abs(P[2] - .40 + .10 * np.clip(-P[1] - .9, 0, 9)) - .045), -(ell(P, (0, .16, .4), (1.0, 1.1, 2.)))), np.maximum(np.maximum(d - .07, np.abs(np.abs(P[0]) - .0) - .15), .5 - P[2]), np.maximum(np.maximum(d - .05, np.abs(np.abs(P[0]) - .46) - .06), .62 - P[2])), P[2] - .60, .012, .03), P[1] - .3, .0, .0))(hat(P)), .0165, True)
    # lamp on the helmet
    B.part('dark', (-.5, -2.0, .55), (.5, -.7, 1.3), lambda P: U(cut(cyl(P, (0, -1.0, .90), (0, -1.52, .86), .27, .04), cyl(P, (0, -1.44, .87), (0, -1.7, .86), .21)), box(P, (0, -1.0, .86), (.36, .16, .10), .04)), .014, True)
    B.part('lamp', (-.4, -1.7, .55), (.4, -1.2, 1.2), lambda P: ell(P, (0, -1.44, .87), (.205, .09, .205)), .014, True)
    # goggles: two round glasses in a rubber frame
    gx = lambda P: [np.abs(P[0]), P[1], P[2]]
    B.part('rubber', (-1.2, -1.6, -.5), (1.2, .2, .5), lambda P: cut(su(su(cyl(gx(P), (.42, -.7, .02), (.47, -1.16, .02), .40, .10), box(P, (0, -.95, .04), (.30, .14, .16), .10), .12), np.maximum(np.abs(skull(P) - .10) - .07, np.abs(P[2] - .06) - .12), .06), cyl(gx(P), (.46, -1.08, .02), (.50, -1.5, .02), .30)), .016, True)
    B.part('brass', (-1.2, -1.6, -.5), (1.2, -.6, .5), lambda P: (lambda q: cut(cyl(q, (.455, -1.02, .02), (.482, -1.26, .02), .37, .03), cyl(q, (.44, -.9, .02), (.50, -1.5, .02), .30)))(gx(P)), .0135, True)
    B.part('lens', (-1.2, -1.6, -.5), (1.2, -.6, .5), lambda P: (lambda q: np.maximum(ell(q, (.46, -1.06, .02), (.31, .14, .31)), -9.))(gx(P)), .0135, True)
    # breathing mask with two filters
    B.part('rubber', (-.9, -1.75, -1.35), (.9, -.2, .0), lambda P: (lambda d: groove(d, P[2] + .62 - .5 * np.abs(P[0]), .016, .04))(su(ell(P, (0, -.80, -.62), (.50, .52, .44)), cyl(P, (0, -1.0, -.62), (0, -1.42, -.68), .25, .05), .12)), .016, True)
    B.part('steel', (-.4, -1.8, -1.0), (.4, -1.2, -.3), lambda P: cut(cyl(P, (0, -1.36, -.67), (0, -1.50, -.69), .21, .03), U(*[box(P, (0, -1.5, -.69 + .085 * i), (.15, .10, .018), .01) for i in (-1, 0, 1)])), .012, True)
    B.part('dark', (-1.4, -1.7, -1.4), (1.4, -.3, -.3), lambda P: (lambda q: U(groove(cyl(q, (.42, -.95, -.78), (.80, -1.22, -.92), .30, .05), (q[0] - .62) * .8 - (q[1] + 1.08) * .55, .02, .05)))(gx(P)), .016, True)
    B.part('yellow', (-1.4, -1.7, -1.4), (1.4, -.3, -.3), lambda P: (lambda q: cut(cyl(q, (.77, -1.20, -.91), (.86, -1.265, -.945), .235, .03), cyl(q, (.80, -1.22, -.92), (1.2, -1.5, -1.07), .13)))(gx(P)), .013, True)
    # head set
    B.part('dark', (-1.6, -.6, -.7), (1.6, .9, .6), lambda P: (lambda q: cyl(q, (.92, .15, -.12), (1.22, .15, -.12), .36, .09))(gx(P)), .017, True)
    B.part('glowG', (-1.6, -.2, -.3), (1.6, .4, .2), lambda P: (lambda q: cyl(q, (1.2, .02, -.12), (1.235, .02, -.12), .045, .01))(gx(P)), .010, True)
    # straps, reflective bands, tools
    B.part('leather', (-2.4, -1.8, -5.4), (2.4, 2.0, -1.8), lambda P: np.maximum(np.abs(torso(P, 2.2) - .05) - .05, np.abs(np.abs(P[0]) - 1.18 + .05 * (P[2] + 2.5)) - .20), .02)
    B.part('steel', (-1.8, -1.7, -3.7), (1.8, -.2, -3.0), lambda P: np.maximum(np.abs(torso(P, 2.2) - .10) - .06, cut(box(gx(P), (1.12, 0, -3.35), (.27, 3, .20), .03), box(gx(P), (1.12, 0, -3.35), (.17, 3, .10), .02))), .013)
    B.part('reflect', (-3.0, -1.8, -4.6), (3.0, 1.9, -3.9), lambda P: np.maximum(np.abs(torso(P, 2.2) - .02) - .04, np.abs(P[2] + 4.22) - .15), .02)
    B.part('dark', (.4, -1.9, -4.1), (2.0, -.4, -2.2), lambda P: U(box(P, (.62, -1.02, -3.45), (.20, .14, .34), .05), cyl(P, (.52, -1.02, -3.2), (.52, -1.02, -2.45), .035), box(P, (.62, -1.16, -3.42), (.12, .03, .10), .01)), .014)
    B.part('glowG', (.4, -1.4, -3.6), (.9, -1.0, -3.2), lambda P: box(P, (.62, -1.19, -3.36), (.10, .015, .035), .005), .008)
    return B


def kadlec():
    B = Bust(-20, 6)
    B.part('leather', (-3.8, -1.7, -5.4), (3.8, 2.3, -1.2), lambda P: torso(P, 2.65) + .022 * rise(P, 1.7, 5, 11), .028)
    # a thick quilted collar
    B.part('hide', (-2.1, -2.0, -3.4), (2.1, 2.1, -1.2), lambda P: (lambda q, th: U(*[ring(q, (0, .30, -1.72 - .30 * i), 1.10 + .13 * i, .215, 2, .95) + .035 * np.abs(np.sin(th * 13)) ** .3 - .03 for i in range(3)]))(P, np.arctan2(P[0], .3 - P[1])) + .014 * rise(P, 3., 4, 1), .02)
    neck(B, 'dark')
    g = lambda P: [np.abs(P[0]), P[1], P[2]]
    base = lambda P: su(ell(P, (0, .14, .20), (1.10, 1.26, 1.24)), box(P, (0, -.40, -.62), (.72, .66, .62), .28), .3)
    B.part('leather', (-1.4, -1.5, -1.5), (1.4, 1.6, 1.6), lambda P: groove(base(P) + .008 * rise(P, 4., 3, 3), P[1] - .35, .02, .04), .02, True)
    # the welding mask: a folded plate standing off the face
    face = lambda P: su(I(cyl(P, (0, .10, -2.2), (0, .10, 1.4), 1.36, .1), P[1] + .18), box(P, (0, -.70, -.20), (.70, .84, 1.05), .16), .10)
    def mk(P):
        d = np.maximum(face(P), -(face(P) + .10)); q = g(P); taper = np.maximum(P[2] - .86 - .10 * q[0], -(P[2] + 1.28 - .45 * q[0])); d = np.maximum(d, taper); d = np.maximum(d, P[1] + .22)
        d = cut(d, box(P, (0, -1.4, .20), (.62, .9, .17), .05), .02); d = groove(d, q[0] - .80, .016, .05)
        for i in range(5): d = cut(d, box(q, (.0, -1.5, -.46 - .13 * i), (.40 - .04 * i, .6, .032), .02))
        return d
    B.part('red', (-1.6, -1.8, -1.5), (1.6, .1, 1.2), mk, .0165, True)
    B.part('steel', (-1.6, -1.9, -.4), (1.6, .1, .7), lambda P: np.maximum(np.maximum(np.abs(face(P) - .03) - .055, cut(box(P, (0, -1.4, .20), (.76, .9, .29), .06), box(P, (0, -1.4, .20), (.60, .95, .155), .05))), P[1] + .5), .014, True)
    B.part('amber', (-.8, -1.8, -.1), (.8, -.6, .5), lambda P: np.maximum(np.maximum(face(P) + .05, -(face(P) + .09)), box(P, (0, -1.4, .20), (.63, .9, .18), .03)), .014, True)
    B.part('steel', (-1.6, -1.9, -1.5), (1.6, .1, 1.2), lambda P: U(*[ell(g(P), (x, y, z), (.055, .055, .055)) for x, y, z in ((.66, -1.56, .70), (.66, -1.56, -.30), (.52, -1.56, -.98), (.0, -1.56, .72))]), .012, True)
    B.part('grille', (-.6, -1.7, -1.2), (.6, -.9, -.3), lambda P: np.maximum(np.maximum(face(P) + .12, -(face(P) + .16)), box(P, (0, -1.4, -.72), (.5, .9, .4), .03)), .016, True)
    # hinge of the mask, helmet of a miner, lamp
    B.part('steel', (-1.7, -.8, -.3), (1.7, .6, .7), lambda P: (lambda q: U(cyl(q, (1.0, -.10, .16), (1.45, -.10, .16), .23, .05), cyl(q, (1.4, -.10, .16), (1.54, -.10, .16), .13, .03)))(g(P)), .016, True)
    hat = lambda P: ell(P, (0, .18, .56), (1.32, 1.46, 1.05))
    B.part('iron', (-1.7, -1.9, .4), (1.7, 1.9, 1.8), lambda P: (lambda d: U(np.maximum(d, .62 - P[2]), np.maximum(np.maximum(ell(P, (0, .15, .62), (1.55, 1.72, .6)), np.abs(P[2] - .66) - .05), -ell(P, (0, .18, .6), (1.1, 1.2, 3.))), *[np.maximum(np.maximum(d - .06, np.abs(P[0] - .52 * i) - .055), .7 - P[2]) for i in (-1, 0, 1)]) + .006 * rise(P, 5, 3, 4))(hat(P)), .019, True)
    B.part('steel', (-.6, -2.1, .7), (.6, -.8, 1.6), lambda P: cut(U(cyl(P, (0, -1.0, 1.16), (0, -1.66, 1.10), .33, .05), ring(P, (0, -1.62, 1.10), .33, .05, 1), cyl(P, (-.5, -1.2, 1.12), (.5, -1.2, 1.12), .07)), cyl(P, (0, -1.5, 1.11), (0, -1.9, 1.09), .27)), .015, True)
    B.part('lampO', (-.5, -1.9, .7), (.5, -1.3, 1.5), lambda P: ell(P, (0, -1.52, 1.11), (.26, .10, .26)), .014, True)
    # one iron shoulder, chains, a gear on the chest
    shoulders(B, 'iron', 'red', 2.52, 2, 1.06)
    def ch(P, pts, r=.115, w=.042):
        o = None
        for i in range(len(pts) - 1):
            a, b = np.array(pts[i]), np.array(pts[i + 1]); c = (a + b) / 2; d = b - a; L = np.linalg.norm(d); d /= L; s = np.cross(d, (0, 1, 0)) if i % 2 == 0 else np.array((0., 1., 0.)); s /= np.linalg.norm(s)
            q = [p - u for p, u in zip(P, c)]; t = sum(p * u for p, u in zip(q, d)); h = sum(p * u for p, u in zip(q, s)); m = np.sqrt(np.maximum(0, sum(p * p for p in q) - t * t - h * h)); t = np.maximum(np.abs(t) - L * .32, 0); e = ln(ln(t, h) - r, m) - w; o = e if o is None else np.minimum(o, e)
        return o
    pts = [(-1.95 + 3.3 * t, -1.02 - .42 * math.sin(math.pi * t), -2.85 - 1.5 * math.sin(math.pi * t * .92)) for t in np.linspace(0, 1, 17)]
    B.part('steel', (-2.3, -1.9, -4.9), (1.7, -.4, -2.4), lambda P: ch(P, pts), .017)
    a = lambda P: np.arctan2(P[2] + 3.75, P[0] - 1.35)
    B.part('brass', (.7, -1.7, -4.5), (2.0, -.4, -3.0), lambda P: np.maximum(cut(ln(P[0] - 1.35, P[2] + 3.75) - .40 - .06 * np.clip(np.cos(a(P) * 10) * 3, -1, 1), ln(P[0] - 1.35, P[2] + 3.75) - .20), np.abs(torso(P, 2.65) - .09) - .06), .014)
    return B


def lund():
    B = Bust(18, 0)
    B.part('robe', (-3.4, -1.6, -5.4), (3.4, 2.1, -1.2), lambda P: torso(P, 2.15) + .05 * np.sin(np.arctan2(P[0], -P[1] + 1.) * 13 + .7 * rise(P, .9, 3, 2)) * np.clip((-2.4 - P[2]) / 1.5, 0, 1), .026)
    g = lambda P: [np.abs(P[0]), P[1], P[2]]
    # the hood
    def hd(P):
        d = su(ell(P, (0, .30, .20), (1.32, 1.46, 1.58)), cap(P, (0, .45, -1.3), (0, .55, -2.7), 1.30, 1.95), .8); d = su(d, cap(P, (0, -.35, 1.30), (0, .9, 1.35), .30, .55), .55)
        th = np.arctan2(P[0], .4 - P[1]); return d + .016 * rise(P, 1.3, 4, 6) + (.045 * np.abs(np.sin(3.1 * np.abs(th) + 1.5 * P[2] + .5 * rise(P, .7, 2, 9))) ** .5 - .03) * np.clip(1.6 - P[2], .3, 1.6)
    opening = lambda P: (lambda x, z: np.maximum(np.maximum(x - .96 + .10 * np.clip(z + .5, 0, 9) ** 2, .62 * x + .78 * (z - 1.42)), -(z + 1.75) - .25 * x))(np.abs(P[0]), P[2])
    B.part('robe', (-2.6, -1.9, -3.4), (2.6, 2.6, 2.3), lambda P: (lambda d: np.maximum(np.maximum(d, -(d + .09)), np.where(P[1] < .5, -opening(P), -1.)))(hd(P)), .022, True)
    B.part('gold', (-1.5, -2.0, -2.2), (1.5, .4, 2.0), lambda P: np.maximum(np.maximum(np.abs(hd(P) + .02) - .065, np.abs(opening(P) - .04) - .042), P[1] + .02), .015, True)
    # a smooth mask without eyes, split by a line of light
    m = lambda P: su(su(ell(P, (0, .10, .16), (.86, 1.04, 1.16)), box(P, (0, -.40, -.62), (.34, .46, .52), .30), .5), ell(P, (0, -.86, -.10), (.15, .22, .42)), .22)
    line = lambda P: np.where(P[2] > .1, np.abs(P[0]) - .0, 9.)
    def mk(P):
        d = m(P); d = groove(d, np.where(P[2] < .18, P[0], 9.), .010, .05); d = groove(d, np.where(P[2] > .1, np.abs(P[0]) * 1.9 + np.abs(P[2] - .62) - .40, 9.), .015, .06); d = groove(d, np.where(np.abs(P[0]) > .13, P[2] + .02 + .20 * np.abs(P[0]), 9.), .024, .08)
        return groove(d, np.where(P[2] < -.25, np.abs(P[0]) - .40 - .25 * (P[2] + .2), 9.), .012, .04)
    B.part('pearl', (-1.1, -1.4, -1.5), (1.1, 1.3, 1.5), mk, .0145, True)
    B.part('glowH', (-1.1, -1.4, -1.5), (1.1, 1.3, 1.5), lambda P: np.maximum(np.maximum(np.abs(m(P) + .045) - .018, P[1] + .1), U(np.where(P[2] > .1, np.abs(np.abs(P[0]) * 1.9 + np.abs(P[2] - .62) - .40) - .022, 9.), np.where(np.abs(P[0]) > .15, np.maximum(np.abs(P[2] + .02 + .20 * np.abs(P[0])) - .030, np.abs(P[0]) - .58), 9.))), .0115, True)
    neck(B, 'dark')
    # a crystal in a gold setting on a chain
    zc, yc = -3.02, -1.62
    B.part('gold', (-1.0, yc - .5, zc - .8), (1.0, yc + .6, zc + .7), lambda P: cut(np.maximum(np.abs(P[0]) * 1.25 + np.abs(P[2] - zc) - .52, np.abs(P[1] - yc - .06) - .07), np.abs(P[0]) * 1.25 + np.abs(P[2] - zc) - .37), .012)
    for sx in (-1, 1): B.part('cord', (-1.9, yc - .4, zc), (1.9, .9, -1.6), lambda P: tube(P, [(sx * (.12 + 1.05 * t), yc + .02 + 3.2 * t ** 2.1, zc + .44 + .95 * t ** 1.3) for t in np.linspace(0, 1, 12)], .042), .015)
    B.part('crystal', (-.5, yc - .5, zc - .7), (.5, yc + .4, zc + .7), lambda P: np.maximum(np.abs(P[0]) * 1.25 + np.abs(P[2] - zc) * .92 - .34, np.abs(P[1] - yc) + .55 * np.abs(P[0]) - .20), .012)
    return B


def echo():
    B = Bust(0, -4)
    B.part('white2', (-3.4, -1.5, -5.4), (3.4, 2.1, -1.2), lambda P: torso(P, 2.35), .026)
    neck(B, 'dark')
    # breastplate, straps
    B.part('white', (-2.4, -1.9, -5.4), (2.4, .4, -2.2), lambda P: (lambda d: groove(groove(np.maximum(np.maximum(np.abs(d - .10) - .09, P[1] + .2), np.maximum(np.abs(P[0]) - 1.45 + .35 * np.clip(P[2] + 3.4, 0, 2), P[2] + 2.55 - .25 * np.abs(P[0]))), P[0], .014, .3), P[2] + 3.7 - .30 * np.abs(P[0]), .018, .2))(torso(P, 2.35)), .018)
    shoulders(B, 'white', 'dark', 2.36, 3)
    B.part('dark', (-1.6, -1.6, -2.7), (1.6, 1.8, -1.0), lambda P: collar(P, .95, 1.25, (-2.6, -1.35), .55, .2, .07), .018)
    vhelmet(B, 'white', 'dark', 'void', 'glowW', seed=9)
    # crystal growing out of the armour
    r = np.random.default_rng(4)
    for i in range(26):
        k = i < 15; bx = (np.array((.80, -.05, .82)) if k else np.array((1.95, -.40, -2.45))) + r.normal(size=3) * ((.20, .26, .30) if k else (.42, .26, .10)); n = np.array((.75, -.25, .6)) if k else np.array((.25, -.35, .9)); n = n + r.normal(size=3) * .38; n /= np.linalg.norm(n); L = r.uniform(.25, .75) * (1. if k else 1.25); w = L * r.uniform(.13, .20); ph = r.uniform(0, 3)
        e1 = np.cross(n, (0, 0, 1)); e1 /= np.linalg.norm(e1); e2 = np.cross(n, e1)
        def cr(P):
            q = [p - a for p, a in zip(P, bx)]; t = sum(p * a for p, a in zip(q, n)); u = sum(p * a for p, a in zip(q, e1)); v = sum(p * a for p, a in zip(q, e2)); s = np.maximum.reduce([np.abs(u * math.cos(a + ph) + v * math.sin(a + ph)) for a in (0, math.pi / 3, 2 * math.pi / 3)]); return np.maximum(np.maximum(s - w, s * .9 + (t - L) * .55), -t - .3)
        lo = np.minimum(bx - n * .3, bx + n * L * 1.4) - w * 1.6; hi = np.maximum(bx - n * .3, bx + n * L * 1.4) + w * 1.6; B.part('crystal', lo, hi, cr, .014, k)
    return B


# ---------------------------------------------------------------------------------------------------------------------
def shade(B_, cfbake, bpy):
    """materials by name"""
    def new(name):
        m = bpy.data.materials.new(name); m.use_nodes = True; t = cfbake.NT(m.node_tree)
        for n in list(t.n): t.n.remove(n)
        p = t.new('ShaderNodeBsdfPrincipled'); t.l.new(p.outputs[0], t.new('ShaderNodeOutputMaterial').inputs[0]); return m, t, p

    def paint(name, col, wear=1., metal=(.42, .40, .37), rough=.42, met=0., dirt=1.):
        """painted metal: bare on the edges, scratched, dirty in the corners"""
        m, t, p = new(name); g = t.new('ShaderNodeNewGeometry'); P = t.new('ShaderNodeTexCoord').outputs['Object']; b = t.new('ShaderNodeBevel', {'Radius': .045}, samples=6).outputs[0]
        edge = t.math('SUBTRACT', 1., t.vec('DOT_PRODUCT', b, g.outputs['Normal'])); n1, n2, n3 = t.noise(P, 1.6, 5, .6), t.noise(P, 9., 6, .7), t.noise(t.vec('MULTIPLY', P, (3., 3., 40.)), 1.2, 4, .7)
        w = t.math('MULTIPLY', t.ramp(t.add(t.mul(edge, 5.), t.mul(t.sub(n2, .5), .9)), .22, .42), wear, clamp=True); sc = t.mul(t.ramp(n3, .67, .72), t.mul(t.ramp(n1, .5, .62), .55 * wear)); w = t.math('MAXIMUM', w, sc)
        ao = t.new('ShaderNodeAmbientOcclusion', {'Distance': .28}, samples=6).outputs['AO']; dr = t.mul(t.math('MULTIPLY', t.add(t.inv(t.ramp(ao, .35, .92)), t.mul(t.ramp(n1, .52, .75), .45)), .75, clamp=True), dirt)
        c = t.mix(t.ramp(n2, .3, .7), tuple(q * .86 for q in col), tuple(q * 1.1 for q in col)); c = t.mix(dr, c, tuple(q * .22 + .006 for q in col)); t.put(p.inputs['Base Color'], t.mix(w, c, metal)); t.put(p.inputs['Metallic'], t.mixf(w, met, 1.))
        t.put(p.inputs['Roughness'], t.add(t.mixf(w, rough, .30), t.add(t.mul(t.sub(n2, .5), .22), t.mul(dr, .28)))); t.put(p.inputs['Normal'], t.new('ShaderNodeBump', {'Strength': .25, 'Distance': .02, 'Height': t.add(n2, t.mul(w, -.6))}).outputs[0]); return m

    def cloth(name, col, col2=None, weave=70., bump=.5, sheen=.35, rough=.9):
        m, t, p = new(name); P = t.new('ShaderNodeTexCoord').outputs['Object']; x, y, z = t.sep(P)[:3]; w = t.mul(t.math('SINE', t.mul(t.add(x, t.mul(y, .5)), weave)), t.math('SINE', t.mul(z, weave))); n = t.noise(P, 2.2, 6, .65); f = t.noise(P, 26., 4, .7)
        c = t.mix(t.ramp(n, .32, .7), col, col2 or tuple(q * .55 for q in col)); ao = t.new('ShaderNodeAmbientOcclusion', {'Distance': .5}, samples=6).outputs['AO']; c = t.mix(t.inv(t.ramp(ao, .3, .9)), c, tuple(q * .25 for q in col)); t.put(p.inputs['Base Color'], t.mix(t.mul(t.ramp(f, .55, .8), .3), c, tuple(min(1, q * 1.8 + .02) for q in col)))
        p.inputs['Roughness'].default_value = rough; p.inputs['Sheen Weight'].default_value = sheen; t.put(p.inputs['Normal'], t.new('ShaderNodeBump', {'Strength': bump, 'Distance': .018, 'Height': t.add(w, t.mul(f, 1.6))}).outputs[0]); return m

    def glass(name, col, rough=.07, em=(0, 0, 0), e=0., metal=0.):
        m, t, p = new(name); P = t.new('ShaderNodeTexCoord').outputs['Object']; t.put(p.inputs['Base Color'], col); t.put(p.inputs['Roughness'], t.add(rough, t.mul(t.ramp(t.noise(P, 5., 6, .7), .52, .8), .22))); p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = 1.; p.inputs['Coat Roughness'].default_value = .03
        t.put(p.inputs['Emission Color'], em); p.inputs['Emission Strength'].default_value = e; return m

    def glow(name, col, e):
        m, t, p = new(name); t.put(p.inputs['Base Color'], (0, 0, 0)); t.put(p.inputs['Emission Color'], col); p.inputs['Emission Strength'].default_value = e; return m

    def crystal(name):
        m, t, p = new(name); P = t.new('ShaderNodeTexCoord').outputs['Object']; n = t.noise(P, 5., 5, .65); lw = t.new('ShaderNodeLayerWeight', {'Blend': .4}).outputs['Facing']; b = t.new('ShaderNodeBevel', {'Radius': .02}, samples=4).outputs[0]
        ed = t.ramp(t.sub(1., t.vec('DOT_PRODUCT', b, t.new('ShaderNodeNewGeometry').outputs['Normal'])), .01, .12); em = t.add(t.mul(t.ramp(n, .4, .75), .9), t.add(t.mul(ed, 1.6), t.mul(t.inv(lw), .35)))
        t.put(p.inputs['Base Color'], (.01, .16, .05)); p.inputs['Roughness'].default_value = .08; p.inputs['Coat Weight'].default_value = 1.; t.put(p.inputs['Emission Color'], t.mix(t.math('MULTIPLY', em, .4, clamp=True), (.02, .62, .10), (.45, 1., .42))); t.put(p.inputs['Emission Strength'], t.mul(em, 1.1)); return m

    return {
        'coat': lambda: cloth('coat', (.030, .040, .058), None, 150), 'canvas': lambda: cloth('canvas', (.205, .175, .105), (.13, .115, .07), 170, .45), 'scarf': lambda: cloth('scarf', (.055, .075, .062), None, 110, .6, .6), 'cord': lambda: cloth('cord', (.55, .36, .10), None, 30, .3, .5, .5),
        'leather': lambda: cloth('leather', (.050, .029, .018), (.090, .052, .030), 9, .35, .05, .52), 'hide': lambda: cloth('hide', (.17, .092, .042), (.085, .045, .022), 9, .35, .1, .46), 'robe': lambda: cloth('robe', (.020, .062, .048), (.012, .035, .030), 190, .25, .5, .8),
        'reflect': lambda: paint('reflect', (.62, .62, .56), .3, rough=.28, met=.5), 'dark': lambda: paint('dark', (.022, .024, .028), .55, (.20, .20, .20), .5), 'rubber': lambda: paint('rubber', (.018, .018, .019), .12, (.09, .09, .09), .62),
        'steel': lambda: paint('steel', (.15, .165, .185), .9, rough=.36, met=.85), 'iron': lambda: paint('iron', (.060, .052, .047), 1., (.33, .27, .22), .52, .6), 'gold': lambda: paint('gold', (.62, .39, .12), .5, (.95, .70, .34), .26, 1., .8), 'brass': lambda: paint('brass', (.40, .25, .09), .9, (.85, .62, .30), .32, 1.),
        'navy': lambda: paint('navy', (.035, .068, .125), .9, (.46, .47, .48), .34), 'blue': lambda: paint('blue', (.045, .115, .24), .25, rough=.5), 'red': lambda: paint('red', (.30, .030, .018), 1., (.40, .36, .32), .44), 'yellow': lambda: paint('yellow', (.66, .37, .030), .9, (.40, .38, .34), .42),
        'white': lambda: paint('white', (.66, .69, .70), .35, (.30, .32, .33), .30, 0., .75), 'white2': lambda: cloth('white2', (.34, .36, .37), (.24, .26, .27), 170, .35), 'pearl': lambda: paint('pearl', (.52, .56, .50), .10, (.8, .8, .7), .20, .15, .7), 'grille': lambda: glow('grille', (.02, .006, .002), 1.),
        'glass': lambda: glass('glass', (.010, .014, .020), .06), 'void': lambda: glass('void', (.004, .005, .006), .05), 'amber': lambda: glass('amber', (.05, .012, .002), .10, (1., .24, .03), .30), 'lens': lambda: glass('lens', (.02, .055, .045), .05, (.10, .9, .45), .05, .3),
        'glowA': lambda: glow('glowA', (1., .52, .12), 7.), 'glowG': lambda: glow('glowG', (.2, 1., .4), 9.), 'glowH': lambda: glow('glowH', (.12, 1., .45), 5.5), 'glowW': lambda: glow('glowW', (.62, .92, 1.), 13.), 'lamp': lambda: glow('lamp', (1., .93, .78), 16.), 'lampO': lambda: glow('lampO', (1., .62, .26), 11.), 'crystal': lambda: crystal('crystal')}


#      key light, its strength; light from behind left and right; background colours and what stands there
LOOK = {'brandt': dict(key=((1., .90, .78), 330), rimL=((.35, .62, 1.), 900), rimR=((1., .60, .25), 620), bg=(.010, .020, .036), screens=((.25, .55, 1.), (1., .55, .18)), kind='screens'),
        'sami': dict(key=((1., .93, .82), 380), rimL=((.40, 1., .55), 620), rimR=((1., .82, .50), 760), bg=(.016, .024, .018), screens=((.35, 1., .50), (1., .80, .40)), kind='lamps'),
        'kadlec': dict(key=((1., .72, .48), 360), rimL=((1., .30, .10), 1100), rimR=((1., .55, .20), 760), bg=(.030, .011, .005), screens=((1., .32, .08), (1., .60, .20)), kind='forge'),
        'lund': dict(key=((.78, 1., .86), 330), rimL=((.15, 1., .45), 900), rimR=((.45, .85, 1.), 520), bg=(.004, .024, .016), screens=((.12, 1., .42), (.20, .85, .65)), kind='crystals'),
        'echo': dict(key=((.75, .90, 1.), 300), rimL=((.70, .90, 1.), 1050), rimR=((.30, 1., .55), 560), bg=(.022, .030, .036), screens=((.75, .92, 1.), (.55, .80, 1.)), kind='snow')}


def portrait(name):
    import bpy
    from mathutils import Matrix, Vector
    from PIL import Image
    import cfart, cfbake
    t0 = time.time(); cfart.reset(); sc = cfbake.scene_setup(); D = bpy.data; link = bpy.context.collection.objects.link; L = LOOK[name]; B = globals()[name](); M = shade(B, cfbake, bpy); have = {}
    Tn = Matrix.Rotation(math.radians(B.turn), 4, 'Z'); Hd = Matrix.Translation((0, 0, -1.1 - B.sink)) @ Matrix.Rotation(math.radians(B.turn * -.45), 4, 'Z') @ Matrix.Rotation(math.radians(B.tilt), 4, 'X') @ Matrix.Translation((0, 0, 1.1))
    for i, (mat, v, f, head) in enumerate(B.parts):
        if mat not in have: have[mat] = M[mat]()
        me = D.meshes.new(mat); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
        me.materials.append(have[mat]); me.shade_smooth(); o = D.objects.new(mat, me); link(o); o.matrix_world = Tn @ (Hd if head else Matrix())
        mo = o.modifiers.new('s', 'SMOOTH'); mo.factor = .5; mo.iterations = 2
    print(name, 'model', round(time.time() - t0, 1), 's', flush=True)

    def light(pos, to, size, col, e):
        l = D.lights.new('l', 'AREA'); l.size = size; l.energy = e; l.color = col; o = D.objects.new('l', l); link(o); o.location = pos; o.rotation_euler = (Vector(pos) - Vector(to)).to_track_quat('Z', 'Y').to_euler(); o.visible_camera = False
    light((-4.5, -9., 4.5), (0, 0, -.6), 3.2, *L['key']); light((-7., 5.5, 3.5), (0, 0, -.8), 2.6, *L['rimL']); light((6.8, 5.0, 2.0), (0, 0, -1.), 2.6, *L['rimR']); light((5., -8., -2.), (0, 0, -1.5), 5., L['rimR'][0], 60)
    # the place behind them, far out of focus
    r = np.random.default_rng(sum(map(ord, name)))

    def lit(x, y, z, w, h, col, e, turn=0.):
        me = D.meshes.new('q'); me.from_pydata([(-w, 0, -h), (w, 0, -h), (w, 0, h), (-w, 0, h)], [], [(0, 1, 2, 3)]); m = D.materials.new('q'); m.use_nodes = True; t = cfbake.NT(m.node_tree)
        for n in list(t.n): t.n.remove(n)
        em = t.new('ShaderNodeEmission'); t.put(em.inputs[0], col); em.inputs[1].default_value = e; t.l.new(em.outputs[0], t.new('ShaderNodeOutputMaterial').inputs[0]); me.materials.append(m); o = D.objects.new('q', me); link(o); o.location = (x, y, z); o.rotation_euler = (0, turn, 0); o.visible_diffuse = o.visible_glossy = False
    a, b = L['screens']; k = L['kind']
    if k == 'screens':
        for i in range(9): x = -13 + 3.4 * i + r.uniform(-.4, .4); lit(x, 24, r.uniform(-1.5, 4.5), r.uniform(.9, 1.5), r.uniform(.6, 1.1), a if r.random() < .75 else b, r.uniform(.10, .55))
        for i in range(26): lit(r.uniform(-14, 14), 23, r.uniform(-6, 7), .10, .10, b if r.random() < .5 else a, r.uniform(2, 7))
    elif k == 'lamps':
        for i in range(5): lit(-11 + 5.4 * i, 26, 5.2 - .3 * i, .8, .16, b, 3.)
        for i in range(34): lit(r.uniform(-14, 14), 23, r.uniform(-6, 4), .10, .10, a if r.random() < .6 else b, r.uniform(2, 6))
    elif k == 'forge':
        lit(6.5, 28, -1.5, 2.6, 3.6, a, .9); lit(6.5, 27.9, -2.5, 1.4, 2.0, b, 2.2)
        for i in range(60): lit(r.normal(5, 5), r.uniform(14, 26), r.uniform(-7, 8), .05, .05, b, r.uniform(8, 30))
    elif k == 'crystals':
        for i in range(26): h = r.uniform(1., 5.5); lit(r.uniform(-13, 13), r.uniform(22, 30), -7 + h, r.uniform(.15, .45), h, a if r.random() < .7 else b, r.uniform(.10, .75), r.normal(0, .25))
    else:
        for i in range(90): q = r.uniform(.03, .07); lit(r.uniform(-9, 9), r.uniform(4, 22), r.uniform(-7, 8), q, q, a, r.uniform(1.5, 5))
        for i in range(3): lit(-7 + 7 * i, 30, -1.5, .34, .10, a, 9.)
    if not sc.world: sc.world = D.worlds.new('w')
    sc.world.use_nodes = True; bg = [n for n in sc.world.node_tree.nodes if n.bl_idname == 'ShaderNodeBackground'][0]; bg.inputs[0].default_value = (*L['bg'], 1); bg.inputs[1].default_value = 1.
    cam = D.cameras.new('c'); cam.lens = 85; cam.sensor_width = 36; co = D.objects.new('c', cam); link(co); sc.camera = co; co.location = (0, -13.0, -.45); co.rotation_euler = (Vector(co.location) - Vector((0, 0, -1.22))).to_track_quat('Z', 'Y').to_euler()
    cam.dof.use_dof = True; cam.dof.focus_distance = 11.8; cam.dof.aperture_fstop = .12
    c = sc.cycles; c.samples = 20 if DRAFT else 48; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 4; c.sample_clamp_indirect = 4.; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    q = sc.render; q.resolution_x = q.resolution_y = SIZE; q.resolution_percentage = 100; vt = sc.view_settings; vt.view_transform = 'Raw' if False else 'Standard'; q.image_settings.file_format = 'OPEN_EXR'; q.image_settings.color_depth = '32'; f = '/tmp/cf-camp-' + name + '.exr'; q.filepath = f; bpy.ops.render.render(write_still=True)
    im = D.images.load(f); w, h = im.size; A = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(A); A = A.reshape(h, w, 4)[::-1, :, :3]
    Image.fromarray(grade(A, L, r)).save(os.path.join(OUT, name + '.webp'), quality=86, method=6); print(name, round(time.time() - t0, 1), 's', flush=True)


def blur(A, s):
    """a wide blur, worked out on a smaller picture"""
    from scipy.ndimage import gaussian_filter, zoom
    k = max(1, int(s / 3)); h, w = A.shape[:2]; h2, w2 = h // k * k, w // k * k; q = A[:h2, :w2].reshape(h2 // k, k, w2 // k, k, -1).mean((1, 3)); q = np.stack([gaussian_filter(q[..., i], s / k) for i in range(q.shape[2])], -1); return np.stack([zoom(q[..., i], (h / q.shape[0], w / q.shape[1]), order=1) for i in range(q.shape[2])], -1)


def film(c):
    a = np.maximum(c, 0); return np.clip((a * (2.51 * a + .03)) / (a * (2.43 * a + .59) + .14), 0, 1)


def grade(A, L, r):
    """haze behind the light, glow, tone and grain"""
    h, w = A.shape[:2]; s = w / 900.; y, x = np.mgrid[0:h, 0:w] / float(h); lum = np.minimum(A, 14.)
    A = A + blur(np.maximum(lum - .9, 0), 5 * s) * .28 + blur(np.maximum(lum - .8, 0), 26 * s) * .14 + blur(np.maximum(lum - .8, 0), 90 * s) * .07
    A = A + np.array(L['rimL'][0]) * (.030 * np.exp(-(x ** 2 + (y - .15) ** 2) / .16))[..., None] + np.array(L['rimR'][0]) * (.022 * np.exp(-((x - 1.02) ** 2 + (y - .3) ** 2) / .12))[..., None]
    v = 1 - .50 * np.clip(np.hypot(x - .5, (y - .42) * .95) / .72, 0, 1) ** 2.6; c = film(A * 1.18 * v[..., None]) ** (1 / 2.2); g = c @ np.array([.3, .59, .11]); c = g[..., None] + (c - g[..., None]) * 1.06
    return (np.clip(c + r.normal(size=(h, w, 1)) * .010, 0, 1) * 255 + .5).astype(np.uint8)


# ---------------------------------------------------------------------------------------------------------------------
# the campaign map: the whole sector from above, at dusk. Places are parts of the width and height, the same as `pos` in js/missions.js
PLACES = {'valley': (.14, .60), 'cross': (.26, .79), 'delta': (.15, .33), 'frost': (.33, .17), 'act2': (.47, .69), 'act3': (.63, .33), 'rim': (.55, .49)}


def front():
    from numba import njit, prange
    from scipy.ndimage import gaussian_filter as gf, map_coordinates, zoom
    from PIL import Image
    t0 = time.time(); W, H = (840, 600) if DRAFT else (1680, 1200); k = W / 1680.; r = np.random.default_rng(7)

    def noise(f, n=6, g=.5, seed=0, ridge=False):
        q = np.random.default_rng(seed); o = np.zeros((H, W), np.float32); a = 1.; y, x = np.mgrid[0:H, 0:W].astype(np.float32) / W
        for i in range(n):
            m = max(4, int(f * 2 ** i) + 4); G = q.random((m, m), np.float32); v = map_coordinates(G, [y * f * 2 ** i + 1.5, x * f * 2 ** i + 1.5], order=3 if f * 2 ** i < 200 else 1, mode='wrap'); o += a * (1 - np.abs(v * 2 - 1) * 1.6 if ridge else v); a *= g
        return o / sum(g ** i for i in range(n))
    y, x = np.mgrid[0:H, 0:W].astype(np.float32); u, v = x / W, y / H; asp = W / H
    wx, wy = (noise(5, 4, .5, 1) - .5) * 90 * k, (noise(5, 4, .5, 2) - .5) * 90 * k; warp = lambda A: map_coordinates(A, [np.clip(y + wy, 0, H - 1), np.clip(x + wx, 0, W - 1)], order=1)
    hill = warp(noise(7, 7, .52, 3, True)); low = noise(3, 3, .5, 4); h = 150 * np.clip(hill, 0, 1) ** 1.7 * np.clip((low - .30) * 2.4, .14, 1) + 30 * low
    ds = lambda p: np.hypot((u - p[0]) * asp, v - p[1])                                                     # distance in heights of the picture
    for n_, p in PLACES.items():                                                                              # flat ground at the places people fight over
        if n_ != 'rim': f = np.exp(-(ds(p) / .062) ** 2); h = h * (1 - .82 * f) + 22 * f
    # the crater: a hole with a wall around it, and cracks running away from it
    d = ds(PLACES['rim']); th = np.arctan2(v - PLACES['rim'][1], (u - PLACES['rim'][0]) * asp); jag = (noise(14, 4, .55, 5) - .5) * .030; q = d + jag
    h = np.where(q < .062, h * .1 - 65 * (1 - (q / .062) ** 2), h) + 105 * np.exp(-((q - .078) / .020) ** 2) * (.75 + .25 * np.sin(th * 5 + 1)); h = h.astype(np.float32)

    @njit(fastmath=True)
    def rain(h, n, seed):
        """drops run downhill, cut the slopes and leave what they carry in the valleys"""
        np.random.seed(seed); H, W = h.shape
        for _ in range(n):
            x = np.random.random() * (W - 3) + 1; y = np.random.random() * (H - 3) + 1; dx = dy = 0.; vel = 1.; wat = 1.; sed = 0.
            for _ in range(44):
                i, j = int(x), int(y); a, b = x - i, y - j; p, q, s, t = h[j, i], h[j, i + 1], h[j + 1, i], h[j + 1, i + 1]; gx = (q - p) * (1 - b) + (t - s) * b; gy = (s - p) * (1 - a) + (t - q) * a; z = p * (1 - a) * (1 - b) + q * a * (1 - b) + s * (1 - a) * b + t * a * b
                dx = dx * .12 - gx * .88; dy = dy * .12 - gy * .88; l = math.sqrt(dx * dx + dy * dy)
                if l < 1e-5: break
                dx /= l; dy /= l; nx, ny = x + dx, y + dy
                if nx < 1 or ny < 1 or nx > W - 3 or ny > H - 3: break
                m, n_ = int(nx), int(ny); c, e = nx - m, ny - n_; z2 = h[n_, m] * (1 - c) * (1 - e) + h[n_, m + 1] * c * (1 - e) + h[n_ + 1, m] * (1 - c) * e + h[n_ + 1, m + 1] * c * e; dz = z2 - z; cp = max(-dz, .02) * vel * wat * 3.
                if sed > cp or dz > 0: g = min(dz, sed) if dz > 0 else (sed - cp) * .25; sed -= g
                else: g = -min((cp - sed) * .30, -dz); sed -= g
                h[j, i] += g * (1 - a) * (1 - b); h[j, i + 1] += g * a * (1 - b); h[j + 1, i] += g * (1 - a) * b; h[j + 1, i + 1] += g * a * b; vel = math.sqrt(max(0., vel * vel - dz * .6)) + .05; wat *= .975; x, y = nx, ny
        return h
    h = rain(h.astype(np.float64), int(W * H * .55), 3).astype(np.float32); h = gf(h, .7 * k)

    # rivers: from the ice in the north past the bridges and the outpost to the south, with an arm to the east
    def path(pts, n=500, wob=.012, seed=0):
        from scipy.interpolate import CubicSpline
        p = np.array(pts, float); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], n); c = CubicSpline(s, p)(t); q = np.random.default_rng(seed); f = q.uniform(20, 70, 4); g = q.uniform(0, 6, 4); w = sum(np.sin(t * a + b) for a, b in zip(f, g)) * wob / 2; e = np.gradient(c, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; return c + np.stack([-e[:, 1], e[:, 0]], -1) * w[:, None]

    def mask(c, width, soft=1.):
        from PIL import ImageDraw
        m = Image.new('L', (W * 2, H * 2)); q = ImageDraw.Draw(m); p = [(a * W * 2, b * H * 2) for a, b in c]; q.line(p, fill=255, width=max(1, int(width * 2 * k)), joint='curve'); return gf(np.asarray(m.resize((W, H), Image.LANCZOS), np.float32) / 255, soft * k)
    riv = [path([(.27, -.02), (.21, .10), (.185, .22), (.135, .30), (.155, .40), (.115, .50), (.165, .60), (.13, .72), (.17, .86), (.15, 1.02)], seed=1), path([(.135, .30), (.165, .335), (.175, .37), (.155, .40)], 200, .004, 2), path([(.185, .22), (.10, .20), (-.02, .24)], 300, .010, 3), path([(1.02, .70), (.90, .74), (.82, .69), (.76, .78), (.71, 1.02)], seed=4)]
    wat = np.maximum.reduce([mask(c, w) for c, w in zip(riv, (8.5, 6, 5, 8))]); bed = np.maximum.reduce([mask(c, 30, 12) for c in riv]); h = h * (1 - .8 * bed) + 9 * bed; h = np.where(wat > .4, 4., h).astype(np.float32)

    # light: a low sun in the north-west, with the shadows it throws
    @njit(parallel=True, fastmath=True)
    def shadow(h, sx, sy, sz, n):
        H, W = h.shape; o = np.ones((H, W), np.float32)
        for j in prange(H):
            for i in range(W):
                m = 1.
                for q in range(1, n):
                    a, b = i + sx * q * 1.5, j + sy * q * 1.5
                    if a < 0 or b < 0 or a >= W - 1 or b >= H - 1: break
                    m = min(m, 1. - (h[int(b), int(a)] - h[j, i] - sz * q * 1.5) / (2.2 + q * .10))
                o[j, i] = max(0., m)
        return o
    hz = h * .62 * k; gy, gx = np.gradient(hz); L = np.array((-.62, -.55, .56)); L /= np.linalg.norm(L); nl = (-gx * L[0] - gy * L[1] + L[2]) / np.sqrt(1 + gx * gx + gy * gy); l2 = math.hypot(L[0], L[1]); sh = shadow(hz.astype(np.float32), L[0] / l2, L[1] / l2, L[2] / l2, int(90 * k) + 10); sun = np.clip(nl, 0, 1) * sh
    ao = np.clip(.5 + (hz - gf(hz, 9 * k)) / (16 * k), 0, 1) * .6 + np.clip(.5 + (hz - gf(hz, 30 * k)) / (40 * k), 0, 1) * .4; slope = np.hypot(gx, gy)
    n1, n2, n3 = noise(18, 6, .6, 11), noise(90, 4, .6, 12), noise(6, 5, .5, 13); S = lambda a, lo, hi: (lambda t: t * t * (3 - 2 * t))(np.clip((a - lo) / (hi - lo), 0, 1)); mx = lambda a, b, t: a * (1 - t[..., None]) + np.asarray(b) * t[..., None]
    c = mx(np.broadcast_to(np.array((.115, .118, .062)), (H, W, 3)), (.185, .155, .090), S(n1, .38, .62)); c = mx(c, (.050, .072, .036), S(n3 + .3 * (n2 - .5), .50, .60) * (1 - S(slope, .25, .6))); c = mx(c, (.150, .128, .105), S(slope + .2 * (n2 - .5), .28, .62)); c *= (.72 + .56 * n2)[..., None]
    # fields around the places that are still lived in
    for n_ in ('valley', 'cross', 'delta'):
        p = PLACES[n_]; q = r.uniform(0, 3); a = (u - p[0]) * asp * math.cos(q) + (v - p[1]) * math.sin(q); b = -(u - p[0]) * asp * math.sin(q) + (v - p[1]) * math.cos(q); T = np.random.default_rng(5).random((64, 64)); i = np.floor(a * 70 + np.floor(b * 46) * .37).astype(int) % 64; j = np.floor(b * 46).astype(int) % 64; f = S(-ds(p) + (n1 - .5) * .12, -.105, -.075) * (1 - S(slope, .10, .2)) * (wat < .1); c = mx(c, np.stack([.13 + .13 * T[j, i], .13 + .09 * T[i, j], .055 + .03 * T[j, i]], -1), f * .72)
    snow = S(-v + .06 * np.abs(u - .4) + (n1 - .5) * .22 + (h - 60) / 700., -.27, -.17) * (1 - .75 * S(slope, .45, .95)); c = mx(c, (.60, .66, .74), snow); c = mx(c, (.016, .034, .042), np.clip(wat * 1.6, 0, 1) * (1 - .55 * snow))
    img = c * (sun[..., None] * np.array((1.50, 1.08, .74)) * .62 + (ao[..., None] ** 1.3) * np.array((.34, .54, .86)) * .30)
    # the crystal: thick near the crater, in the valleys and cracks farther out, single fields at the edge
    vein = 1 - np.abs(warp(noise(16, 5, .55, 21)) * 2 - 1); vein = S(vein, .80, .985); fine = noise(150, 3, .7, 22); Rr = .455 + (noise(3.4, 4, .5, 23) - .5) * .30; e = d / Rr; cov = S(1.02 - e, 0., .75); valley = 1 - S(h, 26, 88)
    dens = np.clip(vein * (1.25 - e) * S(1.06 - e, 0, .16) * (.35 + .9 * valley) + S(.36 - e + (n1 - .5) * .5, 0, .22) * .55 * valley, 0, 1); dens *= (.45 + 1.1 * fine); hole = S(.055 - q, 0, .02)
    kill = S(1.10 - e, 0, .5); img = mx(img, (.030, .046, .034), kill * .50 * (1 - .4 * snow)); em = dens ** 1.25 * 1.5 + S(q, .040, .056) * S(.070 - q, 0, .012) * 1.2 + hole * (.35 + .8 * S(noise(26, 4, .6, 9), .5, .72)); spark = (r.random((H, W)) > .9955) * dens * 6
    em = em + gf(spark, .8 * k) * 2.; g = np.array((.030, .60, .13)); img = img + em[..., None] * g * .60 + np.clip(em - .85, 0, 2)[..., None] * np.array((.30, .42, .26)); img = img + (gf(em, 9 * k) * .30 + gf(em, 34 * k) * .32)[..., None] * g * (.25 + .9 * np.clip(c / .15, 0, 1.6))
    # roads and the lights of the towns
    P_ = PLACES; lit = np.zeros((H, W), np.float32); warm = np.array((1., .62, .27))
    road = np.maximum.reduce([mask(path(a, 300, .003, i), 1.6, .5) for i, a in enumerate(([P_['frost'], (.26, .24), P_['delta'], (.17, .47), P_['valley'], (.19, .71), P_['cross'], (.24, 1.02)], [P_['cross'], (.16, .84), (-.02, .80)], [P_['delta'], (.06, .38), (-.02, .36)], [P_['valley'], (.06, .56), (-.02, .59)], [P_['cross'], (.36, .76), P_['act2']], [P_['frost'], (.36, .06), (.38, -.02)]))])
    img = mx(img, (.30, .25, .18), road * .5 * (1 - S(1.0 - e, 0, .2)))
    for (px, py), n_, s_ in [(P_['valley'], 70, .013), (P_['cross'], 170, .019), (P_['delta'], 60, .014), (P_['frost'], 90, .015), ((.045, .57), 130, .017), ((.05, .82), 90, .015), ((.05, .36), 60, .012), ((.30, .93), 60, .012), ((.93, .60), 150, .020), ((.86, .84), 90, .016), ((.95, .22), 70, .014), ((.80, .12), 50, .012)]:
        a = r.normal(size=(n_, 2)) * s_; a = np.round(a / .0042) * .0042; xx = np.clip((px + a[:, 0] / asp) * W, 1, W - 2).astype(int); yy = np.clip((py + a[:, 1]) * H, 1, H - 2).astype(int); np.maximum.at(lit, (yy, xx), r.uniform(.4, 1.6, n_).astype(np.float32))
    lit = gf(lit, .75 * k) * 3.4 * k ** 2 + gf(lit, 5 * k) * 3.2 * k * k + gf(lit, 16 * k) * 5 * k * k; img = img + lit[..., None] * warm
    # the line of the Front, held by the Vanguard from the ice to the southern hills
    fr = path([(.445, -.02), (.415, .10), (.375, .24), (.285, .36), (.262, .50), (.300, .62), (.375, .74), (.385, .88), (.42, 1.02)], 900, .006, 5); m = mask(fr, 4.2, .6); img = img + (m * 1.1 + gf(m, 6 * k) * .8 + gf(m, 20 * k) * .5)[..., None] * np.array((1., .34, .05))
    st = np.r_[0, np.cumsum(np.hypot(np.diff(fr[:, 0]) * asp, np.diff(fr[:, 1])))]; tk = np.zeros((H, W), np.float32)
    for s_ in np.arange(.01, st[-1], .021): i = min(len(fr) - 2, int(np.searchsorted(st, s_))); e_ = (fr[i + 1] - fr[i]) * (asp, 1); e_ /= np.linalg.norm(e_); n_ = np.array((e_[1], -e_[0])); tk = np.maximum(tk, mask([fr[i], fr[i] + n_ * (.0085 / asp, .0085)], 2.4, .45)) if s_ < 9 else tk
    img = img + tk[..., None] * np.array((1., .42, .08)) * .9
    # thin cloud and its shadow, dark borders
    cl = S(warp(noise(3.2, 7, .56, 31)), .55, .80) * .42 * S(np.abs(e - .2), .15, .8); img = img * (1 - .35 * np.roll(cl, (int(26 * k), int(30 * k)), (0, 1)))[..., None]; img = mx(img, (.30, .33, .37), cl * .55)
    vg = 1 - .45 * np.clip(np.hypot((u - .45) * 1.1, v - .5) / .75, 0, 1) ** 2.4; out = film(img * 1.15 * vg[..., None]) ** (1 / 2.2); out = np.clip(out + r.normal(size=(H, W, 1)) * .008, 0, 1); Image.fromarray((out * 255 + .5).astype(np.uint8)).save(os.path.join(OUT, 'front.webp'), quality=84, method=6); print('front', round(time.time() - t0, 1), 's', flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); names = [a for a in av if a in LOOK or a == 'front'] or [*LOOK, 'front']
    for n in names: front() if n == 'front' else portrait(n)
