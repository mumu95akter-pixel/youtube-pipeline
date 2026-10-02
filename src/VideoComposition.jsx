import React from 'react';
import {
  AbsoluteFill,
  Audio,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

// beats: array of ms timestamps from sync.py
// audio: optional filename inside /public
export const VideoComposition = ({ title, beats = [], audio }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const nowMs = (frame / fps) * 1000;

  const titleIn = spring({ frame, fps, config: { damping: 12 } });

  // Pulse on the most recent beat
  const lastBeat = [...beats].reverse().find((b) => b <= nowMs);
  const sinceBeat = lastBeat === undefined ? Infinity : nowMs - lastBeat;
  const pulse = interpolate(sinceBeat, [0, 250], [1.15, 1], {
    extrapolateRight: 'clamp',
  });

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0f0f1a',
        justifyContent: 'center',
        alignItems: 'center',
      }}
    >
      {audio ? <Audio src={staticFile(audio)} /> : null}
      <h1
        style={{
          color: 'white',
          fontFamily: 'sans-serif',
          fontSize: 100,
          opacity: titleIn,
          transform: `translateY(${(1 - titleIn) * 80}px) scale(${pulse})`,
        }}
      >
        {title}
      </h1>
    </AbsoluteFill>
  );
};
