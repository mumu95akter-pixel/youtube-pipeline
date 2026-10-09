import React, { useMemo } from 'react';
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { FONT, GOLD, PINK, WHITE, toFrame } from './theme.js';
import { Fill, PinkLeak, Pill, WARM_FILTER, WarmGrade, clamp } from './parts.jsx';
import { starBurst } from './lottie.js';
import { useGsap } from '../lib/useGsap.js';

export const WHIP = 5; // frames of whip pan between images

const out = (x) => 1 - Math.pow(1 - x, 3);
const inOut = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

// One image slot. Slides in from the right (whip pan) and out to the left.
const Slot = ({ cut, first, last, frames }) => {
  const f = useCurrentFrame();
  const inP = first ? 1 : inOut(clamp01(f / WHIP));
  const outP = last ? 0 : inOut(clamp01((f - (frames - WHIP)) / WHIP));
  const x = (1 - inP) * 100 - outP * 100;
  const speed = Math.abs((1 - inP) * (1 - inP)) + outP * outP;
  const blur = Math.min(28, 40 * (inP < 1 ? 1 - inP : 0) + 40 * outP);
  const zoom = interpolate(f, [0, frames], [1.02, 1.1], clamp);
  const old = cut.old;
  return (
    <AbsoluteFill style={{ transform: `translateX(${x}%)`, filter: `blur(${blur * (speed > 0 ? 1 : 0)}px)`, overflow: 'hidden', backgroundColor: '#000' }}>
      <AbsoluteFill style={{ transform: `scale(${zoom})`, filter: old ? 'sepia(0.35) contrast(1.1)' : undefined }}>
        <Fill cut={cut} />
      </AbsoluteFill>
      {old && (
        <AbsoluteFill
          style={{
            backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.4) 0px, rgba(0,0,0,0.4) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)',
            opacity: interpolate(f, [0, 10, 22], [1, 1, 0.35], clamp),
          }}
        />
      )}
    </AbsoluteFill>
  );
};
const clamp01 = (x) => Math.min(1, Math.max(0, x));

// Pink name tag, bottom left
const Tag = ({ name, frames }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { x: -420, o: 0 }, { x: 0, o: 1, duration: 0.35, ease: 'back.out(1.6)' }, 0.05);
  }, f / fps, []);
  const o = interpolate(f, [frames - 5, frames], [1, 0], clamp) * s.o;
  return (
    <div style={{ position: 'absolute', left: 90, bottom: 110, transform: `translateX(${s.x}px)`, opacity: o }}>
      <Pill style={{ fontSize: 40, letterSpacing: 2, padding: '8px 28px' }}>{name}</Pill>
    </div>
  );
};

// Title card that flashes in then out: GSAP back/elastic scale
const Card = ({ text, x, y, rot = -4, size = 110, frames, bursty }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = frames / fps;
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { sc: 0, o: 1 }, { sc: 1, duration: 0.4, ease: bursty ? 'elastic.out(1, 0.45)' : 'back.out(2.2)' }, 0)
      .to(s, { sc: 0, o: 0, duration: 0.18, ease: 'power3.in' }, dur - 0.18);
  }, f / fps, [dur]);
  const burst = useMemo(() => starBurst({ cx: x, cy: y }), [x, y]);
  return (
    <AbsoluteFill>
      {bursty && <Lottie animationData={burst} style={{ position: 'absolute', width: 1920, height: 1080 }} />}
      <div
        style={{
          position: 'absolute', left: x, top: y, transform: `translate(-50%, -50%) rotate(${rot}deg) scale(${s.sc})`, opacity: s.o,
          background: `linear-gradient(100deg, ${PINK}, #ff3d9a)`, padding: '14px 52px 18px', borderRadius: 18,
          fontFamily: FONT.sans, fontWeight: 900, fontSize: size, color: WHITE, whiteSpace: 'nowrap', letterSpacing: 2,
          boxShadow: `0 10px 0 ${GOLD}, 0 20px 60px rgba(255,105,180,0.7)`, textShadow: '0 4px 0 rgba(0,0,0,0.18)',
        }}
      >
        {text}
      </div>
    </AbsoluteFill>
  );
};

export const Cover = ({ scene, keyMoments }) => {
  const { fps } = useVideoConfig();
  const rel = (ms) => toFrame(ms - scene.start_ms, fps);
  const cuts = scene.cuts;
  const total = rel(scene.end_ms);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <AbsoluteFill style={{ filter: WARM_FILTER }}>
        {cuts.map((cut, i) => {
          const from = i === 0 ? 0 : rel(cut.start_ms) - WHIP;
          const to = i === cuts.length - 1 ? total : rel(cut.end_ms);
          return (
            <Sequence key={i} from={from} durationInFrames={to - from} name={`Slot ${i + 1}`}>
              <Slot cut={cut} first={i === 0} last={i === cuts.length - 1} frames={to - from} />
            </Sequence>
          );
        })}
      </AbsoluteFill>
      <WarmGrade />

      {/* pink tint flash + light leak between cuts */}
      {cuts.slice(1).map((cut, i) => (
        <Sequence key={`t-${i}`} from={rel(cut.start_ms) - 2} durationInFrames={10} name={`Pink tint ${i + 1}`}>
          <PinkTint />
          <PinkLeak frames={9} strength={0.7} at={i % 2 ? '25% 70%' : '75% 30%'} />
        </Sequence>
      ))}

      {cuts.filter((c) => c.label).map((c, i) => (
        <Sequence key={`tag-${i}`} from={rel(c.start_ms) + 3} durationInFrames={Math.max(12, rel(c.end_ms) - rel(c.start_ms) - 3)} name={`Tag: ${c.label}`}>
          <Tag name={c.label} frames={Math.max(12, rel(c.end_ms) - rel(c.start_ms) - 3)} />
        </Sequence>
      ))}

      <Sequence from={rel(keyMoments.latest) - 4} durationInFrames={34} name="Card: Latest celeb news">
        <Card text="LATEST CELEB NEWS" x={960} y={190} size={96} rot={-2} frames={34} />
      </Sequence>
      <Sequence from={rel(keyMoments.real) - 4} durationInFrames={30} name="Card: Real stories">
        <Card text="REAL STORIES" x={1220} y={250} size={110} rot={3} frames={30} />
      </Sequence>
      <Sequence from={rel(keyMoments.facts) - 4} durationInFrames={44} name="Card: Fun facts">
        <Card text="FUN FACTS" x={960} y={480} size={190} rot={-5} frames={44} bursty />
      </Sequence>
    </AbsoluteFill>
  );
};

const PinkTint = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ backgroundColor: PINK, mixBlendMode: 'screen', opacity: interpolate(f, [0, 8], [0.55, 0], clamp) }} />;
};
