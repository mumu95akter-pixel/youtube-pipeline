import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { COLORS } from './theme.js';
import { msToFrames, planOverlays } from './lib/timing.js';
import { TRANSITION_FRAMES } from './lib/transitions.js';
import { SceneView } from './components/SceneView.jsx';
import { LowerThird } from './components/LowerThird.jsx';
import { Callout } from './components/Callout.jsx';
import { TitleCard, TITLE_SECONDS } from './components/TitleCard.jsx';
import { ChannelBug, ChapterLabel, FilmLook } from './components/Chrome.jsx';

const OVERLAYS = { chapter: ChapterLabel, lower: LowerThird, callout: Callout };

// Props are the scenes.json produced by the Python pipeline
// (parse_script.py -> beat_sync.py -> image_search.py -> clip_download.py)
export const VideoComposition = ({ title, channel, scenes = [], audio }) => {
  const { fps } = useVideoConfig();
  const titleFrames = title ? Math.round(TITLE_SECONDS * fps) : 0;

  const timed = scenes.map((s) => {
    const from = msToFrames(s.start_ms, fps);
    return { ...s, from, frames: msToFrames(s.end_ms, fps) - from };
  });
  const overlays = planOverlays(timed, fps, titleFrames);

  return (
    <AbsoluteFill style={{ backgroundColor: COLORS.ink }}>
      {timed.map((s, i) => {
        const next = timed[i + 1];
        const extraFrames = next ? TRANSITION_FRAMES[next.transition] || 0 : 0;
        return (
          <Sequence key={s.index} from={s.from} durationInFrames={s.frames + extraFrames} name={`Scene ${s.index}: ${s.title}`}>
            <SceneView
              scene={s}
              enter={i === 0 ? 'fade' : s.transition}
              exit={next?.transition}
              sceneFrames={s.frames}
              extraFrames={extraFrames}
            />
          </Sequence>
        );
      })}

      <FilmLook />

      {overlays.map(({ type, key, from, frames, props }) => {
        const Overlay = OVERLAYS[type];
        return (
          <Sequence key={key} from={from} durationInFrames={frames} name={`${type}: ${props.title || props.name || props.text}`}>
            <Overlay {...props} durationInFrames={frames} />
          </Sequence>
        );
      })}

      {channel && (
        <Sequence from={titleFrames} name="Channel bug">
          <ChannelBug channel={channel} />
        </Sequence>
      )}
      {title && (
        <Sequence durationInFrames={titleFrames} name="Title card">
          <TitleCard title={title} channel={channel} />
        </Sequence>
      )}

      {audio?.file && <Audio src={staticFile(audio.file)} />}
    </AbsoluteFill>
  );
};
