import React from 'react';
import { AbsoluteFill, interpolate, random, useCurrentFrame, useVideoConfig } from 'remotion';
import { COLORS, GRADES } from '../theme.js';
import { useTransition } from '../lib/transitions.js';
import { msToFrames, spokenAt } from '../lib/timing.js';
import { SceneMedia } from './SceneMedia.jsx';
import { ArchiveLook, LightLeak, RedAlert, shakeTransform } from './Effects.jsx';

// Small scale "punch" on every music beat inside the scene (beat-synced videos)
const beatPunch = (beats, frame, fps) => {
  const now = (frame / fps) * 1000;
  let last = -Infinity;
  for (const b of beats || []) {
    if (b > now) break;
    last = b;
  }
  return interpolate(now - last, [0, 220], [1.025, 1], { extrapolateRight: 'clamp' });
};

// Horizontal slices of the frame, displaced and colour-shifted
const GlitchSlices = ({ amount, seed, children }) => (
  <>
    {[0, 1, 2].map((k) => {
      const top = random(`${seed}-top-${k}`) * 85;
      const height = 4 + random(`${seed}-h-${k}`) * 14;
      const shift = (random(`${seed}-x-${k}`) - 0.5) * 160 * amount;
      return (
        <AbsoluteFill
          key={k}
          style={{
            clipPath: `inset(${top}% 0 ${Math.max(0, 100 - top - height)}% 0)`,
            transform: `translateX(${shift}px)`,
            filter: `hue-rotate(${k * 120}deg) saturate(2.5)`,
            opacity: 0.85,
          }}
        >
          {children}
        </AbsoluteFill>
      );
    })}
  </>
);

export const SceneView = ({ scene, enter, exit, sceneFrames, extraFrames, grade = 'documentary' }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = useTransition(enter, exit, frame, sceneFrames);
  const look = GRADES[grade] || GRADES.documentary;
  const fx = new Set(scene.fx || []);
  const archive = fx.has('archive');
  const filter = archive ? `${look.filter} grayscale(0.55) sepia(0.15)` : look.filter;

  const punch = beatPunch(scene.beats_ms, frame, fps);
  const shake = fx.has('shake') ? shakeTransform(frame, fps, `shake-${scene.index}`) : '';
  const jitter = t.glitch ? (random(`jit-${scene.index}-${frame}`) - 0.5) * 50 * t.glitch : 0;
  const alertWord = scene.fx_at?.alert;
  const alertMs = alertWord ? spokenAt(scene, alertWord) : null;
  const alertFrame = alertMs === null ? 0 : msToFrames(alertMs, fps);

  return (
    <>
      <AbsoluteFill
        style={{
          opacity: t.opacity,
          transform: `translateX(calc(${t.x}% + ${jitter}px)) scale(${t.scale})`,
          filter: `blur(${t.blur}px) brightness(${t.brightness})`,
          clipPath: t.wipe > 0 ? `inset(0 0 0 ${t.wipe}%)` : undefined,
          overflow: 'hidden',
          backgroundColor: COLORS.ink,
        }}
      >
        <AbsoluteFill style={{ transform: `${shake} scale(${punch})`, filter }}>
          <SceneMedia scene={scene} extraFrames={extraFrames} slowmo={fx.has('slowmo')} />
        </AbsoluteFill>

        {t.glitch > 0 && (
          <GlitchSlices amount={t.glitch} seed={`${scene.index}-${frame}`}>
            <AbsoluteFill style={{ filter }}>
              <SceneMedia scene={scene} extraFrames={extraFrames} slowmo={fx.has('slowmo')} muted />
            </AbsoluteFill>
          </GlitchSlices>
        )}

        {look.layers.map((layer, i) => <AbsoluteFill key={i} style={layer} />)}
        {archive && <ArchiveLook frame={frame} />}
        {fx.has('alert') && <RedAlert frame={frame} fps={fps} startFrame={alertFrame} />}

        {/* Keeps lower thirds readable over bright footage */}
        <AbsoluteFill style={{ background: 'linear-gradient(to top, rgba(0,0,0,0.65) 0%, rgba(0,0,0,0) 38%)' }} />

        {t.wipe > 0 && (
          <div
            style={{
              position: 'absolute', top: 0, bottom: 0, left: `${t.wipe}%`, width: 10, marginLeft: -5,
              backgroundColor: COLORS.accent, boxShadow: `0 0 40px 8px ${COLORS.accent}`,
            }}
          />
        )}
      </AbsoluteFill>

      {/* Outside the scene's own opacity so they flare at full strength on the cut */}
      <LightLeak amount={t.leak} />
      {t.flash > 0 && <AbsoluteFill style={{ backgroundColor: '#fff', opacity: t.flash }} />}
    </>
  );
};
