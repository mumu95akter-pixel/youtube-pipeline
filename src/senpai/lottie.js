// Code-built Lottie animations for the Senpai intro: sparkles, star burst,
// shy emoji and fireworks. 1920x1080 @ 30fps, same helpers as ../lottie/shapes.js
import { still, keys, transform, group, ellipse, fill, stroke, trimEnd, layer, comp, polyline } from '../lottie/shapes.js';
import { WIDTH, HEIGHT } from '../theme.js';

const PINK = [1, 0.412, 0.706];
const GOLD = [1, 0.843, 0];
const WHITE = [1, 1, 1];

const star = (r, rgb) => ({
  ty: 'sr', sy: 1, d: 1, pt: still(4), p: still([0, 0]), r: still(0),
  ir: still(r * 0.22), is: still(0), or: still(r), os: still(0),
});
const starGroup = (r, rgb) => group([star(r), fill(rgb)]);

// Twinkling 4-point stars scattered around (cx, cy)
export const sparkles = ({ cx, cy, spread = [700, 300], count = 22 }) => {
  const op = 90;
  let seed = 7;
  const rnd = () => ((seed = (seed * 16807) % 2147483647) / 2147483647);
  const layers = [];
  for (let i = 0; i < count; i++) {
    const x = cx + (rnd() - 0.5) * 2 * spread[0];
    const y = cy + (rnd() - 0.5) * 2 * spread[1];
    const t0 = Math.floor(rnd() * 50);
    const life = 18 + Math.floor(rnd() * 14);
    const size = 22 + rnd() * 50;
    const rgb = [GOLD, PINK, WHITE][i % 3];
    layers.push(layer(`sparkle-${i}`, transform({
      p: [x, y],
      s: keys([[t0, [0, 0, 100]], [t0 + life / 2, [100, 100, 100]], [t0 + life, [0, 0, 100]]]),
      r: keys([[t0, 0], [t0 + life, 90]]),
    }), [starGroup(size, rgb)], op));
  }
  return comp('sparkles', op, layers);
};

// Starburst: rays + stars popping outward from the centre of the screen
export const starBurst = ({ cx = WIDTH / 2, cy = HEIGHT / 2 } = {}) => {
  const op = 40;
  const layers = [];
  for (let i = 0; i < 14; i++) {
    const a = (i / 14) * Math.PI * 2;
    const rgb = [GOLD, PINK, WHITE][i % 3];
    layers.push(layer(`burst-${i}`, transform({
      p: [cx, cy],
    }), [group([
      polyline([[Math.cos(a) * 120, Math.sin(a) * 120], [Math.cos(a) * 420, Math.sin(a) * 420]]),
      trimEnd(0, 14),
      stroke(rgb, 14),
    ])], op));
  }
  for (let i = 0; i < 8; i++) {
    const a = (i / 8) * Math.PI * 2 + 0.2;
    layers.push(layer(`pop-${i}`, transform({
      p: [cx + Math.cos(a) * 380, cy + Math.sin(a) * 300],
      s: keys([[2 + i, [0, 0, 100]], [10 + i, [120, 120, 100]], [24 + i, [60, 60, 100]], [38, [0, 0, 100]]]),
    }), [starGroup(60, i % 2 ? GOLD : WHITE)], op));
  }
  return comp('star-burst', op, layers);
};

// Shy blushing emoji that pops in and wobbles
export const shyEmoji = ({ cx = WIDTH / 2, cy = HEIGHT / 2, d = 360 } = {}) => {
  const op = 120;
  const k = d / 360;
  const sh = (items) => group(items);
  const body = transform({
    p: [cx, cy],
    s: keys([[0, [0, 0, 100]], [10, [118, 118, 100]], [18, [100, 100, 100]]]),
    r: keys([[18, -6], [30, 6], [42, -6], [54, 6], [66, -4], [78, 0]]),
  });
  return comp('shy-emoji', op, [
    layer('mouth', body, [sh([polyline([[-40 * k, 90 * k], [-10 * k, 78 * k], [20 * k, 92 * k]]), stroke([0.35, 0.1, 0.1], 10 * k)])], op),
    layer('brows', body, [sh([polyline([[-120 * k, -62 * k], [-70 * k, -80 * k]]), stroke([0.35, 0.1, 0.1], 9 * k)]),
      sh([polyline([[70 * k, -80 * k], [120 * k, -62 * k]]), stroke([0.35, 0.1, 0.1], 9 * k)])], op),
    layer('eyes', body, [
      { ty: 'gr', it: [{ ty: 'el', d: 1, s: still([34 * k, 46 * k]), p: still([-82 * k, -10 * k]) }, fill([0.2, 0.08, 0.08]),
        { ty: 'tr', p: still([0, 0]), a: still([0, 0]), s: still([100, 100]), r: still(0), o: still(100), sk: still(0), sa: still(0) }] },
      { ty: 'gr', it: [{ ty: 'el', d: 1, s: still([34 * k, 46 * k]), p: still([82 * k, -10 * k]) }, fill([0.2, 0.08, 0.08]),
        { ty: 'tr', p: still([0, 0]), a: still([0, 0]), s: still([100, 100]), r: still(0), o: still(100), sk: still(0), sa: still(0) }] },
    ], op),
    layer('blush', body, [
      { ty: 'gr', it: [{ ty: 'el', d: 1, s: still([84 * k, 46 * k]), p: still([-120 * k, 50 * k]) }, fill(PINK, 85),
        { ty: 'tr', p: still([0, 0]), a: still([0, 0]), s: still([100, 100]), r: still(0), o: still(100), sk: still(0), sa: still(0) }] },
      { ty: 'gr', it: [{ ty: 'el', d: 1, s: still([84 * k, 46 * k]), p: still([120 * k, 50 * k]) }, fill(PINK, 85),
        { ty: 'tr', p: still([0, 0]), a: still([0, 0]), s: still([100, 100]), r: still(0), o: still(100), sk: still(0), sa: still(0) }] },
    ], op),
    layer('face', body, [sh([ellipse(d), fill([1, 0.82, 0.2])]), sh([ellipse(d + 14 * k), stroke([1, 0.55, 0.15], 8 * k)])], op),
  ]);
};

// Fireworks: radial streaks bursting at several points, staggered
export const fireworks = () => {
  const op = 150;
  const bursts = [
    [480, 320, 0, GOLD], [1440, 280, 14, PINK], [960, 200, 30, WHITE], [300, 560, 48, PINK],
    [1620, 540, 62, GOLD], [760, 380, 80, GOLD], [1220, 400, 96, PINK], [960, 300, 116, WHITE],
  ];
  const layers = [];
  bursts.forEach(([x, y, t0, rgb], b) => {
    for (let i = 0; i < 16; i++) {
      const a = (i / 16) * Math.PI * 2;
      const inner = 50;
      const outer = 220 + (i % 2) * 60;
      layers.push(layer(`fw-${b}-${i}`, transform({
        p: [x, y],
        o: keys([[t0, 100], [t0 + 30, 100], [t0 + 34, 0]]),
      }), [group([
        polyline([[Math.cos(a) * inner, Math.sin(a) * inner], [Math.cos(a) * outer, Math.sin(a) * outer]]),
        { ty: 'tm', s: keys([[t0 + 8, 0], [t0 + 30, 100]]), e: keys([[t0, 0], [t0 + 14, 100]]), o: still(0), m: 1 },
        stroke(i % 4 === 0 ? WHITE : rgb, 9),
      ])], op));
    }
  });
  return comp('fireworks', op, layers);
};
