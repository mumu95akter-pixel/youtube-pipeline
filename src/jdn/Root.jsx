import React from 'react';
import { Composition } from 'remotion';
import { JadenSmith } from './Jaden.jsx';
import props from '../../renders/jaden-smith.json';

// Separate entry point so this video renders without the other videos' compositions.
export const JadenRoot = () => (
  <Composition id="JadenSmith" component={JadenSmith} durationInFrames={30} fps={30} width={1920} height={1080}
    defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
);
