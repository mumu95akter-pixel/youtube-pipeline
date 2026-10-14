import React from 'react';
import { Composition } from 'remotion';
import { FPS, HEIGHT, WIDTH } from '../theme.js';
import { LangleyVideo } from './Langley.jsx';
import langleyProps from '../../renders/langley.json';

// Separate entry point so this video renders without the other videos' compositions.
export const LangleyRoot = () => (
  <Composition
    id="LangleyVideo"
    component={LangleyVideo}
    durationInFrames={30}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={langleyProps}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil((props.total_ms / 1000) * FPS) })}
  />
);
