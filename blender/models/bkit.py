"""Building parts shared by the three factions.
Fronts face -y (toward the camera). Ground is z = 0; walls and plinths reach a little below it so nothing floats on a slope."""
from cfart import *

DEEP = -4.0


def rect(x0, x1, y0, y1, c=0., cs=None):
    """outline of a rectangle, counter-clockwise from the front left; c cuts all corners, cs = (front left, front right, back right, back left)"""
    a, b, d, e = cs or (c,) * 4; P = []
    P += [(x0, y0 + a), (x0 + a, y0)] if a else [(x0, y0)]
    P += [(x1 - b, y0), (x1, y0 + b)] if b else [(x1, y0)]
    P += [(x1, y1 - d), (x1 - d, y1)] if d else [(x1, y1)]
    P += [(x0 + e, y1), (x0, y1 - e)] if e else [(x0, y1)]
    return P


def inset(P, d):
    """move every side of a convex outline inwards by d"""
    n, out = len(P), []
    for i in range(n):
        a, b, c = Vector(P[i - 1]), Vector(P[i]), Vector(P[(i + 1) % n]); e, f = (b - a).normalized(), (c - b).normalized()
        u, v = Vector((-e.y, e.x)), Vector((-f.y, f.x)); k = d / max(.25, 1 + u.dot(v)); out.append((b.x + (u.x + v.x) * k, b.y + (u.y + v.y) * k))
    return out


def parapet(a, Q, z, w=1.2, h=1.1, mat='paint2', drop=.5):
    """raised rim around a roof"""
    I = inset(Q, w); r = lambda P, zz: [(x, y, zz) for x, y in P]
    a.loft([r(inset(Q, -.25), z - drop), r(inset(Q, -.25), z + h), r(I, z + h), r(I, z - drop), r(inset(Q, -.25), z - drop)], mat, cap=(0, 0))


def block(a, P, z0, z1, lean=0., wall='wall', roof='roof', rim=1.2, rimh=1.1, trim='paint2', plinth=1.8, ch=.2):
    """building volume: leaning walls, plinth, roof deck with a rim. Returns the roof outline"""
    Q = inset(P, lean) if lean else list(P); low = z0 < .5
    a.frus(P, Q, DEEP if low else z0, z1, wall, ch=ch)
    if plinth and low: a.frus(inset(P, -.9), inset(P, -.55), DEEP, plinth, 'conc2', ch=.15)
    if rim: parapet(a, Q, z1, rim, rimh, trim)
    if roof: a.prism(inset(Q, rim), .12, (0, 0, z1), ax='z', mat=roof)
    return Q


def side(P, Q, z0, z1, i):
    """frame on side i of a block (P below, Q above): x along the wall, y up, z outward; and the length of that side"""
    j = (i + 1) % len(P); p, q, r = (*P[i], z0), (*P[j], z0), (*Q[i], z1); up = [(Q[i][k] + Q[j][k]) / 2 + P[i][k] - (P[i][k] + P[j][k]) / 2 for k in (0, 1)]
    return Art.on(p, q, (*up, z1)), math.dist(P[i], P[j])


def windows(a, x0, x1, y, h, n, gap=.5, lit=.35, fr='paint2', mat='glowW', glass='glass', power=.5):
    """row of windows in a wall frame"""
    w = (x1 - x0) / n; a.box(x1 - x0 + .7, h + .8, .3, ((x0 + x1) / 2, y, 0), fr, hi=True)
    for i in range(n):
        x = x0 + (i + .5) * w; on = a.rng.random() < lit; a.box(w - gap, h, .4, (x, y, 0), mat if on else glass, hi=True)
        if on: a.light((x, y, 1.3), mat, power, .6)


def butt(a, x, w, h, d, top=.3, mat='paint', at=0., ch=.2):
    """sloped buttress in a wall frame, d deep at the foot"""
    a.hull([(x - w / 2, at, -.3), (x + w / 2, at, -.3), (x - w / 2, at, d), (x + w / 2, at, d), (x - w / 2, h, -.3), (x + w / 2, h, -.3), (x - w / 2 * .8, h, d * top), (x + w / 2 * .8, h, d * top)], mat, ch=ch)


def acunit(a, w, l, h, at, rot=(0, 0, 0), mat='paint2', fans=1, name=None):
    """roof fan box; with a name the blades become a turning part"""
    with a.at(*at, *rot):
        a.box(w, l, h, mat=mat, ch=min(.35, h * .15)); r = min(w / fans, l) * .4
        with a.hi():
            for s in (-1, 1): a.vent(w * .7, h * .6, 4, (0, s * l / 2, h * .5), 'dark', None, .3, rot=(90 if s < 0 else -90, 0, 0))
        for i in range(fans):
            x = (i + .5) * w / fans - w / 2; a.tube(r * 1.12, r * .94, .9, (x, 0, h), 'gun', seg=16); a.cyl(r * .95, .06, (x, 0, h + .04), 'black', seg=16)
            if name:
                with a.part(f'{name}{i or ""}', x, 0, h + .5): a.fan(r * .92, blades=6, h=.6, mat='steel')
            else: a.fan(r * .92, (x, 0, h + .4), 6, 'steel', hi=True, h=.4)


def chimney(a, r, h, at, mat='paint2', band='team', top='dark', glow=None, seg=14, bands=(.62,), flare=1.0):
    """stack with collars, a painted band and soot"""
    x, y, z = at
    a.lathe([(r * 1.35, z - .1), (r * 1.3, z + h * .05), (r * 1.02, z + h * .09), (r * .94 * flare, z + h * .93), (r * 1.12 * flare, z + h * .94), (r * 1.12 * flare, z + h), (r * .8 * flare, z + h), (r * .76 * flare, z + h * .9), (0, z + h * .9)], seg, (x, y, 0), mat=mat)
    for b in bands: a.tube(r * 1.03, r * .8, h * .09, (x, y, z + h * b), band, seg=seg)
    with a.hi():
        for k in (.2, .4, .82): a.tube(r * 1.07, r * .9, .35, (x, y, z + h * k), 'steel', seg=20)
        a.ladder(h * .8, r * .55, (x, y - r * 1.0, z + h * .08), r=.1)
    if glow: a.cyl(r * .78, .12, (x, y, z + h * .905), glow, seg=seg, hi=True); a.light((x, y, z + h * .98), glow, 1.0, r * .7); a.light((x, y - r * 1.4, z + h * 1.01), glow, .6, r * .5)
    a.soot((x, y, z + h), r * 3.4, .8)


def tank_up(a, r, h, at, mat='paint', band='team', dome=.35, seg=22, ribs=3, cap=None):
    """storage tank with a domed top"""
    x, y, z = at; d = r * dome
    a.lathe([(r * 1.05, z), (r * 1.05, z + 1.2), (r, z + 1.4), (r, z + h - d), (r * .92, z + h - d * .55), (r * .62, z + h - d * .12), (0, z + h)], seg, (x, y, 0), mat=mat)
    if band: a.tube(r * 1.025, r * .9, h * .14, (x, y, z + h * .52), band, seg=seg)
    with a.hi():
        for i in range(ribs): a.tube(r * 1.035, r * .9, .4, (x, y, z + (h - d) * (i + 1) / (ribs + 1)), 'steel', seg=28)
        a.cyl(r * .22, .8, (x, y, z + h - .5), cap or 'paint2', seg=12, ch=.15)


def catwalk(a, pts, w=2.0, mat='gun', rail='yellow', out=1):
    """grated walkway along the points with a handrail on its outer side"""
    for p, q in zip(pts, pts[1:]):
        A, B = Vector(p), Vector(q); d = (B - A); L = d.length
        with a.frame(Art.on(A, B, A + Vector((0, 0, 1)).cross(d))): a.box(L, w, .35, (L / 2, 0, -.35), mat); a.grate(L - .4, w - .5, (L / 2, 0, 0), max(3, int(L / 1.2)), 2, 'steel', .08, .1)
    a.rail([Vector(p) + (Vector(pts[-1]) - Vector(pts[0])).cross(UP).normalized() * w * .45 * out for p in pts], 2.2, .13, rail)


def sandbags(a, pts, rows=3, r=1.05, mat='cloth'):
    """curved wall of sandbags (one ridge in the game model, single bags in its texture)"""
    P = [Vector((*p[:2], 0)) for p in pts]; L = [0]
    for p, q in zip(P, P[1:]): L.append(L[-1] + (q - p).length)
    def on(d):
        for i in range(len(P) - 1):
            if d <= L[i + 1] or i == len(P) - 2: t = (d - L[i]) / max(1e-6, L[i + 1] - L[i]); return P[i].lerp(P[i + 1], t), (P[i + 1] - P[i]).normalized()
    ring = lambda p, d: [(p.x + d.y * s * k, p.y - d.x * s * k, z) for s, k, z in ((1, r * 1.35, DEEP * .5), (1, r * 1.3, rows * r * .8), (1, r * .7, rows * r * 1.12), (-1, r * .7, rows * r * 1.12), (-1, r * 1.3, rows * r * .8), (-1, r * 1.35, DEEP * .5))]
    a.loft([ring(*on(L[-1] * i / (len(P) * 2 - 2))) for i in range(len(P) * 2 - 1)], mat)
    n = max(2, int(L[-1] / (r * 2.4)))
    for k in range(rows):
        for i in range(n - k % 2):
            p, d = on(L[-1] * (i + .5 + .5 * (k % 2)) / n); a.sph(r, (p.x, p.y, r * .55 + k * r * 1.1), mat, 10, sc=(1.32, 1.36 - k * .12, .62), rot=(a.rng.uniform(-6, 6), a.rng.uniform(-6, 6), math.degrees(math.atan2(d.y, d.x)) + a.rng.uniform(-9, 9)), hi=True)


def flood(a, at, h=12, rot=0, mat='glowW', pole='gun', arm=2.4):
    """floodlight mast"""
    with a.at(*at, rz=rot):
        a.cyl(.8, 1.0, (0, 0, -.2), 'conc2', seg=8); a.pipe([(0, 0, 0), (0, 0, h)], .3, pole, n=6); a.box(1.2, 3.4, .5, (0, 0, h), pole)
        for y in (-1, 1): a.box(1.1, 1.3, 1.1, (.5, y, h + .3), 'dark', rot=(0, 30, 0), ch=.12); a.box(.14, 1.1, .9, (1.12, y, h + .1), mat, rot=(0, 30, 0), hi=True)
        a.light((2.4, 0, h), mat, .8, .8)


def container(a, l, at, rot=0, mat='paint', w=6.4, h=6.6):
    """shipping container with corrugated sides"""
    with a.at(*at, rz=rot):
        a.box(l, w, h, (0, 0, .2), mat, ch=.18)
        with a.hi():
            n = int(l / 1.1)
            for i in range(n):
                x = (i + .5) * l / n - l / 2
                for s in (-1, 1): a.box(.5, .18, h * .78, (x, s * w / 2, h * .14), mat)
                a.box(.5, w * .86, .14, (x, 0, h + .2), mat)
            for sx in (-1, 1):
                for sy in (-1, 1): a.box(.7, .7, h + .1, (sx * (l / 2 - .3), sy * (w / 2 - .3), .2), 'dark')


def bush_insul(a, at, h=5, r=.7):
    """ceramic insulator"""
    x, y, z = at; a.lathe([(r * 1.2, z), (r * 1.2, z + h * .12), (r * .6, z + h * .16), (r * .55, z + h * .92), (r * .3, z + h), (0, z + h)], 8, (x, y, 0), mat='paint3')
    with a.hi():
        for i in range(5): a.cyl(r * 1.15, .28, (x, y, z + h * (.22 + .14 * i)), 'paint3', seg=14, r2=r * .7)


def roller(a, name, x, y, z, w, h, mat='paint2', trim='haz', slats=7, glow=None):
    """roller door: hangs from its top edge (the game squeezes it upwards to open)"""
    with a.part(name, x, y, z):
        a.box(w, .8, h, (0, 0, -h), mat)
        with a.hi():
            for i in range(slats): a.box(w * .98, .35, h / slats * .62, (0, -.45, -h + h * (i + .19) / slats), mat, ch=.08)
            a.box(w * .98, .4, h / slats * .7, (0, -.5, -h + .1), trim)
            if glow: a.box(w * .5, .3, .5, (0, -.62, -h * .3), glow); a.light((0, -1.6, -h * .3), glow, .6, .7)


def pit(a, x, y, w, h, d=8, mat='black', floor='conc2'):
    """dark opening in a front wall (front at y), so an open door shows depth"""
    a.box(w, .3, h, (x, y, 0), mat); a.box(w * .8, .1, h * .12, (x, y - .16, h * .86), 'glowW', hi=True); a.light((x, y - 1.6, h * .8), 'glowW', .8, 1.4)


def ore(a, x, y, r, z, n=54, h=8.):
    """harvested crystal heaped up in a tank: leaning six-sided columns over dark slurry, tall in the middle, low and flat at the rim"""
    a.cyl(r, .3, (x, y, z), 'slurry', seg=28, cap=(0, 1))
    for i in range(n):
        k = math.sqrt((i + .5) / n); b = R(137.5 * i + a.rng.uniform(-16, 16)); q = r * .9 * k; s = (1.2 - .62 * k) * a.rng.uniform(.55, 1.3); w = r * a.rng.uniform(.055, .10); t = 6 + 40 * k * a.rng.uniform(.5, 1.2)
        with a.at(x + q * math.cos(b), y + q * math.sin(b), z - .8, ry=t * math.cos(b), rx=-t * math.sin(b), rz=40 * i): a.lathe([(w, 0), (w * 1.12, h * s * .74), (0, h * s)], 6, mat='crystal', smooth=5)
    for i in range(10): b = R(36 * i); a.light((x + r * .8 * math.cos(b), y + r * .8 * math.sin(b), z + 3), 'glowG', 1.2, 2)
