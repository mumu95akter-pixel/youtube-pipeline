// Review stills from the real composition (overlays, grades, graphics exactly as they will render).
// Usage: node videos/warren-buffett/stills.mjs <outdir> <frames.json>   (frames.json = [frame, ...]); skips frames already on disk.
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs'; import path from 'node:path';
const out = process.argv[2]; const frames = JSON.parse(fs.readFileSync(process.argv[3], 'utf8')); const scale = Number(process.argv[4] || 0.25);
fs.mkdirSync(out, { recursive: true });
const serveUrl = await bundle({ entryPoint: path.resolve('src/wb/index.js'), publicDir: path.resolve('public') });
const comp = await selectComposition({ serveUrl, id: 'WarrenBuffett' });
let n = 0;
for (const f of frames) {
  const o = `${out}/f_${String(f).padStart(5, '0')}.jpg`; if (fs.existsSync(o)) continue;
  await renderStill({ composition: comp, serveUrl, frame: f, output: o, imageFormat: 'jpeg', jpegQuality: 85, scale }); n++;
}
console.log('done', n, 'of', frames.length);
