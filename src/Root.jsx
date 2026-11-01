import React from 'react';
import { Composition } from 'remotion';
import { VideoComposition } from './VideoComposition.jsx';
import { FPS, HEIGHT, WIDTH } from './theme.js';
import { SenpaiIntro } from './senpai/SenpaiIntro.jsx';
import senpaiProps from '../renders/senpai-intro.json';
import { TributeVideo } from './tribute/Tribute.jsx';
import tributeProps from '../renders/mitte.json';

// Preview data for Remotion Studio (no media needed). Real renders pass
// out/scenes.json with --props.
const sample = {
  title: 'The Race to Mars',
  channel: 'Deep Orbit',
  audio: { file: null, duration_ms: 15000 },
  scenes: [
    { index: 1, title: 'Opening', start_ms: 0, end_ms: 6000, duration_ms: 6000, transition: 'fade',
      keywords: ['Mars', 'NASA', 'SpaceX'], beats_ms: [600, 1200, 1800, 2400, 3000, 3600, 4200, 4800, 5400],
      lower_thirds: [], callouts: [] },
    { index: 2, title: 'The Billionaire Bet', start_ms: 6000, end_ms: 11000, duration_ms: 5000, transition: 'glitch',
      keywords: ['Elon Musk', 'Starship'], beats_ms: [0, 600, 1200, 1800, 2400, 3000, 3600, 4200, 4800],
      lower_thirds: [{ name: 'Elon Musk', role: 'CEO, SpaceX' }], callouts: [] },
    { index: 3, title: 'The Science', start_ms: 11000, end_ms: 15000, duration_ms: 4000, transition: 'zoom',
      keywords: ['radiation', 'dust storms'], beats_ms: [0, 600, 1200, 1800, 2400, 3000, 3600],
      lower_thirds: [], callouts: ['Radiation is the biggest unsolved problem'] },
  ],
};

const calculateMetadata = ({ props }) => {
  const scenes = props.scenes || [];
  if (scenes.some((s) => s.start_ms == null)) {
    throw new Error('scenes.json has no timing - run beat_sync.py before rendering');
  }
  const endMs = props.audio?.duration_ms ?? scenes.at(-1)?.end_ms ?? 10000;
  return { durationInFrames: Math.max(1, Math.ceil((endMs / 1000) * FPS)) };
};

export const RemotionRoot = () => (
  <>
  <Composition
    id="VideoComposition"
    component={VideoComposition}
    durationInFrames={450}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={sample}
    calculateMetadata={calculateMetadata}
  />
  <Composition
    id="SenpaiIntro"
    component={SenpaiIntro}
    durationInFrames={36 * FPS}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={senpaiProps}
  />
  <Composition
    id="TributeVideo"
    component={TributeVideo}
    durationInFrames={30}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={tributeProps}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil((props.total_ms / 1000) * FPS) })}
  />
  </>
);
