"""Vanguard Coalition vehicles: tan slab armour, exposed bolts, big square machinery."""
from cfart import *


def gear(a, L, w, y, z=4.6, r=3.0, road=5, rr=2.1, x0=0, zr=None):
    """tracks with sprocket, idler and road wheels, both sides"""
    zr = rr + .7 if zr is None else zr
    with a.sym():
        xs = [lerp(-L / 2 + r + 1.6, L / 2 - r - 1.6, i / (road - 1)) + x0 for i in range(road)]
        a.track([(-L / 2 + r + x0, z, r - .7), (L / 2 - r + x0, z, r - .7), (xs[0], zr, rr), (xs[-1], zr, rr)], w, y, th=.8, pad=1.7)
        for x in xs: a.wheel(rr, w * .74, (x, y + w * .1, zr), hub='paint2', tyre=None, seg=14)
        for x in (-L / 2 + r + x0, L / 2 - r + x0): a.wheel(r - .8, w * .74, (x, y + w * .1, z), hub='dark', tyre=None, seg=14)


def side_text(a, txt, size, x, y, z, mat='white'):
    """the same lettering on the left and right side of a vehicle, readable on both"""
    a.text(txt, size, (x, y, z), (90, 0, 180), mat); a.text(txt, size, (x, -y, z), (90, 0, 0), mat)


def headlight(a, at, r=.75, rot=(0, 72, 0)):
    a.lamp(r, at, rot, 'glowW', 'dark', .8, 1.2)
    with a.at(*at, *rot), a.hi():
        for y in (-r * 1.5, r * 1.5): a.pipe([(-r * 1.3, y, 0), (-r * 1.3, y, 1.5), (r * 1.3, y, 1.5), (r * 1.3, y, 0)], .11, 'steel', n=6)


def smoke_tubes(a, at, n=3, rot=(0, 0, 0)):
    with a.at(*at, *rot):
        a.box(1.1 * n + .5, 1.1, 1.3, (0, 0, 0), 'dark', ch=.15)
        for i in range(n):
            with a.at((i - (n - 1) / 2) * 1.1, .2, .9, -48): a.cyl(.44, 1.7, (0, 0, 0), 'dark', seg=8); a.cyl(.3, .06, (0, 0, 1.7), 'black', seg=8, hi=True)


def rws(a, at, mat='dark'):
    """remote machine gun"""
    with a.at(*at):
        a.cyl(1.0, .5, mat='dark', seg=12); a.box(1.4, 1.3, 1.3, (0, 0, .5), 'paint2', ch=.18); a.box(1.2, .7, .8, (-.1, 1.0, .8), 'paint2', ch=.1)
        a.cx(.2, 4.2, (2.4, 0, 1.3), 'gun', seg=8); a.cx(.34, 1.2, (1.2, 0, 1.3), 'dark', seg=8)
        a.lamp(.26, (.62, -.75, 1.4), (0, 90, 0), 'glowB', 'dark', .3, .3, hi=True); a.box(.6, .6, .7, (.3, -.75, 1.05), 'dark', hi=True)


def team_plates(a, xs, l, y, w, z):
    """bolted cover plates in the team colour on top of the fenders, where the game camera sees them (inside a.sym())"""
    for x in xs:
        a.box(l, w, .35, (x, y, z - .05), 'team', ch=.12)
        with a.hi(): a.boltrect(l - 1.1, w - 1.1, (x, y, z + .3), 3, 2, .22, .14)


def tank_v():
    a = Art('tank_v', 1024); a.fac = 'v'
    gear(a, 36, 5.2, 10.7, z=4.9, r=3.4, road=6, rr=2.0)
    # hull tub and sloped front
    a.prism([(17.4, 6.4), (15.2, 3.4), (-15.5, 3.2), (-17.6, 5.2), (-17.6, 9.2), (-15.8, 11), (8.6, 11), (17, 7.6)], 16.4, mat='paint', ch=.35)
    with a.hi():   # engine deck and glacis detail
        with a.frame(a.on((8.6, 0, 11), (17, 0, 7.6), (8.6, 5, 11))):
            a.panel(6.4, 13.4, (3.9, 0, 0), .22, 'team', bolt=.2); a.recess(2.6, 4.4, (3.2, -3.4, .2), .3)
            for y in (1.6, 3.4, 5.2): a.box(3.2, 1.35, .5, (4, y, .2), 'track', ch=.12); a.box(3.4, .3, .7, (4, y, .2), 'steel')
    with a.sym():
        # fenders: front slope, long slab, rear flap
        a.prism([(18.6, 5.2), (18.6, 6.0), (15.0, 9.6), (-14.8, 9.6), (-18.2, 7.4), (-18.2, 6.4), (-14.6, 8.5), (14.4, 8.5)], 6.6, (0, 11.1, 0), mat='paint', ch=.2)
        # bolted side armour blocks, the middle pair in team colour
        for i, (x, w, m) in enumerate(((11.6, 6.8, 'paint'), (4.2, 7.2, 'team'), (-3.6, 7.2, 'team'), (-11.4, 7.2, 'paint'))):
            with a.at(x, 14.0, 4.0):
                a.box(w, 1.5, 4.7, mat=m, ch=.4, tp=(1, .6), sh=(0, -.25))
                with a.hi():
                    a.boltline((-w / 2 + .9, .55, 3.9), (w / 2 - .9, .55, 3.9), 3, .26, .3) ; a.box(w * .55, .5, 1.6, (0, .55, 1.0), m, ch=.15)
        headlight(a, (15.7, 6.6, 8.6))
        with a.hi():
            a.torus(.7, .2, (17.8, 5.4, 6.0), 'steel', 14, 6, (90, 0, 0)); a.box(1.2, 1.2, .8, (17.2, 5.4, 6.2), 'dark', ch=.1)
            a.vent(6.4, 5.6, 6, (-11.6, 4.0, 11.0), 'dark', 'paint2', .45, along='y')
            a.boltline((-15, 8.9, 9.6), (13.6, 8.9, 9.6), 9, .2, .16); a.boltline((-15, 13.6, 9.6), (13.6, 13.6, 9.6), 9, .2, .16)
        # stowage on the fenders
        team_plates(a, (-3.0, 3.9), 6.6, 11.2, 4.2, 9.6)
        a.box(5.2, 3.2, 1.7, (-9.6, 11.2, 9.6), 'paint2', ch=.22); a.box(3.0, 3.2, 1.3, (9.6, 11.4, 9.6), 'paint', ch=.2)
        a.box(2.4, 3.0, 2.2, (-14.4, 11.2, 9.4), 'cloth', ch=.6)
        # exhausts
        a.box(1.8, 3.4, 2.4, (-18.2, 4.6, 6.6), 'dark', ch=.2); a.vent(2.4, 3.0, 4, (-19.12, 4.6, 7.8), 'steel', 'dark', .2, rot=(0, -90, 0)); a.soot((-18.2, 4.6, 8.8), 4.2, .7)
    a.box(1.0, 5.2, 3.2, (-18.0, 0, 5.2), 'paint2', ch=.25)
    a.cyl(5.9, .8, (-1, 0, 11), 'dark', seg=28)
    a.shade(7.4, 5, (-1.6, 0, 12.0))
    with a.part('turret', -1, 0, 11.6):
        lo = [(8.6, 3.2), (4.6, 7.4), (-6.2, 7.6), (-9.4, 5.6), (-9.4, -5.6), (-6.2, -7.6), (4.6, -7.4), (8.6, -3.2)]
        mid = [(9.6, 3.4), (5.2, 8.3), (-6.6, 8.5), (-10.6, 6.0), (-10.6, -6.0), (-6.6, -8.5), (5.2, -8.3), (9.6, -3.4)]
        hi = [(6.2, 2.8), (2.8, 6.2), (-6.0, 6.4), (-9.4, 5.0), (-9.4, -5.0), (-6.0, -6.4), (2.8, -6.2), (6.2, -2.8)]
        a.frus(lo, mid, 0, 2.4, 'paint2'); a.frus(mid, hi, 2.4, 6.4, 'paint', ch=.3)
        with a.sym():
            # cheek armour: a thick slab standing off the turret front quarter
            f = a.on((9.9, 3.5, 2.0), (5.3, 8.6, 2.0), (6.6, 3.0, 6.6))
            with a.frame(f):
                a.prism([(.2, .1), (6.6, .1), (6.3, 3.6), (5.4, 5.0), (1.2, 5.0), (.2, 3.4)], 1.1, ax='z', mat='team', ch=.25)
                with a.hi(): a.bolts([(1.2, .9, 1.1), (5.6, .9, 1.1), (1.7, 4.2, 1.1), (5.0, 4.2, 1.1)], .28, .2); a.box(.18, 4.6, .06, (3.4, 2.5, 1.09), 'black')
            f = a.on((4.6, 8.75, 2.2), (-6.4, 8.95, 2.2), (4.2, 7.0, 6.0))
            with a.frame(f):
                a.prism([(.2, 0), (10.4, 0), (9.8, 3.4), (1.2, 3.4)], .8, ax='z', mat='team', ch=.2)
                with a.hi():
                    a.boltline((1.2, .6, .8), (9.4, .6, .8), 5, .22, .18); a.box(.16, 3.2, .05, (3.6, 1.7, .79), 'black'); a.box(.16, 3.2, .05, (7.0, 1.7, .79), 'black')
            smoke_tubes(a, (-7.6, 8.4, 3.4), 3, (0, 0, 10))
        # gun
        a.box(3.6, 6.2, 4.2, (8.0, 0, 2.2), 'paint2', ch=.5, tp=(.7, .85)); a.cx(1.75, 3.4, (10.6, 0, 4.5), 'dark', seg=14, ch=.25)
        a.barrel(22.4, 1.12, 10.6, 4.5)
        with a.hi(): a.cx(.35, 3.2, (10.2, 2.0, 4.4), 'gun', seg=8); a.boltrect(2.2, 4.8, (8.2, 0, 6.42), 2, 3, .2, .14)
        # roof
        with a.at(0, 0, 6.4):
            a.hatch(1.7, (-3.4, 3.0, 0), 'paint', .5, hi=False); a.cyl(2.5, .9, (-3.6, -2.8, 0), 'paint2', seg=14, ch=.2); a.hatch(1.55, (-3.6, -2.8, .9), 'paint', .4)
            with a.hi():
                for q in range(8): b = R(q * 45 + 22); a.box(.9, .5, .5, (-3.6 + 2.15 * math.cos(b), -2.8 + 2.15 * math.sin(b), .85), 'glass', rot=(0, 0, q * 45 + 112))
                a.panel(4.4, 3.6, (1.8, 2.4, 0), .18, bolt=.16); a.emblem(1.5, (1.8, 2.4, .2), (0, 0, 90), 'v'); a.text('07', 2.4, (2.4, -2.6, 0), (0, 0, 90), 'white')
                a.vent(2.6, 5.6, 4, (-7.9, 0, 0), 'dark', 'paint2', .3, along='y')
            a.box(1.9, 1.7, 1.7, (3.6, -.2, 0), 'paint2', ch=.2); a.box(.12, 1.2, .9, (4.56, -.2, .5), 'glass', hi=True)
            rws(a, (-.6, -.2, 0))
        # bustle rack
        a.box(3.0, 9.4, 3.2, (-11.8, 0, 1.9), 'paint2', ch=.3)
        with a.hi():
            a.rail([(-10.8, -4.9, 5.1), (-13.4, -4.9, 5.1), (-13.4, 4.9, 5.1), (-10.8, 4.9, 5.1)], 1.0, .14, 'steel', mid=False)
        a.box(2.3, 3.6, 1.3, (-12, -2.6, 5.1), 'cloth', ch=.35); a.box(2.2, 3.2, 1.5, (-12, 2.2, 5.1), 'paint2', ch=.15)
        a.antenna(9.5, (-9.4, 5.2, 5.4), .12, lean=(-2.2, .4)); a.antenna(7, (-9.4, -5.2, 5.4), .12, lean=(-1.6, -.3))
    return a


def pod(a, x0, x1, w, y, r=3.2, z=4.6, road=3, rr=2.0, skirt='paint'):
    """one short track unit of the four under a heavy hull"""
    zr = rr + .7; xs = [lerp(x0 + r + 1.2, x1 - r - 1.2, i / (road - 1)) for i in range(road)]
    a.track([(x0 + r, z, r - .7), (x1 - r, z, r - .7), (xs[0], zr, rr), (xs[-1], zr, rr)], w, y, th=.85, pad=1.8)
    for x in xs: a.wheel(rr, w * .74, (x, y + w * .1, zr), hub='paint2', tyre=None, seg=14)
    for x in (x0 + r, x1 - r): a.wheel(r - .8, w * .74, (x, y + w * .1, z), hub='dark', tyre=None, seg=14)


def rocket_box(a, nx, nz, d=1.5, L=8, mat='paint', tip='red'):
    """launcher box firing along +x, centred on the origin, nx tubes across and nz high"""
    w, h = nx * d + .7, nz * d + .7
    a.cbox(L, w, h, mat=mat, ch=.3)
    for sx in (-1, 1): a.cbox(.7, w + .5, h + .5, (sx * (L / 2 - .5), 0, 0), 'dark', ch=.15)
    for i in range(nx):
        for k in range(nz):
            y, z = (i - (nx - 1) / 2) * d, (k - (nz - 1) / 2) * d
            a.cx(d * .43, .3, (L / 2 + .1, y, z), 'dark', seg=10, hi=True); a.cx(d * .34, .1, (L / 2 + .26, y, z), 'black', seg=10, hi=True)
            with a.at(L / 2 + .05, y, z, ry=90), a.hi(): a.cyl(d * .26, .5, (0, 0, 0), tip, r2=.05, seg=8)
            a.cx(d * .36, .3, (-L / 2 - .1, y, z), 'black', seg=10, hi=True)


def htank_v():
    a = Art('htank_v', 1024); a.fac = 'v'
    with a.sym():
        pod(a, 4.6, 23.4, 7.2, 16.2, 3.6, 5.0, 3); pod(a, -24.2, -5.2, 7.2, 16.2, 3.6, 5.0, 3)
        for x0, x1, m in ((4.2, 23.4, 'paint'), (-24.4, -5.0, 'paint')):   # armoured pod covers with a team coloured face
            a.prism([(x0, 7.4), (x0 + 1.8, 11.0), (x1 - 2.6, 11.0), (x1 + .5, 8.0), (x1 + .5, 6.6), (x1 - 1.4, 8.2), (x0 + .6, 6.6)], 8.2, (0, 16.4, 0), mat=m, ch=.25)
            with a.at((x0 + x1) / 2, 20.6, 4.6):
                a.box(x1 - x0 - 4.4, 1.2, 5.4, mat='team', ch=.35, tp=(1, .7), sh=(0, -.15))
                with a.hi():
                    a.boltline((-(x1 - x0) / 2 + 3.4, .5, 4.6), ((x1 - x0) / 2 - 3.4, .5, 4.6), 5, .28, .3); a.box(.2, .3, 5, (-2.6, .5, .2), 'black'); a.box(.2, .3, 5, (2.6, .5, .2), 'black')
            with a.hi(): a.boltline((x0 + 2.6, 19.6, 11), (x1 - 3.4, 19.6, 11), 7, .24, .18); a.panel(x1 - x0 - 6, 5, ((x0 + x1) / 2, 16.2, 11), .22, 'team', c=.6, bolt=.2)
        a.box(4.6, 5.0, 4.6, (-.4, 13.6, 4.4), 'dark', ch=.3); a.cy(2.3, 1.2, (-.4, 16.4, 6.4), 'steel', seg=14)
        with a.hi(): a.pipe([(-4.4, 14.6, 8.4), (-1.6, 15.4, 9.4), (1.2, 15.4, 9.4), (4.2, 14.6, 8.4)], .4, 'rubber', n=8, bend=1)
    a.prism([(22.2, 7.0), (19.6, 4.0), (-20, 3.8), (-22.6, 6.0), (-22.6, 11.6), (-20.4, 13.8), (10.6, 13.8), (21.4, 9.6)], 25, mat='paint', ch=.45)
    with a.sym(): a.prism([(18.6, 9.6), (9.8, 13.7), (-19.4, 13.7), (-21.8, 11.2), (-21.8, 7), (18.6, 7)], 3.0, (0, 13.6, 0), mat='paint2', ch=.3)
    with a.hi():
        with a.frame(a.on((10.6, 0, 13.8), (21.4, 0, 9.6), (10.6, 5, 13.8))):
            for y in (-7.6, 0, 7.6): a.panel(8.6, 6.6, (5.4, y, 0), .26, bolt=.24)
            a.emblem(2.3, (5.4, 0, .3), (0, 0, 90)); a.text('CITADEL', 2.0, (8.7, 7.6, .27), (0, 0, 90), 'white'); a.box(1.2, 5, .7, (2.6, -7.6, .2), 'track', ch=.1); a.box(1.2, 5, .7, (4.4, -7.6, .2), 'track', ch=.1); a.box(1.2, 5, .7, (6.2, -7.6, .2), 'track', ch=.1)
    with a.sym():
        headlight(a, (20.6, 9.4, 10.6), .9, (0, 68, 0)); headlight(a, (20.9, 6.9, 10.2), .7, (0, 68, 0))
        with a.hi():
            a.torus(.9, .26, (22.2, 9.4, 7.4), 'steel', 14, 6, (90, 0, 0)); a.vent(8, 6, 7, (-15.6, 8.4, 13.8), 'dark', 'paint2', .5, along='y')
        a.exhaust(1.15, 5.2, (-21.6, 8.6, 12.6), (0, -28, 0)); a.box(3.2, 5.6, 2.6, (-22.8, 7.6, 6.4), 'paint2', ch=.3)
    a.fan(2.7, (-15.6, 0, 14.1), 7, 'steel', hi=True); a.tube(3.5, 2.8, .8, (-15.6, 0, 13.8), 'dark', seg=20); a.grate(5, 5, (-15.6, 0, 14.4), 6, 1, 'dark', .15, .16)
    a.haz(1.0, 14, (-22.7, 0, 10.4), (0, -90, 0)); a.box(1.6, 8, 3.2, (-23, 0, 5.8), 'dark', ch=.3)
    a.cyl(8.6, .9, (-3, 0, 13.7), 'dark', seg=32); a.shade(10.5, 6, (-3.6, 0, 15))
    with a.part('turret', -3, 0, 14.4):
        lo = [(11.4, 5.4), (6.4, 10.0), (-9.4, 10.4), (-13.6, 7.6)]; mid = [(12.6, 5.8), (7.2, 11.2), (-10, 11.6), (-15, 8.2)]; hi = [(7.6, 4.8), (3.6, 8.2), (-9, 8.8), (-13.2, 6.6)]
        f = lambda p: p + [(x, -y) for x, y in p[::-1]]
        a.frus(f(lo), f(mid), 0, 2.8, 'paint2'); a.frus(f(mid), f(hi), 2.8, 8.2, 'paint', ch=.35)
        with a.sym():
            with a.frame(a.on((12.9, 5.9, 2.4), (7.3, 11.6, 2.4), (8.0, 4.9, 8.2))):
                a.prism([(.2, .1), (7.8, .1), (7.4, 4.4), (6.2, 6.2), (1.4, 6.2), (.2, 4.4)], 1.3, ax='z', mat='team', ch=.3)
                with a.hi(): a.bolts([(1.3, 1, 1.3), (6.6, 1, 1.3), (1.9, 5.3, 1.3), (5.8, 5.3, 1.3)], .32, .24); a.box(.2, 5.8, .06, (4, 3, 1.29), 'black')
            with a.frame(a.on((6.8, 11.5, 2.6), (-9.8, 11.9, 2.6), (6.0, 8.6, 7.8))):
                a.prism([(.2, 0), (15.8, 0), (15, 4.4), (1.4, 4.4)], .9, ax='z', mat='paint', ch=.25)
                with a.hi():
                    a.boltline((1.4, .7, .9), (14.8, .7, .9), 7, .26, .2); [a.box(.18, 4.2, .05, (x, 2.2, .89), 'black') for x in (4.2, 8.2, 12.2)]
            # missile racks on both shoulders
            a.box(5.4, 2.6, 2.6, (-5.6, 11.6, 5.6), 'dark', ch=.3)
            with a.at(-4.8, 14.6, 9.0, ry=-12):
                rocket_box(a, 2, 3, 1.55, 9.4, 'paint'); a.cbox(3.4, .5, 3.6, (-.2, 2.05, 0), 'team', ch=.12)
        # twin guns
        a.box(4.4, 13.4, 5.0, (10.2, 0, 2.4), 'paint2', ch=.6, tp=(.7, .9))
        for y in (-4.3, 4.3):
            a.cx(2.1, 4.4, (13.4, y, 5.2), 'dark', seg=14, ch=.3); a.barrel(27.2, 1.35, 13.4, 5.2, y)
        with a.hi(): a.cx(.4, 4, (13.4, 0, 6), 'gun', seg=8); a.box(2.4, 2.2, 1.6, (12.2, 0, 5.4), 'dark', ch=.2); a.boltrect(2.4, 12, (10.6, 0, 7.42), 2, 6, .24, .16)
        with a.at(0, 0, 8.2):
            a.cyl(3.0, 1.0, (-2.6, 4.2, 0), 'paint2', seg=16, ch=.2); a.hatch(2.0, (-2.6, 4.2, 1.0), 'paint', .5)
            with a.hi():
                for q in range(8): b = R(q * 45 + 22); a.box(1.0, .55, .55, (-2.6 + 2.6 * math.cos(b), 4.2 + 2.6 * math.sin(b), .95), 'glass', rot=(0, 0, q * 45 + 112))
                a.panel(6, 6.4, (-2.4, -4, 0), .2, bolt=.2); a.text('12', 3.6, (-2.4, -4, .22), (0, 0, 90), 'white'); a.vent(3, 9, 6, (-10, 0, 0), 'dark', 'paint2', .4, along='y'); a.panel(3.6, 3.4, (3.6, 0, 0), .2, bolt=.18)
            rws(a, (2.4, -2.2, 0)); a.box(2.2, 2.0, 2.0, (4.4, 3.2, 0), 'paint2', ch=.25); a.box(.12, 1.4, 1.0, (5.5, 3.2, .6), 'glass', hi=True)
        # rear stowage and radar mast
        a.box(3.6, 13, 4.2, (-15.8, 0, 2.2), 'paint2', ch=.35)
        with a.hi(): a.rail([(-14.4, -6.6, 6.4), (-17.8, -6.6, 6.4), (-17.8, 6.6, 6.4), (-14.4, 6.6, 6.4)], 1.3, .17, 'steel', mid=False)
        a.box(2.8, 4.2, 1.8, (-16, -3.4, 6.4), 'cloth', ch=.5); a.box(2.6, 4.0, 1.9, (-16, 2.6, 6.4), 'paint2', ch=.2)
        a.antenna(11, (-12.4, 6.6, 6.6), .14, lean=(-2.6, .4)); a.antenna(8, (-12.4, -6.6, 6.6), .14, lean=(-1.8, -.3))
    return a


def truck_wheels(a, xs, y, r=3.4, w=3.8, hub='paint2'):
    with a.sym():
        for x in xs: a.wheel(r, w, (x, y, r), hub=hub, seg=18)
        with a.hi():
            for x in xs: a.cy(.5, 4, (x, y - 3, r), 'dark', seg=8)


def mlrs_v():
    a = Art('mlrs_v', 1024); a.fac = 'v'
    truck_wheels(a, (13.2, -4.2, -12.6), 10.4, 3.5, 4.2)
    a.box(36, 13, 2.6, (.5, 0, 4.4), 'dark', ch=.3)
    # armoured cab, sloped nose
    a.prism([(20.4, 5.2), (20.4, 8.0), (18.6, 9.6), (14.4, 14.6), (7.6, 14.8), (6.8, 13.8), (6.8, 5.2)], 21, mat='paint', ch=.45)
    with a.hi():
        with a.frame(a.on((18.6, 0, 9.6), (14.4, 0, 14.6), (18.6, -5, 9.6))):
            for y in (-5, 5): a.box(4.4, 8.4, .1, (3.4, y, 0), 'glass'); a.recess(5.0, 9.0, (3.4, y, 0), .3, 'paint2', 'glass', .35)
            a.box(5, .6, .4, (3.4, 0, 0), 'paint')
        a.panel(5, 9, (10.6, 0, 14.8), .25, bolt=.2); a.emblem(2.0, (10.6, 0, 15.06), (0, 0, 90))
    with a.sym():
        with a.at(10.6, 10.5, 6.0):
            a.box(6.4, .6, 7.4, mat='team', ch=.2)
            with a.hi(): a.box(4.4, .8, 2.4, (0, 0, 4.4), 'glass'); a.box(1.2, .9, .3, (-2, 0, 3.4), 'steel')
        # wheel arches
        for x in (13.2, -4.2, -12.6): a.prism([(x - 4.6, 5.6), (x - 3.4, 8.2), (x + 3.4, 8.2), (x + 4.6, 5.6), (x + 4.2, 5.4), (x + 3.0, 7.4), (x - 3.0, 7.4), (x - 4.2, 5.4)], 5, (0, 10.6, 0), mat='paint2', ch=0)
        headlight(a, (20.0, 7.4, 6.4), .85, (0, 88, 0)); a.box(1.4, 3.0, 2.0, (4.8, 10, 4.6), 'paint2', ch=.25); a.drum(1.5, 5.4, (1.4, 10.4, 4.8), 'steel', (0, 90, 0))
        a.exhaust(.6, 9.5, (5.6, 8.6, 6.8))
        with a.hi(): a.torus(.7, .2, (20.7, 4.6, 5.6), 'steel', 14, 6, (90, 0, 0)); a.box(.5, 1.6, 2.4, (18.8, 11.2, 9.8), 'dark', ch=.1)
    side_text(a, 'J-4', 1.9, 10.6, 10.82, 7.8)
    a.box(1.6, 16, 2.6, (21, 0, 4.2), 'dark', ch=.4); a.haz(.12, 14, (21.84, 0, 5.4), (0, 90, 0), h=.1)
    # flat bed with stabilisers
    a.box(24, 17.4, 2.2, (-5.4, 0, 6.9), 'paint', ch=.3); a.box(3.0, 20.4, 3.6, (-17.2, 0, 4.2), 'paint2', ch=.4)
    with a.hi():
        a.plates(22, 16, 5, 4, (-5.4, 0, 9.1), h=.12, mat='paint2', gap=.3)
        for y in (-9.6, 9.6): a.lamp(.45, (-18.7, y, 6), (0, -90, 0), 'glowR', 'dark', .3, .5)
    a.cyl(5.2, 1.0, (-5, 0, 9.0), 'dark', seg=24)
    a.shade(6.5, 6, (-5.5, 0, 11))
    with a.part('turret', -5, 0, 9.6):
        a.cyl(4.6, 2.2, (0, 0, .2), 'paint2', seg=20, ch=.4)
        with a.sym(): a.prism([(-4.5, 1.6), (3.0, 1.6), (.8, 13.2), (-3.0, 13.2)], 1.2, (0, 7.7, 0), mat='paint', ch=.25); a.cy(1.5, 1.8, (-1.0, 7.9, 11.6), 'steel', seg=12)
        a.box(7, 14.2, 1.6, (-.6, 0, 1.4), 'paint2', ch=.3)
        with a.at(-.9, 0, 10.7, ry=-20):
            for y in (-3.55, 3.55):
                with a.at(0, y, 0): rocket_box(a, 4, 4, 1.62, 15.6, 'paint')
            a.cbox(14, 1.2, 5.8, (0, 0, 0), 'dark', ch=.15); a.cbox(11.4, 13.9, .5, (-.6, 0, 3.75), 'team', ch=.15)
            with a.hi(): a.text('JAVELIN', 2.6, (-.6, 0, 4.02), (0, 0, 90), 'white'); a.boltrect(10.6, 13, (-.6, 0, 4.0), 4, 5, .22, .16)
        a.pipe([(-3.4, 0, 2.6), (-3.8, 0, 8.6)], .8, 'steel', n=10); a.pipe([(-3.4, 0, 2.6), (-3.6, 0, 5.6)], 1.15, 'dark', n=10)
        a.antenna(8, (-3.6, 6.2, 2.4), .12, lean=(-2, .4))
    return a


def buggy_v():
    a = Art('buggy_v', 1024); a.fac = 'v'
    truck_wheels(a, (10.0, -9.0), 9.4, 4.0, 4.4)
    a.box(24, 9, 2.4, (.6, 0, 3.4), 'dark', ch=.4)
    # faceted nose, cabin, engine deck
    a.prism([(16.4, 5.0), (16.0, 6.6), (8.2, 9.2), (4.0, 13.0), (-3.2, 13.2), (-6.4, 10.4), (-13.8, 9.6), (-14.4, 5.2), (-12, 3.6), (13.6, 3.6)], 11.4, mat='paint', ch=.4)
    with a.hi():
        with a.frame(a.on((8.2, 0, 9.2), (4.0, 0, 13.0), (8.2, -5, 9.2))): a.recess(4.8, 10.2, (2.9, 0, 0), .3, 'paint2', 'glass', .45); a.box(5, .4, .35, (2.9, 0, 0), 'paint2')
        with a.frame(a.on((16.0, 0, 6.6), (8.2, 0, 9.2), (16, 5, 6.6))): a.panel(6.4, 9.6, (4.1, 0, 0), .22, 'team', bolt=.18); a.stripe(6.2, 1.6, (4.1, 0, .23), mat='paint'); a.vent(2.4, 6, 4, (6.4, 0, .1), 'dark', 'paint2', .3, along='y')
    with a.sym():
        a.prism([(3.6, 12.4), (-3.0, 12.6), (-5.6, 9.8), (7.4, 9.0)], .4, (0, 5.6, 0), mat='glass', ch=0)
        with a.hi():
            for x in (-.6,): a.box(.7, .7, 4.0, (x, 5.7, 9.0), 'paint')
        for x in (10.0, -9.0):   # wide fenders with a team coloured top plate
            a.prism([(x - 5.4, 6.4), (x - 4.4, 9.2), (x + 3.6, 9.4), (x + 5.8, 6.6), (x + 5.0, 6.2), (x + 3.2, 8.4), (x - 4.0, 8.2), (x - 4.8, 6.0)], 6.0, (0, 9.3, 0), mat='paint', ch=.18)
            a.box(5.6, 4.0, .5, (x - .4, 9.5, 9.15), 'team', ch=.2, rot=(0, -1.4, 0))
            with a.hi():
                a.boltline((x - 2.6, 11.0, 9.62), (x + 1.8, 11.0, 9.72), 3, .2, .16); a.boltline((x - 2.6, 8.0, 9.62), (x + 1.8, 8.0, 9.72), 3, .2, .16)
                a.box(2.4, .5, 1.2, (x - .4, 12.1, 7.2), 'paint2', ch=.12)
            a.pipe([(x, 4.6, 5.2), (x, 8.4, 4.4)], .7, 'steel', n=8); a.pipe([(x - 1.4, 5.4, 9.2), (x - .6, 8, 5)], .5, 'yellow', n=8, hi=True)
        a.box(9.4, 2.6, 2.2, (.5, 7.2, 3.6), 'paint2', ch=.35); a.box(6, 1.6, 3.2, (.4, 6.6, 5.6), 'paint', ch=.3)
        headlight(a, (15.7, 3.9, 6.0), .8, (0, 80, 0)); a.lamp(.45, (-14.3, 4.4, 7.6), (0, -90, 0), 'glowR', 'dark', .3, .5)
        with a.hi(): a.pipe([(17.4, 0, 4.0), (17.4, 5.2, 4.0), (16.4, 6.2, 5.4), (15.4, 6.2, 7.4)], .36, 'dark', n=8, bend=.8); a.pipe([(17.4, 0, 6.4), (17.4, 3.8, 6.4), (17.4, 4.6, 4.0)], .3, 'dark', n=8, bend=.5)
        a.exhaust(.55, 4, (-13.4, 3.4, 9), (0, -50, 0))
        # rear cage and spare gear
        a.pipe([(-4.6, 5.2, 11.4), (-6.4, 5.2, 14.0), (-12.4, 5.2, 13.0), (-13.6, 5.2, 9.6)], .38, 'dark', n=8, bend=1)
    a.crate(4.0, 6.6, 2.6, (-9.8, 0, 9.9), 'paint2')
    a.pipe([(-12.4, -5.2, 13.0), (-12.4, 5.2, 13.0)], .38, 'dark', n=8)
    a.cyl(3.4, .7, (-5, 0, 11.6), 'dark', seg=18); a.shade(3.6, 3, (-5, 0, 13))
    with a.part('turret', -5, 0, 12.0):
        a.cyl(2.9, 1.2, mat='paint2', seg=16, ch=.25)
        a.box(4.2, 4.6, 2.6, (0, 0, 1.0), 'paint', ch=.4, tp=(.75, .85))
        with a.at(1.2, 0, 1.9):
            a.cx(1.3, 3, (1.4, 0, 0), 'dark', seg=12, ch=.2)
            for y, z in poly(4, .5, 45): a.cx(.26, 9.4, (7.4, y, z), 'gun', seg=6)
            a.cx(.9, .5, (9.4, 0, 0), 'dark', seg=12); a.cx(.85, .4, (11.9, 0, 0), 'dark', seg=12)
        with a.at(-.6, 3.7, 3.2, ry=-8): rocket_box(a, 2, 2, 1.35, 6.4, 'paint2'); a.cbox(4, .3, 2.4, (0, 1.85, 0), 'team', ch=.08)
        a.box(2, 1.4, 1.2, (-.6, 2.3, 2.2), 'dark', ch=.15); a.box(1.6, 1.6, 1.6, (-.4, -2.9, 2.4), 'paint2', ch=.2); a.lamp(.5, (.42, -2.9, 3.2), (0, 90, 0), 'glowB', 'dark', .3, .5)
        a.antenna(7, (-1.8, -1.8, 3.2), .11, lean=(-1.8, -.3))
    return a


def arty_v():
    a = Art('arty_v', 1024); a.fac = 'v'
    gear(a, 41, 5.4, 11.6, z=5.0, r=3.5, road=7, rr=2.0, x0=-1)
    a.prism([(18.6, 6.4), (16.6, 3.6), (-18.4, 3.4), (-21.6, 5.4), (-21.6, 9.4), (-20, 10.6), (10.0, 10.6), (18.0, 7.8)], 18, mat='paint', ch=.4)
    with a.sym():
        a.prism([(19.6, 5.6), (19.6, 6.4), (15.8, 9.8), (-17.6, 9.8), (-21.4, 7.8), (-21.4, 6.8), (-17.4, 8.7), (15.2, 8.7)], 6.8, (0, 12.2, 0), mat='paint', ch=.2)
        for i, (x, w, m) in enumerate(((11.8, 7.4, 'paint'), (3.6, 7.8, 'paint'), (-5.0, 8.2, 'team'), (-13.8, 8.2, 'paint'))):
            with a.at(x, 15.2, 4.2):
                a.box(w, 1.3, 4.6, mat=m, ch=.35, tp=(1, .6), sh=(0, -.2))
                with a.hi(): a.boltline((-w / 2 + 1, .45, 3.8), (w / 2 - 1, .45, 3.8), 3, .26, .3)
        headlight(a, (17.6, 7, 8.6)); a.box(5, 3.2, 1.6, (11.4, 12.4, 9.8), 'paint2', ch=.2); a.box(3.4, 3.2, 1.8, (-17, 12.4, 9.6), 'cloth', ch=.5); team_plates(a, (-8.4, 2.6), 10.6, 12.3, 4.2, 9.8)
        with a.hi(): a.boltline((-17, 9.4, 9.8), (15, 9.4, 9.8), 10, .2, .16); a.boltline((-17, 15, 9.8), (15, 15, 9.8), 10, .2, .16); a.vent(6, 5, 6, (8.2, 4.6, 10.6), 'dark', 'paint2', .4)
        # recoil spades folded down at the back
        a.prism([(-20.6, 7.6), (-24.6, 3.4), (-25.8, .4), (-24.8, .2), (-21.6, 3.6), (-19.6, 6)], 2.0, (0, 6.4, 0), mat='paint2', ch=.2); a.pipe([(-19.8, 6.4, 8.6), (-24, 6.4, 4.2)], .55, 'steel', n=8)
    a.box(1.4, 16, 5.0, (-25.0, 0, .2), 'paint2', ch=.3, tp=(.5, 1), sh=(.9, 0)); a.haz(.1, 13, (-25.3, 0, 2.6), (0, -80, 0), h=.1)
    a.cyl(8.6, 1.4, (0, 0, 10.6), 'dark', seg=32, ch=.2); a.shade(10.6, 7, (-1, 0, 13.4))
    with a.part('turret', 0, 0, 12.4):
        # big slab-sided gun house, open slot at the front
        a.prism([(8.6, .2), (9.6, 3.6), (5.4, 10.4), (-9.2, 11.6), (-13.2, 10.0), (-14.0, 3.0), (-12.2, .2)], 17, mat='paint', ch=.55)
        with a.sym():
            a.prism([(6.6, 1.4), (7.4, 3.8), (4.0, 9.2), (-8.4, 10.2), (-11.8, 9.0), (-12.4, 3.0), (-11.0, 1.4)], .9, (0, 8.7, 0), mat='team', ch=.3)
            with a.at(0, 9.2, 0), a.hi():
                a.boltline((-10, .0, 8.6), (3.4, .0, 8.2), 6, .26, .1); [a.box(.2, .1, 6.6, (x, 0, 2.2), 'black') for x in (-7.6, -2.8, 2.0)]; a.box(3, .3, 4.4, (-5.2, 0, 3.0), 'team', ch=.1)
            smoke_tubes(a, (5.4, 7.2, 9.6), 3, (0, 0, 20)); a.box(3, 1.2, 1.6, (-13.2, 6, 5.4), 'dark', ch=.2)
        side_text(a, 'L-15', 2.6, -5.2, 9.52, 5.2)
        a.box(5.4, 7.4, 7.4, (7.0, 0, 2.6), 'dark', ch=.6)
        with a.at(5.0, 0, 6.6, ry=-20.5):
            a.box(9, 5.0, 5.0, (4.4, 0, -2.5), 'paint2', ch=.6); a.cx(2.1, 5, (10, 0, 0), 'dark', seg=16, ch=.3)
            a.barrel(20.2, 1.25, 7.8, 0); 
            for y in (-1.5, 1.5): a.cx(.62, 9, (13.4, y, 1.9), 'steel', seg=8); a.cx(.85, 4, (10.6, y, 1.9), 'paint2', seg=10, ch=.15)
            a.cbox(1.0, 4.6, 1.0, (17.6, 0, 1.7), 'dark', ch=.15)
        with a.at(-3.6, 0, 11.1, ry=-4.7):
            a.hatch(2.0, (-1.2, 4.0, 0), 'paint', .5, hi=False); a.cyl(2.6, 1.0, (0, -4.0, 0), 'paint2', seg=16, ch=.2); a.hatch(1.8, (0, -4.0, 1), 'paint', .4); rws(a, (3.4, -4.0, .1))
            with a.hi():
                a.panel(5.4, 5.6, (4.6, 3.6, 0), .2, 'team', bolt=.18); a.emblem(2.2, (4.6, 3.6, .22), (0, 0, 90)); a.vent(3.4, 5.6, 5, (-5.6, 3.6, .1), 'dark', 'paint2', .4, along='y')
        # ammunition bustle and range radar
        a.box(4.4, 13.6, 6.0, (-15.4, 0, 2.6), 'paint2', ch=.4)
        with a.hi(): a.door(3.6, 4.6, (-17.7, -3.0, 3.0), (0, 0, -90)); a.door(3.6, 4.6, (-17.7, 3.0, 3.0), (0, 0, -90)); a.boltrect(3.4, 12, (-15.4, 0, 8.6), 3, 5, .22, .16)
        a.cyl(1.1, 2.6, (-14.8, 4.4, 8.6), 'dark', seg=10); a.box(1.0, 5.4, 3.0, (-14.6, 4.4, 11.0), 'paint2', ch=.2, rot=(0, -14, 0)); a.box(.14, 4.6, 2.3, (-14.1, 4.4, 11.35), 'glass', hi=True, rot=(0, -14, 0))
        a.antenna(10, (-14.4, -5.6, 8.6), .13, lean=(-2.4, -.3)); a.antenna(7, (-12, -7.4, 10.6), .12, lean=(-1.6, -.3))
    return a


def harv_v():
    a = Art('harv_v', 1024); a.fac = 'v'
    gear(a, 38, 6.2, 11.6, z=5.0, r=3.6, road=6, rr=2.2, x0=-.6)
    a.prism([(15.2, 5.6), (13.8, 3.4), (-16.4, 3.4), (-18.4, 5.4), (-18.4, 11), (15.6, 11)], 17.4, mat='paint2', ch=.35)
    with a.sym():
        a.prism([(18.2, 5.8), (17.8, 7.4), (14.8, 10.4), (-15.4, 10.4), (-18.8, 8.4), (-18.8, 7.4), (-15.2, 9.3), (14.4, 9.3)], 7.4, (0, 12.0, 0), mat='paint', ch=.2)
        for i, (x, w, m) in enumerate(((10.6, 7.6, 'paint'), (2.2, 8.2, 'team'), (-6.4, 8.2, 'team'), (-14.0, 6.4, 'paint'))):
            with a.at(x, 15.4, 4.6):
                a.box(w, 1.2, 4.6, mat=m, ch=.3, tp=(1, .6), sh=(0, -.2))
                with a.hi(): a.boltline((-w / 2 + 1, .4, 3.8), (w / 2 - 1, .4, 3.8), 3, .26, .3); a.box(w * .5, .4, 1.5, (0, .45, 1.1), m, ch=.12)
        team_plates(a, (-7.6, 5.6), 12.8, 12.6, 4.6, 10.4)
        # load bed walls with ribs
        a.prism([(4.0, 10.6), (4.0, 19.4), (-14.8, 19.4), (-16.6, 17.6), (-16.6, 10.6)], 1.5, (0, 7.6, 0), mat='paint', ch=.2)
        for x in (1.6, -3.0, -7.6, -12.2): a.prism([(0, 0), (2.6, 0), (.5, 8.2), (0, 8.2)], 1.1, (x, 8.3, 10.6), ax='x', mat='paint2', ch=.12)
        a.box(20.6, 1.0, .9, (-6.2, 7.6, 19.2), 'yellow', ch=.15)
        a.lamp(.5, (-18.7, 7.4, 9.4), (0, -90, 0), 'glowR', 'dark', .3, .6)
        with a.hi(): a.boltline((-14, 8.38, 18.2), (3, 8.38, 18.2), 8, .22, .2)
    # bed floor, front bulkhead, tailgate
    a.box(20, 14, .8, (-6.2, 0, 11.6), 'dark'); a.box(1.4, 15.6, 9.6, (4.6, 0, 10.6), 'paint2', ch=.25); a.box(1.4, 14, 7.6, (-16.2, 0, 11), 'paint', ch=.25, rot=(0, -8, 0))
    a.haz(.1, 12, (-17.05, 0, 13.4), (0, -82, 0), h=.12); a.haz(.1, 12, (-17.5, 0, 16.4), (0, -82, 0), h=.12)
    with a.hi():
        for y in (-4.6, 0, 4.6): a.box(1.0, .5, 6.4, (-17.2, y, 11.4), 'steel', rot=(0, -8, 0))
    # cab: tall armoured glasshouse on the left, engine house on the right
    with a.at(10.4, -4.6, 10.8):
        a.prism([(-4.6, 0), (6.4, 0), (6.6, 3.6), (3.8, 9.8), (-3.6, 10.2), (-4.6, 9.2)], 9.6, mat='paint', ch=.45)
        with a.hi():
            with a.frame(a.on((6.6, 0, 3.6), (3.8, 0, 9.8), (6.6, -5, 3.6))): a.recess(6.2, 8.4, (3.4, 0, 0), .35, 'paint2', 'glass', .55); a.box(6, .5, .4, (3.4, 0, 0), 'paint2')
            for sy in (-1, 1):
                with a.at(.2, sy * 4.8, 3.8, rx=-90 * sy): a.recess(6, 4.4, (0, -2.2 * sy, 0), .25, 'paint2', 'glass', .4)
            a.panel(5.6, 7.4, (0, 0, 10.05), .25, 'team', bolt=.2); a.emblem(2.3, (0, 0, 10.32), (0, 0, 90))
        a.lamp(.6, (3.6, -3, 9.6), (0, 70, 0), 'glowW', 'dark', .7, 1); a.lamp(.6, (3.6, 3, 9.6), (0, 70, 0), 'glowW', 'dark', .7, 1)
        a.antenna(8, (-3.4, -3.4, 10.2), .13, lean=(-2, -.3)); a.cyl(.5, .7, (-2.6, 3, 10.2), 'dark', seg=8); a.sph(.62, (-2.6, 3, 11.1), 'glowO', 10, half=False, hi=True); a.light((-2.6, 3, 12), 'glowO', 1, .7)
    with a.at(10.2, 5.0, 10.8):
        a.box(10, 8.6, 6.0, mat='paint2', ch=.45); a.fan(2.4, (-1.6, 0, 6.3), 7, hi=True); a.tube(3.1, 2.5, .7, (-1.6, 0, 6.0), 'dark', seg=18); a.grate(4.4, 4.4, (-1.6, 0, 6.6), 6, 1, 'dark', .12, .14)
        a.exhaust(.95, 6.4, (3.2, 2.4, 5.8)); a.exhaust(.95, 5.2, (3.2, -1.4, 5.8)); a.vent(5, 4, 5, (5.02, 0, 3.0), 'dark', 'paint', .35, rot=(0, 90, 0), along='y'); a.vent(6, 3.6, 5, (0, 4.32, 3), 'dark', 'paint', .35, rot=(-90, 0, 0))
    # collector head: arms, hood, toothed roller
    with a.sym():
        a.prism([(13.6, 4.0), (13.6, 8.4), (18.6, 9.2), (22.6, 7.0), (22.6, 2.4), (20.8, 1.2), (17.4, 1.6)], 1.6, (0, 13.2, 0), mat='team', ch=.25)
        a.pipe([(14.2, 10.6, 9.6), (18.8, 10.6, 8.6)], .8, 'steel', n=8); a.pipe([(12.2, 10.6, 10.2), (16.2, 10.6, 9.2)], 1.15, 'dark', n=10)
        with a.hi(): a.cyl(1.7, .5, (19.6, 14, 4.8), 'steel', rot=(-90, 0, 0), seg=16)
    a.prism([(14.4, 8.8), (18.6, 9.8), (22.4, 8.0), (22.8, 6.6), (22.0, 6.9), (18.4, 8.6), (14.4, 7.6)], 26, mat='paint', ch=.2)
    a.haz(2.6, 24, (20.3, 0, 9.03), (0, 25, 0), h=.1); a.box(5.5, 24, 1, (17.4, 0, 1.4), 'dark')
    with a.part('roll', 19.6, 0, 4.8):
        a.cy(2.5, 24, (0, 0, 0), 'dark', seg=14)
        for i in range(6):
            with a.at(0, 0, 0, ry=60 * i):
                for k in range(8):
                    y = -10.5 + 3 * k + (1.5 if i % 2 else 0)
                    if abs(y) < 11.8: a.box(1.0, 1.1, 2.0, (0, y, 2.2), 'steel', tp=(.35, .5), sh=(.45, 0))
    return a


def mcv_v():
    a = Art('mcv_v', 1536); a.fac = 'v'
    # four big track units
    with a.sym():
        pod(a, 9, 33, 7.0, 13.6, 4.6, 6.2, 4, 2.4); pod(a, -31, -6, 7.0, 13.6, 4.6, 6.2, 4, 2.4)
        for x0, x1, m in ((8.4, 33.6, 'paint'), (-31.6, -5.4, 'paint')):
            a.prism([(x0, 9.2), (x0 + 2, 13.2), (x1 - 3.4, 13.2), (x1 + .4, 9.6), (x1 + .4, 8.2), (x1 - 1.8, 10.2), (x0 + .6, 8.2)], 8, (0, 13.6, 0), mat=m, ch=.3)
            with a.at((x0 + x1) / 2, 17.6, 6.2):
                a.box(x1 - x0 - 6, 1.0, 5.4, mat='team', ch=.3)
                with a.hi(): a.boltline((-(x1 - x0) / 2 + 4.4, .5, 4.6), ((x1 - x0) / 2 - 4.4, .5, 4.6), 7, .28, .3); [a.box(.2, .2, 5, (q, .5, .2), 'black') for q in (-4.5, 0, 4.5)]
            with a.hi(): a.boltline((x0 + 3, 16.8, 13.2), (x1 - 4.4, 16.8, 13.2), 8, .24, .2); a.panel(x1 - x0 - 9, 5, ((x0 + x1) / 2 - .6, 14, 13.2), .25, 'team', c=.7, bolt=.22)
    a.box(62, 19, 6, (0, 0, 7), 'dark', ch=.6)
    # cab
    a.prism([(35.6, 9.0), (36.0, 12.0), (33.0, 15.0), (28.6, 22.4), (19.6, 23.0), (18.4, 21.6), (18.4, 9.0)], 21, mat='paint', ch=.6)
    with a.hi():
        with a.frame(a.on((33.0, 0, 15.0), (28.6, 0, 22.4), (33, -5, 15))):
            a.recess(6.2, 18.4, (4.3, 0, 0), .4, 'paint2', 'glass', .55); [a.box(6, .5, .45, (4.3, y, 0), 'paint2') for y in (-4.6, 0, 4.6)]
        with a.frame(a.on((36.0, 0, 12.0), (33.0, 0, 15.0), (36, 5, 12))): a.vent(3.4, 13, 5, (2.1, 0, 0), 'dark', 'paint2', .4, along='y')
        a.panel(7, 11, (24, 0, 22.8), .3, 'team', bolt=.24, rot=(0, -3.8, 0)); a.emblem(3.4, (24, 0, 23.1), (0, -3.8, 90))
    with a.sym():
        with a.at(24.6, 10.5, 11.0):
            a.box(7.6, .6, 9.4, mat='paint2', ch=.25)
            with a.hi(): a.box(5.6, .85, 3.2, (.2, 0, 5.2), 'glass'); a.box(1.4, 1.0, .35, (-2.4, 0, 4.0), 'steel'); a.ladder(6, 2.4, (0, 0, -5.6), (0, 0, 180))
        headlight(a, (35.4, 8.4, 11.4), 1.1, (0, 86, 0)); headlight(a, (35.4, 5.6, 11.4), .8, (0, 86, 0)); a.cyl(.6, .8, (20.4, 8.4, 22.6), 'dark', seg=8); a.sph(.75, (20.4, 8.4, 23.8), 'glowO', 10, hi=True); a.light((20.4, 8.4, 25), 'glowO', 1.2, .8)
    a.box(2.6, 25, 4.0, (36, 0, 5.6), 'dark', ch=.6); a.haz(2.6, 23, (37.35, 0, 7.6), (0, 90, 0), h=.12)
    # folded base: ribbed hall with roof hatches, lying crane, side containers
    a.prism([(16.6, 13), (16.6, 25.4), (14.4, 27.8), (-26.6, 27.8), (-30.6, 23.6), (-30.6, 13)], 22, mat='paint', ch=.6)
    with a.sym():
        for x in (13, 5.4, -2.2, -9.8, -17.4, -25): a.box(1.5, 1.6, 13.6, (x, 11.4, 12.6), 'paint2', ch=.25, tp=(1, .5), sh=(0, -.4))
        for i, x in enumerate((9.2, 1.6, -6.0, -13.6, -21.2)):
            with a.at(x, 11.0, 14.4):
                a.box(5.6, .7, 9.6, mat='team' if i in (1, 2, 3) else 'paint', ch=.25)
                with a.hi(): a.box(4.2, .9, .5, (0, 0, 4.6), 'dark')
        a.box(41, 3.4, 2.4, (-6.6, 9.4, 27.6), 'paint2', ch=.5)
    with a.hi():
        for i, x in enumerate((8.4, -1.4, -11.2, -21)): a.panel(8.6, 14.6, (x, 0, 27.8), .35, ('paint', 'paint2', 'team', 'paint2')[i], .8, .3)
        a.text('FC-01', 5.2, (-1.4, 0, 28.18), (0, 0, 90), 'white'); a.vent(5.4, 11, 8, (8.4, 0, 28.1), 'dark', 'paint', .5, along='y')
    a.fan(3.6, (-21, 0, 28.5), 8, hi=True); a.tube(4.6, 3.8, 1.2, (-21, 0, 28.0), 'dark', seg=24); a.grate(6.4, 6.4, (-21, 0, 29), 8, 1, 'dark', .15, .17)
    # crane boom folded along the roof, hook over the cab
    with a.at(-14.6, 7.6, 30):
        a.cyl(2.6, 2.2, mat='paint2', seg=16, ch=.3); a.box(6, 4, 3.4, (0, 0, 2.0), 'yellow', ch=.35)
        a.truss((2, 0, 4.2), (32, -4.0, 4.6), 2.5, 2.5, 9, .3, 'yellow'); a.cx(1.0, 2.4, (32.6, -4.1, 4.4), 'dark', seg=12); a.pipe([(33.2, -4.2, 4), (33.4, -4.2, 1.6)], .18, 'dark', n=6); a.box(1.4, 1.4, 1.6, (33.4, -4.2, .2), 'yellow', ch=.25)
        a.box(3.4, 4.4, 3, (-3.6, 0, 2.0), 'dark', ch=.3)
    a.exhaust(1.3, 7, (17.6, -9.0, 20)); a.exhaust(1.3, 7, (17.6, -6.0, 21))
    a.antenna(13, (-28, -8.6, 24), .16, lean=(-3, -.4), tip='glowR'); a.antenna(10, (-28, 8.6, 24), .15, lean=(-2.4, .4))
    a.box(3.4, 19, 7, (-31.6, 0, 8), 'paint2', ch=.5); a.haz(2.2, 17, (-33.32, 0, 13.0), (0, -90, 0), h=.12)
    with a.hi(): a.door(4.4, 8, (-30.7, 0, 14.6), (0, 0, -90)); [a.lamp(.6, (-33.3, y, 9.6), (0, -90, 0), 'glowR', 'dark', .4, .8) for y in (-8, 8)]
    return a


ALL = [tank_v, htank_v, mlrs_v, buggy_v, arty_v, harv_v, mcv_v]
