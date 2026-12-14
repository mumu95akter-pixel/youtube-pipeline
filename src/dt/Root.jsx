import React from 'react';
import { Composition } from 'remotion';
import { DanThy } from './DT.jsx';
import { PreRoll } from './Pre.jsx';
import props from '../../renders/dan-thy.json';

// Separate entry point so this video renders without the other videos' compositions.
export const DtRoot = () => (
  <>
    <Composition id="DanThy" component={DanThy} durationInFrames={30} fps={30} width={1920} height={1080}
      defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
    <Composition id="DtPre" component={PreRoll} durationInFrames={60} fps={30} width={1920} height={1080}
      defaultProps={{ piece: 'chapter', durF: 60, title: 'AFTER' }} calculateMetadata={({ props: p }) => ({ durationInFrames: p.durF })} />
  </>
);
