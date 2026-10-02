import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { COLORS, FONTS, HEIGHT, WIDTH } from '../theme.js';
import { titleRings } from '../lottie/shapes.js';
import { useGsap } from '../lib/useGsap.js';

export const TITLE_SECONDS = 3.8;

export const TitleCard = ({ title, channel }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rings = useMemo(() => titleRings(), []);
  const letters = useMemo(() => [...title], [title]);
  const fontSize = title.length > 28 ? 84 : 120;

  const s = useGsap((tl, s) => {
    s.letters = letters.map(() => ({ y: 0, o: 0 }));
    tl.fromTo(s, { bg: 0 }, { bg: 0.72, duration: 0.4, ease: 'sine.out' }, 0)
      .fromTo(s.letters, { y: 120, o: 0 }, { y: 0, o: 1, duration: 0.7, ease: 'expo.out', stagger: 0.025 }, 0.35)
      .fromTo(s, { kicker: 0 }, { kicker: 1, duration: 0.6, ease: 'power3.out' }, 0.2)
      .fromTo(s, { out: 0 }, { out: 1, duration: 0.55, ease: 'power3.in' }, TITLE_SECONDS - 0.55)
      .to(s, { bg: 0, duration: 0.55, ease: 'power2.in' }, TITLE_SECONDS - 0.55);
  }, frame / fps, [letters]);

  return (
    <AbsoluteFill style={{ backgroundColor: `rgba(5,7,10,${s.bg})` }}>
      <AbsoluteFill style={{ opacity: 1 - s.out, transform: `scale(${1 + s.out * 0.08})` }}>
        <Lottie animationData={rings} style={{ position: 'absolute', width: WIDTH, height: HEIGHT }} />
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', gap: 18 }}>
          {channel && (
            <div
              style={{
                opacity: s.kicker, letterSpacing: 4 + s.kicker * 10,
                fontFamily: FONTS.body, fontWeight: 600, fontSize: 26, color: COLORS.accent, textTransform: 'uppercase',
              }}
            >
              {channel} presents
            </div>
          )}
          <div
            style={{
              display: 'flex', overflow: 'hidden', padding: '0 40px', maxWidth: 1700, flexWrap: 'wrap', justifyContent: 'center',
              fontFamily: FONTS.display, fontWeight: 700, fontSize, lineHeight: 1.05,
              textTransform: 'uppercase', color: COLORS.text, textShadow: '0 8px 40px rgba(0,0,0,0.6)',
            }}
          >
            {letters.map((ch, i) => (
              <span
                key={i}
                style={{
                  display: 'inline-block', whiteSpace: 'pre',
                  transform: `translateY(${s.letters[i].y}%)`, opacity: s.letters[i].o,
                }}
              >
                {ch}
              </span>
            ))}
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
