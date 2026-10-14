import React from 'react';
import {
  AbsoluteFill, Audio, Easing, Freeze, Img, OffthreadVideo, Sequence,
  interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import { FONTS } from '../theme.js';
import { FilmLook } from '../components/Chrome.jsx';
import { Overlay } from './overlays.jsx';

const ms = (v, fps) => Math.round((v / 1000) * fps);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };
export const LANGLEY_FONTS = { display: FONTS.display, body: FONTS.body };

// Warm Documentary: golden warm tones, natural colour, soft contrast
const GRADE = {
  filter: 'contrast(1.03) saturate(0.98) sepia(0.12) brightness(1.0)',
  layers: [
    { background: 'linear-gradient(180deg, #ffc27a 0%, #c98a3e 100%)', mixBlendMode: 'soft-light', opacity: 0.26 },
    { backgroundColor: '#24180a', mixBlendMode: 'lighten', opacity: 0.22 },
  ],
};

const KenBurns = ({ m, frames, idx }) => {
  const frame = useCurrentFrame();
  const p = Math.min(frame / Math.max(frames, 1), 1);
  const dir = idx % 2 === 0 ? 1 : -1;
  const scale = interpolate(p, [0, 1], [1.05, 1.14]);
  const x = interpolate(p, [0, 1], [-1.2 * dir, 1.2 * dir]);
  const portrait = m.w / m.h < 1.45;
  return (
    <AbsoluteFill>
      {portrait && <Img src={staticFile(m.file)} style={{ ...fill, filter: 'blur(36px) brightness(0.55)', transform: 'scale(1.25)' }} />}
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

// A different transition per chapter (never the same style two chapters in a row)
const enter = (trans, p) => {
  const e = Easing.out(Easing.cubic)(p);
  switch (trans) {
    case 'slide': return { transform: `translateX(${(1 - e) * 100}%)` };
    case 'push': return { transform: `translateY(${(1 - e) * 100}%)` };
    case 'zoom': return { opacity: Math.min(1, p * 2), transform: `scale(${1.28 - 0.28 * e})` };
    case 'wipe': return { clipPath: `inset(0 ${(1 - e) * 100}% 0 0)` };
    case 'blur': return { opacity: Math.min(1, p * 1.6), filter: `blur(${(1 - e) * 22}px)` };
    case 'iris': return { clipPath: `circle(${e * 78}% at 50% 50%)` };
    case 'flash': return { opacity: Math.min(1, p * 3) };
    case 'cut': return {};
    default: return { opacity: p };
  }
};

const Slot = ({ slot, idx, frames, fade, trans, punch, fps }) => {
  const frame = useCurrentFrame();
  const p = fade ? Math.min(1, frame / fade) : 1;
  const pun = punch ? interpolate(frame, [0, 7], [1.035, 1], { extrapolateRight: 'clamp', easing: Easing.out(Easing.quad) }) : 1;
  const flash = trans === 'flash' && fade ? interpolate(frame, [0, 2, fade], [0.55, 0.35, 0], { extrapolateRight: 'clamp' }) : 0;
  return (
    <AbsoluteFill style={{ ...enter(trans, p), backgroundColor: '#0b0a09' }}>
      <AbsoluteFill style={{ isolation: 'isolate', transform: `scale(${pun})`, filter: GRADE.filter }}>
        {slot.type === 'image' && <KenBurns m={slot} frames={frames} idx={idx} />}
        {slot.type === 'video' && <Clip m={slot} frames={frames} fps={fps} />}
        {GRADE.layers.map((l, i) => <AbsoluteFill key={i} style={l} />)}
      </AbsoluteFill>
      {flash > 0 && <AbsoluteFill style={{ background: '#ffe2a8', opacity: flash, mixBlendMode: 'screen' }} />}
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
      return v0 + (v1 - v0) * u * u * (3 - 2 * u);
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
      <Sequence key={k} from={from + start} durationInFrames={Math.max(1, Math.min(length, total - start))} name={`Music ${track.file} ${k + 1}`}>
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
  const frames = Math.max(1, ms(s.dur, fps));
  const fade = Math.max(1, ms(s.fade, fps));
  return (
    <Sequence from={ms(s.start, fps)} durationInFrames={frames} name={`SFX ${s.file.split('/').pop()}`}>
      <Audio
        src={staticFile(s.file)}
        loop={s.loop}
        volume={(f) => s.volume * Math.min(1, f / fade, Math.max(0, (frames - f) / fade))}
      />
    </Sequence>
  );
};

export const LangleyVideo = ({ chapters = [], blocks = [], overlays = [], voice, music = [], sfx = [] }) => {
  const { fps } = useVideoConfig();
  const timelines = overlays.filter((o) => o.kind === 'timeline');

  return (
    <AbsoluteFill style={{ backgroundColor: '#0b0a09' }}>
      {blocks.map((b, bi) => {
        const cfg = chapters[b.ch];
        return b.slots.map((s, i) => {
          const from = ms(s.start, fps);
          const end = ms(s.end, fps);
          const isLast = bi === blocks.length - 1 && i === b.slots.length - 1;
          const hard = s.hard || (bi === 0 && i === 0);
          const fade = hard ? 0 : cfg.fade;
          const frames = end - from + (isLast ? 0 : cfg.fade);
          return (
            <Sequence key={`${bi}-${i}`} from={from} durationInFrames={Math.max(1, frames)} name={`ch${b.ch} cut`}>
              <Slot slot={s} idx={bi + i} frames={frames} fade={fade} trans={cfg.trans} punch={b.ch === 0 || b.ch === 6} fps={fps} />
            </Sequence>
          );
        });
      })}

      {chapters.map((c) => (
        <Sequence key={`look-${c.ch}`} from={ms(c.start, fps)} durationInFrames={Math.max(1, ms(c.end, fps) - ms(c.start, fps))} name={`Film look ch${c.ch}`}>
          <FilmLook vignette={c.vignette} grain={c.grain} scanlines={0} />
        </Sequence>
      ))}

      {overlays.map((o, i) => {
        const lift = timelines.some((t) => o !== t && o.kind === 'name' && o.start >= t.start && o.start < t.start + t.dur) ? 0 : 0;
        return (
          <Sequence key={`ov-${i}`} from={ms(o.start, fps)} durationInFrames={Math.max(1, ms(o.dur, fps))} name={`${o.kind}: ${o.text || o.name || o.title || ''}`.slice(0, 60)}>
            <Overlay o={o} lift={lift} fonts={LANGLEY_FONTS} />
          </Sequence>
        );
      })}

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
