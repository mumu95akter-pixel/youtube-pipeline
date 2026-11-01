import React from 'react';
import {
  AbsoluteFill, Audio, Easing, Freeze, Img, OffthreadVideo, Sequence,
  interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/CormorantGaramond';
import { FONTS } from '../theme.js';
import { FilmLook } from '../components/Chrome.jsx';
import { Overlay } from './overlays.jsx';

const { fontFamily: serif } = loadSerif('normal', { weights: ['400', '500', '600'], subsets: ['latin'] });
const { fontFamily: serifItalic } = loadSerif('italic', { weights: ['400', '500'], subsets: ['latin'] });
export const TRIBUTE_FONTS = { serif, serifItalic, display: FONTS.display, body: FONTS.body };

const ms = (v, fps) => Math.round((v / 1000) * fps);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };

// ---- colour grades: warm documentary vs the cooler, flatter hook / announcement look ----
const GRADE = {
  warm: {
    filter: 'contrast(1.04) saturate(0.93) sepia(0.10) brightness(0.99)',
    layers: [
      { background: 'linear-gradient(180deg, #ffbe82 0%, #c98a52 100%)', mixBlendMode: 'soft-light', opacity: 0.20 },
      { backgroundColor: '#1d1409', mixBlendMode: 'lighten', opacity: 0.30 },
    ],
  },
  cool: {
    filter: 'contrast(1.05) saturate(0.60) brightness(0.92)',
    layers: [
      { background: 'linear-gradient(180deg, #3b5a7c 0%, #1b2a3c 100%)', mixBlendMode: 'soft-light', opacity: 0.45 },
      { backgroundColor: '#8c9bb0', mixBlendMode: 'color', opacity: 0.10 },
    ],
  },
};

// ---- media ----
const KenBurns = ({ m, frames, idx }) => {
  const frame = useCurrentFrame();
  const p = Math.min(frame / Math.max(frames, 1), 1);
  const dir = idx % 2 === 0 ? 1 : -1;
  const scale = interpolate(p, [0, 1], [1.05, 1.13]);
  const x = interpolate(p, [0, 1], [-1.2 * dir, 1.2 * dir]);
  const aspect = m.w / m.h;
  const portrait = aspect < 1.45;
  return (
    <AbsoluteFill>
      {portrait && (
        <Img src={staticFile(m.file)} style={{ ...fill, filter: 'blur(36px) brightness(0.55)', transform: 'scale(1.25)' }} />
      )}
      <AbsoluteFill style={{ transform: `scale(${scale}) translateX(${x}%)` }}>
        <Img src={staticFile(m.file)} style={{ ...fill, objectFit: portrait ? 'contain' : 'cover' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Clip = ({ m, frames, fps }) => {
  const clipFrames = Math.max(ms(m.clipMs, fps), 1);
  const play = Math.min(clipFrames, frames);
  return (
    <>
      <Sequence durationInFrames={play} layout="none">
        <OffthreadVideo src={staticFile(m.file)} style={fill} muted />
      </Sequence>
      {frames > play && (
        <Sequence from={play} layout="none">
          <Freeze frame={play - 1}>
            <OffthreadVideo src={staticFile(m.file)} style={fill} muted />
          </Freeze>
        </Sequence>
      )}
    </>
  );
};

const Slot = ({ slot, idx, frames, fade, cut, grade, fps }) => {
  const frame = useCurrentFrame();
  const opacity = fade ? interpolate(frame, [0, fade], [0, 1], { extrapolateRight: 'clamp' }) : 1;
  // hook cuts get a small punch-in so the quick edits feel deliberate rather than jittery
  const punch = cut ? interpolate(frame, [0, 7], [1.035, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) }) : 1;
  const look = GRADE[grade];
  return (
    <AbsoluteFill style={{ opacity, isolation: 'isolate', transform: `scale(${punch})`, filter: look.filter, backgroundColor: '#0b0a09' }}>
      {slot.type === 'image' && <KenBurns m={slot} frames={frames} idx={idx} />}
      {slot.type === 'video' && <Clip m={slot} frames={frames} fps={fps} />}
      {look.layers.map((l, i) => <AbsoluteFill key={i} style={l} />)}
    </AbsoluteFill>
  );
};

// ---- audio ----
const interp = (keys, t) => {
  if (!keys.length) return 0;
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const [t0, v0] = keys[i - 1];
      const [t1, v1] = keys[i];
      const u = (t - t0) / Math.max(1, t1 - t0);
      return v0 + (v1 - v0) * u * u * (3 - 2 * u); // smoothstep between keyframes
    }
  }
  return keys[keys.length - 1][1];
};

const XFADE_S = 3;
const MusicTrack = ({ track, fps }) => {
  const from = ms(track.keys[0][0], fps);
  const to = ms(track.keys[track.keys.length - 1][0], fps);
  const total = to - from;
  const length = Math.floor((track.duration_ms / 1000) * fps);
  const xfade = XFADE_S * fps;
  const step = Math.max(length - xfade, 1);
  const copies = Math.max(1, Math.ceil(total / step));
  return Array.from({ length: copies }, (_, k) => {
    const start = k * step;
    return (
      <Sequence key={k} from={from + start} durationInFrames={Math.min(length, total - start)} name={`Music ${track.file} ${k + 1}`}>
        <Audio
          src={staticFile(track.file)}
          volume={(f) => {
            const fadeIn = k === 0 ? 1 : Math.min(1, f / xfade);
            const fadeOut = k === copies - 1 ? 1 : Math.min(1, Math.max(0, (length - f) / xfade));
            const tMs = ((from + start + f) / fps) * 1000;
            return Math.min(1, track.gain * interp(track.keys, tMs) * fadeIn * fadeOut);
          }}
        />
      </Sequence>
    );
  });
};

const Sfx = ({ s, fps }) => {
  const frames = ms(s.dur, fps);
  const fade = Math.max(1, ms(s.fade, fps));
  return (
    <Sequence from={ms(s.start, fps)} durationInFrames={frames} name={`SFX ${s.file}`}>
      <Audio
        src={staticFile(s.file)}
        loop={s.loop}
        volume={(f) => s.volume * Math.min(1, f / fade, Math.max(0, (frames - f) / fade))}
      />
    </Sequence>
  );
};

export const TributeVideo = ({ chapters = [], blocks = [], overlays = [], voice, music = [], sfx = [] }) => {
  const { fps } = useVideoConfig();
  const timelines = overlays.filter((o) => o.kind === 'timeline');

  return (
    <AbsoluteFill style={{ backgroundColor: '#0b0a09' }}>
      {/* footage: flat list of cuts; each cut fades in over the end of the previous one */}
      {blocks.map((b, bi) => {
        const cfg = chapters[b.ch];
        const fade = cfg.fade;
        return b.slots.map((s, i) => {
          const from = ms(s.start, fps);
          const end = ms(s.end, fps);
          const isLast = bi === blocks.length - 1 && i === b.slots.length - 1;
          const frames = end - from + (isLast ? 0 : fade);
          return (
            <Sequence key={`${bi}-${i}`} from={from} durationInFrames={Math.max(1, frames)} name={`ch${b.ch} cut`}>
              <Slot slot={s} idx={bi + i} frames={frames} fade={bi === 0 && i === 0 ? 0 : fade} cut={b.ch === 0} grade={b.grade} fps={fps} />
            </Sequence>
          );
        });
      })}

      {chapters.map((c) => (
        <Sequence key={`look-${c.ch}`} from={ms(c.start, fps)} durationInFrames={Math.max(1, ms(c.end, fps) - ms(c.start, fps))} name={`Film look ch${c.ch}`}>
          <FilmLook vignette={c.vignette} grain={c.grain} scanlines={c.scan} />
        </Sequence>
      ))}

      {overlays.map((o, i) => {
        const lift = timelines.some((t) => o !== t && o.start >= t.start && o.start < t.start + t.dur) ? 200 : 0;
        return (
          <Sequence key={`ov-${i}`} from={ms(o.start, fps)} durationInFrames={Math.max(1, ms(o.dur, fps))} name={`${o.kind}: ${o.text || o.name || ''}`.slice(0, 60)}>
            <Overlay o={o} lift={lift} fonts={TRIBUTE_FONTS} />
          </Sequence>
        );
      })}

      {/* voiceover: cut at the silences before each chapter so title cards get a natural pause */}
      {voice.segments.map((s, i) => {
        const len = ms(s.src_end, fps) - ms(s.src_start, fps);
        const last = i === voice.segments.length - 1;
        return (
          <Sequence key={`voice-${i}`} from={ms(s.out_start, fps)} durationInFrames={len} name={`Voice ${i + 1}`}>
            <Audio
              src={staticFile(voice.file)}
              trimBefore={ms(s.src_start, fps)}
              trimAfter={ms(s.src_end, fps)}
              volume={(f) => Math.min(1, f / 3, last ? 1 : Math.max(0, (len - f) / 3))}
            />
          </Sequence>
        );
      })}
      {music.map((t) => <MusicTrack key={t.file} track={t} fps={fps} />)}
      {sfx.map((s, i) => <Sfx key={i} s={s} fps={fps} />)}
    </AbsoluteFill>
  );
};
