import React from 'react';
import { Composition } from 'remotion';
import { FPS, HEIGHT, WIDTH } from '../theme.js';
import { KimVideo } from './Kim.jsx';
import kimProps from '../../renders/kim.json';

export const KimRoot = () => (
  <Composition
    id="KimVideo"
    component={KimVideo}
    durationInFrames={30}
    fps={FPS}
    width={WIDTH}
    height={HEIGHT}
    defaultProps={kimProps}
    calculateMetadata={({ props }) => ({ durationInFrames: Math.ceil((props.total_ms / 1000) * FPS) })}
  />
);
