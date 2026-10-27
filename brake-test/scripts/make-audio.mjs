// Procedurally synthesises every sound effect (no samples, no copyrighted music).
// Run: npm run audio   ->  public/audio/*.wav
import { writeFileSync, mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const SR = 44100;
const out = join(dirname(fileURLToPath(import.meta.url)), '..', 'public', 'audio');
mkdirSync(out, {recursive: true});

// deterministic noise
let seed = 1234567;
const rnd = () => ((seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296) * 2 - 1;

function save(name, data, peak = 0.9) {
  let max = 0;
  for (const v of data) max = Math.max(max, Math.abs(v));
  const g = max > 0 ? peak / max : 1;
  const buf = Buffer.alloc(44 + data.length * 2);
  buf.write('RIFF', 0);
  buf.writeUInt32LE(36 + data.length * 2, 4);
  buf.write('WAVEfmt ', 8);
  buf.writeUInt32LE(16, 16);
  buf.writeUInt16LE(1, 20);
  buf.writeUInt16LE(1, 22);
  buf.writeUInt32LE(SR, 24);
  buf.writeUInt32LE(SR * 2, 28);
  buf.writeUInt16LE(2, 32);
  buf.writeUInt16LE(16, 34);
  buf.write('data', 36);
  buf.writeUInt32LE(data.length * 2, 40);
  for (let i = 0; i < data.length; i++) buf.writeInt16LE(Math.round(Math.max(-1, Math.min(1, data[i] * g)) * 32767), 44 + i * 2);
  writeFileSync(join(out, name), buf);
  console.log('wrote', name, (data.length / SR).toFixed(2) + 's');
}

const arr = (sec) => new Float32Array(Math.round(sec * SR));

// --- engine: seamless 2s loop of a diesel-ish rumble (50 Hz fundamental = 100 whole cycles) ---
{
  const d = arr(2);
  const f0 = 50;
  let lp = 0;
  const noise = d.map(() => rnd());
  for (let i = 0; i < d.length; i++) {
    const t = i / SR;
    let s = 0;
    for (let h = 1; h <= 10; h++) s += Math.sin(2 * Math.PI * f0 * h * t + h * 0.7) / (h * 1.15);
    const am = 0.65 + 0.35 * Math.sin(2 * Math.PI * 25 * t); // cylinder pulses (25 Hz = 50 whole cycles)
    lp += 0.04 * (noise[i] - lp);
    d[i] = s * am + lp * 3 * Math.sin((Math.PI * i) / d.length); // noise windowed to 0 at both ends => seamless loop
  }
  save('engine.wav', d, 0.6);
}

// --- whoosh: band-passed noise sweeping upward then fading ---
{
  const d = arr(1.1);
  let lo = 0, bp = 0;
  for (let i = 0; i < d.length; i++) {
    const t = i / SR;
    const u = t / 1.1;
    const fc = 300 + 4200 * Math.pow(u, 1.6);
    const f = 2 * Math.sin((Math.PI * fc) / SR);
    const q = 0.35;
    const n = rnd();
    lo += f * bp;
    const hi = n - lo - q * bp;
    bp += f * hi;
    const env = Math.pow(Math.sin(Math.PI * Math.pow(u, 0.7)), 1.5);
    d[i] = bp * env;
  }
  save('whoosh.wav', d, 0.85);
}

// --- tyre screech: wobbling, harmonically rich squeal + gritty noise ---
{
  const d = arr(2.4);
  let ph1 = 0, ph2 = 0, ph3 = 0;
  let lp = 0;
  for (let i = 0; i < d.length; i++) {
    const t = i / SR;
    const wob = Math.sin(2 * Math.PI * 7 * t) * 40 + Math.sin(2 * Math.PI * 2.3 * t) * 90;
    const base = 1650 - 260 * t + wob;
    ph1 += (2 * Math.PI * base) / SR;
    ph2 += (2 * Math.PI * base * 1.5 * 1.004) / SR;
    ph3 += (2 * Math.PI * base * 2.01) / SR;
    const sq = Math.sign(Math.sin(ph1)) * 0.5 + Math.sin(ph2) * 0.5 + Math.sin(ph3) * 0.35;
    lp += 0.35 * (rnd() - lp);
    const grit = (rnd() - lp) * 0.6;
    const env = Math.min(1, t / 0.04) * Math.pow(Math.max(0, 1 - t / 2.4), 0.8) * (0.8 + 0.2 * Math.sin(2 * Math.PI * 11 * t));
    d[i] = (sq * 0.55 + grit) * env;
  }
  save('screech.wav', d, 0.8);
}

// --- ding: bright bell with inharmonic partials, two-note ---
{
  const d = arr(1.6);
  const note = (start, f, gain) => {
    const partials = [[1, 1, 1.8], [2.76, 0.5, 3.2], [5.4, 0.25, 5], [8.93, 0.1, 7]];
    for (let i = Math.round(start * SR); i < d.length; i++) {
      const t = i / SR - start;
      let s = 0;
      for (const [m, a, dec] of partials) s += Math.sin(2 * Math.PI * f * m * t) * a * Math.exp(-dec * t);
      d[i] += s * gain * Math.min(1, t / 0.003);
    }
  };
  note(0, 1318.5, 1);
  note(0.13, 1760, 0.9);
  save('ding.wav', d, 0.8);
}

// --- pop: little "thud" used for the title drop and the winner pop ---
{
  const d = arr(0.35);
  for (let i = 0; i < d.length; i++) {
    const t = i / SR;
    d[i] = Math.sin(2 * Math.PI * (160 * Math.exp(-t * 9) + 45) * t) * Math.exp(-t * 11);
  }
  save('thud.wav', d, 0.9);
}
