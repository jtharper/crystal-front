"""Build the Raspberry Pi deploy kit: dist/crystal-front-pi.zip
usage: npm run build && python3 tools/build_pi.py
The kit holds the website as made by tools/build-web.mjs (dist/web, with three.js served locally instead of from CDNs),
setup.sh (Caddy web server + firewall + automatic security updates), update.sh and README.md."""
import gzip, os, shutil, sys, zipfile

D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(D, 'dist', 'web')
OUT = os.path.join(D, 'dist', 'crystal-front-pi')
SITE = os.path.join(OUT, 'site')
if not os.path.exists(os.path.join(WEB, 'index.html')):
    sys.exit('Run `npm install && npm run build` first (dist/web is missing).')
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(WEB, SITE, ignore=shutil.ignore_patterns('_headers', '_redirects'))   # those two are for Cloudflare only

# --- pre-compressed copies (.gz) so the Pi never compresses on the fly ---
for root, _, files in os.walk(SITE):
    for f in files:
        if f.endswith(('.glb', '.js', '.css', '.html')):
            p = os.path.join(root, f); raw = open(p, 'rb').read()
            with gzip.open(p + '.gz', 'wb', compresslevel=9) as z: z.write(raw)
# --- scripts + docs ---
for f in ('setup.sh', 'update.sh', 'ddns-ionos.sh', 'README.md'):
    shutil.copy(os.path.join(D, 'tools', 'pi', f), os.path.join(OUT, f))
for f in ('setup.sh', 'update.sh', 'ddns-ionos.sh'):
    os.chmod(os.path.join(OUT, f), 0o755)

# --- zip (keeps the executable bit) ---
zp = os.path.join(D, 'dist', 'crystal-front-pi.zip')
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(OUT):
        for f in files:
            p = os.path.join(root, f); arc = os.path.relpath(p, os.path.dirname(OUT))
            zi = zipfile.ZipInfo.from_file(p, arc); zi.compress_type = zipfile.ZIP_DEFLATED
            with open(p, 'rb') as fh: z.writestr(zi, fh.read())
n = sum(len(fs) for _, _, fs in os.walk(SITE))
print('wrote', zp, os.path.getsize(zp) // 1024, 'KB,', n, 'site files')
