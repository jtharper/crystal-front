"""The towns of the maps: houses on plots of two by two tiles (n_...) and tall blocks on three by two (c_...).
Scale of the vehicles: a storey is 12 to 14 high, a door 10. Fronts face -y. A plot is 64 wide, so houses stay within 30 of its middle."""
from cfart import *
from bkit import *
from neutral import _block, _house, car, facade, inside, jag, mess, rebar, rubble, torn, wall


# ---------------------------------------------------------------------------------------------------- parts
def window(a, x, z, w, h, st='g', fr='white', sill='conc'):
    """window on a wall frame: a frame that stands proud, the pane set back. st: g whole, l lit, b broken, p boarded up, f burnt out"""
    t = .5
    with a.hi():
        for s in (-1, 1): a.box(t, h + 2 * t, 1.0, (x + s * (w + t) / 2, z, 0), fr); a.box(w, t, 1.0, (x, z + s * (h + t) / 2, 0), fr)
        a.box(w + 2.0, .6, 1.8, (x, z - h / 2 - t - .3, 0), sill); a.box(w + 1.4, .7, .7, (x, z + h / 2 + t + .3, 0), sill)
        a.box(w, h, .25, (x, z, 0), {'g': 'glass', 'l': 'glowW'}.get(st, 'black'))
        if st in 'gl': a.box(.34, h, .6, (x, z, 0), fr); a.box(w, .34, .6, (x, z + h * .16, 0), fr)
        if st == 'b': a.shape([(-w / 2, -h / 2), (w * .1, -h / 2), (-w * .2, -h * .1), (-w / 2, h * .2)], (x, z, .27), mat='glass'); a.shape([(w / 2, h / 2), (w * .1, h / 2), (w / 2, h * .02)], (x, z, .27), mat='glass'); a.box(.34, h, .6, (x, z, 0), fr)
        if st == 'p':
            for k in (-.30, .02, .33): a.box(w + 1.4, h * .22, .35, (x + a.rng.uniform(-.4, .4), z + h * k, .9), 'wood', rot=(0, 0, a.rng.uniform(-9, 9)))
    if st == 'l': a.light((x, z, 2), 'glowW', .6, .9)
    if st == 'f': a.soot((x, z + h * .8, 1.5), w * 1.7, .8)


def windows_on(a, F, L, zs, n, w=4.6, h=6.2, pick='ggggbbppl', skip=(), x0=2., fr='white'):
    """rows of windows over a whole wall; skip: (column, row) left out"""
    with a.frame(F):
        for r, z in enumerate(zs):
            for i in range(n):
                if (i, r) not in skip: window(a, x0 + (i + .5) * (L - 2 * x0) / n, z, w, h, a.rng.choice(pick), fr)


def doorway(a, x, w=5.4, h=10., mat='wood', lamp=False):
    """house door on a wall frame, with a step and a small roof"""
    with a.hi():
        a.box(w + 1.6, h + .8, .8, (x, h / 2 + .4, 0), 'conc'); a.box(w, h, .95, (x, h / 2, 0), mat)
        for z in (.28, .68): a.box(w * .66, h * .24, .25, (x, h * z, .95), mat, ch=.1)
        a.sph(.32, (x + w * .36, h * .47, 1.3), 'brass', 8)
    a.box(w + 3, 1.0, 3.6, (x, .4, 0), 'conc2'); a.box(w + 3.4, .7, 3.4, (x, h + 1.8, 0), 'conc', rot=(12, 0, 0))
    if lamp: a.lamp(.5, (x, h + .9, 2.4), (100, 0, 0), 'glowW', power=.7)


def courses(a, y0, y1, x0, x1, n, mat='tile'):
    """rows of tiles on a roof slope, in the frame of the slope (x along the ridge, y upwards)"""
    with a.hi():
        for i in range(n):
            y = lerp(y0, y1, (i + .5) / n); k = max(1, int((x1 - x0) / 9))
            for j in range(k): l = (x1 - x0) / k; a.box(l - .05, (y1 - y0) / n * 1.16, .34, (x0 + (j + .5) * l, y + a.rng.uniform(-.12, .12), a.rng.uniform(0, .14)), mat, rot=(-7, 0, a.rng.uniform(-.7, .7)))


def gable(a, x0, x1, y0, y1, z, rise, ov=1.7, mat='tile', ends='plaster', holes=(), rows=None):
    """pitched roof over a rectangle with its ridge along x. holes: (side, along, up, size) knocked through the tiles"""
    ym, D = (y0 + y1) / 2, (y1 - y0) / 2; k = rise / D; ez = z - ov * k; th = .9; X0, X1 = x0 - ov, x1 + ov
    a.prism([(y0, z - .3), (y1, z - .3), (ym, z + rise - .3)], x1 - x0, ((x0 + x1) / 2, 0, 0), ax='x', mat=ends)
    for s in (-1, 1):
        e = ym + s * (D + ov); a.prism([(e, ez), (ym, z + rise), (ym, z + rise + th * 1.2), (e, ez + th * 1.2)], X1 - X0, ((X0 + X1) / 2, 0, 0), ax='x', mat=mat)
        p0, px, py = ((X0, e, ez + th * 1.2), (X1, e, ez + th * 1.2), (X0, ym, z + rise + th * 1.2)) if s < 0 else ((X1, e, ez + th * 1.2), (X0, e, ez + th * 1.2), (X1, ym, z + rise + th * 1.2)); W, L = X1 - X0, math.dist(p0, py)
        with a.frame(Art.on(p0, px, py)):
            if mat == 'tile': courses(a, 0, L, 0, W, rows or int(L / 1.7))
            else: a.ribs(W, L, int(W / 1.5), (W / 2, L / 2, 0), h=.3, t=.4, mat=mat)
            for hs, u, v, r in holes:
                if hs != s: continue
                P = [(r * q * math.cos(b), r * .8 * q * math.sin(b)) for b, q in ((R(24 * i), a.rng.uniform(.72, 1.12)) for i in range(15))]
                a.shape(P, (W * u, L * v, .62), mat='black')
                with a.hi():
                    for i in range(-2, 3): a.box(.7, r * 1.7, .5, (W * u + i * r * .42, L * v, .3), 'wood', rot=(0, 0, a.rng.uniform(-3, 3)))
                    for q in P: a.cbox(1.5, 1.3, .3, (W * u + q[0] * 1.06, L * v + q[1] * 1.06, .75), mat, rot=(a.rng.uniform(-16, 16), a.rng.uniform(-16, 16), a.rng.uniform(0, 90)))
                a.soot((W * u, L * v, 1), r * 1.9, .6)
        a.pipe([(X0, e, ez + .3), (X1, e, ez + .3)], .42, 'rust', n=6)
    a.pipe([(X0 - .2, ym, z + rise + 1.1), (X1 + .2, ym, z + rise + 1.1)], .62, mat, n=6)
    for x in (X0, X1): a.prism([(y0 - ov, ez - .5), (ym, z + rise - .5), (ym, z + rise + 1.2), (y0 - ov, ez + 1.2)], .5, (x, 0, 0), ax='x', mat='wood'); a.prism([(y1 + ov, ez - .5), (ym, z + rise - .5), (ym, z + rise + 1.2), (y1 + ov, ez + 1.2)], .5, (x, 0, 0), ax='x', mat='wood')


def garden(a, w, d, gaps, h=4.4, mat='brick', seed=1):
    """low wall round a plot, w by d from the middle, broken away in the gaps [(side, from, to)] (0 front, 1 right, 2 back, 3 left; 0..1 along it)"""
    C = [(-w, -d), (w, -d), (w, d), (-w, d)]; g = random.Random(seed)
    for i in range(4):
        p, q = Vector(C[i]), Vector(C[(i + 1) % 4]); L = (q - p).length; cuts = [0.] + [t for s, u, v in sorted(gaps) if s == i for t in (u, v)] + [1.]
        for u, v in zip(cuts[::2], cuts[1::2]):
            if v - u < .03: continue
            A, B = p.lerp(q, u), p.lerp(q, v); l = L * (v - u); wall(a, A, B, 1.5, jag(a, (0, h * (.35 if u > 0 else 1)), (min(5, l * .3), h), (l * .8, h), (l, h * (.3 if v < 1 else 1)), amp=.35), (), mat, step=2.4)
            with a.hi():
                for k in range(int(l / 2.2)): t = (k + .5) * 2.2 / l; r = A.lerp(B, t); a.cbox(2.3, 2.0, .5, (r.x, r.y, h + .1), 'conc', rot=(g.uniform(-3, 3), g.uniform(-3, 3), math.degrees(math.atan2((q - p).y, (q - p).x)) + g.uniform(-2, 2))) if .12 < t < .8 else None
        [a.box(2.2, 2.2, h + 1.4 - DEEP, (*C[i], DEEP), mat, ch=.1), a.box(2.8, 2.8, .7, (*C[i], h + 1.4), 'conc', ch=.12)]


def roofstuff(a, x0, x1, y0, y1, z, n=5, seed=3):
    """what stands about on a flat roof: skylights, vents, tar patches, puddles, planks"""
    g = random.Random(seed)
    for i in range(n * 2): x, y, r = g.uniform(x0 + 2, x1 - 2), g.uniform(y0 + 2, y1 - 2), g.uniform(1.6, 4.6); a.shape([(r * q * math.cos(R(36 * j)), r * .7 * q * math.sin(R(36 * j))) for j, q in ((j, g.uniform(.6, 1.1)) for j in range(10))], (x, y, z + .14), mat='dirt' if i % 3 else 'conc2')
    for i in range(n):
        x, y, k = g.uniform(x0 + 3, x1 - 3), g.uniform(y0 + 3, y1 - 3), i % 4
        if k == 0: a.cyl(.8, 2.6, (x, y, z), 'steel', seg=10); a.cyl(1.3, .5, (x, y, z + 2.6), 'gun', seg=10)
        elif k == 1: a.box(5, 3.6, 1.2, (x, y, z), 'paint2', ch=.15); a.box(4.2, 2.8, .2, (x, y, z + 1.2), 'glass')
        elif k == 2: a.cyl(1.1, 1.8, (x, y, z), 'rust', seg=10); a.sph(1.5, (x, y, z + 2.2), 'paint2', 10, sc=(1, 1, .8))
        else: a.cbox(7, .9, .4, (x, y, z + .3), 'wood', rot=(0, 0, g.uniform(0, 180))); a.cbox(6, .9, .4, (x + .5, y + 1, z + .4), 'wood', rot=(0, 4, g.uniform(0, 180)))


def dish(a, at, r=1.8, rz=30):
    with a.at(*at, rz=rz): a.pipe([(0, 0, 0), (0, 0, 1.8)], .2, 'steel', n=5); a.lathe([(0, 0), (r * .6, .2), (r, .8), (r * .96, .95), (r * .56, .4), (0, .25)], 14, (0, -.4, 2.2), (62, 0, 0), 'paint3'); a.pipe([(0, -.6, 2.2), (0, -2.2, 3.1)], .1, 'steel', n=4)


def laundry(a, p, q, n=5, seed=2):
    g = random.Random(seed); p, q = Vector(p), Vector(q); a.cable(p, q, 1.0, .1)
    for i in range(n): r = p.lerp(q, (i + .7) / (n + .4)); a.box((q - p).length / n * .62, .16, g.uniform(2.4, 4), (r.x, r.y, r.z - 3.9), g.choice(('white', 'cloth', 'red', 'plaster')), rot=(g.uniform(-8, 8), 0, math.degrees(math.atan2((q - p).y, (q - p).x))))


# ---------------------------------------------------------------------------------------------------- houses, two by two tiles
def n_house():
    """shelled house behind a broken garden wall: half its roof left, one corner fallen in"""
    a = Art('n_house', 1280, ex=.8, zdust=6); a.fac = 'n'
    with a.at(-4, 5, 0, sc=1.72): _house(a)
    garden(a, 29, 28.6, [(0, .40, .62), (1, .10, .34), (1, .8, .93), (2, .55, .75), (3, .35, .5)], seed=4)
    a.box(14, 11, 9, (21, 21, 0), 'wood', ch=.1); a.prism([(-6.4, 8.4), (6.4, 10.4), (6.4, 11.2), (-6.4, 9.2)], 15.6, (21, 21, 0), ax='x', mat='rust'); a.box(4.4, .4, 7.6, (19, 15.3, 0), 'wood')
    with a.at(-19, -21, 0, rz=8): car(a, 16.5, 7.4, 6.2, 'rust', (-4.8, 1.8))
    a.prism([(0, -28), (5, -28), (3.6, -12), (-1.4, -12)], .5, (-1, 0, -.1), ax='z', mat='conc2'); a.soot((-19, -21, 4), 9, .55); rubble(a, 22, -20, 6, 6, 1.8, 7, ('brick', 'plaster', 'wood'), 9, big=2.2); a.drum(1.5, 3.8, (25.6, 10, 0), 'rust'); return a


def n_villa():
    """family house with a wing and a garage: two holes in the roof, windows boarded up"""
    a = Art('n_villa', 1280, ex=.8, zdust=6); a.fac = 'n'; g = a.rng; H = 24.5
    P = rect(-25, 11, -4, 19); a.frus(P, P, DEEP, H, 'plaster'); a.frus(inset(P, -.6), inset(P, -.5), DEEP, 2.4, 'brick')
    gable(a, -25, 11, -4, 19, H, 12.5, holes=((-1, .30, .46, 4.6),))
    F, L = side(P, P, 0, H, 0); windows_on(a, F, L, (18.4,), 5, pick='gbpgf')
    with a.frame(F): window(a, 5, 6.8, 5, 6.2, 'p'); window(a, 12, 6.8, 5, 6.2, 'b'); doorway(a, 21, lamp=True); window(a, 28, 6.8, 4.6, 6.2, 'g')
    F, L = side(P, P, 0, H, 3); windows_on(a, F, L, (6.8, 18.4), 3, pick='gbp', skip=((1, 0),)); F, L = side(P, P, 0, H, 2); windows_on(a, F, L, (6.8, 18.4), 5, pick='gbpgg', skip=((2, 0),)); F, L = side(P, P, 0, H, 1); windows_on(a, F, L, (18.4,), 3, w=4, pick='gb')
    with a.at(0, 0, 0):
        a.box(4, 4.4, 14, (-15, 11, H + 4), 'brick', ch=.1); a.box(5, 5.4, .9, (-15, 11, H + 18), 'conc2', ch=.1); [a.cyl(.8, 1.6, (-15 + d, 11, H + 18.8), 'rust', seg=8) for d in (-1, 1)]
    # wing with the garage, its ridge runs to the front
    Q = rect(10.4, 27, -15, 9); a.frus(Q, Q, DEEP, 12.6, 'plaster'); a.frus(inset(Q, -.6), inset(Q, -.5), DEEP, 2.4, 'brick')
    with a.at(18.7, -3, 0, rz=90): gable(a, -12, 12, -8.3, 8.3, 12.6, 7.6, holes=((-1, .62, .5, 3.),))
    F, L = side(Q, Q, 0, 12.6, 0)
    with a.frame(F):
        a.box(11.4, 10.6, .6, (L / 2, 5.3, 0), 'conc'); a.box(10, 9.8, .8, (L / 2, 4.9, 0), 'paint2'); [a.box(10, .35, 1.1, (L / 2, 1.8 + 1.9 * k, 0), 'gun', hi=True) for k in range(5)]
    F, L = side(Q, Q, 0, 12.6, 1); windows_on(a, F, L, (6.8,), 3, pick='gbp')
    # drive, path, garden
    a.prism([(12, -29), (26, -29), (25.6, -15), (12.4, -15)], .5, (0, 0, -.15), ax='z', mat='conc2'); a.prism([(-6.4, -29), (-1.4, -29), (-1.2, -7), (-6.6, -7)], .5, (0, 0, -.15), ax='z', mat='conc2'); garden(a, 29, 29, [(0, .38, .49), (0, .68, .97), (1, .3, .42), (2, .2, .34), (3, .6, .8)], 3.8, 'plaster', 6)
    with a.at(19.6, -22.6, 0, rz=96): car(a, 16, 7.2, 6.4, 'paint', (-5.8, 2.2), glass='glass')
    dish(a, (-23.4, -5, H - 4), rz=-40); a.antenna(9, (8, 7.6, H + 12), .2); a.pipe([(10.6, -4.5, H - 1), (10.6, -4.5, 0)], .4, 'rust', n=6); a.pipe([(-24.6, -4.6, H - 1), (-24.6, -4.6, 0)], .4, 'rust', n=6); a.crate(4, 3, 3, (-21, -10, 0), 'wood', rot=(0, 0, 14)); a.drum(1.5, 4, (-15, -7.4, 0), 'rust'); rubble(a, -14, -13, 6, 4, 1.2, 5, ('tile', 'plaster', 'brick'), 12, big=1.8); a.soot((-14, 0, H + 6), 9, .5); return a


def n_shops():
    """corner of a high street: three shops with a storey above them, one end blown open"""
    a = Art('n_shops', 1280, ex=.8, zdust=6); a.fac = 'n'; H = 27.; P = rect(-28, 12, -12, 20)
    a.frus(P, P, DEEP, H, 'brick'); parapet(a, P, H, 1.3, 2.2, 'conc'); a.prism(inset(P, 1.3), .15, (0, 0, H), ax='z', mat='asph')
    F, L = side(P, P, 0, H, 0); windows_on(a, F, L, (19.6,), 6, 4.4, 7, 'gbgpfl')
    with a.frame(F):
        a.box(L + .6, 1.2, 1.2, (L / 2, 13.4, 0), 'conc'); a.box(L + 1, 1.4, 1.5, (L / 2, H - 1.4, 0), 'conc')
        for i, (n, m) in enumerate((('BAKERY', 'red'), ('RADIO', 'paint2'), ('CAFE', 'cloth'))):
            x = 2 + (i + .5) * (L - 3) / 3
            with a.hi(): a.box(11.6, 9.6, .5, (x, 5.2, 0), 'white' if i % 2 else 'wood'); a.box(7.2, 7.4, .7, (x - 1.7, 5.6, 0), 'glass' if i != 1 else 'black'); a.box(2.7, 8.6, .8, (x + 4, 4.9, 0), 'wood'); a.box(2, 4.4, .9, (x + 4, 6.4, 0), 'glass'); a.box(.3, 7.4, 1, (x - 1.7, 5.6, 0), 'white')
            a.box(11, 2.3, .9, (x, 11.3, 0), m, ch=.1); a.text(n, 1.9, (x, 11.4, .95), mat='white' if m != 'cloth' else 'yellow')
            a.loft([[(x + d, 10, .6), (x + d, 8.1 + (d + 5.6) * .2 * (i == 1), 4.8), (x + d, 7.6 + (d + 5.6) * .2 * (i == 1), 4.8), (x + d, 9.5, .6)] for d in (-5.6, 0, 5.6)], ('red', 'cloth', 'orange')[i], smooth=20)
    F, L = side(P, P, 0, H, 3); windows_on(a, F, L, (7, 19.6), 4, 4.4, 6.6, 'gbpg'); F, L = side(P, P, 0, H, 2); windows_on(a, F, L, (7, 19.6), 5, 4.4, 6.6, 'gbpg')
    # the open end: floor slab and torn walls
    Q = [(12, -12), (24, -12), (20.5, -4), (24.6, 3), (19, 9), (21, 14), (12, 20)]; a.prism(Q, 1.2, (0, 0, 13), ax='z', mat='conc', ch=.1); wall(a, (12, -12), (27.6, -12), 1.2, jag(a, (0, 25), (4, 20), (7, 13), (11, 11.4), (15.6, 4)), [(3, 8, 3, 10)], 'brick', DEEP); wall(a, (27.6, 20), (12, 20), 1.2, jag(a, (0, 7), (5, 12), (9, 21), (15.6, 26)), [(5, 9.6, 3, 9.6)], 'brick', DEEP); wall(a, (27.6, -12), (27.6, 20), 1.2, jag(a, (0, 4), (8, 1.5), (18, 4), (32, 7)), (), 'brick', DEEP)
    a.shape([(-15.6, .8), (15.6, .8), (15.6, 12.6), (-15.6, 12.6)], (12.1, 4, 0), (90, 0, 90), 'dark'); a.shape([(-15, 14.4), (15, 14.4), (15, H - 1), (-15, H - 1)], (12.1, 4, 0), (90, 0, 90), 'plaster'); a.box(.6, 5, 9.4, (12.2, 10, 14.2), 'wood'); a.box(.5, 4.6, 6, (12.2, -4, 17.6), 'black'); a.box(6, 4, 1.8, (16, 12, 14.2), 'cloth', ch=.3); a.box(1, 4, 4, (13, 12, 14.2), 'wood')
    rebar(a, [(23.6, -11, 13.6), (21, -4.4, 13.6), (24.2, 2.8, 13.6), (19.6, 9, 13.6), (20.6, 13.6, 13.6)], .12, 3); rubble(a, 21, 2, 9.4, 13, 4.6, 16, ('brick', 'conc2', 'plaster'), 5, 'conc2', 3.2); a.pipe([(17, -9, 13), (24, 6, 3)], .5, 'wood', n=5)
    roofstuff(a, -27, 11, -10, 18, H + .15, 6, 8); acunit(a, 6, 5, 4, (-18, 10, H + .2)); acunit(a, 6, 5, 4, (-10, 10, H + .2)); a.box(9, 8, 9, (3, 12, H), 'brick', ch=.1); a.box(9.8, 8.8, .8, (3, 12, H + 9), 'conc', ch=.1); a.door(4, 7.4, (3, 7.9, H + .2)); a.antenna(12, (0, 14, H + 9.8), .22); dish(a, (6, 10, H + 9.8)); laundry(a, (-26, -6, H + 6), (-1.6, -6, H + 6), 5); [a.pipe([(x, -6, H), (x, -6, H + 6.4)], .24, 'steel', n=5) for x in (-26, -1.6)]
    [a.box(1.8, 1.8, 6.4, (x, -26.4, .5), 'gun', ch=.2) for x in (-25, 25)]; a.box(6.4, 2.0, .6, (-16, -20.4, 3), 'wood'); [a.box(.5, 1.8, 2.6, (-16 + d, -20.4, .6), 'gun') for d in (-2.4, 2.4)]; a.crate(3.4, 3, 2.8, (-3, -16.4, .6), 'wood', rot=(0, 0, 12)); a.drum(1.4, 3.8, (1.4, -15.8, .6), 'rust'); a.soot((22, 0, 13), 15, .5); a.soot((14, -12, 20), 9, .5); return a


def n_corner():
    """concrete building of which one corner still stands: slabs, pillars, hanging floors"""
    a = Art('n_corner', 1280, ex=.8, zdust=6); a.fac = 'n'
    with a.at(-1, 2, 0, sc=1.9): _block(a)
    rubble(a, 21, -19, 8, 8, 3, 12, ('conc', 'conc2', 'plaster'), 15, 'conc2', 3.4); rubble(a, -20, -24, 8, 4, 1.6, 7, ('conc', 'conc2'), 16, 'conc2', 2.4)
    with a.at(6, -24.6, .4, rz=6): car(a, 16.5, 7.4, 6, 'char', (-4.8, 1.8))
    a.soot((6, -24, 4), 9, .6); return a


def n_flats():
    """small block of flats with balconies, shell holes in its front"""
    a = Art('n_flats', 1280, ex=.8, zdust=7); a.fac = 'n'; H = 54.; P = rect(-28, 28, -8, 18); g = a.rng
    a.frus(P, P, DEEP, H, 'plaster'); parapet(a, P, H, 1.3, 2, 'conc'); a.prism(inset(P, 1.3), .15, (0, 0, H), ax='z', mat='asph')
    F, L = side(P, P, 0, H, 0)
    with a.frame(F):
        for k in range(1, 4): a.box(L + .5, .9, .7, (L / 2, 13.4 * k, 0), 'conc')
        for k in range(4):
            for i in range(6):
                x, z = 5 + i * 9.2, 13.4 * k + 7.2
                if k == 0 and i in (2, 3): continue
                hole = (i, k) in ((4, 2), (1, 1)); window(a, x, z, 4.8, 7, 'f' if hole else g.choice('ggbplg'), 'white')
                if i % 2 == 0 and k: a.box(8.4, .9, 4.4, (x, z - 5.8, 0), 'conc', ch=.1); a.box(8.4, 3.6, .5, (x, z - 3.6, 4.0), 'paint2' if (i + k) % 3 else 'plaster'); [a.box(.5, 3.6, 4, (x + 4.1 * s, z - 3.6, .2), 'paint2') for s in (-1, 1)]
                if hole: P2 = [(4.6 * q * math.cos(R(30 * j)), 5.2 * q * math.sin(R(30 * j))) for j, q in ((j, g.uniform(.7, 1.15)) for j in range(12))]; a.shape(P2, (x + 1.5, z, 1.06), mat='black'); [a.cbox(1.6, 1.3, .8, (x + 1.5 + q[0] * 1.05, z + q[1] * 1.05, .9), g.choice(('brick', 'conc')), rot=(g.uniform(-30, 30), g.uniform(-30, 30), g.uniform(0, 90)), hi=True) for q in P2]; a.soot((x + 1.5, z + 5, 2), 10, .75)
        doorway(a, L / 2, 8, 10.4, 'glass', True); a.pipe([(1, 0, .6), (1, H, .6)], .45, 'rust', n=6); a.pipe([(L - 1, 0, .6), (L - 1, H, .6)], .45, 'rust', n=6)
    for i, n in ((1, 3), (2, 7), (3, 3)): F, L = side(P, P, 0, H, i); windows_on(a, F, L, [13.4 * k + 7.2 for k in range(4)], n, 4.6, 6.6, 'ggbpgg')
    roofstuff(a, -27, 27, -7, 17, H + .15, 7, 21); a.box(12, 9, 9.6, (-2, 11, H), 'plaster', ch=.1); a.box(13, 10, .9, (-2, 11, H + 9.6), 'conc', ch=.1); a.door(4, 7.6, (-2, 6.4, H + .2)); [acunit(a, 5.4, 4.6, 3.8, (x, 1, H + .2)) for x in (-21, -14, 18)]; tank_up(a, 4, 8, (18, 11, H + 2), 'rust', None); [a.pipe([(18 + 3 * s, 11 + 3 * t, H), (18 + 3 * s, 11 + 3 * t, H + 2.4)], .4, 'rust', n=5) for s in (-1, 1) for t in (-1, 1)]
    a.antenna(15, (-5, 12, H + 10.4), .24); a.antenna(11, (1, 12, H + 10.4), .2); dish(a, (-22, 13, H + .2)); dish(a, (10, 13, H + .2), rz=10)
    rubble(a, 12, -16, 8, 5.4, 2.4, 11, ('brick', 'plaster', 'conc2'), 22, 'conc2', 2.6)
    with a.at(-15, -20.4, .5, rz=-5): car(a, 16.5, 7.4, 6.2, 'paint', (-5, 1.8), glass='glass')
    a.crate(4, 3.4, 3, (24, -20, .6), 'wood', rot=(0, 0, 20)); a.soot((22, -8, 34), 9, .5); return a


def n_gas():
    """petrol station: canopy down at one corner, burnt car at the pumps"""
    a = Art('n_gas', 1280, ex=.8, zdust=5); a.fac = 'n'
    for x in (-13, 7):
        a.prism(rrect(5.4, 24, 2.4, 3), 1.1, (x, -10, .5), ax='z', mat='conc'); a.haz(5.6, .8, (x, -21.6, 1.4), (90, 0, 0))
        for y in (-15, -5):
            a.box(3, 4.6, 7.4, (x, y, 1.6), 'red' if x < 0 else 'white', ch=.25); a.box(3.2, 3.4, 1.8, (x, y, 6.2), 'black', ch=.1); a.box(3.4, 4.8, 1, (x, y, 9), 'white', ch=.2); [a.pipe([(x + 1.6 * s, y + .8, 5.6), (x + 2.8 * s, y + .8, 3.4), (x + 2.6 * s, y - .4, 2), (x + 1.6 * s, y - 1.2, 4.4)], .2, 'rubber', n=5, bend=.8) for s in (-1, 1)]
        a.cyl(1.1, 18, (x, -10, 1), 'white', seg=12); a.cyl(1.7, 1.4, (x, -10, 1.2), 'gun', seg=12)
    with a.at(-3, -10, 18.4, rx=2.5, ry=5):
        C = [(-19, -13.5), (19, -13.5), (19, -1), (14.6, .6), (12.6, 5.4), (7, 6.6), (4.6, 11), (3, 13.5), (-19, 13.5)]; k = lambda q: [(x * q, y * q) for x, y in C]
        a.prism(C, 2.6, ax='z', mat='white', ch=.12); a.prism(k(1.012), 1.1, (0, 0, .7), ax='z', mat='red'); a.prism([(x * .94 - .4, y * .92 - .4) for x, y in C], .16, (0, 0, 2.6), ax='z', mat='roof')
        for i in range(5): u = i / 4; x, y = lerp(5, 17, u), lerp(11.6, 0, u); a.pipe([(x - 2, y - 3, 1.4), (x + 2.4, y + 2.6, 1.2), (x + 5.4 - 2 * u, y + 6, -1.6 - i % 2)], .34, 'rust', n=5, bend=1.6)
        [a.cbox(3, 2, .3, (x, y, z), 'white', rot=(24, 12, x * 20)) for x, y, z in ((9, 11, 0), (15.6, 6.6, -.6))]
        [a.lamp(.9, (x, y, 0), (180, 0, 0), 'glowW', power=.8) for x in (-12,) for y in (-6, 6)]; a.text('FUEL', 2.2, (0, -13.86, 1.3), (90, 0, 0), 'white')
    P = rect(-24, 14, 10, 27); a.frus(P, P, DEEP, 15, 'plaster'); parapet(a, P, 15, 1.2, 1.8, 'red'); a.prism(inset(P, 1.2), .15, (0, 0, 15), ax='z', mat='asph'); F, L = side(P, P, 0, 15, 0)
    with a.frame(F):
        with a.hi(): [a.box(8.4, 8.4, .5, (6 + 9.2 * i, 5.8, 0), 'white') or a.box(7.6, 7.6, .7, (6 + 9.2 * i, 5.8, 0), 'glass' if i % 3 else 'black') or a.box(.35, 7.6, .9, (6 + 9.2 * i, 5.8, 0), 'white') for i in range(3)]
        a.box(5, 9.6, .8, (33.4, 4.8, 0), 'white'); a.box(4, 8.6, 1, (33.4, 4.6, 0), 'glass'); a.box(20, 2.6, .9, (15, 12.2, 0), 'red', ch=.15); a.text('SERVICE', 2.0, (15, 12.2, .95))
    for i, n in ((1, 2), (3, 2), (2, 4)): F, L = side(P, P, 0, 15, i); windows_on(a, F, L, (8.4,), n, 4.4, 4.6, 'gbp')
    acunit(a, 7, 5, 4, (-14, 19, 15.1)); acunit(a, 7, 5, 4, (-4, 19, 15.1)); a.vent(4, 4, 4, (6, 20, 15.2)); roofstuff(a, -23, 13, 11, 26, 15.15, 4, 31)
    a.box(2.4, 2.4, 25, (24, -20, .4), 'gun', ch=.2); a.box(11.6, 2.0, 11, (24, -20, 16), 'red', ch=.3); a.box(10, 2.2, 4, (24, -20, 21.6), 'white'); a.text('GAS', 3.2, (24, -21.14, 23.6), (90, 0, 0), 'red'); a.box(10, 2.2, 3.8, (24, -20, 17), 'black'); a.text('1.89', 2.6, (24, -21.14, 18.9), (90, 0, 0), 'yellow')
    with a.at(19, 4, .5, rz=70): car(a, 16.5, 7.4, 6, 'char', (-4.8, 1.8))
    [a.torus(1.5, .62, (25 + .3 * i, 19, 1.2 + 1.2 * i), 'rubber', 14, 7) for i in range(4)]; a.torus(1.5, .62, (22, 22.6, 1.2), 'rubber', 14, 7); [a.drum(1.4, 3.8, (x, y, .6), m) for x, y, m in ((18.4, 24, 'red'), (21.6, 26, 'rust'), (27, 25, 'yellow'))]; [a.cyl(1.7, .3, (x, y, -.1), 'gun', seg=16) for x, y in ((-3, -26), (3, -26), (20, -4))]; a.soot((19, 4, 3), 13, .7); a.soot((8, -3, 20), 12, .6); return a


def n_adobe():
    """desert house: flat clay cubes around a court, with roof beams, a dome and awnings"""
    a = Art('n_adobe', 1280, ex=.8, zdust=9); a.fac = 'n'; g = a.rng
    def cube(x0, x1, y0, y1, h, z=0, beams=(0,)):
        P = rect(x0, x1, y0, y1, 1.4); Q = inset(P, .7); a.frus(P, Q, DEEP if z == 0 else z, z + h, 'adobe', ch=.5); parapet(a, Q, z + h, 1.7, 1.9, 'adobe', 1); a.prism(inset(Q, 1.7), .2, (0, 0, z + h), ax='z', mat='dirt')
        for i in beams:
            F, L = side(P, Q, z, z + h, i * 2)
            with a.frame(F): [a.cyl(.62, 2.8, (x, h - 2.6, -.6), 'wood', seg=8) for x in [2 + (L - 4) * k / max(1, int(L / 4.6)) for k in range(int(L / 4.6) + 1)]]
        return P, Q
    P, Q = cube(-27, 3, 0, 26, 14.6); P2, Q2 = cube(-27, -9, 9, 26, 13.4, 14.6, (0, 1)); P3, Q3 = cube(4, 27, 8, 26, 12.6)
    for (p, q), i, z0, h, xs in (((P, Q), 0, 0, 14.6, (5, 11, 24)), ((P2, Q2), 0, 14.6, 13.4, (4, 12.6)), ((P2, Q2), 2, 14.6, 13.4, (5, 11)), ((P3, Q3), 0, 0, 12.6, (4.6, 17.6)), ((P, Q), 6, 0, 14.6, (6, 14, 20)), ((P2, Q2), 6, 14.6, 13.4, (5, 11)), ((P3, Q3), 2, 0, 12.6, (4, 11))):
        F, L = side(p, q, z0, z0 + h, i)
        with a.frame(F): [window(a, x, 7.2, 2.9, 4.6, g.choice('bbgp'), 'wood', 'adobe') for x in xs if x < L - 1]
    for x, z, w, y in ((-9.4, 0, 5, -.1), (15.4, 0, 4.6, 7.9), (-20.6, 14.6, 4, 8.9)):
        with a.at(x, y, z), a.hi(): a.box(w + 1.8, .8, 10.8, (0, 0, 0), 'wood'); a.box(w, 1.0, 9.8, (0, 0, 0), 'paint2'); [a.box(.3, 1.2, 9.8, (d * w, 0, 0), 'gun') for d in (-.25, 0, .25)]
    a.sph(7.4, (15.6, 17, 12.6), 'plaster', 20, sc=(1, 1, .86), half=True); a.cyl(8, 1.2, (15.6, 17, 12), 'adobe', seg=22, ch=.3); a.cyl(.5, 2.6, (15.6, 17, 18.6), 'brass', seg=8)
    for k in range(6): a.box(4.4, 2.7, 2.45 * (k + 1) - DEEP, (5.8, -1.6 + 2.6 * k - 6, DEEP), 'adobe', ch=.2)
    a.loft([[(-24, -.6, 11.4), (-24, -11, 8.6), (-24, -11, 8.4), (-24, -.6, 11.2)], [(-16, -.6, 11.2), (-16, -11, 7.7), (-16, -11, 7.5), (-16, -.6, 11)], [(-13, -.6, 11.4), (-13, -11, 8.6), (-13, -11, 8.4), (-13, -.6, 11.2)]], 'red', smooth=30); [a.pipe([(x, -11, 0), (x, -11, 8.8)], .35, 'wood', n=6) for x in (-24, -13)]; a.box(8, 3.6, 3, (-18.6, -6, 0), 'wood', ch=.1); [a.sph(1.4, (-21 + 1.9 * i, -6, 3.6), ('brick', 'rust', 'brick', 'orange')[i], 10) for i in range(4)]
    laundry(a, (-26, 4, 21), (-1, 4, 20.4), 6, 5); [a.pipe([(x, 4, 14.6), (x, 4, 21.4)], .24, 'wood', n=5) for x in (-26, -1)]; a.cyl(2.7, 5, (-3, 20, 16), 'rust', seg=16); [a.box(.5, .5, 1.6, (-3 + 2 * s, 20 + 2 * t, 14.8), 'gun') for s in (-1, 1) for t in (-1, 1)]; dish(a, (-14, 22, 28.4)); a.antenna(9, (-24, 22, 28), .2); a.box(5, 3, .3, (-22, 14, 28.4), 'red', rot=(0, 0, 12), hi=True)
    # court wall with a gate, jars, a tree stump of a palm
    W = 29
    wall(a, (-W, -28), (-7, -28), 1.8, jag(a, (0, 7.4), (15, 7.4), (18, 5), (22, 6.4), amp=.4), (), 'adobe'); wall(a, (1, -28), (W, -28), 1.8, jag(a, (0, 6.4), (10, 7), (16, 3), (20, 1.6), (28, 4), amp=.5), (), 'adobe'); wall(a, (W, -28), (W, 8), 1.8, jag(a, (0, 4), (12, 7), (36, 7.4), amp=.4), (), 'adobe'); wall(a, (-W, 0), (-W, -28), 1.8, jag(a, (0, 7.4), (12, 7), (16, 2), (21, 2.4), (28, 7.4), amp=.5), (), 'adobe')
    [a.lathe([(0, 0), (1.3, .2), (2, 2), (1.6, 3.8), (.8, 4.6), (1, 5)], 14, (x, y, 0), mat='brick') for x, y in ((9, -3), (13, -5), (10.6, -7.6))]; rubble(a, 20, -23, 7, 5, 1.6, 8, ('adobe', 'plaster'), 7, 'dirt', 2.2); a.pipe([(20, -8, 0), (20.6, -8, 9), (22.2, -7, 17)], 1.3, 'wood', n=8, r2=.9, bend=3)
    for i in range(11):
        b = R(360 / 11 * i + 9 * (i % 3)); u, v = Vector((math.cos(b), math.sin(b), 0)), Vector((-math.sin(b), math.cos(b), 0)); L = 10 + (i * 7 % 4); c = Vector((22.2, -7, 17.2)); R1 = []
        for t, w, z in ((0, .4, 0), (.22, 1.5, 1.5), (.5, 1.9, 1.3), (.78, 1.3, -1.4), (1, .12, -5.4)): p = c + u * L * t + UP * (z - (i % 2) * 2.4 * t); R1.append([p - v * w - UP * .5 * w, p + UP * .12, p + v * w - UP * .5 * w, p - UP * .12])
        a.loft(R1, 'cloth', smooth=10)
    a.soot((-2, 0, 14), 7, .4); return a


def n_adobe2():
    """shelled desert house: torn clay walls, a broken dome, roof beams fallen in"""
    a = Art('n_adobe2', 1280, ex=.8, zdust=9); a.fac = 'n'; W, D = 22, 17
    hs = lambda *x: [(s, s + 3.4, 5, 10) for s in x]; a.box(2 * W, 2 * D, .4, (-3, 3, -.1), 'dirt')
    with a.at(-3, 3, 0):
        wall(a, (-W, -D), (W, -D), 2.2, jag(a, (0, 25), (9, 26), (14, 17), (19, 14), (26, 15.6), (31, 8), (36, 3), (44, 4.4), amp=.9), hs(4, 32) + [(16, 21, DEEP, 10.4), (5, 8.4, 17, 21.4)], 'adobe', frame='wood'); wall(a, (W, -D), (W, D), 2.2, jag(a, (0, 5), (6, 10), (14, 14.6), (34, 15), amp=.7), hs(12, 24), 'adobe'); wall(a, (W, D), (-W, D), 2.2, jag(a, (0, 15), (12, 14.4), (17, 8), (22, 9), (28, 20), (44, 26), amp=.9), hs(6, 34) + [(34, 37.4, 17, 21.4)], 'adobe'); wall(a, (-W, D), (-W, -D), 2.2, jag(a, (0, 26), (12, 27), (18, 24), (34, 25), amp=.6), hs(8, 22) + [(8, 11.4, 17, 21.4)], 'adobe')
        wall(a, (1, D), (1, -4), 1.6, jag(a, (0, 14), (8, 14.6), (14, 10), (21, 4), amp=.8), (), 'adobe'); a.prism([(-W, -D), (-6, -D), (-7.6, -9), (-3, -4), (-5, 3), (-1, 9), (-3, D), (-W, D)], 1.4, (0, 0, 13.4), ax='z', mat='adobe', ch=.2); a.prism([(-W + 1, -D + 1), (-8, -D + 1), (-9, -9), (-5, -4), (-7, 3), (-3, 9), (-5, D - 1), (-W + 1, D - 1)], .2, (0, 0, 14.8), ax='z', mat='dirt')
        [a.pipe([(x, y0, 13.2), (x + 1, y1, z)], .7, 'wood', n=7) for x, y0, y1, z in ((-4, 15, -12, 5), (4, 15.6, -2, 2), (8, 15.6, 2, 10), (12.4, 15.8, -14, 13.6), (16.6, 15.8, -8, 9))]; [a.cyl(.62, 3, (-W + 3 + 4.4 * i, -D - 1.6, 23), 'wood', rot=(-90, 0, 0), seg=8) for i in range(3)]
        a.lathe([(9.2, 13)] + [(9.2 * math.cos(R(t)), 13.4 + 7.4 * math.sin(R(t))) for t in (0, 18, 36, 54, 70)] + [(8.2 * math.cos(R(t)), 13.2 + 6.4 * math.sin(R(t))) for t in (70, 54, 36, 18, 0)], 14, (11.6, 6, 0), mat='plaster', a0=-20, a1=215)
        rubble(a, 11, -7, 11, 9, 5, 18, ('adobe', 'plaster', 'brick'), 6, 'dirt', 3.4); rubble(a, -9, -5, 8, 8, 2.4, 8, ('adobe', 'plaster'), 7, 'dirt', 2.4); a.soot((4, -8, 12), 16, .5); a.soot((-14, -17, 21), 6, .6)
    rubble(a, 23, -20, 6, 7, 2, 8, ('adobe', 'plaster'), 8, 'dirt', 2.6); wall(a, (-29, -28), (-6, -28), 1.8, jag(a, (0, 7), (9, 7), (13, 2), (23, 5), amp=.5), (), 'adobe'); wall(a, (-29, -14), (-29, -28), 1.8, jag(a, (0, 2), (6, 7), (14, 7), amp=.4), (), 'adobe'); a.crate(4, 3.4, 3.2, (-20, -21, 0), 'wood', rot=(0, 0, 24)); a.drum(1.5, 4, (-14, -20, 0), 'rust'); a.drum(1.5, 4, (4, -21, 1.4), 'rust', rot=(90, 0, 40)); return a


def n_barn():
    """farm: a timber barn with a rusty roof, a silo and a yard fence"""
    a = Art('n_barn', 1280, ex=.8, zdust=7); a.fac = 'n'; P = rect(-27, 11, -4, 22); H = 15.
    a.frus(P, P, DEEP, H, 'wood'); a.frus(inset(P, -.6), inset(P, -.5), DEEP, 2., 'stone'); ym = 9.
    prof = [(-4, H), (22, H), (17.6, H + 11), (ym, H + 16), (.4, H + 11)]; a.prism(prof, 38, (-8, 0, 0), ax='x', mat='wood')
    for s in (-1, 1):
        E = [(ym + s * 14.4, H - 1.4), (ym + s * 8.6, H + 11), (ym, H + 16)]
        for (y0, z0), (y1, z1) in zip(E, E[1:]):
            p0, px, py = ((-28.6, y0, z0 + .5), (12.6, y0, z0 + .5), (-28.6, y1, z1 + .5)) if s < 0 else ((12.6, y0, z0 + .5), (-28.6, y0, z0 + .5), (12.6, y1, z1 + .5)); L = math.dist(p0, py)
            with a.frame(Art.on(p0, px, py)):
                a.box(41.2, L + .5, .7, (20.6, L / 2, -.4), 'rust')
                with a.hi(): [a.box(.5, L + .4, .5, (.6 + 1.6 * i, L / 2, .2), 'rust') for i in range(26)]; [a.box(6.2, L * .6, .35, (4 + 9.4 * i, L * .5, .5), 'paint2' if i % 2 else 'rust', rot=(0, 0, a.rng.uniform(-3, 3))) for i in range(4)]
                if s < 0 and z0 > H + 5: a.shape([(3.8 * q * math.cos(R(30 * j)), 3. * q * math.sin(R(30 * j))) for j, q in ((j, a.rng.uniform(.7, 1.15)) for j in range(12))], (27, L * .5, .95), mat='black')
    F, L = side(P, P, 0, H, 0)
    with a.frame(F):
        with a.hi(): [a.box(.35, H, .35, (1 + 1.55 * i, H / 2, 0), 'char') for i in range(24)]
        for s in (-1, 1): a.box(8.4, 12, .8, (19 + 4.4 * s, 6.2, 0), 'red', ch=.1); [a.box(8.4, .9, .5, (19 + 4.4 * s, z, .8), 'white') for z in (.9, 6.2, 11.6)]; a.box(13.4, .9, .5, (19 + 4.4 * s, 6.2, .8), 'white', rot=(0, 0, 38 * s))
        window(a, 6, 7.4, 4, 4, 'b'); window(a, 33, 7.4, 4, 4, 'p')
    F, L = side(P, P, 0, H, 3)
    with a.frame(F): window(a, 7, 7.4, 4, 4, 'b'); window(a, 19, 7.4, 4, 4, 'p'); a.box(5, 6, .8, (13, H + 6, 0), 'red', ch=.1); a.box(1, 1, 5, (13, H + 13, 0), 'wood')
    tank_up(a, 7, 40, (20, 13, 0), 'steel', None, .5, 22, 7); a.lathe([(8, DEEP), (8, 1.6), (7, 2)], 22, (20, 13, 0), mat='conc2'); a.ladder(33, 2, (20, 5.6, 1)); a.pipe([(20, 13, 40), (10, 11, 34)], .9, 'rust', n=8)
    for p, q, u in (((-29, -28), (-4, -28), 5), ((6, -28), (29, -28), 5), ((29, -28), (29, 4), 6), ((-29, -28), (-29, -6), 4)):
        p, q = Vector((*p, 0)), Vector((*q, 0)); n = (q - p).normalized(); [a.box(.9, .9, 5.6 - DEEP, (*p.lerp(q, i / u)[:2], DEEP), 'wood', rot=(a.rng.uniform(-5, 5), a.rng.uniform(-5, 5), 0)) for i in range(u + 1)]; [a.pipe([p + UP * z, q + UP * (z + a.rng.uniform(-.8, .3))], .38, 'wood', n=5) for z in (2.4, 4.6)]
    for x, y, r in ((-20, -13, 0), (-13.6, -12, 10), (-17, -12.6, 4)): a.cyl(3, 5.4, (x - 2.7, y, 3.0 if r != 4 else 8.2), 'straw', rot=(0, 90, r), seg=18)
    with a.at(16, -15, 0, rz=24):
        a.box(12, 4, 4, (0, 0, 3), 'rust', ch=.4); a.box(5, 5.6, 5.4, (-4.4, 0, 6.4), 'glass', ch=.2); a.box(6, 6.4, .6, (-4.4, 0, 11.6), 'red', ch=.2); a.cyl(.4, 5, (3.6, 1, 6.6), 'rust', seg=8)
        for s in (-1, 1): a.cy(3.8, 2.2, (-4.6, 3.9 * s, 3.8), 'rubber', seg=18); a.cy(2, 2.4, (-4.6, 3.9 * s, 3.8), 'yellow', seg=14); a.cy(2, 1.4, (5, 3. * s, 2), 'rubber', seg=14); a.cy(1, 1.6, (5, 3. * s, 2), 'yellow', seg=12)
    a.soot((0, -4, H + 12), 7, .4); return a


# ---------------------------------------------------------------------------------------------------- one tile
def p_remains():
    """what is left of a house: chimney, a corner of two walls, rubble"""
    a = Art('p_remains', 1024, ex=.7, zdust=5); a.fac = 'n'; a.prism([(-14, -13), (12, -14), (14, 10), (6, 14), (-14, 13)], .5, (0, 0, -.2), ax='z', mat='conc2')
    wall(a, (13.4, 12.6), (-13.4, 12.6), 1.6, jag(a, (0, 3), (5, 9), (10, 12), (14, 19), (26.8, 24), amp=1), [(7, 11.4, 4, 10), (17, 21.4, 4, 10), (19, 23, 16, 21)], 'brick', glass=None); wall(a, (-13.4, 12.6), (-13.4, -12), 1.6, jag(a, (0, 24), (8, 17), (13, 12), (18, 5), (24.6, 2), amp=1), [(5, 9.4, 4, 10)], 'brick'); a.prism([(-13, 12), (2, 12), (-3, 7), (-6, 1), (-13, -1)], 1.1, (0, 0, 12.4), ax='z', mat='wood')
    a.box(6, 4.6, 34, (-2, 9.4, 0), 'brick', ch=.15); a.box(9, 6, 7.6, (-2, 8.4, 0), 'stone', ch=.3); a.box(4.4, 1.2, 4.6, (-2, 5.2, .6), 'black'); a.box(7, 5.6, 1.1, (-2, 9.4, 34), 'conc2', ch=.1); a.cyl(1, 2, (-2, 9.4, 35), 'rust', seg=8)
    rubble(a, 6, -3, 8.6, 8.6, 3.4, 14, ('brick', 'plaster', 'conc2'), 3, big=2.8); rubble(a, -8, -6, 5, 5, 1.6, 5, ('brick', 'plaster'), 4, big=2); [a.pipe([p, q], .5, 'wood', n=5) for p, q in (((-11, -8, .6), (3, -2, 7)), ((9, 8, 8), (12, -9, 1)), ((2, -11, .8), (12, -4, 5)))]; a.soot((-2, 6, 8), 9, .55); a.soot((4, -2, 3), 10, .4); return a


# ---------------------------------------------------------------------------------------------------- tall blocks, three by two tiles
def storeys(a, P, z0, n, fh, bays, mat='plaster', pick='ggggbgp', w=.56, h=.54, bal=(), slab='conc', fr='paint2', skip=lambda i, b, k: False):
    """floors with windows on all sides of an outline; bays: windows on each side; bal: sides with balconies"""
    H = z0 + n * fh; a.frus(P, P, DEEP * 3 if z0 < 1 else z0, H, mat)
    for i in range(len(P)):
        F, L = side(P, P, z0, H, i); b = bays[i % len(bays)]; bw = (L - 3) / b
        with a.frame(F):
            for k in range(n):
                a.box(L + .4, 1.0, .7, (L / 2, k * fh, 0), slab, hi=True)
                for j in range(b):
                    if skip(i, j, k): continue
                    x, z = 1.5 + (j + .5) * bw, (k + .54) * fh; window(a, x, z, bw * w, fh * h, a.rng.choice(pick), fr, slab)
                    if i in bal and j % 2 == 0 and k: a.box(bw * .96, .8, 4.2, (x, z - fh * .43, 0), slab); a.box(bw * .96, fh * .28, .5, (x, z - fh * .27, 3.8), 'plaster' if (j + k) % 3 else 'paint2'); [a.box(.5, fh * .28, 3.8, (x + s * bw * .46, z - fh * .27, .2), 'paint2') for s in (-1, 1)]
            for x in (.8, L - .8): a.box(1.6, n * fh, .8, (x, n * fh / 2, 0), slab)
    return H


def rooms(a, P, z, h, sides, g, dark=()):
    """closed core of a storey behind its broken edge: plastered walls with doorways; the sides in dark stand behind windows"""
    a.prism(P, h, (0, 0, z), ax='z', mat='plaster')
    for k in dark:
        W, L = side(P, P, z, z + h, k)
        with a.frame(W): a.box(L, h - .1, .3, (L / 2, 0, 0), 'black')
    for k in sides:
        W, L = side(P, P, z, z + h, k); n = max(1, int(L / 11))
        if L < 5: continue
        with a.frame(W):
            a.box(L, 2.2, .3, (L / 2, 0, 0), 'char', hi=True)
            for j in range(n):
                x = (j + .5) * L / n; o = g.random(); a.box(4.4 if o < .6 else 7, h * .74 if o < .6 else h * .8, .35, (x, .1, 0), 'black')
                if o < .3: a.box(3.8, h * .7, .3, (x + 3.4, .1, 1.7), 'wood', rot=(0, -64, 0), hi=True)


def shell(a, P, z, n, fh, mat, cuts, seed=1):
    """upper floors torn open at the front right corner: P = rectangle (x0, x1, y0, y1); cuts = how far each floor is bitten off"""
    x0, x1, y0, y1 = P; g = random.Random(seed)
    def cut(c): return [(x0, y0), (x1 - c * 1.2, y0), (x1 - c * .9, y0 + c * .3), (x1 - c * .4, y0 + c * .4), (x1 - c * .24, y0 + c * .8), (x1, y0 + c), (x1, y1), (x0, y1)]
    a.prism(inset(rect(*P), .8), .3, (0, 0, z), ax='z', mat='conc2'); mess(a, rect(*P), cut(cuts[0]), z + .3, g, 2, 0)
    for k, cc in enumerate(cuts):
        zz = z + k * fh; Q = cut(cc); T = torn(Q, 1, 5, g, 2., 1.); a.prism(T, 1.5, (0, 0, zz - .7), ax='z', mat='conc2', ch=.1); a.prism(torn(Q, 1, 5, g, 3., 1.4, 2.4), .3, (0, 0, zz + .6), ax='z', mat=('wood', 'tile', 'conc')[(k + seed) % 3])
        I = [(x0, y0), (Q[1][0] - 9, y0), (Q[2][0] - 8, Q[2][1] + 7), (Q[3][0] - 7, Q[3][1] + 8), (Q[4][0] - 8, Q[4][1] + 7), (x1, Q[5][1] + 9), (x1, y1), (x0, y1)]; rooms(a, I, zz + .7, fh - 1.4, (1, 2, 3, 4), g, (0, 5, 6, 7)); mess(a, Q, I, zz + .9, g, 2, 2)
        for t in (2, 3): (p, q), (u, v) = Q[t], I[t]; wall(a, (u - (p - u) * .2, v - (q - v) * .2), (u + (p - u) * .85, v + (q - v) * .85), .8, jag(a, (0, zz + fh - .8), (5, zz + fh * .7), (12, zz + 2), amp=1.2), [], g.choice(('plaster', 'brick')), zz, step=1.5)
        for (p, q, b, e) in ((Q[7], Q[0], 3, 0), (Q[6], Q[7], 5, 0), (Q[0], (Q[1][0] - g.uniform(0, 2), y0), max(1, int((Q[1][0] - x0) / 11)), 1), ((x1, Q[5][1] + g.uniform(0, 2)), Q[6], max(1, int((y1 - Q[5][1]) / 12)), -1)):
            L = math.dist(p, q); w = L / b; J = [g.uniform(-1.4, 1.4) for _ in range(40)]
            def top(s, z1=zz + fh, L=L, e=e, J=J): d = L - s if e > 0 else s if e < 0 else 99; return z1 if d > 6 else z1 - (6 - d) / 6 * fh * .8 + J[int(s * 2) % 40]
            wall(a, p, q, 1.6, top, [((j + .5) * w - w * .28, (j + .5) * w + w * .28, zz + fh * .27, zz + fh * .81) for j in range(b)], mat, zz + .6, 'paint2', 'glass' if k < 1 else None, 1.7 if e else 5)
        rebar(a, [(x + g.uniform(-.6, .3), y + g.uniform(0, .6), zz) for x, y in T[2:-3][::2]], .15, 3.8); a.soot((x1 - cc * .5, y0 + cc * .4, zz + fh * .7), cc + 5, .45)
    zt = z + len(cuts) * fh; cc = cuts[-1]; R = [(x0, y0), (x1 - cc * 1.25, y0), (x1 - cc * .8, y0 + cc * .5), (x1 - cc * .3, y0 + cc * .9), (x1, y0 + cc * 1.05), (x1, y1), (x0, y1)]; T = torn(R, 1, 4, g, 2.2, 1.1); a.prism(T, 1.6, (0, 0, zt - .2), ax='z', mat='asph', ch=.1); rebar(a, [(x, y, zt + .4) for x, y in T[2:-3][::2]], .15, 3.8)
    for p, q in ((R[0], (R[1][0] - 3, y0)), (R[6], R[0]), (R[5], R[6]), ((x1, R[4][1] + 3), R[5])): wall(a, p, q, 1.4, lambda s: zt + 3.4, [], 'conc', zt + 1, step=9)
    return zt


def c_tower():
    """tall office block, the upper floors torn open at one corner"""
    a = Art('c_tower', 1536, ex=1.2, zdust=12); a.fac = 'n'; P = rect(-28, 28, -24, 22); fh = 12.
    a.prism(inset(P, -4), 12.8, (0, 0, -12), ax='z', mat='conc2', ch=.2); H = storeys(a, P, 0, 7, fh, (5, 4, 5, 4), 'conc', 'ggggggbpl', skip=lambda i, b, k: k == 0 and i in (0, 1))
    for i, n in ((0, 5), (1, 4)):
        F, L = side(P, P, 0, 12, i)
        with a.frame(F): [a.box((L - 4) / n - 1.4, 8.6, .6, (2 + (j + .5) * (L - 4) / n, 5.2, 0), 'glass' if (i + j) % 3 else 'black') for j in range(n)]; a.box(L * .5, 1.2, 6, (L / 2, 10.8, 0), 'conc', ch=.2); [a.box(1, 10.6, 1, (L / 2 + s * L * .22, 5.2, 4.6), 'steel') for s in (-1, 1)]
    zt = shell(a, (-28, 28, -24, 22), H, 3, fh, 'conc', (11, 18, 27), 3)
    a.box(17, 15, 11, (-15, 10, zt), 'plaster', ch=.2); a.box(18.4, 16.4, 1.2, (-15, 10, zt + 11), 'conc2', ch=.2); a.door(4.4, 8, (-13, 2.4, zt + 1.4)); [acunit(a, 7, 6, 5, (x, y, zt + 1.4)) for x, y in ((4, 14), (13, 14))]; a.truss((-15, 10, zt + 12), (-15, 10, zt + 34), 3, 3, 6, .4, 'red'); a.sph(1.1, (-15, 10, zt + 35), 'glowR', 8); a.light((-15, 8, zt + 35), 'glowR', 1.4, 2); a.antenna(14, (-21, 14, zt + 12), .3); roofstuff(a, -27, 6, -22, 0, zt + 1.4, 4, 5)
    rubble(a, 24, -26, 9, 6, 5, 16, ('conc', 'conc2', 'plaster'), 7, 'conc2', 4); a.soot((-27, -23, 44), 12, .6); a.soot((8, -24, 62), 10, .6); return a


def c_flats():
    """long block of flats, a shell has taken out the middle of its top floors"""
    a = Art('c_flats', 1536, ex=1.2, zdust=12); a.fac = 'n'; fh = 13.; g = a.rng; a.prism(inset(rect(-44, 44, -14, 20), -4), 12.8, (0, 0, -12), ax='z', mat='conc2', ch=.2)
    H = storeys(a, rect(-44, 44, -14, 20), 0, 3, fh, (9, 3, 9, 3), 'plaster', 'ggggbpl', bal=(0,), skip=lambda i, b, k: k == 0 and i == 0 and b == 4)
    A = storeys(a, rect(-44, -9, -14, 20), H, 2, fh, (4, 3, 3, 3), 'plaster', 'gggbpf', bal=(0,)); B = storeys(a, rect(13, 44, -14, 20), H, 1, fh, (3, 3, 3, 3), 'plaster', 'gggbpf', bal=(0,))
    zt = shell(a, (13, 44, -14, 20), B, 1, fh, 'plaster', (13,), 9)
    for x0, x1, z in ((-44, -9, A),): Q = rect(x0, x1, -14, 20); parapet(a, Q, z, 1.4, 2, 'conc'); a.prism(inset(Q, 1.4), .15, (0, 0, z), ax='z', mat='asph'); roofstuff(a, x0 + 1, x1 - 1, -12, 18, z + .15, 6, 11); a.box(11, 9, 9.6, (-26, 12, z), 'plaster', ch=.1); a.box(12, 10, .9, (-26, 12, z + 9.6), 'conc', ch=.1); a.door(4, 7.6, (-26, 7.4, z + .2)); [acunit(a, 5.4, 4.6, 4, (x, -4, z + .2)) for x in (-39, -31, -16)]; a.antenna(15, (-29, 13, z + 10.4), .26); a.antenna(11, (-23, 13, z + 10.4), .22); dish(a, (-14, 12, z + .2), 2.2)
    # the gap: floor slabs, party walls with wallpaper, rubble on the third floor
    G = [(-9, -14), (-3, -13), (0, -4), (5, 2), (13, 4), (13, 20), (-9, 20)]; T = torn(G, 1, 4, g, 2., 1.); a.prism(T, 1.4, (0, 0, H + fh - .6), ax='z', mat='conc2', ch=.1); a.prism(torn(G, 1, 4, g, 3, 1.4, 2.6), .3, (0, 0, H + fh + .6), ax='z', mat='wood'); rebar(a, [(x, y, H + fh) for x, y in T[2:-3][::2]], .15, 3.6); a.prism(rect(-9, 13, -14, 20), .4, (0, 0, H), ax='z', mat='tile'); mess(a, rect(-9, 13, -14, 20), [(-9, 6), (13, 6), (13, 20), (-9, 20)], H + .4, g, 2, 3); mess(a, G, [(-9, 16), (13, 16), (13, 20), (-9, 20)], H + fh + .8, g, 2, 3); [a.box(1.6, 1.6, 12.6, (x, y, H), 'conc') for x, y in ((-2, 4), (6, 10), (0, 17), (10, 17))]; wall(a, (13, 20), (-9, 20), 1.6, jag(a, (0, H + 26), (6, H + 19), (12, H + 22), (22, H + 26), amp=1.6), [(3, 8, H + 4, H + 10), (13, 18, H + 4, H + 10)], 'plaster', H, step=3)
    for x, s, m in ((-8.9, 90, 'red'), (12.9, -90, 'plaster')): a.shape([(-15, .8), (17, .8), (17, 12), (-15, 12)] if s > 0 else [(-17, .8), (15, .8), (15, 12), (-17, 12)], (x, 0, H + .3), (90, 0, s), 'plaster' if m == 'red' else 'wood', .06)
    rubble(a, 2, -4, 9, 9, 4, 14, ('conc', 'conc2', 'plaster', 'brick'), 12, 'conc2', 3.4)
    F, L = side(rect(-44, 44, -14, 20), rect(-44, 44, -14, 20), 0, 39, 0)
    with a.frame(F): doorway(a, L / 2, 8.6, 10.4, 'glass', True); [a.pipe([(x, 0, .8), (x, 39, .8)], .5, 'rust', n=6) for x in (9.8, 39, 58, 78)]
    rubble(a, 4, -21, 14, 6, 4, 18, ('conc', 'conc2', 'plaster', 'brick'), 13, 'conc2', 3.4)
    with a.at(-26, -23, .6, rz=4): car(a, 16.5, 7.4, 6.2, 'paint', (-5, 1.8), glass='glass')
    a.soot((2, -14, H + 6), 17, .7); a.soot((-36, -14, 30), 9, .6); a.soot((30, -14, H + 12), 10, .5); return a


def c_ruin():
    """gutted office block, floors showing where the front has come down"""
    a = Art('c_ruin', 1536, ex=1.2, zdust=12); a.fac = 'n'; fh = 13.5; X = -42; g = random.Random(5); a.prism([(-46, -26), (30, -26), (46, -6), (46, 28), (-46, 28)], 12.6, (0, 0, -12), ax='z', mat='conc2', ch=.2)
    F = [[(X, -22), (20, -22), (28, -8), (40, 0), (42, 24), (X, 24)], [(X, -22), (8, -22), (14, -12), (26, 0), (38, 24), (X, 24)], [(X, -22), (-6, -22), (-1, -12), (12, 2), (24, 24), (X, 24)], [(X, -22), (-20, -22), (-13, -8), (-3, 4), (8, 24), (X, 24)], [(X, -19), (-30, -14), (-22, 0), (-10, 10), (-6, 24), (X, 24)]]
    # floors: a broken slab with bent bars, what is left of its covering, pillars below
    for i, f in enumerate(F):
        T = torn(f, 1, 4, g); z = fh * (i + 1); a.prism(T, 1.7, (0, 0, z - 1.7), ax='z', mat='conc2', ch=.12); a.prism(torn(f, 1, 4, g, 3.4, 1.9, 3.2), .3, (0, 0, z - .06), ax='z', mat=('tile', 'conc', 'wood', 'conc', 'asph')[i])
        for x in range(-38, 40, 13):
            for y in (-19, 0, 20):
                if (i == 0 or inside(F[i - 1], x, y)) and inside(f, x - 1, y + 1): a.box(2.2, 2.2, fh - 1.6, (x, y, fh * i - .1), 'conc', ch=.1)
                elif i and inside(F[i - 1], x - 2, y + 2): h = g.uniform(2, 7); a.box(2.2, 2.2, h, (x, y, fh * i - .1), 'conc', ch=.1, tp=(.8, .7)); rebar(a, [(x + u, y + v, fh * i + h) for u in (-.7, .7) for v in (-.7, .7)], .13, 2.6)
        rebar(a, [(x + g.uniform(-.8, .3), y + g.uniform(0, .8), z - .9) for (x, y) in T[2:-2][::2]], .15, 4.4)
    # rooms behind the broken edge: walls set back from it, with doorways
    for i in range(4): P = [(x - 3 * (k in (1, 2, 3, 4)), y + 9 * (k in (0, 1, 2))) for k, (x, y) in enumerate(F[i])]; rooms(a, P, fh * i + .1, fh - 1.9, range(4), g, (4, 5)); a.soot((P[2][0], P[2][1] - 2, fh * i + 10), 17, .5)
    # party walls, desks, cabinets and fallen plaster on the open part of every floor
    for i in range(5): mess(a, F[i - 1] if i else [(X, -22), (30, -22), (40, 0), (42, 24), (X, 24)], F[i], fh * i + .2, g)
    for i, t, h, m in ((0, 1.35, 9, 'brick'), (1, .5, 9, 'plaster'), (1, 2.4, 10, 'brick'), (2, .45, 10, 'plaster'), (2, 1.6, 8, 'plaster'), (3, 1.3, 9, 'brick'), (3, 2.5, 10, 'plaster'), (4, .6, 8, 'plaster'), (4, 1.7, 10, 'brick')):
        (x0, y0), (x1, y1) = F[i][1 + int(t)], F[i][2 + int(t)]; L = math.dist((x0, y0), (x1, y1)); u, v = (y1 - y0) / L, -(x1 - x0) / L; x, y = lerp(x0, x1, t % 1), lerp(y0, y1, t % 1); z = fh * i; lo = F[i - 1] if i else [(X, -22), (30, -22), (40, 0), (42, 24), (X, 24)]; r = 13
        while r > 3 and not inside(lo, x + u * r, y + v * r): r -= 1
        wall(a, (x - u * 3, y - v * 3), (x + u * (r - 1), y + v * (r - 1)), .8, jag(a, (0, z + h + 2), (5, z + h), (r + 2, z + 1.6), amp=1.2), [(4.6, 8, z, z + 7.6)] if r > 10 else [], m, z, step=1.5)
    wn = [(s, s + 6.4, fh * k + 4, fh * k + 10.6) for s in (3.4, 13.4, 23.4, 33.4, 43.4, 53.4, 63.4, 73.4) for k in range(5)]
    wall(a, (42, 24.4), (X, 24.4), 1.5, jag(a, (0, 14), (10, 32), (24, 40), (40, 56), (60, 68), (84, 70), amp=2.4), wn, 'plaster', glass='glass', step=2.2); wall(a, (X - .6, 24), (X - .6, -22), 1.5, jag(a, (0, 70), (22, 66), (32, 58), (46, 52), amp=2.4), [w for w in wn if w[1] < 44], 'plaster', glass='glass', step=2.2); wall(a, (X, -22.6), (20, -22.6), 1.5, jag(a, (0, 52), (10, 44), (20, 28), (34, 15), (62, 5), amp=2.4), [w for w in wn if w[1] < 58], 'plaster', glass='glass', step=2.2)
    rubble(a, 24, -20, 22, 11, 9, 24, ('conc', 'conc2', 'plaster', 'brick'), 7, 'conc2', 5.4); rubble(a, -14, -26, 16, 4, 3, 12, ('conc', 'conc2', 'plaster'), 8, 'conc2', 3.4)
    # pieces of floor that hang from their bars
    for Q, p, r in (([(-14, 0), (14, 0), (12, 16), (-10, 18)], (20, -16, 14), (-34, 20, 0)), ([(-9, 0), (8, 0), (9, 12), (-8, 10)], (-6, -10, 30), (-46, 12, 8)), ([(-6, 0), (7, 0), (5, 9), (-5, 8)], (30, -5, 10), (-58, -8, 50)), ([(-5, 0), (5, 0), (4, 8), (-5, 7)], (-15, -9, 52), (-62, 4, 40))): a.prism(torn(Q, 0, 3, g, 3, .8), 1.6, p, ax='z', mat='conc2', rot=r, ch=.1)
    rubble(a, 37, -7, 8, 6, 3, 9, ('conc', 'conc2', 'brick'), 9, 'conc2', 3); zt = fh * 5 + .2; acunit(a, 8, 6, 5, (-32, 14, zt), fans=2); a.cyl(1.2, 3.4, (-20, 17, zt), 'girder', seg=10); a.pipe([(-37, 4, zt), (-37, 4, zt + 4), (-34.5, 4, zt + 5)], .6, 'rust', n=7)
    a.soot((-6, -20, 40), 26, .5); a.soot((-30, -22, 30), 12, .6); a.soot((14, -4, 28), 16, .45); a.soot((-14, 8, 66), 14, .5); return a


def c_office():
    """modern glass office: two wings of different height on a shared ground floor, panes blown out"""
    a = Art('c_office', 1536, ex=1.2, zdust=12); a.fac = 'n'; g = a.rng; a.prism(rect(-47.5, 47.5, -24, 27.5, 3), 12.8, (0, 0, -12), ax='z', mat='conc2', ch=.2)
    def glass(P, z0, n, fh, bw=6.4):
        H = z0 + n * fh; a.frus(P, P, z0, H, 'dark')
        for i in range(len(P)):
            F, L = side(P, P, z0, H, i); b = max(1, round(L / bw)); w = L / b
            with a.frame(F):
                for k in range(n):
                    a.box(L + 1.4, 2.2, 1.2, (L / 2, k * fh + 1.1, 0), 'white', ch=.1)
                    for j in range(b):
                        q = g.random(); x, z = (j + .5) * w, k * fh + 2.2 + (fh - 2.2) / 2; a.box(w - .5, fh - 2.5, .5, (x, z, 0), 'black' if q < .13 else 'glowW' if q > .97 else 'glass', hi=True)
                        if q < .13: a.shape([(-w * .46, -fh * .38), (w * .2, -fh * .38), (-w * .1, -fh * .1), (-w * .46, fh * .1)], (x, z, .54), mat='glass')
                        if q > .97: a.light((x, z, 2), 'glowW', .7, 1.)
                with a.hi(): [a.box(.45, n * fh, .9, (j * w, n * fh / 2, 0), 'steel') for j in range(b + 1)]
        parapet(a, P, H, 1.5, 2.4, 'white'); a.prism(inset(P, 1.5), .16, (0, 0, H), ax='z', mat='roof'); return H
    P0 = rect(-44, 44, -18, 24); a.frus(P0, P0, 0, 13, 'conc'); parapet(a, P0, 13, 1.4, 1.8, 'white'); a.prism(inset(P0, 1.4), .16, (0, 0, 13), ax='z', mat='asph')
    for i, n in ((0, 9), (1, 4), (2, 9), (3, 4)):
        F, L = side(P0, P0, 0, 13, i)
        with a.frame(F): [a.box(L / n - 2, 9, .6, ((j + .5) * L / n, 5.6, 0), 'glass' if g.random() > .25 else 'black') for j in range(n) if not (i == 0 and j == 4)]; a.box(L, 1.6, 1.4, (L / 2, 12, 0), 'white')
    with a.frame(side(P0, P0, 0, 13, 0)[0]): a.box(16, 1.2, 9, (44, 11.4, 0), 'white', ch=.2); [a.box(1.1, 11, 1.1, (44 + 7 * s, 5.5, 7.6), 'steel') for s in (-1, 1)]; a.box(8, 9.6, .8, (44, 4.8, 0), 'glass'); a.box(.4, 9.6, 1, (44, 4.8, 0), 'steel')
    H1 = glass(rect(-40, 0, -14, 20, 4), 13, 5, 12.4); H2 = glass(rect(10, 40, -12, 20, 4), 13, 3, 12.4)
    a.box(12, 10, 9, (-24, 10, H1), 'conc', ch=.2); [acunit(a, 8, 6, 5, (x, 0, H1 + .2), fans=2) for x in (-31, -14)]; a.duct([(-24, 6, H1 + 3), (-24, -2, H1 + 3), (-18, -2, H1 + 3)], 1.2); a.antenna(20, (-24, 11, H1 + 9), .34); dish(a, (-8, 13, H1 + .2), 3.4); a.cyl(9, .5, (25, 4, H2 + .2), 'conc2', seg=26); a.text('H', 9, (25, 4, H2 + .72)); a.torus(7.8, .18, (25, 4, H2 + .74), 'white', 30, 4); acunit(a, 6, 5, 4, (15, 14, H2 + .2))
    # bridge between the wings, a burnt hole in the tall one
    a.box(11, 8, 8, (5, 4, 25.6), 'glass', ch=.1); [a.box(11, 8.6, .8, (5, 4, z), 'white', ch=.1) for z in (25, 33.4)]
    with a.frame(side(rect(-40, 0, -14, 20, 4), rect(-40, 0, -14, 20, 4), 13, H1, 1)[0]): a.shape([(8.4 * q * math.cos(R(24 * j)), 9 * q * math.sin(R(24 * j))) for j, q in ((j, g.uniform(.7, 1.15)) for j in range(15))], (20, 40, 1.3), mat='black'); [a.box(17, .9, .6, (20, z, 1.0), 'conc', rot=(0, 0, g.uniform(-4, 4))) for z in (37.4, 49.6)]; a.soot((20, 49, 3), 19, .85)
    rubble(a, -18, -23, 12, 5, 3.4, 14, ('conc', 'conc2', 'steel'), 17, 'conc2', 3); a.soot((26, -12, 40), 10, .5); return a


ALL = [n_house, n_villa, n_shops, n_corner, n_flats, n_gas, n_adobe, n_adobe2, n_barn, p_remains, c_tower, c_flats, c_ruin, c_office]
