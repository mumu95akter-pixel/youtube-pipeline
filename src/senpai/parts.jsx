import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT, GOLD, PINK, WHITE } from './theme.js';

export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };

// Photo or stock clip, cropped to fill the frame
export const Fill = ({ cut, style, file }) => {
  const src = staticFile(file || cut.file);
  const base = { width: '100%', height: '100%', objectFit: 'cover', ...style };
  return cut?.type === 'video' ? <OffthreadVideo src={src} muted style={base} /> : <Img src={src} style={base} />;
};

// Pink/gold light leak that flares at the start of its Sequence
export const PinkLeak = ({ frames = 9, strength = 0.85, at = '72% 28%' }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, frames], [strength, 0], clamp);
  if (o <= 0) return null;
  return (
    <AbsoluteFill
      style={{
        background: `radial-gradient(ellipse at ${at}, rgba(255,215,0,0.95) 0%, rgba(255,105,180,0.9) 32%, rgba(255,105,180,0) 72%)`,
        mixBlendMode: 'screen', opacity: o,
      }}
    />
  );
};

export const Flash = ({ frames = 3, strength = 0.9, color = WHITE }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, frames], [strength, 0], clamp);
  return o > 0 ? <AbsoluteFill style={{ backgroundColor: color, opacity: o }} /> : null;
};

// Particle burst from a point: pink / gold / white bits
export const Burst = ({ x, y, count = 140, power = 1, seed = 'burst', life = 1.2, size = [8, 22] }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {Array.from({ length: count }, (_, i) => {
        const a = random(`${seed}-a-${i}`) * Math.PI * 2;
        const v = (350 + random(`${seed}-v-${i}`) * 1250) * power;
        const k = 2.6;
        const d = (v * (1 - Math.exp(-k * t))) / k;
        const l = life * (0.6 + random(`${seed}-l-${i}`) * 0.8);
        const o = interpolate(t, [0, l * 0.6, l], [1, 1, 0], clamp);
        if (o <= 0) return null;
        const sz = size[0] + random(`${seed}-s-${i}`) * (size[1] - size[0]);
        const col = [PINK, GOLD, WHITE, GOLD][i % 4];
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: x + Math.cos(a) * d, top: y + Math.sin(a) * d + 260 * t * t,
              width: sz, height: i % 3 ? sz : sz * 2.4, borderRadius: i % 3 ? '50%' : 2,
              backgroundColor: col, opacity: o, boxShadow: `0 0 ${sz * 1.5}px ${col}`,
              transform: `rotate(${a * 57 + t * 360 * (random(`${seed}-r-${i}`) - 0.5)}deg)`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// Warm pink/gold grade for scenes 2-5
export const WARM_FILTER = 'saturate(1.38) contrast(1.1) brightness(1.04)';
export const WarmGrade = () => (
  <>
    <AbsoluteFill style={{ background: 'linear-gradient(135deg, rgba(255,105,180,0.34) 0%, rgba(255,215,0,0.26) 100%)', mixBlendMode: 'soft-light' }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 30% 20%, rgba(255,230,160,0.28) 0%, rgba(255,230,160,0) 60%)', mixBlendMode: 'screen' }} />
  </>
);

export const Pill = ({ children, style }) => (
  <div
    style={{
      fontFamily: FONT.sans, fontWeight: 900, color: WHITE, textTransform: 'uppercase',
      background: `linear-gradient(90deg, ${PINK}, #ff3d9a)`, padding: '10px 34px', borderRadius: 14,
      boxShadow: `0 8px 0 ${GOLD}, 0 14px 40px rgba(255,105,180,0.6)`, ...style,
    }}
  >
    {children}
  </div>
);
