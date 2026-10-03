// Per-scene VFX: camera shake, red alert, archive/TV look, light leak
import React from 'react';
import { AbsoluteFill, interpolate, random, staticFile } from 'remotion';

// Smooth handheld shake: a kick at the start of the scene settling into a
// subtle continuous wobble. Returns a CSS transform.
export const shakeTransform = (frame, fps, seed) => {
  const t = frame / fps;
  const amp = 5 + 14 * Math.exp(-t * 2.5);
  const p = [0, 1, 2, 3, 4].map((k) => random(`${seed}-${k}`) * Math.PI * 2);
  const x = amp * (0.6 * Math.sin(t * 23 + p[0]) + 0.4 * Math.sin(t * 37 + p[1]));
  const y = amp * (0.6 * Math.sin(t * 19 + p[2]) + 0.4 * Math.sin(t * 41 + p[3]));
  const r = 0.35 * Math.sin(t * 17 + p[4]) * (amp / 19);
  return `translate(${x}px, ${y}px) rotate(${r}deg) scale(1.05)`; // scale hides the edges
};

// Pulsing red flash + red edges for ~2.4s from `startFrame`
export const RedAlert = ({ frame, fps, startFrame }) => {
  const t = (frame - startFrame) / fps;
  if (t < 0 || t > 2.4) return null;
  const pulse = 0.5 + 0.5 * Math.cos(2 * Math.PI * 2.2 * t);
  const env = interpolate(t, [0, 0.05, 1.8, 2.4], [0, 1, 0.7, 0], { extrapolateRight: 'clamp' });
  return (
    <>
      <AbsoluteFill style={{ backgroundColor: '#d0021b', mixBlendMode: 'overlay', opacity: 0.55 * pulse * env }} />
      <AbsoluteFill
        style={{
          background: 'radial-gradient(ellipse at center, rgba(208,2,27,0) 45%, rgba(208,2,27,0.85) 100%)',
          opacity: pulse * env,
        }}
      />
    </>
  );
};

// Old FBI archive / CRT look: scanlines, rolling bar, heavy grain
export const ArchiveLook = ({ frame }) => {
  const bar = ((frame * 9) % 1400) - 200;
  return (
    <>
      <AbsoluteFill
        style={{
          backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.38) 0px, rgba(0,0,0,0.38) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)',
        }}
      />
      <div
        style={{
          position: 'absolute', left: 0, right: 0, top: bar, height: 160,
          background: 'linear-gradient(180deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.09) 50%, rgba(255,255,255,0) 100%)',
        }}
      />
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile('grain.png')})`,
          backgroundPosition: `${Math.floor(random(`arch-x-${frame}`) * 256)}px ${Math.floor(random(`arch-y-${frame}`) * 256)}px`,
          backgroundSize: '512px 512px',
          opacity: 0.22,
          mixBlendMode: 'overlay',
        }}
      />
    </>
  );
};

// Warm light leak that flares on zoom cuts
export const LightLeak = ({ amount }) =>
  amount > 0 ? (
    <AbsoluteFill
      style={{
        background: 'radial-gradient(ellipse at 72% 35%, rgba(255,190,120,1) 0%, rgba(255,90,40,0.75) 28%, rgba(120,20,10,0) 68%)',
        mixBlendMode: 'screen',
        opacity: amount,
      }}
    />
  ) : null;
