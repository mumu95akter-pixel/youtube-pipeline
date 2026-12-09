import React from 'react';
import { Composition } from 'remotion';
import { AdultStarsPart2 } from './AS2.jsx';
import props from '../../renders/adult-stars-part2.json';

// Separate entry point so this video renders without the other videos' compositions.
export const AS2Root = () => (
  <Composition id="AdultStarsPart2" component={AdultStarsPart2} durationInFrames={30} fps={30} width={1920} height={1080}
    defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
);
