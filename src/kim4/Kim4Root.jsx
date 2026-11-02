import React from 'react';
import { Composition } from 'remotion';
import { Kim4 } from './Kim4.jsx';

// 1920x1080 @ 30fps constant. Length comes from props (frames), so the timeline is built
// from vo_words.json, not from the sum of clip lengths (no drift).
export const Kim4Root = () => (
  <Composition
    id="Kim4"
    component={Kim4}
    durationInFrames={30}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{ totalFrames: 30, slots: [], voice: [], music: [], overlays: [] }}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.max(1, props.totalFrames) })}
  />
);
