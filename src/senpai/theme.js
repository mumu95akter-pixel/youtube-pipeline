import { loadFont as loadMontserrat } from '@remotion/google-fonts/Montserrat';
import { loadFont as loadPlayfair } from '@remotion/google-fonts/PlayfairDisplay';

const { fontFamily: sans } = loadMontserrat('normal', { weights: ['600', '800', '900'], subsets: ['latin'] });
const { fontFamily: serif } = loadPlayfair('normal', { weights: ['900'], subsets: ['latin'] });

export const FONT = { sans, serif };
export const PINK = '#FF69B4';
export const GOLD = '#FFD700';
export const WHITE = '#FFFFFF';
export const DARK = '#12000f';

export const sec = (ms) => ms / 1000;
export const toFrame = (ms, fps) => Math.round((ms / 1000) * fps);
