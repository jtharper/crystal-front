// Takes the pictures of the maps shown in the lobby and on the loading screen: the real battlefield seen from straight above.
//   npm run build && node tools/map-photos.mjs [map keys...]      (needs playwright; writes tex/maps/KEY.webp)
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath } from 'node:url';

const { chromium } = createRequire(import.meta.url)('playwright');
const ROOT = path.dirname(path.dirname(fileURLToPath(import.meta.url))), WEB = path.join(ROOT, 'dist', 'web'), OUT = path.join(ROOT, 'tex', 'maps');
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.glb': 'model/gltf-binary', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => {
  const f = path.join(WEB, decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/\/$/, '/index.html'));
  if (!f.startsWith(WEB) || !fs.existsSync(f)) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});
await new Promise(ok => srv.listen(0, ok));
fs.mkdirSync(OUT, { recursive: true });
const br = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await br.newPage({ viewport: { width: 800, height: 450 } });
pg.on('pageerror', e => console.error('page error:', e.message));
await pg.goto(`http://localhost:${srv.address().port}/?nodraw`);
await pg.waitForFunction(() => window.__cf && __cf.get().state === 'menu', null, { timeout: 60000 });
const want = process.argv.slice(2), maps = await pg.evaluate(() => { setGfx('high'); return MAPS.map(m => m.key); });
for (const [i, key] of maps.entries()) {
  if (want.length && !want.includes(key)) continue;
  await pg.evaluate(i => { pickMap = i; pickWx = 'clear'; __cf.start('normal', { seed: 0x51ed + i * 977, map: i, facs: [0, 1], cols: [0, 1], corners: [0, 1], ai: [false, false] }); __cf.reveal(); }, i);
  await pg.waitForFunction(() => groundReady() && scnReady(), null, { timeout: 60000 }); await pg.waitForTimeout(400);
  const url = await pg.evaluate(() => {
    SMOULD.length = 0;                                              // no smoke over the ruins
    __cf.draw();                                                    // builds what appears on the first frame
    for (const [, r] of ents) if (r.e.side >= 0) r.g.visible = false; // no players yet
    for (const b of BATCH) {                                        // the scenery of the whole map, not only what the game camera sees
      const I = b.im, up = (a, v) => { a.array.set(v); a.updateRange.offset = 0; a.updateRange.count = -1; a.needsUpdate = true; };
      up(I.instanceMatrix, b.M); if (b.C) up(I.instanceColor, b.C); I.count = b.n; I.visible = true;
    }
    const S = MW * T, n = 1536, c = new THREE.OrthographicCamera(-S / 2, S / 2, S / 2, -S / 2, 10, 4000);
    c.position.set(S / 2, 2000, S / 2); c.up.set(0, 0, -1); c.lookAt(S / 2, 0, S / 2); c.updateMatrixWorld(true);
    const q = sun.shadow.camera; Object.assign(q, { left: -S * .8, right: S * .8, top: S * .8, bottom: -S * .8, near: 50, far: 9000 }); q.updateProjectionMatrix();
    sun.target.position.set(S / 2, 0, S / 2); sun.position.copy(sun.target.position).addScaledVector(SUN_O, 4); sun.updateMatrixWorld(true); sun.target.updateMatrixWorld(true);
    if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; } sun.shadow.mapSize.set(4096, 4096); renderer.shadowMap.needsUpdate = true;
    const F = scene.fog, f = F.isFogExp2 ? [F.density] : [F.near, F.far]; if (F.isFogExp2) F.density = 0; else { F.near = 1e5; F.far = 2e5; }
    const e = renderer.toneMappingExposure; renderer.toneMappingExposure = e * 1.12; renderer.setRenderTarget(null); renderer.setPixelRatio(1); renderer.setSize(n, n, false); renderer.render(scene, c); renderer.toneMappingExposure = e; if (F.isFogExp2) F.density = f[0]; else [F.near, F.far] = f;
    const o = document.createElement('canvas'); o.width = o.height = n / 2; const x = o.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(renderer.domElement, 0, 0, n / 2, n / 2);
    return o.toDataURL('image/webp', .82);
  });
  const b = Buffer.from(url.split(',')[1], 'base64'); fs.writeFileSync(path.join(OUT, key + '.webp'), b); console.log(key, Math.round(b.length / 1024) + ' KB');
}
await br.close(); srv.close();
