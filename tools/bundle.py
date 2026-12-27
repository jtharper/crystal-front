"""Pack the website into one self-contained HTML file (for the iOS app or offline play): scripts, styles, fonts, models,
textures, films and voices are all inside, nothing is downloaded.
usage: npm run build && python3 tools/bundle.py [out.html] [--full]
Half-size model textures (what phones use) go in by default; --full adds the full-size ones for big screens."""
import base64, os, re, sys

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(D, 'dist', 'web')
args = [a for a in sys.argv[1:] if not a.startswith('--')]
full = '--full' in sys.argv
out = args[0] if args else os.path.join(D, 'dist', 'crystal-front.html')
if not os.path.exists(os.path.join(WEB, 'index.html')):
    sys.exit('Run `npm install && npm run build` first (dist/web is missing).')
MIME = {'.glb': 'model/gltf-binary', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2', '.mp3': 'audio/mpeg'}
read = lambda *p: open(os.path.join(WEB, *p), encoding='utf-8').read()
b64 = lambda *p: base64.b64encode(open(os.path.join(WEB, *p), 'rb').read()).decode()

html = read('index.html')
def style(m):
    css = re.sub(r'url\(["\']?(?:\.\./)?(fonts/[^"\')]+)["\']?\)', lambda f: 'url(data:font/woff2;base64,' + b64(f.group(1)) + ')', read(*m.group(1).split('/')))
    return '<style>\n' + css + '</style>'
html = re.sub(r'<link rel="stylesheet" href="(css/[^"]+)">', style, html)
assert 'rel="stylesheet"' not in html, 'a style sheet was left out'
html = re.sub(r'<link rel="preload"[^>]*>\n?', '', html)   # everything is inside already

# models and pictures: kept as text until the game asks for them
files = []
for d in ('models', 'tex', 'voice'):
    for root, _, names in os.walk(os.path.join(WEB, d)):
        for n in sorted(names):
            p = os.path.relpath(os.path.join(root, n), WEB).replace(os.sep, '/')
            small = re.sub(r'_c\.webp$', '_c2.webp', re.sub(r'_n\.jpg$', '_n2.jpg', p))
            if not full and small != p and os.path.exists(os.path.join(WEB, small)):
                continue
            files.append(p)
store = ''.join('<script type="text/plain" data-file="%s">%s</script>\n' % (p, b64(p)) for p in files)

# the game asks for files by address (fetch, or the src of a picture): answer from the store above
shim = """<script>
(()=>{'use strict';
  const M=%s,S={},ask=window.fetch.bind(window);
  for(const e of document.querySelectorAll('script[data-file]'))S[e.dataset.file]=e;
  const find=u=>{let k=String(u&&u.url||u).split('?')[0].replace(/[^/]+\\/\\.\\.\\//g,'');if(!S[k])k=k.replace(/_c\\.webp$/,'_c2.webp').replace(/_n\\.jpg$/,'_n2.jpg');return S[k]?k:null};
  const data=k=>'data:'+(M[k.slice(k.lastIndexOf('.'))]||'application/octet-stream')+';base64,'+S[k].textContent;
  window.fetch=(u,o)=>{const k=find(u);return k?ask(data(k)):ask(u,o)};
  const src=Object.getOwnPropertyDescriptor(HTMLImageElement.prototype,'src');
  Object.defineProperty(HTMLImageElement.prototype,'src',Object.assign({},src,{set(v){const k=find(v);src.set.call(this,k?data(k):v)}}));
})();
</script>
""" % repr(MIME)

def inline(m):
    s = read(*m.group(1).split('/'))
    return '<script>\n' + s.replace('</script', '<\\/script') + '\n</script>'
first = re.search(r'<script src="', html).start()
head, tail = html[:first], html[first:]
tail = re.sub(r'<script src="([^":]+)"></script>', inline, tail)
assert 'src="js/' not in tail and 'src="http' not in tail
html = head + store + shim + tail
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
open(out, 'w', encoding='utf-8').write(html)
print('wrote', out, round(len(html) / 1048576, 1), 'MB,', len(files), 'files inside')
