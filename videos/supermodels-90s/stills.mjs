// Contact-sheet stills: bundle once, render the frames listed in out/supermodels-90s/still_frames.json ({name: frame}) at half size.
import { bundle } from '@remotion/bundler';
import { openBrowser, renderStill, selectComposition } from '@remotion/renderer';
import fs from 'fs';
const O = 'out/supermodels-90s';
const props = JSON.parse(fs.readFileSync('renders/supermodels-90s.json', 'utf8'));
const want = JSON.parse(fs.readFileSync(process.argv[2] || `${O}/still_frames.json`, 'utf8'));
const serveUrl = await bundle({ entryPoint: 'src/sm90/index.js', publicDir: process.env.PUBDIR || 'public' });
let browser = await openBrowser('chrome');
const comp = await selectComposition({ serveUrl, id: 'Supermodels90s', inputProps: props, puppeteerInstance: browser });
fs.mkdirSync(`${O}/stills`, { recursive: true });
for (const [name, frame] of Object.entries(want)) {
  const out = `${O}/stills/${name}.jpg`;
  if (fs.existsSync(out)) continue;
  for (let k = 0; ; k++) {   // one shared browser; retry a frame on transient errors (e.g. net::ERR_NETWORK_CHANGED)
    try { await renderStill({ composition: comp, serveUrl, output: out, imageFormat: 'jpeg', jpegQuality: 85, frame: Math.min(comp.durationInFrames - 1, frame), inputProps: props, scale: 0.5, puppeteerInstance: browser }); break; }
    catch (e) { if (k >= 3) throw e; console.log('retry', name, String(e).slice(0, 80)); try { await browser.close({ silent: true }); } catch {} browser = await openBrowser('chrome'); }
  }
  console.log('still', name, frame);
}
await browser.close({ silent: true });
fs.rmSync(serveUrl, { recursive: true, force: true });   // remotion leaves a full copy of public/ in Temp otherwise
console.log('ALLDONE', comp.durationInFrames);
