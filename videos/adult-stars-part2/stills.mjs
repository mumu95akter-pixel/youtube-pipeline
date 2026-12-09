// Contact-sheet stills: bundle once, render the frames listed in out/adult-stars-part2/still_frames.json ({name: frame}) at half size.
import { bundle } from '@remotion/bundler';
import { renderStill, selectComposition } from '@remotion/renderer';
import fs from 'fs';
const O = 'out/adult-stars-part2';
const props = JSON.parse(fs.readFileSync('renders/adult-stars-part2.json', 'utf8'));
const want = JSON.parse(fs.readFileSync(process.argv[2] || `${O}/still_frames.json`, 'utf8'));
const serveUrl = await bundle({ entryPoint: 'src/as2/index.js', publicDir: 'public' });
const comp = await selectComposition({ serveUrl, id: 'AdultStarsPart2', inputProps: props });
fs.mkdirSync(`${O}/stills`, { recursive: true });
for (const [name, frame] of Object.entries(want)) {
  const out = `${O}/stills/${name}.jpg`;
  if (fs.existsSync(out)) continue;
  await renderStill({ composition: comp, serveUrl, output: out, imageFormat: 'jpeg', jpegQuality: 85, frame: Math.min(comp.durationInFrames - 1, frame), inputProps: props, scale: 0.5 });
  console.log('still', name, frame);
}
fs.rmSync(serveUrl, { recursive: true, force: true });   // remotion leaves a full copy of public/ in Temp otherwise
console.log('ALLDONE', comp.durationInFrames);
