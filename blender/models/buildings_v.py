"""Vanguard buildings: ochre armour slabs on dark steel, bolted buttresses, hazard stripes, warm lamps."""
from cfart import *
from bkit import *


def plated(a, F, w, h, n, y0=.12, y1=.9, mat='paint', alt='paint2', gap=.5, th=.35, bolt=.2, skip=()):
    """row of tall armour plates on a wall frame"""
    with a.frame(F):
        for i in range(n):
            if i in skip: continue
            a.panel(w / n - gap, h * (y1 - y0), ((i + .5) * w / n, h * (y0 + y1) / 2, 0), th, alt if i % 3 == 1 else mat, .6, bolt)


def sign(a, txt, size, x, y, z, rx=90):
    """lettering on a front wall"""
    a.text(txt, size, (x, y, z), (rx, 0, 0), 'white')


def power_v():
    """two fusion turbines beside a control block"""
    a = Art('power_v', 1024, ex=.8, zdust=10); a.fac = 'v'
    P = rect(-29, 29, -13, 27, 6); Q = block(a, P, 0, 11, 1.6, 'wall'); F, w = side(P, Q, 0, 11, 1); plated(a, F, w, 11, 6, .18, .82)
    for i, (sx, nm) in enumerate(((-1, 'fan'), (1, 'fan1'))):
        x, y = 14.2 * sx, 7
        # turbine housing: stepped barrel, glowing plasma gap, fan on top
        a.lathe([(13.6, 10), (13.6, 13.4), (12.4, 14.4), (12.4, 20.6), (11.2, 21.4), (11.2, 24.0), (12.6, 24.8), (12.6, 31.0), (11.4, 32.6), (9.8, 32.6), (9.4, 29.8), (0, 29.8)], 26, (x, y, 0), mat='paint')
        a.cyl(11.45, 2.0, (x, y, 21.8), 'glowB', seg=26, cap=(0, 0), hi=True)
        for k in range(8): b = R(45 * k + 10); a.light((x + 14 * math.cos(b), y + 14 * math.sin(b), 22.8), 'glowB', 1.5, 1.6)
        a.tube(12.75, 11, 2.6, (x, y, 26.6), 'team', seg=26); a.tube(12.5, 9.6, .8, (x, y, 32.2), 'paint2', seg=26)
        with a.hi():
            for k in range(20):
                b = 18 * k; a.box(.7, 1.0, 5.6, (x + 12.5 * math.cos(R(b)), y + 12.5 * math.sin(R(b)), 14.7), 'paint2', rot=(0, 0, b)); a.box(.5, .7, 2.6, (x + 11.4 * math.cos(R(b)), y + 11.4 * math.sin(R(b)), 21.4), 'dark', rot=(0, 0, b))
            a.boltline((x - 13.2, y, 13.5), (x + 13.2, y, 13.5), 2)
        with a.at(x, y, 0):
            for b in (45, 135, 225, 315):
                with a.at(0, 0, 0, rz=b): a.hull([(12.2, -1.5, 9), (12.2, 1.5, 9), (17.0, -1.5, 9), (17.0, 1.5, 9), (17.0, -1.5, 12.4), (17.0, 1.5, 12.4), (12.0, -1.2, 21.4), (12.0, 1.2, 21.4)], 'paint2', ch=.25)
        for b in (0, 60, 120): a.box(20, .8, 1.2, (x, y, 30.2), 'dark', rot=(0, 0, b + 15))
        with a.part(nm, x, y, 30.8): a.fan(9.2, blades=9, h=1.6, mat='steel', tw=32)
    # control block between the turbines, facing front
    B = rect(-9, 9, -25, -8, 2.4); C = block(a, B, 0, 13.4, 1.0, 'paint', rim=1.0); F, w = side(B, C, 0, 13.4, 1)
    with a.frame(F): windows(a, 2.4, w - 2.4, 8.8, 2.6, 5, lit=.6); a.haz(w - 1, .9, (w / 2, 1.6, 0))
    a.door(3.6, 6.0, (-4.2, -25.2, 0)); a.hull([(-6.6, -25, 6.9), (-1.8, -25, 6.9), (-6.6, -27.4, 6.6), (-1.8, -27.4, 6.6), (-6.6, -25, 7.7), (-1.8, -25, 7.7), (-6.6, -27.4, 7.2), (-1.8, -27.4, 7.2)], 'team', ch=.08)
    a.emblem(3.4, (0, -16.4, 13.56), (0, 0, 0)); a.vent(4, 4, 5, (5.2, -11.4, 13.5)); a.antenna(9, (-6.4, -10.6, 13.6), .15, tip='glowR')
    # transformers with insulators and lines to the turbines
    for sx in (-1, 1):
        a.box(12.4, 8.6, 1.6, (19.4 * sx, -20.6, -.6), 'conc2', ch=.2)
        for i in range(2):
            x = (16.2 + 6.4 * i) * sx; a.box(4.8, 6.4, 6.6, (x, -20.6, .8), 'paint2', ch=.35)
            with a.hi():
                for k in range(5): a.box(4.9, .4, 4.6, (x, -23.0 + k * 1.2, 1.6), 'gun')
            for y in (-22.4, -18.8): bush_insul(a, (x, y, 7.3), 3.8, .62)
            a.pipe([(x, -18.8, 11.1), (x, -14.6, 13.2), (x * .94, -8, 15.2)], .22, 'copper', n=5, bend=2)
        a.haz(12.4, .7, (19.4 * sx, -24.95, .4), (90, 0, 0)); a.box(1.4, 9, 2.8, (26.6 * sx, -20.6, 0), 'yellow', ch=.2)
    a.duct([(-26, 22, 0), (-26, 22, 15), (-14, 16, 17.6)], 1.7, 'paint2'); a.duct([(26, 22, 0), (26, 22, 15), (14, 16, 17.6)], 1.7, 'paint2')
    chimney(a, 2.5, 26, (0, 21.6, 10), bands=(.7,)); a.point('steam1', (0, 21.6, 36.6)); a.box(8, 8, 4.4, (0, 21.6, 11), 'paint2', ch=.4); acunit(a, 7, 6, 3.4, (0, 9.6, 11.1))
    a.soot((0, 7, 11), 7, .35)
    return a


def refinery_v():
    """drive-in unloading bay on the left, crystal vat, silo and twin stacks on the right"""
    a = Art('refinery_v', 1536, ex=.8, zdust=10); a.fac = 'v'
    # bay floor and side walls
    a.box(36, 47, .9, (-28, -8.6, -.6), 'conc2'); a.box(24, 40, .2, (-28, -9, .3), 'gun')
    with a.hi():
        a.haz(2.0, 44, (-41.2, -9.2, .3)); a.haz(2.0, 44, (-14.8, -9.2, .3)); a.grate(20, 12, (-28, 4, .5), 10, 6)
        for y in (-26, -18, -10): a.chevron(8, 5, (-28, y, .5), (0, 0, 90), 'yellow')
    for x, s in ((-46.4, -1), (-9.6, 1)):
        a.box(3.6, 40, 12 - DEEP, (x, -6, DEEP), 'wall', ch=.4); a.box(4.2, 40.6, 1.2, (x, -6, 12), 'paint2', ch=.25); a.hull([(x - 2.3, -31.5, DEEP), (x + 2.3, -31.5, DEEP), (x - 2.3, -25.5, DEEP), (x + 2.3, -25.5, DEEP), (x - 1.9, -29.6, 11.6), (x + 1.9, -29.6, 11.6), (x - 1.9, -25.5, 13.4), (x + 1.9, -25.5, 13.4)], 'team', ch=.3)
        a.lamp(.8, (x, -30.6, 8.4), (74, 0, 0), 'glowO', power=1.0)
    # gantry with the unloading claw
    for y in (-15, 3):
        for x in (-46.4, -9.6): a.box(2.6, 2.6, 16, (x, y, 12.6), 'paint2', ch=.3, tp=(.8, .8))
        a.box(40, 2.4, 3.0, (-28, y, 28), 'yellow', ch=.3); a.haz(39, 1.6, (-28, y - 1.22, 29.5), (90, 0, 0))
        with a.hi():
            for i in range(9): a.box(.5, 2.7, 2.6, (-45 + i * 4.25, y, 28.2), 'dark')
    for x in (-40, -16): a.box(1.8, 22, 2.0, (x, -6, 30.6), 'gun', ch=.2)
    a.box(26, 7, 4.4, (-28, -6, 31.2), 'paint', ch=.6); a.box(10, 5, 2.4, (-28, -6, 35.4), 'team', ch=.4); a.emblem(1.9, (-28, -6, 37.85))
    a.cyl(1.5, 7, (-28, -6, 24.6), 'steel', seg=10); a.box(9, 6, 2.0, (-28, -6, 23), 'gun', ch=.3)
    for sx in (-1, 1): a.hull([(-28 + 3 * sx, -7.6, 24), (-28 + 3 * sx, -4.4, 24), (-28 + 6.4 * sx, -7.6, 22), (-28 + 6.4 * sx, -4.4, 22), (-28 + 2.0 * sx, -7, 18.6), (-28 + 2.0 * sx, -5, 18.6), (-28 + 4.6 * sx, -7, 21), (-28 + 4.6 * sx, -5, 21)], 'yellow', ch=.15)
    for i in range(4): a.lamp(.7, (-40 + i * 8, -16.3, 28.6), (100, 0, 0), 'glowW', power=1.1)
    # processing hall behind
    P = rect(-47.6, 1, 13, 31.6, 3); Q = block(a, P, 0, 27, 1.4, 'wall'); F, w = side(P, Q, 0, 27, 1)
    with a.frame(F):
        a.box(27, 15, .3, (17.4, 7.6, 0), 'black'); a.box(20, .5, .3, (17.4, 14.2, .2), 'glowG', hi=True); a.light((17.4, 12.6, 2), 'glowG', 2.2, 3); a.light((9, 12.6, 2), 'glowG', 1.6, 2); a.light((26, 12.6, 2), 'glowG', 1.6, 2)
        for i in range(4): a.panel(9.2, 6.6, (7 + i * 9.8, 20.6, 0), .3, 'paint', .6, .2)
    a.box(20, 13, 6, (-32, 23, 27), 'paint', ch=.8, tp=(.86, .86)); a.box(12, 7, .5, (-32, 23, 33), 'team', ch=.1); a.text('R-7', 4.6, (-32, 23, 33.52), (0, 0, 0)); acunit(a, 14, 8, 4, (-12, 22.4, 27.1), fans=2, name='fan')
    a.box(3.4, 14, 9, (-45, 22, 27), 'paint2', ch=.4)
    # crystal vat: open tank with glowing slurry, catwalk ring
    vx, vy, vr = 13.5, -9.5, 14.5
    a.lathe([(vr + 1.4, DEEP), (vr + 1.0, 2.4), (vr, 3.0), (vr, 17.0), (vr + .9, 17.8), (vr + .9, 20), (vr - 1.2, 20), (vr - 1.2, 16.6)], 30, (vx, vy, 0), mat='paint'); a.cyl(vr - 1.1, .3, (vx, vy, 16.4), 'crystal', seg=30, cap=(0, 1))
    for i in range(7): b = R(51 * i + 8); q = vr * (.32 if i % 2 else .62); a.cyl(1.6, 4.2, (vx + q * math.cos(b), vy + q * math.sin(b), 16.2), 'crystal', seg=6, r2=.3, rot=(12 * math.sin(b), -12 * math.cos(b), 30 * i), smooth=5)
    for i in range(10): b = R(36 * i); a.light((vx + (vr - 4) * math.cos(b), vy + (vr - 4) * math.sin(b), 18.4), 'glowG', 1.4, 2)
    a.tube(vr + .25, vr - .5, 3.0, (vx, vy, 11.6), 'team', seg=30); a.tube(vr + 3.0, vr + .6, .5, (vx, vy, 17.2), 'gun', seg=30)
    with a.hi():
        for i in range(15): b = R(24 * i); a.box(1.2, 1.0, 13.4, (vx + (vr + .1) * math.cos(b), vy + (vr + .1) * math.sin(b), 3), 'paint2', rot=(0, 0, 24 * i))
        for z in (18.9, 20.0): a.torus(vr + 2.9, .13, (vx, vy, z), 'yellow', 40, 6)
        for i in range(20): b = R(18 * i); a.cyl(.12, 2.4, (vx + (vr + 2.9) * math.cos(b), vy + (vr + 2.9) * math.sin(b), 17.6), 'yellow', seg=6)
    for i in range(6): b = R(60 * i + 30); a.hull([(vx + r * math.cos(b) + s * .7 * math.sin(b), vy + r * math.sin(b) - s * .7 * math.cos(b), z) for r, z in ((vr, 13), (vr, 17), (vr + 2.8, 17)) for s in (-1, 1)], 'paint2')
    a.box(2.0, 2.2, 1.2, (vx, vy, 19.6), 'gun'); a.box(2 * vr + 1, 1.6, 1.0, (vx, vy, 19.4), 'gun', rot=(0, 0, 24)); a.cyl(2.0, 2.6, (vx, vy, 19.2), 'paint2', seg=12, ch=.3)
    a.point('vat', (vx, vy, 17)); a.ladder(16, 2, (vx - 3, vy - vr - .3, 1.6))
    # storage silo, twin stacks, pump house
    tank_up(a, 9.6, 34, (37, 14, 0), 'paint'); a.lathe([(10.6, DEEP), (10.6, 2.2), (9.6, 2.8)], 22, (37, 14, 0), mat='conc2'); a.point('silo', (37, 14, 34)); a.ladder(30, 2, (37, 4.2, 1.6)); a.lamp(.6, (37, 14, 34.2), mat='glowR')
    chimney(a, 3.1, 48, (12, 23.6, 0), bands=(.58, .8)); chimney(a, 3.1, 42, (21.6, 23.6, 0), bands=(.58, .8)); a.point('steam1', (12, 23.6, 49)); a.point('steam2', (21.6, 23.6, 43)); a.box(22, 12, 9 - DEEP, (16.8, 23.6, DEEP), 'paint2', ch=.5)
    P = rect(30.6, 47.4, -28, -9, 2); Q = block(a, P, 0, 13, 1, 'paint'); F, w = side(P, Q, 0, 13, 1)
    with a.frame(F): windows(a, 2, w - 2, 8.6, 2.4, 4, lit=.5); a.haz(w - .6, .9, (w / 2, 1.5, 0))
    a.door(3.4, 5.8, (36.4, -28.1, 0)); acunit(a, 9, 7, 3, (39, -15.4, 13.1), fans=1); a.emblem(2.4, (39, -23.4, 13.24))
    a.duct([(39, -9.6, 7), (39, -1, 7), (37, 5, 9)], 1.8); a.duct([(30.8, -16, 5.6), (27.6, -14, 5.6)], 1.7); a.duct([(28, -6, 8.6), (32, 2, 8.6), (33.5, 6.2, 8.6)], 1.5); a.duct([(13.5, 4.6, 12), (13.5, 12.6, 12), (4, 20, 14), (0, 22, 14)], 1.9)
    for i, (x, y) in enumerate(((31.6, -31), (34.4, -30.8), (45, 26), (42.6, 28.4), (46, 29))): a.drum(1.4, 3.6, (x, y, 0), ('paint2', 'red', 'yellow')[i % 3])
    return a


def barracks_v():
    """low bunker with two armoured doorways, a raised command floor and a flag mast"""
    a = Art('barracks_v', 1024, ex=.8, zdust=10); a.fac = 'v'
    P = rect(-30, 30, -18, 26, cs=(7, 7, 5, 5)); Q = block(a, P, 0, 20, 3.0, 'wall', rim=1.5); F, w = side(P, Q, 0, 20, 1)
    # two portals
    for i, x in enumerate((-12, 12)):
        a.hull([(x - 8.2, -23.4, DEEP), (x + 8.2, -23.4, DEEP), (x - 8.2, -12, DEEP), (x + 8.2, -12, DEEP), (x - 7.0, -21.6, 23), (x + 7.0, -21.6, 23), (x - 7.0, -10, 24.6), (x + 7.0, -10, 24.6), (x - 7.6, -23.0, 18), (x + 7.6, -23.0, 18)], 'paint', ch=.45)
        a.hull([(x - 7.2, -23.8, 19.0), (x + 7.2, -23.8, 19.0), (x - 6.6, -22.2, 23.2), (x + 6.6, -22.2, 23.2), (x - 7.2, -21, 19.0), (x + 7.2, -21, 19.0), (x - 6.6, -20, 23.6), (x + 6.6, -20, 23.6)], 'team', ch=.2)
        a.box(11.2, .8, 18.4, (x, -23.2, DEEP), 'black', rot=(-2, 0, 0)); a.box(9, .12, 1.0, (x, -23.74, 13.4), 'glowW', rot=(-2, 0, 0), hi=True); a.light((x, -25.4, 13), 'glowW', 1.1, 1.6)
        roller(a, 'door' + (str(i) if i else ''), x, -24.0, 17.0, 10.4, 16.9, slats=6)
        for s in (-1, 1): a.haz(1.3, 15, (x + 6.3 * s, -23.55, 8.6), (88, 0, 0)); a.lamp(.55, (x + 6.4 * s, -23.4, 20.2), (75, 0, 0), 'glowW', power=1)
        a.text(str(i + 1), 3.0, (x, -23.26, 21.0), (74, 0, 0)); a.box(13, 7, .5, (x, -27, -.2), 'conc', ch=.1); a.haz(12.4, .8, (x, -30, .3))
    a.box(6.4, 3, 15 - DEEP, (0, -18.6, DEEP), 'paint2', ch=.5); a.box(3.4, .4, 9, (0, -20.2, 4), 'glass', hi=True); a.box(4, .3, 10, (0, -20.1, 3.6), 'dark', hi=True)
    # raised floor with slit windows
    U = rect(-17, 17, -7, 20, 4); V = block(a, U, 20, 31, 1.6, 'paint', plinth=0); F, w = side(U, V, 20, 31, 1)
    with a.frame(F): windows(a, 2.6, w - 2.6, 6.2, 2.5, 6, lit=.55); a.boltline((2, 1.4, 0), (w - 2, 1.4, 0), 9, .22, .2)
    a.emblem(5.0, (0, 5, 31.14)); acunit(a, 7.4, 7.4, 3, (10.4, 12.6, 31.1)); a.hatch(2.2, (-10, 14, 31.1), 'paint2', .8); a.box(5, 4, 2.2, (-10.4, -.6, 31.1), 'paint2', ch=.3)
    a.antenna(11, (-13.4, 17, 31), .16, tip='glowR'); a.antenna(8, (-11.6, 17.4, 31), .13)
    # buttresses, wall plates and side details
    for sx in (-1, 1):
        for y in (-6, 6, 17): a.hull([(30.4 * sx, y - 2, DEEP), (30.4 * sx, y + 2, DEEP), (27 * sx, y - 2, DEEP), (27 * sx, y + 2, DEEP), (28.6 * sx, y - 1.5, 13), (28.6 * sx, y + 1.5, 13), (26.6 * sx, y - 1.4, 19), (26.6 * sx, y + 1.4, 19)], 'paint', ch=.3)
        a.box(5.6, 6, 3.4, (23.4 * sx, 14, 20.1), 'paint2', ch=.4); a.vent(5, 9, 6, (23 * sx, 2, 20.16), along='y'); a.stripe(2.2, 14, (19.6 * sx, 1, 20.14))
        sandbags(a, [(30.6 * sx, -21), (27, -27.4) if sx > 0 else (-27, -27.4), (21.6 * sx, -29.6)], 3)
    # flag mast and crates
    a.pipe([(26.4, -13.4, 0), (26.4, -13.4, 38)], .38, 'steel', n=8, r2=.2); a.sph(.6, (26.4, -13.4, 38.2), 'brass', 8)
    a.hull([(26.4, -13.4, 36.8), (26.4, -13.4, 31.2), (32.4, -14.6, 36.2), (32.4, -14.6, 30.6), (29.4, -13.0, 36.8), (29.4, -13.0, 31.0)], 'team')
    a.crate(4.4, 4, 3.4, (-24, -23, 0), rot=(0, 0, 14)); a.crate(3.6, 3.2, 2.6, (-24.6, -22.6, 3.4), 'paint', rot=(0, 0, -8)); a.drum(1.4, 3.6, (22.8, -23.6, 0), 'paint'); a.drum(1.4, 3.6, (25.4, -22.4, 0), 'paint2')
    return a


def factory_v():
    """vehicle hall with a big front door, ribbed roof, office tower and gantry crane"""
    a = Art('factory_v', 1536, ex=.8, zdust=10); a.fac = 'v'
    # hall: profile across x, extruded along y
    prof = [(-33, DEEP), (33, DEEP), (32, 20), (25.4, 31), (10, 35.4), (-10, 35.4), (-25.4, 31), (-32, 20)]
    a.loft([[(x, y, z) for x, z in prof] for y in (-23, 41)], 'wall')
    for y in (-23.6, -7.6, 8.6, 24.8, 40.6): a.loft([[(x * k, yy, z if z < 0 else z * k + .1) for x, z in prof] for yy, k in ((y - 1.5, 1.032), (y + 1.5, 1.032))], 'paint2')
    roofs = [((-32, 20), (-25.4, 31)), ((-25.4, 31), (-10, 35.4)), ((-10, 35.4), (10, 35.4)), ((10, 35.4), (25.4, 31)), ((25.4, 31), (32, 20))]
    for i, y in enumerate((-15.6, .5, 16.7, 32.7)):
        for j, ((x0, z0), (x1, z1)) in enumerate(roofs):
            L = math.dist((x0, z0), (x1, z1))
            with a.frame(a.on((x0, y - 6.2, z0), (x1, y - 6.2, z1), (x0, y + 6.2, z0))):
                m = 'team' if j == 2 and i == 0 else 'paint'
                a.prism([(1, .4), (L - 1, .4), (L - 1, 12), (1, 12)], .55, ax='z', mat=m, ch=.12)
                if j in (1, 3) and i in (1, 2): a.box(L - 5, 7.4, .3, (L / 2, 6.2, .55), 'gun', hi=True); a.box(L - 6, 6.6, .4, (L / 2, 6.2, .55), 'glowW' if i == 1 else 'glass', hi=True); a.light((L / 2, 6.2, 2.2), 'glowW', 1.6 if i == 1 else 0, 2)
                elif j != 2:
                    with a.hi(): a.boltrect(L - 3.4, 10, (L / 2, 6.2, .55), 3, 3, .2, .16)
                    if j in (1, 3): a.vent(L - 7, 5, 5, (L / 2, 6.2, .56), 'dark', 'paint2')
    a.emblem(4.8, (0, -15.6, 36.0)); a.text('W-2', 5.4, (0, 32.7, 36.0))
    acunit(a, 15, 8.4, 4.2, (0, .5, 35.6), fans=2, name='fan'); acunit(a, 15, 8.4, 4.2, (0, 16.7, 35.6), fans=2, name='fan5')
    # door frame, door and ramp
    for s in (-1, 1): a.hull([(17 * s, -31, DEEP), (25 * s, -31, DEEP), (17 * s, -22, DEEP), (25 * s, -22, DEEP), (17 * s, -27, 27), (23.4 * s, -27, 27), (17 * s, -22, 30), (23.4 * s, -22, 30)], 'paint', ch=.5); a.haz(2.0, 25, (18.2 * s, -29.06, 11.6), (81.5, 0, 0)); a.lamp(1.0, (21.2 * s, -29.2, 21), (80, 0, 0), 'glowO', power=1.4)
    a.box(46, 7.6, 7.0, (0, -25, 26.4), 'paint', ch=.7, tp=(.94, .8)); a.box(33, 1.0, 1.8, (0, -28.6, 26.2), 'haz', ch=.1); a.box(20, .4, 4.2, (0, -28.7, 28.4), 'team', rot=(-7, 0, 0), ch=.1); a.box(18, .3, 2.6, (0, -28.95, 29.0), 'stencil', rot=(-7, 0, 0), hi=True); a.text('VEHICLE BAY 2', 2.0, (0, -28.98, 30.4), (83, 0, 0))
    a.box(34.4, .8, 27 - DEEP, (0, -23.9, DEEP), 'black'); a.box(30, .3, 1.0, (0, -24.3, 22.6), 'glowO', hi=True)
    for x in (-10, 0, 10): a.light((x, -26, 21), 'glowO', 1.4, 2.4)
    roller(a, 'door', 0, -25.6, 26.6, 33.6, 26.4, slats=9)
    a.prism([(-26, 1.0), (-43, 0), (-45, DEEP), (-24, DEEP), (-24, 1.0)], 37, ax='x', mat='conc'); a.haz(1.6, 17, (-17.4, -34.6, .62), (3.4, 0, 0)); a.haz(1.6, 17, (17.4, -34.6, .62), (3.4, 0, 0))
    for y in (-31, -36.5): a.chevron(10, 4.4, (0, y, 1.06 + (y + 26) / 17), (3.4, 0, -90), 'yellow')
    # left wing: plant rooms
    P = rect(-47, -32, -16, 38, 2.6); Q = block(a, P, 0, 17, 1.2, 'wall'); F, w = side(P, Q, 0, 17, 1)
    with a.frame(F): a.vent(w - 4, 7, 6, (w / 2, 9.6, 0)); a.haz(w - .6, .9, (w / 2, 1.6, 0))
    chimney(a, 2.5, 34, (-40, 30, 16), bands=(.66,)); chimney(a, 2.5, 30, (-40, 21.6, 16), bands=(.66,)); a.point('steam1', (-40, 30, 51)); a.point('steam2', (-40, 21.6, 47)); acunit(a, 10, 9, 4, (-39.4, 7, 17.1)); a.box(9.6, 8, 5, (-39.6, -7.6, 17.1), 'paint', ch=.5); a.box(6, 4.6, .4, (-39.6, -7.6, 22.1), 'team', ch=.1)
    a.duct([(-39.4, 12.4, 19.4), (-35, 14.4, 22), (-30.6, 14.4, 23)], 1.7); container(a, 13, (-39.4, -25.4, 0), 84, 'paint2')
    # right wing: offices and control tower
    P = rect(32, 47, -8, 38, 2.6); Q = block(a, P, 0, 19, 1.2, 'wall'); acunit(a, 9, 9, 4, (39.6, 27, 19.1)); acunit(a, 9, 7, 3.4, (39.6, 14.6, 19.1))
    P = rect(32.4, 47.4, -24, -8, 3); Q = block(a, P, 0, 30, 1.0, 'paint', plinth=1.8); F, w = side(P, Q, 0, 30, 1)
    with a.frame(F):
        for y in (9, 15.6): windows(a, 2.2, w - 2.2, y, 2.6, 4, lit=.5)
        a.stripe(w - .4, 2.6, (w / 2, 21.6, 0), mat='team')
    a.door(3.8, 6.2, (37.4, -24.2, 0)); T = rect(31.4, 48.4, -25.4, -6.8, 3.6); a.frus(inset(T, 1.6), T, 30, 32, 'paint2'); a.frus(T, inset(T, .4), 32, 33, 'paint2'); a.frus(inset(T, .9), inset(T, 1.9), 33, 38.4, 'glass'); a.frus(inset(T, 1.2), inset(T, 2.2), 38.4, 40, 'paint', ch=.3)
    with a.hi():
        for i in range(8): p, q = inset(T, .85)[i], inset(T, 1.85)[i]; a.pipe([(*p, 33), (*q, 38.4)], .3, 'paint2', n=6)
    a.light((40, -26, 35.6), 'glowW', .9, 2); a.antenna(9, (44, -11, 40), .15, tip='glowR'); a.box(4, 4, 1.6, (37, -13, 40), 'paint2', ch=.3)
    # gantry rails over the hall
    for y in (8.6, 24.8): a.box(4.6, 4.6, 2, (-27, y, 29.6), 'gun', ch=.3); a.box(4.6, 4.6, 2, (27, y, 29.6), 'gun', ch=.3)
    for i, (x, y) in enumerate(((27, -36), (30, -35.4), (28.6, -33))): a.drum(1.5, 3.8, (x, y, 0), ('red', 'paint2', 'yellow')[i])
    a.crate(6, 5, 4.4, (34, -33, 0), rot=(0, 0, 18)); a.crate(4.6, 4.2, 3.4, (40.6, -31.4, 0), 'paint', rot=(0, 0, -12)); flood(a, (-27.6, -38, 0), 15, 40)
    return a


def ring_base(a, r=14.4, h=6.8, seg=8, top='roof', wall='conc', plates='paint', z0=DEEP):
    """eight-sided gun emplacement"""
    P = poly(seg, r / math.cos(math.pi / seg), 180 / seg); Q = inset(P, 2.4); a.frus(P, Q, z0, h, wall, ch=.35); parapet(a, Q, h, 1.3, 1.0, 'paint2'); a.prism(inset(Q, 1.2), .1, (0, 0, h), ax='z', mat=top)
    for i in range(seg):
        F = Art.on((*P[i], 0), (*P[(i + 1) % seg], 0), (*[(Q[i][k] + Q[(i + 1) % seg][k]) / 2 + P[i][k] - (P[i][k] + P[(i + 1) % seg][k]) / 2 for k in (0, 1)], h)); w = math.dist(P[i], P[(i + 1) % seg])
        with a.frame(F): a.prism([(1.6, 1.2), (w - 1.6, 1.2), (w - 2.6, h * .86), (2.6, h * .86)], .8, ax='z', mat=plates if i % 2 else 'paint2', ch=.18); a.boltline((2.6, 2.0, .8), (w - 2.6, 2.0, .8), 4, .2, .14)
    return Q


def turret_v():
    """twin cannon in an armoured cupola"""
    a = Art('turret_v', 768, ex=.6, zdust=8); a.fac = 'v'; ring_base(a); a.cyl(8.6, 2.0, (0, 0, 7), 'dark', seg=28, ch=.3); a.shade(9, 8, (-1, 0, 10))
    for x, y, r in ((-9.4, -9.6, 20), (9.6, 9.4, -30)): a.crate(3.4, 2.6, 2.4, (x * .92, y * .92, 7.0), 'paint2', rot=(0, 0, r))
    with a.part('turret', 0, 0, 9.5):
        f = lambda p: p + [(x, -y) for x, y in p[::-1]]
        a.frus(f([(5.4, 5.6), (-6.0, 7.8), (-9.4, 4.4)]), f([(7.4, 6.0), (-6.4, 9.0), (-11.4, 5.0)]), 0, 4.2, 'paint2', ch=.2)
        a.frus(f([(7.4, 6.0), (-6.4, 9.0), (-11.4, 5.0)]), f([(6.4, 5.0), (-5.8, 7.0), (-9.4, 4.0)]), 4.2, 14.6, 'paint', ch=.45)
        a.box(4.4, 9.4, 8, (5.8, 0, 7.6), 'dark', ch=.8)
        with a.sym():
            a.barrel(13.8, 1.35, 5.2, 12.5, 2.5); a.box(4.0, 4.0, 4.0, (7.6, 2.5, 10.5), 'gun', ch=.5)
            with a.frame(a.on((7.2, 6.1, 4.4), (-6.3, 9.0, 4.4), (-5.8, 7.0, 14.6))): a.prism([(1.2, .8), (12.6, .8), (12.0, 9.2), (2.4, 9.2)], .7, ax='z', mat='team', ch=.2); a.boltrect(8.6, 6.4, (7, 5, .7), 3, 2, .2, .14)
            a.box(5, 1.8, 4.6, (-8.4, 5.8, 5.4), 'paint2', ch=.3, rot=(0, 0, 32))
        with a.at(0, 0, 14.6): a.panel(11, 8.2, (-1.6, 0, -.05), .24, 'team', .9, .2); a.hatch(2.0, (-3.6, 2.4, 0), 'paint2', .7, hi=False); a.box(3, 2.6, 2.2, (.6, -2.6, 0), 'dark', ch=.3); a.box(.2, 2.0, 1.2, (2.14, -2.6, .5), 'glowB', hi=True); a.light((3.2, -2.6, 1.2), 'glowB', .7, .6); a.vent(3, 4.4, 4, (-6.6, -1, 0), along='y')
        a.box(3.4, 7, 6, (-10.6, 0, 4.6), 'paint2', ch=.4); a.antenna(8, (-8.4, -3.2, 14.4), .13)
    return a


def guard_v():
    """machine-gun tower"""
    a = Art('guard_v', 768, ex=.6, zdust=8); a.fac = 'v'
    P = poly(8, 13.4, 22.5); Q = inset(P, 1.6); a.frus(P, Q, DEEP, 3.0, 'conc', ch=.3); a.prism(inset(Q, .2), .1, (0, 0, 3), ax='z', mat='roof')
    a.frus(rect(-6.8, 6.8, -6.8, 6.8, 2.2), rect(-5.4, 5.4, -5.4, 5.4, 1.8), 3, 14, 'wall', ch=.25)
    with a.sym4(): a.hull([(5.0, 5.0, 3), (10.4, 7.2, 3), (7.2, 10.4, 3), (10.4, 10.4, 3), (4.6, 4.6, 14.6), (7.4, 6.4, 14.6), (6.4, 7.4, 14.6)], 'paint', ch=.3)
    a.door(3.2, 5.6, (0, -6.7, 3)); a.box(3.4, .3, 1.4, (0, -6.0, 11.0), 'glowW', hi=True); a.light((0, -7.6, 11.4), 'glowW', .7, .8); a.ladder(12, 1.8, (6.6, 0, 3), (0, 0, 90))
    D = poly(8, 11.4, 22.5); a.frus(poly(8, 8.4, 22.5), D, 14.4, 16.4, 'paint2'); a.frus(D, D, 16.4, 17.2, 'paint2'); parapet(a, D, 17.0, .9, 3.0, 'paint'); a.prism(inset(D, .8), .1, (0, 0, 17.25), ax='z', mat='roof')
    for i in range(8):
        with a.at(0, 0, 0, rz=45 * i): a.box(.7, 6.0, 2.4, (10.75, 0, 17.4), 'team', ch=.15)
    a.cyl(5.0, 1.2, (0, 0, 17.3), 'dark', seg=20); a.shade(5.4, 6, (0, 0, 19)); a.box(3, 3, 2, (-7.4, 3, 17.2), 'paint2', ch=.2)
    with a.part('turret', 0, 0, 18.3):
        a.cyl(4.4, 1.6, mat='paint2', seg=18, ch=.3); f = lambda p: p + [(x, -y) for x, y in p[::-1]]
        a.frus(f([(3.4, 4.2), (-3.6, 4.6), (-5.6, 2.6)]), f([(3.0, 3.4), (-3.0, 3.6), (-4.6, 2.0)]), 1.4, 8.4, 'paint', ch=.35)
        with a.sym():
            a.hull([(4.6, 2.2, 1.6), (4.6, 5.4, 1.6), (5.4, 2.2, 1.8), (5.0, 5.4, 1.8), (3.0, 2.0, 9.6), (2.8, 4.6, 9.4), (3.8, 2.0, 9.4), (3.4, 4.6, 9.2)], 'team', ch=.12)
            for z in (4.6, 6.8): a.cx(.42, 9.2, (9.2, 1.1, z), 'gun', seg=8); a.cx(.66, 4.4, (6.2, 1.1, z), 'dark', seg=8, ch=.1); a.cx(.6, 1.0, (13.2, 1.1, z), 'dark', seg=8, ch=.12)
            a.box(3.0, 2.2, 3.0, (-1.4, 5.0, 3.0), 'paint2', ch=.25); a.pipe([(-.6, 5, 6), (1.8, 3.8, 7), (3.2, 1.8, 6.6)], .5, 'brass', n=6, bend=1, hi=True)
        a.box(2.4, 3.4, 5.2, (4.6, 0, 3.2), 'dark', ch=.4); a.panel(5.4, 5.2, (-.8, 0, 8.35), .22, 'team', .5, .18); a.lamp(.8, (1.0, -2.2, 8.4), (0, 70, 0), 'glowW', d=1.0, power=1.2); a.antenna(7, (-3.4, 1.6, 8.2), .12)
    return a


def missile_v():
    """twin box launcher with a search radar"""
    a = Art('missile_v', 768, ex=.6, zdust=8); a.fac = 'v'; ring_base(a, 14.2, 7.0); a.cyl(7.4, 3.0, (0, 0, 7), 'paint2', seg=24, ch=.4); a.shade(9, 8, (0, 0, 13))
    a.crate(4, 3, 2.6, (-9.4, 7.8, 7.0), 'paint2', rot=(0, 0, 40)); a.crate(4, 3, 2.6, (8.4, 8.8, 7.0), 'paint2', rot=(0, 0, -44))
    with a.part('turret', 0, 0, 12.5):
        a.cyl(5.6, 1.8, (0, 0, -2.4), 'dark', seg=22, ch=.2); a.box(8, 6.4, 7.4, (-.6, 0, -.8), 'paint2', ch=.7, tp=(.8, .8))
        with a.sym():
            with a.at(.4, 6.4, 7.4, ry=-24):
                a.box(15, 7.4, 8.2, (0, 0, -4.1), 'paint', ch=.5); a.box(1.2, 8.0, 8.8, (6.4, 0, -4.4), 'team', ch=.25); a.box(.6, 6.4, 7.2, (7.4, 0, -3.6), 'black')
                for y in (-1.6, 1.6):
                    for z in (-1.8, 1.8): a.cx(1.2, .5, (7.9, y, z), 'dark', seg=12); a.cx(.85, 1.6, (8.1, y, z), 'white', seg=10, r2=.12); a.cx(1.0, .4, (-7.6, y, z), 'black', seg=10, hi=True)
                with a.hi(): a.haz(9, .9, (-1, -3.76, 0), (90, 0, 0)); a.haz(9, .9, (-1, 3.76, 0), (-90, 0, 0)); a.panel(10.4, 6.2, (-.8, 0, 4.1), .22, 'team', .4, .18)
            a.cy(1.5, 5, (0, 4.0, 6.4), 'steel', seg=12)
        # search radar and seeker head between the boxes
        a.cyl(1.5, 5.4, (-1.2, 0, 6.4), 'gun', seg=10); a.hull([(-1.0, -4.0, 11.8), (-1.0, 4.0, 11.8), (-1.0, -3.4, 16), (-1.0, 3.4, 16), (-2.2, -2.4, 12.2), (-2.2, 2.4, 12.2), (-2.2, -2.4, 15.6), (-2.2, 2.4, 15.6)], 'paint3', ch=.15); a.box(.2, 6.4, 3.0, (-.9, 0, 12.4), 'dark', hi=True)
        a.box(3, 2.6, 2.6, (3.0, 0, 6.4), 'dark', ch=.3); a.cx(.8, .3, (4.6, 0, 7.8), 'glowR', seg=12, hi=True); a.light((5.4, 0, 7.8), 'glowR', .8, .7)
    return a


def crane_boom(a, L, z, mat='yellow'):
    """lattice boom along +x with cab, counterweight and hook; pivot at the origin"""
    a.cyl(5.2, 1.6, (0, 0, 0), 'dark', seg=22, ch=.2); a.box(12, 8.4, 7.4, (-1, 0, 1.4), mat, ch=.8); a.box(6.6, 9.0, 5.6, (-10.4, 0, 2.0), 'gun', ch=.6); a.haz(1.2, 7.6, (-13.75, 0, 4.8), (0, -90, 0), h=.12)
    a.box(5.2, 3.6, 6.2, (3.4, -5.4, 2.0), mat, ch=.5); a.box(.3, 2.8, 3.0, (6.0, -5.4, 4.4), 'glass', hi=True); a.box(4.0, .3, 3.0, (3.4, -7.2, 4.4), 'glass', hi=True)
    a.vent(5, 5, 5, (-3, 0, 8.82), along='y'); a.lamp(.7, (6.1, 2.4, 6.6), (0, 90, 0), 'glowW', power=1.2)
    a.truss((3, 0, 8), (L, 0, z), 3.0, 3.0, 7, .38, mat); a.pipe([(-4, 0, 8.6), (-6.4, 0, z + 5.6)], .6, mat, n=6); a.pipe([(1, 0, 8.6), (-6.4, 0, z + 5.6)], .6, mat, n=6)
    a.cable((-6.4, 0, z + 5.6), (L * .7, 0, 8 + (z - 8) * .7 + 1.5), .3, .16, hi=False); a.cable((-6.4, 0, z + 5.6), (-11, 0, 7.4), .1, .16, hi=False)
    a.box(3.4, 4, 2.6, (L, 0, z - 1.4), 'gun', ch=.3); a.pipe([(L, 0, z), (L, 0, 9.6)], .16, 'dark', n=5); a.box(1.8, 1.8, 1.8, (L, 0, 7.8), 'haz', ch=.2); a.torus(.9, .28, (L, 0, 7.0), 'steel', 12, 6, (90, 0, 0), 90, 360)


def yard_v():
    """command yard: concrete slab, armoured headquarters with a watch tower, fabrication hall and crane"""
    a = Art('yard_v', 1536, ex=.8, zdust=6); a.fac = 'v'
    S = rect(-46, 46, -46, 46, 9); a.frus(inset(S, -.6), S, DEEP, 2.2, 'conc', ch=.25)
    with a.hi():
        for i in range(8):
            p, q = inset(S, 1.6)[i], inset(S, 1.6)[(i + 1) % 8]; L = math.dist(p, q); a.box(L - 1, 1.3, .06, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 2.2), 'haz', rot=(0, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))))
        for r, w in ((15.6, .7), (12.6, .3)): a.tube(r, r - w, .05, (14, -27, 2.2), 'yellow', seg=44)
        for b in (45, 135, 225, 315): a.box(6, .7, .05, (14 + 18.6 * math.cos(R(b)), -27 + 18.6 * math.sin(R(b)), 2.2), 'yellow', rot=(0, 0, b))
        a.text('CF-1', 5, (-30, -41, 2.2), (0, 0, 0), 'yellow'); a.grate(8, 5, (34, -41, 2.2), 6, 4); a.grate(5, 8, (-42, 6, 2.2), 4, 6)
    a.emblem(9.6, (14, -27, 2.26)); a.box(26, 13, .3, (-31, -35.4, 2.1), 'gun', ch=.1)
    # headquarters: stepped armoured block
    P = rect(-8, 43, -6, 42, 7); Q = block(a, P, 2, 21, 2.6, 'wall', rim=1.6, plinth=0); a.frus(inset(P, -1), inset(P, -.7), 2, 4, 'conc2', ch=.2)
    for i in (1, 3, 7):
        F, w = side(P, Q, 2, 21, i); n = 5 if w > 20 else 1
        if n == 5:
            with a.frame(F):
                for k in range(n + 1): butt(a, 1.6 + k * (w - 3.2) / n, 2.8, 17.6, 3.0, .35, 'paint')
                if i == 1:
                    windows(a, 5, w * .5 - 4, 13.4, 2.6, 3, lit=.6); windows(a, w * .5 + 4, w - 5, 13.4, 2.6, 3, lit=.6)
                    a.haz(w - 2, .9, (w / 2, 2.6, 0))
    # main gate with roller door
    a.hull([(9.4, -10.6, 2), (25.6, -10.6, 2), (9.4, -4, 2), (25.6, -4, 2), (10.6, -8.6, 18.4), (24.4, -8.6, 18.4), (10.6, -4, 19.4), (24.4, -4, 19.4)], 'paint', ch=.5); a.box(11.6, .6, 12, (17.5, -10.3, 2.0), 'dark', rot=(-6, 0, 0))
    with a.hi():
        for k in range(7): a.box(11, .4, 1.1, (17.5, -10.9 + k * .17, 2.4 + k * 1.62), 'paint2')
    a.box(13.4, 1.6, 2.4, (17.5, -9.9, 14.2), 'team', ch=.25, rot=(-6, 0, 0)); a.lamp(.8, (11.2, -10.2, 15.4), (80, 0, 0), 'glowO', power=1.2); a.lamp(.8, (23.8, -10.2, 15.4), (80, 0, 0), 'glowO', power=1.2)
    # upper deck and watch tower
    U = rect(6, 36, 8, 38, 6); V = block(a, U, 21, 31, 2.0, 'paint', plinth=0, rim=1.4); F, w = side(U, V, 21, 31, 1)
    with a.frame(F): windows(a, 2, w - 2, 6.0, 2.5, 5, lit=.6)
    a.box(16, 14, .4, (21, 23, 31), 'team', ch=.15); a.emblem(5.4, (21, 23, 31.42), mat='white', bg='team')
    T = poly(8, 8.6, 22.5, 34, 32); a.frus(poly(8, 7.4, 22.5, 34, 32), poly(8, 6.4, 22.5, 34, 32), 21, 38, 'wall', ch=.3); a.frus(poly(8, 6.4, 22.5, 34, 32), T, 38, 40, 'paint2'); a.frus(T, poly(8, 9.2, 22.5, 34, 32), 40, 41, 'paint2'); a.frus(poly(8, 8.2, 22.5, 34, 32), poly(8, 7.2, 22.5, 34, 32), 41, 45.6, 'glass'); a.frus(poly(8, 8.4, 22.5, 34, 32), poly(8, 6.2, 22.5, 34, 32), 45.6, 47.6, 'paint', ch=.3)
    with a.hi():
        for i in range(8): p, q = poly(8, 8.3, 22.5, 34, 32)[i], poly(8, 7.3, 22.5, 34, 32)[i]; a.pipe([(*p, 41), (*q, 45.6)], .28, 'paint2', n=6)
    a.light((34, 22, 43), 'glowW', .8, 2); a.antenna(9, (36, 34, 47.4), .16, tip='glowR'); a.antenna(6, (32, 34, 47.4), .13)
    with a.part('dish', 11.4, 33, 31.2): a.cyl(1.2, 3, mat='gun', seg=10); a.lathe([(0, 0), (2.6, .5), (4.6, 1.8), (5.2, 3.0), (4.9, 3.1), (4.2, 2.1), (0, .7)], 18, (0, 0, 3.6), (0, 52, 0), mat='paint3'); a.pipe([(0, 0, 4), (3.4, 0, 7.0)], .2, 'dark', n=5)
    # fabrication hall on the left with ribbed barrel roof
    arc = [(-46 + 1.4, 2), (-44.6, 12)] + [(-28 + 16.6 * math.cos(R(180 - 180 * i / 10)), 12 + 11.4 * math.sin(R(180 * i / 10))) for i in range(1, 10)] + [(-11.4, 12), (-11.4, 2)]
    a.loft([[(x, y, z) for x, z in arc] for y in (8, 41)], 'paint2')
    for i, y in enumerate((8.4, 16.4, 24.4, 32.4, 40.4)): a.loft([[(-28 + (x + 28) * k, yy, 2 + (z - 2) * k) for x, z in arc] for yy, k in ((y - 1.3, 1.055), (y + 1.3, 1.055))], 'paint')
    with a.hi():
        for i in range(2, 9):
            b0, b1 = 180 - 18 * i, 180 - 18 * (i + 1)
            for j, y in enumerate((12.4, 20.4, 28.4, 36.4)):
                p0, p1 = (-28 + 16.6 * math.cos(R(b0)), y - 2.5, 12 + 11.4 * math.sin(R(b0))), (-28 + 16.6 * math.cos(R(b1)), y - 2.5, 12 + 11.4 * math.sin(R(b1)))
                with a.frame(a.on(p0, p1, (p0[0], y + 2.5, p0[2]))): L = math.dist(p0, p1); a.panel(L - .5, 4.8, (L / 2, 2.5, 0), .22, 'team' if j == 0 and 3 <= i <= 6 else 'wall', .3, .16)
    a.box(25, .5, 14.6, (-28, 7.0, 2), 'black'); a.box(22, .4, .8, (-28, 6.7, 14.6), 'glowO', hi=True); [a.light((x, 5, 13.6), 'glowO', 1.6, 2.4) for x in (-36, -28, -20)]
    with a.hi():
        for k in range(8): a.box(24, .5, 1.3, (-28, 6.7, 2.4 + k * 1.5), 'gun')
    for x in (-41.4, -14.6): a.haz(2, 13, (x, 6.6, 8.6), (90, 0, 0))
    acunit(a, 9, 8, 4.4, (-2.4, 34, 21.1), name='fan'); acunit(a, 9, 8, 4.4, (-2.4, 24, 21.1), name='fan3'); a.duct([(-2, 14, 21), (-2, 14, 25), (5, 14, 26)], 1.7)
    # crane on its turntable
    a.lathe([(10, 2), (10, 4), (8.6, 5), (7.4, 8.4), (0, 8.4)], 26, (-22, -20, 0), mat='paint2'); a.tube(10.1, 8, 1.4, (-22, -20, 2.4), 'haz', seg=26); a.shade(9, 6, (-22, -20, 9.6))
    with a.part('crane', -22, -20, 8.4): crane_boom(a, 25, 21)
    container(a, 13, (36, -40, 2.1), 4, 'paint'); container(a, 13, (37, -32.4, 2.1), 0, 'team'); container(a, 12, (36.4, -39.6, 8.9), 8, 'paint2'); a.crate(5, 4.6, 4, (-40, -9, 2.2), rot=(0, 0, 10)); a.crate(4, 4, 3.4, (-40.4, -14.6, 2.2), 'paint', rot=(0, 0, -20))
    for i, (x, y) in enumerate(((-6, -14), (-3, -13.2), (-4.4, -10.6), (43, -18), (41, -20.4))): a.drum(1.5, 3.9, (x, y, 2.2), ('red', 'paint2', 'yellow')[i % 3])
    for k in range(4): a.pipe([(-39.6, -40 + k * 1.2, 2.9), (-24, -40 + k * 1.2, 2.9)], .5, 'rust', n=6)
    flood(a, (42.4, -8, 2.2), 14, 200); flood(a, (-43, -38, 2.2), 14, 40)
    return a


def tech_v():
    """research campus: stepped tower with a turning dish, two glass domes and a cooling hall"""
    a = Art('tech_v', 1536, ex=.8, zdust=10); a.fac = 'v'
    P = rect(-44, 44, -36, 42, 12); Q = block(a, P, 0, 7, 1.6, 'wall', rim=1.4)
    for i in (1, 3, 7):
        F, w = side(P, Q, 0, 7, i); plated(a, F, w, 7, 9, .24, .84)
    # tower
    A1 = rect(-17, 17, -6, 30, 8); B1 = block(a, A1, 7, 27, 1.8, 'paint', plinth=0); F, w = side(A1, B1, 7, 27, 1)
    with a.frame(F):
        for y in (5, 9.6, 14.2): windows(a, 1.6, w - 1.6, y, 2.6, 5, lit=.6, mat='glowB', power=.7)
    for i in (0, 2):
        F, w = side(A1, B1, 7, 27, i)
        with a.frame(F): a.prism([(1, 1), (w - 1, 1), (w - 1.6, 18.6), (1.6, 18.6)], .8, ax='z', mat='team', ch=.2); a.boltrect(w - 4, 15, (w / 2, 9.6, .8), 2, 4, .22, .16)
    A2 = rect(-12.6, 12.6, -1, 25.6, 6); B2 = block(a, A2, 27, 41, 1.4, 'wall', plinth=0); F, w = side(A2, B2, 27, 41, 1)
    with a.frame(F): windows(a, 1, w - 1, 6, 6.4, 4, lit=.75, mat='glowB', power=.9)
    a.cyl(6.4, 3.4, (0, 12.4, 41), 'paint2', seg=22, ch=.4); a.torus(6.6, .5, (0, 12.4, 42.6), 'glowT', 30, 6)
    for i in range(6): b = R(60 * i); a.light((8.4 * math.cos(b), 12.4 + 8.4 * math.sin(b), 42.8), 'glowT', .9, 1)
    with a.part('dish', 0, 12.4, 44.4):
        a.cyl(3.4, 2.4, mat='gun', seg=16, ch=.3)
        for y in (-1, 1): a.hull([(-2, 3.4 * y, 2), (2, 3.4 * y, 2), (-1.2, 3.4 * y, 9.4), (1.2, 3.4 * y, 9.4), (-2, 2.4 * y, 2), (2, 2.4 * y, 2), (-1.2, 2.4 * y, 9.4), (1.2, 2.4 * y, 9.4)], 'paint', ch=.2)
        with a.at(.6, 0, 8.6, ry=46):
            a.lathe([(0, 0), (4, .5), (8, 2.0), (11, 4.2), (13.4, 7.2), (12.9, 7.6), (10.6, 4.9), (7.6, 2.8), (0, 1.2)], 28, mat='paint3', smooth=60); a.torus(13.2, .42, (0, 0, 7.4), 'team', 36, 6); a.cyl(3, 2.4, (0, 0, -2), 'paint2', seg=14, ch=.4)
            for b in (90, 210, 330): a.pipe([(9.4 * math.cos(R(b)), 9.4 * math.sin(R(b)), 3.8), (0, 0, 12.6)], .3, 'gun', n=5)
            a.cyl(1.2, 2.6, (0, 0, 11.6), 'dark', seg=12, ch=.2); a.sph(.9, (0, 0, 11.4), 'glowB', 10); a.light((0, 0, 9.6), 'glowB', 1.8, 1.6)
            with a.hi(): [a.pipe([(3 * math.cos(R(b)), 3 * math.sin(R(b)), .5), (8 * math.cos(R(b)), 8 * math.sin(R(b)), 2.1), (13 * math.cos(R(b)), 13 * math.sin(R(b)), 6.8)], .16, 'paint2', n=5) for b in range(0, 360, 30)]
    # two test domes
    for sx in (-1, 1):
        x, y = 28.6 * sx, -17; a.lathe([(13.4, 7), (13.4, 10), (12.4, 11)], 24, (x, y, 0), mat='paint2'); a.tube(13.6, 12, 1.4, (x, y, 8.0), 'team', seg=24); a.sph(12.2, (x, y, 10.6), 'glass', 24, 7, sc=(1, 1, .84), half=True)
        with a.hi():
            for k in range(8): b = R(45 * k); a.pipe([(x + 12.4 * math.cos(b) * math.cos(R(t)), y + 12.4 * math.sin(b) * math.cos(R(t)), 10.6 + 10.5 * math.sin(R(t))) for t in range(0, 91, 10)], .32, 'paint', n=6)
            for t in (28, 56): a.torus(12.4 * math.cos(R(t)), .28, (x, y, 10.6 + 10.5 * math.sin(R(t))), 'paint', 36, 6)
        a.cyl(1.8, 1.4, (x, y, 20.4), 'paint', seg=12, ch=.3)
        for k in range(5): b = R(72 * k + 20); a.light((x + 14 * math.cos(b), y + 14 * math.sin(b), 13), 'glowB', 1.0, 1.6)
        a.duct([(14.6 * sx, -8, 10), (18 * sx, -10, 10)], 2.2)
        # cooling blocks at the back
        acunit(a, 15, 9, 6, (31 * sx, 30, 7.1), fans=2, name='fan' if sx < 0 else 'fan5'); acunit(a, 15, 9, 6, (31 * sx, 19, 7.1), fans=2); a.duct([(23 * sx, 24.6, 9.6), (18.4 * sx, 22, 10.6), (16 * sx, 20, 10.6)], 1.7); tank_up(a, 3.6, 11, (38 * sx, 8, 7), 'paint3', 'team'); tank_up(a, 3.6, 11, (30.4 * sx, 8, 7), 'paint3', 'team')
    # entrance
    a.hull([(-9, -38, DEEP), (9, -38, DEEP), (-9, -30, DEEP), (9, -30, DEEP), (-7.6, -36.6, 13), (7.6, -36.6, 13), (-7.6, -28, 14.6), (7.6, -28, 14.6)], 'paint', ch=.5); a.box(10, .5, 9.4, (0, -37.6, 0), 'dark', rot=(-6, 0, 0)); a.box(8.4, .5, 7.6, (0, -37.8, .4), 'glowB', rot=(-6, 0, 0), hi=True); a.box(.5, .8, 8, (0, -37.9, .3), 'dark', rot=(-6, 0, 0), hi=True)
    for x in (-3, 3): a.light((x, -40, 4.6), 'glowB', 1.6, 2)
    a.box(14, 2, 1.8, (0, -37.4, 10.2), 'team', ch=.25, rot=(-6, 0, 0)); a.box(16, 6, .7, (0, -41, -.3), 'conc', ch=.1); a.emblem(5.2, (0, -20.6, 7.14)); a.box(9, 5.4, 3, (0, -28, 7), 'paint2', ch=.5)
    a.antenna(13, (12.6, 26.4, 27.6), .17, tip='glowR'); a.antenna(9, (10, 27.6, 27.6), .14); a.point('steam1', (31, 30, 15)); a.point('steam2', (-31, 30, 15))
    return a


def shrine_v():
    """sealed vault: a floating crystal held between four field pylons"""
    a = Art('shrine_v', 1024, ex=.8, zdust=10); a.fac = 'v'
    P = poly(8, 32.0, 22.5); Q = block(a, P, 0, 10, 3.0, 'wall', rim=1.6)
    for i in range(8):
        F, w = side(P, Q, 0, 10, i)
        with a.frame(F): a.prism([(2.4, 1.8), (w - 2.4, 1.8), (w - 4.4, 9.2), (4.4, 9.2)], .9, ax='z', mat='paint' if i % 2 else 'paint2', ch=.2); a.boltline((4, 2.8, .9), (w - 4, 2.8, .9), 5, .24, .18)
    a.lathe([(17, 10), (16, 13), (13.4, 14), (13.4, 12.8), (0, 12.8)], 28, mat='paint2'); a.cyl(13.2, .2, (0, 0, 12.8), 'black', seg=28); a.tube(12.4, 10.8, .4, (0, 0, 12.9), 'glowG', seg=32, hi=True); a.tube(16.6, 15.6, .8, (0, 0, 11.6), 'team', seg=28)
    for i in range(8): b = R(45 * i); a.light((10 * math.cos(b), 10 * math.sin(b), 14.6), 'glowG', 1.8, 2.4)
    for i in range(4):
        with a.at(0, 0, 0, rz=90 * i + 45):   # pylons leaning over the core
            a.hull([(16.4, -3.6, 10), (16.4, 3.6, 10), (24.6, -4.2, 10), (24.6, 4.2, 10), (17.6, -2.8, 27), (17.6, 2.8, 27), (22.4, -3.0, 25), (22.4, 3.0, 25)], 'paint', ch=.5); a.hull([(17.6, -2.8, 26.6), (17.6, 2.8, 26.6), (22.4, -3.0, 24.8), (22.4, 3.0, 24.8), (10.4, -1.7, 38.4), (10.4, 1.7, 38.4), (13.6, -1.8, 39.6), (13.6, 1.8, 39.6)], 'paint2', ch=.35)
            a.hull([(9.4, -1.4, 36.6), (9.4, 1.4, 36.6), (13.6, -2.2, 38), (13.6, 2.2, 38), (13.0, -2.2, 41.4), (13.0, 2.2, 41.4), (8.6, -1.2, 39.4), (8.6, 1.2, 39.4)], 'team', ch=.2); a.sph(1.2, (8.9, 0, 38.1), 'glowG', 10); a.light((7.4, 0, 37.6), 'glowG', 1.4, 1.2)
            a.box(.5, 1.6, 12, (16.4, 0, 12.4), 'glowG', rot=(0, 4, 0), hi=True); a.light((15, 0, 18), 'glowG', 1.4, 2)
            with a.hi(): [a.box(.5, 6.6, .7, (23.9 - k * .42, 0, 12.4 + k * 3.2), 'gun') for k in range(4)]
            a.duct([(25.6, 0, 6), (25.6, 0, 13), (22.4, 0, 14)], 1.3)
    with a.part('spin', 0, 0, 28):
        a.lathe([(0, -11.5), (4.6, -4.6), (5.6, 1.6), (4.0, 8.0), (0, 14)], 6, mat='crystal', smooth=5)
        for i in range(3): b = R(120 * i + 30); a.lathe([(0, -4), (1.5, -1.4), (1.7, 1), (0, 5)], 5, (8.4 * math.cos(b), 8.4 * math.sin(b), -2 + 3 * i), (10, 8, 20 * i), mat='crystal', smooth=5)
        a.light((0, 0, -13), 'glowG', .1, 1)
    # guard house and door in front
    a.hull([(-7.4, -33.4, DEEP), (7.4, -33.4, DEEP), (-7.4, -24, DEEP), (7.4, -24, DEEP), (-6.2, -31.4, 14), (6.2, -31.4, 14), (-6.2, -22, 15.4), (6.2, -22, 15.4)], 'paint', ch=.45); a.box(7.6, .5, 9.6, (0, -32.9, 0), 'dark', rot=(-8, 0, 0)); a.box(6.4, .5, 8.4, (0, -33.1, .3), 'paint2', rot=(-8, 0, 0), hi=True); a.haz(6.4, 1.2, (0, -32.9, 1.4), (82, 0, 0)); a.box(9.4, 1.6, 1.7, (0, -32.2, 11), 'team', ch=.2, rot=(-8, 0, 0)); a.emblem(2.3, (0, -27, 14.96), (-8, 0, 0))
    a.lamp(.6, (-5, -32.6, 11.4), (74, 0, 0), 'glowG', power=1.3); a.lamp(.6, (5, -32.6, 11.4), (74, 0, 0), 'glowG', power=1.3); a.antenna(9, (-20, 16, 10), .15, tip='glowR'); a.point('steam1', (0, 0, 40))
    return a


def airfield_v():
    """two marked landing pads, hangar and control tower"""
    a = Art('airfield_v', 1536, ex=.8, zdust=5); a.fac = 'v'
    for sx in (-1, 1):
        x, y = 24 * sx, -24; O = poly(8, 21.6, 22.5, x, y); a.frus(inset(O, -.8), O, DEEP, 1.1, 'conc', ch=.2)
        with a.hi():
            a.tube(17.4, 16.2, .05, (x, y, 1.1), 'yellow', seg=44); a.tube(9.6, 9.0, .05, (x, y, 1.1), 'white', seg=36)
            for s in (-1, 1): a.box(1.5, 9.4, .05, (x + 3.0 * s, y, 1.1), 'white')
            a.box(5, 1.5, .05, (x, y, 1.1), 'white'); a.text('0' + str(1 if sx < 0 else 2), 4, (x, y - 13, 1.1), (0, 0, 0), 'yellow')
            for i in range(8): p, q = inset(O, .8)[i], inset(O, .8)[(i + 1) % 8]; L = math.dist(p, q); a.box(L - .8, .9, .06, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 1.1), 'haz', rot=(0, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))))
        for i in range(8): p = poly(8, 18.9, 0, x, y)[i]; a.lamp(.55, (*p, 1.0), mat='glowW' if i % 2 else 'glowT', d=.4, power=1.2)
    a.box(9, 34, .5, (0, -24, -.1), 'conc2'); a.box(46, 8, .5, (0, 1.4, -.1), 'conc2')
    with a.hi():
        for y in (-36, -28, -20, -12): a.box(.9, 5, .05, (0, y, .4), 'yellow')
        a.box(40, .7, .05, (-4, 1.4, .4), 'yellow')
    # hangar with a wide open front
    prof = [(-23, DEEP), (23, DEEP), (22.4, 13), (15, 22.4), (5, 25.6), (-5, 25.6), (-15, 22.4), (-22.4, 13)]
    a.loft([[(-24 + x, y, z) for x, z in prof] for y in (7.4, 43)], 'wall')
    for y in (7.0, 19, 31, 43): a.loft([[(-24 + x * k, yy, z * k if z > 0 else z) for x, z in prof] for yy, k in ((y - 1.4, 1.045), (y + 1.4, 1.045))], 'paint2')
    roofs = [((22.4, 13), (15, 22.4)), ((15, 22.4), (5, 25.6)), ((5, 25.6), (-5, 25.6)), ((-5, 25.6), (-15, 22.4)), ((-15, 22.4), (-22.4, 13))]
    for i, y in enumerate((13, 25, 37)):
        for j, ((x0, z0), (x1, z1)) in enumerate(roofs):
            L = math.dist((x0, z0), (x1, z1))
            with a.frame(a.on((-24 + x0, y + 4.6, z0), (-24 + x1, y + 4.6, z1), (-24 + x0, y - 4.6, z0))): a.prism([(.8, .4), (L - .8, .4), (L - .8, 8.8), (.8, 8.8)], .5, ax='z', mat='team' if (i == 0 and j in (1, 2, 3)) else 'paint', ch=.12); a.boltrect(L - 3, 6.6, (L / 2, 4.6, .5), 3, 2, .2, .14)
    a.emblem(4.0, (-24, 13, 26.2)); acunit(a, 9, 8, 3.4, (-24, 31, 25.9), name='fan')
    a.box(36, .6, 19 - DEEP, (-24, 5.9, DEEP), 'black'); a.box(30, .3, .8, (-24, 5.6, 17), 'glowW', hi=True); [a.light((x, 4, 15), 'glowW', 1.6, 2.6) for x in (-36, -24, -12)]
    for s in (-1, 1): a.box(3.4, 3.0, 20 - DEEP, (-24 + 19.6 * s, 5.6, DEEP), 'paint', ch=.4); a.haz(2.2, 16, (-24 + 19.6 * s, 4.06, 9), (90, 0, 0)); a.box(8, .7, 18, (-24 + 13.6 * s, 5.2, .2), 'paint2', ch=.1)
    a.box(42, 3.4, 3.4, (-24, 5.8, 18.6), 'paint', ch=.5); a.box(22, .4, 2.2, (-24, 4.0, 19.2), 'stencil', hi=True); a.text('HANGAR 1', 1.9, (-24, 3.78, 20.3), (90, 0, 0))
    # control tower
    P = rect(12, 44, 18, 42, 4); Q = block(a, P, 0, 12, 1.2, 'wall'); F, w = side(P, Q, 0, 12, 1)
    with a.frame(F): windows(a, 2, w * .5, 7.6, 2.5, 4, lit=.5); a.haz(w - .6, .9, (w / 2, 1.5, 0))
    a.door(3.6, 6, (37, 17.7, 0)); cx, cy = 28, 27; a.frus(poly(8, 7, 22.5, cx, cy), poly(8, 5.6, 22.5, cx, cy), 12, 28, 'paint', ch=.3); a.tube(6.7, 5, 2.6, (cx, cy, 19), 'team', seg=8, phase=22.5)
    a.frus(poly(8, 5.8, 22.5, cx, cy), poly(8, 9.4, 22.5, cx, cy), 28, 30.4, 'paint2', ch=.2); a.frus(poly(8, 8.6, 22.5, cx, cy), poly(8, 9.6, 22.5, cx, cy), 30.4, 35.4, 'glass'); a.frus(poly(8, 10.2, 22.5, cx, cy), poly(8, 8, 22.5, cx, cy), 35.4, 37.4, 'paint', ch=.3)
    with a.hi():
        for i in range(8): a.pipe([(*poly(8, 8.7, 22.5, cx, cy)[i], 30.4), (*poly(8, 9.7, 22.5, cx, cy)[i], 35.4)], .28, 'paint2', n=6)
    for b in (225, 270, 315): a.light((cx + 11 * math.cos(R(b)), cy + 11 * math.sin(R(b)), 33), 'glowW', .8, 1.6)
    with a.part('spin', cx, cy, 37.4): a.cyl(1.0, 2.2, mat='gun', seg=10); a.hull([(.4, -5, 1.6), (.4, 5, 1.6), (.4, -4.4, 4.4), (.4, 4.4, 4.4), (-.8, -3.6, 2), (-.8, 3.6, 2), (-.8, -3.4, 4.0), (-.8, 3.4, 4.0)], 'paint3', ch=.12); a.box(1.4, 2, 1.4, (-1.4, 0, 2), 'dark', ch=.2)
    a.antenna(8, (cx + 4, cy + 4, 37), .14, tip='glowR'); acunit(a, 7, 6, 3, (39, 36, 12.1)); acunit(a, 7, 6, 3, (17, 36, 12.1))
    # fuel tanks and ordnance
    tank_up(a, 4.0, 12, (6, 14.6, 0), 'paint3', 'red'); tank_up(a, 4.0, 12, (6, 24, 0), 'paint3', 'red'); a.pipe([(6, 10.4, 1), (6, 4, 1), (6, -1, .8)], .5, 'steel', n=6, bend=1)
    for i in range(3): a.cx(.9, 6.4, (39, 8 + i * 2.1, 1.4), 'paint2', seg=10); a.cx(.92, .6, (41, 8 + i * 2.1, 1.4), 'yellow', seg=10, hi=True)
    a.box(8, 7.4, .6, (39, 10, 0), 'yellow', ch=.1); flood(a, (45, -44, 0), 15, 135); flood(a, (-45, -44, 0), 15, 45); flood(a, (45, 10, 0), 15, 215)
    return a


def shield_v():
    """dome generator: coil column under a glowing emitter, held by four bracing arms"""
    a = Art('shield_v', 1024, ex=.8, zdust=10); a.fac = 'v'
    P = poly(8, 29, 22.5); Q = block(a, P, 0, 8, 2.4, 'wall', rim=1.5)
    for i in range(8):
        F, w = side(P, Q, 0, 8, i)
        with a.frame(F): a.prism([(2.2, 1.6), (w - 2.2, 1.6), (w - 3.8, 7.2), (3.8, 7.2)], .8, ax='z', mat='paint2' if i % 2 else 'paint', ch=.18); a.strip(w * .4, .5, (w / 2, 4.4, .8), .1, power=.8)
    a.lathe([(15, 8), (14, 11.4), (9.4, 13), (8.4, 13)], 26, mat='paint'); a.tube(14.6, 13, 1.2, (0, 0, 9.4), 'team', seg=26); a.cyl(4.6, 20, (0, 0, 13), 'gun', seg=20)
    for z in (14.4, 18.2, 22, 25.8): a.torus(6.4, 1.15, (0, 0, z), 'copper', 26, 8); a.torus(6.4, .5, (0, 0, z + 1.9), 'glowT', 26, 6); [a.light((8 * math.cos(R(b)), 8 * math.sin(R(b)), z + 1.9), 'glowT', .9, 1.0) for b in range(0, 360, 60)]
    a.lathe([(6, 28.4), (8.2, 30), (8.2, 32), (5.4, 33.6)], 24, mat='paint2'); a.sph(6.0, (0, 0, 37.6), 'glowT', 22)
    for i in range(6): b = R(60 * i); a.light((8.4 * math.cos(b), 8.4 * math.sin(b), 37), 'glowT', 1.6, 2)
    for i in range(4):
        with a.at(0, 0, 0, rz=90 * i + 45):
            a.hull([(17, -3.4, 8), (17, 3.4, 8), (24, -3.8, 8), (24, 3.8, 8), (17.4, -2.4, 25), (17.4, 2.4, 25), (21.6, -2.6, 24), (21.6, 2.6, 24)], 'paint', ch=.45); a.hull([(17.4, -2.2, 24.8), (17.4, 2.2, 24.8), (21.4, -2.4, 23.8), (21.4, 2.4, 23.8), (8.4, -1.4, 34.2), (8.4, 1.4, 34.2), (10.4, -1.4, 36.4), (10.4, 1.4, 36.4)], 'team', ch=.3)
            a.box(1.2, 3.4, 2.4, (7.6, 0, 34.2), 'dark', ch=.2); a.cable((20, 0, 10), (7, 0, 14), .6, .5, hi=False); a.lamp(.6, (22.9, 0, 17), (0, 86, 0), 'glowT', power=1)
            with a.hi(): [a.box(.5, 5.6, .7, (23.2 - k * .5, 0, 11 + k * 3.4), 'gun') for k in range(4)]
    with a.part('spin', 0, 0, 37.6):
        for rx, m in ((14, 'steel'), (-14, 'paint2')):
            with a.at(0, 0, 0, rx=rx): a.lathe([(8.6, -.5), (9.5, -.5), (9.5, .5), (8.6, .5), (8.6, -.5)], 30, mat=m); [a.box(1.6, 1.4, 1.8, (9.2 * math.cos(R(b)), 9.2 * math.sin(R(b)), -.9), 'team', rot=(0, 0, b), ch=.2) for b in (0, 180)]
    a.hull([(-6.4, -30.4, DEEP), (6.4, -30.4, DEEP), (-6.4, -22, DEEP), (6.4, -22, DEEP), (-5.4, -28.6, 11), (5.4, -28.6, 11), (-5.4, -20, 12), (5.4, -20, 12)], 'paint', ch=.4); a.door(4.6, 7, (0, -29.9, 0), (-7, 0, 0)); a.box(8, 1.2, 1.4, (0, -29.2, 8.8), 'team', ch=.2, rot=(-9, 0, 0)); a.emblem(1.9, (0, -24.4, 11.5), (-7, 0, 0))
    acunit(a, 6, 6, 3, (-17.6, 0, 8.1), rot=(0, 0, 90)); acunit(a, 6, 6, 3, (17.6, 0, 8.1), rot=(0, 0, 90)); a.antenna(9, (0, 21, 8), .15, tip='glowR')
    return a


def outpost_v():
    """forward base: the crawler braced on folded-out decks, with radar mast, bunkers and tents"""
    a = Art('outpost_v', 1536, ex=.8, zdust=7); a.fac = 'v'
    # fold-out deck plates around the hull
    for x, y, w, l, rz in ((0, -26, 40, 22, 0), (0, 27, 40, 20, 0), (-33, 0, 20, 34, 0), (34, 0, 20, 34, 0)):
        a.box(w, l, 2.0 - DEEP, (x, y, DEEP), 'gun', ch=.35); a.box(w - 3, l - 3, .3, (x, y, 2.0), 'paint2', ch=.1)
        with a.hi(): a.plates(w - 4, l - 4, max(2, int(w / 9)), max(2, int(l / 9)), (x, y, 2.3), h=.14, mat='roof', bolt=.2)
    with a.sym4(): a.hull([(18, 14, 2), (24, 14, 2), (18, 20, 2), (24, 20, 2), (15, 11, 9), (19, 11, 9), (15, 15, 9), (19, 15, 9)], 'paint2', ch=.3); a.cyl(1.2, 9, (24.4, 18.4, DEEP), 'steel', seg=10); a.cyl(3.0, 1.0, (24.4, 18.4, -.4), 'gun', seg=14)
    # braced hull
    P = rect(-24, 24, -15, 15, 5); Q = block(a, P, 2, 20, 2.2, 'paint', plinth=0, rim=1.4); a.frus(inset(P, -.8), inset(P, -.5), 2, 4.4, 'paint2', ch=.2); F, w = side(P, Q, 2, 20, 1)
    with a.frame(F):
        a.prism([(2, 3.4), (w * .32, 3.4), (w * .32, 14.6), (2, 14.6)], .9, ax='z', mat='team', ch=.2); a.prism([(w * .68, 3.4), (w - 2, 3.4), (w - 2, 14.6), (w * .68, 14.6)], .9, ax='z', mat='team', ch=.2); a.boltrect(9, 9, (w * .17, 9, .9), 3, 3, .24, .18); a.boltrect(9, 9, (w * .83, 9, .9), 3, 3, .24, .18)
        a.box(11.4, 13, .4, (w / 2, 6.6, 0), 'dark', ch=.1); a.box(9.4, 11.4, .5, (w / 2, 6.2, 0), 'black', hi=True); a.box(8.6, .7, .3, (w / 2, 11.0, .5), 'glowW', hi=True); a.light((w / 2, 9.4, 2.4), 'glowW', 1.6, 2.4)
        windows(a, w * .34, w * .66, 15.6, 1.6, 4, lit=.8)
    a.prism([(-15.6, 5.2), (-26, 2.2), (-26, 1.8), (-15.6, 4.4)], 9.6, ax='x', mat='gun')
    # upper deck: bridge, mast, vents
    U = rect(-18, 3, -9, 11, 3); V = block(a, U, 20, 29, 1.6, 'wall', plinth=0); F, w = side(U, V, 20, 29, 1)
    with a.frame(F): windows(a, 1.4, w - 1.4, 5.4, 2.8, 5, lit=.55)
    a.emblem(4.6, (-7.4, 1, 29.14)); a.lathe([(5.4, 20), (4.6, 23), (3.2, 24), (2.6, 34.6), (4, 35.4), (4, 36.4), (0, 36.4)], 14, (13, 1, 0), mat='paint2'); a.tube(3.4, 2, 1.6, (13, 1, 29), 'team', seg=14)
    with a.part('dish', 13, 1, 36.4):
        a.cyl(2.0, 1.6, mat='gun', seg=12); a.hull([(1.6, -9, 1.4), (1.6, 9, 1.4), (1.6, -8, 7.4), (1.6, 8, 7.4), (-.8, -6.4, 2.0), (-.8, 6.4, 2.0), (-.8, -6, 6.6), (-.8, 6, 6.6)], 'paint3', ch=.2); a.box(.3, 14, 4, (1.7, 0, 2.4), 'gun', hi=True); a.box(2.8, 4, 3, (-2, 0, 2.6), 'paint2', ch=.3); a.lamp(.4, (0, 0, 7.2), mat='glowR', d=.4)
    acunit(a, 8, 7, 3.4, (13, -8.4, 20.1), name='fan'); acunit(a, 8, 7, 3.4, (13, 9.4, 20.1)); a.antenna(10, (-15, 8.4, 29), .16, tip='glowR')
    # bunkers on the side decks, tents, stores
    for sx in (-1, 1):
        B = rect(33.6 * sx - 7, 33.6 * sx + 7, -8, 8, 2.6); C = block(a, B, 2.2, 10.4, 1.8, 'wall', plinth=0, rim=1); F, w = side(B, C, 2.2, 10.4, 1)
        with a.frame(F): a.box(w - 4, 1.6, .5, (w / 2, 4.8, 0), 'black', hi=True); a.box(w - 2.6, .6, 1.2, (w / 2, 6.4, 0), 'paint2', ch=.15)
        a.box(8, 9, .4, (33.6 * sx, 0, 10.5), 'team', ch=.1); sandbags(a, [(44.6 * sx, 12), (46.4 * sx, 0), (44.6 * sx, -13)], 3); flood(a, (43 * sx, -20, 0), 14, 270 + 25 * sx)
        a.prism([(-6.4, 0), (6.4, 0), (5.6, 4.6), (0, 8.4), (-5.6, 4.6)], 13, (33 * sx, 28, 0), ax='y', mat='cloth', ch=.2); a.box(4.4, .3, 5.6, (33 * sx, 21.4, 0), 'black', hi=True)
        with a.hi(): [a.pipe([(33 * sx - 6.5, 22 + 3 * k, 0), (33 * sx - 5.7, 22 + 3 * k, 4.7), (33 * sx, 22 + 3 * k, 8.5), (33 * sx + 5.7, 22 + 3 * k, 4.7), (33 * sx + 6.5, 22 + 3 * k, 0)], .16, 'paint2', n=5) for k in range(5)]
    container(a, 13, (-10, 28, 2.3), 0, 'paint'); container(a, 13, (6, 29, 2.3), 6, 'paint2'); a.crate(5, 4.4, 4, (15, -30, 2.3), rot=(0, 0, 12)); a.crate(4, 4, 3.2, (15.6, -24, 2.3), 'paint', rot=(0, 0, -16)); a.crate(3.4, 3.4, 2.8, (14.6, -30, 6.3), 'paint', rot=(0, 0, 30))
    for i, (x, y) in enumerate(((-16, -31), (-13, -32), (-15, -28.6))): a.drum(1.5, 3.9, (x, y, 2.3), ('red', 'paint2', 'yellow')[i])
    return a


ALL = [yard_v, power_v, refinery_v, barracks_v, factory_v, turret_v, guard_v, missile_v, tech_v, shrine_v, airfield_v, shield_v, outpost_v]
