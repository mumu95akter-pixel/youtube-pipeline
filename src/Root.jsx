import React from 'react';
import { Composition } from 'remotion';
import { VideoComposition } from './VideoComposition.jsx';

export const RemotionRoot = () => (
  <Composition
    id="VideoComposition"
    component={VideoComposition}
    durationInFrames={300}
    fps={30}
    width={1920}
    height={1080}
    defaultProps={{
      title: 'Hello YouTube',
      beats: [500, 1000, 1500, 2000, 2500, 3000, 3500, 4000],
      audio: null,
    }}
  />
);
