import React from 'react';
import { Composition } from 'remotion';
import { JenniferLawrence } from './JL.jsx';
import { JLSampler } from './Sampler.jsx';
import props from '../../renders/jennifer-lawrence.json';

// Separate entry point so this video renders without the other videos' compositions.
export const JLRoot = () => (
  <>
    <Composition id="JenniferLawrence" component={JenniferLawrence} durationInFrames={30} fps={30} width={1920} height={1080}
      defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
    <Composition id="JLSampler" component={JLSampler} durationInFrames={1} fps={30} width={1920} height={1080}
      defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: Math.max(1, (p.samples || []).length) })} />
  </>
);
