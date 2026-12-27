"""Surface materials, UV atlas, Cycles bakes and file output for the art kit (cfart.py)."""
import bpy, json, math, os, struct, time
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
import cfart

OUT = cfart.OUT
RAW = os.environ.get('CF_RAW', '/tmp/cf-raw')   # untouched bake results, so the final mix can be redone without baking again

# ---------------------------------------------------------------------------------------------------------------------
# materials: every value is a display colour or 0..1. Missing entries fall back to BASE.
#   col/col2 main colour and the tint it drifts to, tone = difference between separate plates, panel = (w, h) of faint plate seams
#   wear = paint chipped off edges down to wcol, edge = lighter painted edges, grime = dirt in corners, streak = runs down walls
#   fin = 0 bare metal, .5 paint, 1 team paint (see cfart.py), emit = light given off
BASE = dict(col=(.5, .5, .5), col2=None, var=.5, tone=.10, rough=.55, rv=.28, fin=.5, wear=.5, wcol=(.56, .55, .53), wfin=.05, edge=.38, grime=.75, gcol=(.075, .065, .055),
            streak=.35, sun=.07, panel=None, groove=.45, bump=.009, bs=3., emit=None, kind=None, br=.26)
COMMON = {
    'dark': dict(col=(.15, .15, .155), col2=(.11, .11, .115), rough=.5, edge=.55, wear=.35, streak=.1, grime=.6, fin=.42),
    'black': dict(col=(.045, .045, .05), rough=.7, edge=.12, wear=0, grime=.2, streak=0, bump=0, fin=.5),
    'steel': dict(col=(.47, .47, .465), col2=(.36, .35, .34), rough=.36, fin=.08, wear=0, edge=.5, grime=.85, streak=.3, bump=.012),
    'gun': dict(col=(.21, .215, .225), col2=(.16, .16, .17), rough=.36, fin=.16, wear=.35, edge=.6, grime=.5, streak=.05, bump=.008),
    'track': dict(col=(.24, .22, .195), col2=(.17, .15, .13), rough=.62, fin=.2, wear=.75, wcol=(.62, .60, .56), edge=.5, grime=1, gcol=(.13, .105, .08), streak=0, bump=.05),
    'rubber': dict(col=(.085, .083, .082), col2=(.12, .112, .10), rough=.9, wear=0, edge=.35, grime=.7, gcol=(.13, .11, .085), streak=0, bump=.03),
    'glass': dict(col=(.07, .12, .16), col2=(.10, .19, .25), rough=.08, rv=.05, fin=.22, wear=0, edge=.2, grime=.25, streak=.12, bump=0, var=1., tone=.0),
    'haz': dict(kind='haz', col=(.82, .60, .10), rough=.6, wear=.6, streak=.4),
    'yellow': dict(col=(.78, .55, .10), col2=(.70, .47, .08), rough=.5, wear=.7, streak=.4),
    'orange': dict(col=(.80, .36, .10), rough=.5, wear=.6),
    'white': dict(col=(.80, .79, .75), rough=.6, wear=.55, edge=0, wcol=(.4, .38, .34), wfin=.5, bump=0),
    'stencil': dict(col=(.10, .10, .10), rough=.6, wear=.55, edge=0, wcol=(.4, .38, .34), wfin=.5, bump=0),
    'red': dict(col=(.62, .11, .08), rough=.5, wear=.5),
    'rust': dict(col=(.31, .185, .125), col2=(.20, .12, .085), rough=.85, fin=.42, wear=.25, edge=.3, streak=.5, bump=.05, var=1),
    'girder': dict(col=(.285, .30, .285), col2=(.215, .23, .22), rough=.62, wear=.85, wcol=(.33, .185, .115), wfin=.45, streak=.8, edge=.55, grime=.9, bump=.02),
    'copper': dict(col=(.62, .37, .23), col2=(.42, .27, .18), rough=.35, fin=.1, wear=0, edge=.5),
    'brass': dict(col=(.68, .54, .28), col2=(.46, .35, .18), rough=.35, fin=.1, wear=0, edge=.5),
    'conc': dict(kind='conc', col=(.545, .53, .495), col2=(.44, .425, .395), rough=.92, wear=.0, edge=.3, streak=.55, bump=.05, bs=1.6, panel=(13, 13), groove=.55, var=.9),
    'conc2': dict(kind='conc', col=(.37, .365, .35), col2=(.29, .285, .27), rough=.92, wear=.0, edge=.3, streak=.5, bump=.05, bs=1.6, panel=(11, 11), groove=.55, var=.9),
    'asph': dict(kind='conc', col=(.215, .215, .215), col2=(.165, .165, .165), rough=.95, wear=0, edge=.15, streak=0, bump=.05, bs=5, var=.8),
    'dirt': dict(col=(.36, .30, .225), col2=(.26, .215, .16), rough=.98, wear=0, edge=.1, streak=0, bump=.12, bs=1.2, var=1),
    'cloth': dict(col=(.37, .35, .25), col2=(.29, .27, .19), rough=.95, wear=0, edge=.35, streak=.1, bump=.03, bs=6),
    'brick': dict(col=(.43, .265, .195), col2=(.34, .20, .15), rough=.94, panel=(2.1, .85), groove=.6, tone=.22, wear=.35, wcol=(.62, .57, .50), wfin=.5, streak=.65, bump=.05, bs=3, edge=.3, grime=.85),
    'plaster': dict(col=(.60, .55, .455), col2=(.49, .44, .36), rough=.95, wear=.6, wcol=(.41, .26, .195), wfin=.5, streak=.85, bump=.04, edge=.3, grime=.8, var=1),
    'adobe': dict(col=(.60, .475, .33), col2=(.49, .375, .25), rough=.96, wear=.5, wcol=(.40, .29, .19), wfin=.5, streak=.6, bump=.05, bs=1.4, edge=.35, grime=.7, var=1),
    'straw': dict(col=(.60, .49, .27), col2=(.46, .37, .19), rough=.97, wear=0, edge=.4, streak=0, bump=.10, bs=5, grime=.8, var=1),
    'tile': dict(col=(.43, .25, .18), col2=(.33, .195, .145), rough=.9, panel=(1.1, 1.5), groove=.65, tone=.26, wear=.2, wcol=(.28, .22, .18), wfin=.5, streak=.35, bump=.05, grime=.8, edge=.4),
    'char': dict(col=(.105, .095, .088), col2=(.17, .135, .11), rough=.95, wear=.45, wcol=(.38, .22, .14), wfin=.5, streak=.3, var=1, bump=.04, edge=.55, grime=.4),
    'stone': dict(kind='stone', col=(.56, .53, .49), col2=(.40, .375, .345), rough=.93, fin=.5, wear=0, edge=.62, grime=.95, gcol=(.105, .092, .08), streak=.42, bump=.10, bs=1.2, var=1, br=.9),
    'wood': dict(col=(.42, .31, .20), col2=(.31, .22, .14), rough=.85, wear=.2, wcol=(.55, .44, .31), wfin=.5, streak=.3, bump=.03, bs=5),
    'skin': dict(col=(.62, .45, .34), col2=(.55, .38, .28), rough=.6, wear=0, edge=.2, grime=.5, gcol=(.2, .12, .08), streak=0, bump=0, tone=0),
    'crystal': dict(kind='crys', col=(.16, .62, .30), rough=.14, fin=.4, wear=0, edge=.9, grime=.2, streak=0, bump=0, emit=(.10, .62, .22)),
    'slurry': dict(kind='crys', col=(.05, .17, .085), rough=.10, fin=.4, wear=0, edge=0, grime=0, streak=0, bump=.03, emit=(.015, .115, .038)),
    'purple': dict(col=(.44, .20, .66), rough=.3, wear=0),
    'solar': dict(kind='solar', col=(.10, .15, .27), rough=.18, fin=.3, wear=0, edge=.2, streak=.1, bump=0),
}
FACT = {
    'v': {'paint': dict(col=(.51, .415, .265), col2=(.415, .33, .205), rough=.54, panel=(9, 7), wear=.72, edge=.55, groove=.7, streak=.5, tone=.14), 'paint2': dict(col=(.265, .25, .22), col2=(.21, .20, .175), rough=.56, panel=(8, 6), wear=.6, edge=.6, groove=.7),
          'paint3': dict(col=(.62, .535, .385), col2=(.52, .44, .31), rough=.55, wear=.6), 'team': dict(col=(.80, .80, .80), col2=(.62, .62, .62), fin=1, rough=.42, panel=(9, 7), wear=.7, edge=.5, streak=.5, groove=.7, wcol=(.50, .48, .45)),
          'roof': dict(col=(.315, .31, .30), col2=(.25, .245, .235), rough=.62, panel=(7, 7), streak=.2, edge=.5, wear=.6, groove=.65), 'wall': dict(col=(.505, .44, .325), col2=(.42, .36, .26), rough=.75, panel=(9, 6), streak=.75, edge=.45, groove=.65, wear=.55)},
    's': {'paint': dict(col=(.185, .175, .185), col2=(.14, .13, .14), rough=.42, edge=1.0, wear=.55, panel=(8, 6), wcol=(.52, .50, .49)), 'paint2': dict(col=(.30, .285, .29), col2=(.235, .22, .225), rough=.45, edge=.6, panel=(8, 6), fin=.36),
          'paint3': dict(col=(.36, .15, .12), col2=(.27, .11, .09), rough=.5, edge=.6), 'team': dict(col=(.76, .76, .76), col2=(.62, .62, .62), fin=1, rough=.38, panel=(8, 6), wear=.6, wcol=(.55, .52, .50)),
          'roof': dict(col=(.225, .21, .215), col2=(.17, .16, .165), rough=.5, edge=.7, panel=(6, 9)), 'wall': dict(col=(.27, .25, .25), col2=(.20, .185, .19), rough=.6, edge=.6, panel=(7, 5), streak=.6)},
    'h': {'paint': dict(kind='shell', col=(.255, .295, .37), col2=(.33, .245, .42), rough=.27, rv=.2, fin=.30, edge=.75, wear=.12, var=1, streak=.12, grime=.8, gcol=(.05, .045, .075), bump=.015),
          'paint2': dict(kind='shell', col=(.60, .585, .555), col2=(.47, .46, .50), rough=.36, fin=.36, edge=.45, wear=.1, var=1, streak=.25, gcol=(.10, .085, .10)),
          'paint3': dict(kind='shell', col=(.17, .16, .235), col2=(.215, .15, .28), rough=.25, fin=.28, edge=.8, wear=.1, var=1), 'team': dict(kind='shell', col=(.80, .80, .80), col2=(.58, .57, .64), fin=1, rough=.27, edge=.55, wear=.12, var=1, streak=.12, bump=.015),
          'roof': dict(kind='shell', col=(.235, .27, .34), col2=(.30, .225, .38), rough=.3, fin=.32, edge=.7, wear=.1, var=1), 'wall': dict(kind='shell', col=(.40, .40, .43), col2=(.32, .29, .38), rough=.4, fin=.4, edge=.5, wear=.1, var=1)},
}
FACT['v']['cloth'] = dict(col=(.33, .30, .19), col2=(.25, .225, .14)); FACT['s']['cloth'] = dict(col=(.105, .10, .108), col2=(.075, .07, .075), edge=.6, rough=.8); FACT['h']['cloth'] = dict(col=(.13, .12, .165), col2=(.09, .08, .12), edge=.7, rough=.45)
FACT['n'] = {k: dict(v) for k, v in FACT['v'].items()}
FACT['n']['paint'].update(col=(.47, .455, .42), col2=(.38, .365, .33), streak=.8, wear=.9)
FACT['n']['paint2'].update(col=(.31, .30, .285), col2=(.25, .235, .22), streak=.8, wear=.9)
# lamps: (surface colour, light colour); 'T' glows in the team colour, which the game tints
GLOW = {'glowT': ((.80, .80, .80), (.78, .78, .78)), 'glowW': ((.95, .90, .75), (1, .88, .62)), 'glowB': ((.60, .82, .95), (.38, .72, 1)), 'glowR': ((.95, .35, .20), (1, .16, .06)),
        'glowO': ((1, .62, .25), (1, .46, .10)), 'glowG': ((.45, .95, .50), (.20, 1, .32)), 'glowY': ((1, .85, .4), (1, .72, .18)), 'glowV': ((.75, .55, 1), (.58, .30, 1))}


class NT:
    """terse node building"""
    def __init__(s, t): s.t, s.n, s.l = t, t.nodes, t.links

    def put(s, sock, v):
        if isinstance(v, bpy.types.NodeSocket): s.l.new(v, sock)
        elif hasattr(sock.default_value, '__len__'):
            if not hasattr(v, '__len__'): v = (v,) * 3
            sock.default_value = tuple(v) + ((1,) if len(sock.default_value) == 4 and len(v) == 3 else ())
        else: sock.default_value = v

    def new(s, typ, ins=None, **kw):
        n = s.n.new(typ)
        for k, v in kw.items(): setattr(n, k, v)
        for k, v in (ins or {}).items(): s.put(n.inputs[k], v)
        return n

    def math(s, op, a, b=0., c=None, clamp=False):
        n = s.n.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        s.put(n.inputs[0], a); s.put(n.inputs[1], b)
        if c is not None: s.put(n.inputs[2], c)
        return n.outputs[0]

    def mul(s, a, b): return s.math('MULTIPLY', a, b)
    def add(s, a, b): return s.math('ADD', a, b)
    def sub(s, a, b): return s.math('SUBTRACT', a, b)
    def inv(s, a): return s.math('SUBTRACT', 1., a)

    def mixf(s, f, a, b):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'FLOAT'; s.put(n.inputs[0], f); s.put(n.inputs[2], a); s.put(n.inputs[3], b); return n.outputs[0]

    def mix(s, f, a, b, mode='MIX'):
        n = s.n.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = mode; s.put(n.inputs[0], f); s.put(n.inputs[6], a); s.put(n.inputs[7], b); return n.outputs[2]

    def vec(s, op, a, b=None, scale=None):
        n = s.n.new('ShaderNodeVectorMath'); n.operation = op; s.put(n.inputs[0], a)
        if b is not None: s.put(n.inputs[1], b)
        if scale is not None: s.put(n.inputs['Scale'], scale)
        return n.outputs['Value'] if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else n.outputs[0]

    def ramp(s, x, lo, hi, a=0., b=1.):
        n = s.n.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'
        for k, v in enumerate((x, lo, hi, a, b)): s.put(n.inputs[k], v)
        return n.outputs[0]

    def noise(s, vec, scale, detail=3., rough=.55, dist=0.):
        n = s.new('ShaderNodeTexNoise', {'Vector': vec, 'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': dist}); return n.outputs[0]

    def sep(s, v): n = s.new('ShaderNodeSeparateXYZ', {0: v}); return n.outputs
    def comb(s, x, y, z=0.): return s.new('ShaderNodeCombineXYZ', {0: x, 1: y, 2: z}).outputs[0]


def smart(name, fac, zdust):
    """one weathered surface as a node graph; returns the material with its outputs stored for the bake passes"""
    key = f'{fac}:{name}'
    m = bpy.data.materials.get(key)
    if m: return m
    m = bpy.data.materials.new(key); m.use_nodes = True; t = NT(m.node_tree)
    for n in list(t.n): t.n.remove(n)
    out = t.new('ShaderNodeOutputMaterial'); em = t.new('ShaderNodeEmission'); df = t.new('ShaderNodeBsdfDiffuse')
    geo = t.new('ShaderNodeNewGeometry'); P, N, TN = geo.outputs['Position'], geo.outputs['Normal'], geo.outputs['True Normal']
    if name in GLOW:
        a, e = GLOW[name]
        # facets facing up and forward are brighter, with faint veins, so crystals and lamps keep their shape
        k = t.math('MULTIPLY_ADD', t.vec('DOT_PRODUCT', TN, (.446, -.495, .745)), .36, .76); k = t.mul(k, t.ramp(t.noise(P, .9, 3), .3, .7, .86, 1.14))
        S = dict(alb=t.mix(.35, a, (0, 0, 0)), fin=1. if name == 'glowT' else .5, rough=.25, ao=1., emi=t.vec('SCALE', e, scale=k), nrm=N)
    else:
        d = dict(BASE); d.update(COMMON.get(name, {})); d.update(FACT[fac].get(name, {}))
        if name not in COMMON and name not in FACT[fac]: raise KeyError(f'no material called {name}')
        S = _surface(t, d, P, N, TN, zdust)
    # preview shader
    pr = t.new('ShaderNodeBsdfPrincipled')
    g = lambda c: t.new('ShaderNodeGamma', {0: c, 1: 2.2}).outputs[0]
    alb = S['alb']; fin = S['fin']
    if not isinstance(fin, bpy.types.NodeSocket): fin = t.math('ADD', fin, 0.)
    tm = t.math('SUBTRACT', t.mul(fin, 2.), 1., clamp=True)
    teamc = t.new('ShaderNodeRGB'); teamc.name = 'TEAMC'; teamc.outputs[0].default_value = (.12, .37, .82, 1)
    t.put(pr.inputs['Base Color'], g(t.mix(tm, t.mix(t.sub(1., t.mul(1., S['ao']) if isinstance(S['ao'], bpy.types.NodeSocket) else 1.), alb, (0, 0, 0)), t.mix(1., alb, teamc.outputs[0], 'MULTIPLY'))))
    t.put(pr.inputs['Metallic'], t.math('SUBTRACT', 1., t.mul(fin, 2.), clamp=True)); t.put(pr.inputs['Roughness'], S['rough']); t.put(pr.inputs['Normal'], S['nrm'])
    if S['emi'] is not None:
        t.put(pr.inputs['Emission Color'], g(t.mix(tm, S['emi'], t.mix(1., S['emi'], teamc.outputs[0], 'MULTIPLY')))); t.put(pr.inputs['Emission Strength'], 1.7)
    # pass outputs
    links = {'A': S['alb'], 'B': t.comb(S['fin'], S['rough'], S['ao']), 'E': S['emi'] if S['emi'] is not None else (0, 0, 0),
             'P': t.vec('MULTIPLY_ADD', P, (1 / 400,) * 3), 'T': t.vec('MULTIPLY_ADD', TN, (.5,) * 3)}
    for k in 'PT': n = links[k].node; n.inputs[2].default_value = (.5, .5, .5)
    t.put(df.inputs['Normal'], S['nrm'])
    PASS[key] = (m, t, links, em, df, pr, out)
    return m


UPV = (0., 0., 1.)
PASS = {}


def _surface(t, d, P, N, TN, zdust):
    rnd = t.new('ShaderNodeAttribute', attribute_name='rnd').outputs['Fac']
    x, y, z = t.sep(P); nx, ny, nz = t.sep(TN)
    ax, ay, az = (t.math('ABSOLUTE', c) for c in (nx, ny, nz))
    off = t.vec('SCALE', t.comb(rnd, t.math('FRACT', t.mul(rnd, 7.31)), t.math('FRACT', t.mul(rnd, 3.17))), scale=37.)
    Pj = t.vec('ADD', P, off)
    n1 = t.noise(Pj, .11, 3); n2 = t.noise(P, .55, 5, .6); n3 = t.noise(P, 2.6, 4, .6)
    bev = t.new('ShaderNodeBevel', {'Radius': d['br']}, samples=4).outputs[0]
    edge = t.ramp(t.inv(t.vec('DOT_PRODUCT', bev, N)), .008, .10)
    aoT = t.new('ShaderNodeAmbientOcclusion', {'Distance': 1.1}, samples=4).outputs['AO']
    aoB = t.new('ShaderNodeAmbientOcclusion', {'Distance': 9.}, samples=6).outputs['AO']
    convex = t.mul(edge, t.ramp(aoT, .5, .85))
    side = t.inv(t.ramp(az, .35, .8))
    # flat 2D coordinates on the main face direction
    fz, fy = t.math('GREATER_THAN', az, .62), t.math('GREATER_THAN', ay, ax)
    u = t.mixf(fz, t.mixf(fy, y, x), x); v = t.mixf(fz, z, y)
    uv = t.comb(t.add(u, t.mul(rnd, 13.7)), t.add(v, t.mul(rnd, 5.3)))
    col = d['col']; c2 = d['col2'] or tuple(q * .86 for q in col); kind = d['kind']
    groove, gb, emi = 0., 0., None
    if kind == 'haz':
        s = t.math('FRACT', t.mul(t.add(u, v), 1 / 3.2)); c = t.mix(t.math('GREATER_THAN', s, .5), col, (.07, .07, .07))
    elif kind == 'solar':
        b = t.new('ShaderNodeTexBrick', {'Vector': uv, 'Scale': 1., 'Mortar Size': .10, 'Mortar Smooth': .2, 'Brick Width': 1.7, 'Row Height': 1.7, 'Color1': (*col, 1), 'Color2': (*[q * 1.35 for q in col], 1), 'Mortar': (.42, .44, .47, 1)}, offset=0.)
        c = b.outputs[0]
    elif kind == 'crys':
        # every facet its own brightness, soft veins inside, light gathering along the edges
        k = t.ramp(t.vec('DOT_PRODUCT', TN, (.446, -.495, .745)), -.55, .95); f = t.math('ADD', t.mul(k, .82), t.mul(t.ramp(t.noise(P, .55, 3), .3, .7), .18), clamp=True)
        c = t.mix(f, tuple(q * .22 for q in col), tuple(min(1, q * 1.15 + .05) for q in col)); e = d['emit']
        emi = t.mix(t.mul(convex, .7), t.mix(f, tuple(q * .16 for q in e), tuple(q * .92 for q in e)), tuple(min(1, q * 1.1 + .22) for q in e))
    elif kind == 'stone':
        # tilted beds of slightly different rock, stains, pale lichen on the upper faces
        w = t.add(t.mul(z, .30), t.mul(t.sub(n1, .5), 5.)); sr = t.noise(t.comb(t.mul(x, .012), t.mul(y, .012), w), 1., 3, .6); c = t.mix(t.ramp(n1, .3, .72), col, c2); c = t.mix(t.mul(t.ramp(sr, .48, .66), .55), c, (.47, .395, .32)); c = t.mix(t.mul(t.ramp(sr, .40, .30), .5), c, (.30, .285, .275))
        lk = t.mul(t.ramp(t.noise(P, .8, 4, .62), .56, .70), t.ramp(nz, -.1, .7)); c = t.mix(t.mul(lk, .42), c, (.60, .595, .50)); gb = t.mul(t.sub(sr, .5), 1.4)
    elif kind == 'shell':
        # colour drifts with the direction a surface faces, like a beetle's back; fine growth lines run along it
        hue = t.math('ADD', t.mul(ny, .25), t.add(t.mul(nx, .2), t.ramp(n1, .3, .7)), clamp=True); c = t.mix(hue, col, c2)
        w = t.noise(t.vec('MULTIPLY', P, (.35, 2.6, 2.6)), 1.1, 4, .65); c = t.mix(t.mul(t.ramp(w, .45, .7), .35), c, tuple(q * .55 for q in col)); gb = t.mul(w, -.35)
    else:
        c = t.mix(t.mul(t.ramp(n1, .35, .7), d['var']), col, c2)
    if kind == 'conc':
        cr = t.new('ShaderNodeTexVoronoi', {'Vector': t.vec('ADD', P, t.vec('SCALE', t.comb(n2, n3, n1), scale=2.2)), 'Scale': .085}, feature='DISTANCE_TO_EDGE').outputs[0]
        ck = t.mul(t.inv(t.ramp(cr, .0, .009)), t.ramp(t.noise(P, .06, 2), .52, .6)); c = t.mix(t.mul(ck, .75), c, tuple(q * .35 for q in col)); gb = t.mul(ck, 1.2)
        sp = t.ramp(t.noise(P, 1.7, 2), .60, .72); c = t.mix(t.mul(sp, .28), c, tuple(q * .62 for q in col))
    if d['panel']:
        b = t.new('ShaderNodeTexBrick', {'Vector': uv, 'Scale': 1., 'Mortar Size': .07, 'Mortar Smooth': .35, 'Brick Width': d['panel'][0], 'Row Height': d['panel'][1], 'Color1': (0, 0, 0, 1), 'Color2': (1, 1, 1, 1), 'Mortar': (.5, .5, .5, 1)}, offset=.5 if kind != 'conc' else 0.)
        groove = b.outputs[1]; tn = t.new('ShaderNodeRGBToBW', {0: b.outputs[0]}).outputs[0]
        c = t.mix(1., c, t.comb(*[t.mixf(tn, 1 - d['tone'] * .6, 1 + d['tone'] * .6)] * 3), 'MULTIPLY')
        c = t.mix(t.mul(groove, d['groove']), c, tuple(q * .30 for q in col))
    # separate plates differ a little; tops are sun-bleached, low parts darker
    k = t.mul(t.mixf(rnd, 1 - d['tone'], 1 + d['tone']), t.add(t.mixf(n2, .88, 1.10), t.mul(t.math('MAXIMUM', nz, 0.), d['sun'])))
    c = t.mix(1., c, t.comb(k, k, k), 'MULTIPLY')
    # dirt: corners, runs down the walls, dust near the ground
    g = t.math('MULTIPLY', t.inv(t.ramp(aoT, .25, .92)), t.mixf(n2, .55, 1.35), clamp=True)
    if d['streak']:
        st = t.ramp(t.noise(t.vec('MULTIPLY', Pj, (1.5, 1.5, .10)), 1., 3, .6), .54, .74); st = t.mul(t.mul(st, side), d['streak']); g = t.math('MAXIMUM', g, st)
    low = t.mul(t.inv(t.ramp(z, 0., zdust)), t.ramp(n2, .3, .75)); g = t.math('MAXIMUM', g, t.mul(low, .55))
    c = t.mix(t.mul(g, d['grime']), c, d['gcol'])
    # painted-on highlights along edges, then chips through to the metal
    c = t.mix(t.mul(convex, t.mixf(n2, .25 * d['edge'], .75 * d['edge'])), c, tuple(min(.95, q * 1.45 + .13) for q in col))
    fin, rough = d['fin'], t.add(d['rough'], t.mul(t.sub(n3, .5), d['rv']))
    if d['wear']:
        n4 = t.noise(P, 5.5, 3, .65); scr = t.noise(t.vec('MULTIPLY', Pj, (.35, 6., 3.2)), 1.3, 2, .5)   # fine chips, thin scratches
        chip = t.ramp(t.add(t.mul(convex, .60), t.mul(t.sub(t.mixf(.45, n3, n4), .5), 1.25)), .52, .60); chip = t.math('MAXIMUM', chip, t.mul(t.ramp(n3, .70, .73), .85))
        chip = t.math('MAXIMUM', chip, t.mul(t.mul(t.ramp(scr, .735, .76), t.ramp(n2, .55, .7)), .6))
        chip = t.mul(chip, t.math('MULTIPLY', t.ramp(n2, .66 - .5 * d['wear'], .90 - .45 * d['wear']), min(1., .35 + d['wear']), clamp=True))
        c = t.mix(chip, c, d['wcol']); fin = t.mixf(chip, fin, d['wfin']); rough = t.mixf(chip, rough, .38)
        gb = t.sub(gb, t.mul(chip, .25)) if not isinstance(gb, float) or gb else t.mul(chip, -.25)
    rough = t.math('ADD', rough, t.add(t.mul(g, .22), t.mul(groove, .2)), clamp=True)
    h = t.mul(n3 if d['bs'] >= 2.5 else n2, d['bump'] * 6)
    if not (isinstance(groove, float)): h = t.sub(h, t.mul(groove, .30 * (d['groove'] / .45)))
    if not (isinstance(gb, float)): h = t.add(h, t.mul(gb, .22))
    bmp = t.new('ShaderNodeBump', {'Strength': 1., 'Distance': .45, 'Height': h, 'Normal': bev}).outputs[0]
    return dict(alb=c, fin=fin, rough=rough, ao=aoB, emi=emi, nrm=bmp)


def use_pass(p):
    for m, t, links, em, df, pr, out in PASS.values():
        for l in list(out.inputs[0].links): t.l.remove(l)
        if p == 'N': t.l.new(df.outputs[0], out.inputs[0]); continue
        if p == 'V': t.l.new(pr.outputs[0], out.inputs[0]); continue
        for l in list(em.inputs[0].links): t.l.remove(l)
        t.put(em.inputs[0], links[p]); t.l.new(em.outputs[0], out.inputs[0])


# ---------------------------------------------------------------------------------------------------------------------
# geometry
def mesh_obj(name, V, F, mats=None, mi=None, rnd=None, uv=None, smooth=38, smo=None):
    me = bpy.data.meshes.new(name)
    nl = np.fromiter((len(f) for f in F), np.int32, len(F)); li = np.concatenate([np.asarray(f, np.int32) for f in F]) if len(F) else np.zeros(0, np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', np.asarray(V, np.float32).ravel())
    me.loops.add(len(li)); me.loops.foreach_set('vertex_index', li)
    me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.concatenate([[0], np.cumsum(nl)[:-1]]).astype(np.int32))
    if mats:
        for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(calc_edges=True); me.validate(clean_customdata=False)
    if rnd is not None: me.attributes.new('rnd', 'FLOAT', 'FACE').data.foreach_set('value', np.asarray(rnd, np.float32))
    if uv is not None:
        lay = me.uv_layers.new(name='UVMap'); lay.data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    me.shade_smooth()
    # per piece crease angle
    ang = sharp_edges(me, smooth, smo)
    me.attributes.new('sharp_edge', 'BOOLEAN', 'EDGE').data.foreach_set('value', ang) if 'sharp_edge' not in me.attributes else me.attributes['sharp_edge'].data.foreach_set('value', ang)
    me.update()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o); return o


def sharp_edges(me, deg, smo):
    ne = len(me.edges); nl = len(me.loops)
    le = np.empty(nl, np.int32); me.loops.foreach_get('edge_index', le)
    ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', ls); fi = np.repeat(np.arange(len(ls)), ls)
    nr = np.empty(len(ls) * 3, np.float32); me.polygons.foreach_get('normal', nr); nr = nr.reshape(-1, 3)
    order = np.argsort(le, kind='stable'); e, f = le[order], fi[order]
    first = np.full(ne, -1); second = np.full(ne, -1); cnt = np.bincount(e, minlength=ne)
    st = np.concatenate([[0], np.cumsum(cnt)[:-1]])
    has = cnt > 0; first[has] = f[st[has]]; two = cnt == 2; second[two] = f[st[two] + 1]
    lim = np.full(ne, math.cos(math.radians(deg)))
    if smo is not None: sm = np.cos(np.radians(np.asarray(smo, np.float64))); lim[has] = sm[first[has]]
    out = np.ones(ne, bool); d = np.einsum('ij,ij->i', nr[first[two]], nr[second[two]]); out[two] = d < lim[two]
    return out


def world_mesh(A, part, lo, hidden=None):
    """all copies of the pieces of a part as one mesh: lo = game geometry, otherwise the detailed one"""
    V, F, mi, rnd, smo, mats, n = [], [], [], [], [], {}, 0
    for k, p in enumerate(A.pieces):
        if p.part != part or (p.hi if lo else p.lo): continue
        for j, m in enumerate(p.inst):
            v = np.asarray(p.v) @ np.asarray(m.to_3x3()).T + np.asarray(m.translation); neg = m.determinant() < 0
            V.append(v); i = mats.setdefault(p.mat, len(mats))
            for q in p.f: F.append(tuple(a + n for a in (q[::-1] if neg else q)))
            mi += [i] * len(p.f); rnd += [(p.rnd + j * .37) % 1] * len(p.f); smo += [p.smooth or A.smooth] * len(p.f); n += len(v)
    return (np.concatenate(V) if V else np.zeros((0, 3))), F, mi, rnd, smo, list(mats)


def cull(A, air):
    """drop faces of the game mesh that no camera angle or sunbeam can reach (see also missed)"""
    dirs = []
    for el in ((-15, 10, 35, 60, 90) if air else (18, 34, 50, 70, 90)):
        for k in range(12 if el < 90 else 1): a, e = 2 * math.pi * k / 12 + el, math.radians(el); dirs.append(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))))
    keep = {}; tot = kept = 0
    for part in A.parts:
        V, F, *_ = world_mesh(A, part, True)
        if not len(F): continue
        bvh = BVHTree.FromPolygons([tuple(v) for v in V], F)
        for p in A.pieces:
            if p.hi or p.part != part: continue
            ks = []
            for i, q in enumerate(p.f):
                tot += 1
                P = [Vector(p.v[a]) for a in q]; n = Vector()
                for a in range(len(P)): n += P[a].cross(P[(a + 1) % len(P)])
                if n.length < 1e-9: continue
                n.normalize(); c = sum(P, Vector()) / len(P); ok = not p.cull
                if not ok:
                    pts = [c] + [c.lerp(a, .8) for a in P]
                    if len(P) == 4 and max((P[0] - P[2]).length, (P[1] - P[3]).length) > 8: pts += [c.lerp(a, .4) for a in P]
                    ds = [d for d in dirs if d.dot(n) > .06]
                    for s in pts:
                        s = s + n * .02
                        if any(bvh.ray_cast(s + d * .01, d)[0] is None for d in ds): ok = True; break
                if ok: ks.append(i)
            keep[id(p)] = ks; kept += len(ks)
    return keep, tot, kept


def twin(p, V, F, uv=None, ch=None):
    """another piece of the same kind that exists only in the game mesh"""
    q = cfart.Piece(); q.v, q.f, q.uv, q.ch = V, F, uv, ch
    q.mat, q.part, q.hi, q.lo, q.inst, q.dens, q.smooth, q.rnd, q.cull = p.mat, p.part, False, True, p.inst, p.dens * .6, p.smooth, p.rnd, True
    return q


def missed(A, keep, air):
    """what cull() misses, because it tests only a few points of every face: large faces of which strips show between the things on top of
    them, and faces seen from behind (cloth, bowls, shapes turned inside out). Parallel rays from every side the camera can take find them.
    Small faces are added to the result whole, large ones as the few rectangles that can be seen, backs as faces that look the other way"""
    more, new = {}, []
    dirs = [Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))) for el in ((20, 33, 43, 53, 63, 74) if air else (33, 42, 51, 60, 71)) for e in [math.radians(el)] for a in [2 * math.pi * k / 14 + el for k in range(14)]]
    for part in A.parts:
        V, F, *_ = world_mesh(A, part, True)
        if not len(F): continue
        own = [(p, i, mi) for p in A.pieces if p.part == part and not p.hi for mi in [m.inverted() for m in p.inst] for i in range(len(p.f))]
        bvh = BVHTree.FromPolygons([tuple(v) for v in V], F); lo, hi = V.min(0), V.max(0); mid = Vector((lo + hi) / 2); r = np.linalg.norm(hi - lo) / 2; st = max(.3, r / 110); n = int(r / st); at = {}
        for d in dirs:
            u = d.orthogonal().normalized(); w = d.cross(u); o = mid + d * r * 2
            for i in range(-n, n + 1):
                for j in range(-n, n + 1):
                    if i * i + j * j > n * n: continue
                    h = bvh.ray_cast(o + u * (i * st) + w * (j * st), -d)
                    if h[0] is None: continue
                    p, f, mi = own[h[2]]; back = h[1].dot(d) < 0
                    if back or f not in keep.get(id(p), ()): at.setdefault((id(p), f, back), []).append(tuple(mi @ h[0]))
        for p in [p for p in A.pieces if p.part == part and not p.hi]:
            for back in (False, True):
                L = [f for f in range(len(p.f)) if (id(p), f, back) in at]
                if back and sum(len(at[id(p), f, True]) for f in L) * st * st < 6: L = []   # rays that slipped through an edge
                v = np.asarray(p.v); large = [f for f in L if is_large(v[list(p.f[f])])]; small = [f for f in L if f not in large]
                if small and not back: more[id(p)] = small
                elif small: new.append(twin(p, p.v, [tuple(p.f[f])[::-1] for f in small], [p.uv[f][::-1] for f in small] if p.uv else None, [p.ch[f] for f in small] if p.ch else None))
                for f in large: new += [twin(p, q[::-1] if back else q, [tuple(range(len(q)))]) for q in windows(v[list(p.f[f])], np.array(at[id(p), f, back]))]
    A.pieces += new
    for q in new: more[id(q)] = list(range(len(q.f)))
    return more


def face_axes(P):
    """directions in the plane of a face (the first along its longest edge) and its normal"""
    n = np.cross(P, np.roll(P, -1, 0)).sum(0); n /= np.linalg.norm(n) + 1e-12; e = np.roll(P, -1, 0) - P; e = e[np.argmax(np.linalg.norm(e, axis=1))]
    u = e - n * (e @ n); u /= np.linalg.norm(u) + 1e-12; return u, np.cross(n, u), n


def is_large(P): u, v, n = face_axes(P); e = sorted((np.ptp(P @ u), np.ptp(P @ v))); return e[1] > 7 and e[0] > 3.2 and np.abs((P - P.mean(0)) @ n).max() < .05


def windows(P, H, g=3.4):
    """the seen parts of the large flat face P as a few rectangles cut out of it. H: points where rays met it"""
    u, v, n = face_axes(P); Q = np.stack([P @ u, P @ v], 1); lo, ext = Q.min(0), np.ptp(Q, 0); N = np.maximum(1, np.ceil(ext / g).astype(int)); c = ext / N; G = np.zeros(N, bool); h = (np.stack([H @ u, H @ v], 1) - lo) / c
    for dx in (-.12, 0, .12):
        for dy in (-.12, 0, .12): i = np.floor(h + [dx, dy]).astype(int); ok = ((i >= 0) & (i < N)).all(1); G[i[ok, 0], i[ok, 1]] = True
    out = []
    while G.any():
        best = None
        for i, j in np.argwhere(G):      # the largest full rectangle of seen cells
            wide = N[1] - j
            for a in range(i, N[0]):
                r = 0
                while r < wide and G[a, j + r]: r += 1
                if not r: break
                wide = r
                if best is None or (a - i + 1) * r > best[0]: best = ((a - i + 1) * r, i, j, a + 1, j + r)
        _, i, j, a, b = best; G[i:a, j:b] = False; (x0, y0), (x1, y1) = lo + c * [i, j], lo + c * [a, b]; poly = [tuple(q) for q in Q]
        for ax, lim, sg in ((0, x0, 1), (0, x1, -1), (1, y0, 1), (1, y1, -1)):
            o = []
            for p, q in zip(poly, poly[1:] + poly[:1]):
                dp, dq = (p[ax] - lim) * sg, (q[ax] - lim) * sg
                if dp >= -1e-9: o.append(p)
                if (dp > 1e-9 and dq < -1e-9) or (dp < -1e-9 and dq > 1e-9): t = dp / (dp - dq); o.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
            poly = o
            if len(poly) < 3: break
        z = np.array([q for k, q in enumerate(poly) if math.dist(q, poly[k - 1]) > 1e-4])
        if len(z) > 2 and abs(np.sum(z[:, 0] * np.roll(z[:, 1], -1) - np.roll(z[:, 0], -1) * z[:, 1])) > .04: out.append(z[:, :1] * u + z[:, 1:] * v + n * (P.mean(0) @ n))
    return out


def charts(A, keep, air):
    """flat texture charts for the first copy of every piece: list of dict(piece, faces, uv per corner in units, w, h, dens)"""
    out = []
    for p in A.pieces:
        if p.hi: continue
        ks = keep.get(id(p), [])
        if not ks: continue
        v = np.asarray(p.v)
        nr = {}
        for i in ks:
            q = v[list(p.f[i])]; n = np.cross(q, np.roll(q, -1, 0)).sum(0); nr[i] = n / (np.linalg.norm(n) + 1e-12)
        groups = []
        if p.uv is not None:
            by = {}
            for i in ks: by.setdefault(p.ch[i], []).append(i)
            groups = [(g, [np.asarray(p.uv[i], float) for i in g]) for g in by.values()]
        else:
            ed = {}
            for i in ks:
                q = p.f[i]
                for a, b in zip(q, q[1:] + q[:1]): ed.setdefault((min(a, b), max(a, b)), []).append(i)
            nb = {i: set() for i in ks}
            for l in ed.values():
                for a in l:
                    for b in l:
                        if a != b: nb[a].add(b)
            area = {i: 0.5 * np.linalg.norm(np.cross(v[list(p.f[i])], np.roll(v[list(p.f[i])], -1, 0)).sum(0)) for i in ks}
            left = set(ks); lim = math.cos(math.radians(24 if (p.smooth or A.smooth) < 50 else 50))
            for sd in sorted(ks, key=lambda i: -area[i]):
                if sd not in left: continue
                g, st = [], [sd]; left.discard(sd)
                while st:
                    i = st.pop(); g.append(i)
                    for j in nb[i]:
                        if j in left and float(nr[j] @ nr[sd]) > lim: left.discard(j); st.append(j)
                n = nr[sd]
                # u axis = the longest edge of the biggest face, or the horizontal direction for round shapes
                q = v[list(p.f[sd])]; e = np.roll(q, -1, 0) - q; e = e[np.argmax(np.linalg.norm(e, axis=1))]
                ua = e - n * (e @ n); ua /= np.linalg.norm(ua) + 1e-12; va = np.cross(n, ua)
                groups.append((g, [np.stack([v[list(p.f[i])] @ ua, v[list(p.f[i])] @ va], 1) for i in g]))
        for g, uv in groups:
            nz = np.mean([nr[i][2] for i in g]); w = 1. if nz > .5 else .86 if nz > -.35 else (.5 if air else .3)
            out.append(dict(p=p, f=g, uv=uv, d=w * p.dens))
    # cut charts that are longer than the sheet
    tot = sum(np.ptp(np.concatenate(c['uv'])[:, 0]) * np.ptp(np.concatenate(c['uv'])[:, 1]) * c['d'] ** 2 for c in out); side = math.sqrt(tot / .72); res = []
    for c in out:
        a = np.concatenate(c['uv']); ext = np.ptp(a, 0) * c['d']; k = int(np.argmax(ext)); n = int(math.ceil(ext[k] / (side * .8)))
        if n > 1 and len(c['f']) >= n:
            lo, L = a[:, k].min(), np.ptp(a[:, k]); bins = {}
            for i, u in zip(c['f'], c['uv']): bins.setdefault(min(n - 1, int((u[:, k].mean() - lo) / L * n)), ([], []))[0].append(i); bins[min(n - 1, int((u[:, k].mean() - lo) / L * n))][1].append(u)
            res += [dict(p=c['p'], f=f, uv=u, d=c['d']) for f, u in bins.values()]
        else: res.append(c)
    return res


def pack(cs, size, gap):
    """place all charts in the unit square at one common scale"""
    R_ = []
    for c in cs:
        a = np.concatenate(c['uv']); c['o'] = a.min(0); w, h = np.ptp(a, 0) * c['d']; c['rot'] = h > w; R_.append((max(w, h), min(w, h)))
    order = sorted(range(len(cs)), key=lambda i: (-R_[i][1], -R_[i][0]))
    g = gap / size

    def attempt(k):
        sky = [(0., 0., 1.)]; pos = {}   # x, y, width
        for i in order:
            w, h = R_[i][0] * k + g, R_[i][1] * k + g; best = None
            for (ww, hh, r) in ((w, h, 0), (h, w, 1)):
                if ww > 1: continue
                for a in range(len(sky)):
                    x = sky[a][0]
                    if x + ww > 1 + 1e-9: break
                    y, b, rem = 0., a, ww
                    while rem > 1e-9 and b < len(sky): y = max(y, sky[b][1]); rem -= sky[b][2]; b += 1
                    if y + hh <= 1 and (best is None or (y + hh, x) < best[:2]): best = (y + hh, x, y, ww, hh, r)
            if best is None: return None
            top, x, y, ww, hh, r = best; pos[i] = (x, y, r); ns = []
            for (sx, sy, sw) in sky:
                if sx + sw <= x + 1e-12 or sx >= x + ww - 1e-12: ns.append((sx, sy, sw)); continue
                if sx < x: ns.append((sx, sy, x - sx))
                if sx + sw > x + ww: ns.append((x + ww, sy, sx + sw - x - ww))
            ns.append((x, top, ww)); ns.sort(); sky = [ns[0]]
            for q in ns[1:]:
                l = sky[-1]
                if abs(l[1] - q[1]) < 1e-9: sky[-1] = (l[0], l[1], l[2] + q[2])
                else: sky.append(q)
        return pos
    ar = sum(a * b for a, b in R_); hi = 1.1 / math.sqrt(ar); lo = 0.; best = None
    for _ in range(13):
        k = (lo + hi) / 2 if best else hi * .85; p = attempt(k)
        if p: best, lo, bk = p, k, k
        else: hi = k
    for i, c in enumerate(cs):
        x, y, r = best[i]; turn = bool(r) != bool(c['rot']); h = np.ptp(np.concatenate(c['uv'])[:, 1]) * c['d'] * bk; c['out'] = []
        for u in c['uv']:
            q = (u - c['o']) * c['d'] * bk
            if turn: q = np.stack([h - q[:, 1], q[:, 0]], 1)
            c['out'].append(q + np.array([x, y]) + g / 2)
    return bk


# ---------------------------------------------------------------------------------------------------------------------
def scene_setup():
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.use_adaptive_sampling = False; c.use_denoising = False
    c.max_bounces = 0; c.sample_clamp_indirect = 0; sc.render.threads_mode = 'AUTO'; sc.view_settings.view_transform = 'Standard'
    if not sc.world: sc.world = bpy.data.worlds.new('w')
    return sc


def low_mesh(A, cs, part):
    V, F, U, src, n = [], [], [], [], 0
    seen = {}
    for c in cs:
        p = c['p']
        if p.part != part: continue
        if id(p) not in seen: seen[id(p)] = n; V.append(p.v); n += len(p.v)
        b = seen[id(p)]
        for i, uv in zip(c['f'], c['out']): F.append(tuple(a + b for a in p.f[i])); U.append(uv); src.append(p)
    return (np.concatenate(V) if V else np.zeros((0, 3))), F, U, src


def finish(A, bake=True, preview=None, only_preview=False, t0=None):
    name, fac = A.name, A.fac
    sc = scene_setup()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    air = getattr(A, 'air', False)
    # detailed version
    H = {}
    for part in A.parts:
        V, F, mi, rnd, smo, mats = world_mesh(A, part, False)
        if len(F): H[part] = mesh_obj('H_' + part, V, F, [smart(m, fac, A.zdust) for m in mats], mi, rnd, None, A.smooth, smo)
    th = sum(len(o.data.loop_triangles) or (o.data.calc_loop_triangles() or len(o.data.loop_triangles)) for o in H.values())
    if preview: render_preview(A, preview, H)
    if only_preview: print(f'{name}: {len(A.pieces)} pieces, detailed {th} triangles, {time.time() - t0:.1f}s'); return
    keep, tot, kept = cull(A, air)
    more = missed(A, keep, air) if name[:2] != 'm_' else {}; cs = charts(A, keep, air) + charts(A, more, air); k = pack(cs, A.size, 5)   # m_: rock walls, open at the back
    L = {}; info = {}
    for part in A.parts:
        V, F, U, src = low_mesh(A, cs, part)
        if not len(F): continue
        used = np.unique(np.concatenate([np.asarray(f) for f in F])); mp = np.full(len(V), -1); mp[used] = np.arange(len(used))
        F2 = [tuple(int(mp[a]) for a in f) for f in F]
        L[part] = mesh_obj('L_' + part, V[used], F2, None, None, None, np.concatenate(U), A.smooth, [q.smooth or A.smooth for q in src]); info[part] = src
    tris = export(A, L, info)
    print(f'{name}: {len(A.pieces)} pieces, detailed {th} tris, game {tris} tris, faces kept {kept}/{tot}, {len(cs)} charts, {k * A.size:.1f} px/unit, prep {time.time() - t0:.1f}s', flush=True)
    if not bake: return
    raw = do_bake(A, H, L); t1 = time.time()
    np.savez(os.path.join(RAW, name + '.npz'), **raw)
    compose(A, raw); print(f'{name}: done in {time.time() - t0:.1f}s', flush=True)


def do_bake(A, H, L):
    sc = bpy.context.scene; os.makedirs(RAW, exist_ok=True); W = A.size * 2; raw = {}
    im = {}
    bm = bpy.data.materials.new('bake'); bm.use_nodes = True; node = bm.node_tree.nodes.new('ShaderNodeTexImage'); bm.node_tree.nodes.active = node
    for o in L.values(): o.data.materials.clear(); o.data.materials.append(bm)
    # soft-shadow helpers (e.g. the disc of a turret above a hull)
    occ = []
    for r, h, c in A.occ:
        b = cfart.poly(24, r, 0, c.x, c.y); n = 24; V = [(x, y, c.z) for x, y in b] + [(x, y, c.z + h) for x, y in b]
        F = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
        o = mesh_obj('occ', V, F); occ.append(o)
    for o in L.values(): o.hide_render = False
    b = sc.render.bake; b.use_selected_to_active = True; b.cage_extrusion = A.ex; b.max_ray_distance = A.ex * 2.2; b.margin = 0; b.use_clear = False
    has_e = any(p.mat in cfart_glow() or p.mat in ('crystal', 'slurry') for p in A.pieces)
    for ps, spp, w in (('A', 3, W), ('B', 3, W), ('N', 3, W)) + ((('E', 2, W),) if has_e else ()) + (('P', 1, A.size // 2), ('T', 1, A.size // 2)):
        t = time.time(); img = bpy.data.images.new(ps, w, w, alpha=True, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; img.generated_color = (0, 0, 0, 0)
        node.image = img; use_pass(ps); sc.cycles.samples = spp
        for part, lo in L.items():
            for q, o in H.items(): o.hide_render = not (q == part or (part != 'body' and q == 'body'))
            for o in occ: o.hide_render = part != 'body'
            for q, o in L.items(): o.hide_render = q != part
            for o in bpy.data.objects: o.select_set(False)
            H[part].select_set(True); lo.select_set(True); bpy.context.view_layer.objects.active = lo
            bpy.ops.object.bake(type='NORMAL' if ps == 'N' else 'EMIT', normal_space='TANGENT', use_clear=False, margin=0, use_selected_to_active=True, cage_extrusion=A.ex, max_ray_distance=A.ex * 2.2)
        px = np.empty(w * w * 4, np.float32); img.pixels.foreach_get(px); raw[ps] = px.reshape(w, w, 4).astype(np.float16 if ps not in 'P' else np.float32); bpy.data.images.remove(img)
        print(f'  pass {ps} {time.time() - t:.1f}s', flush=True)
    # which texels belong to the model
    return raw


def cfart_glow(): return GLOW


def down(a, m):
    h, w = m.shape; a = a.reshape(h // 2, 2, w // 2, 2, -1); q = m.reshape(h // 2, 2, w // 2, 2, 1); s = q.sum((1, 3))
    return (a * q).sum((1, 3)) / np.maximum(s, 1e-6), s[..., 0] > 0


def fill(a, m):
    from scipy.ndimage import distance_transform_edt
    if m.all(): return a
    i = distance_transform_edt(~m, return_distances=False, return_indices=True); return a[i[0], i[1]]


def compose(A, raw):
    from PIL import Image
    from scipy.ndimage import gaussian_filter, zoom
    f32 = {k: v.astype(np.float32) for k, v in raw.items()}
    m = f32['A'][..., 3] > .5
    alb, m1 = down(f32['A'][..., :3], m.astype(np.float32)); B, _ = down(f32['B'][..., :3], m.astype(np.float32))
    n = f32['N'][..., :3] * 2 - 1; n, _ = down(n, m.astype(np.float32)); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
    alb, B, n = fill(alb, m1), fill(B, m1), fill(n, m1)
    ao = np.clip(B[..., 2:3], 0, 1)
    ao = gaussian_filter(ao, (.7, .7, 0))
    shade = 1 - .80 * (1 - ao) ** 1.15
    col = alb * shade * np.array([1., .985 + .015 * 1, .97 + .03]) ** (1 - ao)
    # half-size position and normal maps drive soot and spilled light
    mp = f32['P'][..., 3] > .5; P, T = fill((f32['P'][..., :3] - .5) * 400, mp), fill(f32['T'][..., :3] * 2 - 1, mp); h = A.size // 2
    if A.soots:
        k = np.ones((h, h), np.float32); tint = np.zeros(3)
        for c, r, s, cc in A.soots: d = np.linalg.norm(P - np.array(c), axis=-1); k *= 1 - s * np.clip(1 - d / r, 0, 1) ** 1.3; tint = np.array(cc)
        k = zoom(k, 2, order=1)[..., None]; col = col * k + tint * (1 - k) * .8
    # light: rgb = lamps in their own colour, a = lamps in the team's colour. Both also wash over the surfaces around them
    E = np.zeros((h, h, 4), np.float32); half = lambda q: q.reshape(h, 2, h, 2, -1).mean((1, 3))
    if 'E' in f32:
        e, _ = down(f32['E'][..., :3], m.astype(np.float32)); e = fill(e, m1); tm = np.clip(B[..., :1] * 4 - 3, 0, 1); E[..., :3] = half(e * (1 - tm)); E[..., 3:] = half(e.mean(-1, keepdims=True) * tm)
    if A.lights:
        lowc = half(col) * 1.1 + .02
        for c, mat, pw, r, part in A.lights:
            v = np.array(c) - P; d2 = (v ** 2).sum(-1); nl = np.clip((v * T).sum(-1) / np.sqrt(d2 + 1e-6), 0, 1); r2 = (r * 1.6 + .8) ** 2
            g = (.85 * pw * nl * r2 / (d2 + r2) * np.exp(-d2 / 120.))[..., None]
            if mat == 'glowT': E[..., 3:] += g * .78 * lowc.mean(-1, keepdims=True)
            else: E[..., :3] += g * np.array(GLOW[mat][1]) * lowc
    # hand-painted depth: undersides and low parts sink into shade, upward faces catch the sky
    zl, zh = np.percentile(P[..., 2][mp], (2, 98)) if mp.any() else (0, 1)
    lift = .80 + .16 * np.clip((P[..., 2] - zl) / max(zh - zl, 6), 0, 1) + .10 * np.clip(T[..., 2], -.6, 1); col = col * zoom(lift, 2, order=1)[..., None]
    # crisper paint: local contrast, as hand-finished game textures have
    lum = col.mean(-1, keepdims=True); col = col + (lum - gaussian_filter(lum, (2.4, 2.4, 0))) * .75
    to8 = lambda a: np.clip(a * 255 + .5, 0, 255).astype(np.uint8)
    os.makedirs(OUT, exist_ok=True); p = os.path.join(OUT, A.name)
    Image.fromarray(np.concatenate([to8(col), to8(B[..., :1])], -1), 'RGBA').save(p + '_c.webp', quality=88, alpha_quality=90, method=6, exact=True)
    Image.fromarray(np.concatenate([to8(n[..., :2] * .5 + .5), to8(B[..., 1:2])], -1)).save(p + '_n.jpg', quality=90, subsampling=0, optimize=True)
    if E.max() < .02: E = np.zeros((4, 4, 4), np.float32)
    Image.fromarray(to8(np.clip(E, 0, 1)), 'RGBA').save(p + '_e.webp', quality=86, alpha_quality=92, method=6, exact=True)


# ---------------------------------------------------------------------------------------------------------------------
def export(A, L, info):
    """models/NAME.glb: one mesh per moving part (positions relative to its pivot), all copies written out; named points as empty nodes.
    The game's axes: x = Blender x, y = Blender z, z = -Blender y."""
    bufs, views, accs, nodes, meshes = [], [], [], [], []; off = 0; total = 0

    def buf(a, target, ct, typ, norm=False, mm=False):
        nonlocal off
        b = a.tobytes(); b += b'\0' * (-len(b) % 4); views.append(dict(buffer=0, byteOffset=off, byteLength=len(b), target=target)); bufs.append(b); off += len(b)
        d = dict(bufferView=len(views) - 1, componentType=ct, count=len(a), type=typ)
        if norm: d['normalized'] = True
        if mm: d['min'], d['max'] = a.min(0).tolist(), a.max(0).tolist()
        accs.append(d); return len(accs) - 1
    for part, o in L.items():
        me = o.data; me.calc_loop_triangles(); nl = len(me.loops)
        co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
        lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv)
        cn = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
        uv = np.empty(nl * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2)
        nt = len(me.loop_triangles); lt = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', lt); lt = lt.reshape(-1, 3)
        pi = np.empty(nt, np.int32); me.loop_triangles.foreach_get('polygon_index', pi)
        src = info[part]; own = {}
        for i, p in enumerate(src): own.setdefault(id(p), (p, []))[1].append(i)
        piv = np.asarray(A.parts[part], np.float32); VP, VN, VU, IX = [], [], [], []; n = 0
        for p, polys in own.values():
            t = lt[np.isin(pi, polys)]; ls, inv = np.unique(t, return_inverse=True); inv = inv.reshape(-1, 3)
            c, q, u = co[lv[ls]], cn[ls], uv[ls]
            for m in p.inst:
                M3 = np.asarray(m.to_3x3(), np.float32); c2 = c @ M3.T + np.asarray(m.translation, np.float32) - piv; q2 = q @ M3.T; q2 /= np.linalg.norm(q2, axis=1, keepdims=True) + 1e-9
                VP.append(c2); VN.append(q2); VU.append(u); IX.append((inv[:, ::-1] if m.determinant() < 0 else inv) + n); n += len(c2)
        VP, VN, VU, IX = map(np.concatenate, (VP, VN, VU, IX))
        # join identical corners
        key = np.concatenate([np.round(VP * 512), np.round(VN * 100), np.round(VU * 8192)], 1).astype(np.int32); _, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
        inv = inv.ravel(); VP, VN, VU = VP[first], VN[first], VU[first]; IX = inv[IX]; IX = IX[(IX[:, 0] != IX[:, 1]) & (IX[:, 1] != IX[:, 2]) & (IX[:, 0] != IX[:, 2])]; total += len(IX)
        g = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1)
        nn = np.concatenate([np.round(np.clip(g(VN), -1, 1) * 127), np.zeros((len(VN), 1))], 1).astype(np.int8)
        a = dict(POSITION=buf(g(VP).astype('<f4'), 34962, 5126, 'VEC3', mm=True), NORMAL=buf(nn, 34962, 5120, 'VEC3', True), TEXCOORD_0=buf(np.round(np.clip(VU, 0, 1) * 65535).astype('<u2'), 34962, 5123, 'VEC2', True))
        views[accs[a['NORMAL']]['bufferView']]['byteStride'] = 4
        ii = IX.astype('<u2' if len(VP) < 65536 else '<u4').ravel(); ix = buf(ii, 34963, 5123 if len(VP) < 65536 else 5125, 'SCALAR')
        meshes.append(dict(name=part, primitives=[dict(attributes=a, indices=ix)])); nodes.append(dict(name=part, mesh=len(meshes) - 1, translation=[float(piv[0]), float(piv[2]), float(-piv[1])]))
    for k, v in A.points.items(): nodes.append(dict(name=k, translation=[round(v.x, 3), round(v.z, 3), round(-v.y, 3)]))
    js = dict(asset=dict(version='2.0', generator='crystal-front art kit'), extensionsUsed=['KHR_mesh_quantization'], extensionsRequired=['KHR_mesh_quantization'], scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, accessors=accs, bufferViews=views, buffers=[dict(byteLength=off)])
    j = json.dumps(js, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); b = b''.join(bufs)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, A.name + '.glb'), 'wb') as f: f.write(struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(b)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(b), 0x004E4942) + b)
    return total


def render_preview(A, path, H, views=((38, 54),), size=(840, 630), team=(.12, .37, .82), spp=10):
    """quick look at the detailed version from the game's camera angle"""
    sc = bpy.context.scene; use_pass('V')
    for m, t, *_ in PASS.values(): t.n['TEAMC'].outputs[0].default_value = (*team, 1)
    c = sc.cycles; c.samples = spp; c.max_bounces = 3; c.use_denoising = True
    try: c.denoiser = 'OPENIMAGEDENOISE'
    except Exception: c.use_denoising = False
    lo, hi = np.full(3, 1e9), np.full(3, -1e9)
    for o in H.values():
        o.hide_render = False; b = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]); lo, hi = np.minimum(lo, b.min(0)), np.maximum(hi, b.max(0))
    ctr, rad = (lo + hi) / 2, np.linalg.norm(hi - lo) / 2
    g = mesh_obj('ground', [(-900, -900, 0), (900, -900, 0), (900, 900, 0), (-900, 900, 0)], [(0, 1, 2, 3)]); gm = bpy.data.materials.new('g'); gm.use_nodes = True; gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.17, .135, .09, 1); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; g.data.materials.append(gm)
    if getattr(A, 'air', False): g.location.z = lo[2] - 14
    su = bpy.data.lights.new('sun', 'SUN'); su.energy = 4.6; su.angle = .02; su.color = (1, .94, .84); so = bpy.data.objects.new('sun', su); bpy.context.collection.objects.link(so)
    so.rotation_euler = Vector((-300, -260, 650)).to_track_quat('Z', 'Y').to_euler()
    w = sc.world; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.42, .52, .68, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
    cam = bpy.data.cameras.new('c'); cam.angle = math.radians(24); co = bpy.data.objects.new('c', cam); bpy.context.collection.objects.link(co); sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90
    for i, (yaw, pit) in enumerate(views):
        a, e = math.radians(yaw), math.radians(pit); d = rad / math.sin(math.radians(24 * size[1] / size[0]) / 2) * .86; di = Vector((math.cos(a) * math.cos(e), -math.sin(a) * math.cos(e), math.sin(e)))
        co.location = Vector(ctr) + di * d; co.rotation_euler = di.to_track_quat('Z', 'Y').to_euler(); cam.clip_end = d * 4
        sc.render.filepath = path if len(views) == 1 else path.replace('.jpg', f'_{i}.jpg'); bpy.ops.render.render(write_still=True)
    for o in (g, so, co): bpy.data.objects.remove(o)
    c.max_bounces = 0; c.use_denoising = False
