import React from 'react';
import { Composition } from 'remotion';
import { TrumpPlaza } from './Trump.jsx';
import props from '../../renders/trump-plaza.json';

// Separate entry point so this video renders without the other videos' compositions.
export const TrumpRoot = () => (
  <Composition
    id="TrumpPlaza"
    component={TrumpPlaza}
    durationInFrames={30}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={props}
    calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })}
  />
);
