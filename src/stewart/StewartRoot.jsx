import React from 'react';
import { Composition } from 'remotion';
import { FPS, HEIGHT, WIDTH } from '../theme.js';
import { StewartVideo } from './Stewart.jsx';
import stewartProps from '../../renders/stewart.json';

// Separate entry point so this video renders without the other videos' compositions.
export const StewartRoot = () => (
  <Composition
    id="StewartVideo"
    component={StewartVideo}
    durationInFrames={30}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={stewartProps}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil((props.total_ms / 1000) * FPS) })}
  />
);
