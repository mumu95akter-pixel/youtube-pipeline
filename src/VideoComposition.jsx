import React from 'react';
import { AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig } from 'remotion';
import { COLORS, GRADES } from './theme.js';
import { msToFrames, planOverlays } from './lib/timing.js';
import { TRANSITION_FRAMES } from './lib/transitions.js';
import { SceneView } from './components/SceneView.jsx';
import { LowerThird } from './components/LowerThird.jsx';
import { Callout } from './components/Callout.jsx';
import { TitleCard, TITLE_SECONDS } from './components/TitleCard.jsx';
import { ChannelBug, ChapterLabel, FilmLook } from './components/Chrome.jsx';
import { SoundDesign } from './components/SoundDesign.jsx';

const OVERLAYS = { chapter: ChapterLabel, lower: LowerThird, callout: Callout };

// Props are the scenes.json produced by the Python pipeline:
// parse_script -> beat_sync or voice_sync -> image_search / stock_video /
// clip_download -> sfx -> music
export const VideoComposition = ({ title, channel, grade = 'documentary', scenes = [], audio, voiceover, music, sfx }) => {
  const { fps, durationInFrames } = useVideoConfig();
  const look = GRADES[grade] || GRADES.documentary;

  const timed = scenes.map((s) => {
    const from = msToFrames(s.start_ms, fps);
    return { ...s, from, frames: msToFrames(s.end_ms, fps) - from };
  });

  // Title card at the scene marked [TITLECARD], else the first scene
  const titleScene = timed.find((s) => s.title_card) || timed[0];
  const titleCard = title && titleScene ? { from: titleScene.from, frames: Math.round(TITLE_SECONDS * fps) } : null;
  const overlays = planOverlays(timed, fps, titleCard);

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
              grade={grade}
            />
          </Sequence>
        );
      })}

      <FilmLook vignette={look.vignette} grain={look.grain} scanlines={look.scanlines} />

      {overlays.map(({ type, key, from, frames, props }) => {
        const Overlay = OVERLAYS[type];
        return (
          <Sequence key={key} from={from} durationInFrames={frames} name={`${type}: ${props.title || props.name || props.text}`}>
            <Overlay {...props} durationInFrames={frames} />
          </Sequence>
        );
      })}

      {channel && (
        <Sequence from={titleCard && titleCard.from === 0 ? titleCard.frames : 0} name="Channel bug">
          <ChannelBug channel={channel} />
        </Sequence>
      )}
      {titleCard && (
        <Sequence from={titleCard.from} durationInFrames={titleCard.frames} name="Title card">
          <TitleCard title={title} channel={channel} />
        </Sequence>
      )}

      <SoundDesign scenes={timed} voiceover={voiceover} music={music} sfx={sfx} total={durationInFrames} fps={fps} />
      {audio?.file && <Audio src={staticFile(audio.file)} />}
    </AbsoluteFill>
  );
};
