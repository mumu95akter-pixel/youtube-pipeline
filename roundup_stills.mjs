import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import fs from 'fs';
const props = JSON.parse(fs.readFileSync('renders/roundup.json', 'utf8'));
const times = process.argv.slice(2).map(Number); // seconds
const serveUrl = await bundle({ entryPoint: 'src/roundup/index.js' });
const comp = await selectComposition({ serveUrl, id: 'RoundupVideo', inputProps: props });
fs.mkdirSync('out/rstills', { recursive: true });
for (const t of times) {
  const frame = Math.min(comp.durationInFrames - 1, Math.round(t * 30));
  await renderStill({ composition: comp, serveUrl, output: `out/rstills/t${String(t).replace('.', '_')}.png`, frame, inputProps: props, scale: 0.5 });
  console.log('done', t);
}
