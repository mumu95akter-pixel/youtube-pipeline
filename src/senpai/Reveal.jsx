import React, { useMemo } from 'react';
import { AbsoluteFill, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { DARK, FONT, GOLD, PINK, WHITE, toFrame } from './theme.js';
import { Burst, Flash, PinkLeak, clamp } from './parts.jsx';
import { sparkles } from './lottie.js';
import { useGsap } from '../lib/useGsap.js';

const CX = 960;
const CY = 470;

// Particles drawn in towards the centre before the slam
const Gather = ({ slam }) => {
  const frame = useCurrentFrame();
  if (frame >= slam) return null;
  const p = Math.pow(frame / slam, 2.2);
  return (
    <AbsoluteFill>
      {Array.from({ length: 70 }, (_, i) => {
        const a = random(`g-a-${i}`) * Math.PI * 2;
        const r = 500 + random(`g-r-${i}`) * 500;
        const d = r * (1 - p);
        const sz = 5 + random(`g-s-${i}`) * 9;
        const col = [PINK, GOLD, WHITE][i % 3];
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: CX + Math.cos(a) * d, top: CY + Math.sin(a) * d * 0.7, width: sz, height: sz,
              borderRadius: '50%', backgroundColor: col, boxShadow: `0 0 ${sz * 2}px ${col}`, opacity: 0.4 + 0.6 * p,
            }}
          />
        );
      })}
      <div
        style={{
          position: 'absolute', left: CX - 520, top: CY - 520, width: 1040, height: 1040, borderRadius: '50%',
          border: `6px solid ${GOLD}`, boxShadow: `0 0 60px ${PINK}, inset 0 0 60px ${PINK}`,
          transform: `scale(${1 - p})`, opacity: 0.2 + 0.8 * p,
        }}
      />
    </AbsoluteFill>
  );
};

export const Reveal = ({ scene, keyMoments, clip }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const slam = toFrame(keyMoments.senpai - scene.start_ms, fps);
  const t = Math.max(0, (frame - slam) / fps);
  const after = frame >= slam;

  const s = useGsap((tl, s) => {
    tl.fromTo(s, { o: 0 }, { o: 1, duration: 0.08, ease: 'none' }, 0)
      .fromTo(s, { sc: 2.8 }, { sc: 1, duration: 0.95, ease: 'elastic.out(0.9, 0.45)' }, 0)
      .fromTo(s, { rot: -9 }, { rot: 0, duration: 0.8, ease: 'elastic.out(1, 0.5)' }, 0)
      .fromTo(s, { amY: 60, amO: 0 }, { amY: 0, amO: 1, duration: 0.55, ease: 'back.out(2)' }, 0.45);
  }, t, []);

  const sp = useMemo(() => sparkles({ cx: CX, cy: CY, spread: [760, 330], count: 26 }), []);

  // colour push: oversaturated for a beat, then settles
  const push = after ? interpolate(frame - slam, [0, 4, 30], [2.7, 2.7, 1.38], clamp) : 1.38;
  const bright = after ? interpolate(frame - slam, [0, 3, 22], [1.5, 1.5, 1.04], clamp) : 1.04;

  const rayO = after ? interpolate(t, [0, 1.4], [0.95, 0.38], clamp) : 0;
  const rayS = after ? interpolate(t, [0, 0.7], [0.15, 1.7], { ...clamp, easing: (x) => 1 - Math.pow(1 - x, 3) }) : 0;

  return (
    <AbsoluteFill style={{ backgroundColor: DARK }}>
      <AbsoluteFill style={{ filter: `saturate(${push}) contrast(1.1) brightness(${bright})` }}>
        <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, #5a0f45 0%, ${DARK} 62%)` }} />
        {clip && (
          <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.6 }}>
            <OffthreadVideo src={staticFile(clip.file)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </AbsoluteFill>
        )}
        <Gather slam={slam} />

        {/* pink + gold colour burst behind the text */}
        <AbsoluteFill
          style={{
            opacity: rayO, transform: `scale(${rayS}) rotate(${t * 22}deg)`,
            background: 'repeating-conic-gradient(from 0deg, rgba(255,105,180,0.75) 0deg 7deg, rgba(255,215,0,0.6) 7deg 14deg)',
            WebkitMaskImage: `radial-gradient(circle at ${CX}px ${CY}px, #000 0%, transparent 62%)`,
            maskImage: `radial-gradient(circle at ${CX}px ${CY}px, #000 0%, transparent 62%)`,
          }}
        />
        <AbsoluteFill
          style={{
            opacity: after ? interpolate(t, [0, 0.8], [1, 0.45], clamp) : 0,
            background: `radial-gradient(circle at ${CX}px ${CY}px, rgba(255,255,255,0.95) 0%, rgba(255,215,0,0.75) 18%, rgba(255,105,180,0.55) 40%, rgba(255,105,180,0) 70%)`,
            transform: `scale(${interpolate(t, [0, 0.5], [0.3, 1.2], clamp)})`,
          }}
        />

        {after && <Burst x={CX} y={CY} count={170} seed="reveal" life={1.5} />}

        <div
          style={{
            position: 'absolute', left: 0, right: 0, top: CY - 190, textAlign: 'center', opacity: s.o,
            transform: `scale(${Math.max(0.05, s.sc)}) rotate(${s.rot}deg)`, fontFamily: FONT.sans, fontWeight: 900, fontSize: 330,
            letterSpacing: 10, color: WHITE, lineHeight: 1,
            textShadow: `0 8px 0 #d81b7a, 0 0 28px rgba(255,215,0,0.95), 0 0 90px rgba(255,105,180,0.95)`,
          }}
        >
          SENPAI
        </div>
        <div
          style={{
            position: 'absolute', left: 0, right: 0, top: CY + 190, textAlign: 'center', opacity: s.amO,
            transform: `translateY(${s.amY}px)`, fontFamily: FONT.sans, fontWeight: 600, fontSize: 84,
            letterSpacing: 14, color: GOLD, textShadow: '0 0 30px rgba(255,105,180,0.8)',
          }}
        >
          with Amuse
        </div>

        {after && (
          <AbsoluteFill>
            <Lottie animationData={sp} style={{ position: 'absolute', width: 1920, height: 1080 }} />
          </AbsoluteFill>
        )}
      </AbsoluteFill>
      {after && (
        <>
          <Sequence from={slam} durationInFrames={16} name="Slam leak"><PinkLeak frames={15} strength={1} at="50% 45%" /></Sequence>
          <Sequence from={slam} durationInFrames={4} name="Slam flash"><Flash frames={3} strength={0.95} /></Sequence>
        </>
      )}
    </AbsoluteFill>
  );
};
