"""Neutral structures (crystal spike, radar tower) and the scenery of the maps: ruins, bunkers, wrecks, street furniture and city blocks."""
from cfart import *
from bkit import *


def rubble(a, x, y, rx, ry, h, n=9, mats=('conc2', 'brick', 'conc'), seed=1, base='dirt', big=2.6):
    """heap of broken masonry: a lumpy mound with chunks and splintered beams on it"""
    g = random.Random(seed); N = 14; rings = []
    for k, (q, z) in enumerate(((1.12, DEEP * .5), (1., .1), (.72, h * .55), (.36, h * .92), (.08, h))): rings.append([(x + rx * q * math.cos(R(360 * i / N)) * (1 + (g.random() - .5) * .3 * (k < 4)), y + ry * q * math.sin(R(360 * i / N)) * (1 + (g.random() - .5) * .3 * (k < 4)), z * (1 + (g.random() - .5) * .3) if k > 1 else z) for i in range(N)])
    a.loft(rings, base, (0, 1), smooth=50)
    def spot(): b, q = g.uniform(0, 360), math.sqrt(g.random()) * .95; return x + rx * q * math.cos(R(b)), y + ry * q * math.sin(R(b)), h * max(0, 1 - q ** 1.3) * .9
    for i in range(n): s = g.uniform(.45, 1) * big; a.cbox(s * g.uniform(.8, 1.5), s, s * g.uniform(.35, .8), spot(), g.choice(mats), rot=(g.uniform(-35, 35), g.uniform(-35, 35), g.uniform(0, 180)), ch=.15)
    with a.hi():
        for i in range(n * 9): s = g.uniform(.25, .8); p = spot(); a.cbox(s * g.uniform(.8, 1.7), s, s * .7, (p[0], p[1], p[2] + .15), g.choice(mats), rot=(g.uniform(-50, 50), g.uniform(-50, 50), g.uniform(0, 180)))


def wall(a, p, q, th, top, holes=(), mat='plaster', z0=DEEP, frame='wood', glass=None, step=1.7):
    """standing wall from p to q with openings (from, to, sill, lintel); top(s) gives its height along the way, so it can be broken"""
    L = math.dist(p, q)
    with a.at(p[0], p[1], 0, rz=math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))):
        cuts = sorted({0., L, *[h[0] for h in holes], *[h[1] for h in holes]})
        for s0, s1 in zip(cuts, cuts[1:]):
            m = (s0 + s1) / 2; hs = sorted([h for h in holes if h[0] <= m <= h[1]], key=lambda h: h[2]); k = max(1, int((s1 - s0) / step)); xs = [lerp(s0, s1, i / k) for i in range(k + 1)]; lo = z0
            for h in hs + [None]:
                hi = h[2] if h else 1e9; T = [(x, min(hi, max(lo + .02, top(x)))) for x in xs]
                if max(z for _, z in T) > lo + .3: a.prism([(s0, lo), (s1, lo)] + T[::-1], th, mat=mat)
                if h: lo = h[3]
        with a.hi():
            for h in holes:
                if top((h[0] + h[1]) / 2) < h[2] + 1: continue
                a.box(h[1] - h[0] + 1, th + .7, .35, ((h[0] + h[1]) / 2, 0, h[2] - .3), 'conc'); hh = min(h[3], top((h[0] + h[1]) / 2)) - h[2]
                for x in (h[0], h[1]): a.box(.35, th + .3, hh, (x, 0, h[2]), frame)
                if top((h[0] + h[1]) / 2) > h[3]: a.box(h[1] - h[0] + 1, th + .4, .5, ((h[0] + h[1]) / 2, 0, h[3]), 'conc')
                if glass: a.box(h[1] - h[0], .2, hh * .5, ((h[0] + h[1]) / 2, 0, h[2] + hh * .5), glass); a.box(.18, .3, hh, ((h[0] + h[1]) / 2, 0, h[2]), frame)


def jag(a, *pts, amp=.7):
    """broken wall top through the points (distance, height)"""
    k = [a.rng.uniform(-amp, amp) for _ in range(64)]
    def f(s):
        for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
            if s <= x1: t = (s - x0) / max(1e-6, x1 - x0); return lerp(z0, z1, max(0, t)) + k[int(s * 1.7) % 64] * (0 if z0 == z1 == pts[0][1] else 1)
        return pts[-1][1]
    return f


def rebar(a, pts, r=.09, l=1.8):
    for x, y, z in pts: b = a.rng.uniform(0, 6.3); a.pipe([(x, y, z), (x + .5 * l * math.cos(b), y + .5 * l * math.sin(b), z + a.rng.uniform(-.2, .8)), (x + l * math.cos(b), y + l * math.sin(b), z + a.rng.uniform(-1.4, .5))], r, 'rust', n=4, hi=True)


def spike_n():
    """crystal spike: a drill mast between splayed legs, with a turning extractor collar"""
    a = Art('spike_n', 1024, ex=.8, zdust=6); a.fac = 'n'
    P = rect(-23, 23, -17, 21, 7); Q = block(a, P, 0, 7.4, 1.6, 'wall', 'roof', 1.2, 1.0, 'paint2'); fr, w = side(P, Q, 0, 7.4, 1)
    with a.frame(fr): a.box(9, 5.6, .5, (w / 2, 3, 0), 'paint2', ch=.12); a.door(6.4, 4.6, (w / 2, 2.6, .5), mat='gun'); a.haz(9.6, .7, (w / 2, 6.3, .3)); [a.lamp(.45, (w / 2 + s * 6, 4.6, .3), mat='glowW') for s in (-1, 1)]; [butt(a, w / 2 + s * 10.6, 2.4, 6.8, 2.2) for s in (-1, 1)]
    # mast: hexagonal armoured tube with light showing between its plates
    def hexa(r, z, t=0): return [(r * math.cos(R(60 * i + t)), 3 + r * math.sin(R(60 * i + t)), z) for i in range(6)]
    a.loft([hexa(8.6, 7), hexa(7.6, 13), hexa(5.8, 26), hexa(4.6, 42), hexa(3.4, 56), hexa(2.6, 64)], 'paint', (0, 1), smooth=20)
    for z0, z1, r0, r1 in ((14, 24, 7.5, 6.1), (28, 40, 5.7, 4.8), (44, 54, 4.5, 3.6)):
        for i in range(6):
            b = R(60 * i + 30); c, s = math.cos(b) * .872, math.sin(b) * .872; m = Art.on((c * r0, 3 + s * r0, z0), (c * r1, 3 + s * r1, z1), (c * r0 - s, 3 + s * r0 + c, z0)); L = math.dist((c * r0, s * r0, z0), (c * r1, s * r1, z1))
            with a.frame(m):
                sg = -1 if m.to_3x3().col[2].dot(Vector((c, s, 0))) < 0 else 1; a.box(L, 2.6, .5, (L / 2, 0, 0 if sg > 0 else -.5), 'paint2', ch=.1)
                a.box(L * .86, 1.1, .3, (L / 2, 0, .5 if sg > 0 else -.8), 'glowG'); [a.light((L * k, 0, 2.2 * sg), 'glowG', 1.2, 1.4) for k in (.2, .5, .8)]
    for z, r, m in ((12.4, 9.0, 'paint2'), (25.4, 7.0, 'team'), (41.4, 5.7, 'paint2'), (55.2, 4.4, 'team')): a.lathe([(r * .8, z - .6), (r, z - .2), (r, z + 1.8), (r * .8, z + 2.2)], 12, (0, 3, 0), mat=m, a0=0); [a.cyl(.3, .3, (r * math.cos(R(30 * i)), 3 + r * math.sin(R(30 * i)), z + .7), 'steel', seg=6, hi=True) for i in range(12)]
    a.lathe([(2.6, 64), (3.2, 64.6), (3.2, 66), (1.7, 67), (1.1, 72), (.35, 79), (0, 80)], 10, (0, 3, 0), mat='gun'); a.sph(.8, (0, 3, 74.6), 'glowR', 10); [a.light((1.8 * math.cos(R(b)), 3 + 1.8 * math.sin(R(b)), 74.6), 'glowR', 1, 1) for b in (30, 150, 270)]
    # turning collar with three prongs
    with a.part('spin', 0, 3, 33.6):
        a.lathe([(5.6, -1.8), (7.4, -1.4), (8.2, 0), (7.4, 1.4), (5.6, 1.8)], 18, mat='gun'); a.torus(8.1, .35, (0, 0, 0), 'glowG', 26, 5); [a.light((9.4 * math.cos(R(b)), 9.4 * math.sin(R(b)), 0), 'glowG', 1.1, 1.4) for b in range(0, 360, 60)]
        with a.polar(3): a.box(7, 2.2, 1.9, (10.6, 0, -.95), 'paint', ch=.25, tp=(.9, .8)); a.box(2.4, 3, 6.4, (14.4, 0, -3.2), 'paint2', ch=.3); a.cyl(.8, 5, (14.4, 0, -8.2), 'steel', seg=8, r2=1.0); a.cyl(1.0, 2.2, (14.4, 0, -10.4), 'glowG', seg=8, r2=.8); a.light((14.4, 0, -12), 'glowG', 1.3, 1.4); a.stripe(1.4, 2.6, (15.65, 0, 0), (0, 90, 0), 'haz')
    # splayed legs
    for sx in (-1, 1):
        for sy in (-1, 1):
            f, t = Vector((25.4 * sx, 3 + 21.4 * sy, 0)), Vector((5.6 * sx, 3 + 5.0 * sy, 27)); a.truss(f + Vector((0, 0, 1.6)), t, 2.5, 2.5, 6, .34, 'paint2'); a.box(6.4, 6.4, 2.2 - DEEP, (*f[:2], DEEP), 'conc2', ch=.4); a.box(4, 4, .8, (*f[:2], 2.2), 'gun', ch=.12); [a.cyl(.35, .5, (f.x + i * 1.5, f.y + j * 1.5, 3), 'steel', seg=6, hi=True) for i in (-1, 1) for j in (-1, 1)]
    # crystal tanks and pipes on the deck
    for x, y in ((-15, -8), (15.4, -7)): tank_up(a, 4.4, 9.4, (x, y, 7.4), 'paint', 'team'); a.duct([(x * .72, y + 1.4, 11), (x * .5, y + 4, 11), (x * .36, y + 7.4, 11)], .95, 'paint2', bend=1.2); a.box(1.3, .4, 4.6, (x, y - 4.3, 9.6), 'glowG'); a.light((x, y - 5.8, 12), 'glowG', 1.1, 1)
    acunit(a, 7, 5.4, 3.4, (15, 13.4, 7.4), name='fan'); a.box(8, 5, 4.2, (-14.4, 14, 7.4), 'paint', ch=.35); a.vent(5, 3, 5, (-14.4, 14, 11.6)); a.rail([(-20, -14.6, 7.6), (-6, -14.6, 7.6)], 2.2); a.rail([(6, -14.6, 7.6), (20, -14.6, 7.6)], 2.2)
    for x, y, r in ((-29, -14, 0), (29.4, -9, 20)): a.crate(4.6, 3.8, 3.4, (x, y, 0), rot=(0, 0, r))
    [a.drum(1.3, 3.4, (x, y, 0), m) for x, y, m in ((-29.4, -8.6, 'red'), (-28, -5.6, 'paint2'), (29, 14, 'yellow'), (27.2, 17, 'paint2'))]
    a.point('steam1', (15, 13.4, 11.6)); return a


def radar_n():
    """radar tower: bunker, lattice tower and a big turning dish"""
    a = Art('radar_n', 1024, ex=.8, zdust=6); a.fac = 'n'
    P = rect(-23, 13, -14, 19, 4); Q = block(a, P, 0, 8.4, 1.2, 'wall', 'roof', 1.2, 1.1, 'paint2'); fr, w = side(P, Q, 0, 8.4, 1)
    with a.frame(fr): a.box(7, 6.4, .5, (6.6, 3.3, 0), 'paint2', ch=.12); a.door(4.6, 5.2, (6.6, 2.9, .5), mat='gun'); a.lamp(.45, (6.6, 7.4, .4)); windows(a, 12.4, 25.4, 5.2, 2.0, 5, lit=.6); [butt(a, x, 2.0, 7.6, 1.8) for x in (1.4, 11.4, 26.6)]
    a.box(12, .25, 2.0, (-16, -13.6, 9.6), 'team', hi=False)
    # lattice tower on the right
    tx, ty = 14.4, -2.0
    for sx in (-1, 1):
        for sy in (-1, 1): a.pipe([(tx + 7.4 * sx, ty + 7.4 * sy, DEEP), (tx + 7.2 * sx, ty + 7.2 * sy, 0), (tx + 3.6 * sx, ty + 3.6 * sy, 25)], .62, 'paint', n=6); a.box(3.6, 3.6, 1.4 - DEEP, (tx + 7.2 * sx, ty + 7.2 * sy, DEEP), 'conc2', ch=.3)
    for i in range(4):
        z0, z1 = 1 + 6 * i, 7 + 6 * i; r = lambda z: 7.2 - 3.6 * z / 25
        for k in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; (x0, y0), (x1, y1) = c[k], c[(k + 1) % 4]; r0, r1 = r(z0), r(z1)
            a.pipe([(tx + x0 * r1, ty + y0 * r1, z1), (tx + x1 * r1, ty + y1 * r1, z1)], .3, 'paint2', n=5); a.pipe([(tx + x0 * r0, ty + y0 * r0, z0), (tx + x1 * r1, ty + y1 * r1, z1)], .24, 'paint2', n=4); a.pipe([(tx + x1 * r0, ty + y1 * r0, z0), (tx + x0 * r1, ty + y0 * r1, z1)], .24, 'paint2', n=4)
    a.ladder(24, 1.6, (tx, ty - 6.4, .6), rot=(-8, 0, 0)); a.lathe([(5.6, 24.4), (6.2, 25), (6.2, 26.2), (0, 26.2)], 14, (tx, ty, 0), mat='paint2'); a.rail([(tx + 5.8 * math.cos(R(b)), ty + 5.8 * math.sin(R(b)), 26.2) for b in range(0, 361, 30)], 2.0); a.cyl(2.6, 2.6, (tx, ty, 26.2), 'gun', seg=14)
    with a.part('dish', tx, ty, 28.8):
        a.cyl(2.2, 1.4, (0, 0, 0), 'steel', seg=14); a.box(3.6, 5.4, 3.4, (-.6, 0, 1.4), 'paint', ch=.3)
        for s in (-1, 1): a.box(2.2, .9, 5.2, (.2, s * 2.9, 1.6), 'paint2', ch=.15)
        with a.at(1.4, 0, 5.4, ry=62):   # dish opens along +z of this frame
            a.lathe([(0, 0), (3.6, .55), (7.4, 2.3), (10.6, 4.9), (11, 5.2), (10.7, 5.5), (7.2, 2.9), (3.4, 1.15), (0, .6)], 24, mat='paint3', smooth=50); a.lathe([(10.5, 4.85), (11.2, 5.1), (11.2, 5.6), (10.5, 5.5)], 24, mat='team')
            with a.hi(): [a.pipe([(3.4 * math.cos(R(b)), 3.4 * math.sin(R(b)), 1.2), (10.4 * math.cos(R(b)), 10.4 * math.sin(R(b)), 5.2)], .12, 'paint2', n=4, bend=0) for b in range(0, 360, 30)]
            for b in (90, 210, 330): a.pipe([(8.4 * math.cos(R(b)), 8.4 * math.sin(R(b)), 3.6), (0, 0, 11.6)], .2, 'gun', n=4)
            a.cyl(1.1, 1.8, (0, 0, 10.6), 'gun', seg=10); a.sph(.7, (0, 0, 10.4), 'glowR', 10); a.light((0, 0, 9), 'glowR', 1.2, 1)
        a.box(4.4, 3.4, 2.6, (-4.4, 0, 2.6), 'gun', ch=.25)   # counterweight
    for x, y, h, l in ((-19, 14, 17, 0), (-15.6, 15, 12, 0), (-20, 9.6, 9, 0)): a.antenna(h, (x, y, 9.4), .2)
    a.sph(3.8, (-9, 12, 9.4), 'paint3', 16, half=True); a.cyl(3.9, .8, (-9, 12, 8.6), 'paint2', seg=18); acunit(a, 6.4, 5, 3.2, (-16, 2, 8.4), name='fan'); a.box(5.4, 7, 3, (-4, 1, 8.4), 'paint', ch=.3); a.vent(4, 5, 5, (-4, 1, 11.4)); a.panel(8, 5, (4, 13, 8.5), .5, 'solar'); [a.lamp(.5, (x, -13.4, 10), mat='glowO') for x in (-21, 10)]
    a.cable((-4, 4, 11), (tx - 3, ty + 3, 25), 2, .2); a.crate(4, 3.4, 3, (20.6, 15, 0), rot=(0, 0, 14)); a.crate(3, 3, 2.6, (16.4, 18, 0), rot=(0, 0, -20)); a.drum(1.3, 3.2, (24, -13.6, 0), 'red'); a.drum(1.3, 3.2, (26.4, -11.6, 0)); sandbags(a, [(-26, -20), (-16, -23), (-6, -23)], 3); a.point('steam1', (-16, 2, 12)); return a


# ---------------------------------------------------------------------------------------------------- ruins (one tile)
def p_ruin_house():
    """shelled two-storey house: half its roof left, one corner fallen in"""
    a = Art('p_ruin_house', 1024, ex=.7, zdust=5); a.fac = 'n'; W, D, H = 11.4, 8.6, 15.4
    wi = lambda *x: [(s, s + 2.6, z, z + 3.8) for s in x for z in (2.8, 9.8)]
    wall(a, (-W, -D), (W, -D), 1.0, jag(a, (0, H), (10, H), (13, 12.4), (17, 7.6), (2 * W, 3.0)), wi(2.2, 14.2) + [(8.4, 11.6, DEEP, 6.4), (8.6, 11.2, 9.8, 13.6)], glass='glass')
    wall(a, (W, -D), (W, D), 1.0, jag(a, (0, 3.0), (6, 4.6), (10, 10.4), (2 * D, 13)), wi(11), glass='glass')
    wall(a, (W, D), (-W, D), 1.0, jag(a, (0, 13), (7, H), (2 * W, H)), wi(4, 10, 16.4), glass='glass')
    wall(a, (-W, D), (-W, -D), 1.0, lambda s: H + 5.6 * (1 - abs(s - D) / D), wi(3.2, 11) + [(7.2, 10, 15.6, 18)], glass='glass')
    a.prism([(-W, -D), (1.4, -D), (3.4, -3.4), (2.0, .6), (4.8, 4), (8.4, D), (-W, D)], .7, (0, 0, 7.4), ax='z', mat='wood'); a.prism([(-W, -D), (-2, -D), (-3, 0), (0, 3.6), (1.4, D), (-W, D)], .6, (0, 0, 14.4), ax='z', mat='wood'); a.box(2 * W - .6, 2 * D - .6, .3, (0, 0, .1), 'dirt')
    # roof: tiles on the standing half, bare rafters past the break
    for s in (-1, 1):
        q = [(-W - .9, 0, H + 6.5), (-W - .9, s * (D + 1.3), H - .4), (1.2 - s, s * (D + 1.3), H - .4), (-1.2, s * D * .55, H + 2.8), (.6 + s, s * D * .3, H + 4.4), (-.8, 0, H + 6.5)]; n = (Vector(q[1]) - Vector(q[0])).cross(Vector(q[2]) - Vector(q[1])).normalized(); n = n if n.z > 0 else -n
        a.loft([[Vector(p) for p in q], [Vector(p) + n * .7 for p in q]], 'tile', (1, 1), smooth=10)
        for k in range(3): x = 2.2 + 2.7 * k; a.pipe([(x, s * (D + .8), H - .3 - (k == 2) * 1.4), (x - .2, s * D * (.05 if k < 1 else .35), H + (6.1 if k < 1 else 4.0) - (k == 2) * 1.2)], .3, 'wood', n=4)
    a.pipe([(-W, 0, H + 6.2), (3, 0, H + 6.0)], .32, 'wood', n=4); a.box(2.6, 2.6, 9, (-6.4, 2.6, H + 1), 'brick', ch=.1); a.box(3.2, 3.2, .7, (-6.4, 2.6, H + 10), 'conc2', ch=.1); a.cyl(.7, 1.2, (-6.4, 2.6, H + 10.7), 'rust', seg=8)
    rubble(a, 7.4, -5.8, 7.4, 6.2, 3.6, 10, ('brick', 'plaster', 'conc2'), 4); rubble(a, 4, 3, 6.4, 4.6, 2.6, 5, ('brick', 'plaster'), 8); [a.pipe([(x, y, 1), (x + dx, y + dy, z)], .32, 'wood', n=4) for x, y, dx, dy, z in ((2, -10.8, 7, 5, 6.4), (13, -3, -8, 3.4, 7), (9, 3, -6, -4, 6.4))]
    a.box(5, 1.8, .7, (-1.4, -9.8, -.1), 'conc'); a.box(4, 1.2, .7, (-1.4, -9.5, .6), 'conc'); a.soot((6, -2, 6), 11, .5); a.soot((-1.2, -9, 14), 4, .6); return a


def p_ruin_block():
    """corner of a concrete building: slabs, pillars, hanging floors and rebar"""
    a = Art('p_ruin_block', 1024, ex=.7, zdust=5); a.fac = 'n'; a.box(27, 24, .5 - DEEP, (0, 0, DEEP), 'conc2', ch=.2)
    F = [[(-12.6, -11), (6, -11), (8.4, -5), (12, -1.4), (12.6, 11), (-12.6, 11)], [(-12.6, -11), (-1, -11), (1.4, -4.6), (6.4, .4), (8, 11), (-12.6, 11)], [(-12.6, -4), (-5, -2.4), (-3.4, 3), (2, 11), (-12.6, 11)]]
    for i, f in enumerate(F): a.prism(f, 1.0, (0, 0, 7.6 + 7.6 * i), ax='z', mat='conc', ch=.12)
    for x, y, h in ((-11.4, -9.8, 23.4), (-3.4, -9.8, 15.2), (4.4, -9.8, 9.6), (-11.4, 0, 27), (-2.6, .4, 23), (6, .4, 13), (11.2, 1, 6), (-11.4, 9.8, 28), (-3, 9.8, 24.6), (5.4, 9.8, 17), (11.4, 9.8, 11)): a.box(1.5, 1.5, h, (x, y, 0), 'conc', ch=.1); rebar(a, [(x + .4 * i, y + .4 * j, h) for i in (-1, 1) for j in (-1, 1)], .09, 1.4) if h not in (23.4, 28) else None
    wall(a, (-12.2, 10.6), (-12.2, -10.6), .8, jag(a, (0, 28), (12, 26), (16, 22), (21.2, 21)), [(s, s + 4.4, z, z + 3.6) for s in (2, 8.4, 14.6) for z in (2.6, 10.4, 18.2)], 'plaster', glass='glass'); wall(a, (12.2, 10.6), (-12.2, 10.6), .8, jag(a, (0, 10), (6, 13), (10, 19), (15, 25), (24.4, 28)), [(s, s + 4.4, z, z + 3.6) for s in (3, 10, 17) for z in (2.6, 10.4, 18.2)], 'plaster', glass='glass')
    wall(a, (-12.2, -10.6), (4, -10.6), .8, jag(a, (0, 14), (6, 11), (10, 5), (16.2, 2.6)), [(2, 6, 2.6, 6.2), (9.6, 13.4, 2.6, 6.2)], 'plaster')
    a.prism([(-6, 0), (6, 0), (6.6, 5), (4, 8), (-3, 8.4), (-6.4, 5)], .9, (7.4, -5.4, 4.0), ax='z', mat='conc', rot=(14, 38, 20)); rubble(a, 8, -7, 8, 6.4, 3.4, 12, ('conc', 'conc2', 'plaster'), 5, 'conc2'); rubble(a, -4, -3, 6, 5, 1.8, 5, ('conc', 'conc2'), 6, 'conc2')
    rebar(a, [(6.4, -10, 8.1), (7.4, -7.6, 8.1), (8.6, -4.6, 8.1), (10.6, -2.4, 8.1), (0, -9, 15.7), (.9, -6, 15.7), (3.4, -2.4, 15.7), (5.8, 0, 15.7), (-4.2, -1, 23.3), (-3.4, 3, 23.3), (-1, 6.8, 23.3)], .1, 2.4); a.soot((-2, -6, 12), 12, .45); return a


def p_ruin_shop():
    """collapsed shop: front wall with a torn awning, roof fallen in"""
    a = Art('p_ruin_shop', 1024, ex=.7, zdust=5); a.fac = 'n'; W, D, H = 12.4, 9.4, 9.8; a.box(2 * W, 2 * D, .3, (0, 0, .1), 'dirt')
    wall(a, (-W, -D), (W, -D), 1.0, jag(a, (0, H + 2), (15, H + 2), (18, H), (21, 5), (2 * W, 3)), [(2, 7.4, 1.6, 7), (9, 12, DEEP, 7), (13.6, 19, 1.6, 7)], 'plaster', glass='glass')
    wall(a, (W, -D), (W, D), 1.0, jag(a, (0, 3), (5, 2.4), (9, 6), (2 * D, H)), [(11, 14, 3, 6.6)], 'brick'); wall(a, (W, D), (-W, D), 1.0, jag(a, (0, H), (9, H - 1), (13, 5.4), (17, 8), (2 * W, H)), [(4, 7, 3, 6.6), (18, 21, 3, 6.6)], 'brick'); wall(a, (-W, D), (-W, -D), 1.0, jag(a, (0, H), (2 * D, H + .8)), [(4, 7, 3, 6.6), (11, 14, 3, 6.6)], 'brick', glass='glass')
    a.prism([(-W, -D), (-3, -D), (-5.4, -2), (-2.6, 3), (-6, D), (-W, D)], .8, (0, 0, H), ax='z', mat='roof'); a.prism([(-6, -7), (5, -6), (7, 2), (3.4, 7), (-5, 6)], .7, (2.4, .6, 5.2), ax='z', mat='roof', rot=(-9, 27, 8)); rubble(a, 6, 1.6, 6, 6.4, 2.6, 9, ('brick', 'conc2', 'plaster'), 3)
    for x0, x1, m in ((-10.6, -4.8, 'red'), (1, 6.8, 'red')): a.loft([[(x, -D - .6, 8.2), (x, -D - 4.4, 6.6 - (x > 3) * 1.6), (x, -D - 4.4, 6.2 - (x > 3) * 1.6), (x, -D - .6, 7.8)] for x in (x0, (x0 + x1) / 2, x1)], m, smooth=20)
    a.box(9, .5, 1.6, (-7.6, -D - .8, 9.2), 'paint2', ch=.1); a.text('MARKET', 1.3, (-7.6, -D - 1.08, 10), (90, 0, 0), 'white'); acunit(a, 4, 3.4, 2.4, (-8.4, 3.6, H + .8)); a.crate(2.6, 2.4, 2.2, (-10.4, -12.6, 0)); a.crate(2.2, 2.2, 2, (-7.4, -13, 0), rot=(0, 0, 20)); a.soot((3, 0, 7), 10, .55); return a


def p_pillbox():
    """old concrete bunker with gun slits and sandbags"""
    a = Art('p_pillbox', 1024, ex=.7, zdust=5); a.fac = 'n'; P = poly(6, 11.4, 30); Q = [(x * .8, y * .8) for x, y in P]; a.frus(P, Q, DEEP, 9.2, 'conc', ch=.35); a.frus([(x * 1.04, y * 1.04) for x, y in Q], [(x * .86, y * .86) for x, y in Q], 9.2, 11.2, 'conc2', ch=.4)
    for i in range(6):
        fr, w = side(P, Q, 0, 9.2, i)
        with a.frame(fr):
            if i == 4: a.box(4.4, 6.4, .9, (w / 2, 3.2, 0), 'conc2', ch=.15); a.door(2.9, 5, (w / 2, 2.7, .9), mat='rust')
            else: a.box(6.4, 2.6, .9, (w / 2, 5.8, 0), 'conc2', ch=.25); a.box(5.0, 1.0, .5, (w / 2, 5.9, .72), 'black'); a.box(4.6, .3, .4, (w / 2, 5.4, .9), 'gun', hi=True)
            a.box(1.2, 7, .3, (1.2, 3.4, 0), 'conc2', hi=True)
    a.hatch(1.7, (2.4, 1, 11.2), 'gun'); a.antenna(7, (-3.6, 2.4, 11), .16); a.vent(3, 2.4, 4, (-2.4, -2.4, 11.3)); a.cyl(.7, 1.8, (-3, -5, 10.6), 'gun', seg=8)
    b = [[(14.4 * math.cos(R(t)), 14.4 * math.sin(R(t))) for t in range(t0, t0 + 76, 25)] for t0 in (-150, -62, 26, 114)]; [sandbags(a, q, 3, 1.0) for q in b]; a.crate(3, 2.4, 2, (13, 5, 0), rot=(0, 0, 60)); a.soot((8, -6, 6), 5, .5); return a


def hedgehog(a, x, y, rz, s=1.):
    with a.at(x, y, 2.9 * s, rz=rz):
        for r in ((45, 35, 0), (-45, 35, 90), (0, -55, 45)):
            with a.at(0, 0, 0, *r): a.box(8.6 * s, .3 * s, 1.3 * s, (0, 0, -.65 * s), 'rust'); a.box(8.6 * s, 1.2 * s, .28 * s, (0, .5 * s, -.65 * s), 'rust'); a.box(8.6 * s, 1.2 * s, .28 * s, (0, .5 * s, .4 * s), 'rust')


def p_traps():
    """tank barrier: steel hedgehogs, dragon's teeth and barbed wire"""
    a = Art('p_traps', 768, ex=.6, zdust=4); a.fac = 'n'; [hedgehog(a, *q) for q in ((-8.4, -5.4, 10), (3.4, -8, 50), (10.8, -2.4, 25), (-2.4, 2.6, 75))]
    for x, y, s in ((-12, 9.6, 1), (-6, 11, 1.1), (.4, 10, .95), (6.6, 11.4, 1.05), (12.4, 9.4, 1)): a.box(4.6 * s, 4.6 * s, 5.6 * s - DEEP * .4, (x, y, DEEP * .4), 'conc', tp=(.36, .36), ch=.3, rot=(0, 0, a.rng.uniform(-12, 12)))
    for x in (-13, -6.4, 0, 6.4, 13): a.pipe([(x, 5.6, -1), (x + .3, 5.8, 4.6)], .22, 'wood', n=5)
    a.pipe([(x, 5.7 + 1.0 * math.sin(x * 2.1), 2.4 + 1.1 * math.cos(x * 2.1)) for x in [i * .5 - 13 for i in range(53)]], .11, 'rust', n=4, hi=True); a.pipe([(x, 5.7, 1.4 + .8 * abs(math.sin(x * .24 + .3))) for x in range(-13, 14, 2)], .16, 'rust', n=4); return a


def p_fuel_depot():
    """two fuel tanks on saddles with a pump shed"""
    a = Art('p_fuel_depot', 1024, ex=.7, zdust=5); a.fac = 'n'; a.box(28, 25, .5 - DEEP, (0, 0, DEEP), 'conc2', ch=.2); a.haz(26, .8, (0, -11.6, .5)); a.haz(26, .8, (0, 11.6, .5))
    for y, m in ((4.2, 'paint3'), (-5.6, 'paint3')):
        with a.at(-2, y, 6.0, ry=90): a.lathe([(0, -10.8), (2.6, -10.6), (4.0, -9.4), (4.5, -7.4), (4.5, 7.4), (4.0, 9.4), (2.6, 10.6), (0, 10.8)], 20, mat=m); [a.tube(4.62, 4.2, .7, (0, 0, z), 'steel', seg=20) for z in (-7, -.35, 6.3)]; a.tube(4.56, 4.2, 2.2, (0, 0, 2), 'red', seg=20)
        for x in (-8.4, 4.4): a.prism([(y - 3.8, .5), (y + 3.8, .5), (y + 3, 3.4), (y - 3, 3.4)], 1.8, (x, 0, 0), ax='x', mat='conc')
        a.hatch(1.1, (-2, y, 10.4), 'gun'); a.pipe([(5, y, 10.3), (5, y, 11.6), (9.6, y, 11.6), (9.6, y, 1)], .42, 'red', n=8, bend=.9)
    catwalk(a, [(-11, -.7, 10.6), (7, -.7, 10.6)], 2.0); a.ladder(10.4, 1.4, (-12.2, -.7, .5), rot=(0, 0, 90)); a.box(5, 7, 6.4, (10.8, .4, .5), 'plaster', ch=.15); a.box(6, 8, .6, (10.8, .4, 6.9), 'roof', rot=(0, 5, 0)); a.door(2.6, 4.6, (10.8, -3.2, 2.8), (90, 0, 0), 'rust'); a.text('FUEL', 2.2, (-2, -10.12, 6.2), (90, 0, 0), 'red')
    [a.drum(1.2, 3.2, (x, y, .5), m) for x, y, m in ((9, -8.6, 'red'), (11.6, -9.2, 'yellow'), (10.6, -6.6, 'red'), (12, 8, 'paint2'))]; a.box(1.6, 1.4, 3, (5.4, -10, .5), 'red', ch=.15); a.soot((0, 0, 1), 8, .3); return a


def p_water_tower():
    a = Art('p_water_tower', 1024, ex=.7, zdust=5); a.fac = 'n'; z0 = 19
    for i in range(4):
        b = R(90 * i + 45); f, t = (11.6 * math.cos(b), 11.6 * math.sin(b)), (7.2 * math.cos(b), 7.2 * math.sin(b)); a.box(2.8, 2.8, 1.2 - DEEP, (*f, DEEP), 'conc2', ch=.25); a.pipe([(*f, 1), (*t, z0)], .55, 'rust', n=6)
        c = R(90 * i + 135); g = lambda r, q, z: (r * math.cos(q), r * math.sin(q), z)
        for r0, z1, r1, z2 in ((11.2, 1.8, 9.3, 10), (9.3, 10, 7.4, 18.2)): a.pipe([g(r0, b, z1), g(r1, c, z2)], .2, 'rust', n=4); a.pipe([g(r0, c, z1), g(r1, b, z2)], .2, 'rust', n=4)
        a.pipe([g(9.3, b, 10), g(9.3, c, 10)], .32, 'rust', n=5)
    a.lathe([(0, z0 - 3.4), (4.4, z0 - 2.6), (8.0, z0 - .2), (8.4, z0 + 1), (8.4, z0 + 11), (8.9, z0 + 11.4), (8.9, z0 + 11.9), (4.6, z0 + 15), (1.2, z0 + 16.6), (0, z0 + 16.7)], 20, mat='paint'); [a.tube(8.6, 8, .6, (0, 0, z0 + z), 'rust', seg=20) for z in (1.6, 6, 10.2)]; a.tube(8.52, 8, 2.4, (0, 0, z0 + 6.6), 'red', seg=20); a.sph(.8, (0, 0, z0 + 17), 'rust', 8)
    a.pipe([(0, 0, z0 - 3), (0, 0, 1.6), (4, 0, 1.6), (4, 0, DEEP)], .7, 'rust', n=8, bend=1.2); a.lathe([(8.4, z0 - .6), (10.8, z0 - .6), (10.8, z0 - .2), (8.4, z0 - .2)], 20, mat='gun'); a.rail([(10.5 * math.cos(R(b)), 10.5 * math.sin(R(b)), z0 - .2) for b in range(0, 361, 24)], 2.2, mat='rust'); a.ladder(z0 + 10, 1.5, (0, -10.9, 0), rot=(0, 0, 0), mat='rust'); a.box(3.4, 2.6, 3, (4, -1.6, 0), 'paint2', ch=.2); return a


def p_wreck_tank():
    """burnt-out tank, turret knocked askew, a track lying loose"""
    a = Art('p_wreck_tank', 1024, ex=.6, zdust=4); a.fac = 'n'
    with a.at(0, 0, -.6, rx=3, ry=-2):
        a.prism([(-14.6, 4.4), (-13.4, 8.6), (9, 8.8), (15.6, 5.8), (13.4, 3), (-12.6, 3)], 11, mat='char', ch=.2); a.box(24, 17.4, 1.2, (-2, 0, 7.6), 'char', ch=.15); a.panel(6, 8, (-10, 0, 8.7), .3, 'char'); a.vent(5, 7, 6, (-10, 0, 9))
        for s in (-1, 1): a.box(23, 4, .5, (-1.6, 8.6 * s, 8), 'rust', ch=.1); [a.cy(2.1, 3, (x, 8.2 * s, 2.7), 'rust', seg=12) for x in (-10, -5.2, -.4, 4.4, 9.2)]; a.cy(1.8, 3, (13.2, 8.2 * s, 4), 'char', seg=12)
        a.pipe([(-12.6, 8.2, .5), (13, 8.2, 1.2), (15.6, 8.2, 4.2), (13, 8.2, 6.4), (-12, 8.2, 6.2), (-14.4, 8.2, 3.6)], .62, 'char', n=4, flat=4.6, closed=True, bend=1.2); a.cyl(6.2, .5, (1.6, 0, 8.8), 'char', seg=20)
    with a.at(3.4, -2.4, 9.2, rx=-13, ry=9, rz=28): a.hull([(-7, -5, 0), (-7, 5, 0), (5, 5, 0), (5, -5, 0), (8, 2.6, 1), (8, -2.6, 1), (-6, -4, 4.8), (-6, 4, 4.8), (4, 3.6, 4.4), (4, -3.6, 4.4)], 'char', ch=.25); a.cx(.85, 17, (15, 0, 2.3), 'char', seg=10); a.cx(1.2, 3, (21, 0, 2.3), 'rust', seg=10); a.hatch(1.5, (-2, 1.6, 4.7), 'rust'); a.box(3, 2, 1.4, (-5, -2, 4.7), 'rust', ch=.1)
    a.pipe([(-15, -13.4, .3), (-5, -12, .4), (5, -13.2, .35), (13, -11.6, .5)], .4, 'char', n=4, flat=5, bend=3); [a.cbox(s, s * .7, .3, (x, y, .3), 'char', rot=(a.rng.uniform(-20, 20), a.rng.uniform(-20, 20), x * 9)) for x, y, s in ((10, 13, 3), (-12, 13, 2.2), (16, -6, 2), (3, 14, 1.8), (-17, 4, 2.4))]; a.soot((0, 0, 9), 13, .45); a.soot((0, 0, 0), 18, .5); return a


def car(a, L, W, H, mat, cab, glass='black', wheels=True):
    """burnt civilian car body; cab = (from, to) of the roof"""
    a.prism([(-L / 2, 1.2), (-L / 2, H * .5), (-L / 2 + .5, H * .56), (cab[0] - 1.4, H * .6), (cab[1] + 1.6, H * .58), (L / 2 - .4, H * .46), (L / 2, H * .36), (L / 2, 1.2)], W, mat=mat, ch=.25); a.hull([(cab[0] - 1.5, s * W * .46, H * .58) for s in (-1, 1)] + [(cab[1] + 1.9, s * W * .46, H * .56) for s in (-1, 1)] + [(cab[0], s * W * .38, H) for s in (-1, 1)] + [(cab[1], s * W * .38, H) for s in (-1, 1)], glass, ch=.1)
    a.box(cab[1] - cab[0] + .3, W * .8, .22, ((cab[0] + cab[1]) / 2, 0, H - .06), mat, ch=.05)
    for s in (-1, 1): a.pipe([(cab[0] - 1.5, s * W * .46, H * .58), (cab[0], s * W * .39, H)], .14, mat, n=4); a.pipe([(cab[1] + 1.9, s * W * .46, H * .56), (cab[1], s * W * .39, H)], .14, mat, n=4); a.pipe([((cab[0] + cab[1]) / 2, s * W * .47, H * .58), ((cab[0] + cab[1]) / 2, s * W * .39, H)], .14, mat, n=4)
    if wheels:
        for x in (-L * .32, L * .32):
            for s in (-1, 1): a.cy(1.15, .8, (x, s * W * .47, 1.1), 'char', seg=12); a.cy(.6, .9, (x, s * W * .47, 1.1), 'rust', seg=10)
    a.box(.3, W * .92, .7, (L / 2, 0, 1.6), 'gun'); a.box(.3, W * .92, .7, (-L / 2, 0, 1.6), 'gun')


def p_wreck_truck():
    """burnt-out army truck"""
    a = Art('p_wreck_truck', 1024, ex=.6, zdust=4); a.fac = 'n'
    with a.at(0, 0, 0, rx=-4):
        a.box(25, 5.4, 1.4, (-1, 0, 3), 'char'); a.prism([(3.4, 4), (3.4, 11.4), (8.4, 11.4), (10.4, 7.6), (13.6, 6.8), (13.8, 4)], 9, mat='rust', ch=.3); a.box(.4, 7.4, 2.8, (9.7, 0, 8), 'black', rot=(0, -28, 0)); [a.box(3.4, .4, 2.6, (6, 4.4 * s, 8), 'black') for s in (-1, 1)]; a.box(4.4, 7, .3, (11.4, 0, 7.3), 'char', rot=(0, -26, 0)); a.box(.5, 8, 1.6, (14, 0, 3.8), 'gun', ch=.15); [a.cx(.7, .4, (13.9, 3.2 * s, 6), 'steel', seg=10) for s in (-1, 1)]
        a.box(16, 9.6, .6, (-5.4, 0, 4.4), 'wood'); [a.box(16, .4, 2.4, (-5.4, 4.7 * s, 5), 'char', ch=.05) for s in (-1, 1)]; a.box(.4, 9.6, 2.2, (2.4, 0, 5), 'char'); [a.pipe([(x, -4.6, 5), (x, -4.6, 11 + d), (x + .4, 0, 12.8 + d), (x, 4.6, 11), (x, 4.6, 5)], .2, 'rust', n=5, bend=1.4) for x, d in ((-12.8, -1.4), (-8, 0), (-3, 0), (1.6, .2))]
        a.loft([[(x, -4.7, 8 + d), (x, -4.4, 11.2 + d), (x, 0, 13 + d), (x, .6, 12.6 + d), (x, -4, 10.8 + d), (x, -4.4, 8 + d)] for x, d in ((-3.2, 0), (-1, -.5), (1.8, .1))], 'cloth', smooth=40)
        for x, q in ((9.4, (-1, 1)), (-5.4, (-1,)), (-10.8, (-1, 1))): [a.cy(2.3, 1.7, (x, 4.6 * s, 2.3), 'char', seg=14) or a.cy(1.2, 1.9, (x, 4.6 * s, 2.3), 'rust', seg=10) for s in q]
        a.crate(2.8, 2.4, 2, (-9, 1, 5), rot=(0, 0, 14)); a.crate(2.2, 2.2, 1.8, (-5, -1.6, 5), rot=(8, 0, 40))
    a.torus(1.6, .7, (-15, -9, .8), 'char', 14, 7); a.cbox(4.6, 2.8, .3, (13, 9.6, .4), 'rust', rot=(8, -6, 30)); a.cbox(3, 2, .3, (-2, -10.4, .3), 'char', rot=(0, 9, 70)); a.soot((7, 0, 9), 9, .5); a.soot((0, 0, 0), 16, .45); return a


def p_wreck_cars():
    """two burnt civilian cars nose to tail"""
    a = Art('p_wreck_cars', 768, ex=.5, zdust=4); a.fac = 'n'
    with a.at(-6.6, 3.4, -.2, rz=12): car(a, 12.6, 5.4, 4.3, 'rust', (-3.4, 1.0))
    with a.at(7.4, -4.2, -.1, rz=-28, rx=3): car(a, 13.6, 5.6, 5.2, 'paint', (-5.6, 1.6)); a.box(3, 5.8, .2, (4.6, 0, 3), 'char', rot=(0, -34, 0))
    a.torus(1.0, .4, (-1.6, -9, .4), 'char', 12, 6); [a.cbox(s, s * .6, .2, (x, y, .3), 'rust', rot=(6, 8, x * 20)) for x, y, s in ((0, 10, 2.4), (-12, -5, 1.8), (13, 5, 2))]; a.soot((-4, 3, 4), 7, .55); a.soot((0, 0, 0), 14, .45); return a


# ---------------------------------------------------------------------------------------------------- street furniture
def p_pole():
    a = Art('p_pole', 512, ex=.4, zdust=4); a.fac = 'n'; a.pipe([(0, 0, DEEP), (0, 0, 27)], .62, 'wood', n=7, r2=.42)
    for z, w in ((24.6, 9.6), (21.8, 7.4)):
        a.box(.6, w, .7, (.5, 0, z), 'wood'); a.pipe([(.5, w * .3, z), (0, 0, z - 2.4)], .12, 'steel', n=4); a.pipe([(.5, -w * .3, z), (0, 0, z - 2.4)], .12, 'steel', n=4)
        for s in (-1, 1): [a.lathe([(.3, 0), (.42, .3), (.2, .6), (.36, .9), (0, 1.3)], 7, (.5, s * w * k, z + .7), mat='glass') for k in (.46, .24)]
    a.cyl(1.0, 2.8, (-1.3, 0, 17), 'paint2', seg=12, ch=.15); a.cyl(1.4, .8, (0, 0, -.2), 'dirt', seg=9, r2=.8); return a


def p_lamp():
    """street lamp; its arm reaches along +x"""
    a = Art('p_lamp', 512, ex=.4, zdust=4); a.fac = 'n'; a.box(2.2, 2.2, 1 - DEEP, (0, 0, DEEP), 'conc2', ch=.2); a.cyl(.62, 4, (0, 0, 1), 'paint2', seg=8); a.pipe([(0, 0, 4), (0, 0, 21), (1.6, 0, 23.4), (6.6, 0, 24)], .34, 'paint2', n=6, bend=1.6, r2=.24)
    a.box(4.2, 1.7, .8, (7.6, 0, 23.6), 'gun', ch=.2, tp=(.8, .7)); a.box(3.2, 1.2, .16, (7.7, 0, 23.46), 'glowW'); [a.light((7.6 + d, 0, 22), 'glowW', 1.2, 1) for d in (-1, 1)]; a.box(.3, 2.2, 3, (.5, 0, 9), 'red', hi=False); return a


def p_bridge():
    """road bridge in pieces, laid along x, 72 wide, road surface at 0. seg: 32 long, with the steel side truss of the middle stretch; low: the same without truss; post: slanted truss end, reaching along +x; pier: hangs down to -26; end: abutment, x = 0 is the last joint, reaching to -16"""
    a = Art('p_bridge', 1536, ex=.6, zdust=.01); a.fac = 'n'; L = 32.
    def deck():
        a.box(L, 50.4, 1.4, (0, 0, -1.4), 'asph', dens=1.3); a.box(.9, 50, .16, (-15.55, 0, -.02), 'steel'); a.box(.9, 50, .16, (15.55, 0, -.02), 'steel')
        for x in (-8, 8): a.stripe(8, .85, (x, 0, .02), mat='yellow'); a.box(1.3, 1., .3, (x + 8 - 16 * (x > 0) - 8 * 0, 0, 0), 'dark', ch=.1)
        with a.sym():
            a.stripe(L, .8, (0, 22.6, .02), mat='white'); a.box(L, 8.6, 2.6, (0, 29.2, -1.5), 'conc', ch=.35); a.box(L, .9, .5, (0, 25.2, 1.05), 'haz')
            a.box(L, 3.2, 4.6, (0, 34.6, -2.2), 'conc', ch=.4); [a.box(1.6, .5, 3.4, (x, 36.2, -1.8), 'conc2', ch=.15) for x in (-12, -4, 4, 12)]
            for x in (-14, -6, 2, 10): a.box(.7, 1.1, 4.2, (x, 34.6, 2.2), 'girder', ch=.1); a.box(1.8, 1.8, .3, (x, 34.6, 2.3), 'steel', hi=True)
            a.box(L, .5, 1.5, (0, 33.8, 4.4), 'steel', ch=.12); a.cx(.34, L, (0, 34.6, 6.6), 'steel', seg=6); a.cx(.55, L, (0, 31, 1.4), 'rust', seg=6, hi=True)
            a.box(L, 1.1, 6.4, (0, 27.5, -8.6), 'girder'); a.box(L, 4.2, .8, (0, 27.5, -9.2), 'girder', ch=.1); a.box(L, 4.2, .6, (0, 27.5, -2.9), 'girder'); [a.box(.5, 3.6, 5.4, (x, 27.5, -8.2), 'girder') for x in (-12, -4, 4, 12)]
            a.boltline((-15, 25.7, -8.3), (15, 25.7, -8.3), 14, r=.22)
        a.box(L, 2, 5, (0, 0, -7), 'girder'); [a.box(1.2, 52, 3.4, (x, 0, -6), 'girder') for x in (-8, 8)]
        a.soot((-6, -10, 0), 9, .35); a.soot((9, 12, 0), 7, .3)
    def beam(p, q, w, h, m='girder'):
        p, q = Vector(p), Vector(q); d = q - p; a.box(d.length, w, h, ((p.x + q.x) / 2, p.y, (p.z + q.z) / 2 - h / 2 * math.cos(math.atan2(d.z, d.x))), m, ch=.12, rot=(0, -math.degrees(math.atan2(d.z, d.x)), 0))
    H = 17.
    with a.part('seg', 0, 0, 0):
        deck()
        with a.sym():
            a.box(L, 2.2, 1.9, (0, 30.8, H - 1.9), 'girder', ch=.2); a.box(L, 2.8, .4, (0, 30.8, H), 'girder', ch=.1); a.box(L, 1.8, 1.6, (0, 30.8, 1.1), 'girder', ch=.15); a.box(1.2, 1.9, H - 2, (-15.4, 30.8, 1.2), 'girder', ch=.15); a.box(1.2, 1.9, H - 2, (15.4, 30.8, 1.2), 'girder', ch=.15); a.box(1.4, 1.6, H - 2, (.0, 30.8, 1.2), 'girder', ch=.12)
            beam((-15, 30.8, H - 1.6), (0, 30.8, 1.8), 1.2, 1.5); beam((0, 30.8, 1.8), (16, 30.8, H - 1.6), 1.2, 1.5); [a.prism([(-3.2, -1.6), (3.2, -1.6), (3.2, .2), (1.6, 2.2), (-1.6, 2.2), (-3.2, .2)], .5, (x, 29.6, z), mat='girder', rot=(0, r, 0)) for x, z, r in ((0, 2.4, 0), (-13, H - 1.4, 180), (15, H - 1.4, 180))]; a.boltrect(5, 2.4, (0, 29.3, 2.9), 5, 2, r=.2) if False else None
        a.lamp(.5, (-15.1, -30.8, H + .6), mat='glowO', body='dark'); a.lamp(.5, (-15.1, 30.8, H + .6), mat='glowO', body='dark')
    with a.part('low', 0, 110, 0): deck()
    with a.part('post', 70, 0, 0):
        with a.sym(): beam((0, 30.8, 1.6), (15.4, 30.8, H - .6), 2.2, 1.9); a.prism([(-3, -1), (4, -1), (4, 1), (2.4, 3.4), (-1, 2.4)], 2.8, (0, 30.8, 1.2), mat='girder', ch=.1); a.box(16, 1.8, 1.6, (8, 30.8, 1.1), 'girder', ch=.15)
    with a.part('pier', 70, 110, 0):
        a.box(7.5, 60, 4.4, (0, 0, -13.6), 'conc', ch=.6); a.box(5, 44, 3, (0, 0, -16.4), 'conc2', ch=.4)
        with a.sym(): a.box(7, 9, 16, (0, 19, -30), 'conc', ch=1.2, tp=(.8, .85)); a.box(4, 5, 1.2, (0, 27.5, -9.6), 'rubber', ch=.2); a.box(10, 13, 3, (0, 19, -30.5), 'conc2', ch=.8)
    with a.part('end', 140, 0, 0):
        a.box(16, 66, 2, (-8, 0, -2.02), 'conc', ch=.2); a.box(16, 50.4, .5, (-8, 0, -.42), 'asph'); a.box(1.2, 50, .16, (-.6, 0, .02), 'steel'); a.box(8, 70, 14, (-4, 0, -16), 'conc2', ch=.5)
        with a.sym():
            a.stripe(16, .8, (-8, 22.6, .10), mat='white'); a.box(17, 9.4, 3, (-8, 30.4, -1.6), 'conc', ch=.4); a.box(9, 8.4, 10, (-6, 31.4, 1), 'conc', ch=.7, tp=(.86, .86)); a.box(8.6, 8, 1, (-6, 31.4, 10.9), 'conc2', ch=.3); a.box(5.4, .4, 3, (-6, 27.0, 5), 'haz', rot=(4, 0, 0)); a.box(.4, 5.4, 3, (-10.2, 31.4, 5), 'haz')
            a.cyl(.9, 1.2, (-6, 31.4, 11.9), 'dark', seg=8); a.lamp(.8, (-6, 31.4, 13.3), mat='glowO', body='dark'); a.light((-6, 31.4, 15), 'glowO', 1.2, 1); a.box(12, 2.4, 9, (-10, 35.4, -9), 'conc', ch=.3, tp=(1, .8))
    return a


def p_quay():
    """landing stage for a bridge that ends in the water with land only at its sides: x = 0 is the end of the bridge, which comes from +x and lands at x = 84; top at 0, 212 wide so that both ends lie in the banks"""
    a = Art('p_quay', 1536, ex=.8, zdust=.01); a.fac = 'n'; X0, X1, W = -22., 84., 212.; cx, L = (X0 + X1) / 2, X1 - X0
    a.box(L, W, 16, (cx, 0, -16.5), 'conc2', ch=.5); a.box(L + 3, W, 3.2, (cx, 0, -5.4), 'conc', ch=.5)
    a.plates(L - 6, W, 5, 10, (cx, 0, -.5), h=.5, gap=.5, mat='conc', c=.25)
    # the road across it
    a.box(X1 + 14, 50.4, .3, ((X1 - 14) / 2, 0, -.1), 'asph', dens=1.2); [a.stripe(8, .85, (x, 0, .22), mat='yellow') for x in (4, 20, 36, 52)]
    with a.sym(): a.stripe(X1 + 8, .8, ((X1 - 8) / 2, 22.6, .22), mat='white'); a.box(1.2, 1.2, .4, (30, 25.4, 0), 'steel')
    a.stripe(1.6, 45, (-9, 0, .22), mat='white'); a.box(2.2, 50.4, .3, (-14.4, 0, -.05), 'haz')
    # kerbs, bollards and rubber fenders along the water
    a.box(3, W, 2.4, (X0 + 1.4, 0, -.2), 'conc', ch=.35); a.box(1.1, W, .2, (X0 + 1.4, 0, 2.2), 'haz')
    with a.sym(): a.box(3, 66, 2.4, (X1 - 1.4, 72, -.2), 'conc', ch=.35); a.box(1.1, 66, .2, (X1 - 1.4, 72, 2.2), 'haz')
    B = [(X0 + 5.4, y) for y in (-92, -66, -40, 40, 66, 92)] + [(X1 - 5.4, y) for y in (-92, -66, 66, 92)]
    for x, y in B: a.cyl(1.7, 2.6, (x, y, 0), 'dark', seg=10); a.cyl(2.5, 1.1, (x, y, 2.6), 'dark', seg=10, ch=.25); a.box(6, 6, .25, (x, y, 0), 'steel', ch=.1)
    for y in range(-99, 100, 18): a.cyl(1.7, 9, (X0 - .6, y, -11), 'rubber', seg=8)
    for y in (-99, -81, -63, -45, 45, 63, 81, 99): a.cyl(1.7, 9, (X1 + .6, y, -11), 'rubber', seg=8)
    for x, y, r in ((X0 - 1.7, -54, -90), (X1 + 1.7, 54, 90)): a.ladder(15, 3.2, (x, y, -13.5), (0, 0, r))
    # lamps at the edge and some cargo in the corner that lies over the water
    for y in (-53, 53):
        a.box(3.2, 3.2, 1.6, (X0 + 5.4, y, 0), 'conc', ch=.3); a.cyl(.62, 25, (X0 + 5.4, y, 1.4), 'steel', seg=8, r2=.42); a.box(8.6, .8, .8, (X0 + 9.2, y, 25.8), 'steel', ch=.15); a.box(4.4, 1.9, .8, (X0 + 13, y, 25.4), 'dark', ch=.2); a.strip(3.4, 1.2, (X0 + 13, y, 25.38), mat='glowO', rot=(180, 0, 0)); a.light((X0 + 13, y, 23), 'glowO', 2.4, 3)
    container(a, 24, (35, 90, 0), 4, 'red'); [a.drum(1.5, 4.1, (x, y, 0), m) for x, y, m in ((24, 78, 'paint2'), (27.4, 77.2, 'yellow'), (25.4, 74.4, 'paint2'))]; a.crate(4.8, 4.4, 4, (39, 76, 0), 'wood', (0, 0, 12)); a.crate(3.4, 3.4, 3, (44, 77.5, 0), 'wood', (0, 0, -20)); a.crate(3.2, 3, 2.6, (39.2, 76, 4), 'wood', (0, 0, 40))
    for x, y, r, k in ((10, -60, 11, .3), (40, -44, 8, .4), (60, 30, 12, .3), (-4, 12, 9, .35), (52, -84, 13, .25), (0, 84, 10, .3)): a.soot((x, y, 0), r, k)
    return a


def p_barrier():
    """three concrete road barriers, one knocked over"""
    a = Art('p_barrier', 512, ex=.4, zdust=3); a.fac = 'n'; prof = [(-1.5, -.6), (1.5, -.6), (1.5, .5), (.62, 1.6), (.42, 4), (-.42, 4), (-.62, 1.6), (-1.5, .5)]
    for y, x, rz, rx in ((-9.4, 0, 4, 0), (0, .5, -3, 0)):
        with a.at(x, y, 0, rz=rz): a.prism(prof, 8.8, mat='conc', ch=.1); a.box(.9, 7.6, .7, (0, 0, 3.0), 'haz')
    with a.at(2.2, 9.8, 1.2, rz=24, ry=78): a.prism(prof, 8.8, mat='conc', ch=.1); a.box(.9, 7.6, .7, (0, 0, 3.0), 'haz')
    return a


def p_container():
    a = Art('p_container', 768, ex=.5, zdust=4); a.fac = 'n'; container(a, 24, (0, -3.6, 0), 3, 'red'); container(a, 24, (1.4, 5.2, 0), -6, 'paint'); container(a, 24, (-.6, .2, 6.9), 8, 'paint2'); a.drum(1.2, 3.2, (14, -8, 0), 'yellow'); a.crate(3, 3, 2.6, (-14, 9.6, 0), rot=(0, 0, 20)); return a


def p_drums():
    a = Art('p_drums', 512, ex=.35, zdust=2); a.fac = 'n'; [a.drum(1.45, 4.0, (x, y, 0), m) for x, y, m in ((0, 0, 'red'), (3.2, .6, 'paint2'), (1.4, 3.1, 'yellow'))]
    with a.at(-3.6, 1.4, 1.45, rx=90, rz=0): a.drum(1.45, 4.0, (0, 0, -2), 'rust')
    a.box(1.2, 5, .3, (-3.6, -1.2, 0), 'wood'); return a


def p_crates():
    a = Art('p_crates', 512, ex=.35, zdust=2); a.fac = 'n'; a.crate(4.6, 4.2, 3.8, (0, 0, 0), 'wood'); a.crate(3.4, 3.4, 3, (4.6, .8, 0), 'wood', (0, 0, 18)); a.crate(3.2, 3, 2.6, (.4, .2, 3.8), 'wood', (0, 0, -24)); a.crate(5, 2.2, 1.8, (.6, 4.2, 0), 'paint2', (0, 0, 6)); return a


def p_fence():
    """chain-link fence section, 32 long, along x"""
    a = Art('p_fence', 512, ex=.35, zdust=3); a.fac = 'n'
    for x in (-16, -5.4, 5.4, 16): a.pipe([(x, 0, -2), (x, 0, 8.4), (x, -1.2, 9.8)], .24, 'steel', n=5)
    for z in (.7, 4.4, 8.2): a.pipe([(-16, 0, z), (16, 0, z - (z > 5) * .5)], .13, 'steel', n=4)
    [a.pipe([(-16, -.5 - .5 * k, 9 + .4 * k), (16, -.5 - .5 * k, 8.8 + .4 * k)], .1, 'rust', n=3) for k in range(2)]; return a


# ---------------------------------------------------------------------------------------------------- city blocks beyond the map edge
def facade(a, x0, x1, z0, z1, nx, nz, w=.62, h=.56, lit=.06, broken=.16, bal=False, mat='glass'):
    """grid of windows on a wall frame"""
    dx, dz = (x1 - x0) / nx, (z1 - z0) / nz; g = a.rng
    with a.hi():
        for k in range(nz): a.box(x1 - x0, .5, .35, ((x0 + x1) / 2, z0 + k * dz, 0), 'conc')
        for i in range(nx):
            for k in range(nz):
                x, z, r = x0 + (i + .5) * dx, z0 + (k + .54) * dz, g.random(); a.box(dx * w + .7, dz * h + .7, .4, (x, z, 0), 'conc2'); a.box(dx * w, dz * h, .45, (x, z, 0), 'glowW' if r < lit else 'black' if r < lit + broken else mat)
                if r > .5: a.box(dx * w, .22, .6, (x, z + dz * h * .1, 0), 'conc2')
                if r < lit: a.light((x, z, 1.5), 'glowW', .5, .8)
                if bal and i % 2 == 0: a.box(dx * .92, dz * .30, 2.6, (x, z - dz * h * .62, 0), 'plaster', ch=.1)


def tower(a, x, y, w, d, h, nx, ny, nz, mat, z0=10, cut=None, **kw):
    """high block with windows on all sides; cut = height of a shelled corner"""
    P = rect(x - w / 2, x + w / 2, y - d / 2, y + d / 2); a.frus(P, P, -14, h, mat); a.box(w + 1.6, d + 1.6, 2, (x, y, z0 - 2.4), 'conc2', ch=.2)
    for i, n in ((0, nx), (1, ny), (2, nx), (3, ny)):
        fr, L = side(P, P, 0, h, i)
        with a.frame(fr): facade(a, 2.4, L - 2.4, z0, h - 3, n, nz, **kw); facade(a, 3, L - 3, 1.2, z0 - 3.4, max(2, n // 2), 1, .8, .8, .12, .3)
    parapet(a, P, h, 1.6, 2.2, 'conc2'); a.prism(inset(P, 1.6), .3, (0, 0, h), ax='z', mat='roof')


def c_tower():
    a = Art('c_tower', 1024, ex=1.4, zdust=14); a.fac = 'n'; tower(a, 0, 0, 54, 44, 112, 8, 6, 15, 'conc')
    a.box(20, 16, 11, (-9, 6, 112), 'plaster', ch=.3); a.box(22, 18, 1.4, (-9, 6, 123), 'conc2', ch=.2); [acunit(a, 9, 8, 6, (15, y, 112.3)) for y in (-10, 4)]; a.truss((-9, 6, 124), (-9, 6, 146), 3, 3, 6, .4, 'red'); a.sph(1.1, (-9, 6, 147), 'glowR', 8); a.light((-9, 4, 147), 'glowR', 1.4, 2)
    # shelled upper corner
    a.hull([(27.6, -22.6, 113.6), (8, -22.8, 113.8), (27.8, -4, 113.8), (27.8, -22.8, 80), (15, -22.8, 96), (27.8, -11, 94)], 'char', ch=.3); a.soot((26, -20, 100), 26, .8); a.soot((-24, -22, 50), 12, .7); return a


def c_flats():
    a = Art('c_flats', 1024, ex=1.4, zdust=14); a.fac = 'n'; tower(a, 0, 0, 92, 34, 62, 14, 4, 8, 'plaster', bal=True); [a.box(9, 10, 7, (x, 4, 62), 'conc', ch=.2) for x in (-30, 0, 30)]; [acunit(a, 6, 5, 4, (x, -8, 62.3)) for x in (-40, -18, 14, 38)]; a.antenna(16, (-30, 4, 69), .3); a.antenna(11, (30, 6, 69), .3); tank_up(a, 4, 9, (14, 8, 62.3), 'rust', None); a.soot((30, -17, 34), 16, .8); a.soot((-14, -17, 52), 10, .7); return a


def c_ruin():
    """gutted office block, floors showing where the front has come down"""
    a = Art('c_ruin', 1024, ex=1.4, zdust=14); a.fac = 'n'; g = a.rng; a.box(74, 48, 14.4, (0, 0, -14), 'conc2')
    F = [[(-34, -22), (22, -22), (28, -8), (34, 2), (34, 22), (-34, 22)], [(-34, -22), (12, -22), (17, -12), (26, 0), (34, 22), (-34, 22)], [(-34, -22), (2, -22), (6, -12), (16, 2), (24, 22), (-34, 22)], [(-34, -22), (-10, -22), (-4, -8), (4, 4), (14, 22), (-34, 22)], [(-34, -20), (-20, -14), (-14, 0), (-2, 10), (2, 22), (-34, 22)]]
    for i, f in enumerate(F): a.prism(f, 1.8, (0, 0, 11 * (i + 1) - 1.8), ax='z', mat='conc', ch=.2); [a.box(2.6, 2.6, 9.6, (x, y, 11 * i - .3), 'conc') for x in range(-30, 34, 15) for y in (-18, 0, 18) if i == 0 or inpoly(F[i - 1], x, y)]
    wn = [(s, s + 7, z, z + 6) for s in (4, 15, 26, 37, 48, 59) for z in (3, 14, 25, 36, 47)]; wall(a, (34, 22.6), (-34, 22.6), 1.4, jag(a, (0, 14), (10, 30), (24, 40), (38, 54), (68, 58), amp=2), wn, 'plaster', glass='glass', step=5); wall(a, (-34.6, 22), (-34.6, -22), 1.4, jag(a, (0, 58), (24, 56), (34, 46), (44, 40), amp=2), [w for w in wn if w[1] < 42], 'plaster', glass='glass', step=5); wall(a, (-34, -22.6), (24, -22.6), 1.4, jag(a, (0, 42), (10, 36), (18, 22), (30, 12), (58, 5), amp=2), [w for w in wn if w[1] < 56], 'plaster', glass='glass', step=5)
    rubble(a, 18, -20, 26, 14, 9, 18, ('conc', 'conc2', 'plaster'), 7, 'conc2', 6); a.prism([(-12, 0), (12, 0), (10, 14), (-9, 16)], 1.6, (16, -16, 13), ax='z', mat='conc', rot=(-34, 20, 0)); a.soot((-6, -20, 34), 24, .6); return a


def inpoly(P, x, y):
    c = False
    for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
        if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0: c = not c
    return c


def c_works():
    """factory hall with saw-tooth roof, silos and a tall stack"""
    a = Art('c_works', 1024, ex=1.4, zdust=14); a.fac = 'n'; P = rect(-44, 22, -28, 26); a.frus(P, P, -14, 24, 'brick')
    for k in range(5): x = -44 + 13.2 * k; a.prism([(x, 24), (x + 13.2, 24), (x + 13.2, 25), (x + 1.6, 33), (x, 33)], 54, (0, -1, 0), mat='roof'); a.box(.3, 50, 6, (x - .1, -1, 25.4), 'glass', hi=True); [a.box(.5, .5, 7, (x - .2, y, 25), 'paint2', hi=True) for y in range(-24, 25, 6)]
    for i, n in ((0, 9), (2, 9), (3, 7)):
        fr, L = side(P, P, 0, 24, i)
        with a.frame(fr): facade(a, 2, L - 2, 8, 21, n, 1, .72, .8, .1, .35); [a.box(1.8, 24, .8, (L * k / n, 12, 0), 'conc2') for k in range(n + 1)]
    a.box(14, 1, 13, (-10, -28.4, 0), 'rust'); a.haz(15, 1.4, (-10, -28.9, 13.6), (90, 0, 0))
    for y in (-16, 2, 20): tank_up(a, 8, 44, (36, y, -8), 'conc', None, .3, 20, 4); a.pipe([(36, y, 36), (36, y, 41), (24, y * .8, 41), (18, y * .8, 32)], 1.0, 'rust', n=7, bend=2)
    chimney(a, 4.4, 76, (-34, 32, -6), 'brick', 'white', 'char', bands=(.8, .9)); catwalk(a, [(28, -16, 37), (28, 20, 37)], 3); a.soot((-20, 0, 34), 18, .5); return a


ALL = [spike_n, radar_n, p_bridge, p_quay, p_ruin_house, p_ruin_block, p_ruin_shop, p_pillbox, p_traps, p_fuel_depot, p_water_tower, p_wreck_tank, p_wreck_truck, p_wreck_cars, p_pole, p_lamp, p_barrier, p_container, p_drums, p_crates, p_fence, c_tower, c_flats, c_ruin, c_works]
