import React, { useMemo } from 'react';
import { AbsoluteFill, Audio, Sequence, interpolate, staticFile, useVideoConfig } from 'remotion';
import { toFrame } from './theme.js';
import { FilmLook } from '../components/Chrome.jsx';
import { Hook } from './Hook.jsx';
import { Reveal } from './Reveal.jsx';
import { Cover, WHIP } from './Cover.jsx';
import { Host } from './Host.jsx';
import { Cta } from './Cta.jsx';

const CROSSFADE = 16; // frames the cover scene stays under the host scene's fade-in

// Music level (0-1) by second: 60% swell on the name reveal, 20% under the
// mysterious host scene with a near-silent beat, 80% on the final frame
const MUSIC_KEYS = [
  [0, 0], [0.3, 0.38], [5.0, 0.38], [6.5, 0.3], [6.93, 0.22], [7.0, 0.62], [8.3, 0.6], [9.5, 0.42],
  [15.4, 0.42], [16.0, 0.2], [17.45, 0.2], [17.7, 0.04], [18.3, 0.04], [18.8, 0.2], [21.0, 0.2],
  [21.5, 0.5], [27.3, 0.55], [27.4, 0.8], [36, 0.8],
];

const speechAmount = (t, speech) => {
  let a = 0;
  for (const [s, e] of speech || []) {
    const v = interpolate(t * 1000, [s - 150, s, e, e + 250], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
    a = Math.max(a, v);
  }
  return a;
};

const musicVolume = (t, speech) => {
  const base = interpolate(t, MUSIC_KEYS.map((k) => k[0]), MUSIC_KEYS.map((k) => k[1]));
  // sit under the voice, except through the reveal swell
  const protectedWindow = t > 6.9 && t < 8.2;
  const duck = protectedWindow ? 0.85 : 1 - 0.42 * speechAmount(t, speech);
  return base * duck;
};

const Sfx = ({ sound, ms, volume = 0.5, frames = 45, fps }) =>
  sound ? (
    <Sequence from={Math.max(0, toFrame(ms, fps))} durationInFrames={frames} name={`SFX ${sound.title}`}>
      <Audio src={staticFile(sound.file)} volume={volume} />
    </Sequence>
  ) : null;

const SoundDesign = ({ scenes, key_, sfx, voiceover, music, fps, total }) => {
  const speech = voiceover?.speech_ms;
  const vols = useMemo(() => Array.from({ length: total }, (_, f) => musicVolume(f / fps, speech)), [total, fps, speech]);
  const pick = (k) => sfx?.[k]?.[0];
  const [hook, , cover, host, cta] = scenes;
  const whipMs = (WHIP / fps) * 1000;
  return (
    <>
      <Audio src={staticFile(voiceover.file)} />
      <Sequence from={0} name="Music">
        <Audio
          src={staticFile(music.file)}
          startFrom={toFrame(music.start_offset_ms, fps)}
          volume={(f) => vols[Math.min(f, total - 1)]}
        />
      </Sequence>

      {/* Scene 1: rapid-fire shutter + whoosh on every cut, crowd murmur */}
      <Sfx sound={pick('crowd')} ms={0} volume={0.3} frames={toFrame(hook.end_ms, fps)} fps={fps} />
      {hook.cuts.map((c, i) => (
        <React.Fragment key={`h${i}`}>
          <Sfx sound={pick('shutter')} ms={c.start_ms} volume={0.55} frames={14} fps={fps} />
          <Sfx sound={pick('whoosh')} ms={c.start_ms - 40} volume={0.28} frames={12} fps={fps} />
        </React.Fragment>
      ))}

      {/* Scene 2: bass hit + sparkle + cheer on "Senpai" */}
      <Sfx sound={pick('whoosh')} ms={key_.senpai - 700} volume={0.4} frames={30} fps={fps} />
      <Sfx sound={pick('bass')} ms={key_.senpai - 60} volume={0.85} frames={90} fps={fps} />
      <Sfx sound={pick('sparkle')} ms={key_.senpai} volume={0.55} frames={90} fps={fps} />
      <Sfx sound={pick('cheer')} ms={key_.senpai + 80} volume={0.5} frames={120} fps={fps} />

      {/* Scene 3: whip whoosh + shutter on cuts, page flips, ping on the fun fact */}
      {cover.cuts.slice(1).map((c, i) => (
        <React.Fragment key={`c${i}`}>
          <Sfx sound={pick('whoosh')} ms={c.start_ms - whipMs} volume={0.35} frames={14} fps={fps} />
          {c.type === 'image' && !c.old && i % 2 === 0 && <Sfx sound={pick('shutter')} ms={c.start_ms} volume={0.3} frames={10} fps={fps} />}
          {c.old && <Sfx sound={pick('pageflip')} ms={c.start_ms} volume={0.5} frames={24} fps={fps} />}
        </React.Fragment>
      ))}
      <Sfx sound={pick('pageflip')} ms={key_.real} volume={0.5} frames={24} fps={fps} />
      <Sfx sound={pick('ping')} ms={key_.facts} volume={0.55} frames={45} fps={fps} />

      {/* Scene 4: one soft note, then the quiet beat */}
      <Sfx sound={pick('mystery')} ms={host.start_ms + 120} volume={0.5} frames={100} fps={fps} />

      {/* Scene 5: subscribe bell, bass drop on TRUST ME, celebration on the logo */}
      <Sfx sound={pick('bell')} ms={key_.subscribe + 450} volume={0.65} frames={60} fps={fps} />
      <Sfx sound={pick('drop')} ms={key_.trust - 40} volume={0.7} frames={120} fps={fps} />
      <Sfx sound={pick('celebrate')} ms={key_.voice_end} volume={0.55} frames={120} fps={fps} />
      <Sfx sound={pick('cheer')} ms={key_.voice_end + 60} volume={0.5} frames={120} fps={fps} />
      <Sfx sound={pick('bass')} ms={key_.voice_end - 30} volume={0.8} frames={90} fps={fps} />
    </>
  );
};

export const SenpaiIntro = ({ scenes = [], moments: keyMoments, sfx, voiceover, music }) => {
  const { fps, durationInFrames } = useVideoConfig();
  if (!scenes.length || !keyMoments) return <AbsoluteFill style={{ backgroundColor: '#12000f' }} />;
  const timed = scenes.map((s) => ({ ...s, from: toFrame(s.start_ms, fps), to: toFrame(s.end_ms, fps) }));
  const [s1, s2, s3, s4, s5] = timed;
  const seq = (s, extra = 0) => ({ from: s.from, durationInFrames: s.to - s.from + extra });

  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <Sequence {...seq(s1)} name="1 Hook"><Hook scene={s1} /></Sequence>
      <Sequence {...seq(s2)} name="2 Channel reveal"><Reveal scene={s2} keyMoments={keyMoments} clip={s2.clip_files?.[0]} /></Sequence>
      <Sequence {...seq(s3, CROSSFADE)} name="3 What we cover"><Cover scene={s3} keyMoments={keyMoments} /></Sequence>
      <Sequence {...seq(s4)} name="4 Anonymous host"><Host scene={s4} keyMoments={keyMoments} /></Sequence>
      <Sequence {...seq(s5)} name="5 CTA"><Cta scene={s5} keyMoments={keyMoments} clips={s5.clip_files} /></Sequence>

      {/* grain and vignette are always on */}
      <FilmLook vignette={0.6} grain={0.1} />

      <SoundDesign scenes={timed} key_={keyMoments} sfx={sfx} voiceover={voiceover} music={music} fps={fps} total={durationInFrames} />
    </AbsoluteFill>
  );
};
