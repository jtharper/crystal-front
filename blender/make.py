"""Build game models.   python blender/make.py [names...] [--preview DIR] [--look]
no names = everything; --preview DIR also renders a picture of each; --look renders the picture only (no bake)"""
import importlib, os, re, sys, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models'))
import cfart, cfbake, lod, pack


def write_list():
    """keep ART_LIST in js/art.js equal to the models that are complete on disk"""
    m = os.path.join(cfart.HERE, '..', 'models'); js = os.path.join(cfart.HERE, '..', 'js', 'art.js')
    have = [f[:-7] for f in sorted(os.listdir(m)) if f.endswith('_c.webp') and all(os.path.exists(os.path.join(m, f[:-7] + e)) for e in ('.glb', '_n.jpg', '_e.webp'))]
    s = open(js).read(); t = re.sub(r"const ART_LIST=\('[^']*'\)", "const ART_LIST=('" + ' '.join(have) + "')", s)
    if t != s:
        with open(js + '.tmp', 'w') as f: f.write(t)
        os.replace(js + '.tmp', js)


def main():
    av = sys.argv[1:]; look = '--look' in av; prev = None
    if '--preview' in av: i = av.index('--preview'); prev = av[i + 1]; del av[i:i + 2]
    names = [x for x in av if not x.startswith('--')]; made = []
    for f in sorted(os.listdir(os.path.join(cfart.HERE, 'models'))):
        if not f.endswith('.py') or f.startswith('_'): continue
        for fn in getattr(importlib.import_module(f[:-3]), 'ALL', []):
            n = getattr(fn, 'model', fn.__name__)
            if names and not any(n == q or (q.endswith('*') and n.startswith(q[:-1])) for q in names): continue
            cfart.reset(); cfbake.PASS.clear()
            try: a = fn(); a.build(preview=os.path.join(prev, a.name + '.jpg') if prev else None, only_preview=look); made.append(n)
            except Exception: traceback.print_exc(); print('FAILED', n); continue
            try:
                if not look: lod.add(a.name); pack.pack(a.name)
            except Exception: traceback.print_exc(); print('FAILED', n)
    if not look: write_list()
    print('made', len(made), 'models')


main()
