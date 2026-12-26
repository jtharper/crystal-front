"""Iron Syndicate buildings: black leaning walls, claws and blades, slits glowing in the team colour, furnace light."""
from cfart import *
from bkit import *
from vehicles_s import slit, spike


def fin(a, at, h, w, t=1.6, rz=0, tip=(.3, 1.), mat='gun', knee=.45, z0=DEEP, bulge=1.12):
    """standing blade: foot w deep pointing outward (local +x), narrowing to a point"""
    with a.at(*at, rz=rz):
        a.hull([(-w * .1, s * t / 2, z0) for s in (-1, 1)] + [(w, s * t / 2, z0) for s in (-1, 1)] + [(w * bulge, s * t * .42, h * knee) for s in (-1, 1)] + [(-w * .1, s * t * .42, h * knee * 1.3) for s in (-1, 1)] + [(w * tip[0], 0, h * tip[1]), (w * tip[0] + .5, 0, h * tip[1] - .6)], mat, ch=min(.2, t * .15))


def claw(a, at, h, r=0, w=5., t=4., rz=0, bend=.75, mat='paint', tipm='gun', glow=True, z0=DEEP, out=1.0):
    """curved arm: rises outward from the foot, then hooks inward over the centre (local -x is inward)"""
    with a.at(*at, rz=rz):
        q = [(0, z0, w, t), (out * h * .06, h * .30, w * .92, t * .92), (out * h * .04, h * .58, w * .74, t * .76), (-bend * h * .16, h * .82, w * .5, t * .55), (-bend * h * .42, h * .97, w * .16, t * .2)]
        ring = lambda x, z, ww, tt: [(x - ww / 2, -tt / 2 * .7, z), (x - ww / 2, tt / 2 * .7, z), (x, tt / 2, z), (x + ww / 2, tt / 2 * .55, z), (x + ww / 2, -tt / 2 * .55, z), (x, -tt / 2, z)]
        a.loft([ring(*p) for p in q[:4]], mat, smooth=20); a.loft([ring(*p) for p in q[3:]], tipm, smooth=20)
        with a.hi():
            for i in range(3): x, z, ww, tt = [lerp(q[i + 0][k], q[i + 1][k], .6) for k in range(4)]; a.box(ww * 1.06, tt * 1.02, .5, (x, 0, max(z, 1)), 'paint2', ch=.1)
        if glow:
            p0, p1 = (q[1][0] - q[1][2] / 2 - .02, 0, q[1][1] + 1), (q[2][0] - q[2][2] / 2 - .02, 0, q[2][1])
            with a.frame(a.on(p0, p1, (p0[0], 1, p0[2]))): L = math.dist(p0, p1); slit(a, L * .8, t * .16, (L / 2, 0, 0), (180, 0, 0), .9)


def darkwall(a, F, w, h, n, team=(), glow=True, y0=.14, y1=.86, lean=.18):
    """row of slanted armour plates with slits between them, in a wall frame"""
    with a.frame(F):
        p = w / n
        for i in range(n):
            x = i * p; k = lean * p; b = h * (y1 - y0)
            a.prism([(x + .4 + k, h * y0), (x + p - .4 + k * .0, h * y0), (x + p - .4 - k * .0, h * y1), (x + .4, h * y1)], .55, ax='z', mat='team' if i in team else 'paint2' if i % 2 else 'paint', ch=.12)
            with a.hi(): a.boltline((x + 1.2 + k, h * y0 + .8, .55), (x + p - 1.2, h * y0 + .8, .55), 3, .2, .12)
        if glow:
            for i in range(1, n): slit(a, .45, h * .5, (i * p, h * .5, .2), power=.7)


def furnace(a, x, y, w, h, z=0, rz=0, power=1.4):
    """glowing furnace mouth in a front wall"""
    with a.at(x, y, z, rz=rz):
        a.box(w + 1.6, .8, h + 1.4, (0, 0, -.4), 'gun', ch=.2); a.box(w, .3, h, (0, -.42, .2), 'glowO', hi=True)
        with a.hi(): [a.box(.5, .5, h, ((i + .5) * w / 4 - w / 2, -.5, .2), 'black') for i in range(4)]
        for i in (-1, 1): a.light((i * w * .25, -2.0, h * .5), 'glowO', power, w * .3)


def smokestack(a, x, y, z, r, h, glow='glowO'):
    """riveted black stack with a crown of spikes"""
    a.lathe([(r * 1.6, z), (r * 1.35, z + h * .12), (r, z + h * .2), (r * .92, z + h * .86), (r * 1.3, z + h * .9), (r * 1.3, z + h * .97), (r * .9, z + h * .97), (r * .8, z + h * .85), (0, z + h * .85)], 10, (x, y, 0), mat='gun', smooth=20); a.tube(r * 1.06, r * .8, h * .06, (x, y, z + h * .5), 'team', seg=10)
    a.cyl(r * .8, .12, (x, y, z + h * .86), glow, seg=10, hi=True); a.light((x, y, z + h * .95), glow, 1.2, r * .8)
    for i in range(5): b = R(72 * i + 18); a.cyl(r * .2, h * .09, (x + r * 1.15 * math.cos(b), y + r * 1.15 * math.sin(b), z + h * .95), 'gun', seg=5, r2=.05)
    with a.hi():
        for k in (.3, .4, .62, .74): a.tube(r * 1.05, r * .9, .4, (x, y, z + h * k), 'rust', seg=18)
    a.soot((x, y, z + h), r * 3.6, .8)


def power_s():
    """twin reactors: glowing cores gripped by four claws each"""
    a = Art('power_s', 1024, ex=.8, zdust=10); a.fac = 's'
    P = rect(-30, 30, -18, 27, 8); Q = block(a, P, 0, 9, 2.2, 'paint', rim=1.4); F, w = side(P, Q, 0, 9, 1); darkwall(a, F, w, 9, 6, team=(0, 5))
    for i in (0, 2):
        F, w = side(P, Q, 0, 9, i); darkwall(a, F, w, 9, 1, glow=False)
    for sx, nm in ((-1, 'spin'), (1, None)):
        x, y = 14.6 * sx, 6
        a.lathe([(12.8, 9), (11.6, 12), (8.6, 14.2), (6.6, 15.4), (5.6, 19), (6.6, 27), (8.4, 29.4), (8.4, 31), (5.0, 32.4), (0, 32.4)], 16, (x, y, 0), mat='paint', smooth=25); a.lathe([(6.3, 16.6), (7.2, 21), (7.4, 25.6), (6.6, 27.2)], 16, (x, y, 0), mat='glowT', smooth=30)
        with a.hi(): [a.box(.7, 1.0, 11.6, (x + 7.1 * math.cos(R(30 * k)), y + 7.1 * math.sin(R(30 * k)), 16), 'black', rot=(0, 0, 30 * k)) for k in range(12)]
        for k in range(8): b = R(45 * k + 22); a.light((x + 9.4 * math.cos(b), y + 9.4 * math.sin(b), 21), 'glowT', 1.7, 2.2); a.light((x + 8 * math.cos(b), y + 8 * math.sin(b), 15.4), 'glowT', .9, 1.4)
        for k in range(4): claw(a, (x + 12.2 * math.cos(R(90 * k + 45)), y + 12.2 * math.sin(R(90 * k + 45)), 0), 38, w=5.4, t=4.6, rz=90 * k + 45, bend=.62, z0=8.6, glow=False, mat='paint2' if k in (1, 2) else 'paint')
        a.tube(8.7, 6, 1.3, (x, y, 29.6), 'team', seg=16)
    with a.part('fan', 0, 18.6, 18.4): a.fan(5.4, blades=8, h=1.4, mat='steel', tw=34)
    a.lathe([(8.4, 9), (7.4, 11), (6.6, 12), (6.6, 18.6), (7.4, 19.6), (7.4, 20.6), (5.8, 20.6), (5.6, 16), (0, 16)], 14, (0, 18.6, 0), mat='gun', smooth=25); a.point('steam1', (0, 18.6, 22))
    # wedge control house, emblem on its slanted roof
    a.hull([(-9, -27.6, DEEP), (9, -27.6, DEEP), (-10, -10, DEEP), (10, -10, DEEP), (-7.6, -26, 7), (7.6, -26, 7), (-8.6, -10, 15), (8.6, -10, 15)], 'paint', ch=.4)
    with a.frame(a.on((-7.6, -26, 7), (7.6, -26, 7), (-8.6, -10, 15))): a.emblem(4.4, (7.6, 9.6, .02)); slit(a, 11, 1.0, (7.6, 2.6, 0), power=1.3)
    a.door(3.6, 5.4, (0, -27.4, 0), (-13, 0, 0)); fin(a, (-9.4, -20, 0), 19, 5, 1.6, 195); fin(a, (9.4, -20, 0), 19, 5, 1.6, -15)
    for sx in (-1, 1):
        for i in range(2):
            x = (17.4 + 7 * i) * sx; a.box(5.4, 6.4, 6 - DEEP, (x, -23, DEEP), 'gun', ch=.5, tp=(.8, .8)); a.cyl(1.0, 5, (x, -23, 5.8), 'rust', seg=6, r2=.3); a.torus(1.2, .35, (x, -23, 7.4), 'glowT', 12, 5); a.light((x, -25, 7.6), 'glowT', .8, .8); a.pipe([(x, -23, 10.4), (x * .96, -17, 12.6), (x * .9, -8, 12.4)], .28, 'rubber', n=5, bend=2)
        fin(a, (29 * sx, 14, 0), 22, 5.4, 1.8, 0 if sx > 0 else 180); fin(a, (29 * sx, -4, 0), 17, 4.6, 1.8, 0 if sx > 0 else 180)
    return a


def refinery_s():
    """blade-walled unloading bay, furnace hall and a clawed crystal vat"""
    a = Art('refinery_s', 1536, ex=.8, zdust=10); a.fac = 's'
    a.box(36, 47, .9, (-28, -8.6, -.6), 'conc2'); a.box(24, 40, .2, (-28, -9, .3), 'gun')
    with a.hi():
        for x in (-41.2, -14.8): a.box(.7, 42, .16, (x, -9.2, .3), 'glowT')
        for y in (-26, -18, -10): a.chevron(8, 5, (-28, y, .5), (0, 0, 90), 'team')
        a.grate(20, 12, (-28, 4, .5), 10, 6)
    for x in (-41.2, -14.8): [a.light((x, y, 1.6), 'glowT', .7, 1) for y in (-28, -20, -12, -4, 4)]
    for x, s in ((-46.2, -1), (-9.8, 1)):
        a.hull([(x - 2.4, -28, DEEP), (x + 2.4, -28, DEEP), (x - 2.4, 14, DEEP), (x + 2.4, 14, DEEP), (x - 1.2, -20, 13), (x + 1.2, -20, 13), (x - 1.4, 14, 17), (x + 1.4, 14, 17)], 'paint', ch=.35)
        a.hull([(x - 2.9, -31.6, DEEP), (x + 2.9, -31.6, DEEP), (x - 2.9, -24, DEEP), (x + 2.9, -24, DEEP), (x - 1.6, -27, 10), (x + 1.6, -27, 10), (x, -25.4, 21)], 'team', ch=.25)
        for y in (-16, -7, 2): fin(a, (x, y, 0), 21, 3.4, 1.6, 0 if s > 0 else 180, tip=(.1, 1.))
        a.lamp(.8, (x, -31.0, 6.4), (74, 0, 0), 'glowO', power=1.0)
    # overhead claws that empty the harvester
    for y in (-13, 4):
        for s in (-1, 1): claw(a, (-28 + 18.6 * s, y, 0), 37, w=5, t=3.6, rz=0 if s > 0 else 180, bend=.95, z0=8, out=.5)
    a.box(18, 21, 4, (-28, -4.6, 31.4), 'paint', ch=.9, tp=(.7, .84)); a.box(8, 13, .5, (-28, -4.6, 35.4), 'team', ch=.1); a.emblem(2.9, (-28, -4.6, 35.92), mat='black', bg='team'); a.cyl(2.2, 6, (-28, -4.6, 25.6), 'gun', seg=8); spike(a, (-28, -4.6, 25.8), 5.4, 1.8, (180, 0, 0))
    for x in (-33, -23): slit(a, 1.0, 14, (x, -4.6, 34.9), (0, 24 if x > -28 else -24, 0), 1.0)
    # furnace hall
    P = rect(-48, 4, 13, 32, 4); Q = block(a, P, 0, 28, 3.0, 'paint', rim=1.4); F, w = side(P, Q, 0, 28, 1)
    with a.frame(F):
        a.box(28, 15, .3, (17, 7.6, 0), 'black'); a.box(22, .6, .3, (17, 14.4, .2), 'glowO', hi=True); [a.light((x, 12.6, 2), 'glowO', 1.8, 2.4) for x in (9, 17, 25)]
        for i in range(4): a.prism([(4 + 10 * i, 17.4), (12.6 + 10 * i, 17.4), (11.4 + 10 * i, 25), (5.2 + 10 * i, 25)], .5, ax='z', mat='paint2', ch=.12); slit(a, 5, .8, (8.3 + 10 * i, 21.4, .5), power=.9)
    for x in (-44, -32, -20, -8): a.hull([(x - 1.4, 12.6, 24), (x + 1.4, 12.6, 24), (x - 1.4, 31, 24), (x + 1.4, 31, 24), (x - .5, 17, 34), (x + .5, 17, 34), (x, 29, 39), (x, 30.4, 34)], 'gun', ch=.2)
    acunit(a, 9, 8, 3, (-26, 23.6, 28.1), name='fan', mat='gun'); acunit(a, 9, 8, 3, (-14, 23.6, 28.1), mat='gun')
    # vat gripped by claws
    vx, vy, vr = 13.5, -9.5, 14.0
    a.lathe([(vr + 2.6, DEEP), (vr + 1.6, 3), (vr - 1.2, 6), (vr - .6, 14), (vr + .9, 17.4), (vr + .9, 19.4), (vr - 1.4, 19.4), (vr - 1.8, 15.8)], 18, (vx, vy, 0), mat='paint', smooth=25); a.cyl(vr - 1.7, .3, (vx, vy, 15.6), 'crystal', seg=18, cap=(0, 1)); a.tube(vr + 1.1, vr - 1, 1.2, (vx, vy, 17.0), 'team', seg=18)
    for i in range(7): b = R(51 * i + 8); q = vr * (.3 if i % 2 else .6); a.cyl(1.6, 4.6, (vx + q * math.cos(b), vy + q * math.sin(b), 15.4), 'crystal', seg=6, r2=.3, rot=(12 * math.sin(b), -12 * math.cos(b), 30 * i), smooth=5)
    for i in range(10): b = R(36 * i); a.light((vx + (vr - 4) * math.cos(b), vy + (vr - 4) * math.sin(b), 17.8), 'glowG', 1.4, 2)
    for i in range(6): claw(a, (vx + (vr + 1.6) * math.cos(R(60 * i + 30)), vy + (vr + 1.6) * math.sin(R(60 * i + 30)), 0), 29, w=4.4, t=3.4, rz=60 * i + 30, bend=.7, out=.7, glow=False)
    a.point('vat', (vx, vy, 16)); a.duct([(13.5, 4.6, 9), (13.5, 13.6, 9), (3, 21, 12)], 2.0, 'rust')
    # stacks, spiked silo and pump house
    smokestack(a, 14, 24.4, 0, 3.6, 47); smokestack(a, 24.6, 25.4, 0, 3.0, 39); a.point('steam1', (14, 24.4, 47)); a.point('steam2', (24.6, 25.4, 39)); a.box(24, 12, 8 - DEEP, (19, 25, DEEP), 'gun', ch=.6, tp=(.9, .84))
    a.lathe([(11, DEEP), (10.4, 3), (8.6, 5), (9.4, 14), (9.0, 24), (5.6, 30), (1.0, 34.6), (0, 38)], 14, (37.4, 11, 0), mat='paint', smooth=25); a.tube(9.7, 7, 3.2, (37.4, 11, 14.6), 'team', seg=14); a.point('silo', (37.4, 11, 35))
    for i in range(4): fin(a, (37.4 + 9 * math.cos(R(90 * i + 45)), 11 + 9 * math.sin(R(90 * i + 45)), 0), 27, 3.6, 1.4, 90 * i + 45, tip=(-.5, 1.), knee=.5)
    for b in (215, 270, 325): slit(a, .6, 6, (37.4 + 9.3 * math.cos(R(b)), 11 + 9.3 * math.sin(R(b)), 21), (90, 0, b + 90), .8)
    a.hull([(30.4, -28.4, DEEP), (47.4, -28.4, DEEP), (30.4, -8.6, DEEP), (47.4, -8.6, DEEP), (32, -26, 9), (45.8, -26, 9), (32, -10, 15), (45.8, -10, 15)], 'paint', ch=.4)
    with a.frame(a.on((32, -26, 9), (45.8, -26, 9), (32, -10, 15))): slit(a, 10, 1, (6.9, 2.6, 0), power=1.2); a.emblem(3.4, (6.9, 9.4, .02))
    a.door(3.6, 5.6, (36, -28.2, 0), (-10, 0, 0)); furnace(a, 42.4, -28.2, 4.6, 4.2); fin(a, (47, -18, 0), 21, 4.6, 1.6, 0)
    return a


def barracks_s():
    """leaning fortress wall with two gated tunnels under horned lintels"""
    a = Art('barracks_s', 1024, ex=.8, zdust=10); a.fac = 's'
    P = rect(-30, 30, -17, 27, cs=(6, 6, 9, 9)); Q = block(a, P, 0, 19, 4.4, 'paint', rim=1.4)
    for i in (0, 2, 3, 7):
        F, w = side(P, Q, 0, 19, i)
        if w > 14: darkwall(a, F, w, 19, 4, team=(1,), y1=.8)
    for i, x in enumerate((-12, 12)):
        a.hull([(x - 8.6, -23.6, DEEP), (x + 8.6, -23.6, DEEP), (x - 8.6, -10, DEEP), (x + 8.6, -10, DEEP), (x - 7.4, -22.4, 17.6), (x + 7.4, -22.4, 17.6), (x - 6.0, -16, 25.4), (x + 6.0, -16, 25.4), (x - 6.4, -8, 25.4), (x + 6.4, -8, 25.4)], 'paint2', ch=.35)
        with a.frame(a.on((x - 7.4, -22.4, 17.6), (x + 7.4, -22.4, 17.6), (x - 6.0, -16, 25.4))): a.prism([(1, .8), (13.8, .8), (12.6, 9), (2.2, 9)], .5, ax='z', mat='team', ch=.12); slit(a, 9.6, 1.0, (7.4, 3.2, .5), power=1.3); a.emblem(2.2, (7.4, 6.6, .52), mat='black', bg='team')
        a.box(11.4, .8, 17.6 - DEEP, (x, -23.3, DEEP), 'black', rot=(-2.5, 0, 0)); roller(a, 'door' + (str(i) if i else ''), x, -24.0, 16.6, 10.4, 16.5, 'gun', 'red', 6)
        for s in (-1, 1): fin(a, (x + 7.6 * s, -21.4, 0), 27, 4.4, 1.5, -90, tip=(-.35, 1.)); slit(a, .6, 9, (x + 6.0 * s, -24.0, 9), (87.5, 0, 0), .9)
        a.box(13, 7, .5, (x, -27.4, -.2), 'conc2', ch=.1); a.box(11.6, .6, .1, (x, -30.2, .3), 'glowT', hi=True); a.light((x, -31, 1), 'glowT', .7, 1)
    a.hull([(-3.4, -20, DEEP), (3.4, -20, DEEP), (-3.4, -10, DEEP), (3.4, -10, DEEP), (-2.4, -17, 20), (2.4, -17, 20), (0, -12, 31), (-2.4, -8, 22), (2.4, -8, 22)], 'gun', ch=.3); slit(a, .9, 10, (0, -19.0, 11), (81.5, 0, 0), 1.2)
    # keep on top with a skull-like slit and horns
    U = rect(-14, 14, -3, 20, 5); V = block(a, U, 19, 30, 3.0, 'paint', plinth=0, rim=1.2); F, w = side(U, V, 19, 30, 1)
    with a.frame(F): slit(a, w - 5, 1.3, (w / 2, 6.8, 0), power=1.5); a.prism([(2, 1), (w - 2, 1), (w - 3, 4), (3, 4)], .5, ax='z', mat='paint2', ch=.12)
    a.emblem(4.4, (0, 8.6, 30.14))
    for sx in (-1, 1):
        claw(a, (13.4 * sx, 16, 0), 39, w=5, t=4, rz=0 if sx > 0 else 180, bend=.5, z0=18, glow=False); fin(a, (28.6 * sx, 6, 0), 29, 5.6, 1.8, 0 if sx > 0 else 180, tip=(-.2, 1.)); fin(a, (28.6 * sx, 17, 0), 25, 5.4, 1.8, 0 if sx > 0 else 180, tip=(-.2, 1.))
        a.vent(6, 10, 6, (20 * sx, 4, 19.16), along='y'); a.stripe(1.6, 13, (16.4 * sx, 4, 19.14)); smokestack(a, 21 * sx, 17.6, 19, 1.7, 13)
        a.hull([(20 * sx, -29.6, DEEP), (30.6 * sx, -26, DEEP), (21 * sx, -27, DEEP), (30 * sx, -23.4, DEEP), (20.4 * sx, -29.2, 6), (30.4 * sx, -25.6, 6), (21 * sx, -27.4, 6.4), (30 * sx, -24, 6.4)], 'paint2', ch=.25); [spike(a, ((22 + 3.6 * k) * sx, -28.4 + 1.25 * k, 5.8), 3.4, .7, (22, 0, 0)) for k in range(3)]
    a.point('steam1', (21, 17.6, 33)); a.point('steam2', (-21, 17.6, 33))
    return a


def factory_s():
    """wedge-roofed foundry with a blade spine, furnace mouths and a toothed gate"""
    a = Art('factory_s', 1536, ex=.8, zdust=10); a.fac = 's'
    prof = [(-34, DEEP), (34, DEEP), (30, 18), (11, 34), (-11, 34), (-30, 18)]
    a.loft([[(x, y, z) for x, z in prof] for y in (-23, 41)], 'paint'); fr = [((-30, 18), (-11, 34)), ((-11, 34), (11, 34)), ((11, 34), (30, 18))]
    for y in (-23.2, -7.4, 8.6, 24.6, 40.6): a.loft([[(x * k, yy, z * k if z > 0 else z) for x, z in prof] for yy, k in ((y - 1.3, 1.045), (y + 1.3, 1.045))], 'gun')
    for i, y in enumerate((-15.3, .6, 16.6, 32.6)):
        for j, ((x0, z0), (x1, z1)) in enumerate(fr):
            L = math.dist((x0, z0), (x1, z1))
            with a.frame(a.on((x0, y - 6.4, z0), (x1, y - 6.4, z1), (x0, y + 6.4, z0))):
                if j == 1: a.prism([(1, .6), (L - 1, .6), (L - 1, 12.2), (1, 12.2)], .5, ax='z', mat='team' if i == 0 else 'paint2', ch=.12)
                else:
                    a.prism([(1.4, .6), (L - 1.4, 2.2), (L - 1.4, 10.6), (1.4, 12.2)], .6, ax='z', mat='paint2', ch=.15); slit(a, L - 8, .9, (L / 2, 6.4, .6), power=1.2)
                    if i in (1, 2): a.vent(7, 3, 4, (7, 3.0, .6)); a.vent(7, 3, 4, (7, 9.8, .6))
    a.emblem(4.8, (0, -15.3, 34.56), mat='black', bg='team')
    for i, y in enumerate((-7.4, 8.6, 24.6, 40.6)): a.hull([(-1.2, y - 6, 34), (1.2, y - 6, 34), (-1.2, y + 3, 34), (1.2, y + 3, 34), (0, y + 3.6, 45 - i * .6), (0, y - 1, 38)], 'gun', ch=.15)
    acunit(a, 10, 8, 4, (0, 16.6, 34.4), name='fan', mat='gun'); acunit(a, 10, 8, 4, (0, .6, 34.4), name='fan3', mat='gun')
    # gate
    a.box(36, .8, 26 - DEEP, (0, -23.9, DEEP), 'black'); a.box(30, .3, 1.0, (0, -24.4, 21.8), 'glowO', hi=True); [a.light((x, -26, 20.6), 'glowO', 1.6, 2.4) for x in (-10, 0, 10)]
    for s in (-1, 1):
        a.hull([(17 * s, -31.4, DEEP), (27 * s, -30, DEEP), (17 * s, -22, DEEP), (27 * s, -22, DEEP), (17 * s, -27.6, 25), (24.6 * s, -26.6, 25), (17 * s, -22, 28), (24.6 * s, -22, 28)], 'paint', ch=.45); a.hull([(17.4 * s, -27.8, 23), (24.8 * s, -27, 23), (17.4 * s, -22.4, 26), (24.8 * s, -22.4, 26), (26.4 * s, -25, 43), (22.4 * s, -24, 33)], 'gun', ch=.2); slit(a, 1.0, 14, (19.6 * s, -29.7, 12.4), (82.4, 0, 0), 1.2)
        fin(a, (25.4 * s, -27.6, 0), 20, 5, 1.6, -60 if s > 0 else -120)
    a.hull([(-19, -29.6, 25.6), (19, -29.6, 25.6), (-17, -22, 25.6), (17, -22, 25.6), (-15, -27.4, 33.4), (15, -27.4, 33.4), (-15, -22, 34.4), (15, -22, 34.4)], 'paint2', ch=.4)
    with a.frame(a.on((-19, -29.6, 25.6), (19, -29.6, 25.6), (-15, -27.4, 33.4))): a.prism([(5, 1.2), (33, 1.2), (30.4, 7), (7.6, 7)], .5, ax='z', mat='team', ch=.15); slit(a, 18, 1.2, (19, 4, .5), power=1.5)
    for k in range(9): a.hull([(-17 + 3.8 * k, -29.4, 26.4), (-13.4 + 3.8 * k, -29.4, 26.4), (-17 + 3.8 * k, -27.4, 26.4), (-13.4 + 3.8 * k, -27.4, 26.4), (-15.2 + 3.8 * k, -28.4, 22.6)], 'steel', ch=.08)
    roller(a, 'door', 0, -25.6, 25.8, 33.6, 25.6, 'gun', 'red', 9, glow='glowT')
    a.prism([(-26, 1.0), (-43, 0), (-45, DEEP), (-24, DEEP), (-24, 1.0)], 37, ax='x', mat='conc2')
    for x in (-17.4, 17.4): a.box(.8, 16, .1, (x, -34.6, .62), 'glowT', rot=(3.4, 0, 0), hi=True); [a.light((x, y, 1.6), 'glowT', .7, 1) for y in (-29, -35, -41)]
    for y in (-31, -36.5): a.chevron(10, 4.4, (0, y, 1.06 + (y + 26) / 17), (3.4, 0, -90), 'team')
    # foundry wings
    for sx in (-1, 1):
        P = rect(39.6 * sx - 8, 39.6 * sx + 8, -14, 38, 3); Q = block(a, P, 0, 16, 2.4, 'paint', rim=1.3); F, w = side(P, Q, 0, 16, 1)
        with a.frame(F): a.prism([(3, 1.6), (w - 3, 1.6), (w - 4, 13), (4, 13)], .5, ax='z', mat='paint2', ch=.12)
        furnace(a, 39.6 * sx, -14.0, 6.4, 6.0, 1.2); fin(a, (46 * sx, 4, 0), 27, 5, 1.8, 0 if sx > 0 else 180, tip=(-.3, 1.)); fin(a, (46 * sx, 22, 0), 27, 5, 1.8, 0 if sx > 0 else 180, tip=(-.3, 1.))
        smokestack(a, 40 * sx, 30, 16, 2.8, 30 if sx < 0 else 26); smokestack(a, 40 * sx, 20.6, 16, 2.4, 24 if sx < 0 else 20)
        a.vent(8, 12, 7, (39.6 * sx, 2, 16.16), along='y'); a.box(7, 5, 2.6, (39.6 * sx, -7.6, 16.1), 'team', ch=.4); a.pipe([(36, 12, 17.6) if sx > 0 else (-36, 12, 17.6), (33 * sx, 12, 22), (27 * sx, 12, 24)], 1.3, 'rust', n=8, bend=2)
    a.point('steam1', (-40, 30, 46)); a.point('steam2', (40, 30, 42)); a.point('steam3', (-40, 20.6, 40))
    for i, (x, y) in enumerate(((31, -38), (34, -37.4), (32.6, -35)) ): a.drum(1.5, 3.8, (x, y, 0), ('red', 'gun', 'rust')[i])
    a.crate(6, 5, 4.4, (-33, -36, 0), 'gun', rot=(0, 0, 18)); a.crate(4.6, 4.2, 3.4, (-38, -31.4, 0), 'gun', rot=(0, 0, -12))
    return a


def spike_base(a, r=13.4, h=7, seg=6, a0=0):
    """six-sided gun base with blades on its corners"""
    P = poly(seg, r, a0); Q = inset(P, 3.0); a.frus(P, Q, DEEP, h, 'paint', ch=.3); parapet(a, Q, h, 1.2, .9, 'gun'); a.prism(inset(Q, 1.1), .1, (0, 0, h), ax='z', mat='roof')
    for i in range(seg):
        F, w = side(P, Q, 0, h, i)
        with a.frame(F): a.prism([(2, 1), (w - 2, 1), (w - 3, h * .84), (3, h * .84)], .6, ax='z', mat='paint2' if i % 2 else 'team', ch=.15); slit(a, w * .3, .6, (w / 2, h * .56, .6), power=.8)
        fin(a, (*[c * .84 for c in P[i]], 0), 13, 4.6, 1.5, a0 + 360 / seg * i, tip=(.9, 1.), knee=.4)
    return Q


def turret_s():
    """heavy twin cannon under a horned hood"""
    a = Art('turret_s', 768, ex=.6, zdust=8); a.fac = 's'; spike_base(a, a0=30); a.cyl(7.6, 2.0, (0, 0, 7), 'gun', seg=20, ch=.3); a.shade(8.6, 8, (-1, 0, 10))
    with a.part('turret', 0, 0, 9.6):
        f = lambda p: p + [(x, -y) for x, y in p[::-1]]
        a.frus(f([(6.4, 4.8), (-4.0, 7.4), (-9.6, 3.6)]), f([(8.6, 5.4), (-4.6, 8.8), (-12, 4.0)]), 0, 4.4, 'paint2', ch=.2); a.frus(f([(8.6, 5.4), (-4.6, 8.8), (-12, 4.0)]), f([(2.4, 2.8), (-4.4, 4.4), (-9.0, 2.4)]), 4.4, 15.4, 'paint', ch=.35)
        a.box(5, 8.6, 8, (5.4, 0, 7.0), 'gun', ch=1.0, tp=(.7, .8))
        with a.sym():
            a.barrel(13.6, 1.3, 5.6, 12.4, 2.2, brake='ring'); a.cx(2.0, 5, (6.6, 2.2, 12.4), 'dark', seg=8, ch=.3)
            with a.frame(a.on((8.2, 5.5, 4.6), (-4.4, 8.8, 4.6), (-4.4, 4.4, 15.4))): a.prism([(1.4, .8), (12.4, .8), (10.6, 8.4), (4.4, 8.4)], .6, ax='z', mat='team', ch=.15); slit(a, 6.4, .8, (6.8, 4.4, .6), power=1.2)
            a.hull([(-4, 7.6, 4.6), (-10.6, 4.6, 4.6), (-4.4, 6.0, 9.6), (-9.6, 3.8, 9.8), (-13.0, 9.6, 20.4)], 'gun', ch=.15)
        slit(a, .8, 4.0, (3.9, 0, 15.0), (0, 40, 0), 1.2); spike(a, (-7.2, 0, 14.8), 6, 1.0, (0, -24, 0)); a.box(3, 5, 5, (-11, 0, 4), 'gun', ch=.4)
    return a


def guard_s():
    """tall thorn tower with a rotary gun"""
    a = Art('guard_s', 768, ex=.6, zdust=8); a.fac = 's'
    P = poly(6, 13, 30); Q = inset(P, 2.6); a.frus(P, Q, DEEP, 3.4, 'paint', ch=.3); a.prism(inset(Q, .3), .1, (0, 0, 3.4), ax='z', mat='roof')
    a.frus(poly(6, 7.6, 30), poly(6, 4.6, 30), 3.4, 15.4, 'paint2', ch=.25)
    for i in range(3): claw(a, (7.8 * math.cos(R(120 * i + 90)), 7.8 * math.sin(R(120 * i + 90)), 0), 25, w=5, t=4, rz=120 * i + 90, bend=-.1, z0=3, out=.8, glow=False)
    for b in (270, 30, 150): slit(a, .8, 7, (6.0 * math.cos(R(b)), 6.0 * math.sin(R(b)), 8.6), (76, 0, b + 90), 1.1)
    D = poly(6, 10.8, 30); a.frus(poly(6, 6, 30), D, 14.6, 17.0, 'gun', ch=.2); parapet(a, D, 17.0, .9, 1.4, 'paint', drop=.2); a.prism(inset(D, .8), .1, (0, 0, 17.02), ax='z', mat='roof'); a.cyl(4.8, 1.2, (0, 0, 17.1), 'gun', seg=16)
    for i in range(6): a.box(5.6, .6, 1.6, (9.5 * math.cos(R(60 * i + 60)), 9.5 * math.sin(R(60 * i + 60)), 15.4), 'team', rot=(18, 0, 60 * i + 150), ch=.12)
    with a.part('turret', 0, 0, 19.6):
        f = lambda p: p + [(x, -y) for x, y in p[::-1]]; a.cyl(4.0, 1.4, (0, 0, -1.4), 'gun', seg=16)
        a.frus(f([(3.6, 3.0), (-2.4, 4.2), (-5.4, 2.0)]), f([(4.6, 3.2), (-2.8, 5.0), (-7.0, 2.4)]), 0, 1.8, 'paint2'); a.frus(f([(4.6, 3.2), (-2.8, 5.0), (-7.0, 2.4)]), f([(1.0, 1.6), (-2.8, 2.6), (-5.0, 1.4)]), 1.8, 7.8, 'paint', ch=.25)
        for y, z in poly(6, 1.0): a.cx(.34, 8.4, (8.6, y, 4.4 + z), 'gun', seg=6)
        a.cx(1.6, .7, (12.4, 0, 4.4), 'dark', seg=12); a.cx(1.6, .7, (8.6, 0, 4.4), 'dark', seg=12); a.cx(2.0, 3.0, (4.4, 0, 4.4), 'gun', seg=8, ch=.3)
        with a.sym():
            a.hull([(5.6, 2.4, .6), (5.6, 5.2, 1.4), (4.0, 2.2, 7.4), (3.6, 3.8, 6.4), (6.2, 2.4, 1.0), (6.0, 5.2, 1.8)], 'team', ch=.1); a.hull([(-2, 4.6, 2.2), (-6, 2.6, 2.2), (-2.8, 3.4, 5.4), (-5.4, 2.0, 5.6), (-8.4, 6.0, 12.4)], 'gun', ch=.1); a.cx(1.1, 3.4, (-.4, 4.6, 2.4), 'rust', seg=10)
        slit(a, .6, 2.8, (1.9, 0, 7.4), (0, 52, 0), 1.1)
    return a


def missile_s():
    """fanged rocket rack"""
    a = Art('missile_s', 768, ex=.6, zdust=8); a.fac = 's'; spike_base(a, a0=0); a.cyl(6.6, 2.4, (0, 0, 7), 'gun', seg=18, ch=.3); a.shade(8, 8, (0, 0, 11))
    with a.part('turret', 0, 0, 9.6):
        a.cyl(5.2, 1.6, mat='dark', seg=18); a.box(7.6, 7, 9, (-1, 0, 1.2), 'gun', ch=.8, tp=(.7, .8))
        with a.at(-.2, 0, 11.6, ry=-30):
            a.hull([(8, -8.6, -2.6), (8, 8.6, -2.6), (8, -9.4, 0), (8, 9.4, 0), (8, -7.4, 3.6), (8, 7.4, 3.6), (-8, -6.6, -2.6), (-8, 6.6, -2.6), (-8, -7.2, 0), (-8, 7.2, 0), (-8, -5.4, 3.2), (-8, 5.4, 3.2)], 'paint', ch=.35)
            a.box(8, 9.6, .5, (0, 0, 3.4), 'team', ch=.12, rot=(0, -1.5, 0)); a.emblem(2.6, (0, 0, 3.96), (0, -1.5, 90), mat='black', bg='team')
            for y in (-6.4, -3.2, 0, 3.2, 6.4): a.cx(1.45, .8, (8.1, y, .3), 'dark', seg=8); a.cx(1.0, 2.6, (8.8, y, .3), 'red', seg=8, r2=.1); a.cx(1.2, .5, (-8.1, y, .3), 'black', seg=8, hi=True)
            for s in (-1, 1): a.hull([(9.4, 9.0 * s, -.8), (-6, 7.2 * s, -.8), (-6, 7.0 * s, 1.6), (8.6, 8.8 * s, 1.6), (1, 12.4 * s, 3.4), (-9.6, 10.6 * s, 7.6)], 'gun', ch=.15); slit(a, 9, .7, (0, 7.6 * s, 2.0), (-46 * s, 0, 0), 1.0)
        slit(a, .7, 4, (3.0, 0, 6.2), (0, 82, 0), 1.0)
    return a


def yard_s():
    """black slab with a stepped keep, blade towers and a clawed crane"""
    a = Art('yard_s', 1536, ex=.8, zdust=6); a.fac = 's'
    S = rect(-46, 46, -46, 46, 13); a.frus(inset(S, -.6), S, DEEP, 2.2, 'conc2', ch=.25)
    with a.hi():
        for i in range(8):
            p, q = inset(S, 2.2)[i], inset(S, 2.2)[(i + 1) % 8]; L = math.dist(p, q); c = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); rz = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); a.box(L - 1, .7, .1, (*c, 2.2), 'glowT', rot=(0, 0, rz)); [a.light((lerp(p[0], q[0], k / 5), lerp(p[1], q[1], k / 5), 3.2), 'glowT', .6, .8) for k in range(1, 5)]
        a.tube(15.6, 14.8, .06, (14, -28, 2.2), 'team', seg=44); a.text('CF-3', 5, (-28, -41, 2.2), (0, 0, 0), 'team')
        for b in range(0, 360, 45): a.box(4.4, .8, .05, (14 + 18 * math.cos(R(b)), -28 + 18 * math.sin(R(b)), 2.2), 'team', rot=(0, 0, b))
    a.emblem(9.8, (14, -28, 2.26))
    # keep: three leaning steps, a glowing throat and four corner blades
    P = rect(-8, 43, -6, 42, 9); Q = block(a, P, 2, 19, 5.0, 'paint', rim=1.5, plinth=0); a.frus(inset(P, -1.2), inset(P, -.6), 2, 4, 'gun', ch=.2)
    for i in (1, 3, 5, 7): F, w = side(P, Q, 2, 19, i); darkwall(a, F, w, 17, 5, team=(0, 4) if i == 1 else (2,))
    U = rect(1, 34, 6, 36, 8); V = block(a, U, 19, 32, 4.0, 'paint', plinth=0, rim=1.3); F, w = side(U, V, 19, 32, 1)
    with a.frame(F): slit(a, w - 5, 1.3, (w / 2, 8.6, 0), power=1.6); a.prism([(2.4, 1), (w - 2.4, 1), (w - 4, 5.4), (4, 5.4)], .5, ax='z', mat='paint2', ch=.12)
    a.frus(rect(10, 25, 14, 29, 5), rect(13.4, 21.6, 17.4, 25.6, 3), 32, 42, 'paint2', ch=.3); a.cyl(1.8, 11, (17.5, 21.5, 41.6), 'gun', seg=6, r2=.1); a.torus(3.6, .5, (17.5, 21.5, 42.6), 'glowT', 20, 6); [a.light((17.5 + 5 * math.cos(R(b)), 21.5 + 5 * math.sin(R(b)), 43), 'glowT', 1, 1) for b in range(0, 360, 60)]
    a.emblem(4.0, (17.5, 11.6, 32.14)); a.box(10, 4.6, .4, (17.5, 32.4, 32.1), 'team', ch=.1)
    for x, y, b in ((-6, -3, 225), (41, -3, 315), (41, 40, 45), (-6, 40, 135)): fin(a, (x + 2.4 * math.cos(R(b)) * -1, y + 2.4 * math.sin(R(b)) * -1, 0), 38, 8, 2.4, b, tip=(-.5, 1.), knee=.42, z0=2)
    a.hull([(8.4, -11.4, 2), (26.6, -11.4, 2), (8.4, -2, 2), (26.6, -2, 2), (10.4, -8.4, 16), (24.6, -8.4, 16), (12, -2, 21), (23, -2, 21)], 'paint2', ch=.4); a.box(11.6, .6, 11, (17.5, -10.9, 2.0), 'black', rot=(-11, 0, 0)); a.box(10, .4, .8, (17.5, -9.4, 11.4), 'glowO', rot=(-11, 0, 0), hi=True); [a.light((x, -13, 10), 'glowO', 1.4, 2) for x in (14, 21)]
    for k in range(4): a.hull([(12.6 + 2.6 * k, -10.2, 12.6), (14.8 + 2.6 * k, -10.2, 12.6), (12.6 + 2.6 * k, -8.6, 12.6), (14.8 + 2.6 * k, -8.6, 12.6), (13.7 + 2.6 * k, -9.8, 9.6)], 'steel', ch=.06)
    # foundry hall on the left
    P = rect(-44, -12, 8, 42, 5); Q = block(a, P, 2, 17, 4.0, 'paint', rim=1.4, plinth=0); furnace(a, -34.4, 8.2, 6.6, 6.6, 3.4); furnace(a, -21.6, 8.2, 6.6, 6.6, 3.4); smokestack(a, -36, 33, 16, 3.0, 25); smokestack(a, -26, 34.4, 16, 2.6, 20); a.point('steam1', (-36, 33, 42)); a.point('steam2', (-26, 34.4, 37))
    acunit(a, 9, 8, 4, (-34, 19, 17.1), name='fan', mat='gun'); acunit(a, 9, 8, 4, (-22, 19, 17.1), name='fan3', mat='gun'); fin(a, (-43, 16, 0), 24, 5, 2, 180, tip=(-.3, 1.), z0=2); fin(a, (-43, 32, 0), 24, 5, 2, 180, tip=(-.3, 1.), z0=2); a.duct([(-14, 30, 14), (-9, 30, 14), (-4, 28, 12)], 1.8, 'rust')
    # crane
    a.lathe([(10.4, 2), (9.6, 4.6), (7.4, 6), (7.0, 8.4), (0, 8.4)], 12, (-22, -20, 0), mat='paint', smooth=25); a.tube(10.0, 8, .8, (-22, -20, 3.4), 'team', seg=12); a.shade(9, 6, (-22, -20, 9.6))
    with a.part('crane', -22, -20, 8.4):
        a.cyl(5.0, 1.6, mat='dark', seg=16); a.hull([(6, -4.4, 1.4), (6, 4.4, 1.4), (-9, -5, 1.4), (-9, 5, 1.4), (3.4, -3.4, 10), (3.4, 3.4, 10), (-7, -3.6, 9), (-7, 3.6, 9), (-14, 0, 5)], 'paint', ch=.4); slit(a, .9, 5.4, (4.9, 0, 6.2), (0, 72, 0), 1.3)
        ring = lambda x, z, w, h: [(x, -w, z - h), (x, w, z - h), (x, w * .7, z + h), (x, -w * .7, z + h)]
        a.loft([ring(-4, 9, 2.0, 1.6), ring(3, 19, 2.0, 1.9), ring(12, 23.6, 1.6, 1.5), ring(24, 21, 1.0, .9)], 'paint2', smooth=20); a.hull([(-2, -.6, 12), (-2, .6, 12), (6, -.6, 21.6), (6, .6, 21.6), (-3, 0, 24)], 'gun', ch=.12); a.pipe([(-7, 0, 8.6), (2, 0, 16)], .7, 'steel', n=8); a.box(6, 2.4, .5, (12, 0, 25.0), 'team', rot=(0, 8, 0), ch=.1)
        a.pipe([(23.6, 0, 20.4), (23.6, 0, 12)], .2, 'dark', n=5); a.sph(1.5, (23.6, 0, 11.6), 'gun', 10)
        for i in range(3):
            with a.at(23.6, 0, 11.4, rz=120 * i): a.hull([(.6, -.5, 0), (.6, .5, 0), (3.2, -.4, -1.6), (3.2, .4, -1.6), (2.2, -.3, -5), (2.2, .3, -5), (1.2, 0, -6.4), (1.6, 0, -2.4)], 'steel', ch=.06)
    container(a, 13, (36, -40, 2.1), 4, 'gun'); container(a, 13, (37, -32.6, 2.1), 0, 'team'); a.crate(5, 4.6, 4, (-40, -9, 2.2), 'gun', rot=(0, 0, 10)); a.crate(4, 4, 3.4, (-40.4, -14.6, 2.2), 'paint2', rot=(0, 0, -20))
    for i, (x, y) in enumerate(((43, -18), (41, -20.4), (-6, -14), (-3, -13.2))): a.drum(1.5, 3.9, (x, y, 2.2), ('red', 'gun')[i % 2])
    return a


def tech_s():
    """black citadel: a glowing eye held between two great horns, blade walls and data vaults"""
    a = Art('tech_s', 1536, ex=.8, zdust=10); a.fac = 's'
    P = rect(-44, 44, -36, 42, 15); Q = block(a, P, 0, 8, 3.4, 'paint', rim=1.5)
    for i in (0, 1, 2, 3, 7): F, w = side(P, Q, 0, 8, i); darkwall(a, F, w, 8, 6 if w > 30 else 2, team=(0, 5) if w > 30 else ())
    A1 = poly(6, 25, 0, 0, 8); B1 = block(a, A1, 8, 23, 6.0, 'paint', plinth=0, rim=1.4)
    for i in range(6): F, w = side(A1, B1, 8, 23, i); darkwall(a, F, w, 16, 3, team=(1,) if i == 4 else (), y1=.8)
    a.frus(poly(6, 14.5, 0, 0, 8), poly(6, 8.6, 0, 0, 8), 23, 36, 'paint2', ch=.35); a.lathe([(9.4, 36), (7.4, 38), (7.0, 40), (0, 40)], 12, (0, 8, 0), mat='gun', smooth=25)
    for b in (270, 210, 330, 90): slit(a, 1.0, 9, (10.4 * math.cos(R(b)), 8 + 10.4 * math.sin(R(b)), 29), (66, 0, b + 90), 1.3)
    # the eye and its horns
    with a.part('spin', 0, 8, 47): a.sph(5.2, mat='glowT', seg=18); [a.torus(6.8, .7, rot=(rx, 0, rz), mat='gun', seg=26, n=6) for rx, rz in ((20, 0), (-20, 90))]; [a.hull([(6.4 * math.cos(R(b)), 6.4 * math.sin(R(b)), z) for z in (-1, 1)] + [(7.4 * math.cos(R(b + d)), 7.4 * math.sin(R(b + d)), 0) for d in (-9, 9)] + [(10.4 * math.cos(R(b)), 10.4 * math.sin(R(b)), 0)], 'team') for b in (0, 120, 240)]
    for b in range(0, 360, 45): a.light((7.6 * math.cos(R(b)), 8 + 7.6 * math.sin(R(b)), 42), 'glowT', 1.8, 2.4)
    for sx in (-1, 1): claw(a, (19 * sx, 8, 0), 65, w=9, t=8, rz=0 if sx > 0 else 180, bend=.52, z0=8, out=.6, mat='paint'); fin(a, (23 * sx, 8, 0), 44, 7, 2.2, 0 if sx > 0 else 180, tip=(.2, 1.), z0=8); a.box(3.4, 6.4, 5, (22.6 * sx, 8, 30), 'team', ch=.4)
    # stepped stair and gate
    a.hull([(-11, -39, DEEP), (11, -39, DEEP), (-11, -24, DEEP), (11, -24, DEEP), (-9, -36, 13), (9, -36, 13), (-8, -26, 19), (8, -26, 19)], 'paint2', ch=.4); a.box(10.6, .6, 11, (0, -38.3, 0), 'black', rot=(-13, 0, 0)); slit(a, 9, 1.0, (0, -36.6, 11.2), (77, 0, 0), 1.6); a.box(.7, .5, 9, (0, -38.7, .2), 'glowT', rot=(-13, 0, 0), hi=True); a.light((0, -40.6, 5), 'glowT', 1.4, 1.6)
    for sx in (-1, 1): fin(a, (10.4 * sx, -32, 0), 28, 6, 2, -90 + 24 * sx, tip=(-.4, 1.))
    a.box(16, 6, .6, (0, -42, -.3), 'conc2', ch=.1)
    a.emblem(4.8, (0, -20.8, 8.14))
    # data vaults with cooling fans, spires on the corners
    for sx in (-1, 1):
        V = rect(30 * sx - 8.6, 30 * sx + 8.6, -27, -4, 4); W = block(a, V, 8, 19, 3.4, 'paint', plinth=0, rim=1.2); F, w = side(V, W, 8, 19, 1); darkwall(a, F, w, 11, 2, team=(0,)); acunit(a, 8, 8, 3, (30 * sx, -15, 19.1), name='fan' if sx < 0 else 'fan1', mat='gun')
        for y in (14, 28): a.lathe([(5.4, 8), (4.6, 10), (4.4, 18), (3.0, 21), (.8, 30), (0, 36)], 8, (33 * sx, y, 0), mat='gun', smooth=25); a.tube(4.9, 3, 1.4, (33 * sx, y, 13), 'team', seg=8); a.torus(4.6, .4, (33 * sx, y, 16.4), 'glowT', 16, 5); [a.light((33 * sx + 6 * math.cos(R(b)), y + 6 * math.sin(R(b)), 16.4), 'glowT', .7, 1) for b in range(0, 360, 90)]
        fin(a, (41.4 * sx, 21, 0), 30, 6, 2, 0 if sx > 0 else 180, tip=(-.2, 1.)); fin(a, (41.4 * sx, 2, 0), 30, 6, 2, 0 if sx > 0 else 180, tip=(-.2, 1.)); a.duct([(24 * sx, -8, 13), (19 * sx, -4, 13)], 1.8, 'rust')
    a.antenna(13, (6, 30, 8), .17, tip='glowT'); a.antenna(9, (-6, 30.6, 8), .14)
    return a


def shrine_s():
    """ring of blades around a black altar and a floating crystal"""
    a = Art('shrine_s', 1024, ex=.8, zdust=10); a.fac = 's'
    P = poly(6, 32, 30); Q = block(a, P, 0, 7, 3.4, 'paint', rim=1.5)
    for i in range(6): F, w = side(P, Q, 0, 7, i); darkwall(a, F, w, 7, 4, team=(1, 2) if i == 3 else ())
    a.frus(poly(6, 19, 30), poly(6, 14, 30), 7, 13, 'paint2', ch=.3); a.prism(poly(6, 13.4, 30), .1, (0, 0, 13), ax='z', mat='roof'); a.tube(10.4, 9.0, .3, (0, 0, 13.05), 'glowG', seg=30, hi=True); a.lathe([(7.4, 13), (6, 15), (4.2, 16), (3.4, 21), (4.6, 23), (0, 23)], 6, mat='gun', smooth=5)
    for i in range(8): b = R(45 * i); a.light((9 * math.cos(b), 9 * math.sin(b), 15), 'glowG', 1.7, 2.2)
    for i in range(6):
        b = 60 * i + 30; c, s = math.cos(R(b)), math.sin(R(b)); tall = 52 if i in (0, 2, 4) else 42
        claw(a, (23 * c, 23 * s, 0), tall, w=7, t=4.6, rz=b, bend=.56, z0=6, out=.7, mat='paint' if i % 2 else 'paint2'); fin(a, (25 * c, 25 * s, 0), tall * .5, 5, 1.6, b, tip=(.2, 1.), z0=6)
        a.box(.8, 3.4, 5, (23.4 * c + 1.8 * c, 23.4 * s + 1.8 * s, 14), 'team', rot=(0, 4, b), ch=.15)
    with a.part('spin', 0, 0, 33): a.lathe([(0, -10), (3.8, -3.6), (4.8, 1.4), (3.4, 6.4), (0, 12)], 6, mat='crystal', smooth=5); [a.lathe([(0, -3.4), (1.2, -1.2), (1.4, .8), (0, 4)], 5, (7.6 * math.cos(R(120 * i)), 7.6 * math.sin(R(120 * i)), -2 + 2.4 * i), (8, 10, 15 * i), mat='crystal', smooth=5) for i in range(3)]
    # gate and stair
    a.hull([(-7, -34, DEEP), (7, -34, DEEP), (-7, -23, DEEP), (7, -23, DEEP), (-5.6, -31.6, 11), (5.6, -31.6, 11), (-4.6, -24, 16), (4.6, -24, 16)], 'paint', ch=.35); a.box(6.8, .5, 9, (0, -33.4, 0), 'black', rot=(-12, 0, 0)); a.box(.6, .5, 8, (0, -33.8, .2), 'glowT', rot=(-12, 0, 0), hi=True); a.light((0, -35.4, 4.4), 'glowT', 1.2, 1.4)
    with a.frame(a.on((-5.6, -31.6, 11), (5.6, -31.6, 11), (-4.6, -24, 16))): slit(a, 7.4, .9, (5.6, 1.8, 0), power=1.4); a.emblem(2.3, (5.6, 5.6, .02))
    for sx in (-1, 1): fin(a, (6.8 * sx, -28, 0), 21, 4.4, 1.5, -90 + 30 * sx, tip=(-.3, 1.))
    a.point('steam1', (0, 0, 44))
    return a


def airfield_s():
    """two six-sided pads, a bladed hangar and a black watch spire"""
    a = Art('airfield_s', 1536, ex=.8, zdust=5); a.fac = 's'
    for sx in (-1, 1):
        x, y = 24 * sx, -24; O = poly(6, 23, 0, x, y); a.frus(inset(O, -.8), O, DEEP, 1.1, 'conc2', ch=.2)
        with a.hi():
            a.tube(16.6, 15.6, .05, (x, y, 1.1), 'team', seg=44); a.shape([(x, y + 9), (x + 3.2, y), (x, y - 9), (x - 3.2, y)], (0, 0, 1.1), mat='team'); a.shape([(x - 9, y), (x, y - 1.6), (x + 9, y), (x, y + 1.6)], (0, 0, 1.1), mat='team', th=.03)
            for i in range(6): p, q = inset(O, 1.4)[i], inset(O, 1.4)[(i + 1) % 6]; L = math.dist(p, q); a.box(L - 1.6, .6, .12, ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2, 1.1), 'glowT', rot=(0, 0, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0]))))
        for i in range(6): p, q = inset(O, 1.4)[i], inset(O, 1.4)[(i + 1) % 6]; [a.light((lerp(p[0], q[0], k), lerp(p[1], q[1], k), 2.2), 'glowT', .7, .9) for k in (.25, .75)]; fin(a, (*[lerp(v, w, .98) for v, w in zip((x, y), O[i])], 0), 6.4, 2.6, 1.2, 60 * i, tip=(.9, 1.)) if i not in (1, 2) else None
    a.box(9, 34, .5, (0, -24, -.1), 'conc2'); a.box(46, 8, .5, (0, 1.4, -.1), 'conc2')
    prof = [(-23, DEEP), (23, DEEP), (20.6, 14), (7.4, 26), (-7.4, 26), (-20.6, 14)]
    a.loft([[(-24 + x, y, z) for x, z in prof] for y in (7.4, 43)], 'paint')
    for y in (7.0, 19, 31, 43): a.loft([[(-24 + x * k, yy, z * k if z > 0 else z) for x, z in prof] for yy, k in ((y - 1.2, 1.055), (y + 1.2, 1.055))], 'gun'); a.hull([(-25, y - 4, 26), (-23, y - 4, 26), (-25, y + 2, 26), (-23, y + 2, 26), (-24, y + 2.4, 34)], 'gun', ch=.12)
    fr = [((20.6, 14), (7.4, 26)), ((7.4, 26), (-7.4, 26)), ((-7.4, 26), (-20.6, 14))]
    for i, y in enumerate((13, 25, 37)):
        for j, ((x0, z0), (x1, z1)) in enumerate(fr):
            L = math.dist((x0, z0), (x1, z1))
            with a.frame(a.on((-24 + x0, y + 4.8, z0), (-24 + x1, y + 4.8, z1), (-24 + x0, y - 4.8, z0))):
                if j == 1: a.prism([(1, .5), (L - 1, .5), (L - 1, 9.1), (1, 9.1)], .45, ax='z', mat='team' if i == 0 else 'paint2', ch=.12)
                else: a.prism([(1.4, .5), (L - 1.4, 1.4), (L - 1.4, 8.2), (1.4, 9.1)], .5, ax='z', mat='paint2', ch=.12); slit(a, L - 7, .8, (L / 2, 4.8, .5), power=1.0)
    a.emblem(3.4, (-24, 13, 26.5), mat='black', bg='team'); acunit(a, 9, 7, 3, (-24, 25, 26.4), name='fan', mat='gun')
    a.box(34, .6, 19 - DEEP, (-24, 5.9, DEEP), 'black'); a.box(28, .3, .8, (-24, 5.5, 16.6), 'glowO', hi=True); [a.light((x, 4, 15), 'glowO', 1.5, 2.6) for x in (-36, -24, -12)]
    for s in (-1, 1): a.hull([(-24 + 17 * s, 1.6, DEEP), (-24 + 23 * s, 2.6, DEEP), (-24 + 17 * s, 8, DEEP), (-24 + 23 * s, 8, DEEP), (-24 + 17 * s, 5, 18), (-24 + 21 * s, 5.4, 18), (-24 + 24.4 * s, 6, 30)], 'gun', ch=.25); slit(a, .8, 10, (-24 + 18.6 * s, 3.0, 8.6), (79, 0, 0), 1)
    a.hull([(-43, 3.4, 18), (-5, 3.4, 18), (-41, 8, 18), (-7, 8, 18), (-37, 5, 24.4), (-11, 5, 24.4), (-37, 8, 25), (-11, 8, 25)], 'paint2', ch=.3); slit(a, 20, 1.0, (-24, 3.9, 21), (76, 0, 0), 1.4)
    # watch spire
    P = rect(12, 44, 18, 42, 6); Q = block(a, P, 0, 10, 2.6, 'paint', rim=1.3); F, w = side(P, Q, 0, 10, 1); darkwall(a, F, w, 10, 3, team=(1,)); cx, cy = 28, 28
    a.frus(poly(6, 9, 0, cx, cy), poly(6, 5, 0, cx, cy), 10, 27, 'paint2', ch=.3); a.frus(poly(6, 5, 0, cx, cy), poly(6, 10.4, 0, cx, cy), 27, 30.6, 'gun', ch=.2); a.frus(poly(6, 10.0, 0, cx, cy), poly(6, 7.4, 0, cx, cy), 30.6, 34.6, 'glass'); a.frus(poly(6, 10.8, 0, cx, cy), poly(6, 4, 0, cx, cy), 34.6, 38, 'paint', ch=.3); a.tube(10.6, 8, .7, (cx, cy, 30.4), 'glowT', seg=6, phase=0); [a.light((cx + 12 * math.cos(R(b)), cy + 12 * math.sin(R(b)), 31), 'glowT', 1, 1.4) for b in range(0, 360, 45)]
    for i in range(3): claw(a, (cx + 8.4 * math.cos(R(120 * i + 30)), cy + 8.4 * math.sin(R(120 * i + 30)), 0), 30, w=4.4, t=3.4, rz=120 * i + 30, bend=-.35, z0=9, out=.5, glow=False)
    with a.part('spin', cx, cy, 38): a.cyl(.9, 2, mat='gun', seg=8); a.hull([(.3, -5.4, 1.6), (.3, 5.4, 1.6), (.3, -3.6, 4.8), (.3, 3.6, 4.8), (-.7, -3.6, 2), (-.7, 3.6, 2), (-.7, -2.8, 4.2), (-.7, 2.8, 4.2)], 'paint2', ch=.1); a.box(.2, 6, .6, (.36, 0, 2.6), 'glowT', hi=True)
    a.antenna(9, (cx + 3, cy + 3, 37.4), .14, tip='glowT'); smokestack(a, 39, 37, 10, 1.8, 14); a.point('steam1', (39, 37, 25))
    a.lathe([(4.4, DEEP), (4.2, 8), (3.0, 10.4), (0, 12)], 8, (6, 15, 0), mat='gun', smooth=25); a.lathe([(4.4, DEEP), (4.2, 8), (3.0, 10.4), (0, 12)], 8, (6, 25, 0), mat='gun', smooth=25); a.tube(4.7, 3, 1.2, (6, 15, 5), 'red', seg=8); a.tube(4.7, 3, 1.2, (6, 25, 5), 'red', seg=8); a.pipe([(6, 10.6, 1), (6, 4, 1), (6, -1, .8)], .5, 'rust', n=6, bend=1)
    for i in range(3): a.cx(.95, 6.4, (39, 8 + i * 2.2, 1.4), 'gun', seg=8); a.cx(1.0, .6, (41, 8 + i * 2.2, 1.4), 'red', seg=8, hi=True)
    a.box(8, 7.6, .6, (39, 10.2, 0), 'paint3', ch=.1)
    return a


def outpost_s():
    """iron bastion: four blade towers chained to a slit-eyed keep"""
    a = Art('outpost_s', 1536, ex=.8, zdust=7); a.fac = 's'
    P = poly(8, 45, 22.5); Q = block(a, P, 0, 5, 2.4, 'paint', rim=1.4)
    for i in range(8): F, w = side(P, Q, 0, 5, i); darkwall(a, F, w, 5, 4, glow=False)
    K = rect(-20, 20, -17, 19, 8); L = block(a, K, 5, 20, 4.4, 'paint', plinth=0, rim=1.5)
    for i in (1, 3, 5, 7): F, w = side(K, L, 5, 20, i); darkwall(a, F, w, 15.6, 3, team=(0, 2) if i == 1 else (1,), y1=.78)
    U = rect(-13, 13, -10, 12, 6); V = block(a, U, 20, 30, 3.6, 'paint2', plinth=0, rim=1.2); F, w = side(U, V, 20, 30, 1)
    with a.frame(F): slit(a, w - 4, 1.5, (w / 2, 6, 0), power=1.7)
    a.emblem(4.4, (0, 1, 30.14)); a.hull([(-2, 5.4, 30), (2, 5.4, 30), (-2, 9.4, 30), (2, 9.4, 30), (0, 8.4, 45)], 'gun', ch=.2)
    with a.part('dish', 0, -5.4, 30.2): a.cyl(1.6, 2.6, mat='gun', seg=8); a.hull([(1.2, -7, 2), (1.2, 7, 2), (1.2, -4.6, 6.6), (1.2, 4.6, 6.6), (-.4, -4.6, 2.4), (-.4, 4.6, 2.4), (-.4, -3.4, 6), (-.4, 3.4, 6)], 'paint', ch=.12); a.box(.2, 9, .8, (1.3, 0, 3.6), 'glowT', hi=True); a.light((2.6, 0, 4), 'glowT', 1.2, 1.4)
    for i in range(4):
        b = 90 * i + 45; x, y = 33.4 * math.cos(R(b)), 33.4 * math.sin(R(b))
        a.frus(poly(6, 8.8, b, x, y), poly(6, 5.4, b, x, y), 5, 22, 'paint', ch=.3); a.frus(poly(6, 5.2, b, x, y), poly(6, 7.8, b, x, y), 22, 24.4, 'gun', ch=.2); a.lathe([(7.4, 24.4), (6.6, 26.4), (1.2, 33), (0, 39)], 6, (x, y, 0), mat='paint2', smooth=5, phase=b); a.tube(7.9, 6, .9, (x, y, 24.2), 'glowT', seg=6, phase=b); [a.light((x + 9 * math.cos(R(q)), y + 9 * math.sin(R(q)), 24.6), 'glowT', .9, 1.2) for q in range(0, 360, 60)]
        for d in (-62, 62): fin(a, (x + 5 * math.cos(R(b + d)), y + 5 * math.sin(R(b + d)), 0), 24, 5.4, 1.7, b + d, tip=(.1, 1.), z0=5)
        a.box(.8, 5, 6.4, (x + 7.4 * math.cos(R(b)), y + 7.4 * math.sin(R(b)), 9), 'team', rot=(0, -11, b), ch=.2); c, s = math.cos(R(b)), math.sin(R(b)); a.hull([(p * c - q * s, p * s + q * c, z) for p, q, z in ((16, -2, 14), (16, 2, 14), (28, -2, 16), (28, 2, 16), (16, -1.4, 17), (16, 1.4, 17), (28, -1.4, 19), (28, 1.4, 19))], 'gun', ch=.2)
    # front gate
    a.hull([(-10, -44, DEEP), (10, -44, DEEP), (-10, -30, DEEP), (10, -30, DEEP), (-8, -41, 11), (8, -41, 11), (-7, -31, 16), (7, -31, 16)], 'paint2', ch=.4); a.box(10, .6, 9.4, (0, -43.4, 0), 'black', rot=(-13, 0, 0)); a.box(9, .4, .8, (0, -42.2, 8.4), 'glowO', rot=(-13, 0, 0), hi=True); [a.light((x, -45, 7), 'glowO', 1.4, 1.8) for x in (-3, 3)]
    with a.frame(a.on((-8, -41, 11), (8, -41, 11), (-7, -31, 16))): slit(a, 11, 1.1, (8, 2.4, 0), power=1.4); a.box(9, 4.4, .4, (8, 7.2, 0), 'team', ch=.1)
    for sx in (-1, 1): fin(a, (9.6 * sx, -38, 0), 24, 5, 1.8, -90 + 28 * sx, tip=(-.3, 1.)); smokestack(a, 23.6 * sx, 6, 5, 2.4, 25); furnace(a, 27 * sx, -12.0, 5, 4, 5, rz=0); a.crate(5, 4.4, 4, (31 * sx, -6, 5.1), 'gun', rot=(0, 0, 15 * sx))
    a.point('steam1', (23.6, 6, 30)); a.point('steam2', (-23.6, 6, 30)); acunit(a, 9, 8, 3.4, (0, 27, 5.1), name='fan', mat='gun')
    return a


ALL = [yard_s, power_s, refinery_s, barracks_s, factory_s, turret_s, guard_s, missile_s, tech_s, shrine_s, airfield_s, outpost_s]
