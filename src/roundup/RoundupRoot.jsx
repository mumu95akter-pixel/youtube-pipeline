import React from 'react';
import { Composition } from 'remotion';
import { FPS, HEIGHT, WIDTH } from '../theme.js';
import { RoundupVideo } from './Roundup.jsx';
import roundupProps from '../../renders/roundup.json';

// Separate entry point so this video renders without the other videos' compositions.
export const RoundupRoot = () => (
  <Composition
    id="RoundupVideo"
    component={RoundupVideo}
    durationInFrames={30}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={roundupProps}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil((props.total_ms / 1000) * FPS) })}
  />
);
