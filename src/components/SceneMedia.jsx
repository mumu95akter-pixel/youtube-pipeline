import React from 'react';
import {
  AbsoluteFill,
  Freeze,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { COLORS, FONTS } from '../theme.js';
import { msToFrames, planMediaSlots } from '../lib/timing.js';

const CLIP_VOLUME = 0.25; // keep clip audio under the music/voice-over
const fill = { width: '100%', height: '100%', objectFit: 'cover' };

// Slow documentary push-in, alternating pan direction per image
const KenBurns = ({ file, slotIndex, frames, slowmo }) => {
  const frame = useCurrentFrame();
  const p = Math.min(frame / Math.max(frames, 1), 1);
  const dir = slotIndex % 2 === 0 ? 1 : -1;
  const drift = slowmo ? 0.5 : 1;
  const scale = interpolate(p, [0, 1], [1.06, 1.06 + 0.1 * drift]);
  const x = interpolate(p, [0, 1], [-1.5 * dir * drift, 1.5 * dir * drift]);
  return (
    <AbsoluteFill style={{ transform: `scale(${scale}) translateX(${x}%)` }}>
      <Img src={staticFile(file)} style={fill} />
    </AbsoluteFill>
  );
};

const SLOWMO_RATE = 0.5;

// Plays the clip, then holds its last frame if the slot is longer.
// At playbackRate r the clip lasts clipFrames / r frames on the timeline.
const Clip = ({ file, clipFrames, muted, rate = 1 }) => {
  const playFrames = Math.max(Math.floor(clipFrames / rate), 1);
  return (
    <>
      <Sequence durationInFrames={playFrames} layout="none">
        <OffthreadVideo src={staticFile(file)} style={fill} playbackRate={rate} volume={muted ? 0 : CLIP_VOLUME} />
      </Sequence>
      <Sequence from={playFrames} layout="none">
        <Freeze frame={playFrames - 1}>
          <OffthreadVideo src={staticFile(file)} style={fill} playbackRate={rate} muted />
        </Freeze>
      </Sequence>
    </>
  );
};

// Used when a scene has no images or clips: drifting keyword typography
const TypeBackground = ({ scene }) => {
  const frame = useCurrentFrame();
  const words = (scene.keywords || []).slice(0, 4);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 30% 40%, #1E2533 0%, ${COLORS.ink} 70%)` }}>
      {words.map((w, i) => (
        <div
          key={w}
          style={{
            position: 'absolute',
            left: `${8 + (i % 2) * 30}%`,
            top: `${12 + i * 21}%`,
            transform: `translateX(${(i % 2 ? -1 : 1) * frame * 0.6}px)`,
            fontFamily: FONTS.display,
            fontWeight: 700,
            fontSize: 190,
            textTransform: 'uppercase',
            whiteSpace: 'nowrap',
            color: 'transparent',
            WebkitTextStroke: `2px rgba(255,255,255,${0.16 - i * 0.025})`,
          }}
        >
          {w}
        </div>
      ))}
    </AbsoluteFill>
  );
};

export const SceneMedia = ({ scene, extraFrames, muted = false, slowmo = false }) => {
  const { fps } = useVideoConfig();
  const slots = planMediaSlots(scene);
  if (!slots.length) return <TypeBackground scene={scene} />;

  return (
    <AbsoluteFill>
      {slots.map((slot, i) => {
        const from = msToFrames(slot.start, fps);
        const frames = msToFrames(slot.end, fps) - from + (i === slots.length - 1 ? extraFrames : 0);
        return (
          <Sequence key={slot.key} from={from} durationInFrames={Math.max(frames, 1)}>
            {slot.type === 'image' ? (
              <KenBurns file={slot.file} slotIndex={i} frames={frames} slowmo={slowmo} />
            ) : (
              <Clip
                file={slot.file}
                clipFrames={Math.max(msToFrames(slot.clipMs, fps), 1)}
                muted={muted}
                rate={slowmo ? SLOWMO_RATE : 1}
              />
            )}
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
