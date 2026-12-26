"""Helix shapes: grown shells, ribs, tusks and light-filled crystals."""
import bmesh
from cfart import *


def _cr(a, b, c, d, t):
    return tuple(.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - s) * t * t + (3 * q - p - 3 * r + s) * t ** 3) for p, q, r, s in zip(a, b, c, d))


class Shell:
    """smooth hull through cross sections (x, half width, bottom z, top z[, y offset]); e = squareness (1 round, .6 boxy)
    pt(u, t) is a point on it: u 0..1 from first to last section, t in degrees (0 = right side y+, 90 = top)"""
    def __init__(s, a, secs, n=14, m=3, e=.85, mat='paint', cap=(1, 1), draw=True, **kw):
        s.a, s.S, s.e = a, [tuple(q) + (0.,) * (5 - len(q)) for q in secs], e
        if draw:
            k = (len(secs) - 1) * m
            a.loft([[s.pt(i / k, 360 * j / n) for j in range(n)] for i in range(k + 1)], mat, cap, smooth=70, **kw)

    def sec(s, u):
        k = len(s.S) - 1; f = min(max(u, 0), 1) * k; i = min(int(f), k - 1); g = lambda j: s.S[min(max(j, 0), k)]
        q = _cr(g(i - 1), g(i), g(i + 1), g(i + 2), f - i); return (q[0], max(q[1], .02), q[2], max(q[3], q[2] + .02), q[4])

    def pt(s, u, t, off=0.):
        x, w, z0, z1, y0 = s.sec(u); c, d = math.cos(R(t)), math.sin(R(t)); p = lambda v: math.copysign(abs(v) ** s.e, v)
        return Vector((x, y0 + (w + off) * p(c), (z0 + z1) / 2 + ((z1 - z0) / 2 + off) * p(d)))

    def ring(s, u, t0=0, t1=180, r=.35, mat='paint2', k=14, off=0., lean=0., **kw):
        """rib across the shell; lean shifts its middle along u"""
        s.a.pipe([s.pt(u + lean * math.sin(math.pi * i / k), lerp(t0, t1, i / k), off) for i in range(k + 1)], r, mat, n=6, **kw)

    def line(s, t, u0=0., u1=1., r=.3, mat='paint2', k=14, off=0., t1=None, r2=None, **kw):
        """rib along the shell"""
        s.a.pipe([s.pt(lerp(u0, u1, i / k), lerp(t, t if t1 is None else t1, i / k), off) for i in range(k + 1)], r, mat, n=6, r2=r2, **kw)

    def frame(s, u, t):
        """frame on the surface: x forward along the shell, z outward"""
        p, px, py = s.pt(u, t), s.pt(min(u + .02, 1), t), s.pt(u, t + 4)
        if u + .02 > 1: px = p * 2 - s.pt(u - .02, t)
        m = Art.on(p, px, py)
        c = s.pt(u, t, 1.) - p
        if m.to_3x3().col[2].dot(c) < 0: m = Art.on(p, px, p * 2 - py)
        return m

    def patch(s, u0, u1, t0, t1, th=.35, mat='team', k=5, j=4, taper=.0):
        """raised plate that follows the shell"""
        A = s.a; g = lambda i, q, o: s.pt(lerp(u0, u1, i / k), lerp(t0 + taper * i / k, t1 - taper * i / k, q / j), o); n = j + 1
        v = [g(i, q, th) for i in range(k + 1) for q in range(n)] + [g(i, q, -.3) for i in range(k + 1) for q in range(n)]; o = (k + 1) * n; f = []
        for i in range(k):
            for q in range(j): f.append((i * n + q, i * n + q + 1, (i + 1) * n + q + 1, (i + 1) * n + q))
        rim = [q for q in range(n)] + [i * n + j for i in range(1, k + 1)] + [k * n + q for q in range(j - 1, -1, -1)] + [i * n for i in range(k - 1, 0, -1)]
        for a, b in zip(rim, rim[1:] + rim[:1]): f.append((a, b, b + o, a + o))
        bm = bmesh.new(); bv = [bm.verts.new(p) for p in v]
        for q in f: bm.faces.new([bv[i] for i in q])
        for w in [w for w in bm.verts if not w.link_faces]: bm.verts.remove(w)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        bm.normal_update(); bm.faces.ensure_lookup_table(); fc = bm.faces[0]; q = s.sec(u0); cc = fc.calc_center_median() - Vector((q[0], q[4], (q[2] + q[3]) / 2))   # the first face is on the outside
        if fc.normal.dot(cc) < 0: bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
        return A.addbm(bm, mat, 0, smooth=50)

    def scute(s, u0, u1, mat='paint3', t0=6, t1=174, th=.6, bow=.04, rim='paint2', rr=.24, k=4, j=12, under=.14):
        """back plate like a beetle's: tucked under the one in front, standing proud at its bowed rear edge, which has a pale rim"""
        A = s.a; n = j + 1; g = lambda i, q, o: s.pt(lerp(u0, u1, i / k) - bow * math.sin(math.pi * q / j), lerp(t0, t1, q / j), o)
        rows = [[g(i, q, lerp(th, under, i / k)) for q in range(n)] + [g(i, q, -.3) for q in range(n - 1, -1, -1)] for i in range(k + 1)]
        A.loft(rows, mat, (1, 1), smooth=50)
        if rim: A.pipe([g(0, q, th - rr * .3) for q in range(n)], rr, rim, n=6)

    def scutes(s, edges, mats, **kw):
        """row of back plates from the rear to the front: edges = where they meet"""
        for u0, u1, m in zip(edges, edges[1:], mats): s.scute(u0, u1, m, **kw)

    def glow(s, u, t, r=.5, power=1., mat='glowT', sc=(1.6, 1, .6)):
        with s.a.frame(s.frame(u, t)): s.a.sph(r * 1.35, (0, 0, -r * .3), 'paint3', 10, sc=sc); s.a.sph(r, (0, 0, .05), mat, 10, sc=sc); s.a.light((0, 0, r + .5), mat, power, r)

    def seam(s, t, u0, u1, r=.22, power=.7, mat='glowT', k=12, t1=None):
        """glowing line along the shell"""
        s.line(t, u0, u1, r, mat, k=k, t1=t1)
        for i in range(max(1, int((u1 - u0) * 8))): u = lerp(u0, u1, (i + .5) / max(1, int((u1 - u0) * 8))); s.a.light(tuple(s.pt(u, t if t1 is None else lerp(t, t1, (u - u0) / (u1 - u0)), .9)), mat, power, .5)


def tusk(a, pts, r, r2=.08, mat='paint2', n=8, flat=1., k=4):
    """curved horn through the points"""
    P = [Vector(p) for p in pts]; q = []
    g = lambda i: tuple(P[i]) if 0 <= i < len(P) else tuple(P[0] * 2 - P[1]) if i < 0 else tuple(P[-1] * 2 - P[-2])
    for i in range(len(P) - 1): q += [Vector(_cr(g(i - 1), g(i), g(i + 1), g(i + 2), j / k)) for j in range(k)]
    a.pipe(q + [P[-1]], r, mat, n=n, r2=r2, flat=flat, smooth=70)


def gem(a, r, h, at=(0, 0, 0), rot=(0, 0, 0), mat='glowT', tip=.35, power=1., n=6, base='paint3'):
    """standing crystal: six-sided, pointed top"""
    with a.at(*at, *rot):
        a.lathe([(0, 0), (r * .7, 0), (r, h * .25), (r * .82, h * (1 - tip)), (0, h)], n, mat=mat, smooth=5)
        if base: a.torus(r * .98, r * .28, (0, 0, h * .12), base, 14, 6)
        if mat in ('glowT', 'glowV', 'glowG', 'glowB'):
            for i in range(3): b = R(120 * i + 30); a.light(((r + .7) * math.cos(b), (r + .7) * math.sin(b), h * .3), mat, power * .8, r * .7)


def hover_pad(a, x, y, z, r, power=1.):
    """lift field emitter under a hull"""
    with a.at(x, y, z):
        a.lathe([(r * .5, 1.6), (r, 1.2), (r * 1.08, .4), (r * .82, 0), (r * .7, .3), (0, .4)], 16, mat='paint3'); a.torus(r * .9, r * .13, (0, 0, .15), 'glowT', 18, 6); a.light((0, 0, -1), 'glowT', power, r * .7)
        for i in range(4): b = R(90 * i + 45); a.light((r * 1.5 * math.cos(b), r * 1.5 * math.sin(b), .1), 'glowT', power * .5, .5)
