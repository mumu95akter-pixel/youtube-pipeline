import React from 'react';
import { Composition } from 'remotion';
import { Supermodels90s } from './SM90.jsx';
import props from '../../renders/supermodels-90s.json';

// Separate entry point so this video renders without the other videos' compositions.
export const SM90Root = () => (
  <Composition id="Supermodels90s" component={Supermodels90s} durationInFrames={30} fps={30} width={1920} height={1080}
    defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
);
