"""The metal frames of the command console, one set for each faction, built like the models and photographed from straight above.
   python blender/ui.py [v s h] [pieces...]      writes tex/ui/F_PIECE.webp
One unit is two CSS pixels; pictures have four pixels per unit, enough for screens with double density.
  panel  back plate of the sidebar with its rail on the left, 160 wide, 540 tall (the page cuts it off where the sidebar ends)
  cap    beam that closes the sidebar at the bottom
  radar  bezel of the radar (142 square, hole 128)
  plate  general frame, stretched by its middle: edges 12
  btn, on  push button, dark and lit: edges 7
  bar, barOn  wide button of the main menu, dark and lit: left end with the arrow 22, right end with slots 40, edges 7
  card   recessed slot for a building or unit: edges 8
  cam    backdrop of the pictures on the build cards"""
import os, sys, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models'))
import bpy, numpy as np
from PIL import Image
import cfart, cfbake
from cfart import *
from cfbake import mesh_obj, scene_setup, smart, use_pass, world_mesh, PASS

OUT = os.path.join(cfart.HERE, '..', 'tex', 'ui')
PX = 4
# seen this close, the plates are larger and the metal cleaner than on a building; three lit surfaces for buttons
for f in 'vsh':
    for m in ('paint', 'paint2', 'paint3'): cfbake.FACT[f][m].update(panel=(34, 26) if f != 'h' else None, groove=.45, grime=.45, streak=.12)
cfbake.FACT['v']['paint'].update(col=(.60, .485, .30), col2=(.52, .41, .25)); cfbake.FACT['v']['paint2'].update(col=(.33, .335, .32), col2=(.28, .28, .27)); cfbake.FACT['s']['paint'].update(col=(.215, .20, .21), col2=(.17, .155, .165)); cfbake.FACT['s']['paint3'].update(col=(.46, .13, .10), col2=(.37, .10, .08))
for m, c in (('lit_v', (.96, .70, .22)), ('lit_s', (.86, .20, .10)), ('lit_h', (.66, .42, .98))): cfbake.COMMON[m] = dict(col=c, col2=tuple(q * .86 for q in c), rough=.38, wear=.12, edge=.8, grime=.2, streak=0, bump=0, var=.7)


def shoot(a, w, h, path, spp=20):
    """picture of what lies in x 0..w, y -h..0, from above, light from the upper left; empty places stay transparent"""
    sc = scene_setup()
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    V, F, mi, rnd, smo, mats = world_mesh(a, 'body', False); mesh_obj('ui', V, F, [smart(m, a.fac, 0.) for m in mats], mi, rnd, None, a.smooth, smo); use_pass('V')
    c = sc.cycles; c.samples = spp; c.max_bounces = 4; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; sc.render.film_transparent = True
    for (x, y, z), e, col, ang in (((-.52, .60, .60), 5.6, (1, .95, .86), .10), ((.7, -.35, .5), .55, (.55, .72, 1), .5)):
        L = bpy.data.lights.new('s', 'SUN'); L.energy = e; L.color = col; L.angle = ang; o = bpy.data.objects.new('s', L); bpy.context.collection.objects.link(o); o.rotation_euler = Vector((x, y, z)).to_track_quat('Z', 'Y').to_euler()
    # a sky that is bright at the top left gives polished edges something to reflect
    wd = sc.world; wd.use_nodes = True; t = wd.node_tree; bg = t.nodes['Background']; tc = t.nodes.new('ShaderNodeTexCoord'); g = t.nodes.new('ShaderNodeVectorMath'); g.operation = 'DOT_PRODUCT'; g.inputs[1].default_value = (-.55, .62, .56); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[0].color = (.05, .06, .075, 1); r.color_ramp.elements[1].position = 1.; r.color_ramp.elements[1].color = (1.5, 1.55, 1.7, 1)
    t.links.new(tc.outputs['Generated'], g.inputs[0]); t.links.new(g.outputs['Value'], r.inputs[0]); t.links.new(r.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .62
    cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = max(w, h); co = bpy.data.objects.new('c', cam); bpy.context.collection.objects.link(co); co.location = (w / 2, -h / 2, 200); cam.clip_end = 500; sc.camera = co
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = round(w * PX), round(h * PX), 100; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; tmp = path.replace('.webp', '.png'); sc.render.filepath = tmp; bpy.ops.render.render(write_still=True)
    im = Image.open(tmp).convert('RGBA'); os.remove(tmp); im.save(path, quality=84, method=6, alpha_quality=90); print(os.path.basename(path), im.size, os.path.getsize(path) // 1024, 'KB', flush=True)


def art(f, name): a = Art('ui_' + name + f, 1024, seed=sum(map(ord, name + f))); a.fac = f; a.smooth = 38; return a


# what each faction builds with: plate, trim, sunken ground, light, lit plate
ST = {'v': dict(plate='paint2', trim='paint', dark='gun', glow='glowO', lit='lit_v'), 's': dict(plate='paint', trim='paint3', dark='dark', glow='glowR', lit='lit_s'), 'h': dict(plate='paint3', trim='paint2', dark='dark', glow='glowV', lit='lit_h')}


def cut(x0, x1, y0, y1, c):
    """rectangle with its corners cut: c = one size, or (bottom left, bottom right, top right, top left)"""
    c = c if hasattr(c, '__len__') else (c,) * 4; P = []
    for (x, y), k, (ax, ay), (bx, by) in zip(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), c, ((0, 1), (-1, 0), (0, -1), (1, 0)), ((1, 0), (0, 1), (-1, 0), (0, -1))): P += [(x + ax * k, y + ay * k), (x + bx * k, y + by * k)] if k else [(x, y)]
    return P


def slab(a, P, z, h, mat, ch=.5, grow=0.):
    a.prism(P, h, (0, 0, z), ax='z', mat=mat, ch=ch)


def ring(a, P, Q, z, h, mat):
    """frame between two outlines with the same number of points: outer P, inner Q, with bevelled edges"""
    b = .9; lerpP = lambda A, B, t: [(x + (u - x) * t, y + (v - y) * t) for (x, y), (u, v) in zip(A, B)]; d = max(.01, min(math.dist(p, q) for p, q in zip(P, Q))); t = min(.45, b / d)
    a.loft([[(x, y, zz) for x, y in R0] for R0, zz in ((P, z), (P, z + h - b), (lerpP(P, Q, t), z + h), (lerpP(P, Q, 1 - t), z + h), (Q, z + h - b * 1.4), (Q, z))], mat, cap=(0, 0), smooth=20)


def bolt(a, x, y, z, r=.8, mat='steel'): a.cyl(r * 1.35, .25, (x, y, z), 'dark', seg=16); a.cyl(r, .7, (x, y, z), mat, seg=6, ch=.15, rot=(0, 0, (x * 37 + y * 11) % 60))


def lamp(a, x, y, z, w, l, glow): a.prism(cut(x - w / 2 - .8, x + w / 2 + .8, y - l / 2 - .8, y + l / 2 + .8, .8), .8, (0, 0, z), ax='z', mat='dark'); a.box(w, l, .5, (x, y, z + .7), glow, ch=.15)


def blade(a, x, y, l, w, z, h, mat, rz=0):
    """long claw lying flat, pointing up (local +y)"""
    with a.at(x, y, z, rz=rz): a.hull([(-w / 2, 0, 0), (w / 2, 0, 0), (0, l, 0), (0, 0, h), (0, l * .55, h * .8), (-w * .4, -l * .10, 0), (w * .4, -l * .10, 0)], mat)


def horn(a, P, r, mat, z=0.):
    """curved tapering tusk along points (x, y, thickness 0..1)"""
    from grown import tusk
    tusk(a, [(x, y, z + r * k * .8) for x, y, k in P], r, .25, mat)


def panel(f):
    a = art(f, 'panel'); s = ST[f]; W, H = 160., 540.; g = random.Random(5)
    slab(a, cut(9, W, -H, 0, 0), 0, 2, s['dark'], .3)
    if f == 'v':
        y = -1.
        for k, h in enumerate((22, 30, 44, 26, 38, 30, 48, 26, 34, 44, 28, 40, 36, 30, 46, 40)):
            xs = [13.5, 13.5 + (W - 15) * (.36, .62, .5, .28)[k % 4], W - 1]
            for x0, x1 in zip(xs, xs[1:]): slab(a, cut(x0 + .4, x1 - .4, y - h + .4, y - .4, (0, 2.4, 0, 0) if k % 2 else (0, 0, 2.4, 0)), 2, .9, s['plate'], .35); [bolt(a, x, yy, 2.9, .6) for x in (x0 + 2.4, x1 - 2.6) for yy in (y - 2.6, y - h + 2.6)]
            if k % 3 == 2: a.vent(26, 9, 5, (W - 30, y - h / 2, 2.9), 'dark', 'gun', .4)
            y -= h
        for k in range(9):
            y = -60 * k; slab(a, cut(.8, 13, y - 58.6, y - .8, (3.4, 0, 0, 3.4) if k % 2 else (1.6, 0, 0, 5)), 1, 5.4, 'paint', 1.1); slab(a, cut(3.6, 10.4, y - 40, y - 20, 1.4), 6.2, .7, 'gun', .3); a.vent(5, 17, 9, (7, y - 30, 6.9), 'dark', None, .5); [bolt(a, 7, yy, 6.4, 1.0) for yy in (y - 9, y - 51)]; a.box(9.6, 1.4, .3, (7, y - 14.6, 6.3), 'haz') if k % 3 == 0 else None; lamp(a, 7, y - 45.6, 6.3, 5, 1.6, s['glow']); a.box(12, 2.4, 4.4, (7, y, .6), 'gun', ch=.3); a.pipe([(3.6, y + 4, 4), (3.6, y - 4, 4)], .9, 'rubber', n=8)
    elif f == 's':
        y = -1.
        for k, h in enumerate((36, 52, 30, 60, 40, 48, 34, 58, 44, 52, 38, 60)):
            m = lerp(16, W, (.55, .34, .7)[k % 3]); sk = 8 if k % 2 else -8; a.prism([(12.5, y - h + .5), (m - .6 - sk, y - h + .5), (m - .6 + sk, y - .5), (12.5, y - .5)], .9, (0, 0, 2), ax='z', mat='paint', ch=.35); a.prism([(m + .6 - sk, y - h + .5), (W - 1, y - h + .5), (W - 1, y - .5), (m + .6 + sk, y - .5)], .9, (0, 0, 2), ax='z', mat='paint2' if k % 4 == 1 else 'paint', ch=.35)
            if k % 3 == 1: [a.prism([(W - 34 + 5 * i, y - h * .7), (W - 32 + 5 * i, y - h * .7), (W - 27 + 5 * i, y - h * .3), (W - 29 + 5 * i, y - h * .3)], .5, (0, 0, 2.8), ax='z', mat='black') for i in range(5)]
            y -= h
        for k in range(9):
            y = -60 * k; a.prism([(4, y - 60), (13, y - 60), (13, y), (6.4, y), (1.4, y - 12), (4.6, y - 22)], 4.6, (0, 0, 1), ax='z', mat='paint', ch=1.0); a.prism([(6.6, y - 54), (9.4, y - 54), (9.4, y - 12), (7.8, y - 8), (6.6, y - 14)], .8, (0, 0, 5.4), ax='z', mat='paint3', ch=.3); blade(a, 5.4, y - 46, 36, 6.4, 5.0, 4.4, 'gun'); lamp(a, 11.4, y - 34, 5.4, .9, 26, s['glow']); bolt(a, 10, y - 3.6, 5.5, .9)
    else:
        for k in range(14):
            y = -40 * k; a.hull([(12, y - 39, 2), (W - 1, y - 39, 2), (12, y - 1, 2), (W - 1, y - 1, 2), (22, y - 32, 3.8), (W - 12, y - 32, 3.8), (22, y - 8, 3.8), (W - 12, y - 8, 3.8)], 'paint3' if k % 2 else 'paint', ch=.8); horn(a, [(14, y - 1, .6), (60, y + 1.4, 1), (120, y - .6, .9), (W - 2, y + .6, .5)], 1.5, 'paint2', 2.4)
        for k in range(10):
            y = -56 * k; horn(a, [(11, y + 4, 1), (5.4, y - 14, .95), (4.4, y - 34, .75), (8, y - 54, .3)], 4.0, 'paint2', 1.6); a.sph(2.3, (11.4, y - 26, 3.4), s['glow'], 16, sc=(1, 1.7, .7)); a.torus(2.7, .7, (11.4, y - 26, 3.6), 'paint3', 20, 8); a.hull([(9, y - 56, 1), (15, y - 56, 1), (9, y, 1), (15, y, 1), (11, y - 50, 4), (13.6, y - 50, 4), (11, y - 5, 4), (13.6, y - 5, 4)], 'paint', ch=.6)
    return a, W, H


def cap(f):
    a = art(f, 'cap'); s = ST[f]; W, H = 160., 16.
    if f == 'v':
        slab(a, cut(1, W, -15, -1, (6, 0, 0, 2)), 0, 5.6, 'paint', 1.2); slab(a, cut(16, W - 8, -11.4, -4.6, 1.4), 5.4, .8, 'gun', .3); a.haz(56, 3.4, (52, -8, 6.3), (0, 0, 0)); [bolt(a, x, -8, 5.7, 1.1) for x in (9, W - 4)]; [lamp(a, 96 + 9 * i, -8, 6.2, 4.4, 1.7, s['glow']) for i in range(5)]
    elif f == 's':
        a.prism([(3, -2), (W, -2), (W, -11), (70, -11), (58, -15), (14, -15)], 5, (0, 0, 0), ax='z', mat='paint', ch=1.1); a.prism([(16, -5), (W - 6, -5), (W - 6, -8.4), (72, -8.4), (60, -12), (22, -12)], .8, (0, 0, 4.8), ax='z', mat='paint3', ch=.3); [blade(a, 80 + 13 * i, -11, 11, 4.4, 5, 3.6, 'gun', 180 + 60) for i in range(6)]; lamp(a, 40, -8.4, 5.6, 26, 1., s['glow'])
    else:
        a.hull([(2, -9, 0), (W, -14, 0), (W, -2, 0), (6, -2, 0), (10, -14, 0), (12, -8, 5), (W - 4, -9, 5.4), (W - 4, -5, 5.4)], 'paint3', ch=.9); horn(a, [(6, -8, .3), (40, -13, .9), (90, -10.6, 1), (W - 1, -12, .8)], 2.4, 'paint2', 2); [a.sph(1.7, (50 + 16 * i, -5.6, 5), s['glow'], 14, sc=(1.5, 1, .7)) for i in range(6)]
    return a, W, H


def radar(f):
    a = art(f, 'radar'); s = ST[f]; W = 142.; i = 7.; I = cut(i, W - i, -W + i, -i, .01)
    if f == 'v':
        ring(a, cut(1, W - 1, -W + 1, -1, 5), cut(i - .4, W - i + .4, -W + i - .4, -i + .4, .8), 0, 4, 'paint2'); ring(a, cut(i - 1.4, W - i + 1.4, -W + i - 1.4, -i + 1.4, 1.2), cut(i, W - i, -W + i, -i, .6), 0, 3, 'gun')
        for x, y, r in ((0, 0, 0), (W, 0, -90), (W, -W, 180), (0, -W, 90)):
            with a.at(x, y, 0, rz=r): a.prism([(.4, -5.6), (5.6, -.4), (26, -.4), (22.6, -5.4), (8.4, -5.4), (5.4, -8.4), (5.4, -22.6), (.4, -26)], 6, (0, 0, 0), ax='z', mat='paint', ch=.9); bolt(a, 5.0, -5.0, 6, 1.1); a.box(6, 1.5, .3, (15.4, -2.9, 5.95), 'haz'); a.box(1.5, 6, .3, (2.9, -15.4, 5.95), 'haz')
        for x, y, r in ((W / 2, 0, 0), (W / 2, -W, 180), (0, -W / 2, 90), (W, -W / 2, -90)):
            with a.at(x, y, 0, rz=r): a.prism([(-17, -.6), (17, -.6), (14, -5.6), (-14, -5.6)], 5.4, (0, 0, 0), ax='z', mat='paint2', ch=.6); lamp(a, 0, -3.2, 5.2, 14, 1.3, s['glow']); [bolt(a, 11.4 * q, -3.2, 5.4, .6) for q in (-1, 1)]
    elif f == 's':
        ring(a, cut(1.4, W - 1.4, -W + 1.4, -1.4, 4), cut(i - .4, W - i + .4, -W + i - .4, -i + .4, .6), 0, 4, 'paint'); ring(a, cut(i - 1.2, W - i + 1.2, -W + i - 1.2, -i + 1.2, 1), cut(i, W - i, -W + i, -i, .5), 0, 3, 'paint3')
        for x, y, r in ((0, 0, 0), (W, 0, -90), (W, -W, 180), (0, -W, 90)):
            with a.at(x, y, 0, rz=r): a.prism([(0, 0), (30, -3.6), (20, -5.6), (8.6, -5.8), (5.8, -8.6), (5.6, -20), (3.6, -30)], 5.4, (0, 0, 0), ax='z', mat='paint', ch=.8); blade(a, 6.6, -3.1, 20, 3.0, 5.2, 2.8, 'gun', -92); blade(a, 3.1, -6.6, 20, 3.0, 5.2, 2.8, 'gun', 182); a.sph(1.5, (3.7, -3.7, 5.4), s['glow'], 14, sc=(1, 1, .7)); a.torus(1.9, .5, (3.7, -3.7, 5.6), 'gun', 18, 7)
        for x, y, r in ((W / 2, 0, 0), (W / 2, -W, 180), (0, -W / 2, 90), (W, -W / 2, -90)):
            with a.at(x, y, 0, rz=r): lamp(a, 0, -3.3, 3.8, 34, .8, s['glow']); [blade(a, 20 * q, -3.2, 9, 3, 3.8, 2.4, 'gun', -90 * q) for q in (-1, 1)]
    else:
        ring(a, cut(2.4, W - 2.4, -W + 2.4, -2.4, 6), cut(i - .4, W - i + .4, -W + i - .4, -i + .4, .8), 0, 4, 'paint3')
        for x, y, r in ((0, 0, 0), (W, 0, -90), (W, -W, 180), (0, -W, 90)):
            with a.at(x, y, 0, rz=r): horn(a, [(4.4, -4.4, 1), (20, -2.6, 1), (46, -3.8, .8), (68, -3.0, .35)], 2.5, 'paint2', 2.2); horn(a, [(4.4, -4.4, 1), (2.6, -20, 1), (3.8, -46, .8), (3.0, -68, .35)], 2.5, 'paint2', 2.2); a.sph(3.6, (5, -5, 3.6), 'paint', 20, sc=(1, 1, .8)); a.sph(1.9, (5, -5, 5.6), s['glow'], 16, sc=(1, 1, .7)); a.torus(2.2, .55, (5, -5, 6), 'paint2', 20, 8)
        for x, y, r in ((W / 2, 0, 0), (W / 2, -W, 180), (0, -W / 2, 90), (W, -W / 2, -90)):
            with a.at(x, y, 0, rz=r): [a.sph(1.0, (6.5 * q, -4.3, 4.4), s['glow'], 12, sc=(1.9, 1, .7)) for q in (-3, -2, -1, 0, 1, 2, 3)]
    return a, W, W


def plate(f):
    a = art(f, 'plate'); s = ST[f]; W = 80.; slab(a, cut(3, W - 3, -W + 3, -3, 3), 0, 1.2, 'dark' if f != 'v' else 'gun', .2)
    if f == 'v':
        ring(a, cut(.6, W - .6, -W + .6, -.6, 3.4), cut(4, W - 4, -W + 4, -4, 1.6), 0, 3.6, 'paint2')
        for x, y, r in ((0, 0, 0), (W, 0, -90), (W, -W, 180), (0, -W, 90)):
            with a.at(x, y, 0, rz=r): a.prism([(.3, -4), (4, -.3), (11.6, -.3), (9.6, -3.4), (5, -3.4), (3.4, -5), (3.4, -9.6), (.3, -11.6)], 4.8, (0, 0, 0), ax='z', mat='paint', ch=.6); bolt(a, 3.4, -3.4, 4.8, .7)
    elif f == 's':
        ring(a, cut(.8, W - .8, -W + .8, -.8, 3), cut(3.8, W - 3.8, -W + 3.8, -3.8, 1.2), 0, 3.4, 'paint')
        for x, y, r in ((0, 0, 0), (W, 0, -90), (W, -W, 180), (0, -W, 90)):
            with a.at(x, y, 0, rz=r): a.prism([(.2, -.2), (11.8, -1.8), (8, -3.6), (4.6, -3.8), (3.8, -4.6), (3.6, -8), (1.8, -11.8)], 4.4, (0, 0, 0), ax='z', mat='paint3', ch=.5); blade(a, 3.4, -2.0, 8, 1.9, 4.2, 1.8, 'gun', -93); blade(a, 2.0, -3.4, 8, 1.9, 4.2, 1.8, 'gun', 183)
    else:
        ring(a, cut(1.2, W - 1.2, -W + 1.2, -1.2, 4), cut(4, W - 4, -W + 4, -4, 2.4), 0, 3.2, 'paint3')
        for x, y, r in ((0, 0, 0), (W, 0, -90), (W, -W, 180), (0, -W, 90)):
            with a.at(x, y, 0, rz=r): horn(a, [(2.8, -2.8, 1), (7, -1.8, .9), (11.6, -2.6, .2)], 1.6, 'paint2', 1.8); horn(a, [(2.8, -2.8, 1), (1.8, -7, .9), (2.6, -11.6, .2)], 1.6, 'paint2', 1.8); a.sph(1.7, (3, -3, 3.4), s['glow'], 14, sc=(1, 1, .7))
    return a, W, W


def button(f, on):
    a = art(f, 'on' if on else 'btn'); s = ST[f]; W, H = 28., 26.; c = 2.6 if f != 'h' else 4.; slab(a, cut(.4, W - .4, -H + .4, -.4, c), 0, 1.4, 'dark', .3)
    if on: ring(a, cut(.9, W - .9, -H + .9, -.9, c), cut(2.2, W - 2.2, -H + 2.2, -2.2, c * .8), .8, 1.6, s['glow'])
    P = cut(2.2, W - 2.2, -H + 2.2, -2.2, c * .85); a.frus(P, cut(3.8, W - 3.8, -H + 3.8, -3.8, c * .7), 1, 3.6, s['lit'] if on else s['plate'], ch=.35)
    if f == 'v' and not on: [bolt(a, x, y, 3.6, .45) for x in (5.4, W - 5.4) for y in (-5.4, -H + 5.4)]
    if f == 's' and not on: [a.prism([(4.6, y), (W - 4.6, y), (W - 5.4, y - .7), (5.4, y - .7)], .25, (0, 0, 3.6), ax='z', mat='paint3') for y in (-5, -H + 5.6)]
    return a, W, H


def bar(f, on):
    a = art(f, 'barOn' if on else 'bar'); s = ST[f]; W, H = 168., 28.; c = (2.6, 8., 2.6, 2.6) if f != 'h' else (5., 9., 5., 5.); slab(a, cut(.4, W - .4, -H + .4, -.4, c), 0, 1.4, 'dark', .3)
    if on: ring(a, cut(.9, W - .9, -H + .9, -.9, c), cut(2.1, W - 2.1, -H + 2.1, -2.1, tuple(q * .85 for q in c)), .8, 1.5, s['glow'])
    k = tuple(q * .82 for q in c); lit = s['lit'] if on else s['plate']; end = [(2.2, -2.2 - k[3]), (2.2, -H + 2.2 + k[0]), (2.2 + k[0], -H + 2.2), (15.4, -H + 2.2), (20.4, -2.2), (2.2 + k[3], -2.2)]; mid = [(17., -H + 2.2), (W - 2.2 - k[1], -H + 2.2), (W - 2.2, -H + 2.2 + k[1]), (W - 2.2, -2.2 - k[2]), (W - 2.2 - k[2], -2.2), (22., -2.2)]
    def inner(P, d):
        """the outline moved inwards by d"""
        o = []; n = len(P)
        for i in range(n):
            (x0, y0), (x1, y1), (x2, y2) = P[i - 1], P[i], P[(i + 1) % n]; a1, a2 = math.atan2(y1 - y0, x1 - x0) + math.pi / 2, math.atan2(y2 - y1, x2 - x1) + math.pi / 2; q = d / max(.3, math.cos((a2 - a1 + math.pi) % (2 * math.pi) / 2 - math.pi / 2)); m = (math.cos(a1) + math.cos(a2), math.sin(a1) + math.sin(a2)); l = math.hypot(*m) or 1.; o.append((x1 + m[0] / l * q, y1 + m[1] / l * q))
        return o
    a.frus(end, inner(end, 1.5), 1, 3.8, s['trim'] if not on else lit, ch=.35); a.frus(mid, inner(mid, 1.5), 1, 3.6, lit, ch=.35); dk = 'dark' if f != 's' else 'gun'
    for i in range(4): x = W - 34. + i * 5.4; a.prism([(x, -H + 7.4), (x + 2.4, -H + 7.4), (x + 6.6, -7.4), (x + 4.2, -7.4)], .22, (0, 0, 3.6), ax='z', mat=dk)          # slanting slots at the right end
    a.prism([(24.6, -H + 5.2), (W - 42, -H + 5.2), (W - 41, -H + 4.6), (24.4, -H + 4.6)], .16, (0, 0, 3.6), ax='z', mat=dk)
    if f == 'v': [bolt(a, x, y, z, .5) for x, y, z in ((5.6, -5.6, 3.8), (5.6, -H + 5.8, 3.8), (W - 6., -6., 3.6), (26., -5.6, 3.6))]
    if f == 's': blade(a, W - 2.4, -5.2, 9., 2.2, 3.4, 1.7, 'gun', 90); blade(a, 4.4, -H + 4.6, 9., 2.2, 3.6, 1.7, 'gun', -90)
    if f == 'h': horn(a, [(4.6, -H + 6, 1), (3.4, -H / 2, .9), (5.2, -5, .2)], 1.5, 'paint2', 2.6); horn(a, [(W - 5, -5, 1), (W - 3.6, -H / 2, .9), (W - 5.6, -H + 8.4, .2)], 1.5, 'paint2', 2.6)
    return a, W, H


def card(f):
    a = art(f, 'card'); s = ST[f]; W = 64.; c = 3. if f != 'h' else 5.; ring(a, cut(.4, W - .4, -W + .4, -.4, c), cut(2.6, W - 2.6, -W + 2.6, -2.6, c * .7), 0, 2.4, s['plate'] if f != 'h' else 'paint'); ring(a, cut(2.4, W - 2.4, -W + 2.4, -2.4, c * .72), cut(3.2, W - 3.2, -W + 3.2, -3.2, c * .6), 0, 1.2, 'steel' if f == 'v' else 'paint3')
    if f == 'v': [bolt(a, x, y, 2.3, .5) for x in (2.4, W - 2.4) for y in (-2.4, -W + 2.4)]
    if f == 's': [blade(a, x, y, 5, 1.4, 2.2, 1.4, 'gun', r) for x, y, r in ((2, -1.6, -90), (W - 2, -W + 1.6, 90))]
    if f == 'h': [a.sph(.9, (x, y, 2.2), s['glow'], 10, sc=(1, 1, .7)) for x in (2.8, W - 2.8) for y in (-2.8, -W + 2.8)]
    return a, W, W


def cam(f):
    """what stands behind the pictures on the build cards: ground that fades into haze, far ridges and a sky in the mood of the faction"""
    from scipy.ndimage import gaussian_filter, map_coordinates
    W, H, hz = 360, 288, 78; rs = np.random.RandomState(7 + ord(f)); y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    def noise(sx, sy, n=1024): a = gaussian_filter(rs.rand(n, n), (sy, sx), mode='wrap'); a -= a.min(); return a / a.max()
    top, hor, rid, far, near, sun = {'v': ((.13, .19, .27), (.86, .72, .48), (.36, .35, .34), (.55, .45, .32), (.17, .14, .105), (1, .86, .55)), 's': ((.05, .025, .03), (.80, .27, .12), (.17, .06, .05), (.40, .15, .09), (.085, .06, .055), (1, .42, .18)), 'h': ((.045, .04, .11), (.50, .36, .72), (.16, .11, .26), (.27, .22, .40), (.07, .08, .095), (.72, .55, 1))}[f]
    mix3 = lambda a, b, t: np.asarray(a)[None, None] * (1 - t[..., None]) + np.asarray(b)[None, None] * t[..., None]; C = mix3(top, hor, np.clip(y / hz, 0, 1) ** 1.7)
    q = 26. / np.maximum(hz + 10 - y, 4); n1, n2 = noise(22, 9), noise(7, 3); cl = np.zeros((H, W), np.float32); u, v = (x - W / 2) * q * 1.2 + 400, q * 150
    for n, k in ((n1, .65), (n2, .35)): cl += k * map_coordinates(n, [v % 1024, u % 1024], order=1, mode='wrap')
    cl = np.clip((cl - .47) * 5, 0, 1) * (y < hz) * np.clip((hz - y) / 26, 0, 1); C = C * (1 - .5 * cl[..., None]) + np.asarray(hor) * .55 * (.5 * cl[..., None]); d = np.hypot((x - W * .24) / 1.3, y - hz * .82); C += np.asarray(sun) * (.42 * np.exp(-(d / 46) ** 1.3))[..., None]
    for h, s, k, sd in ((19, 34, .42, 1), (10, 17, .78, 2)):
        r = gaussian_filter(np.random.RandomState(sd * 5 + ord(f)).rand(W + 400), s / 5)[200:-200]; r = (r - r.min()) / (r.max() - r.min()); t = np.clip(y - (hz - h * (.25 + r[None])) + .5, 0, 1); C = C * (1 - t[..., None]) + mix3(hor, rid, np.full((H, W), k)) * t[..., None]
    g = np.clip((y - hz) / (H - hz), 0, 1); q = 90. / np.maximum(y - hz + 9, 1); n1, n2 = noise(5, 5), noise(1.6, 1.6); u, v = (x - W / 2) * q * .8 + 500, q * 95; a = .6 * map_coordinates(n1, [v % 1024, u % 1024], order=1, mode='wrap') + .4 * map_coordinates(n2, [v * 1.7 % 1024, u * 1.7 % 1024], order=1, mode='wrap')
    G = mix3(far, near, np.clip(g * 1.5, 0, 1) ** .55) * (.55 + .95 * np.clip((a - .30) * 2.3, 0, 1.4))[..., None]; t = np.clip(y - hz + .5, 0, 1); C = C * (1 - t[..., None]) + G * t[..., None]; C = C * (1 - .55 * np.exp(-((y - hz) / 13.) ** 2))[..., None] + np.asarray(hor) * (.55 * np.exp(-((y - hz) / 13.) ** 2) * .86)[..., None]
    if f == 'h': C += np.asarray((.05, .34, .15)) * (np.clip((map_coordinates(n1, [(v * .5 + 90) % 1024, (u * .5) % 1024], order=1, mode='wrap') - .60) * 5, 0, 1) * t * np.exp(-((g - .3) / .3) ** 2) * .55)[..., None]
    C *= (1 - .50 * np.clip(np.hypot((x - W / 2) / W * 1.7, (y - H * .46) / H * 1.7) - .45, 0, 1))[..., None]; C = np.stack([gaussian_filter(C[..., i], .7) for i in range(3)], -1); path = os.path.join(OUT, f + '_cam.webp'); Image.fromarray((np.clip(C, 0, 1) * 255 + .5).astype(np.uint8)).save(path, quality=80, method=6); print(os.path.basename(path), (W, H), os.path.getsize(path) // 1024, 'KB', flush=True)


PIECES = {'panel': panel, 'cap': cap, 'radar': radar, 'plate': plate, 'btn': lambda f: button(f, False), 'on': lambda f: button(f, True), 'bar': lambda f: bar(f, False), 'barOn': lambda f: bar(f, True), 'card': card}
if __name__ == '__main__':
    av = sys.argv[1:]; F = [x for x in av if x in ('v', 's', 'h')] or ['v', 's', 'h']; N = [x for x in av if x in PIECES or x == 'cam'] or [*PIECES, 'cam']; os.makedirs(OUT, exist_ok=True)
    for f in F:
        if 'cam' in N: cam(f)
        for n in N:
            if n == 'cam': continue
            cfart.reset(); PASS.clear(); a, w, h = PIECES[n](f); shoot(a, w, h, os.path.join(OUT, f'{f}_{n}.webp'))
