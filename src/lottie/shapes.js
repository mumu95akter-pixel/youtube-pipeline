// Small builders for Lottie (bodymovin) JSON, so motion graphics are generated
// from code at any size instead of shipping fixed .json files.
// All compositions are 1920x1080 @ 30fps and hold their last frame.
import { FPS, HEIGHT, LOTTIE, WIDTH } from '../theme.js';

const still = (k) => ({ a: 0, k });

// [[frame, value], ...] -> keyframed property with an ease-out-expo curve
const keys = (frames) => ({
  a: 1,
  k: frames.map(([t, value], i) => {
    const s = Array.isArray(value) ? value : [value];
    if (i === frames.length - 1) return { t, s };
    const n = s.length;
    return {
      t, s,
      o: { x: Array(n).fill(0.16), y: Array(n).fill(1) },
      i: { x: Array(n).fill(0.3), y: Array(n).fill(1) },
    };
  }),
});

const transform = ({ p, s = still([100, 100, 100]), r = still(0), o = still(100) }) => ({
  o, r, s, p: still([...p, 0]), a: still([0, 0, 0]),
});

const group = (items) => ({
  ty: 'gr',
  it: [...items, {
    ty: 'tr', p: still([0, 0]), a: still([0, 0]), s: still([100, 100]),
    r: still(0), o: still(100), sk: still(0), sa: still(0),
  }],
});

const rect = (w, h, cx, cy) => ({ ty: 'rc', d: 1, s: still([w, h]), p: still([cx, cy]), r: still(0) });
const ellipse = (d) => ({ ty: 'el', d: 1, s: still([d, d]), p: still([0, 0]) });
const polyline = (points) => ({
  ty: 'sh',
  ks: still({ c: false, v: points, i: points.map(() => [0, 0]), o: points.map(() => [0, 0]) }),
});
const fill = (rgb, opacity = 100) => ({ ty: 'fl', c: still([...rgb, 1]), o: still(opacity), r: 1 });
const stroke = (rgb, width, opacity = 100) => ({
  ty: 'st', c: still([...rgb, 1]), o: still(opacity), w: still(width), lc: 2, lj: 2, ml: 4,
});
const trimEnd = (from, to) => ({ ty: 'tm', s: still(0), e: keys([[from, 0], [to, 100]]), o: still(0), m: 1 });

let layerIndex = 0;
const layer = (nm, ks, shapes, op) => ({
  ddd: 0, ind: ++layerIndex, ty: 4, nm, sr: 1, ks, ao: 0, shapes, ip: 0, op, st: 0, bm: 0,
});

// First layer in the list is drawn on top
const comp = (nm, op, layers) => ({
  v: '5.7.4', fr: FPS, ip: 0, op, w: WIDTH, h: HEIGHT, nm, ddd: 0, assets: [], layers,
});

// Lower third / panel: accent bar drops in, dark panel wipes right, underline follows
export const panelReveal = ({ x, y, w, h }) => {
  const op = 30;
  return comp('panel-reveal', op, [
    layer('accent', transform({ p: [x, y], s: keys([[0, [100, 0, 100]], [8, [100, 100, 100]]]) }),
      [group([rect(12, h, 6, h / 2), fill(LOTTIE.accent)])], op),
    layer('underline', transform({ p: [x + 12, y + h], s: keys([[12, [0, 100, 100]], [28, [100, 100, 100]]]) }),
      [group([rect(w, 4, w / 2, 2), fill(LOTTIE.accent)])], op),
    layer('panel', transform({ p: [x + 12, y], s: keys([[4, [0, 100, 100]], [20, [100, 100, 100]]]) }),
      [group([rect(w, h, w / 2, h / 2), fill(LOTTIE.panel, 88)])], op),
  ]);
};

// Title card: two counter-rotating rings drawing on, plus a horizon line
export const titleRings = () => {
  const op = 60;
  const c = [WIDTH / 2, HEIGHT / 2];
  return comp('title-rings', op, [
    layer('ring-inner', transform({ p: c, r: keys([[0, -90], [op, 60]]) }),
      [group([ellipse(560), trimEnd(0, 32), stroke(LOTTIE.white, 3, 70)])], op),
    layer('ring-outer', transform({ p: c, r: keys([[0, 120], [op, -20]]) }),
      [group([ellipse(660), trimEnd(8, 40), stroke(LOTTIE.accent, 6)])], op),
    layer('horizon', transform({ p: [c[0], c[1] + 150], s: keys([[16, [0, 100, 100]], [44, [100, 100, 100]]]) }),
      [group([rect(1500, 2, 0, 0), fill(LOTTIE.white, 45)])], op),
  ]);
};

// Text call-out: panel opens from the centre, corner brackets draw on
export const calloutFrame = ({ w, h }) => {
  const op = 30;
  const c = [WIDTH / 2, HEIGHT / 2];
  const pad = 18;
  const arm = 70;
  const [l, t, r, b] = [-w / 2 - pad, -h / 2 - pad, w / 2 + pad, h / 2 + pad];
  return comp('callout-frame', op, [
    layer('brackets', transform({ p: c }), [
      group([polyline([[l, t + arm], [l, t], [l + arm, t]]), trimEnd(8, 24), stroke(LOTTIE.accent, 6)]),
      group([polyline([[r, b - arm], [r, b], [r - arm, b]]), trimEnd(8, 24), stroke(LOTTIE.accent, 6)]),
    ], op),
    layer('panel', transform({ p: c, s: keys([[0, [0, 100, 100]], [14, [100, 100, 100]]]) }),
      [group([rect(w, h, 0, 0), fill(LOTTIE.panel, 82)])], op),
  ]);
};

export { still, keys, transform, group, rect, ellipse, polyline, fill, stroke, trimEnd, layer, comp };
