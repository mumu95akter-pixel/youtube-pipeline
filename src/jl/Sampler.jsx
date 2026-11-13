import React from 'react';
import { Freeze, useCurrentFrame } from 'remotion';
import { JenniferLawrence } from './JL.jsx';
// QC helper: output frame i shows main-timeline frame samples[i] (no audio).
export const JLSampler = ({ samples = [], ...p }) => {
  const f = useCurrentFrame();
  return <Freeze frame={samples[Math.min(f, samples.length - 1)] || 0}><JenniferLawrence {...p} voice={[]} music={[]} sfx={[]} /></Freeze>;
};
