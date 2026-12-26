"""Aircraft of all three factions. The model sits on the ground at height 0; the game lifts it to its flying height."""
from cfart import *
from vehicles_v import rocket_box, headlight


def nacelle(a, r, h, x, y, z, mat='paint', rim='team', part=None, blades=9):
    """ducted lift fan: open ring with a turning rotor inside"""
    with a.at(x, y, z):
        a.lathe([(r * .84, 0), (r * .96, -.2), (r * 1.02, h * .3), (r * 1.06, h * .72), (r * .98, h), (r * .88, h * .96), (r * .82, h * .6), (r * .84, 0)], 26, mat=mat)
        a.tube(r * 1.075, r * .95, h * .16, (0, 0, h * .74), rim, seg=26)
        with a.hi():
            for i in range(12): b = R(30 * i); a.box(.7, .5, h * .36, (r * 1.03 * math.cos(b), r * 1.03 * math.sin(b), h * .3), 'paint2', rot=(0, 0, 30 * i + 90))
        for i in range(3):
            b = 120 * i + 30
            with a.at(0, 0, 0, rz=b): a.box(r * .86, .5, .9, (r * .43, 0, h * .14), 'dark')
        a.cyl(r * .2, h * .3, (0, 0, h * .06), 'dark', seg=12)
    with a.part(part, x, y, z + h * .56):
        a.cyl(r * .2, h * .34, (0, 0, -h * .1), 'dark', seg=12, ch=.2)
        with a.polar(blades): a.cbox(r * .66, r * .22, .16, (r * .5, 0, 0), 'steel', rot=(30, 0, 0))


def gunship_v():
    """Kestrel: twin ducted fans on stub wings, glass nose, rocket pods"""
    a = Art('gunship_v', 1024); a.fac = 'v'; a.air = True
    def ring(x, w, z0, z1, c=.55, b=.7):   # one body section
        m = (z0 + z1) / 2; return [(x, -w * c, z1), (x, w * c, z1), (x, w, m + (z1 - m) * .35), (x, w, m - (m - z0) * .35), (x, w * b, z0), (x, -w * b, z0), (x, -w, m - (m - z0) * .35), (x, -w, m + (z1 - m) * .35)]
    a.loft([ring(26.5, 1.2, 4.6, 7.0), ring(23, 3.0, 3.4, 8.8), ring(16.5, 4.8, 2.6, 11.8), ring(8, 6.0, 2.4, 14.0), ring(-3, 6.2, 2.6, 14.4), ring(-12, 5.0, 4.0, 13.4), ring(-18, 3.2, 6.0, 12.2)], 'paint')
    # canopy: two stepped glass panels
    a.loft([ring(23.4, 2.0, 7.4, 9.2), ring(18.6, 3.7, 9.4, 12.6), ring(13.4, 4.2, 11.4, 14.6), ring(8.6, 3.6, 12.6, 15.0)], 'glass')
    with a.hi():
        for x, w, z in ((18.4, 3.9, 12.7), (13.3, 4.3, 14.75)): a.pipe([(x, -w, z - 2.6), (x, -w * .55, z), (x, w * .55, z), (x, w, z - 2.6)], .22, 'paint2', n=6, bend=.4)
        a.pipe([(23.0, 0, 9.4), (18.5, 0, 12.75), (13.3, 0, 14.75), (8.6, 0, 15.1)], .2, 'paint2', n=6)
        a.vent(5.4, 5, 6, (-4, 0, 14.4), 'dark', 'paint2', .5, along='y'); a.panel(5, 5, (3, 0, 14.15), .25, bolt=.18); a.emblem(2.0, (3, 0, 14.42), (0, 0, 90))
    a.box(9, 5.4, 3.0, (-3.6, 0, 13.6), 'paint2', ch=.8, tp=(.7, .7))
    # chin gun
    a.sph(1.9, (21.6, 0, 3.3), 'dark', 14); a.cx(.55, 6, (24.4, 0, 2.6), 'gun', seg=10); a.cx(.8, 1.4, (26.6, 0, 2.6), 'dark', seg=10, ch=.12); a.lamp(.5, (25.8, 0, 5.8), (0, 100, 0), 'glowB', 'dark', .5, .5)
    # tail boom, fins
    a.loft([ring(-17, 3.0, 6.4, 12.2), ring(-24, 1.9, 8.0, 11.8), ring(-31.5, 1.0, 9.2, 11.4)], 'paint2')
    with a.sym():
        a.hull([(-22, 1, 10), (-31, 1, 10.4), (-24.5, 10.5, 12.6), (-30.4, 11.0, 12.8), (-22, 1, 10.7), (-31, 1, 11)], 'paint', ch=.12)
        a.hull([(-23.4, 9.8, 11.4), (-31.2, 10.2, 11.6), (-28, 11.4, 18.6), (-32, 11.6, 18.8), (-23.4, 10.7, 11.4), (-31.2, 11.0, 11.6), (-28, 11.9, 18.6), (-32, 12.0, 18.8)], 'team', ch=.12)
        # stub wing, fan, rocket pods
        a.hull([(6, 5.4, 10.2), (-9, 5.4, 10.2), (4.6, 12, 9.6), (-7.4, 12, 9.6), (6, 5.4, 12.6), (-9, 5.4, 12.6), (4.6, 12, 11.4), (-7.4, 12, 11.4)], 'paint', ch=.3)
        with a.hi(): a.boltline((-6, 8, 12.15), (4, 8, 12.15), 6, .22, .2); a.haz(1.0, 5.4, (5.0, 9, 11.1), (0, 68, -8))
        a.box(7.4, 1.8, 1.8, (3.8, 8.4, 7.4), 'dark', ch=.3); a.box(2, 1.4, 2.6, (2, 8.4, 7.9), 'paint2', ch=.2)
        with a.at(4.0, 8.6, 6.2): rocket_box(a, 2, 2, 1.7, 9.4, 'paint2')
        a.lamp(.4, (-1, 28.2, 13.4), (0, 0, 0), 'glowR', 'dark', .3, .7)
        # skids
        a.pipe([(12, 4.4, 3.4), (12, 6.6, .5), (-10, 6.6, .5), (-10, 4.4, 4.2)], .45, 'dark', n=8, bend=1.2); a.pipe([(15, 6.9, 1.6), (12, 6.6, .5), (-13, 6.6, .5)], .5, 'dark', n=8, bend=1)
        a.exhaust(1.3, 4.6, (-13.4, 3.6, 12.2), (0, -66, 0))
    for sy, nm in ((1, 'rotorR'), (-1, 'rotorL')): nacelle(a, 9.2, 6.0, -1.1, 19.0 * sy, 7.4, part=nm)
    a.antenna(5, (-15, 0, 12.8), .12, lean=(-2, 0)); a.lamp(.45, (-10.5, 0, 14.2), mat='glowR', d=.4, power=.8)
    return a


def bomber_v():
    """Albatross: broad swept wing bomber with four engines buried in the wing roots"""
    a = Art('bomber_v', 1024); a.fac = 'v'; a.air = True
    def sec(y, x0, x1, z, t):   # wing slice: leading edge x0, trailing edge x1
        c = x0 - x1; return [(x0, y, z), (x0 - c * .18, y, z + t * .8), (x0 - c * .5, y, z + t), (x1, y, z + .15), (x1, y, z - .1), (x0 - c * .5, y, z - t * .7), (x0 - c * .18, y, z - t * .6)]
    with a.sym(): a.loft([sec(3.4, 13, -17, 8, 3.0), sec(12, 5, -16.5, 8.2, 2.0), sec(24.6, -8, -18.5, 8.8, .8)], 'paint')
    def ring(x, w, z0, z1): m = (z0 + z1) / 2; return [(x, -w * .5, z1), (x, w * .5, z1), (x, w, m + (z1 - m) * .3), (x, w, m - (m - z0) * .4), (x, w * .6, z0), (x, -w * .6, z0), (x, -w, m - (m - z0) * .4), (x, -w, m + (z1 - m) * .3)]
    a.loft([ring(27.6, .9, 7.2, 8.8), ring(23, 2.6, 5.8, 10.6), ring(15, 4.4, 4.6, 12.6), ring(2, 5.0, 4.0, 13.2), ring(-12, 4.6, 4.4, 12.6), ring(-24, 2.4, 7.0, 11.4)], 'paint')
    a.loft([ring(22.6, 1.8, 9.0, 11.2), ring(18, 2.9, 10.6, 13.4), ring(12.6, 2.8, 12.0, 14.2)], 'glass')
    with a.hi():
        a.pipe([(18, -2.9, 11.6), (18, -1.5, 13.5), (18, 1.5, 13.5), (18, 2.9, 11.6)], .2, 'paint2', n=6); a.pipe([(22.4, 0, 11.3), (18, 0, 13.5), (12.8, 0, 14.3)], .18, 'paint2', n=6)
        for x in (9, 3, -3, -9): a.panel(5.2, 4.4, (x, 0, 13.05 - .05 * abs(x - 2) * .3), .22, bolt=.16)
        a.emblem(2.0, (3, 0, 13.36), (0, 0, 90))
    with a.sym():
        # engines on the wing
        for y in (8.0, 13.2):
            a.cx(2.1, 13, (-8, y, 10.4), 'paint2', seg=16, ch=.5); a.cx(1.6, .4, (-1.4, y, 10.4), 'black', seg=16); a.tube(2.25, 1.6, 1.2, (-2.2, y, 10.4), 'steel', rot=(0, 90, 0), seg=16)
            a.tube(1.8, 1.4, 2.4, (-16.6, y, 10.4), 'dark', rot=(0, 90, 0), seg=16); a.cx(1.35, .3, (-15.0, y, 10.4), 'glowO', seg=14, hi=True); a.light((-16.6, y, 10.4), 'glowO', 1.2, 1.4); a.soot((-15.4, y, 11.6), 4.5, .6)
        # team coloured outer wing bands and roundels
        a.hull([(-3.6, 17.6, 10.25), (-7.0, 21.2, 9.9), (-17.0, 21.2, 9.35), (-16.4, 17.6, 9.4), (-3.6, 17.6, 9.9), (-7.0, 21.2, 9.5), (-17.0, 21.2, 9.0), (-16.4, 17.6, 9.0)], 'team', ch=.1)
        with a.hi(): a.box(9, .3, .12, (-13, 15.4, 10.0), 'black', rot=(0, 2, 90)); a.boltline((-3, 16.6, 10.35), (-15, 16.6, 9.6), 8, .16, .14); a.haz(6.4, .9, (-15.9, 12, 9.15), (0, 0, 90))
        # tail fins
        a.hull([(-16, 3.4, 11.4), (-25.6, 3.0, 10.4), (-23.6, 7.6, 19.4), (-27.2, 7.6, 19.6), (-16, 4.0, 11.4), (-25.6, 3.7, 10.4), (-23.6, 8.0, 19.4), (-27.2, 8.0, 19.6)], 'team', ch=.12)
        a.lamp(.4, (-13, 24.8, 9.2), (0, 0, 0), 'glowR', 'dark', .3, .7)
    a.box(16, 6.4, .6, (-5, 0, 3.7), 'dark'); a.lamp(.7, (26.6, 0, 6.8), (0, 120, 0), 'glowW', 'dark', .5, .9)
    with a.part('bombs', -6, 0, 3.6):
        for x in (-4, 3.6):
            for y in (-1.6, 1.6): a.cx(1.15, 5.4, (x, y, -.4), 'gun', seg=12, ch=.5); a.box(1.4, 2.4, .2, (x - 2.8, y, -.5), 'yellow'); a.cx(1.18, .5, (x + 1.6, y, -.4), 'yellow', seg=12, hi=True)
    with a.part('gear', 0, 0, 0):
        for x, y in ((17, 0), (-9, 8), (-9, -8)):
            a.pipe([(x, y, 6), (x, y, 1.6)], .45, 'steel', n=8)
            for q in (-.9, .9): a.wheel(1.5, 1.0, (x, y + q, 1.5), hub='steel', seg=12, side=1 if q > 0 else -1, lug=False)
    return a


ALL = [gunship_v, bomber_v]
