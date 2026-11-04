// Render pairs of single frames (PNG, one browser) for the freeze check. No video is rendered.
// usage: node tp/stillpairs.mjs <bundleDir> <outDir>
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'node:fs';
const [serveUrl, outDir] = process.argv.slice(2);
fs.mkdirSync(outDir, { recursive: true });
const inputProps = JSON.parse(fs.readFileSync('renders/trump-plaza.json', 'utf8'));
const { pairs } = JSON.parse(fs.readFileSync('out/trump-plaza/freeze_spots.json', 'utf8'));
const browser = await openBrowser('chrome');
const composition = await selectComposition({ serveUrl, id: 'TrumpPlaza', inputProps, puppeteerInstance: browser });
const frames = [...new Set(pairs.flat())];
let n = 0;
for (const frame of frames) {
  const output = `${outDir}/f${frame}.png`;
  if (fs.existsSync(output)) continue;
  await renderStill({ composition, serveUrl, inputProps, frame, output, imageFormat: 'png', puppeteerInstance: browser });
  if (++n % 20 === 0) console.log(n, '/', frames.length);
}
await browser.close({ silent: true });
console.log('done', frames.length);
