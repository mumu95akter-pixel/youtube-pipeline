import { loadFont as loadOswald } from '@remotion/google-fonts/Oswald';
import { loadFont as loadInter } from '@remotion/google-fonts/Inter';

const { fontFamily: display } = loadOswald('normal', { weights: ['500', '700'], subsets: ['latin'] });
const { fontFamily: body } = loadInter('normal', { weights: ['400', '600'], subsets: ['latin'] });

export const FONTS = { display, body };

export const COLORS = {
  accent: '#D7262E',
  ink: '#0B0D12',
  panel: '#0F131B',
  text: '#FFFFFF',
  muted: '#C3C9D3',
};

// Lottie wants colors as 0-1 RGB triples
export const LOTTIE = {
  accent: [215 / 255, 38 / 255, 46 / 255],
  panel: [15 / 255, 19 / 255, 27 / 255],
  white: [1, 1, 1],
};

// Colour grades. `filter` applies to the footage; `layers` are blended on top.
// noir: crushed, desaturated, high contrast, with blacks lifted towards blue
// ("lighten" with a navy colour) and an overall cold soft-light wash.
export const GRADES = {
  documentary: {
    filter: 'contrast(1.08) saturate(0.9) brightness(0.96)',
    layers: [],
    vignette: 0.55,
    grain: 0.08,
  },
  noir: {
    filter: 'contrast(1.32) saturate(0.42) brightness(0.8)',
    layers: [
      { backgroundColor: '#0a1a2e', mixBlendMode: 'lighten', opacity: 1 },
      { background: 'linear-gradient(180deg, #23476c 0%, #0e2238 100%)', mixBlendMode: 'soft-light', opacity: 0.65 },
    ],
    vignette: 0.75,
    grain: 0.11,
  },
};

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;
