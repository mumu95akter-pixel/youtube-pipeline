import React from 'react';
import { Composition, Freeze, useCurrentFrame } from 'remotion';
import { AllisonMack } from './AM.jsx';
import { PreRoll } from './Pre.jsx';
import props from '../../renders/allison-mack.json';

// AmStills: frame i shows the main video frozen at frames[i] (local check sheets only; never used by the workflow).
const Stills = ({ frames, ...p }) => { const i = useCurrentFrame(); return <Freeze frame={frames[Math.min(i, frames.length - 1)]}><AllisonMack {...p} audio={null} /></Freeze>; };

// Separate entry point so this video renders without the other videos' compositions.
// AmPre renders one pre-rendered piece (ACT card, pyramid, chart) from a job in props.pre.
export const AmRoot = () => (
  <>
    <Composition id="AllisonMack" component={AllisonMack} durationInFrames={30} fps={30} width={1920} height={1080}
      defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
    <Composition id="AmPre" component={PreRoll} durationInFrames={60} fps={30} width={1920} height={1080}
      defaultProps={props.pre[0]} calculateMetadata={({ props: p }) => ({ durationInFrames: p.durF })} />
    <Composition id="AmStills" component={Stills} durationInFrames={1} fps={30} width={1920} height={1080}
      defaultProps={{ ...props, frames: [0] }} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
  </>
);
