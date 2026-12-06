import React from 'react';
import { Composition } from 'remotion';
import { WarrenBuffett } from './WB.jsx';
import { PreRoll } from './Pre.jsx';
import { GFX } from './Gfx.jsx';
import props from '../../renders/warren-buffett.json';

// Separate entry point so this video renders without the other videos' compositions.
// WbGfx renders one live graphic alone (stills for the money-graphics check sheet).
const One = (p) => { const G = GFX[p.kind]; return <G s={p} />; };
export const WbRoot = () => (
  <>
    <Composition id="WarrenBuffett" component={WarrenBuffett} durationInFrames={30} fps={30} width={1920} height={1080}
      defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
    <Composition id="WbPre" component={PreRoll} durationInFrames={60} fps={30} width={1920} height={1080}
      defaultProps={{ piece: 'chapter', durF: 60, title: 'The Promise', ledger: '99%', tl0: 0, tl1: 0.25 }} calculateMetadata={({ props: p }) => ({ durationInFrames: p.durF })} />
    <Composition id="WbGfx" component={One} durationInFrames={60} fps={30} width={1920} height={1080}
      defaultProps={{ kind: 'kinetic', arg: 'Power, yes. Ownership, no.', durF: 60, words: [] }} calculateMetadata={({ props: p }) => ({ durationInFrames: p.durF })} />
  </>
);
