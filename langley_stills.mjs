import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import fs from 'fs';
const props = JSON.parse(fs.readFileSync('renders/langley.json', 'utf8'));
const times = process.argv.slice(2).map(Number); // seconds
const serveUrl = await bundle({ entryPoint: 'src/langley/index.js' });
const comp = await selectComposition({ serveUrl, id: 'LangleyVideo', inputProps: props });
fs.mkdirSync('out/lstills', { recursive: true });
for (const t of times) {
  const frame = Math.min(comp.durationInFrames - 1, Math.round(t * 30));
  await renderStill({ composition: comp, serveUrl, output: `out/lstills/t${String(t).replace('.', '_')}.png`, frame, inputProps: props, scale: 0.5 });
  console.log('done', t);
}
