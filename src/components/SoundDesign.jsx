import React, { useMemo } from 'react';
import { Audio, Sequence, staticFile } from 'remotion';
import { msToFrames, spokenAt } from '../lib/timing.js';

// Music levels: with no voice / under the voice, before and at full swell
const MUSIC = { open: 0.28, under: 0.08, swellOpen: 0.45, swellUnder: 0.15 };
const SWELL = { dramatic: 1, mystery: 0.4, tense: 0.25, calm: 0 };
const STING_VOLUME = 0.5;
const ALERT_VOLUME = 0.35;
// Ambience loops under the scene; anything else is a one-shot effect
const LOOPING = /ambien|rain|wind|static|engine|forest|river|cockpit|cabin|heartbeat|storm|terminal|ocean|waves|projector|teletype/;

const movingAverage = (values, radius) => {
  const n = values.length;
  const prefix = new Float64Array(n + 1);
  for (let i = 0; i < n; i++) prefix[i + 1] = prefix[i] + values[i];
  const out = new Float32Array(n);
  for (let i = 0; i < n; i++) {
    const a = Math.max(0, i - radius);
    const b = Math.min(n, i + radius + 1);
    out[i] = (prefix[b] - prefix[a]) / (b - a);
  }
  return out;
};

// Per-frame music volume: ducks under speech, swells in dramatic scenes,
// fades in at the start and out at the end
const musicCurve = (scenes, speech, total, fps) => {
  const gate = new Float32Array(total);
  for (const [s, e] of speech || []) {
    const a = Math.max(0, msToFrames(s - 150, fps));
    const b = Math.min(total, msToFrames(e + 250, fps));
    for (let f = a; f < b; f++) gate[f] = 1;
  }
  const mood = new Float32Array(total);
  for (const s of scenes) {
    for (let f = s.from; f < Math.min(total, s.from + s.frames); f++) mood[f] = SWELL[s.mood] ?? 0;
  }
  const g = movingAverage(gate, Math.round(0.2 * fps));
  const m = movingAverage(mood, Math.round(0.8 * fps));

  const vol = new Float32Array(total);
  for (let f = 0; f < total; f++) {
    const open = MUSIC.open + (MUSIC.swellOpen - MUSIC.open) * m[f];
    const under = MUSIC.under + (MUSIC.swellUnder - MUSIC.under) * m[f];
    const fade = Math.min(1, f / fps, (total - f) / (3 * fps));
    vol[f] = (open + (under - open) * g[f]) * Math.max(0, fade);
  }
  return vol;
};

// Music repeats with a crossfade (not a hard loop) if shorter than the video
const MUSIC_XFADE_S = 3;
const Music = ({ music, volumes, total, fps }) => {
  const length = Math.floor((music.duration_ms / 1000) * fps);
  const xfade = Math.round(MUSIC_XFADE_S * fps);
  const step = Math.max(length - xfade, 1);
  const copies = Math.ceil(total / step);
  return Array.from({ length: copies }, (_, k) => {
    const from = k * step;
    return (
      <Sequence key={`music-${k}`} from={from} durationInFrames={Math.min(length, total - from)} name={`Music ${k + 1}`}>
        <Audio
          src={staticFile(music.file)}
          volume={(f) => {
            const fadeIn = k === 0 ? 1 : Math.min(1, f / xfade);
            const fadeOut = k === copies - 1 ? 1 : Math.min(1, Math.max(0, (length - f) / xfade));
            return volumes[Math.min(from + f, total - 1)] * fadeIn * fadeOut;
          }}
        />
      </Sequence>
    );
  });
};

const SceneSound = ({ sound, frames, fps }) => {
  const loop = LOOPING.test(sound.query || '');
  const level = /heartbeat/.test(sound.query || '') ? 0.35 : loop ? 0.22 : 0.45;
  const fadeIn = Math.round(0.4 * fps);
  const fadeOut = Math.round(0.6 * fps);
  return (
    <Audio
      src={staticFile(sound.file)}
      loop={loop && sound.duration_ms < (frames / fps) * 1000}
      volume={(f) => level * Math.min(1, f / fadeIn, Math.max(0, (frames - f) / fadeOut))}
    />
  );
};

export const SoundDesign = ({ scenes, voiceover, music, sfx, total, fps }) => {
  const volumes = useMemo(
    () => musicCurve(scenes, voiceover?.speech_ms, total, fps),
    [scenes, voiceover, total, fps],
  );
  const stings = sfx?.sting || [];
  const alert = sfx?.alert?.[0];
  const tail = Math.round(0.5 * fps);

  return (
    <>
      {voiceover?.file && <Audio src={staticFile(voiceover.file)} />}
      {music?.file && <Music music={music} volumes={volumes} total={total} fps={fps} />}

      {scenes.map((s) =>
        (s.sfx_files || []).map((sound, k) => (
          <Sequence key={`sfx-${s.index}-${k}`} from={s.from} durationInFrames={s.frames + tail} name={`SFX: ${sound.query}`}>
            <SceneSound sound={sound} frames={s.frames + tail} fps={fps} />
          </Sequence>
        )),
      )}

      {stings.length > 0 &&
        scenes.map((s, i) =>
          i > 0 && (s.transition === 'zoom' || s.transition === 'glitch') ? (
            <Sequence key={`sting-${s.index}`} from={Math.max(0, s.from - 2)} durationInFrames={Math.round(4 * fps)} name="Sting">
              <Audio src={staticFile(stings[i % stings.length].file)} volume={STING_VOLUME} />
            </Sequence>
          ) : null,
        )}

      {alert &&
        scenes
          .filter((s) => (s.fx || []).includes('alert'))
          .map((s) => {
            const at = s.fx_at?.alert ? spokenAt(s, s.fx_at.alert) : null;
            return (
              <Sequence key={`alert-${s.index}`} from={s.from + (at === null ? 0 : msToFrames(at, fps))} durationInFrames={Math.round(2.5 * fps)} name="Alert">
                <Audio src={staticFile(alert.file)} volume={ALERT_VOLUME} />
              </Sequence>
            );
          })}
    </>
  );
};
