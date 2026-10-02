import React, { useMemo } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { COLORS, FONTS, HEIGHT, WIDTH } from '../theme.js';
import { panelReveal } from '../lottie/shapes.js';
import { useGsap } from '../lib/useGsap.js';

const X = 110;
const BOTTOM = 110;

export const LowerThird = ({ name, role, durationInFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Rough text widths so the Lottie panel fits the text
  const w = Math.min(1150, Math.max(name.length * 29, (role || '').length * 16) + 110);
  const h = role ? 150 : 110;
  const y = HEIGHT - BOTTOM - h;
  const panel = useMemo(() => panelReveal({ x: X, y, w, h }), [y, w, h]);

  const outAt = durationInFrames / fps - 0.45;
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { nameY: 110, nameO: 0 }, { nameY: 0, nameO: 1, duration: 0.55, ease: 'power3.out' }, 0.3)
      .fromTo(s, { roleY: 110, roleO: 0 }, { roleY: 0, roleO: 1, duration: 0.55, ease: 'power3.out' }, 0.45)
      .fromTo(s, { out: 0 }, { out: 1, duration: 0.45, ease: 'power2.in' }, outAt);
  }, frame / fps, [outAt]);

  return (
    <AbsoluteFill style={{ opacity: 1 - s.out, transform: `translateX(${-s.out * 60}px)` }}>
      <Lottie animationData={panel} style={{ position: 'absolute', width: WIDTH, height: HEIGHT }} />
      <div
        style={{
          position: 'absolute', left: X + 48, top: y, height: h, width: w - 60,
          display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 4,
        }}
      >
        <div style={{ overflow: 'hidden' }}>
          <div
            style={{
              transform: `translateY(${s.nameY}%)`, opacity: s.nameO,
              fontFamily: FONTS.display, fontWeight: 700, fontSize: 54, lineHeight: 1.1,
              letterSpacing: 1, textTransform: 'uppercase', color: COLORS.text, whiteSpace: 'nowrap',
            }}
          >
            {name}
          </div>
        </div>
        {role && (
          <div style={{ overflow: 'hidden' }}>
            <div
              style={{
                transform: `translateY(${s.roleY}%)`, opacity: s.roleO,
                fontFamily: FONTS.body, fontWeight: 400, fontSize: 28, color: COLORS.muted, whiteSpace: 'nowrap',
              }}
            >
              {role}
            </div>
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
