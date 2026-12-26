"""Infantry. Every soldier is one body with jointed legs and arms; the game moves the parts:
  body (torso, head, pack) > legL/legR (hip) > shinL/shinR (knee), gun (arms and weapon, pivot between the shoulders)
Helmets and shoulders carry the team colour: from the game camera a soldier is 25 pixels high and those are what one sees.
Facing +x, right hand side = -y. The muzzle of each weapon must stay where the game expects it (MUZ in js/core.js)."""
from cfart import *

HIP, KNEE, SHO = 7.7, 4.1, 11.4


def limb(a, p, q, r0, r1, mat, seg=9): a.pipe([p, q], r0, mat, n=seg, r2=r1)


def legs(a, build_thigh, build_shin):
    for nm, sy in (('L', 1), ('R', -1)):
        with a.part('leg' + nm, 0, 1.45 * sy, HIP), a.at(0, 0, 0): build_thigh(a, sy)
        with a.part('shin' + nm, .25, 1.6 * sy, KNEE): build_shin(a, sy)


# ------------------------------------------------------------------ Vanguard: padded fatigues, slab armour, visor helmets
def v_legs(a, heavy=False):
    def th(a, s):
        limb(a, (0, 0, .2), (.25, .15 * s, -3.7), 1.35, 1.05, 'cloth'); a.box(2.0, .9, 2.3, (.1, 1.05 * s, -3.1), 'paint2', ch=.25)
        a.box(.9, 2.0, 2.2 if heavy else 1.8, (1.05, .1 * s, -3.0), 'paint', ch=.3)
    def sh(a, s):
        limb(a, (0, 0, .1), (-.15, 0, -3.0), 1.02, .85, 'cloth'); a.box(1.1, 1.9, 3.0 if heavy else 2.4, (.75, 0, -2.9), 'paint', ch=.35, tp=(.8, .85)); a.box(1.0, 1.7, 1.3, (.95, 0, -.4), 'paint2', ch=.35)
        a.box(3.3, 1.9, 1.15, (.45, .1 * s, -4.1), 'dark', ch=.35, tp=(.75, .85), sh=(-.3, 0)); a.box(3.5, 2.0, .35, (.45, .1 * s, -4.1), 'black', ch=.1)
    legs(a, th, sh)


def v_torso(a, pack='pack', team='pads', helm='visor'):
    a.box(2.7, 4.0, 1.7, (0, 0, 7.2), 'cloth', ch=.5); a.box(3.0, 4.3, .8, (0, 0, 8.5), 'dark', ch=.2)
    with a.hi():
        for y in (-1.5, -.5, .5, 1.5): a.box(.6, .75, 1.0, (1.45, y, 8.0), 'paint2', ch=.12)
        a.box(.7, .8, 1.2, (-1.4, 1.3, 7.9), 'paint2', ch=.12); a.box(.7, .8, 1.2, (-1.4, -1.3, 7.9), 'paint2', ch=.12)
    a.hull([(1.2, -1.7, 9.0), (1.2, 1.7, 9.0), (-1.3, -1.7, 9.0), (-1.3, 1.7, 9.0), (1.9, -2.2, 11.2), (1.9, 2.2, 11.2), (-1.6, -2.4, 11.4), (-1.6, 2.4, 11.4), (1.0, -1.8, 12.9), (1.0, 1.8, 12.9), (-1.2, -1.9, 13.0), (-1.2, 1.9, 13.0)], 'paint', ch=.35)
    with a.hi():
        with a.at(1.72, 0, 11.1, ry=84): a.panel(2.6, 2.9, (0, 0, 0), .25, c=.5, bolt=.12); a.shape([(.6, -.9), (.6, .9), (.2, .9), (.2, -.9)], (0, 0, .26), mat='team')
        a.box(.5, .9, 1.3, (1.7, -1.7, 9.3), 'dark', ch=.12); a.box(.5, .9, 1.3, (1.7, 1.7, 9.3), 'dark', ch=.12)
    a.cyl(.95, 1.0, (0, 0, 12.7), 'dark', seg=10)
    if pack == 'pack':
        a.box(1.7, 3.5, 3.9, (-2.3, 0, 9.0), 'team' if helm == 'hard' else 'paint2', ch=.4); a.box(1.0, 2.6, 1.3, (-3.2, 0, 9.4), 'cloth', ch=.35); a.cy(.62, 3.4, (-2.5, 0, 13.2), 'cloth', seg=9)
    elif pack == 'radio':
        a.box(1.9, 3.7, 4.4, (-2.4, 0, 8.8), 'paint2', ch=.35); a.antenna(5.4, (-2.6, 1.3, 13.0), .1, lean=(-1.2, .2)); a.lamp(.28, (-3.36, .9, 12), (0, -90, 0), 'glowG', 'dark', .12, .3, hi=True); a.box(.15, 1.6, .9, (-3.4, -.6, 11.2), 'black', hi=True)
    elif pack == 'jets':
        for y in (-1.25, 1.25): a.cyl(1.15, 4.6, (-2.7, y, 8.6), 'paint', seg=12, ch=.35); a.cyl(.85, .9, (-2.7, y, 7.8), 'dark', seg=10, r2=1.0); a.torus(1.17, .13, (-2.7, y, 11.6), 'team', 14, 6)
        a.box(1.2, 1.6, 3, (-2.4, 0, 9.4), 'dark', ch=.2)
    for s in (-1, 1):
        m = 'team' if team == 'pads' else 'paint'
        a.hull([(1.4, 2.0 * s, 13.0), (-1.4, 2.0 * s, 13.0), (1.7, 3.0 * s, 12.7), (-1.7, 3.0 * s, 12.7), (1.5, 4.0 * s, 11.2), (-1.5, 4.0 * s, 11.2), (1.3, 3.6 * s, 11.0), (-1.3, 3.6 * s, 11.0)], m, ch=.22)
    # head
    with a.at(.1, 0, 14.9):
        a.sph(1.35, (.15, 0, -.1), 'skin', 12)
        if helm in ('visor', 'heavy'):
            k = 1.12 if helm == 'heavy' else 1
            a.sph(1.75 * k, (-.05, 0, .25), 'team', 14, half=True, sc=(1.08, 1, 1)); a.lathe([(1.6 * k, -.35), (1.78 * k, -.3), (1.78 * k, .3), (1.6 * k, .3)], 14, (-.05, 0, .1), mat='paint', sy=.95)
            a.hull([(1.2, -1.45, -.3), (1.2, 1.45, -.3), (1.75, -.9, -.35), (1.75, .9, -.35), (1.75, -.95, .55), (1.75, .95, .55), (1.1, -1.5, .6), (1.1, 1.5, .6)], 'glass', ch=.08)
            a.box(.8, .5, 1.2, (0, 1.75 * k, -.5), 'dark', ch=.12); a.box(.8, .5, 1.2, (0, -1.75 * k, -.5), 'dark', ch=.12); a.box(2.6, .55, .25, (-.2, 0, 1.85 * k), 'paint', ch=.08)
            if helm == 'heavy': a.box(1.2, 2.2, 1.1, (1.0, 0, -1.55), 'paint2', ch=.25)
        elif helm == 'cap':   # ranger: soft hat, goggles
            a.cyl(2.35, .22, (0, 0, .55), 'cloth', seg=16); a.cyl(1.55, 1.05, (0, 0, .7), 'team', seg=14, r2=1.35, ch=.2); a.torus(1.56, .12, (0, 0, .95), 'dark', 16, 6); a.box(.5, 2.0, .6, (1.2, 0, -.25), 'dark', ch=.12); a.box(.2, .7, .4, (1.4, -.5, -.15), 'glass', hi=True); a.box(.2, .7, .4, (1.4, .5, -.15), 'glass', hi=True)
        elif helm == 'hard':  # engineer: yellow hard hat with lamp
            a.sph(1.7, (0, 0, .25), 'yellow', 14, half=True, sc=(1.05, 1, .95)); a.cyl(2.05, .22, (.25, 0, .15), 'yellow', seg=16); a.box(2.6, .4, .3, (0, 0, 1.75), 'yellow', ch=.1); a.lamp(.4, (1.55, 0, .95), (0, 80, 0), 'glowW', 'dark', .3, .6); a.box(.5, 2.1, .7, (1.15, 0, -.4), 'glass', ch=.12)


def arms(a, rh, lh, mat='cloth', glove='dark', guard='paint', r=.78, pad=None, sho=2.9):
    """two arms from the shoulders to the hands (positions relative to the gun pivot), elbows out and down"""
    for s, h in ((-1, rh), (1, lh)):
        p = Vector((0, sho * s, .5)); q = Vector(h); m = (p + q) / 2 + Vector((-.5, .9 * s, -1.0))
        limb(a, p, m, r * 1.1, r * .92, mat); limb(a, m, q, r * .95, r * .7, mat); a.sph(r * .98, tuple(m), mat, 8)
        d = (q - m).normalized(); c = m.lerp(q, .55); f = Matrix.Translation(c) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        with a.frame(f): a.box(r * 2.0, r * 2.2, (q - m).length * .5, (0, 0, -(q - m).length * .25), guard, ch=.25)
        a.box(1.0, .9, .9, (q.x, q.y, q.z - .45), glove, ch=.25)


def v_rifle_gun(a, tip, y=-1.2, z=-1.4, team=True):
    """squad rifle, along +x, muzzle at x = tip (relative to the pivot)"""
    with a.at(0, y, z):
        a.box(4.6, .8, 1.3, (3.4, 0, -.5), 'dark', ch=.15); a.box(1.8, .7, 1.5, (.2, 0, -.9), 'dark', ch=.2); a.box(.8, .6, 1.6, (2.4, 0, -1.9), 'dark', ch=.12, rot=(0, 12, 0)); a.box(.9, .55, 1.9, (4.3, 0, -2.1), 'gun', ch=.12, rot=(0, -10, 0))
        a.cx(.42, 3.4, (6.6, 0, .1), 'gun', seg=8); a.cx(.26, tip - 6, ((tip + 6) / 2, 0, .15), 'gun', seg=8); a.cx(.4, 1.2, (tip - .6, 0, .15), 'dark', seg=8); a.cx(.4, 1.5, (3.4, 0, 1.25), 'dark', seg=8); a.cx(.3, .1, (4.2, 0, 1.25), 'glass', seg=8, hi=True); a.box(1.6, .3, .4, (3.4, 0, .7), 'dark')


def rifle_v():
    a = Art('rifle_v', 512); a.fac = 'v'; v_legs(a); v_torso(a, 'radio')
    with a.part('gun', 0, 0, SHO): arms(a, (2.4, -1.3, -2.2), (5.8, -.9, -1.6)); v_rifle_gun(a, 11)
    return a


def rocket_v():
    a = Art('rocket_v', 512); a.fac = 'v'; v_legs(a, True); v_torso(a, 'jets', helm='heavy')
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.6, -3.0, .2), (4.2, -2.0, .1))
        with a.at(0, -3.6, 2.6):   # shoulder launcher: tip at x = 10, height 14
            a.cx(1.25, 13, (2.2, 0, 0), 'paint', seg=14, ch=.15); a.cx(1.55, 1.8, (8.6, 0, 0), 'dark', seg=14, ch=.2); a.cx(1.6, 1.5, (-4.2, 0, 0), 'dark', seg=14, ch=.2); a.cx(1.0, .1, (9.55, 0, 0), 'black', seg=12, hi=True); a.cx(.7, .6, (9.5, 0, 0), 'red', seg=10, r2=.2, hi=True)
            a.box(2.6, 1.3, 1.2, (3.2, .9, .8), 'dark', ch=.2); a.box(.14, .8, .7, (4.54, .9, 1.05), 'glass', hi=True); a.box(.8, .7, 2.0, (2.6, 0, -2.8), 'dark', ch=.15); a.box(.8, .7, 1.8, (4.2, .3, -2.7), 'dark', ch=.15); a.tube(1.33, 1.2, .8, (.4, 0, 0), 'team', rot=(0, 90, 0), seg=14); a.tube(1.33, 1.2, .5, (6, 0, 0), 'yellow', rot=(0, 90, 0), seg=14)
    return a


def gren_v():
    a = Art('gren_v', 512); a.fac = 'v'; v_legs(a, True); v_torso(a, 'pack', helm='heavy')
    with a.hi():
        for y in (-1.5, 0, 1.5): a.sph(.5, (1.95, y, 10.3), 'dark', 8)
        a.pipe([(1.7, -2.0, 12.6), (2.1, 0, 10.4), (1.6, 2.1, 9.2)], .3, 'dark', n=6, flat=.5)
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.2, -1.4, -2.2), (5.0, -.8, -1.5))
        with a.at(0, -1.2, -1.4):   # six-shot grenade launcher, muzzle at 8.5
            a.cx(1.35, 2.6, (3.6, 0, 0), 'dark', seg=12, ch=.25); a.cx(.78, 3.6, (6.7, 0, .3), 'gun', seg=10); a.cx(.95, .8, (8.1, 0, .3), 'dark', seg=10, ch=.12); a.cx(.5, .1, (8.55, 0, .3), 'black', seg=10, hi=True)
            a.box(2.4, .8, 1.2, (1.2, 0, -.6), 'dark', ch=.2); a.box(.8, .6, 1.7, (2.0, 0, -2.0), 'dark', ch=.12, rot=(0, 12, 0)); a.box(.8, .6, 1.6, (5.4, 0, -1.7), 'dark', ch=.12); a.box(1.4, .3, .8, (4.0, 0, 1.3), 'dark', ch=.1)
            with a.hi():
                for p in poly(6, .8): a.cx(.33, .1, (4.95, p[0], p[1]), 'black', seg=8)
    return a


def sniper_v():
    a = Art('sniper_v', 512); a.fac = 'v'; v_legs(a); v_torso(a, 'none', helm='cap')
    # camouflage cape
    a.loft([[(-1.6, -2.6, 13.0), (-1.9, 0, 13.2), (-1.6, 2.6, 13.0)], [(-2.4, -3.2, 10.6), (-2.8, 0, 10.6), (-2.4, 3.2, 10.6)], [(-2.7, -3.0, 7.2), (-3.4, .1, 7.0), (-2.6, 3.1, 7.4)], [(-3.0, -2.6, 4.6), (-3.8, .3, 4.2), (-2.8, 2.8, 5.0)]], 'cloth', closed=False, cap=(0, 0)); a.box(.4, 1.6, 3.4, (-2.9, 0, 8.6), 'team', ch=.08, rot=(0, 9, 0))
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.2, -1.4, -2.0), (6.4, -.8, -1.5), guard='cloth')
        with a.at(0, -1.2, -1.2):   # long rifle, muzzle at 14
            a.box(5.0, .7, 1.2, (3.2, 0, -.5), 'dark', ch=.15); a.box(2.4, .6, 1.5, (-.2, 0, -.9), 'dark', ch=.2); a.box(.7, .5, 1.5, (2.2, 0, -1.8), 'dark', ch=.1, rot=(0, 12, 0)); a.cx(.3, 8.6, (9.6, 0, .1), 'gun', seg=8); a.cx(.48, 1.2, (13.4, 0, .1), 'dark', seg=8, ch=.1)
            a.cx(.42, 2.8, (3.0, 0, 1.4), 'dark', seg=10); a.cx(.55, .5, (4.4, 0, 1.4), 'dark', seg=10); a.cx(.42, .1, (4.68, 0, 1.4), 'glass', seg=10, hi=True); a.box(1.2, .3, .5, (3, 0, .7), 'dark'); a.pipe([(8, 0, -.1), (7.6, .8, -1.6)], .12, 'dark', n=5); a.pipe([(8, 0, -.1), (7.6, -.8, -1.6)], .12, 'dark', n=5)
    return a


def eng_v():
    a = Art('eng_v', 512); a.fac = 'v'; v_legs(a); v_torso(a, 'pack', helm='hard')
    with a.hi():
        for s in (-1, 1): a.stripe(.5, 3.2, (1.95, 1.2 * s, 10.8), (0, 90, 0), 'yellow')
    with a.part('gun', 0, 0, SHO):
        arms(a, (1.4, -3.4, -4.4), (3.6, 1.6, -1.8), guard='cloth', glove='yellow')
        a.crate(3.8, 1.7, 2.3, (1.6, -3.5, -7.4), 'red'); a.pipe([(.8, -3.5, -5.1), (.8, -3.5, -4.5), (2.4, -3.5, -4.5), (2.4, -3.5, -5.1)], .18, 'dark', n=6)
        a.box(2.0, .5, 1.5, (4.2, 1.4, -1.6), 'dark', ch=.12, rot=(0, -30, 0)); a.box(1.6, .1, 1.1, (4.0, 1.12, -1.4), 'glowB', hi=True, rot=(0, -30, 0)); a.light((3.8, .8, -.6), 'glowB', .6, .5)
    return a


# ------------------------------------------------------------------ Syndicate: black rubber and gunmetal, gas masks, blades
def s_legs(a, heavy=False):
    def th(a, s):
        limb(a, (0, 0, .2), (.25, .15 * s, -3.7), 1.25, 1.0, 'cloth'); a.hull([(1.0, -1.0, -.6), (1.0, 1.0, -.6), (1.5, -.7, -2.0), (1.5, .7, -2.0), (1.0, -.6, -3.6), (1.0, .6, -3.6), (.2, -1.1, -1.2), (.2, 1.1, -1.2)], 'paint', ch=.15)
        if s < 0: a.box(1.6, .7, 2.2, (0, -1.15, -3.0), 'dark', ch=.2)
    def sh(a, s):
        limb(a, (0, 0, .1), (-.15, 0, -3.0), 1.0, .8, 'cloth'); a.hull([(.6, -.9, .5), (.6, .9, .5), (1.6, 0, .9), (1.5, 0, -1.0), (.9, -.8, -3.0), (.9, .8, -3.0), (0, -1.0, -1.4), (0, 1.0, -1.4)], 'paint', ch=.12)
        a.box(3.4, 1.8, 1.1, (.5, .1 * s, -4.1), 'dark', ch=.3, tp=(.7, .85), sh=(-.35, 0)); a.box(3.5, 1.9, .3, (.5, .1 * s, -4.1), 'black', ch=.1)
    legs(a, th, sh)


def s_torso(a, pack='tanks', helm='mask', coat=False, team='vest'):
    a.box(2.6, 3.9, 1.7, (0, 0, 7.2), 'cloth', ch=.5); a.box(2.9, 4.2, .7, (0, 0, 8.5), 'dark', ch=.15); a.box(.4, 1.3, .9, (1.5, 0, 8.4), 'steel', ch=.12)
    a.hull([(1.1, -1.6, 9.0), (1.1, 1.6, 9.0), (-1.3, -1.6, 9.0), (-1.3, 1.6, 9.0), (2.1, 0, 11.4), (1.6, -2.2, 11.2), (1.6, 2.2, 11.2), (-1.6, -2.3, 11.4), (-1.6, 2.3, 11.4), (.9, -1.8, 12.9), (.9, 1.8, 12.9), (-1.2, -1.9, 13.0), (-1.2, 1.9, 13.0)], 'paint', ch=.25)
    if team == 'vest':
        with a.at(0, 0, 0): a.hull([(1.75, -1.3, 10.0), (1.75, 1.3, 10.0), (2.35, 0, 11.4), (2.0, -1.5, 11.9), (2.0, 1.5, 11.9), (1.35, -1.0, 12.9), (1.35, 1.0, 12.9), (1.2, -1, 10.2), (1.2, 1, 10.2)], 'team', ch=.15)
    if coat:
        a.loft([[(-1.5, -2.5, 12.8), (-1.8, 0, 13.0), (-1.5, 2.5, 12.8)], [(-2.0, -2.8, 9.4), (-2.3, 0, 9.4), (-2.0, 2.8, 9.4)], [(-2.3, -2.8, 6.0), (-2.9, 0, 5.8), (-2.3, 2.8, 6.0)], [(-2.7, -3.0, 3.0), (-3.6, 0, 2.6), (-2.7, 3.0, 3.2)]], 'cloth', closed=False, cap=(0, 0))
    a.cyl(.9, 1.0, (0, 0, 12.7), 'dark', seg=10)
    if pack == 'tanks':
        for y in (-1.0, 1.0): a.cyl(.85, 3.6, (-2.3, y, 9.0), 'paint2', seg=10, ch=.3); a.torus(.88, .1, (-2.3, y, 11.4), 'team', 12, 5)
        a.pipe([(-2.3, -1.0, 12.6), (-2.2, -1.2, 13.6), (-.6, -1.3, 13.8), (1.2, -.6, 14.0)], .22, 'rubber', n=6, bend=.5)
    elif pack == 'pack': a.box(1.8, 3.4, 4.0, (-2.4, 0, 9.0), 'dark', ch=.3); a.box(.5, 2.4, .6, (-3.3, 0, 11.4), 'glowT', ch=.1, hi=True); a.light((-3.9, 0, 11.7), 'glowT', .6, .5)
    elif pack == 'bombs':
        a.box(1.9, 3.6, 3.4, (-2.4, 0, 8.9), 'dark', ch=.3)
        for y in (-1.1, 0, 1.1): a.cyl(.5, 1.9, (-2.5, y, 11.8), 'paint3', seg=8, ch=.25)
    for s in (-1, 1):   # pointed shoulder blades
        a.hull([(1.4, 1.9 * s, 12.9), (-1.4, 1.9 * s, 12.9), (1.6, 3.0 * s, 13.0), (-1.7, 3.0 * s, 13.2), (1.2, 4.0 * s, 11.0), (-1.6, 4.0 * s, 11.0), (-1.0, 4.4 * s, 13.9)], 'team', ch=.12); a.box(2.0, .3, .5, (-.1, 3.55 * s, 11.9), 'paint2', ch=.05, rot=(24 * s, 0, 0))
    with a.at(.1, 0, 14.9):
        a.sph(1.45, (0, 0, .05), 'dark', 12, sc=(1.05, .95, 1.1))
        if helm in ('mask', 'spike'):
            a.hull([(-1.5, -1.4, .2), (-1.5, 1.4, .2), (-.6, -1.6, 1.6), (-.6, 1.6, 1.6), (1.5, -.8, 1.2), (1.5, .8, 1.2), (1.7, 0, .6), (.6, -1.65, .4), (.6, 1.65, .4), (0, 0, 2.2), (-1.7, 0, -.8), (-1.3, -1.4, -.9), (-1.3, 1.4, -.9)], 'team' if helm == 'mask' else 'paint', ch=.12)
            a.box(.4, 2.0, .42, (1.38, 0, .02), 'glowT', ch=.05); a.light((2.1, 0, .2), 'glowT', .9, .5); a.cx(.55, .9, (1.6, 0, -.85), 'dark', seg=8, ch=.1); a.cx(.35, .1, (2.08, 0, -.85), 'steel', seg=8, hi=True)
            if helm == 'spike': a.box(3.0, 1.1, 1.3, (-.5, 0, 1.6), 'team', ch=.12, tp=(.5, .4), sh=(-.9, 0))
        elif helm == 'hood':
            a.lathe([(2.0, -1.2), (1.95, .2), (1.5, 1.4), (0, 2.1)], 12, (-.35, 0, 0), mat='cloth', smooth=60); a.box(.4, 1.7, .4, (1.5, 0, .05), 'glowT', ch=.05); a.light((2.2, 0, .2), 'glowT', .9, .5)
        elif helm == 'weld':
            a.sph(1.7, (0, 0, .2), 'paint3', 14, half=True); a.hull([(1.0, -1.3, 1.0), (1.0, 1.3, 1.0), (1.8, -1.0, .8), (1.8, 1.0, .8), (1.7, -.9, -1.4), (1.7, .9, -1.4), (.9, -1.3, -1.2), (.9, 1.3, -1.2)], 'paint2', ch=.12); a.box(.2, 1.5, .5, (1.78, 0, .1), 'glowO', hi=True); a.light((2.3, 0, .3), 'glowO', .5, .4)


def rifle_s():
    a = Art('rifle_s', 512); a.fac = 's'; s_legs(a); s_torso(a, 'tanks')
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.4, -1.3, -2.2), (5.6, -.9, -1.6), guard='paint2')
        with a.at(0, -1.2, -1.4):
            a.box(5.0, .8, 1.2, (3.2, 0, -.4), 'gun', ch=.12); a.box(2.2, .6, 1.2, (0, 0, -.6), 'dark', ch=.15, tp=(1, .8), sh=(-.3, 0)); a.box(.8, .55, 1.6, (2.2, 0, -1.8), 'dark', ch=.1, rot=(0, 14, 0)); a.pipe([(3.9, 0, -.4), (4.2, 0, -1.6), (4.9, 0, -2.6)], .42, 'dark', n=6); a.cx(.45, 2.6, (6.6, 0, .15), 'dark', seg=8); a.cx(.24, 4, (9, 0, .15), 'gun', seg=8); a.cx(.4, .9, (10.5, 0, .15), 'dark', seg=8)
            a.prism([(8.0, -.3), (10.8, -.5), (8.4, -1.0)], .14, mat='steel'); a.box(1.2, .3, .7, (3.4, 0, .8), 'dark', ch=.08); a.box(1.4, .1, .3, (3.2, -.42, .1), 'glowT', hi=True)
    return a


def rocket_s():
    a = Art('rocket_s', 512); a.fac = 's'; s_legs(a, True); s_torso(a, 'none', helm='spike')
    a.box(1.8, 3.4, 4.2, (-2.4, 0, 8.8), 'dark', ch=.3)
    for y in (-.95, .95): a.cyl(.5, 2.6, (-2.6, y, 12.4), 'paint2', seg=8); a.cyl(.5, 1.0, (-2.6, y, 15.0), 'red', seg=8, r2=.08)
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.4, -3.0, .2), (4.4, -2.0, .1), guard='paint2')
        with a.at(0, -3.6, 2.6):
            a.box(12, 2.2, 2.2, (2.0, 0, -1.1), 'paint', ch=.45); a.box(1.6, 2.7, 2.7, (8.4, 0, -1.35), 'dark', ch=.35); a.box(1.6, 2.6, 2.6, (-3.6, 0, -1.3), 'dark', ch=.35); a.cx(.85, .1, (9.24, 0, 0), 'black', seg=10, hi=True); a.cx(.6, .7, (9.5, 0, 0), 'red', seg=10, r2=.15, hi=True)
            a.box(5, .1, .5, (2.4, -1.12, -.25), 'glowT', hi=True); a.box(3, 2.3, .6, (2.6, 0, .75), 'team', ch=.12); a.box(2.0, 1.0, 1.2, (3.4, 1.0, 1.0), 'dark', ch=.15); a.box(.12, .7, .7, (4.45, 1.0, 1.25), 'glowR', hi=True); a.box(.8, .6, 2.0, (2.6, 0, -2.9), 'dark', ch=.12); a.box(.8, .6, 1.8, (4.4, .3, -2.7), 'dark', ch=.12)
            a.hull([(-3, -1, 1), (-3, 1, 1), (-4.6, 0, 2.6), (-4.4, 0, 1)], 'paint2')
    return a


def gren_s():
    a = Art('gren_s', 512); a.fac = 's'; s_legs(a, True); s_torso(a, 'bombs', helm='spike')
    a.pipe([(1.5, 2.2, 12.6), (2.4, 0, 10.8), (1.4, -2.2, 9.0)], .34, 'dark', n=6, flat=.5)
    for t in (.25, .5, .75): p = Vector((1.5, 2.2, 12.6)).lerp(Vector((1.6, -2.2, 9.0)), t); a.cyl(.42, 1.2, (2.35, p.y, p.z - .6), 'paint3', seg=8, ch=.15)
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.2, -1.4, -2.2), (5.0, -.8, -1.5), guard='paint2')
        with a.at(0, -1.2, -1.4):
            a.box(4.0, 1.0, 1.3, (2.6, 0, -.6), 'gun', ch=.15); a.cx(1.0, 4.6, (6.0, 0, .3), 'paint2', seg=10, ch=.15); a.cx(1.2, .7, (8.1, 0, .3), 'dark', seg=10, ch=.12); a.cx(.65, .1, (8.5, 0, .3), 'black', seg=10, hi=True); a.cyl(1.1, 1.4, (3.4, 0, -2.0), 'dark', seg=12, ch=.15); a.box(.8, .6, 1.6, (1.6, 0, -2.0), 'dark', ch=.12, rot=(0, 12, 0)); a.tube(1.08, .9, .5, (5, 0, .3), 'team', rot=(0, 90, 0), seg=12)
    return a


def sniper_s():
    a = Art('sniper_s', 512); a.fac = 's'; s_legs(a); s_torso(a, 'none', helm='hood', coat=True, team='none')
    a.pipe([(1.2, 1.9, 13.0), (1.9, 1.0, 11), (1.2, .4, 9.2)], .42, 'team', n=6, flat=.4)
    with a.part('gun', 0, 0, SHO):
        arms(a, (2.2, -1.4, -2.0), (6.4, -.8, -1.5), guard='cloth')
        with a.at(0, -1.2, -1.2):
            a.box(5.6, .7, 1.1, (3.0, 0, -.5), 'gun', ch=.12); a.pipe([(.4, 0, .4), (-1.6, 0, .4), (-1.6, 0, -.9), (.2, 0, -.6)], .22, 'dark', n=6); a.box(.7, .5, 1.5, (2.0, 0, -1.8), 'dark', ch=.1, rot=(0, 14, 0)); a.cx(.28, 8.4, (9.2, 0, .1), 'gun', seg=8); a.cx(.45, 1.4, (12.8, 0, .1), 'dark', seg=8)
            a.box(6.0, .5, .3, (8.0, 0, -.5), 'dark'); a.cx(.45, 3, (3.2, 0, 1.3), 'dark', seg=10); a.cx(.4, .1, (4.75, 0, 1.3), 'glowR', seg=10, hi=True); a.light((5.2, 0, 1.3), 'glowR', .4, .3); a.box(1.2, .3, .6, (3, 0, .6), 'dark')
    return a


def eng_s():
    a = Art('eng_s', 512); a.fac = 's'; s_legs(a); s_torso(a, 'pack', helm='weld')
    with a.part('gun', 0, 0, SHO):
        arms(a, (4.2, -1.8, -2.0), (1.2, 3.4, -4.4), guard='paint3')
        with a.at(4.2, -1.8, -2.0):   # cutting torch
            a.cx(.5, 2.6, (.8, 0, .3), 'steel', seg=8); a.pipe([(2.0, 0, .3), (3.2, 0, .5), (3.8, 0, .1)], .2, 'steel', n=6); a.sph(.35, (4.0, 0, 0), 'glowO', 8, hi=True); a.light((4.4, 0, 0), 'glowO', .9, .5)
        a.box(3.4, 1.8, 2.4, (1.2, 3.5, -7.4), 'paint2', ch=.25); a.box(3.5, 1.9, .5, (1.2, 3.5, -6.2), 'team', ch=.08); a.pipe([(.5, 3.5, -5.0), (.5, 3.5, -4.5), (1.9, 3.5, -4.5), (1.9, 3.5, -5.0)], .18, 'steel', n=6)
    return a


# ------------------------------------------------------------------ Helix: grown shell armour over a dark undersuit, glowing joints
def h_legs(a, slim=False):
    def th(a, s):
        limb(a, (0, 0, .2), (.25, .15 * s, -3.7), 1.0, .75, 'cloth'); a.sph(1.35, (.25, .15 * s, -1.4), 'paint', 10, sc=(1, .9, 1.5)); a.sph(.62, (.3, .2 * s, -3.7), 'glowT', 8); a.light((1.3, .2 * s, -3.7), 'glowT', .5, .4)
    def sh(a, s):
        limb(a, (0, 0, .1), (-.2, 0, -3.2), .8, .5, 'cloth'); a.lathe([(.5, -3.4), (.95, -2.0), (1.12, -.8), (.7, .5), (0, .9)], 10, (.2, 0, 0), mat='paint', smooth=70)
        a.hull([(2.4, 0, -4.05), (1.6, -.8, -4.1), (1.6, .8, -4.1), (-1.2, -.6, -4.1), (-1.2, .6, -4.1), (.6, -.7, -3.1), (.6, .7, -3.1), (-.8, 0, -2.7)], 'paint3', ch=.2)
    legs(a, th, sh)


def h_torso(a, core='glowT', crest='fin', back='orb', team=True):
    a.sph(1.7, (0, 0, 8.0), 'cloth', 10, sc=(.9, 1.15, .8)); a.lathe([(1.3, 8.3), (1.25, 9.2), (1.9, 10.4), (2.35, 11.6), (1.9, 12.7), (.9, 13.3), (0, 13.4)], 14, mat='paint', sy=1.18, smooth=70)
    a.hull([(1.6, -1.2, 9.4), (1.6, 1.2, 9.4), (2.5, -1.5, 11.4), (2.5, 1.5, 11.4), (1.8, -1.3, 12.7), (1.8, 1.3, 12.7), (.6, -2.2, 11.2), (.6, 2.2, 11.2)], 'team' if team else 'paint2', ch=.3)
    a.sph(.62, (2.42, 0, 11.2), core, 10); a.light((3.2, 0, 11.2), core, 1, .6)
    for s in (-1, 1):   # layered shoulder shells
        a.sph(1.75, (0, 3.0 * s, 12.2), 'team', 12, sc=(1.1, .85, .8), rot=(-24 * s, 0, 0)); a.sph(1.35, (0, 3.7 * s, 11.3), 'paint2', 10, sc=(1.0, .7, .9), rot=(-30 * s, 0, 0)); a.strip(1.8, .25, (0, 3.1 * s, 13.5), .1, rot=(-24 * s, 0, 0), power=.5)
    if back == 'orb': a.sph(1.0, (-2.2, 0, 11.2), 'glowT', 10); a.light((-3.2, 0, 11.4), 'glowT', 1, .7); [a.pipe([(-1.4, y, 12.8), (-3.2, y * .8, 12.4), (-3.4, y * .5, 10.6), (-1.6, y * .8, 9.4)], .35, 'paint2', n=6, bend=.8) for y in (-1.6, 1.6)]
    if back == 'fins':
        for s in (-1, 1): a.hull([(-1.6, .7 * s, 12.4), (-1.6, .7 * s, 9.4), (-3.6, 1.7 * s, 14.6), (-2.9, 1.4 * s, 10.4), (-1.6, 1.1 * s, 12.0), (-1.6, 1.0 * s, 9.6)], 'team', ch=.1)
    if back == 'veil':
        a.loft([[(-1.4, -2.2, 12.8), (-1.9, 0, 13.0), (-1.4, 2.2, 12.8)], [(-2.2, -2.4, 9.4), (-2.6, 0, 9.4), (-2.2, 2.4, 9.4)], [(-2.6, -2.0, 6.0), (-3.4, 0, 5.4), (-2.6, 2.0, 6.0)], [(-3.0, -1.0, 3.6), (-4.0, 0, 2.6), (-3.0, 1.0, 3.6)]], 'cloth', closed=False, cap=(0, 0)); a.strip(.3, 5, (-3.05, 0, 9.2), .1, rot=(0, -80, 90), power=.6)
    with a.at(.1, 0, 15.0):
        a.sph(1.5, (0, 0, .15), 'paint2', 14, sc=(1.18, .92, 1.12)); a.hull([(1.2, -.9, .7), (1.2, .9, .7), (1.95, 0, .35), (1.7, 0, -.9), (1.0, -.9, -.5), (1.0, .9, -.5)], 'glass', ch=.1); a.box(.25, 1.3, .22, (1.78, 0, .1), 'glowT', hi=True); a.light((2.4, 0, .2), 'glowT', .7, .4)
        if crest == 'fin': a.hull([(.6, 0, 1.75), (-1.2, -.25, 1.4), (-1.2, .25, 1.4), (-3.2, 0, 2.6), (-1.6, 0, .4)], 'team', ch=.08)
        elif crest == 'horns':
            for s in (-1, 1): a.pipe([(-.4, 1.0 * s, 1.0), (-1.4, 1.7 * s, 1.9), (-2.4, 1.6 * s, 3.4)], .38, 'paint2', n=6, r2=.06)
        elif crest == 'long': a.hull([(.4, 0, 1.8), (-1.2, -1.0, .8), (-1.2, 1.0, .8), (-4.0, 0, 1.0), (-1.4, 0, -.6)], 'paint', ch=.12)
        elif crest == 'dome': a.sph(1.9, (0, 0, .5), 'glass', 14, half=True, sc=(1, 1, .8)); a.torus(1.92, .16, (0, 0, .5), 'team', 18, 6)


def h_arms(a, rh, lh): arms(a, rh, lh, mat='cloth', glove='paint3', guard='paint', r=.62)


def h_gun(a, tip, z=-1.4, y=-1.2, r=1., col='glowT'):
    """two curved prongs around a glowing rod"""
    with a.at(0, y, z):
        a.sph(1.0 * r, (2.6, 0, 0), 'paint', 10, sc=(2.1, .7, .95)); a.box(.7, .5, 1.6, (2.2, 0, -1.8), 'paint3', ch=.12, rot=(0, 12, 0)); a.cx(.2 * r, tip - 4.2, ((tip + 4) / 2 - .3, 0, .1), col, seg=6)
        for s in (-1, 1): a.pipe([(3.6, 0, .5 * s), (6, 0, .95 * s * r), (tip - 1.2, 0, .8 * s * r), (tip, 0, .25 * s)], .3 * r, 'paint2', n=6, bend=1, r2=.1)
        a.light((tip - .5, 0, 0), col, .8, .5); a.light((6, 0, 1.6), col, .5, .4)


def rifle_h():
    a = Art('rifle_h', 512, zdust=4); a.fac = 'h'; h_legs(a); h_torso(a)
    with a.part('gun', 0, 0, SHO): h_arms(a, (2.4, -1.3, -2.2), (5.2, -.9, -1.9)); h_gun(a, 11)
    return a


def rocket_h():
    a = Art('rocket_h', 512, zdust=4); a.fac = 'h'; h_legs(a); h_torso(a, crest='horns')
    with a.part('gun', 0, 0, SHO):
        h_arms(a, (2.4, -3.0, -.4), (4.4, -2.0, -.4))
        with a.at(0, -3.6, 1.2):   # shoulder lance: tip at x = 10, height 12.6
            a.sph(1.5, (1.0, 0, 0), 'paint', 12, sc=(3.4, .85, .9)); a.box(5, .2, .3, (1.0, -1.22, 0), 'glowT', hi=True); a.sph(1.0, (6.4, 0, 0), 'glowT', 10, sc=(1.6, .8, .8)); a.light((7.4, 0, 0), 'glowT', 1.4, .9)
            for i in range(3):
                with a.at(0, 0, 0, rx=120 * i + 90): a.pipe([(4.2, 0, 1.0), (6.6, 0, 1.75), (9.0, 0, 1.3), (10.2, 0, .35)], .34, 'paint2', n=6, bend=1, r2=.1)
            a.box(2.4, 2.0, .6, (-.6, 0, 1.0), 'team', ch=.2)
    return a


def gren_h():
    a = Art('gren_h', 512, zdust=4); a.fac = 'h'; h_legs(a); h_torso(a, crest='dome')
    for s in (-1, 1): a.sph(.55, (1.3, 1.9 * s, 9.0), 'glowT', 8); a.torus(.62, .13, (1.3, 1.9 * s, 9.0), 'paint2', 12, 5)
    with a.part('gun', 0, 0, SHO):
        h_arms(a, (2.2, -1.4, -2.2), (4.6, -.6, -2.0))
        with a.at(0, -1.2, -1.2):   # ball lightning thrower, muzzle at 8.5
            a.sph(1.15, (2.6, 0, 0), 'paint', 10, sc=(1.9, .8, .95)); a.sph(.95, (6.4, 0, 0), 'glowT', 10); a.light((7.6, 0, .4), 'glowT', 1.6, .9); a.torus(1.35, .22, (5.6, 0, 0), 'paint2', 16, 6, (0, 90, 0))
            for i in range(3):
                with a.at(0, 0, 0, rx=120 * i + 90): a.pipe([(4.2, 0, .7), (6.0, 0, 1.5), (8.4, 0, .9)], .26, 'paint2', n=6, bend=.8, r2=.08)
    return a


def sniper_h():
    a = Art('sniper_h', 512, zdust=4); a.fac = 'h'; h_legs(a, True); h_torso(a, crest='long', back='veil', team=False)
    with a.part('gun', 0, 0, SHO):
        h_arms(a, (2.2, -1.4, -2.0), (6.0, -.9, -1.7))
        with a.at(0, -1.2, -1.2):
            a.sph(.85, (2.4, 0, 0), 'paint', 10, sc=(3.0, .65, .9)); a.cx(.17, 9.4, (8.2, 0, .1), 'glowT', seg=6); a.light((12.6, 0, .3), 'glowT', .9, .5); a.light((8, 0, 1.3), 'glowT', .5, .4)
            for s in (-1, 1): a.pipe([(3.4, 0, .4 * s), (6.4, 0, .75 * s), (11.4, 0, .6 * s), (13, 0, .15 * s)], .22, 'paint2', n=6, bend=1, r2=.08)
            a.sph(.5, (3.0, 0, 1.25), 'glass', 8, sc=(1.6, .8, .8)); a.box(1.6, .7, .3, (1.4, 0, .75), 'team', ch=.1)
    return a


def eng_h():
    a = Art('eng_h', 512, zdust=4); a.fac = 'h'; h_legs(a); h_torso(a, crest='dome', back='fins', core='glowB')
    with a.part('gun', 0, 0, SHO):
        h_arms(a, (3.6, -1.6, -1.8), (3.6, 1.6, -1.8))
        a.sph(1.1, (4.9, 0, -.6), 'glowB', 12); a.light((5.6, 0, .8), 'glowB', 1.4, .9); a.torus(1.75, .2, (4.9, 0, -.6), 'paint2', 18, 6, (20, 0, 0)); a.torus(1.95, .16, (4.9, 0, -.6), 'team', 18, 6, (-35, 60, 0))
    return a


def rift_h():
    """Rift Walker: tall, carries a ring that opens the rift"""
    a = Art('rift_h', 512, zdust=4); a.fac = 'h'; h_legs(a); h_torso(a, crest='horns', back='none')
    a.torus(4.4, .42, (-3.0, 0, 12.6), 'paint2', 28, 8, (0, 90, 0)); a.torus(3.85, .2, (-3.0, 0, 12.6), 'glowV', 28, 6, (0, 90, 0))
    for i in range(4):
        with a.at(-3.0, 0, 12.6, rx=90 * i + 45): a.hull([(0, -.5, 4.6), (0, .5, 4.6), (.4, 0, 4.4), (-.4, 0, 4.4), (0, 0, 6.2)], 'team', ch=.06); a.light((.9, 0, 3.4), 'glowV', .7, .6)
    a.box(1.4, 1.6, 2.6, (-2.0, 0, 10.6), 'paint3', ch=.3)
    with a.part('gun', 0, 0, SHO):
        h_arms(a, (2.4, -1.3, -2.2), (5.2, -.9, -1.9)); h_gun(a, 11, r=1.15, col='glowV')
    return a


ALL = [rifle_v, rocket_v, gren_v, sniper_v, eng_v, rifle_s, rocket_s, gren_s, sniper_s, eng_s, rifle_h, rocket_h, gren_h, sniper_h, eng_h, rift_h]
