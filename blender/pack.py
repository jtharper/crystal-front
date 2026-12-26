"""Make the published textures of the models small.   python blender/pack.py [names...]
cfbake.py writes NAME_c.webp (colour) and NAME_n.jpg (normal + roughness) in high quality. This step
- compresses both the way the game downloads them (a normal map straight from the bake is twice the size for no visible gain)
- writes half-size copies, NAME_c2.webp and NAME_n2.jpg, for phones and for Low graphics.
make.py runs it after every bake; files that are already packed are left alone."""
import io, os, sys
from PIL import Image

M = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'models')
Q_N, Q_C = 76, 82


def write(p, im, **k):
    b = io.BytesIO(); im.save(b, **k); d = b.getvalue()
    with open(p + '.tmp', 'wb') as f: f.write(d)
    os.replace(p + '.tmp', p); return len(d)


def pack(name):
    c, n = os.path.join(M, name + '_c.webp'), os.path.join(M, name + '_n.jpg'); im = Image.open(n); im.load()
    if im.quantization[0][0] > 4 and os.path.exists(os.path.join(M, name + '_n2.jpg')): return None  # already done
    was = os.path.getsize(c) + os.path.getsize(n); col = Image.open(c); col.load(); half = lambda i: i.resize((i.size[0] // 2, i.size[1] // 2), Image.BOX)
    write(os.path.join(M, name + '_c2.webp'), half(col), format='WEBP', quality=84, alpha_quality=80, method=6, exact=True)
    write(os.path.join(M, name + '_n2.jpg'), half(im), format='JPEG', quality=80, subsampling=0, optimize=True)
    now = write(c, col, format='WEBP', quality=Q_C, alpha_quality=80, method=6, exact=True) + write(n, im, format='JPEG', quality=Q_N, subsampling=0, optimize=True)
    return was, now


def all_names(): return [f[:-6] for f in sorted(os.listdir(M)) if f.endswith('_n.jpg')]


if __name__ == '__main__':
    t = [0, 0]
    for k in sys.argv[1:] or all_names():
        r = pack(k)
        if r: t[0] += r[0]; t[1] += r[1]; print(k, r[0] // 1000, '->', r[1] // 1000, 'KB', flush=True)
    print('total', t[0] // 1000000, '->', t[1] // 1000000, 'MB')
