import React from 'react';
import {Composition} from 'remotion';
import {BrakeTest} from './BrakeTest';
import {CONFIG, TOTAL_FRAMES} from './config';

export const Root: React.FC = () => (
  <Composition
    id="BrakeTest"
    component={BrakeTest}
    durationInFrames={TOTAL_FRAMES}
    fps={CONFIG.fps}
    width={CONFIG.width}
    height={CONFIG.height}
  />
);
