import React, { useMemo } from 'react';
import {
  AbsoluteFill, Audio, Freeze, Img, OffthreadVideo, Sequence,
  staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import { gsap } from 'gsap';
import { FONTS } from '../theme.js';
import { FilmLook } from '../components/Chrome.jsx';
import { Overlay } from './overlays.jsx';

const ms = (v, fps) => Math.round((v / 1000) * fps);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };
export const ROUNDUP_FONTS = { display: FONTS.display, body: FONTS.body };

// ---- colour grades (switch on the first word of a new section) ----
const GRADES = {
  // default: bright & energetic
  bright: {
    filter: 'contrast(1.07) saturate(1.22) brightness(1.05)',
    layers: [{ background: 'linear-gradient(180deg, #fff4e0 0%, #ffd9a0 100%)', mixBlendMode: 'soft-light', opacity: 0.16 }],
  },
  // slightly warmer: Wahlberg, Kim
  brightwarm: {
    filter: 'contrast(1.06) saturate(1.2) sepia(0.07) brightness(1.05)',
    layers: [{ background: 'linear-gradient(180deg, #ffd29a 0%, #ff9f5a 100%)', mixBlendMode: 'soft-light', opacity: 0.22 }],
  },
  // Epstein chapter: a touch cooler
  cooler: {
    filter: 'contrast(1.06) saturate(0.92) brightness(1.0)',
    layers: [{ background: 'linear-gradient(180deg, #7fa6d6 0%, #2a4a78 100%)', mixBlendMode: 'soft-light', opacity: 0.26 }],
  },
  // Dolly: warm documentary
  warmdoc: {
    filter: 'contrast(1.03) saturate(0.98) sepia(0.12) brightness(1.0)',
    layers: [
      { background: 'linear-gradient(180deg, #ffc27a 0%, #c98a3e 100%)', mixBlendMode: 'soft-light', opacity: 0.26 },
      { backgroundColor: '#24180a', mixBlendMode: 'lighten', opacity: 0.2 },
    ],
  },
  // RJ Mitte + Diddy: cold blue
  cold: {
    filter: 'contrast(1.06) saturate(0.58) brightness(0.9)',
    layers: [
      { background: 'linear-gradient(180deg, #3b6aa0 0%, #14263b 100%)', mixBlendMode: 'soft-light', opacity: 0.5 },
      { backgroundColor: '#8aa0bd', mixBlendMode: 'color', opacity: 0.12 },
    ],
  },
  // "what I'm not covering": cooler, more serious, slightly desaturated
  serious: {
    filter: 'contrast(1.06) saturate(0.74) brightness(0.96)',
    layers: [{ background: 'linear-gradient(180deg, #6f8fb8 0%, #243a58 100%)', mixBlendMode: 'soft-light', opacity: 0.24 }],
  },
};

const gs = (name, p) => gsap.parseEase(name)(p);

// ---- media ----
const KenBurns = ({ m, frames, idx, gentle }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const dur = Math.max(frames, 1) / fps;
  const k = useMemo(() => {
    const dir = idx % 2 === 0 ? 1 : -1;
    const s = { sc: gentle ? 1.04 : 1.05, x: gentle ? -0.6 * dir : -1.2 * dir };
    const tl = gsap.timeline({ paused: true });
    tl.to(s, { sc: gentle ? 1.1 : 1.14, x: (gentle ? 0.6 : 1.2) * dir, duration: dur, ease: 'sine.inOut' }, 0);
    if (typeof window !== 'undefined') {
      window.__timelines = window.__timelines || {};
      window.__timelines[`kb-${m.file}-${idx}-${frames}`] = tl;
    }
    return { s, tl };
  }, [m.file, idx, frames, gentle, dur]);
  k.tl.seek(frame / fps, true);
  const portrait = m.w / m.h < 1.45;
  return (
    <AbsoluteFill>
      {portrait && <Img src={staticFile(m.file)} style={{ ...fill, filter: 'blur(36px) brightness(0.55)', transform: 'scale(1.25)' }} />}
      <AbsoluteFill style={{ transform: `scale(${k.s.sc}) translateX(${k.s.x}%)` }}>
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

// transition styles: p is the GSAP-eased progress (power3.out) of the entrance
const enter = (trans, p) => {
  switch (trans) {
    case 'slide': return { transform: `translateX(${(1 - p) * 100}%)` };
    case 'push': return { transform: `translateY(${(1 - p) * 100}%)` };
    case 'zoom': return { opacity: Math.min(1, p * 2), transform: `scale(${1.3 - 0.3 * p})` };
    case 'wipe': return { clipPath: `inset(0 ${(1 - p) * 100}% 0 0)` };
    case 'blur': return { opacity: Math.min(1, p * 1.6), filter: `blur(${(1 - p) * 22}px)` };
    case 'iris': return { clipPath: `circle(${p * 78}% at 50% 50%)` };
    case 'drop': return { transform: `translateY(${-(1 - p) * 100}%)` };
    case 'flash': return { opacity: Math.min(1, p * 3) };
    case 'cut': return {};
    default: return { opacity: p };
  }
};

const Slot = ({ slot, idx, frames, fade, trans, grade, punch, gentle, fps }) => {
  const frame = useCurrentFrame();
  const tl = useMemo(() => {
    const s = { p: fade ? 0 : 1, pun: punch ? 1.035 : 1 };
    const t = gsap.timeline({ paused: true });
    if (fade) t.to(s, { p: 1, duration: fade / fps, ease: 'power3.out' }, 0);
    if (punch) t.to(s, { pun: 1, duration: 0.24, ease: 'power3.out' }, 0);
    if (typeof window !== 'undefined') {
      window.__timelines = window.__timelines || {};
      window.__timelines[`cut-${slot.start}`] = t;
    }
    return { s, t };
  }, [fade, punch, fps, slot.start]);
  tl.t.seek(frame / fps, true);
  const g = GRADES[grade] || GRADES.bright;
  const flash = trans === 'flash' && fade ? Math.max(0, 0.45 * (1 - tl.s.p)) : 0;
  return (
    <AbsoluteFill style={{ ...enter(trans, tl.s.p), backgroundColor: '#0b0d12' }}>
      <AbsoluteFill style={{ isolation: 'isolate', transform: `scale(${tl.s.pun})`, filter: g.filter }}>
        {slot.type === 'image' && <KenBurns m={slot} frames={frames} idx={idx} gentle={gentle} />}
        {slot.type === 'video' && <Clip m={slot} frames={frames} fps={fps} />}
        {g.layers.map((l, i) => <AbsoluteFill key={i} style={l} />)}
      </AbsoluteFill>
      {flash > 0 && <AbsoluteFill style={{ background: '#fff', opacity: flash, mixBlendMode: 'screen' }} />}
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
        volume={(f) => Math.min(1, s.volume * Math.min(1, f / fade, Math.max(0, (frames - f) / fade)))}
      />
    </Sequence>
  );
};

export const RoundupVideo = ({ chapters = [], blocks = [], overlays = [], voice, music = [], sfx = [] }) => {
  const { fps } = useVideoConfig();

  return (
    <AbsoluteFill style={{ backgroundColor: '#0b0d12' }}>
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
            <Sequence key={`${bi}-${i}`} from={from} durationInFrames={Math.max(1, frames)} name={`ch${b.ch} cut ${s.trans}`}>
              <Slot slot={s} idx={bi + i} frames={frames} fade={fade} trans={s.trans} grade={cfg.grade} punch={!!cfg.punch} gentle={!!cfg.gentle} fps={fps} />
            </Sequence>
          );
        });
      })}

      {chapters.map((c) => (
        <Sequence key={`look-${c.ch}`} from={ms(c.start, fps)} durationInFrames={Math.max(1, ms(c.end, fps) - ms(c.start, fps))} name={`Film look ch${c.ch}`}>
          <FilmLook vignette={c.vignette} grain={c.grain} scanlines={0} />
        </Sequence>
      ))}

      {overlays.map((o, i) => (
        <Sequence key={`ov-${i}`} from={ms(o.start, fps)} durationInFrames={Math.max(1, ms(o.dur, fps))} name={`${o.kind}: ${o.text || o.name || ''}`.slice(0, 60)}>
          <Overlay o={{ ...o, id: i }} fonts={ROUNDUP_FONTS} />
        </Sequence>
      ))}

      <Audio src={staticFile(voice.file)} volume={1} />
      {music.map((t) => <MusicTrack key={t.file} track={t} fps={fps} />)}
      {sfx.map((s, i) => <Sfx key={i} s={s} fps={fps} />)}
    </AbsoluteFill>
  );
};
