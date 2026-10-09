import React from 'react';
import { AbsoluteFill, Sequence, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { FONT, toFrame } from './theme.js';
import { Fill, Flash, PinkLeak, clamp } from './parts.jsx';
import { useGsap } from '../lib/useGsap.js';

// [text, start ms in scene, direction, y, rotation]
const HEADLINES = [
  ['CELEB SCANDAL!', 150, -1, 230, -7],
  ['EXCLUSIVE', 700, 1, 760, 5],
  ['SPOTTED!', 1200, -1, 470, 3],
  ['WHO IS THAT?', 1800, 1, 180, -4],
  ['UNTOLD STORY', 2400, -1, 820, 6],
  ['BREAKING', 3000, 1, 340, -6],
  ['SHOCKING!', 3650, -1, 640, 4],
];

// Newspaper headline fragment flying across the frame
const Headline = ({ text, dir, y, rot }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { x: dir * -900 }, { x: dir * 900, duration: 0.95, ease: 'power1.inOut' });
  }, frame / fps, [dir]);
  return (
    <div
      style={{
        position: 'absolute', left: 960 - 330, top: y, width: 660, transform: `translateX(${s.x}px) rotate(${rot}deg)`,
        background: '#f3eddc', color: '#111', fontFamily: FONT.serif, fontWeight: 900, fontSize: 74, lineHeight: 1,
        padding: '16px 28px', textAlign: 'center', letterSpacing: -1,
        clipPath: 'polygon(0 6%, 8% 0, 22% 5%, 40% 0, 63% 6%, 82% 0, 100% 5%, 98% 94%, 80% 100%, 58% 95%, 36% 100%, 14% 94%, 2% 100%)',
        whiteSpace: 'nowrap',
      }}
    >
      {text}
    </div>
  );
};

// One 0.5s paparazzi-style shot: punch zoom, blurred + pixelated face area
const Shot = ({ cut, index, frames }) => {
  const f = useCurrentFrame();
  const dir = index % 2 ? 1 : -1;
  const scale = interpolate(f, [0, frames], [1.2, 1.05], clamp);
  const rot = dir * interpolate(f, [0, frames], [2.2, 0.4], clamp);
  const tx = dir * interpolate(f, [0, frames], [-30, 20], clamp);
  const photo = cut.type === 'image';
  return (
    <AbsoluteFill style={{ transform: `translateX(${tx}px) rotate(${rot}deg) scale(${scale})`, backgroundColor: '#000' }}>
      <Fill cut={cut} style={{ filter: photo ? 'blur(5px)' : 'blur(3px)' }} />
      {photo && cut.pixelated && (
        <AbsoluteFill
          style={{
            WebkitMaskImage: 'radial-gradient(ellipse 34% 46% at 50% 38%, #000 35%, transparent 100%)',
            maskImage: 'radial-gradient(ellipse 34% 46% at 50% 38%, #000 35%, transparent 100%)',
          }}
        >
          <Fill cut={cut} file={cut.pixelated} />
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

export const Hook = ({ scene }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      {/* slightly cooler, paparazzi feel */}
      <AbsoluteFill style={{ filter: 'saturate(1.12) contrast(1.15) brightness(1.02)' }}>
        {scene.cuts.map((cut, i) => {
          const from = toFrame(cut.start_ms - scene.start_ms, fps);
          const to = toFrame(cut.end_ms - scene.start_ms, fps);
          return (
            <Sequence key={i} from={from} durationInFrames={Math.max(1, to - from)} name={`Cut ${i + 1}`}>
              <Shot cut={cut} index={i} frames={to - from} />
              <Flash frames={3} strength={0.85} />
            </Sequence>
          );
        })}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'rgba(110,150,255,0.14)', mixBlendMode: 'soft-light' }} />

      {HEADLINES.map(([text, ms, dir, y, rot]) => (
        <Sequence key={text} from={toFrame(ms, fps)} durationInFrames={Math.round(1.0 * fps)} name={`Headline: ${text}`}>
          <Headline text={text} dir={dir} y={y} rot={rot} />
        </Sequence>
      ))}

      {/* pink light leak on every cut */}
      {scene.cuts.map((cut, i) => (
        <Sequence key={`leak-${i}`} from={toFrame(cut.start_ms - scene.start_ms, fps)} durationInFrames={10} name={`Leak ${i + 1}`}>
          <PinkLeak frames={9} strength={0.8} at={i % 2 ? '25% 30%' : '75% 30%'} />
        </Sequence>
      ))}
    </AbsoluteFill>
  );
};
