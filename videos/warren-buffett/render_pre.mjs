// Renders the pre-rendered pieces (R7) locally: bundle once, render each piece, re-encode to R2 (30 fps, crf 16, g 30).
// Usage: node videos/warren-buffett/render_pre.mjs [name...]
import { bundle } from '@remotion/bundler';
import { renderMedia, selectComposition } from '@remotion/renderer';
import { execFileSync } from 'node:child_process';
import fs from 'node:fs'; import path from 'node:path';
const pre = JSON.parse(fs.readFileSync('renders/warren-buffett-pre.json', 'utf8'));
const only = process.argv.slice(2);
const serveUrl = await bundle({ entryPoint: path.resolve('src/wb/index.js'), publicDir: path.resolve('public') });
fs.mkdirSync('out/warren-buffett/pre', { recursive: true });
for (const p of pre) {
  if (only.length && !only.includes(p.name)) continue;
  const comp = await selectComposition({ serveUrl, id: 'WbPre', inputProps: p });
  const raw = `out/warren-buffett/pre/${p.name}.mp4`;
  await renderMedia({ composition: comp, serveUrl, codec: 'h264', crf: 14, outputLocation: raw, inputProps: p, muted: true, concurrency: 4 });
  execFileSync('ffmpeg', ['-y', '-v', 'error', '-i', raw, '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', '-r', '30', '-g', '30',
    '-keyint_min', '30', '-sc_threshold', '0', '-an', '-movflags', '+faststart', `public/clips/wb_pre_${p.name}.mp4`]);
  console.log('pre', p.name, p.durF, 'frames');
}
