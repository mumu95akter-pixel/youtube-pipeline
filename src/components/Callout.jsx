import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { COLORS, FONTS, HEIGHT, WIDTH } from '../theme.js';
import { calloutFrame } from '../lottie/shapes.js';
import { useGsap } from '../lib/useGsap.js';

const W = 1400;

// Big on-screen quote / fact, revealed word by word
export const Callout = ({ text, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = useMemo(() => text.split(/\s+/), [text]);
  const fontSize = text.length <= 40 ? 76 : text.length <= 90 ? 60 : 46;
  const h = text.length <= 40 ? 240 : text.length <= 90 ? 320 : 400;
  const frameData = useMemo(() => calloutFrame({ w: W, h }), [h]);

  const outAt = durationInFrames / fps - 0.45;
  const s = useGsap((tl, s) => {
    s.words = words.map(() => ({ y: 0, o: 0 }));
    tl.fromTo(s.words, { y: 40, o: 0 }, { y: 0, o: 1, duration: 0.5, ease: 'power3.out', stagger: 0.06 }, 0.4)
      .fromTo(s, { out: 0 }, { out: 1, duration: 0.45, ease: 'power2.in' }, outAt);
  }, frame / fps, [words, outAt]);

  return (
    <AbsoluteFill style={{ opacity: 1 - s.out, transform: `scale(${1 - s.out * 0.04})` }}>
      <Lottie animationData={frameData} style={{ position: 'absolute', width: WIDTH, height: HEIGHT }} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div
          style={{
            width: W - 160, textAlign: 'center',
            fontFamily: FONTS.display, fontWeight: 500, fontSize, lineHeight: 1.2, color: COLORS.text,
          }}
        >
          {words.map((word, i) => (
            <span
              key={i}
              style={{
                display: 'inline-block', marginRight: '0.28em',
                transform: `translateY(${s.words[i].y}px)`, opacity: s.words[i].o,
              }}
            >
              {word}
            </span>
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
