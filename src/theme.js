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

export const FPS = 30;
export const WIDTH = 1920;
export const HEIGHT = 1080;
