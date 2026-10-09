import React, { useMemo } from 'react';
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { FONT, GOLD, PINK, WHITE, toFrame } from './theme.js';
import { Fill, clamp } from './parts.jsx';
import { shyEmoji } from './lottie.js';
import { useGsap } from '../lib/useGsap.js';

const FADE = 14;

// Slow, dreamy slot: crossfades, gentle push, blurred edges, pink glow
const Slot = ({ cut, frames, first }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, FADE, frames - FADE, frames], [first ? 1 : 0, 1, 1, 0], clamp);
  const z = interpolate(f, [0, frames], [1.02, 1.1], clamp);
  return (
    <AbsoluteFill style={{ opacity: o }}>
      <AbsoluteFill style={{ transform: `scale(${z})`, filter: 'saturate(0.72) brightness(0.88) contrast(1.05)' }}>
        <Fill cut={cut} />
      </AbsoluteFill>
      {/* dreamy blurred edges */}
      <AbsoluteFill
        style={{
          transform: `scale(${z})`, filter: 'blur(22px) saturate(0.72) brightness(0.9)',
          WebkitMaskImage: 'radial-gradient(ellipse at center, transparent 42%, #000 90%)',
          maskImage: 'radial-gradient(ellipse at center, transparent 42%, #000 90%)',
        }}
      >
        <Fill cut={cut} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// Head-and-shoulders silhouette with a pink glow edge
const Silhouette = ({ frames }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = interpolate(f, [0, 25, frames - 12, frames], [0, 1, 1, 0], clamp);
  const breathe = 1 + 0.012 * Math.sin((f / fps) * 2.2);
  return (
    <svg
      viewBox="0 0 400 520" width={640} height={832}
      style={{
        position: 'absolute', left: 1180, top: 300, opacity: o * 0.96, transform: `scale(${breathe})`, transformOrigin: '50% 100%',
        filter: `drop-shadow(0 0 10px ${PINK}) drop-shadow(0 0 34px ${PINK}) drop-shadow(0 0 70px rgba(255,105,180,0.6))`,
      }}
    >
      <path d="M200 40 C250 40 285 82 285 140 C285 190 258 232 228 246 L228 270 C320 285 385 330 392 430 L392 520 L8 520 L8 430 C15 330 80 285 172 270 L172 246 C142 232 115 190 115 140 C115 82 150 40 200 40 Z" fill="#0b000a" stroke={PINK} strokeWidth="4" />
    </svg>
  );
};

const Question = ({ frames, x, y, size }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = f / fps;
  // bounces forever: drops in, then hops
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { y: -500, o: 0 }, { y: 0, o: 1, duration: 0.8, ease: 'bounce.out' }, 0);
  }, t, []);
  const hop = t > 0.9 ? -Math.abs(Math.sin((t - 0.9) * 3.4)) * 60 : 0;
  const o = interpolate(f, [frames - 10, frames], [1, 0], clamp) * s.o;
  return (
    <div
      style={{
        position: 'absolute', left: x, top: y + s.y + hop, transform: 'translateX(-50%)', opacity: o,
        fontFamily: FONT.sans, fontWeight: 900, fontSize: size, color: GOLD, lineHeight: 1,
        textShadow: `0 0 30px ${PINK}, 0 8px 0 #c2185b`,
      }}
    >
      ?
    </div>
  );
};

// "???" flickers in and disappears
const Triple = ({ frames }) => {
  const f = useCurrentFrame();
  const flick = f % 6 < 4 || f > 14 ? 1 : 0.25;
  const o = interpolate(f, [0, 4, frames - 8, frames], [0, 1, 1, 0], clamp) * flick;
  const sc = interpolate(f, [0, 8], [0.6, 1], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) });
  return (
    <div
      style={{
        position: 'absolute', left: 680, top: 140, transform: `translateX(-50%) scale(${sc})`, opacity: o,
        fontFamily: FONT.sans, fontWeight: 900, fontSize: 220, color: WHITE, letterSpacing: 18,
        textShadow: `0 0 26px ${PINK}, 0 0 70px ${PINK}`,
      }}
    >
      ???
    </div>
  );
};

export const Host = ({ scene, keyMoments }) => {
  const { fps } = useVideoConfig();
  const rel = (ms) => toFrame(ms - scene.start_ms, fps);
  const total = rel(scene.end_ms);
  const emoji = useMemo(() => shyEmoji({ cx: 640, cy: 760, d: 300 }), []);
  const f = useCurrentFrame();
  const fadeIn = interpolate(f, [0, 16], [0, 1], clamp);
  const fadeOut = interpolate(f, [total - 12, total], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ backgroundColor: '#07000a', opacity: fadeIn * fadeOut }}>
      <AbsoluteFill style={{ filter: 'saturate(0.85) contrast(1.05)' }}>
        {scene.cuts.map((cut, i) => {
          const from = rel(cut.start_ms) - (i ? FADE : 0);
          const to = i === scene.cuts.length - 1 ? total : rel(cut.end_ms) + FADE;
          return (
            <Sequence key={i} from={Math.max(0, from)} durationInFrames={to - Math.max(0, from)} name={`Slot ${i + 1}`}>
              <Slot cut={cut} frames={to - Math.max(0, from)} first={i === 0} />
            </Sequence>
          );
        })}
      </AbsoluteFill>
      {/* pink glow edge + heavy vignette */}
      <AbsoluteFill style={{ boxShadow: 'inset 0 0 240px 30px rgba(255,105,180,0.5)', mixBlendMode: 'screen' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, rgba(5,0,8,0) 30%, rgba(5,0,8,0.9) 100%)' }} />

      <Sequence from={rel(keyMoments.face) - 40} durationInFrames={total - (rel(keyMoments.face) - 40)} name="Silhouette">
        <Silhouette frames={total - (rel(keyMoments.face) - 40)} />
      </Sequence>
      <Sequence from={8} durationInFrames={total - 8} name="Question mark">
        <Question frames={total - 8} x={640} y={150} size={330} />
      </Sequence>
      <Sequence from={rel(keyMoments.face)} durationInFrames={44} name="???">
        <Triple frames={44} />
      </Sequence>
      <Sequence from={rel(keyMoments.shy) - 2} durationInFrames={120} name="Shy emoji">
        <Lottie animationData={emoji} style={{ position: 'absolute', width: 1920, height: 1080 }} />
      </Sequence>
    </AbsoluteFill>
  );
};
