// Contact-sheet stills: bundle once, render the frames listed in out/adult-actresses-then-vs-now/still_frames.json ({name: frame}) at half size.
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import fs from 'fs';
const O = 'out/adult-actresses-then-vs-now';
const props = JSON.parse(fs.readFileSync('renders/adult-actresses.json', 'utf8'));
const want = JSON.parse(fs.readFileSync(`${O}/still_frames.json`, 'utf8'));
const serveUrl = await bundle({ entryPoint: 'src/aa/index.js', publicDir: 'public' });
const comp = await selectComposition({ serveUrl, id: 'AdultActresses', inputProps: props });
fs.mkdirSync(`${O}/stills`, { recursive: true });
for (const [name, frame] of Object.entries(want)) {
  const out = `${O}/stills/${name}.jpg`;
  if (fs.existsSync(out)) continue;
  await renderStill({ composition: comp, serveUrl, output: out, imageFormat: 'jpeg', jpegQuality: 85, frame: Math.min(comp.durationInFrames - 1, frame), inputProps: props, scale: 0.5 });
  console.log('still', name, frame);
}
console.log('ALLDONE', comp.durationInFrames);
