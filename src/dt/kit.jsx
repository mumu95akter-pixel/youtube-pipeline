// Dan Thy tribute kit: palette, fonts, calm GSAP-style eases (B6), slow-moving ground so no graphic holds a still frame.
import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/PlayfairDisplay';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';

export const { fontFamily: serif } = loadSerif('normal', { weights: ['400', '500', '600'], subsets: ['latin', 'latin-ext', 'vietnamese'] });
export const { fontFamily: serifItalic } = loadSerif('italic', { weights: ['400', '500'], subsets: ['latin', 'latin-ext', 'vietnamese'] });
export const { fontFamily: sans } = loadSans('normal', { weights: ['300', '400', '500', '600'], subsets: ['latin', 'latin-ext', 'vietnamese'] });

export const BG = '#0E0B10';
export const PINK = '#F2B8C6';
export const GOLD = '#E8C77A';
export const INK = '#FFFFFF';
export const DIM = 'rgba(255,255,255,0.55)';

// GSAP names -> Remotion easings (B6: power3.out / expo.out in, power2.in out, sine.inOut for Ken Burns)
export const power3Out = Easing.out(Easing.cubic);
export const expoOut = Easing.out(Easing.exp);
export const power2In = Easing.in(Easing.quad);
export const sineInOut = Easing.inOut(Easing.sin);
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
export const prog = (f, a, b, ease = power3Out) => interpolate(f, [a, b], [0, 1], { ...clamp, easing: ease });
// fade in over a frames, out over b frames before durF
export const fade = (f, durF, a = 10, b = 10) => Math.min(prog(f, 0, a, power3Out), 1 - prog(f, durF - b, durF, power2In));

// near-black ground with a very soft light that drifts across the whole piece (no identical frames)
export const Ground = ({ durF, children, tint = '42,30,40' }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, Math.max(1, durF), (x) => x);
  const x = 38 + 24 * p, y = 44 + 5 * Math.sin(p * Math.PI);
  return <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 70% at ${x}% ${y}%, rgb(${tint}) 0%, ${BG} 60%, #08060a 100%)` }}>{children}</AbsoluteFill>;
};
// slow push so a settled card keeps moving
export const Drift = ({ durF, children, amt = 0.03 }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, Math.max(1, durF), sineInOut);
  return <AbsoluteFill style={{ transform: `scale(${1 + amt * p})` }}>{children}</AbsoluteFill>;
};
export const Center = ({ children, style }) => <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...style }}>{children}</AbsoluteFill>;
export const Line = ({ w, color = PINK, style }) => <div style={{ height: 2, width: w, background: color, margin: '22px auto 0', ...style }} />;
