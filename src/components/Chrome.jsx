// Persistent "channel" elements: chapter label, channel bug, film look
import React from 'react';
import { AbsoluteFill, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, FONTS } from '../theme.js';
import { useGsap } from '../lib/useGsap.js';

export const ChapterLabel = ({ number, title, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const outAt = durationInFrames / fps - 0.4;
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { box: 0 }, { box: 1, duration: 0.35, ease: 'back.out(2)' }, 0)
      .fromTo(s, { reveal: 100 }, { reveal: 0, duration: 0.6, ease: 'power4.out' }, 0.15)
      .fromTo(s, { out: 0 }, { out: 1, duration: 0.4, ease: 'power2.in' }, outAt);
  }, frame / fps, [outAt]);

  return (
    <div style={{ position: 'absolute', left: 80, top: 70, display: 'flex', alignItems: 'center', gap: 18, opacity: 1 - s.out }}>
      <div
        style={{
          transform: `scale(${s.box})`, backgroundColor: COLORS.accent, color: COLORS.text,
          fontFamily: FONTS.display, fontWeight: 700, fontSize: 30, padding: '4px 14px',
        }}
      >
        {String(number).padStart(2, '0')}
      </div>
      <div
        style={{
          clipPath: `inset(0 ${s.reveal}% 0 0)`, fontFamily: FONTS.display, fontWeight: 500, fontSize: 34,
          letterSpacing: 3, textTransform: 'uppercase', color: COLORS.text, textShadow: '0 2px 12px rgba(0,0,0,0.7)',
        }}
      >
        {title}
      </div>
    </div>
  );
};

export const ChannelBug = ({ channel }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { o: 0, x: 30 }, { o: 1, x: 0, duration: 0.6, ease: 'power3.out' });
  }, frame / fps);

  return (
    <div
      style={{
        position: 'absolute', right: 80, top: 74, display: 'flex', alignItems: 'center', gap: 12,
        opacity: s.o * 0.9, transform: `translateX(${s.x}px)`,
      }}
    >
      <div style={{ width: 12, height: 12, backgroundColor: COLORS.accent }} />
      <div
        style={{
          fontFamily: FONTS.display, fontWeight: 500, fontSize: 26, letterSpacing: 4,
          textTransform: 'uppercase', color: COLORS.text, textShadow: '0 2px 10px rgba(0,0,0,0.7)',
        }}
      >
        {channel}
      </div>
    </div>
  );
};

// Vignette + film grain (+ optional faint scanlines). The grain is a small tiled noise texture shifted to
// a random offset each frame - far cheaper to render than an SVG noise filter.
export const FilmLook = ({ vignette = 0.55, grain = 0.08, scanlines = 0 }) => {
  const frame = useCurrentFrame();
  const x = Math.floor(random(`grain-x-${frame}`) * 256);
  const y = Math.floor(random(`grain-y-${frame}`) * 256);
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(0,0,0,0) 50%, rgba(0,0,0,${vignette}) 100%)` }} />
      <AbsoluteFill
        style={{
          backgroundImage: `url(${staticFile('grain.png')})`,
          backgroundPosition: `${x}px ${y}px`,
          opacity: grain,
          mixBlendMode: 'overlay',
        }}
      />
      {scanlines > 0 && (
        <AbsoluteFill
          style={{
            backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,1) 0px, rgba(0,0,0,1) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)',
            opacity: scanlines,
          }}
        />
      )}
    </AbsoluteFill>
  );
};
