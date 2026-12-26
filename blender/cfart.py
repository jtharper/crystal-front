"""Crystal Front art kit: build a detailed model in Python, bake it in Cycles, write the game files.

  model script -> pieces (some only in the detailed version) -> UV atlas -> Cycles bakes -> models/NAME.glb + _c/_n/_e textures

Units: 1 Blender unit = 1 game unit. Blender +X = game forward, Blender -Y = game +z (front of buildings), Z up, ground at 0.
Colours are written as display values (0..1), the same numbers the game shows before lighting.

Game textures (row 0 of every image is v = 0, so the game loads them unflipped):
  NAME_c.webp  rgb = surface colour (dirt, wear and soft shadowing painted in), a = finish: 0 bare metal, .5 paint, 1 team paint
  NAME_n.jpg   rg = tangent-space normal, b = roughness
  NAME_e.webp  rgb = light given off by lamps (plus what they spill on nearby surfaces), a = the same for lamps in the team colour, half size
"""
import bpy, bmesh, json, math, os, random, struct, sys, time
from contextlib import contextmanager
import numpy as np
from mathutils import Euler, Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'models')
R = math.radians
UP = Vector((0, 0, 1))


def TM(at=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1)):
    """matrix from a position, a rotation in degrees and a scale"""
    if not hasattr(sc, '__len__'): sc = (sc, sc, sc)
    return Matrix.LocRotScale(Vector(at), Euler([R(a) for a in rot], 'XYZ'), Vector(sc))


def poly(n, r, a0=0, cx=0, cy=0, sy=1):
    """regular polygon points"""
    return [(cx + r * math.cos(R(a0) + 2 * math.pi * i / n), cy + r * sy * math.sin(R(a0) + 2 * math.pi * i / n)) for i in range(n)]


def rrect(w, l, c, n=1):
    """rectangle w x l with cut (n=1) or rounded corners"""
    x, y = w / 2, l / 2
    out = []
    for cx, cy, a in ((x - c, y - c, 0), (-x + c, y - c, 90), (-x + c, -y + c, 180), (x - c, -y + c, 270)):
        for i in range(n + 1):
            t = R(a + 90 * i / n)
            out.append((cx + c * math.cos(t), cy + c * math.sin(t)))
    return out


def lerp(a, b, t): return a + (b - a) * t


class Piece:
    __slots__ = ('v', 'f', 'uv', 'ch', 'mat', 'part', 'hi', 'lo', 'inst', 'dens', 'smooth', 'rnd', 'cull')


class Art:
    def __init__(s, name, size=1024, seed=None, ex=.5, smooth=38, zdust=7., occ=True):
        s.name, s.size, s.ex, s.smooth, s.zdust = name, size, ex, smooth, zdust
        s.rng = random.Random(seed if seed is not None else sum(ord(c) * (i + 3) for i, c in enumerate(name)))
        s.M = Matrix()
        s.I = [Matrix()]
        s.cur = 'body'
        s._hi = s._lo = False
        s._d = 1.
        s.pieces, s.parts, s.points, s.lights, s.soots, s.occ = [], {'body': Vector()}, {}, [], [], []
        s.fac = 'v'
        s.wire = None

    # ---------- where the next pieces go ----------
    @contextmanager
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, sc=1):
        old = s.M; s.M = old @ TM((x, y, z), (rx, ry, rz), sc)
        try: yield s
        finally: s.M = old

    @contextmanager
    def frame(s, m):
        old = s.M; s.M = old @ m
        try: yield s
        finally: s.M = old

    @contextmanager
    def inst(s, mats, world=False):
        old = s.I
        if not world:
            mi = s.M.inverted(); mats = [s.M @ m @ mi for m in mats]
        s.I = [a @ b for a in old for b in mats]
        try: yield s
        finally: s.I = old

    def sym(s): return s.inst([Matrix(), Matrix.Diagonal((1, -1, 1, 1))])          # left/right copy
    def symx(s): return s.inst([Matrix(), Matrix.Diagonal((-1, 1, 1, 1))])         # front/back copy
    def sym4(s): return s.inst([Matrix.Diagonal((a, b, 1, 1)) for a in (1, -1) for b in (1, -1)])
    def rep(s, offs): return s.inst([Matrix.Translation(Vector(o)) for o in offs])
    def polar(s, n, a0=0, span=360): return s.inst([Matrix.Rotation(R(a0 + span * i / n), 4, 'Z') for i in range(n)])

    @contextmanager
    def hi(s, on=True):
        """pieces that exist only in the detailed version; the game model gets them through its textures"""
        old = s._hi; s._hi = on
        try: yield s
        finally: s._hi = old

    @contextmanager
    def dens(s, k):
        """texture sharpness of the pieces made inside (1 = normal)"""
        old = s._d; s._d = old * k
        try: yield s
        finally: s._d = old

    @contextmanager
    def part(s, name, x=0, y=0, z=0, **kw):
        """a named moving part; its pivot is the local origin inside the block"""
        old, oM = s.cur, s.M
        s.cur = name; s.M = oM @ TM((x, y, z), (kw.get('rx', 0), kw.get('ry', 0), kw.get('rz', 0)))
        s.parts.setdefault(name, s.M.translation.copy())
        try: yield s
        finally: s.cur, s.M = old, oM

    def point(s, name, at): s.points[name] = s.M @ Vector(at)
    def light(s, at, col, power=1., r=1.): s.lights += [((m @ s.M) @ Vector(at), col, power, r, s.cur) for m in s.I]
    def soot(s, at, r, k=.7, col=(.05, .045, .04)): s.soots += [((m @ s.M) @ Vector(at), r, k, col) for m in s.I]
    def shade(s, r, h, at): s.occ.append((r, h, s.M @ Vector(at)))   # invisible cylinder that only casts soft shadow (e.g. under a turret)

    # ---------- adding geometry ----------
    def add(s, v, f, mat='paint', uv=None, ch=None, m=None, dens=1., hi=None, lo=False, smooth=None, cull=True):
        """v: points, f: faces as index lists, uv: per face list of (u,v) in units, ch: chart number per face"""
        M = s.M @ m if m is not None else s.M
        v = np.asarray([M @ Vector(p) for p in v], dtype=np.float64)
        f = [tuple(q) for q in f]
        if M.determinant() < 0:
            f = [q[::-1] for q in f]
            if uv: uv = [q[::-1] for q in uv]
        p = Piece()
        p.v, p.f, p.uv, p.ch, p.mat, p.part = v, f, uv, ch, mat, s.cur
        p.hi, p.lo, p.inst, p.dens = (s._hi if hi is None else hi), lo, list(s.I), s._d * dens
        p.smooth, p.rnd, p.cull = smooth, s.rng.random(), cull
        s.pieces.append(p)
        return p

    def addbm(s, bm, mat, ch=0, seg=1, **kw):
        bm.normal_update()
        if ch:
            es = [e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > R(18)]
            bmesh.ops.bevel(bm, geom=es, offset=ch, offset_type='OFFSET', segments=seg, profile=.5, affect='EDGES', clamp_overlap=True)
        bm.verts.index_update()
        r = s.add([v.co.copy() for v in bm.verts], [[v.index for v in f.verts] for f in bm.faces], mat, **kw)
        bm.free()
        return r

    # ---------- shapes. `at` is the middle of the bottom face unless noted; rot in degrees ----------
    def box(s, x, y, z, at=(0, 0, 0), mat='paint', ch=0, tp=(1, 1), sh=(0, 0), rot=(0, 0, 0), seg=1, **kw):
        """tp: size of the top relative to the bottom, sh: how far the top is shifted"""
        bm = bmesh.new()
        X, Y = x / 2, y / 2
        a = [bm.verts.new(p) for p in ((-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0))]
        b = [bm.verts.new((px * tp[0] + sh[0], py * tp[1] + sh[1], z)) for px, py in ((-X, -Y), (X, -Y), (X, Y), (-X, Y))]
        bm.faces.new(a[::-1]); bm.faces.new(b)
        for i in range(4): bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
        return s.addbm(bm, mat, ch, seg, m=TM(at, rot), **kw)

    def cbox(s, x, y, z, at=(0, 0, 0), mat='paint', **kw):
        """box placed by its centre"""
        rot = kw.pop('rot', (0, 0, 0)); m = TM(at, rot) @ TM((0, 0, -z / 2))
        with s.frame(m): return s.box(x, y, z, mat=mat, **kw)

    def prism(s, pts, w, at=(0, 0, 0), ax='y', mat='paint', ch=0, rot=(0, 0, 0), tp=1., seg=1, **kw):
        """polygon extruded: ax 'y' = (x,z) side profile, w wide, centred; 'x' = (y,z) front profile; 'z' = (x,y) plan, w tall from the bottom.
        tp scales the far end (z only)"""
        bm = bmesh.new()
        def P(p, t):
            if ax == 'y': return (p[0], w * (t - .5), p[1])
            if ax == 'x': return (w * (t - .5), p[0], p[1])
            k = tp if t else 1
            return (p[0] * k, p[1] * k, w * t)
        a, b = [bm.verts.new(P(p, 0)) for p in pts], [bm.verts.new(P(p, 1)) for p in pts]
        n = len(pts)
        fs = [bm.faces.new(a[::-1]), bm.faces.new(b)] + [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        return s.addbm(bm, mat, ch, seg, m=TM(at, rot), **kw)

    def hull(s, pts, mat='paint', ch=0, seg=1, at=(0, 0, 0), rot=(0, 0, 0), **kw):
        """convex shape around a set of points"""
        bm = bmesh.new()
        for p in pts: bm.verts.new(p)
        r = bmesh.ops.convex_hull(bm, input=bm.verts[:])
        dead = list({g for g in r['geom_interior'] + r['geom_unused'] if isinstance(g, bmesh.types.BMVert)})
        if dead: bmesh.ops.delete(bm, geom=dead, context='VERTS')
        bmesh.ops.dissolve_limit(bm, angle_limit=R(1.5), verts=bm.verts[:], edges=bm.edges[:])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return s.addbm(bm, mat, ch, seg, m=TM(at, rot), **kw)

    def frus(s, lo, hi, z0, z1, mat='paint', ch=0, **kw):
        """solid between two polygons with the same number of points, at heights z0 and z1"""
        bm = bmesh.new(); n = len(lo)
        a, b = [bm.verts.new((*p[:2], z0)) for p in lo], [bm.verts.new((*p[:2], z1)) for p in hi]
        fs = [bm.faces.new(a[::-1]), bm.faces.new(b)] + [bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i])) for i in range(n)]
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        rot, at = kw.pop('rot', (0, 0, 0)), kw.pop('at', (0, 0, 0))
        return s.addbm(bm, mat, ch, m=TM(at, rot), **kw)

    def loft(s, rings, mat='paint', cap=(1, 1), at=(0, 0, 0), rot=(0, 0, 0), sub=0, closed=True, **kw):
        """skin through a list of point rings (same count each); sub = smoothing subdivisions"""
        n, k = len(rings[0]), len(rings)
        v = [Vector(p) for r in rings for p in r]
        f, m = [], n if closed else n - 1
        for i in range(k - 1):
            for j in range(m):
                q = (j + 1) % n
                f.append((i * n + j, i * n + q, (i + 1) * n + q, (i + 1) * n + j))
        if cap[0]: f.append(tuple(range(n))[::-1])
        if cap[1]: f.append(tuple((k - 1) * n + j for j in range(n)))
        bm = bmesh.new(); bv = [bm.verts.new(p) for p in v]
        for q in f:
            try: bm.faces.new([bv[i] for i in q])
            except ValueError: pass
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-4)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        if sub:
            me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(o)
            md = o.modifiers.new('s', 'SUBSURF'); md.levels = md.render_levels = sub
            dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg).to_mesh()
            bm = bmesh.new(); bm.from_mesh(ev); bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
        return s.addbm(bm, mat, 0, m=TM(at, rot), **kw)

    def lathe(s, prof, seg=16, at=(0, 0, 0), rot=(0, 0, 0), mat='paint', a0=0., a1=360., sy=1., phase=None, **kw):
        """profile [(radius, z)] turned around z. Side strips and flat rings get their own texture charts"""
        full = abs(a1 - a0) > 359.9
        n = seg if full else seg + 1
        ph = R(a0 + (phase if phase is not None else (180 / seg if full else 0)))
        ang = [ph + R(a1 - a0) * i / seg for i in range(seg + 1)]
        v, idx = [], []
        for r, z in prof:
            if r < 1e-6: idx.append([len(v)] * (seg + 1)); v.append((0, 0, z)); continue
            row = []
            for i in range(n): row.append(len(v)); v.append((r * math.cos(ang[i]), r * sy * math.sin(ang[i]), z))
            if full: row.append(row[0])
            idx.append(row)
        f, uv, ch, c, L = [], [], [], 0, 0.
        prev = None
        for k in range(len(prof) - 1):
            (r0, z0), (r1, z1) = prof[k], prof[k + 1]
            d = math.hypot(r1 - r0, z1 - z0)
            if d < 1e-6: continue
            flat = abs(z1 - z0) < .6 * abs(r1 - r0) or min(r0, r1) < 1e-6
            dirn = math.atan2(z1 - z0, r1 - r0)
            if prev is not None and (flat or prev[0] or abs(dirn - prev[1]) > R(50)): c += 1; L = 0.
            prev = (flat, dirn)
            rm = max(r0, r1) if not flat else 0
            for i in range(seg):
                a, b, e, g = idx[k][i], idx[k][i + 1], idx[k + 1][i + 1], idx[k + 1][i]
                q = [a, b, e, g]
                if flat: t = [(v[j][0], v[j][1]) for j in q]
                else:
                    u0, u1 = rm * R(a1 - a0) * i / seg, rm * R(a1 - a0) * (i + 1) / seg
                    t = [(u0, L), (u1, L), (u1, L + d), (u0, L + d)]
                qq, tt = [], []
                for j, w in zip(q, t):
                    if j not in qq: qq.append(j); tt.append(w)
                if len(qq) > 2: f.append(qq); uv.append(tt); ch.append(c)
            L += d
        return s.add(v, f, mat, uv=uv, ch=ch, m=TM(at, rot), **kw)

    def cyl(s, r, h, at=(0, 0, 0), mat='paint', seg=None, r2=None, ch=0, rot=(0, 0, 0), cap=(1, 1), **kw):
        """upright cylinder or cone standing at `at`"""
        r2 = r if r2 is None else r2
        seg = seg or (8 if r < .6 else 12 if r < 2 else 18 if r < 5 else 24 if r < 10 else 32)
        c = min(ch, h * .45, r * .9)
        p = ([(0, 0)] if cap[0] else []) + ([(r - c, 0), (r, c)] if c else [(r, 0)]) + ([(r2, h - c), (r2 - c, h)] if c else [(r2, h)]) + ([(0, h)] if cap[1] else [])
        return s.lathe(p, seg, at, rot, mat, **kw)

    def cx(s, r, h, at=(0, 0, 0), mat='paint', **kw):
        """cylinder along x, placed by its centre"""
        with s.at(*at, ry=90): return s.cyl(r, h, (0, 0, -h / 2), mat, **kw)

    def cy(s, r, h, at=(0, 0, 0), mat='paint', **kw):
        """cylinder along y, placed by its centre"""
        with s.at(*at, rx=90): return s.cyl(r, h, (0, 0, -h / 2), mat, **kw)

    def tube(s, r, ri, h, at=(0, 0, 0), mat='paint', seg=None, ch=0, rot=(0, 0, 0), **kw):
        """ring / pipe with a hole, standing at `at`"""
        seg = seg or (12 if r < 2 else 18 if r < 5 else 24 if r < 10 else 32)
        c = ch
        p = [(ri, 0), (r - c, 0), (r, c), (r, h - c), (r - c, h), (ri, h), (ri, 0)] if c else [(ri, 0), (r, 0), (r, h), (ri, h), (ri, 0)]
        return s.lathe(p, seg, at, rot, mat, **kw)

    def sph(s, r, at=(0, 0, 0), mat='paint', seg=16, rows=None, sc=(1, 1, 1), half=False, rot=(0, 0, 0), **kw):
        rows = rows or max(4, seg // 2)
        a0, a1 = (0 if half else -90), 90
        p = [(r * math.cos(R(lerp(a0, a1, i / rows))), r * math.sin(R(lerp(a0, a1, i / rows)))) for i in range(rows + 1)]
        p[-1] = (0, r)
        if not half: p[0] = (0, -r)
        v, f = [], []
        for i, (q, z) in enumerate(p):
            for j in range(seg): v.append((q * math.cos(2 * math.pi * j / seg), q * math.sin(2 * math.pi * j / seg), z))
        for i in range(rows):
            for j in range(seg):
                a, b, c, d = i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j
                f.append((a, b, c, d))
        bm = bmesh.new(); bv = [bm.verts.new(q) for q in v]
        for q in f: bm.faces.new([bv[i] for i in q])
        bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        return s.addbm(bm, mat, 0, m=TM(at, rot, sc), smooth=kw.pop('smooth', 80), **kw)

    def torus(s, R0, r, at=(0, 0, 0), mat='steel', seg=24, n=8, rot=(0, 0, 0), a0=0., a1=360., **kw):
        full = abs(a1 - a0) > 359.9
        pts = [(R0 * math.cos(R(lerp(a0, a1, i / seg))), R0 * math.sin(R(lerp(a0, a1, i / seg))), 0) for i in range(seg if full else seg + 1)]
        with s.frame(TM(at, rot)): return s.pipe(pts, r, mat, n=n, closed=full, bend=0, **kw)

    def pipe(s, pts, r, mat='steel', n=8, bend=0., bseg=3, closed=False, cap=True, r2=None, flat=1., **kw):
        """round bar through the points; bend = corner radius; r2 = radius at the far end; flat squashes the section"""
        P = [Vector(p) for p in pts]
        if bend and not closed:
            q = [P[0]]
            for i in range(1, len(P) - 1):
                a, b, c = P[i - 1], P[i], P[i + 1]
                d = min(bend, (a - b).length * .48, (c - b).length * .48)
                p0, p1 = b + (a - b).normalized() * d, b + (c - b).normalized() * d
                for k in range(bseg + 1):
                    t = k / bseg; q.append(p0 * (1 - t) ** 2 + b * 2 * t * (1 - t) + p1 * t * t)
            q.append(P[-1]); P = q
        m = len(P); v, f, uv, ch = [], [], [], []
        T = [((P[(i + 1) % m] - P[i - 1]) if closed else (P[min(i + 1, m - 1)] - P[max(i - 1, 0)])).normalized() for i in range(m)]
        up = UP if abs(T[0].z) < .9 else Vector((1, 0, 0))
        nrm = (up - T[0] * up.dot(T[0])).normalized()
        for i in range(m):
            nrm = (nrm - T[i] * nrm.dot(T[i])).normalized(); bi = T[i].cross(nrm)
            rr = r if r2 is None else lerp(r, r2, i / (m - 1))
            for j in range(n):
                a = 2 * math.pi * (j + .5) / n; v.append(P[i] + (nrm * math.sin(a) * flat + bi * math.cos(a)) * rr)
        L = 0.
        for i in range(m if closed else m - 1):
            i2 = (i + 1) % m; d = (P[i2] - P[i]).length
            for j in range(n):
                j2 = (j + 1) % n
                f.append((i * n + j, i * n + j2, i2 * n + j2, i2 * n + j))
                u0, u1 = 2 * math.pi * r * j / n, 2 * math.pi * r * (j + 1) / n
                uv.append([(u0, L), (u1, L), (u1, L + d), (u0, L + d)]); ch.append(0)
            L += d
        if cap and not closed:
            for base, rev, c in ((0, True, 1), ((m - 1) * n, False, 2)):
                q = [base + j for j in range(n)]; t = [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n)) for j in range(n)]
                if rev: q, t = q[::-1], t[::-1]
                f.append(q); uv.append(t); ch.append(c)
        # keep outward normals
        c = sum((Vector(v[k]) for k in range(n)), Vector()) / n
        q = f[0]; nn = (Vector(v[q[1]]) - Vector(v[q[0]])).cross(Vector(v[q[2]]) - Vector(v[q[0]]))
        if nn.dot(sum((Vector(v[k]) for k in q), Vector()) / 4 - (P[0] + P[1 % m]) / 2) < 0:
            f = [tuple(x[::-1]) for x in f]; uv = [x[::-1] for x in uv]
        return s.add(v, f, mat, uv=uv, ch=ch, smooth=kw.pop('smooth', 50), **kw)

    def plate(s, pts, th, mat='paint', ch=0, **kw):
        """flat polygon given by 3D points, th thick outward along its normal"""
        P = [Vector(p) for p in pts]; n = Vector()
        for i in range(len(P)): n += P[i].cross(P[(i + 1) % len(P)])
        n.normalize(); bm = bmesh.new(); k = len(P)
        a, b = [bm.verts.new(p) for p in P], [bm.verts.new(p + n * th) for p in P]
        fs = [bm.faces.new(a[::-1]), bm.faces.new(b)] + [bm.faces.new((a[i], a[(i + 1) % k], b[(i + 1) % k], b[i])) for i in range(k)]
        bmesh.ops.recalc_face_normals(bm, faces=fs)
        return s.addbm(bm, mat, ch, **kw)

    @staticmethod
    def on(p0, px, py):
        """frame lying on a surface: origin p0, x toward px, y toward py, z = outward"""
        o, x = Vector(p0), (Vector(px) - Vector(p0)).normalized()
        z = x.cross(Vector(py) - o).normalized(); y = z.cross(x)
        return Matrix(((x.x, y.x, z.x, o.x), (x.y, y.y, z.y, o.y), (x.z, y.z, z.z, o.z), (0, 0, 0, 1)))

    # ---------- small details, mostly for the detailed version only ----------
    def bolts(s, pts, r=.2, h=.12, mat='steel'):
        for p in pts: s.cyl(r, h, (*p[:2], p[2] if len(p) > 2 else 0), mat, seg=6, hi=True)

    def boltline(s, a, b, n, r=.2, h=.12, mat='steel'):
        s.bolts([[lerp(a[k], b[k], i / max(1, n - 1)) for k in range(3)] for i in range(n)], r, h, mat)

    def boltrect(s, w, l, at=(0, 0, 0), nx=2, ny=2, r=.18, h=.12, mat='steel'):
        pts = set()
        for i in range(nx): pts |= {(round(lerp(-w / 2, w / 2, i / (nx - 1)), 3), y) for y in (-l / 2, l / 2)}
        for i in range(ny): pts |= {(x, round(lerp(-l / 2, l / 2, i / (ny - 1)), 3)) for x in (-w / 2, w / 2)}
        s.bolts([(at[0] + x, at[1] + y, at[2]) for x, y in sorted(pts)], r, h, mat)

    def panel(s, w, l, at=(0, 0, 0), h=.2, mat='paint', c=.35, bolt=.0, hi=True, rot=(0, 0, 0), **kw):
        """thin raised plate with cut corners; bolt > 0 adds bolts of that size in the corners"""
        with s.frame(TM(at, rot)):
            s.prism(rrect(w, l, min(c, w * .3, l * .3)), h, ax='z', mat=mat, tp=1, hi=hi, **kw)
            if bolt: s.bolts([(x * (w / 2 - bolt * 2.2), y * (l / 2 - bolt * 2.2), h) for x in (-1, 1) for y in (-1, 1)], bolt)

    def recess(s, w, l, at=(0, 0, 0), d=.25, mat='paint', in_='dark', b=.35, rot=(0, 0, 0)):
        """raised frame around a dark sunken field"""
        with s.frame(TM(at, rot)), s.hi():
            for x, y, ww, ll in ((0, l / 2 - b / 2, w, b), (0, -l / 2 + b / 2, w, b), (w / 2 - b / 2, 0, b, l - 2 * b), (-w / 2 + b / 2, 0, b, l - 2 * b)): s.box(ww, ll, d, (x, y, 0), mat)
            s.box(w - 2 * b, l - 2 * b, .04, mat=in_)

    def vent(s, w, l, n=5, at=(0, 0, 0), mat='dark', fr='paint2', d=.35, b=.3, rot=(0, 0, 0), ang=35, along='x'):
        """louvred grille: slats run along x"""
        with s.frame(TM(at, rot) @ (TM(rot=(0, 0, 90)) if along == 'y' else Matrix())), s.hi():
            if along == 'y': w, l = l, w
            if fr:
                for x, y, ww, ll in ((0, l / 2 - b / 2, w, b), (0, -l / 2 + b / 2, w, b), (w / 2 - b / 2, 0, b, l - 2 * b), (-w / 2 + b / 2, 0, b, l - 2 * b)): s.box(ww, ll, d, (x, y, 0), fr)
            s.box(w - 2 * b, l - 2 * b, .03, mat='black')
            for i in range(n):
                y = -l / 2 + b + (l - 2 * b) * (i + .5) / n
                s.cbox(w - 2 * b, (l - 2 * b) / n * .8, .1, (0, y, d * .5), mat, rot=(ang, 0, 0))

    def grate(s, w, l, at=(0, 0, 0), nx=6, ny=4, mat='steel', d=.25, t=.14, rot=(0, 0, 0)):
        with s.frame(TM(at, rot)), s.hi():
            s.box(w, l, .03, mat='black')
            for i in range(nx + 1): s.box(t, l, d, (lerp(-w / 2, w / 2, i / nx), 0, 0), mat)
            for i in range(ny + 1): s.box(w, t, d * .8, (0, lerp(-l / 2, l / 2, i / ny), 0), mat)

    def hatch(s, r, at=(0, 0, 0), mat='paint', h=.35, seg=14, rot=(0, 0, 0), hi=True, lid=None):
        """round hatch with hinge, handle and bolts"""
        with s.frame(TM(at, rot)):
            s.cyl(r, h * .5, mat='dark', seg=seg, hi=hi); s.cyl(r * .88, h, mat=lid or mat, seg=seg, ch=min(.15, r * .1), hi=hi)
            with s.hi():
                s.pipe([(-r * .35, -r * .25, h), (-r * .35, -r * .25, h + r * .16), (-r * .35, r * .25, h + r * .16), (-r * .35, r * .25, h)], r * .06, 'steel', n=6)
                s.box(r * .3, r * .7, h * .8, (r * .92, 0, 0), 'dark')
                for a in range(6): s.cyl(r * .07, h + .06, (r * .68 * math.cos(R(a * 60 + 30)), r * .68 * math.sin(R(a * 60 + 30)), 0), 'steel', seg=6)

    def door(s, w, h, at=(0, 0, 0), rot=(0, 0, 0), mat='paint2', hi=True):
        """service door standing on a wall: local x = across, z = up, -y = outward"""
        with s.frame(TM(at, rot)), s.hi(hi):
            s.box(w + .7, .35, h + .4, (0, 0, 0), 'dark'); s.box(w, .6, h, (0, 0, 0), mat, ch=.12)
            s.box(w * .5, .7, h * .14, (0, 0, h * .7), 'black'); s.cyl(.14, .3, (w * .34, -.3, h * .45), 'steel', rot=(90, 0, 0), seg=6)
            for z in (.18, .82): s.box(w * .16, .8, h * .05, (-w * .42, 0, h * z), 'steel')

    def ladder(s, h, w=1.6, at=(0, 0, 0), rot=(0, 0, 0), n=None, r=.13, mat='steel', hi=True):
        """ladder against a wall: stands on z = 0, -y outward"""
        with s.frame(TM(at, rot)), s.hi(hi):
            for x in (-w / 2, w / 2): s.pipe([(x, 0, 0), (x, -.5, 0), (x, -.5, h), (x, 0, h)], r, mat, n=6)
            n = n or max(2, int(h / 1.1))
            for i in range(n): s.cx(r * .8, w, (0, -.5, h * (i + .6) / n), mat, seg=6)

    def rail(s, pts, h=2., r=.13, mat='yellow', posts=True, hi=True, mid=True):
        """handrail along the points (at floor height)"""
        with s.hi(hi):
            P = [Vector(p) for p in pts]
            s.pipe([p + UP * h for p in P], r, mat, n=6)
            if mid: s.pipe([p + UP * h * .55 for p in P], r * .8, mat, n=6)
            if posts:
                for a, b in zip(P, P[1:]):
                    k = max(1, int((b - a).length / 3.2))
                    for i in range(k + 1): q = a.lerp(b, i / k); s.pipe([q, q + UP * h], r, mat, n=6)

    def lamp(s, r=.5, at=(0, 0, 0), rot=(0, 0, 0), mat='glowW', body='dark', d=.5, power=1., hi=False):
        """round lamp facing local +z"""
        with s.frame(TM(at, rot)):
            s.cyl(r * 1.25, d, mat=body, seg=10, hi=hi); s.cyl(r, .1, (0, 0, d), mat, seg=10, hi=True)
            s.light((0, 0, d + r), mat, power, r)

    def strip(s, w, l, at=(0, 0, 0), h=.12, mat='glowT', rot=(0, 0, 0), power=1., fr=None, hi=True):
        """flat light bar facing local +z"""
        with s.frame(TM(at, rot)):
            if fr: s.box(w + .4, l + .4, h * .6, mat=fr, hi=hi)
            s.box(w, l, h, mat=mat, hi=hi)
            n = max(1, int(max(w, l) / 3))
            for i in range(n):
                t = (i + .5) / n - .5; s.light((w * t if w > l else 0, l * t if l >= w else 0, h + .4), mat, power * min(1.5, max(w, l) / n * .5), min(w, l) / 2 + .3)

    def text(s, txt, size, at=(0, 0, 0), rot=(0, 0, 0), mat='white', align='CENTER', th=.02):
        """painted lettering lying in the local xy plane"""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = txt; cu.size = size; cu.align_x = align; cu.align_y = 'CENTER'; cu.resolution_u = 2
        fp = font_path()
        if fp: cu.font = bpy.data.fonts.load(fp, check_existing=True)
        o = bpy.data.objects.new('t', cu); bpy.context.collection.objects.link(o)
        me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        v, f = [tuple(q.co) for q in me.vertices], [tuple(p.vertices) for p in me.polygons]
        v = [(x, y, th) for x, y, z in v]
        bpy.data.objects.remove(o)
        f = [q if (Vector(v[q[1]]) - Vector(v[q[0]])).cross(Vector(v[q[2]]) - Vector(v[q[0]])).z > 0 else q[::-1] for q in f if len(q) > 2]
        return s.add(v, f, mat, m=TM(at, rot), hi=True)

    def shape(s, pts, at=(0, 0, 0), rot=(0, 0, 0), mat='white', th=.02):
        """painted flat polygon in the local xy plane"""
        a = sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts)))
        if a < 0: pts = pts[::-1]
        bm = bmesh.new(); vs = [bm.verts.new((x, y, th)) for x, y in pts]; f = bm.faces.new(vs)
        bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='BEAUTY'); bm.normal_update()
        return s.addbm(bm, mat, 0, m=TM(at, rot), hi=True)

    def stripe(s, w, l, at=(0, 0, 0), rot=(0, 0, 0), mat='team', th=.02): return s.shape([(-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2)], at, rot, mat, th)

    def chevron(s, w, l, at=(0, 0, 0), rot=(0, 0, 0), mat='white', th=.02, t=.4):
        """arrow head pointing to local +x"""
        return s.shape([(l / 2, 0), (l / 2 - l * .5, w / 2), (-l / 2, w / 2), (l * (.5 - t), 0), (-l / 2, -w / 2), (0, -w / 2)], at, rot, mat, th)

    def emblem(s, r, at=(0, 0, 0), rot=(0, 0, 0), fac=None, mat='team', bg='black', disc=True, th=.03):
        """the faction's own badge as paint, up = local +y"""
        fac = fac or s.fac
        with s.frame(TM(at, rot, (r, r, 1))):
            if disc:
                s.shape(poly(28, 1), mat=mat, th=th); s.shape(poly(28, .93), mat=bg, th=th + .012)
            z = th + .024
            if fac == 'v':
                for sx in (-1, 1):
                    for i in range(3):
                        y = .3 - i * .16
                        s.shape([(sx * .28, y), (sx * (.78 - i * .1), y + .2 - i * .04), (sx * (.72 - i * .1), y + .06 - i * .04), (sx * .28, y - .11)], mat=mat, th=z)
                s.shape([(-.33, .52), (.33, .52), (.33, -.04), (.26, -.32), (.12, -.54), (0, -.64), (-.12, -.54), (-.26, -.32), (-.33, -.04)], mat=mat, th=z)
                for y in (.02, -.22): s.shape([(-.23, y - .12), (0, y + .08), (.23, y - .12), (.17, y - .18), (0, y - .02), (-.17, y - .18)], mat=bg, th=z + .012)
                s.shape([((.045 if i % 2 else .11) * math.cos(i * math.pi / 5 + math.pi / 2), .3 + (.045 if i % 2 else .11) * math.sin(i * math.pi / 5 + math.pi / 2)) for i in range(10)], mat=bg, th=z + .012)
            elif fac == 's':
                s.shape([((.5 if i % 2 else .78) * math.cos(i * math.pi / 10 + math.pi / 2), (.5 if i % 2 else .78) * math.sin(i * math.pi / 10 + math.pi / 2)) for i in range(20)], mat=mat, th=z)
                s.shape(poly(20, .36), mat=bg, th=z + .012); s.shape([(0, .31), (.11, .02), (0, -.31), (-.11, .02)][::-1], mat=mat, th=z + .024)
            else:
                a, b = poly(6, .72, 30), poly(6, .6, 30)
                for i in range(6): j = (i + 1) % 6; s.shape([a[i], a[j], b[j], b[i]], mat=mat, th=z)
                for x, y in poly(6, .66, 30): s.shape(poly(10, .08, 0, x, y), mat=mat, th=z + .01)
                for sg in (1, -1):
                    pt = [(sg * .22 * math.sin((t + .44) * math.pi * 2.27), t) for t in [-.44 + .055 * i for i in range(17)]]
                    for (x0, y0), (x1, y1) in zip(pt, pt[1:]): s.shape([(x0 - .04, y0), (x0 + .04, y0), (x1 + .04, y1), (x1 - .04, y1)], mat=mat, th=z + .01)
                for i in range(7):
                    t = -.36 + i * .12; x = abs(.22 * math.sin((t + .44) * math.pi * 2.27)); s.shape([(-x, t - .015), (x, t - .015), (x, t + .015), (-x, t + .015)], mat=mat, th=z) if x > .03 else None

    def haz(s, w, l, at=(0, 0, 0), rot=(0, 0, 0), h=.06, hi=True): return s.box(w, l, h, at, 'haz', rot=rot, hi=hi)

    # ---------- running gear ----------
    def wheel(s, r, w, at=(0, 0, 0), hub='paint2', tyre='rubber', seg=18, lug=True, rim=.62, side=1):
        """road wheel, axle along y, outer face toward side*y"""
        with s.at(*at, rx=-90 * side):
            c = w * .16
            s.lathe([(r * rim, -w / 2), (r - c, -w / 2), (r, -w / 2 + c), (r, w / 2 - c), (r - c, w / 2), (r * rim, w / 2), (r * rim * .96, w * .3), (0, w * .3)], seg, mat=tyre if tyre else hub, smooth=50)
            with s.hi():
                s.cyl(r * rim * .97, .08, (0, 0, w * .3), hub, seg=20); s.cyl(r * rim * .4, w * .2, (0, 0, w * .3), hub, seg=14, ch=.1); s.cyl(r * rim * .18, w * .28, (0, 0, w * .3), 'steel', seg=10)
                for a in poly(8, r * rim * .66): s.cyl(r * .07, .22, (*a, w * .3), 'steel', seg=6)
                if lug and tyre == 'rubber':
                    n = max(14, int(r * 7))
                    with s.polar(n): s.cbox(r * .16, w * .46, r * .24, (r * .99, 0, w * .23), tyre, rot=(28, 0, 0)); s.cbox(r * .16, w * .46, r * .24, (r * .99, 0, -w * .23), tyre, rot=(-28, 0, 0))

    def track(s, wheels, w, y, th=.8, pad=1.5, mat='track', horn=True, seg=10, hub='paint2', inner=True, n=None):
        """a track belt around wheels [(x, z, r)], in driving order starting anywhere (belt is their outer hull), centred on y"""
        pts = []
        for x, z, r in wheels:
            for k in range(28): a = 2 * math.pi * k / 28; pts.append((x + r * math.cos(a), z + r * math.sin(a)))
        H = hull2d(pts)
        P, L = resample(H, None)
        cnt = n or max(12, int(round(L / 2.6)))
        ring, _ = resample(H, cnt * 1)
        N = len(ring)
        nr = []
        for i in range(N):
            t = Vector((ring[(i + 1) % N][0] - ring[i - 1][0], ring[(i + 1) % N][1] - ring[i - 1][1])).normalized(); nr.append((t.y, -t.x))
        v, f, uv, ch = [], [], [], []
        for (x, z), (a, b) in zip(ring, nr):
            for d, yy in ((0, -w / 2), (0, w / 2), (th, w / 2), (th, -w / 2)): v.append((x + a * d, y + yy, z + b * d))
        acc = 0.
        for i in range(N):
            j = (i + 1) % N; d = math.dist(ring[i], ring[j])
            for k, (c, ww) in enumerate(((3, w), (0, th), (1, w), (2, th))):
                k0 = (3, 0, 1, 2)[k]; k1 = (2, 3, 0, 1)[k]
                f.append((i * 4 + k0, i * 4 + k1, j * 4 + k1, j * 4 + k0)); uv.append([(0, acc), (ww, acc), (ww, acc + d), (0, acc + d)]); ch.append(k)
            acc += d
        nn = (Vector(v[f[0][1]]) - Vector(v[f[0][0]])).cross(Vector(v[f[0][2]]) - Vector(v[f[0][0]])); c0 = Vector((nr[0][0], 0, nr[0][1]))
        if nn.dot(c0) < 0: f = [q[::-1] for q in f]; uv = [q[::-1] for q in uv]
        s.add(v, f, mat, uv=uv, ch=ch, smooth=60)
        with s.hi():
            k = max(20, int(round(L / pad))); rr, _ = resample(H, k)
            for i in range(k):
                a, b = rr[i], rr[(i + 1) % k]; mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
                ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); d = math.dist(a, b)
                m = TM((mx, y, mz), (0, -ang, 0)) @ TM((0, 0, 0), (180, 0, 0))
                with s.frame(m):
                    s.box(d * .82, w * .96, .3, (0, 0, th), mat, ch=.08); s.box(d * .22, w * .9, .55, (0, 0, th), mat)
                    for yy in (-1, 1): s.box(d * 1.02, w * .1, .22, (0, yy * w * .3, th), 'dark')

    def antenna(s, h, at=(0, 0, 0), r=.12, mat='dark', lean=(0, 0), tip=None):
        x, y, z = at
        s.cyl(r * 3, .6, at, 'dark', seg=8, ch=.1)
        s.pipe([(x, y, z + .5), (x + lean[0] * .5, y + lean[1] * .5, z + h * .5), (x + lean[0], y + lean[1], z + h)], r, mat, n=5, r2=r * .55)
        if tip: s.cyl(r * 2.2, r * 4, (x + lean[0], y + lean[1], z + h), tip, seg=6); s.light((x + lean[0], y + lean[1], z + h + .5), tip, .4, .4)

    def fan(s, r, at=(0, 0, 0), blades=6, mat='steel', hub='dark', rot=(0, 0, 0), tw=28, hi=False, h=.5):
        """flat propeller in the local xy plane"""
        with s.frame(TM(at, rot)), s.hi(hi):
            s.cyl(r * .2, h, (0, 0, -h / 2), hub, seg=10, ch=.1)
            with s.polar(blades): s.cbox(r * .82, r * .3, max(.08, r * .02), (r * .55, 0, 0), mat, rot=(tw, 0, 0), smooth=20)

    def drum(s, r, h, at=(0, 0, 0), mat='paint2', rot=(0, 0, 0), hi=False, seg=12):
        """oil drum"""
        with s.frame(TM(at, rot)):
            s.cyl(r, h, mat=mat, seg=seg, hi=hi)
            with s.hi():
                for z in (.02, .34, .67, .95): s.tube(r * 1.05, r * .97, h * .04, (0, 0, h * z), mat, seg=20)
                s.cyl(r * .16, .12, (r * .5, 0, h), 'steel', seg=8)

    def crate(s, x, y, z, at=(0, 0, 0), mat='paint2', rot=(0, 0, 0), hi=False):
        with s.frame(TM(at, rot)):
            s.box(x, y, z, mat=mat, ch=min(x, y, z) * .06, hi=hi)
            with s.hi():
                for sx in (-1, 1): s.box(x * .1, y * 1.03, z * 1.03, (sx * x * .32, 0, 0), 'dark')
                s.box(x * .24, y * 1.06, z * .14, (0, 0, z * .55), 'steel')

    def barrel(s, L, r, x=0, z=0, y=0, mat='gun', sleeve=True, brake='slot', bore=None, seg=12, taper=.86):
        """gun barrel along +x starting at x"""
        with s.at(x, y, z, ry=90):
            e = L
            if brake == 'slot':
                b = max(1.6, L * .13); e = L - b
                s.lathe([(r * .9, e), (r * 1.55, e + b * .12), (r * 1.55, e + b * .9), (r * 1.35, L), (r * .62, L), (r * .62, L - b * .5), (0, L - b * .5)], seg, mat=mat)
                with s.hi():
                    for k in (.32, .66):
                        for yy in (-1, 1): s.cbox(r * 2.2, r * .5, b * .16, (0, yy * r * 1.35, e + b * k), 'black')
            elif brake == 'ring':
                b = max(1., r * 1.6); e = L - b
                s.lathe([(r * .9, e), (r * 1.3, e + .2), (r * 1.3, L - .15), (r * 1.15, L), (r * .7, L), (r * .7, L - b * .6), (0, L - b * .6)], seg, mat=mat)
            s.lathe([(0, 0), (r * 1.18, 0), (r * 1.12, L * .3), (r, L * .32), (r * taper, e + .1)] + ([(r * .6, e + .1), (r * .6, e - .6), (0, e - .6)] if not brake else []), seg, mat=mat)
            if sleeve:
                s.cyl(r * 1.42, L * .15, (0, 0, L * .42), mat, seg=seg, ch=r * .15)
                with s.hi():
                    for k in (.12, .2, .28, .66, .74): s.tube(r * 1.28, r * .8, .22, (0, 0, L * k), 'steel', seg=16)

    def exhaust(s, r, h, at=(0, 0, 0), rot=(0, 0, 0), mat='rust', cut=True):
        with s.frame(TM(at, rot)):
            s.lathe([(r * 1.1, 0), (r, h * .1), (r, h * .86), (r * 1.18, h * .88), (r * 1.18, h), (r * .8, h), (r * .8, h * .8), (0, h * .8)], 10, mat=mat)
            with s.hi():
                for k in (.25, .5, .7): s.tube(r * 1.12, r * .9, h * .03, (0, 0, h * k), 'dark', seg=14)
            s.soot((0, 0, h), r * 3.2, .75)

    def cable(s, a, b, sag=.6, r=.14, mat='rubber', n=6, hi=True):
        A, B = Vector(a), Vector(b)
        s.pipe([A.lerp(B, i / n) - UP * sag * math.sin(math.pi * i / n) for i in range(n + 1)], r, mat, n=6, hi=hi)

    def truss(s, a, b, w, h, n, r=.25, mat='paint2', diag=True, hi=False, k=6):
        """square lattice girder from a to b"""
        A, B = Vector(a), Vector(b); L = (B - A).length; m = s.on(A, B, A + (UP if abs((B - A).normalized().z) < .9 else Vector((1, 0, 0))))
        with s.frame(m @ TM((0, 0, 0))):
            c = [(-h / 2, -w / 2), (-h / 2, w / 2), (h / 2, w / 2), (h / 2, -w / 2)]
            for y, z in c: s.pipe([(0, y, z), (L, y, z)], r, mat, n=k, hi=hi)
            for i in range(n + 1):
                x = L * i / n
                for q in range(4):
                    p0, p1 = c[q], c[(q + 1) % 4]; s.pipe([(x, *p0), (x, *p1)], r * .7, mat, n=4, hi=hi or None)
                    if diag and i < n: x2 = L * (i + 1) / n; s.pipe([(x, *(p0 if i % 2 else p1)), (x2, *(p1 if i % 2 else p0))], r * .6, mat, n=4, hi=hi or None)

    # ---------- surface clutter ----------
    def greeble(s, w, l, at=(0, 0, 0), rot=(0, 0, 0), n=10, h=.5, mats=('paint2', 'dark', 'steel', 'paint'), smin=.5, smax=2.2, hi=True, seed=None):
        """random small machinery on a w x l field: boxes, vents, pipes, valves"""
        g = random.Random(seed if seed is not None else s.rng.random()); done = []
        with s.frame(TM(at, rot)), s.hi(hi):
            for _ in range(n * 6):
                if len(done) >= n: break
                a, b = g.uniform(smin, smax), g.uniform(smin, smax); x, y = g.uniform(-w / 2 + a / 2, w / 2 - a / 2), g.uniform(-l / 2 + b / 2, l / 2 - b / 2)
                if any(abs(x - X) < (a + A) / 2 + .12 and abs(y - Y) < (b + B) / 2 + .12 for X, Y, A, B in done): continue
                done.append((x, y, a, b)); k = g.random(); m = g.choice(mats); z = h * g.uniform(.4, 1.2)
                if k < .5: s.box(a, b, z, (x, y, 0), m, ch=min(.12, z * .3))
                elif k < .65: s.cyl(min(a, b) * .45, z, (x, y, 0), m, seg=12, ch=.08)
                elif k < .8:
                    s.box(a, b, z * .5, (x, y, 0), m)
                    for i in range(3): s.box(a * .8, b * .16, z * .3, (x, y + (i - 1) * b * .28, z * .5), 'black')
                else: s.pipe([(x - a / 2, y, 0), (x - a / 2, y, z), (x + a / 2, y, z), (x + a / 2, y, 0)], .13, 'steel', n=6, bend=.2)

    def plates(s, w, l, nx, ny, at=(0, 0, 0), rot=(0, 0, 0), h=.16, gap=.22, mat='paint', c=.25, bolt=.0, skip=.0, alt=None):
        """field of separate bolted plates; skip leaves some out, alt = second material used now and then"""
        with s.frame(TM(at, rot)), s.hi():
            for i in range(nx):
                for j in range(ny):
                    if s.rng.random() < skip: continue
                    s.panel(w / nx - gap, l / ny - gap, ((i + .5) * w / nx - w / 2, (j + .5) * l / ny - l / 2, 0), h * s.rng.uniform(.6, 1.3), alt if alt and s.rng.random() < .25 else mat, c, bolt)

    def ribs(s, w, l, n, at=(0, 0, 0), rot=(0, 0, 0), h=.4, t=.35, mat='paint', hi=True):
        """parallel stiffening ribs across a w x l field (ribs run along y)"""
        with s.frame(TM(at, rot)), s.hi(hi):
            for i in range(n): s.box(t, l, h, (lerp(-w / 2 + t / 2, w / 2 - t / 2, i / max(1, n - 1)), 0, 0), mat, ch=min(t, h) * .25)

    def duct(s, pts, r, mat='paint2', n=10, bend=2., rings=0, rmat='steel'):
        """fat pipe with flanges"""
        s.pipe(pts, r, mat, n=n, bend=bend, bseg=4)
        with s.hi():
            P = [Vector(p) for p in pts]
            for p, q in ((P[0], P[1]), (P[-1], P[-2])):
                m = s.on(p, p + (UP if abs((q - p).normalized().z) < .9 else Vector((1, 0, 0))), p + (q - p).cross(UP if abs((q - p).normalized().z) < .9 else Vector((1, 0, 0))).normalized())
                d = (q - p).normalized(); s.pipe([p, p + d * r * .5], r * 1.28, rmat, n=14)

    # ---------- finishing ----------
    def build(s, bake=True, save=True, preview=None, only_preview=False):
        t0 = time.time()
        from cfbake import finish
        return finish(s, bake=bake, preview=preview, only_preview=only_preview, t0=t0)


# ---------- helpers ----------
def font_path():
    p = '/tmp/cf-rajdhani-700.ttf'
    if os.path.exists(p): return p
    try:
        from fontTools.ttLib import TTFont
        f = TTFont(os.path.join(ROOT, 'fonts', 'rajdhani-latin-700-normal.woff2')); f.flavor = None; f.save(p); return p
    except Exception as e:
        print('lettering falls back to the built-in font:', e); return None


def hull2d(pts):
    pts = sorted(set((round(x, 5), round(y, 5)) for x, y in pts))
    def half(ps):
        h = []
        for p in ps:
            while len(h) > 1 and (h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0]) <= 0: h.pop()
            h.append(p)
        return h[:-1]
    return half(pts) + half(pts[::-1])


def resample(loop, n):
    """evenly spaced points on a closed 2D loop -> (points, length)"""
    P = list(loop) + [loop[0]]; d = [math.dist(a, b) for a, b in zip(P, P[1:])]; L = sum(d)
    if n is None: return loop, L
    out, i, acc = [], 0, 0.
    for k in range(n):
        t = L * k / n
        while acc + d[i] < t: acc += d[i]; i += 1
        q = (t - acc) / d[i] if d[i] else 0; out.append((lerp(P[i][0], P[i + 1][0], q), lerp(P[i][1], P[i + 1][1], q)))
    return out, L


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = 'NONE'
