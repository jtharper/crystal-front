"""Helix buildings: grown violet shells with pale ribs, curved tusks and crystals full of light."""
from cfart import *
from bkit import DEEP, inset, rect
from grown import *


class Dome(Shell):
    """upright shell: sections (height, radius x, radius y[, shift x, shift y]) from the ground up; pt(u, t) with t around the axis (270 = front)"""
    def __init__(s, a, secs, n=18, m=3, mat='paint', at=(0, 0), cap=(0, 1), draw=True, wave=0, **kw):
        s.a, s.at, s.wave, s.e = a, at, wave, 1.; s.S = [tuple(q) + (0.,) * (5 - len(q)) for q in secs]
        if draw:
            k = (len(secs) - 1) * m; a.loft([[s.pt(i / k, 360 * j / n) for j in range(n)] for i in range(k + 1)], mat, cap, smooth=70, **kw)

    def sec(s, u):
        k = len(s.S) - 1; f = min(max(u, 0), 1) * k; i = min(int(f), k - 1); g = lambda j: s.S[min(max(j, 0), k)]
        q = cr4(g(i - 1), g(i), g(i + 1), g(i + 2), f - i); return (q[0], max(q[1], .02), max(q[2], .02), q[3], q[4])

    def pt(s, u, t, off=0.):
        z, rx, ry, dx, dy = s.sec(u); w = 1 + s.wave * math.cos(R(t) * 6); return Vector((s.at[0] + dx + (rx * w + off) * math.cos(R(t)), s.at[1] + dy + (ry * w + off) * math.sin(R(t)), z))

    def frame(s, u, t):
        p, px, py = s.pt(u, t), s.pt(u, t + 4), s.pt(min(u + .03, 1), t)
        if u + .03 > 1: py = p * 2 - s.pt(u - .03, t)
        m = Art.on(p, px, py); c = s.pt(u, t, 1.) - p
        return m if m.to_3x3().col[2].dot(c) > 0 else Art.on(p, p * 2 - px, py)

    def patch(s, u0, u1, t0, t1, th=.5, mat='team', k=5, j=5, taper=0.):
        A = s.a; g = lambda i, q, o: s.pt(lerp(u0, u1, i / k), lerp(t0 + taper * i / k, t1 - taper * i / k, q / j), o); n = j + 1
        rows = [[g(i, q, th) for q in range(n)] + [g(i, q, -.4) for q in range(n - 1, -1, -1)] for i in range(k + 1)]
        return A.loft(rows, mat, (1, 1), smooth=50)

    def ribs(s, n, a0=0, u0=0., u1=1., r=.8, r2=None, mat='paint2', lean=0, k=14, off=0.):
        """upright ribs all around"""
        for i in range(n): b = a0 + 360 * i / n; s.a.pipe([s.pt(lerp(u0, u1, q / k), b + lean * q / k, off) for q in range(k + 1)], r, mat, n=6, r2=r2)

    def hoop(s, u, r=.6, mat='paint2', n=36, off=0.): s.a.pipe([s.pt(u, 360 * i / n, off) for i in range(n)], r, mat, n=6, closed=True)

    def band(s, u, r=.4, mat='glowT', power=1., k=8, n=36, off=0.):
        """glowing hoop"""
        s.hoop(u, r, mat, n, off); [s.a.light(tuple(s.pt(u, 360 * i / k, 1.8)), mat, power, 1.4) for i in range(k)]

    def eye(s, u, t, r=1.2, power=1.4, mat='glowT', sc=(1.5, 1, .55)):
        with s.a.frame(s.frame(u, t)): s.a.torus(r * 1.25, r * .28, mat='paint2', seg=18, n=6); s.a.sph(r, (0, 0, .1), mat, 12, sc=(1, 1, .6)); s.a.light((0, 0, r + 1), mat, power, r)


def cr4(a, b, c, d, t):
    from grown import _cr
    return _cr(a, b, c, d, t)


def root(a, at, h, r=2., rz=0, reach=8., mat='paint2', r2=.3, z0=DEEP):
    """root that curls out of a shell and into the ground; at = where it leaves the shell, local +x outward"""
    with a.at(at[0], at[1], 0, rz=rz): tusk(a, [(-2, 0, h * .8), (reach * .35, 0, h), (reach * .85, 0, h * .55), (reach, 0, z0)], r, r2, mat, k=5)


def thorn(a, at, h, r=1.4, rz=0, lean=4., mat='paint2', z0=DEEP, back=.0):
    """tall horn curving inward over the shell (local -x)"""
    with a.at(at[0], at[1], 0, rz=rz): tusk(a, [(0, 0, z0), (lean * .5, 0, h * .35), (lean * .35, 0, h * .72), (-lean * (.7 + back), 0, h)], r, .12, mat, k=5)


def maw(a, x, y, w, h, name=None, d=5., rx=0, glow='glowT', lip=1.3, mat='paint', petals=True):
    """mouth-like doorway: ribbed arch, dark throat with light inside and an iris curtain that opens upward"""
    arc = [(x + w / 2 * math.cos(R(t)), h * .52 + h * .48 * math.sin(R(t)) if t <= 180 else 0) for t in range(0, 181, 15)]; P = [(x + w / 2 * .92, DEEP)] + arc + [(x - w / 2 * .92, DEEP)]
    a.loft([[(x + (px - x) * k, y + dy, pz * k if pz > 0 else pz) for px, pz in P] for dy, k in ((d, 1.32), (d * .3, 1.30), (-.6, 1.16), (0.2, 1.0))], mat, (0, 0), smooth=60)
    a.pipe([(px, y - .6, pz) for px, pz in P], lip, 'paint2', n=8); a.prism([(px, pz) for px, pz in P], .3, (0, y + .9, 0), ax='y', mat='black')
    a.pipe([(x + (px - x) * .86, y + .2, pz * .88 if pz > 0 else pz) for px, pz in P], .3, glow, n=5, hi=True); [a.light((x + w * .36 * math.cos(R(t)), y - 1.4, h * .5 + h * .4 * math.sin(R(t))), glow, 1.1, 1.4) for t in (0, 45, 90, 135, 180)]
    if name:
        with a.part(name, x, y - .1, h * .97):
            n = 5
            for i in range(n): px = (i + .5) * w * .9 / n - w * .45; hh = h * (.96 if abs(px) < w * .2 else .84); a.hull([(px - w * .1, -.5, -hh), (px + w * .1, -.5, -hh), (px - w * .1, .3, -hh), (px + w * .1, .3, -hh), (px - w * .09, -.8, -hh * .5), (px + w * .09, -.8, -hh * .5), (px - w * .06, -.3, -(h * .96 - hh) - .3), (px + w * .06, -.3, -(h * .96 - hh) - .3)], 'paint3', ch=.12); a.pipe([(px, -.95, -hh * .96), (px, -1.1, -hh * .5), (px, -.6, -(h - hh) - 1)], .22, 'glowT' if i % 2 == 0 else 'paint2', n=5, hi=True)


def pool(a, x, y, r, z, n=26, h=6.4):
    """bed of crystals: tall in the middle, low at the rim"""
    a.cyl(r, .3, (x, y, z), 'cloth', seg=28, cap=(0, 1))
    for i in range(n):
        k = math.sqrt((i + .5) / n); b = R(137.5 * i); q = r * .9 * k; s = (1.15 - .6 * k) * (.8 + .4 * a.rng.random())
        with a.at(x + q * math.cos(b), y + q * math.sin(b), z - .4, ry=16 * k * math.cos(b), rx=-16 * k * math.sin(b), rz=40 * i): a.lathe([(r * .13 * s, 0), (r * .15 * s, h * s * .5), (0, h * s)], 6, mat='crystal', smooth=5)
    for i in range(12): b = R(30 * i); a.light((x + r * .84 * math.cos(b), y + r * .84 * math.sin(b), z + 3), 'glowG', 1.4, 2)


def power_h():
    """two crystal hearts in ribbed cups, joined by a grown body"""
    a = Art('power_h', 1024, ex=.8, zdust=6); a.fac = 'h'
    b = Dome(a, [(DEEP, 31, 25), (4, 30, 24), (9, 25, 19), (12.6, 16, 12), (14, 6, 5)], n=26, at=(0, 2), wave=.02); b.ribs(12, 15, .1, .86, .8, .5, lean=12); b.band(.3, .5, k=14)
    for i in (1, 2, 4, 5, 7, 10): b.patch(.26, .56, 15 + 30 * i + 8, 15 + 30 * i + 25, .5, 'team' if i in (2, 7, 10) else 'paint3', taper=2)
    for sx in (-1, 1):
        x, y = 14.4 * sx, 4; c = Dome(a, [(6, 13, 13), (11, 12.4, 12.4), (15, 9.4, 9.4), (18, 10, 10), (21.4, 11.6, 11.6)], n=20, at=(x, y), cap=(0, 0)); c.hoop(1., .9); c.band(.62, .5, k=8); c.ribs(8, 22, .05, 1, .6)
        a.cyl(10.6, .3, (x, y, 19.6), 'paint3', seg=24)
        for i in range(8): thorn(a, (x + 11.6 * math.cos(R(45 * i + 22)), y + 11.6 * math.sin(R(45 * i + 22))), 36 if i % 2 else 31, 1.25, 45 * i + 22, 4.6, z0=20)
        for i in range(5): q = R(72 * i + 20); gem(a, 1.6, 9, (x + 5.4 * math.cos(q), y + 5.4 * math.sin(q), 19), (-14 * math.sin(q), 14 * math.cos(q), 0), power=1.1)
        for i in range(8): q = R(45 * i); a.light((x + 9 * math.cos(q), y + 9 * math.sin(q), 22), 'glowT', 1.6, 2)
        with a.part('spin' if sx < 0 else 'fan', x, y, 30): a.lathe([(0, -9), (3.0, -3.4), (3.8, 1.6), (2.6, 6), (0, 10)], 6, mat='glowT', smooth=5)
    h = Dome(a, [(DEEP, 9.6, 8), (5, 9, 7.6), (10, 7, 6), (14, 4, 3.4), (16, 1.4, 1.2)], n=16, at=(0, -20)); h.ribs(6, 0, .1, .9, .55); maw(a, 0, -27.6, 6.4, 8, d=4, lip=.7); h.eye(.72, 270, 1.4); h.patch(.4, .66, 285, 330, .4); h.patch(.4, .66, 210, 255, .4)
    for sx in (-1, 1):
        for x, y, hh in ((19, -20, 9), (25.4, -16.4, 7)): gem(a, 1.6, hh, (x * sx, y, DEEP + 3), (8, 10 * sx, 0)); a.torus(2.4, .8, (x * sx, y, .4), 'paint', 14, 6)
        root(a, (26 * sx, 12), 9, 1.8, 20 if sx > 0 else 160, 8); root(a, (27 * sx, -4), 8, 1.6, -14 if sx > 0 else 194, 8); root(a, (18 * sx, 22), 9, 1.8, 60 if sx > 0 else 120, 7)
    a.point('steam1', (0, 4, 15))
    return a


def refinery_h():
    """feeding cradle for the harvester, digesting sac and a crystal basin"""
    a = Art('refinery_h', 1536, ex=.8, zdust=6); a.fac = 'h'
    # cradle: two long shell walls and arching ribs
    a.box(36, 47, .9, (-28, -8.6, -.6), 'paint3', ch=.2); a.box(23, 40, .2, (-28, -9, .3), 'cloth', ch=.05)
    with a.hi():
        for x in (-40.6, -15.4): a.pipe([(x + 1.2 * math.sin(k * .9), -31 + 4.3 * k, .5) for k in range(11)], .4, 'glowT', n=5)
        for k in range(8): a.pipe([(-39, -29 + 5 * k, .5), (-28, -27 + 5 * k, .55), (-17, -29 + 5 * k, .5)], .3, 'paint2', n=5, bend=3)
        a.grate(18, 11, (-28, 4, .5), 9, 5, 'paint2')
    for x in (-40.6, -15.4): [a.light((x, y, 1.8), 'glowT', .8, 1.1) for y in (-28, -19, -10, -1)]
    for x, s in ((-46.4, -1), (-9.6, 1)):
        w = Shell(a, [(-31.6, .8, -3, 3, 0), (-26, 2.8, -4, 10, 0), (-10, 3.4, -4, 14.6, 0), (6, 3.2, -4, 15, 0), (15, 2.4, -4, 12, 0)], n=12, draw=False)
        a.loft([[Vector((x + p.y, p.x, p.z)) for p in (w.pt(i / 12, 30 * j) for j in range(12))] for i in range(13)], 'paint', (1, 1), smooth=70); a.pipe([(x, y, z) for y, z in ((-30.6, 4.4), (-24, 10.6), (-10, 14.8), (5, 15.2))], .45, 'glowT', n=6, bend=5); [a.light((x, y, z + 1.6), 'glowT', .9, 1.2) for y, z in ((-25, 10.6), (-16, 13.6), (-6, 14.8), (3, 15.2))]
        for y, h in ((-27, 24), (-13, 33), (1, 34)):
            with a.at(x, y, 0, rz=0 if s > 0 else 180): tusk(a, [(2.4, 0, DEEP), (4.0, 0, 11), (1.4, 0, h * .72), (-6, 0, h), (-13.4, 0, h * .92)], 1.7, .25, k=5)
        a.sph(2.6, (x, -30.4, 4.6), 'paint2', 12); a.sph(1.7, (x, -32.0, 5.0), 'glowO', 10); a.light((x, -34.4, 5), 'glowO', 1, 1.4)
    f = Shell(a, [(-14, 1, 29.6, 31), (-9.4, 6, 27, 34.4), (0, 8.4, 26.4, 36.6), (8, 6, 27.4, 35), (13, 1.4, 29.6, 32)], n=14, draw=False)
    a.loft([[Vector((-28 + p.y, -6 + p.x, p.z)) for p in (f.pt(i / 12, 360 * j / 14) for j in range(14))] for i in range(13)], 'paint', (1, 1), smooth=70); a.box(6.4, 11, .7, (-28, -5.6, 36.3), 'team', ch=.3)
    for q in range(4): tusk(a, [(-28 + 3 * math.cos(R(90 * q + 45)), -6 + 3 * math.sin(R(90 * q + 45)), 28), (-28 + 5.4 * math.cos(R(90 * q + 45)), -6 + 5.4 * math.sin(R(90 * q + 45)), 24.4), (-28 + 1.2 * math.cos(R(90 * q + 45)), -6 + 1.2 * math.sin(R(90 * q + 45)), 20.8)], .8)
    a.sph(1.8, (-28, -6, 26.6), 'glowG', 10); a.light((-28, -6, 24), 'glowG', 1.4, 1.6)
    # digesting sac behind
    d = Shell(a, [(-49, 3, -4, 12, 22), (-43, 8.6, -4, 24, 22.4), (-28, 10.4, -4, 31.6, 22.6), (-12, 10, -4, 30, 22.6), (1, 6.4, -4, 21, 22.4), (6, 2, -4, 12, 22)], n=22, m=4)
    for u in (.16, .30, .44, .58, .72, .86): d.ring(u, -24, 204, 1.0, k=18, lean=.02)
    for u0, u1, m in ((.18, .28, 'paint3'), (.32, .42, 'team'), (.46, .56, 'team'), (.60, .70, 'paint3')): d.patch(u0, u1, 52, 88, .5, m); d.patch(u0, u1, 98, 134, .5, 'paint3')
    d.seam(-14, .14, .84, .55, 1.3); d.seam(194, .14, .84, .5, .8); [thorn(a, (x, 27), h, 1.3, 90, 5, z0=20) for x, h in ((-40, 38), (-28, 42), (-16, 40), (-5, 32))]
    # crystal basin
    vx, vy = 13.5, -9.5; v = Dome(a, [(DEEP, 18, 18), (3, 16.4, 16.4), (8, 13, 13), (14, 14, 14), (18.4, 16, 16)], n=26, at=(vx, vy), cap=(0, 0)); v.hoop(1., 1.2); a.lathe([(16.2, 18.4), (14.0, 18.9), (13.4, 15.4)], 26, (vx, vy, 0), mat='paint3'); pool(a, vx, vy, 13.4, 15.6); v.ribs(10, 18, .02, 1, .9); v.band(.52, .55, k=10)
    for i in range(10): v.patch(.66, .9, 18 + 36 * i + 8, 18 + 36 * i + 28, .4, 'team' if i % 2 else 'paint3')
    for i in range(10): thorn(a, (vx + 16 * math.cos(R(36 * i + 18)), vy + 16 * math.sin(R(36 * i + 18))), 27 if i % 2 else 31, 1.0, 36 * i + 18, 3.6, z0=17)
    a.point('vat', (vx, vy, 16)); tusk(a, [(13.5, 5, 10), (12, 10, 14), (6, 16, 16), (0, 21, 15)], 2.6, 2.2, 'paint'); [a.torus(2.8, .5, p, 'paint2', 14, 6, rot) for p, rot in (((12.6, 8.2, 12.6), (60, 0, 30)), ((8.6, 13.4, 15.4), (90, 0, 40)))]
    # hanging seed pod (store) and spiracles
    s = Dome(a, [(DEEP, 9.6, 9.6), (2, 8, 8), (8, 7.6, 7.6), (18, 10.4, 10.4), (27, 8, 8), (33, 3, 3), (37, .6, .6)], n=20, at=(37, 13)); s.ribs(8, 0, .05, .97, .8, .4, lean=30); s.band(.5, .5, k=8); [s.eye(.62, t, 1.5) for t in (250, 300)]; s.patch(.56, .72, 262, 288, .4); s.patch(.56, .72, 200, 238, .4); s.patch(.56, .72, 312, 340, .4); a.point('silo', (37, 13, 35))
    for x, y, h, r in ((13, 24.6, 42, 3.4), (22, 25.6, 34, 2.8)): c = Dome(a, [(DEEP, r * 1.9, r * 1.9), (h * .2, r * 1.15, r * 1.15), (h * .7, r * .8, r * .8), (h * .94, r * 1.15, r * 1.15), (h, r * 1.3, r * 1.3)], n=12, at=(x, y), cap=(0, 0)); c.ribs(5, 0, .05, 1, .55, lean=50); c.hoop(1., .5); a.cyl(r * 1.1, .2, (x, y, h - 1.4), 'glowG', seg=12); a.light((x, y - r * 1.6, h), 'glowG', .9, 1.2); a.light((x, y, h + 1), 'glowG', 1, 1.6)
    a.point('steam1', (13, 24.6, 43)); a.point('steam2', (22, 25.6, 35))
    p = Dome(a, [(DEEP, 10, 10), (4, 9.4, 9.4), (9, 7.4, 7.4), (13, 4, 4), (14.6, 1, 1)], n=16, at=(39, -18.6)); p.ribs(7, 12, .05, .95, .6); maw(a, 39, -28, 5.6, 7, d=3, lip=.6); p.eye(.66, 270, 1.2); p.patch(.4, .66, 290, 330, .4); p.patch(.4, .66, 206, 250, .4); tusk(a, [(37, -9, 6), (35.4, -4, 8), (35, 3, 7)], 1.8, 1.6, 'paint')
    for x, y, rz in ((47, -14, 0), (45, 14, 0), (46, 20, 20), (30, 27, 70), (-48, 22, 180)): root(a, (x - 3 * math.cos(R(rz)), y), 7, 1.6, rz, 5)
    return a


def barracks_h():
    """brood hall: ribbed carapace with two mouths"""
    a = Art('barracks_h', 1024, ex=.8, zdust=6); a.fac = 'h'
    b = Dome(a, [(DEEP, 31, 24), (6, 30, 23.4), (14, 26, 20), (21, 19, 14.4), (26, 9, 7), (27.4, 2, 2)], n=28, at=(0, 5), wave=.015); b.ribs(12, 0, .06, .92, .95, .5, lean=0)
    for i in range(12): b.patch(.32, .60, 30 * i + 6, 30 * i + 24, .5, 'team' if i in (1, 4, 7, 10) else 'paint3', taper=3)
    b.band(.24, .5, k=14); b.band(.72, .4, k=8)
    for i, x in enumerate((-12, 12)):
        s = Shell(a, [(-23, 4, -4, 14), (-20, 8.6, -4, 22), (-10, 9, -4, 25), (0, 6, -4, 24)], n=16, draw=False); a.loft([[Vector((x + p.y, p.x, p.z)) for p in (s.pt(k / 9, 360 * j / 16) for j in range(16))] for k in range(10)], 'paint', (0, 1), smooth=70)
        maw(a, x, -22.6, 11.4, 18, 'door' + (str(i) if i else ''), d=5, lip=1.1); a.pipe([(x + 7.6 * math.cos(R(t)), -14, 3 + 21.6 * max(0, math.sin(R(t)))) for t in range(0, 181, 15)], .9, 'paint2', n=6)
        with a.at(x, -20.6, 21.6, rx=62): a.sph(2.0, (0, 0, 1.4), 'glowT', 12, sc=(1.5, 1, .5)); a.torus(2.5, .5, (0, 0, 1.2), 'paint2', 18, 6); a.light((0, 0, 4), 'glowT', 1.5, 1.6)
        for sx in (-1, 1): tusk(a, [(x + 7.4 * sx, -22, DEEP), (x + 9.4 * sx, -25, 8), (x + 8 * sx, -26, 17), (x + 4.4 * sx, -24, 25.6)], 1.3, .12, k=5)
        a.box(11, 6.4, .5, (x, -27, -.2), 'paint3', ch=.15); a.pipe([(x - 5, -30, .3), (x, -30.8, .3), (x + 5, -30, .3)], .35, 'glowT', n=5, bend=2, hi=True); a.light((x, -31.6, 1), 'glowT', .8, 1.2)
    # crown: crystal in a claw
    a.torus(6.4, 1.1, (0, 5, 25.4), 'paint2', 26, 8); gem(a, 2.6, 13, (0, 5, 25), power=1.6)
    for i in range(5): thorn(a, (6.4 * math.cos(R(72 * i + 90)), 5 + 6.4 * math.sin(R(72 * i + 90))), 38, 1.1, 72 * i + 90, 3.4, z0=25)
    for i in (0, 1, 2, 3, 4, 5, 6): t = 30 * i; root(a, (28 * math.cos(R(t)), 5 + 21 * math.sin(R(t))), 9, 1.8, t, 7)
    for sx in (-1, 1): thorn(a, (27 * sx, -8), 25, 1.6, -30 if sx > 0 else 210, 5); gem(a, 1.3, 7, (27 * sx, -22, DEEP + 3), (10, 12 * sx, 0)); gem(a, .9, 5, (29.4 * sx, -19, DEEP + 3), (-6, 20 * sx, 0)); a.torus(2.8, .8, (27.8 * sx, -21, .4), 'paint', 14, 6)
    a.point('steam1', (17, 12, 22))
    return a


def factory_h():
    """forge womb: a long segmented carapace with a great iris door"""
    a = Art('factory_h', 1536, ex=.8, zdust=6); a.fac = 'h'
    s = Shell(a, [(-25, 24, -4, 27, 0), (-14, 31, -4, 34, 0), (4, 35, -4, 38, 0), (22, 32, -4, 34, 0), (36, 22, -4, 24, 0), (43, 8, -4, 11, 0)], n=26, m=4, draw=False)
    P = lambda u, t, o=0.: (lambda p: Vector((p.y, p.x, p.z)))(s.pt(u, t, o)); a.loft([[P(i / 20, 360 * j / 26) for j in range(26)] for i in range(21)], 'paint', (1, 1), smooth=70)
    for u in (.08, .24, .40, .56, .72, .88): a.pipe([P(u + .02 * math.sin(math.pi * i / 22), lerp(-20, 200, i / 22), .3) for i in range(23)], 1.4, 'paint2', n=8)
    def plate(u0, u1, t0, t1, m, th=.7): a.loft([[P(lerp(u0, u1, i / 5), lerp(t0, t1, q / 6), th) for q in range(7)] + [P(lerp(u0, u1, i / 5), lerp(t0, t1, q / 6), -.4) for q in range(6, -1, -1)] for i in range(6)], m, (1, 1), smooth=50)
    for k, (u0, u1) in enumerate(((.115, .21), (.275, .37), (.435, .53), (.595, .69), (.755, .85))):
        plate(u0, u1, 66, 114, 'team' if k in (0,) else 'paint3'); plate(u0, u1, 28, 58, 'team' if k in (1, 3) else 'paint3'); plate(u0, u1, 122, 152, 'team' if k in (1, 3) else 'paint3')
    for t in (62, 118): a.pipe([P(lerp(.1, .86, i / 16), t, .2) for i in range(17)], .55, 'glowT', n=6); [a.light(tuple(P(lerp(.12, .84, i / 9), t, 2)), 'glowT', 1.2, 1.4) for i in range(10)]
    for t in (4, 176): a.pipe([P(lerp(.1, .86, i / 16), t, .2) for i in range(17)], .5, 'glowT', n=6); [a.light(tuple(P(lerp(.12, .84, i / 9), t, 2)), 'glowT', 1.0, 1.4) for i in range(10)]
    # mouth: 34 wide, faces the front
    maw(a, 0, -25.4, 35, 27.4, 'door', d=7, lip=2.2)
    for sx in (-1, 1):
        tusk(a, [(20 * sx, -24, DEEP), (27 * sx, -31, 10), (25 * sx, -35, 24), (14 * sx, -31, 37)], 2.6, .2, k=6); tusk(a, [(12 * sx, -25, 27), (17 * sx, -30, 33), (12 * sx, -34, 40), (5 * sx, -30, 45)], 1.6, .15, k=5)
        a.sph(2.8, (22.6 * sx, -27.6, 19), 'glowO', 12); a.torus(3.0, .7, (22.6 * sx, -28.2, 19), 'paint2', 18, 6, (90, 0, 0)); a.light((22.6 * sx, -32, 19), 'glowO', 1.6, 2)
    with a.at(0, -26.4, 31, rx=58): a.sph(3.2, (0, 0, 1.4), 'glowT', 14, sc=(1.9, 1, .5)); a.torus(3.9, .8, (0, 0, 1.0), 'paint2', 22, 6); a.light((0, 0, 6), 'glowT', 2, 2.4)
    a.prism([(-26, 1.0), (-43, 0), (-45, DEEP), (-24, DEEP), (-24, 1.0)], 36, ax='x', mat='paint3')
    with a.hi():
        for x in (-16.4, 16.4): a.pipe([(x + .6 * math.sin(k), -26.4 - 1.65 * k, 1.05 - .097 * k) for k in range(11)], .45, 'glowT', n=5)
        for k in range(5): a.pipe([(-14, -28 - 3 * k, 1.0 - .17 * k), (0, -31 - 3 * k, .85 - .17 * k), (14, -28 - 3 * k, 1.0 - .17 * k)], .35, 'paint2', n=5, bend=4)
    for x in (-16.4, 16.4): [a.light((x, y, 2), 'glowT', .8, 1.1) for y in (-29, -35, -41)]
    # side sacs with vents
    for sx in (-1, 1):
        for y, r, h in ((-3, 9.4, 20), (15, 10.4, 24), (31, 7.6, 18)):
            c = Dome(a, [(DEEP, r, r), (h * .3, r * .98, r * .98), (h * .7, r * .74, r * .74), (h * .93, r * .34, r * .34), (h, r * .3, r * .3)], n=16, at=(37.6 * sx, y), cap=(0, 0)); c.ribs(6, 0, .05, .97, .7, lean=24); c.hoop(1., .5); a.cyl(r * .26, .2, (37.6 * sx, y, h - .8), 'glowT', seg=10); a.light((37.6 * sx, y, h + 1), 'glowT', 1, 1.4); c.eye(.5, 270, 1.3) if y == -3 else None; c.patch(.36, .6, 296 if sx > 0 else 200, 340 if sx > 0 else 244, .4, 'team' if y == 15 else 'paint3')
        root(a, (43 * sx, 6), 9, 2, 0 if sx > 0 else 180, 5); root(a, (43 * sx, 24), 9, 2, 0 if sx > 0 else 180, 5); thorn(a, (30 * sx, 23), 46, 2.0, 0 if sx > 0 else 180, 8, z0=14); thorn(a, (31 * sx, 5), 50, 2.2, 0 if sx > 0 else 180, 9, z0=16)
        gem(a, 1.8, 9, (31 * sx, -36, DEEP + 3), (8, 12 * sx, 0)); gem(a, 1.2, 6.4, (34.4 * sx, -33, DEEP + 3), (-8, 22 * sx, 0)); a.torus(3.6, 1.0, (32 * sx, -35, .4), 'paint', 16, 6)
    with a.part('fan', 0, 21, 36.4): a.cyl(1.6, 1.6, (0, 0, -.8), 'paint2', seg=12); [tusk(a, [(1, 0, 0), (4, 1.6, .4), (7.4, .6, .2)], .9, .2) or None for _ in (0,)]; [a.hull([(1.4 * math.cos(R(b)), 1.4 * math.sin(R(b)), 0), (7.4 * math.cos(R(b + 8)), 7.4 * math.sin(R(b + 8)), .2), (6.6 * math.cos(R(b + 26)), 6.6 * math.sin(R(b + 26)), .6), (2 * math.cos(R(b + 40)), 2 * math.sin(R(b + 40)), .5), (3 * math.cos(R(b + 14)), 3 * math.sin(R(b + 14)), .9)], 'paint2') for b in range(0, 360, 60)]
    a.lathe([(10, 33), (9.4, 36.4), (8.2, 37.6), (7.8, 35.4)], 24, (0, 21, 0), mat='paint2'); a.cyl(8, .2, (0, 21, 35), 'glowT', seg=24); [a.light((9 * math.cos(R(b)), 21 + 9 * math.sin(R(b)), 38.4), 'glowT', 1, 1.6) for b in range(0, 360, 60)]
    a.point('steam1', (37.6, 15, 25)); a.point('steam2', (-37.6, 15, 25)); a.point('steam3', (0, 21, 38))
    return a


def bulb(a, r=13.6, h=8, n=6, a0=0):
    """squat rooted base for a defence"""
    b = Dome(a, [(DEEP, r, r), (1.5, r * .97, r * .97), (h * .6, r * .8, r * .8), (h, r * .58, r * .58)], n=20); b.ribs(n, a0, .02, .98, .8, .6); b.band(.5, .4, k=n)
    for i in range(n): b.patch(.5, .84, a0 + 360 / n * (i + .22), a0 + 360 / n * (i + .78), .4, 'team' if i % 2 else 'paint3'); root(a, (r * .82 * math.cos(R(a0 + 360 / n * i)), r * .82 * math.sin(R(a0 + 360 / n * i))), 6.6, 1.4, a0 + 360 / n * i, 4.6)
    a.torus(r * .56, .9, (0, 0, h), 'paint2', 24, 8); return b


def turret_h():
    """prism cannon: two prongs feeding a rod of light"""
    a = Art('turret_h', 768, ex=.6, zdust=5); a.fac = 'h'; bulb(a, a0=30); a.shade(8, 8, (0, 0, 10))
    with a.part('turret', 0, 0, 9.6):
        s = Shell(a, [(-11.4, .8, 6, 9), (-8.6, 5.4, 2, 13), (-1, 8.0, -.6, 16.4), (6, 5.6, 4.4, 16.2), (9.4, 2.8, 8.6, 15.4)], n=18)
        for u in (.26, .46, .66): s.ring(u, -20, 200, .55, lean=.04)
        s.patch(.3, .42, 60, 120, .4, 'paint3'); s.glow(.56, 90, 1.1, 1.5); s.seam(90, .7, .95, .24)
        with a.sym():
            s.patch(.5, .63, 14, 62, .4); s.patch(.3, .43, 8, 50, .4); s.seam(-6, .2, .9, .3); s.glow(.86, 34, .9, 1.3); tusk(a, [(-6, 5.6, 12), (-11, 9, 15), (-12.6, 9, 22.6)], 1.0); tusk(a, [(-1, 6.8, 13), (-3.4, 11, 17), (-3.4, 10.6, 24)], .9)
            tusk(a, [(6.4, 2.8, 12.6), (11, 4.2, 13), (15.6, 2.6, 12.6), (18.4, .3, 12.4)], 1.1, .15)
        tusk(a, [(7, 0, 15.6), (11.6, 0, 17), (15.8, 0, 15), (18.4, 0, 12.8)], 1.0, .12); a.cx(.7, 9, (11.6, 0, 12.4), 'glowT', seg=8); [a.light((x, 0, 14), 'glowT', 1.4, 1.2) for x in (9, 12, 15)]; a.lathe([(3, -2), (3.4, 0), (2.4, 3), (1.4, 4.4)], 14, (7, 0, 12.4), (0, 90, 0), mat='paint3')
        gem(a, 1.3, 6, (-7.4, 0, 13.6), (0, -34, 0))
    return a


def guard_h():
    """watching stalk with a ring of eyes"""
    a = Art('guard_h', 768, ex=.6, zdust=5); a.fac = 'h'
    b = Dome(a, [(DEEP, 12.6, 12.6), (2, 11, 11), (6, 5.4, 5.4), (12, 4.0, 4.0), (16, 6.4, 6.4), (18, 7.4, 7.4)], n=18); b.ribs(6, 30, .02, .98, .8, .7, lean=36); b.band(.42, .4, k=6); [root(a, (9 * math.cos(R(60 * i)), 9 * math.sin(R(60 * i))), 5.6, 1.3, 60 * i, 5) for i in range(6)]
    a.torus(7.6, 1.0, (0, 0, 18), 'paint2', 26, 8); a.cyl(6.8, .3, (0, 0, 18), 'paint3', seg=22); [b.patch(.12, .3, 60 * i + 40, 60 * i + 80, .4, 'team' if i % 2 else 'paint3') for i in range(6)]
    for i in range(6): thorn(a, (8 * math.cos(R(60 * i + 30)), 8 * math.sin(R(60 * i + 30))), 23, .8, 60 * i + 30, -3, z0=16)
    with a.part('turret', 0, 0, 19.6):
        s = Shell(a, [(-7, .6, 2.6, 4.4), (-5, 4.2, .2, 7.2), (0, 5.6, -1, 9), (4, 3.8, 1, 8), (6.2, 1.6, 3, 6)], n=16); s.ring(.36, -10, 190, .4); s.ring(.62, -10, 190, .4); s.glow(.5, 90, .9, 1.3)
        with a.sym():
            s.patch(.40, .58, 12, 60, .35); s.glow(.82, 46, .8, 1.3); prong_h(a, 3.4, 13.4, 4.4, 2.2); tusk(a, [(-3, 3.8, 6.4), (-6.8, 6.8, 8.6), (-7.6, 7, 14)], .7)
        gem(a, .8, 3.8, (-4.4, 0, 6.8), (0, -30, 0))
    return a


def prong_h(a, x0, tip, z, y, r=.42):
    L = tip - x0
    with a.at(x0, y, z):
        a.cx(.34, L * .88, (L * .44, 0, 0), 'glowT', seg=8); [a.light((L * k, 0, 1), 'glowT', .9, .7) for k in (.4, .8)]
        for i in range(3):
            with a.at(0, 0, 0, rx=120 * i + 90): tusk(a, [(-1, 0, .7), (L * .3, 0, 1.5), (L * .72, 0, 1.0), (L, 0, .06)], r)


def missile_h():
    """urchin: a cradle of light lances"""
    a = Art('missile_h', 768, ex=.6, zdust=5); a.fac = 'h'; bulb(a, a0=0); a.shade(8, 8, (0, 0, 10))
    with a.part('turret', 0, 0, 9.6):
        s = Dome(a, [(-1, 6, 6), (2, 7, 7), (5, 5.6, 5.6), (6.6, 3, 3)], n=16); s.hoop(.4, .5)
        with a.at(0, 0, 9, ry=36):
            c = Dome(a, [(-5, 3, 3), (-2, 7.6, 8.4), (2, 8.6, 9.6), (4.4, 7.6, 8.6)], n=20, cap=(1, 1)); c.hoop(.98, .8); c.ribs(8, 22, .1, .98, .5); c.band(.6, .4, k=8); [c.patch(.45, .8, 45 * i + 28, 45 * i + 62, .4, 'team' if i % 2 else 'paint3') for i in range(8)]
            for x, y, h in ((0, 0, 9.4), (4.2, 0, 7.6), (-4.2, 0, 7.6), (2.1, 4.6, 8), (-2.1, 4.6, 8), (2.1, -4.6, 8), (-2.1, -4.6, 8)): gem(a, 1.35, h, (x, y, 3.6), power=1.0)
            for i in range(8): thorn(a, (8.4 * math.cos(R(45 * i + 22)), 9.4 * math.sin(R(45 * i + 22))), 12, .8, 45 * i + 22, 2.4, z0=2)
    return a


def yard_h():
    """seed yard: living floor, brood heart with a crystal crown and a long feeding arm"""
    a = Art('yard_h', 1536, ex=.8, zdust=5); a.fac = 'h'
    S = poly(24, 47, 7.5); S = [(max(-46, min(46, x * 1.12)), max(-46, min(46, y * 1.12))) for x, y in S]; a.frus([(x * 1.01, y * 1.01) for x, y in S], S, DEEP, 1.7, 'paint3', ch=.3); a.pipe([(x * .985, y * .985, 1.5) for x, y in S], 1.1, 'paint2', n=8, closed=True)
    with a.hi():
        for r in (34, 38.6): a.pipe([(r * math.cos(R(b)) * (1 + .03 * math.sin(R(b * 5))), r * math.sin(R(b)) * (1 + .03 * math.sin(R(b * 5))), 1.75) for b in range(0, 360, 8)], .35, 'glowT' if r > 36 else 'paint', n=5, closed=True)
        for b in range(0, 360, 20): a.pipe([(6 * math.cos(R(b)), 6 * math.sin(R(b)), 1.75), (24 * math.cos(R(b + 8)), 24 * math.sin(R(b + 8)), 1.8), (43 * math.cos(R(b + 4)), 43 * math.sin(R(b + 4)), 1.75)], .5, 'paint', n=6, bend=8, r2=.2)
    [a.light((38.6 * math.cos(R(b)), 38.6 * math.sin(R(b)), 3), 'glowT', .9, 1.4) for b in range(0, 360, 18)]; a.emblem(8.6, (14, -29, 1.8))
    h = Dome(a, [(1, 26, 24), (8, 25.4, 23.6), (17, 21, 19.4), (25, 14.6, 13.6), (30, 9, 8.4), (33, 7.4, 7)], n=30, at=(16, 17), wave=.012, cap=(0, 1)); h.ribs(12, 0, .03, 1, 1.2, .8)
    for i in range(12): h.patch(.24, .5, 30 * i + 6, 30 * i + 24, .6, 'team' if i in (1, 3, 5, 7, 8, 10) and i % 2 else 'paint3', taper=2); h.patch(.56, .78, 30 * i + 7, 30 * i + 23, .5, 'team' if i in (8, 9) else 'paint3', taper=2)
    h.band(.19, .6, k=16); h.band(.53, .55, k=12); h.hoop(1., 1.1); h.band(.93, .5, k=8)
    a.cyl(6.4, .3, (16, 17, 32.8), 'glowT', seg=20); gem(a, 3.4, 17, (16, 17, 31), power=2); [gem(a, 1.7, 9, (16 + 4.4 * math.cos(R(b)), 17 + 4.4 * math.sin(R(b)), 31), (-16 * math.sin(R(b)), 16 * math.cos(R(b)), 0)) for b in (30, 150, 270)]
    for i in range(6): thorn(a, (16 + 8 * math.cos(R(60 * i)), 17 + 8 * math.sin(R(60 * i))), 49, 1.6, 60 * i, 5, z0=30)
    maw(a, 16, -8.4, 13, 15, d=6, lip=1.4); [h.eye(.44, t, 1.7) for t in (242, 298)]
    for i in range(12):
        if i not in (8, 9, 10): root(a, (16 + 24 * math.cos(R(30 * i)), 17 + 22 * math.sin(R(30 * i))), 11, 2.4, 30 * i, 8, z0=1)
    # nursery pods on the left
    for x, y, r, hh in ((-31, 29, 10, 20), (-17, 35, 7.4, 16), (-37, 13, 7.4, 15)):
        c = Dome(a, [(1, r, r), (hh * .35, r * 1.02, r * 1.02), (hh * .7, r * .74, r * .74), (hh * .95, r * .3, r * .3), (hh, r * .24, r * .24)], n=18, at=(x, y), cap=(0, 0)); c.ribs(7, 10, .02, .98, .8, lean=26); c.hoop(1., .5); c.band(.42, .45, k=8); c.eye(.6, 275, 1.4); c.patch(.48, .7, 196, 246, .5, 'team' if r > 8 else 'paint3'); a.cyl(r * .22, .2, (x, y, hh - .6), 'glowT', seg=10); a.light((x, y, hh + 1), 'glowT', 1.1, 1.4)
    for i in range(6): t = 60 * i; root(a, (-31 + 9 * math.cos(R(t)), 29 + 9 * math.sin(R(t))), 7, 1.5, t, 5, z0=1)
    # feeding arm (turns like a crane)
    a.lathe([(10.4, 1), (9.6, 4), (7.2, 6.6), (6.6, 8.4), (0, 8.4)], 20, (-22, -20, 0), mat='paint', smooth=60); a.torus(8.4, .6, (-22, -20, 5.4), 'glowT', 26, 6); [a.light((-22 + 10 * math.cos(R(b)), -20 + 10 * math.sin(R(b)), 6), 'glowT', .9, 1.2) for b in range(0, 360, 60)]; [root(a, (-22 + 8 * math.cos(R(60 * i)), -20 + 8 * math.sin(R(60 * i))), 5.4, 1.4, 60 * i, 5, z0=1) for i in range(6)]
    with a.part('crane', -22, -20, 8.4):
        a.sph(6.4, (0, 0, 1.6), 'paint', 18, sc=(1.1, 1, .9)); tusk(a, [(-2, 0, 4), (3, 0, 14), (12, 0, 21.6), (21, 0, 20), (25, 0, 13)], 3.0, 1.2, 'paint', n=10, k=6)
        for x, z, r, t in ((1.4, 9.6, 3.2, 28), (6.4, 17.2, 2.8, 52), (13, 21.4, 2.4, 88), (19.4, 20.4, 2.0, 128)): a.torus(r, .55, (x, 0, z), 'paint2', 18, 6, (0, t, 0))
        for k in range(3): tusk(a, [(25 + 1.2 * math.cos(R(120 * k)), 1.2 * math.sin(R(120 * k)), 13.4), (25 + 3.6 * math.cos(R(120 * k)), 3.6 * math.sin(R(120 * k)), 9.6), (25 + 1.0 * math.cos(R(120 * k)), 1.0 * math.sin(R(120 * k)), 5.6)], .8)
        a.sph(1.7, (25, 0, 10.6), 'glowT', 12); a.light((25, 0, 7), 'glowT', 1.6, 1.4); a.sph(1.6, (3.6, -4.6, 4.6), 'glowT', 10); a.light((5, -7, 5), 'glowT', 1.2, 1.2); tusk(a, [(-4, 0, 5), (-9, 0, 8), (-10, 0, 14)], 1.2)
    for x, y, hh, r in ((39, -36, 10, 2.2), (35.4, -39, 7, 1.6), (41.6, -31.6, 6, 1.4), (-40, -38, 9, 2.0), (-36.4, -41, 6, 1.4)): gem(a, r, hh, (x, y, 1), ((y + 36) * 3, (x - (38 if x > 0 else -38)) * 4, 0))
    a.torus(5.4, 1.2, (38.4, -36, 1.8), 'paint', 18, 6); a.torus(4.4, 1.1, (-38.6, -39.4, 1.8), 'paint', 18, 6); a.point('steam1', (-31, 29, 21)); a.point('steam2', (-17, 35, 17))
    return a


def tech_h():
    """mind spire: twisting tower with a floating crystal ring over a field of nodes"""
    a = Art('tech_h', 1536, ex=.8, zdust=6); a.fac = 'h'
    b = Dome(a, [(DEEP, 44, 40), (4, 43, 39), (8, 36, 33), (11, 25, 23), (12, 14, 13)], n=34, at=(0, 2), wave=.02); b.ribs(18, 5, .04, .9, 1.2, .8, lean=10); b.band(.34, .6, k=20); b.band(.7, .5, k=14)
    for i in range(18): b.patch(.42, .62, 5 + 20 * i + 8, 5 + 20 * i + 19, .5, 'team' if i % 4 == 1 else 'paint3')
    t = Dome(a, [(8, 17, 17), (14, 12, 12), (24, 8.4, 8.4), (36, 6.8, 6.8), (45, 8.4, 8.4), (49, 10, 10)], n=22, at=(0, 6), cap=(0, 0)); t.ribs(7, 0, .02, 1, 1.4, 1.1, lean=110, k=24); t.hoop(1., 1.2); t.band(.98, .5, k=8, off=-1.6); a.cyl(9.4, .3, (0, 6, 48), 'glowT', seg=22)
    for k in range(3): [t.patch(.16 + .2 * k, .30 + .2 * k, 360 / 7 * i + 110 * (.23 + .2 * k) + 14, 360 / 7 * i + 110 * (.23 + .2 * k) + 40, .4, 'team' if (i + k) % 3 == 0 else 'paint3') for i in range(7)]
    [a.light((14 * math.cos(R(q)), 6 + 14 * math.sin(R(q)), z), 'glowT', 1.2, 2.4) for q in range(0, 360, 60) for z in (18, 32)]; [t.eye(.3, q, 1.8, 1.8) for q in (240, 270, 300)]
    for i in range(7): thorn(a, (10 * math.cos(R(360 / 7 * i)), 6 + 10 * math.sin(R(360 / 7 * i))), 66, 1.8, 360 / 7 * i, 5.4, z0=47)
    with a.part('spin', 0, 6, 56):
        a.lathe([(0, -7), (3.6, -2.4), (4.4, 1.2), (3, 5), (0, 9)], 6, mat='glowT', smooth=5)
        for i in range(6): q = R(60 * i); a.lathe([(0, -3), (1.1, -1), (1.3, .7), (0, 3.6)], 5, (13.4 * math.cos(q), 13.4 * math.sin(q), 1.4 * (-1) ** i), mat='glowT', smooth=5)
        a.torus(13.4, .5, (0, 0, 0), 'paint2', 40, 6)
    # nodes
    for x, y, r, h in ((-28, -18, 9.6, 21), (28, -18, 9.6, 21), (-32, 14, 8, 25), (32, 14, 8, 25), (-19, 32, 6.4, 18), (19, 32, 6.4, 18)):
        c = Dome(a, [(3, r * 1.1, r * 1.1), (h * .3, r, r), (h * .55, r * .8, r * .8), (h * .75, r * .86, r * .86)], n=18, at=(x, y), cap=(0, 0)); c.ribs(8, 0, .05, 1, .7); c.hoop(1., .7); c.band(.5, .45, k=8); a.sph(r * .74, (x, y, h * .76), 'glowT', 18, sc=(1, 1, .8)); [a.light((x + r * math.cos(R(q)), y + r * math.sin(R(q)), h * .9), 'glowT', 1.2, 1.8) for q in range(0, 360, 60)]
        for i in range(4): thorn(a, (x + r * .86 * math.cos(R(90 * i + 45)), y + r * .86 * math.sin(R(90 * i + 45))), h * 1.3, 1.0, 90 * i + 45, 3.4, z0=h * .7)
        tusk(a, [(x * .82, y * .82 + 1, 9), (x * .6, y * .6 + 2, 13), (x * .36, y * .36 + 4, 13)], 1.5, 1.2, 'paint')
    maw(a, 0, -36, 11, 13, d=7, lip=1.3); a.box(12, 6, .5, (0, -40.4, -.2), 'paint3', ch=.15); [tusk(a, [(8 * s, -34, DEEP), (11 * s, -39, 8), (9 * s, -41, 16), (4 * s, -38, 23)], 1.5, .12, k=5) for s in (-1, 1)]
    for i in range(12): q = 30 * i; root(a, (40 * math.cos(R(q)), 2 + 36 * math.sin(R(q))), 7, 2, q, 6) if i not in (9,) else None
    a.point('steam1', (0, 6, 50))
    return a


def shrine_h():
    """hollow of thorns around a floating heart crystal"""
    a = Art('shrine_h', 1024, ex=.8, zdust=6); a.fac = 'h'
    b = Dome(a, [(DEEP, 32, 32), (4, 31, 31), (8, 24, 24), (10.4, 18, 18), (9, 14, 14), (8, 12.6, 12.6)], n=30, wave=.02, cap=(0, 0)); b.ribs(12, 15, .04, .7, 1.1, .8); b.band(.3, .5, k=14); b.hoop(.62, .8); [b.patch(.34, .56, 30 * i + 21, 30 * i + 39, .5, 'team' if i % 3 == 0 else 'paint3') for i in range(12)]
    pool(a, 0, 0, 13, 8.4, n=22, h=5.4)
    for i in range(8):
        q = 45 * i + 22.5; h = 53 if i % 2 else 43; c, s = math.cos(R(q)), math.sin(R(q))
        with a.at(20 * c, 20 * s, 0, rz=q): tusk(a, [(0, 0, 5), (6, 0, h * .34), (4.4, 0, h * .68), (-6, 0, h * .94), (-13, 0, h)], 2.7, .2, 'paint2' if i % 2 else 'paint', n=10, k=6); a.pipe([(-2.6, 0, 9), (3.4, 0, h * .34), (2.4, 0, h * .62)], .45, 'glowG', n=6, bend=5); a.light((-3, 0, 14), 'glowG', 1.4, 1.8); a.light((1, 0, h * .5), 'glowG', 1.2, 1.6)
    with a.part('spin', 0, 0, 30): a.lathe([(0, -11), (4.2, -4), (5.4, 1.4), (3.8, 7), (0, 13)], 6, mat='crystal', smooth=5); [a.lathe([(0, -3.6), (1.3, -1.2), (1.5, .8), (0, 4.4)], 5, (8.4 * math.cos(R(90 * i)), 8.4 * math.sin(R(90 * i)), -3 + 2 * i), (10, 8, 15 * i), mat='crystal', smooth=5) for i in range(4)]
    maw(a, 0, -31, 9, 11, d=6, lip=1.0); [tusk(a, [(6.6 * s, -29, DEEP), (9 * s, -33, 7), (7 * s, -34, 14), (2.4 * s, -31, 19)], 1.2, .1, k=5) for s in (-1, 1)]
    for i in range(8): q = 45 * i; root(a, (28 * math.cos(R(q)), 28 * math.sin(R(q))), 7, 1.8, q, 5) if i != 6 else None
    a.point('steam1', (0, 0, 42))
    return a


def airfield_h():
    """two landing blossoms, a hollow hangar shell and a perch tower"""
    a = Art('airfield_h', 1536, ex=.8, zdust=5); a.fac = 'h'
    for sx in (-1, 1):
        x, y = 24 * sx, -24; O = poly(20, 21.4, 9, x, y); a.frus([(x + (p - x) * 1.03, y + (q - y) * 1.03) for p, q in O], O, DEEP, 1.0, 'paint3', ch=.2); a.torus(20.8, .9, (x, y, .8), 'paint2', 40, 8)
        with a.hi():
            a.torus(15.6, .4, (x, y, 1.0), 'glowT', 44, 5); a.torus(7, .35, (x, y, 1.0), 'team', 30, 5)
            for i in range(10): q = 36 * i; a.pipe([(x + 7 * math.cos(R(q)), y + 7 * math.sin(R(q)), 1.05), (x + 13 * math.cos(R(q + 9)), y + 13 * math.sin(R(q + 9)), 1.05), (x + 19.6 * math.cos(R(q + 4)), y + 19.6 * math.sin(R(q + 4)), 1.05)], .45, 'paint', n=5, bend=4)
        [a.light((x + 15.6 * math.cos(R(q)), y + 15.6 * math.sin(R(q)), 2.6), 'glowT', 1, 1.4) for q in range(0, 360, 36)]; a.emblem(5.2, (x, y, 1.04))
        for i in range(7): q = 360 / 7 * i + 20; thorn(a, (x + 21 * math.cos(R(q)), y + 21 * math.sin(R(q))), 7.4, 1.1, q, -2.4)
    s = Shell(a, [(7, 19, -4, 23, -24), (16, 23, -4, 28.4, -24), (28, 21.4, -4, 26, -24), (39, 13, -4, 18, -24), (44, 5, -4, 8, -24)], n=24, m=4, draw=False)
    P = lambda u, t, o=0.: (lambda p: Vector((p.y, p.x, p.z)))(s.pt(u, t, o)); a.loft([[P(i / 16, 360 * j / 24) for j in range(24)] for i in range(17)], 'paint', (1, 1), smooth=70)
    for u in (.1, .32, .54, .76): a.pipe([P(u + .02 * math.sin(math.pi * i / 20), lerp(-18, 198, i / 20), .2) for i in range(21)], 1.2, 'paint2', n=8)
    for k, (u0, u1) in enumerate(((.15, .28), (.37, .50), (.59, .72))):
        for t0, t1, m in ((64, 116, 'team' if k == 0 else 'paint3'), (26, 56, 'paint3' if k != 1 else 'team'), (124, 154, 'paint3' if k != 1 else 'team')): a.loft([[P(lerp(u0, u1, i / 5), lerp(t0, t1, q / 6), .6) for q in range(7)] + [P(lerp(u0, u1, i / 5), lerp(t0, t1, q / 6), -.4) for q in range(6, -1, -1)] for i in range(6)], m, (1, 1), smooth=50)
    for t in (60, 120, 6, 174): a.pipe([P(lerp(.12, .74, i / 12), t, .2) for i in range(13)], .45, 'glowT', n=6); [a.light(tuple(P(lerp(.14, .72, i / 6), t, 2)), 'glowT', 1, 1.4) for i in range(7)]
    maw(a, -24, 6.4, 33, 21, d=6, lip=1.8); [tusk(a, [(-24 + 17 * q, 8, DEEP), (-24 + 22 * q, 2, 8), (-24 + 21 * q, -1, 19), (-24 + 13 * q, 2, 30)], 2.0, .15, k=5) for q in (-1, 1)]; [root(a, (-24 + 21 * q, y), 9, 2, 0 if q > 0 else 180, 5) for q in (-1, 1) for y in (18, 30)]
    # perch
    cx, cy = 28, 28; c = Dome(a, [(DEEP, 15, 14), (4, 13.4, 12.6), (9, 7, 7), (18, 4.6, 4.6), (27, 5.4, 5.4), (31, 9.6, 9.6)], n=20, at=(cx, cy), cap=(0, 0)); c.ribs(6, 0, .03, 1, 1.0, .9, lean=70, k=20); c.band(.4, .45, k=8); a.torus(9.8, 1.2, (cx, cy, 31), 'paint2', 28, 8); a.sph(8.6, (cx, cy, 31.4), 'glass', 20, sc=(1, 1, .6), half=True); a.torus(8.8, .5, (cx, cy, 32), 'glowT', 28, 6); [a.light((cx + 11 * math.cos(R(q)), cy + 11 * math.sin(R(q)), 32.4), 'glowT', 1.1, 1.6) for q in range(0, 360, 45)]
    [thorn(a, (cx + 9.6 * math.cos(R(72 * i + 18)), cy + 9.6 * math.sin(R(72 * i + 18))), 43, 1.3, 72 * i + 18, 4.6, z0=30) for i in range(5)]; [c.patch(.05, .2, 60 * i + 14, 60 * i + 46, .5, 'team' if i % 2 else 'paint3') for i in range(6)]
    with a.part('spin', cx, cy, 39): a.lathe([(0, -2.6), (1.4, -.8), (1.7, .6), (0, 4)], 6, mat='glowT', smooth=5); a.torus(4, .35, (0, 0, 0), 'paint2', 22, 6)
    for x, y, hh, r in ((7, 16, 9, 2), (9.6, 21, 6.4, 1.5), (5, 23, 7.4, 1.6), (40, 9, 8, 1.8), (43, 6, 5.6, 1.3)): gem(a, r, hh, (x, y, DEEP + 3), (6, 8, 0))
    a.torus(6, 1.3, (7.2, 20, .4), 'paint', 18, 6); a.torus(4, 1.1, (41.4, 7.6, .4), 'paint', 16, 6); a.pipe([(7, 12, .8), (4, 4, .9), (-2, -6, .8)], 1.0, 'paint', n=8, bend=4, r2=.6); a.pipe([(28, 14, .8), (24, 4, .9), (24, -3, .8)], 1.0, 'paint', n=8, bend=4, r2=.6)
    return a


def outpost_h():
    """rooted seed ship: the crawler shell opened like a flower, guarding a node crystal"""
    a = Art('outpost_h', 1536, ex=.8, zdust=6); a.fac = 'h'
    b = Dome(a, [(DEEP, 30, 28), (4, 29, 27), (10, 24, 22.6), (17, 16, 15), (20, 12, 11.4)], n=28, wave=.015, cap=(0, 0)); b.ribs(8, 22, .03, 1, 1.4, 1.1); b.band(.3, .6, k=14); a.cyl(12, .3, (0, 0, 19), 'paint3', seg=24); b.hoop(1., 1.2); b.band(.95, .5, k=8, off=-1.4); [b.patch(.34, .7, 45 * i + 32, 45 * i + 58, .6, 'team' if i % 2 else 'paint3', taper=2) for i in range(8)]
    # eight petals lying open on the ground
    for i in range(8):
        q = 45 * i + 22.5
        with a.at(0, 0, 0, rz=q):
            w = 9.6 if i % 2 else 8.4; L = 47 if i % 2 else 43
            a.loft([[(x, -ww, z - .8), (x, -ww * .6, z + 1.4), (x, 0, z + 2.2), (x, ww * .6, z + 1.4), (x, ww, z - .8), (x, 0, z - 4)] for x, ww, z in ((24, w * .7, 7), (30, w, 6), (37, w * .9, 2.4), (43, w * .5, .6), (L, .6, 1.8))], 'paint', smooth=60); tusk(a, [(24, 0, 10), (31, 0, 8.8), (38, 0, 5), (L + 1, 0, 4.4)], .9, .12); a.pipe([(27, 2.6, 8.4), (33, 3.4, 6.6), (40, 2.4, 2.8)], .35, 'glowT', n=5, bend=3); a.pipe([(27, -2.6, 8.4), (33, -3.4, 6.6), (40, -2.4, 2.8)], .35, 'glowT', n=5, bend=3); [a.light((x, 0, 10), 'glowT', .9, 1.4) for x in (29, 36)]
    # node crystal in claws
    with a.part('spin', 0, 0, 31): a.lathe([(0, -10), (4.6, -3.6), (5.8, 1.4), (4, 6.6), (0, 12)], 6, mat='glowT', smooth=5); a.torus(9.6, .6, (0, 0, 0), 'paint2', 34, 6); [a.lathe([(0, -2.4), (1, -.8), (1.2, .6), (0, 3)], 5, (9.6 * math.cos(R(120 * i)), 9.6 * math.sin(R(120 * i)), 0), mat='glowT', smooth=5) for i in range(3)]
    [a.light((8 * math.cos(R(q)), 8 * math.sin(R(q)), 22), 'glowT', 1.8, 2.4) for q in range(0, 360, 45)]
    for i in range(8): thorn(a, (13 * math.cos(R(45 * i)), 13 * math.sin(R(45 * i))), 45 if i % 2 else 38, 1.8, 45 * i, 6, z0=17)
    maw(a, 0, -28, 11, 13, d=6, lip=1.3); [b.eye(.5, t, 1.6, 1.6) for t in (244, 296)]
    for i in range(4): q = 90 * i + 45; x, y = 38 * math.cos(R(q)), 38 * math.sin(R(q)); c = Dome(a, [(DEEP, 5.6, 5.6), (3, 5, 5), (10, 2.6, 2.6), (15, 2.4, 2.4), (18, 3.8, 3.8)], n=14, at=(x, y), cap=(0, 0)); c.ribs(5, 0, .03, 1, .6, lean=60); c.hoop(1., .5); a.sph(3.0, (x, y, 19), 'glowT', 14); [a.light((x + 5 * math.cos(R(t)), y + 5 * math.sin(R(t)), 19), 'glowT', 1, 1.4) for t in range(0, 360, 90)]; [thorn(a, (x + 3.8 * math.cos(R(90 * k)), y + 3.8 * math.sin(R(90 * k))), 25, .7, 90 * k, 2, z0=17) for k in range(4)]
    a.point('steam1', (0, 0, 21))
    return a


ALL = [yard_h, power_h, refinery_h, barracks_h, factory_h, turret_h, guard_h, missile_h, tech_h, shrine_h, airfield_h, outpost_h]
