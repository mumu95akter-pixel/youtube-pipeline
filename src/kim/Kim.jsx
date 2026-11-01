import React from 'react';
import {
  AbsoluteFill, Audio, Easing, Freeze, Img, OffthreadVideo, Sequence,
  interpolate, staticFile, useCurrentFrame, useVideoConfig,
} from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/PlayfairDisplay';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { FONTS } from '../theme.js';
import { FilmLook } from '../components/Chrome.jsx';
import { KimOverlay } from './overlays.jsx';

const { fontFamily: serif } = loadSerif('normal', { weights: ['400', '600', '700'], subsets: ['latin'] });
const { fontFamily: serifItalic } = loadSerif('italic', { weights: ['400', '600'], subsets: ['latin'] });
const { fontFamily: sans } = loadSans('normal', { weights: ['400', '500', '600', '700'], subsets: ['latin'] });

export const FONTS_K = { serif, serifItalic, sans, display: FONTS.display, body: sans };

const ms = (v, fps) => Math.round((v / 1000) * fps);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };

// Color grades for the Kim video
const GRADE = {
  warm: {
    filter: 'contrast(1.04) saturate(1.02) sepia(0.07) brightness(1.01)',
    layers: [{ background: 'linear-gradient(180deg, #ffbe82 0%, #c98a52 100%)', mixBlendMode: 'soft-light', opacity: 0.16 }],
  },
  cool: {
    // scene_03: slightly cooler, -10% saturation
    filter: 'contrast(1.06) saturate(0.88) brightness(0.97) hue-rotate(-4deg)',
    layers: [{ background: 'linear-gradient(180deg, #7ea8c4 0%, #3a5f7a 100%)', mixBlendMode: 'soft-light', opacity: 0.14 }],
  },
  bright: {
    // scene_06: Bright & Energetic push, Ferrari red pops
    filter: 'contrast(1.05) saturate(1.18) brightness(1.03)',
    layers: [
      { background: 'linear-gradient(180deg, #ffc060 0%, #e05020 100%)', mixBlendMode: 'soft-light', opacity: 0.12 },
      { background: 'radial-gradient(ellipse at 80% 20%, rgba(220,50,30,0.18) 0%, rgba(220,50,30,0) 55%)', mixBlendMode: 'screen', opacity: 0.7 },
    ],
  },
  archive: {
    filter: 'contrast(1.02) saturate(0.96) sepia(0.04)',
    layers: [{ background: '#ffb878', mixBlendMode: 'soft-light', opacity: 0.08 }],
  },
};

const MOVES = {
  in:   (p) => ({ s: 1.04 + 0.10 * p, x: 0,        y: 0 }),
  out:  (p) => ({ s: 1.14 - 0.10 * p, x: 0,        y: 0 }),
  panL: (p) => ({ s: 1.10,            x: 1.8 - 3.6 * p, y: 0 }),
  panR: (p) => ({ s: 1.10,            x: -1.8 + 3.6 * p, y: 0 }),
  rise: (p) => ({ s: 1.09,            x: 0,        y: 1.6 - 3.2 * p }),
};

const KenBurns = ({ m, frames }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, Math.max(frames, 1)], [0, 1],
    { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) });
  const { s, x, y } = (MOVES[m.move] || MOVES.in)(p);
  const portrait = m.w / m.h < 1.45;
  return (
    <AbsoluteFill>
      {portrait && (
        <Img src={staticFile(m.file)} style={{ ...fill, filter: 'blur(36px) brightness(0.5)', transform: 'scale(1.25)' }} />
      )}
      <AbsoluteFill style={{ transform: `scale(${s}) translate(${x}%, ${y}%)` }}>
        <Img src={staticFile(m.file)} style={{ ...fill, objectFit: portrait ? 'contain' : 'cover' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const ClipSlot = ({ m, frames, fps }) => {
  const frame = useCurrentFrame();
  const startFrom = ms(m.in_ms || 0, fps);
  const play = Math.max(1, Math.min(ms(m.play_ms, fps), frames));
  const push = m.push ? 1.0 + 0.045 * interpolate(frame, [0, Math.max(frames, 1)], [0, 1], { extrapolateRight: 'clamp' }) : 1;
  return (
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <Sequence durationInFrames={play} layout="none">
        <OffthreadVideo
          src={staticFile(m.file)}
          startFrom={startFrom}
          style={fill}
          muted={!m.audio}
          volume={m.audio ? (m.vol ?? 1) : 0}
        />
      </Sequence>
      {frames > play && (
        <Sequence from={play} layout="none">
          <Freeze frame={play - 1}>
            <OffthreadVideo src={staticFile(m.file)} startFrom={startFrom} style={fill} muted />
          </Freeze>
        </Sequence>
      )}
    </AbsoluteFill>
  );
};

const Slot = ({ slot, frames, fade, fps }) => {
  const frame = useCurrentFrame();
  const opacity = fade ? interpolate(frame, [0, fade], [0, 1], { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) }) : 1;
  const look = GRADE[slot.grade] || GRADE.warm;
  const isScan = slot.scan;
  return (
    <AbsoluteFill style={{ opacity, isolation: 'isolate', filter: slot.type === 'black' ? undefined : look.filter, backgroundColor: '#0b0a09' }}>
      {slot.type === 'image' && <KenBurns m={slot} frames={frames} />}
      {slot.type === 'video' && <ClipSlot m={slot} frames={frames} fps={fps} />}
      {slot.type !== 'black' && look.layers.map((l, i) => <AbsoluteFill key={i} style={l} />)}
      {isScan && (
        <AbsoluteFill style={{
          backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,1) 0px, rgba(0,0,0,1) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)',
          opacity: 0.06,
        }} />
      )}
    </AbsoluteFill>
  );
};

// Piecewise linear music volume (same pattern as Stewart to avoid ffmpeg expression overflow)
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

const MusicSeg = ({ seg, fps }) => {
  const from = ms(seg.start, fps);
  const len = Math.max(1, ms(seg.end, fps) - from);
  const fin = Math.max(1, ms(seg.fade_in, fps));
  const fout = Math.max(1, ms(seg.fade_out, fps));
  const CH = 30;
  const off = ms(seg.src_off || 0, fps);
  const pieces = [];
  for (let c = 0; c < len; c += CH) pieces.push(c);
  return (
    <>
      {pieces.map((c) => (
        <Sequence key={c} from={from + c} durationInFrames={Math.min(CH, len - c)} name={`Music ${seg.file}`}>
          <Audio
            src={staticFile(seg.file)}
            trimBefore={off + c}
            volume={(f) => {
              const g = c + f;
              const t = ((from + g) / fps) * 1000;
              return Math.max(0, interp(seg.keys, t) * Math.min(1, g / fin, (len - g) / fout));
            }}
          />
        </Sequence>
      ))}
    </>
  );
};

const Sfx = ({ s, fps }) => {
  const frames = ms(s.dur, fps);
  const fade = Math.max(1, ms(s.fade || 80, fps));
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

export const KimVideo = ({ chapters = [], slots = [], overlays = [], voice = [], music = [], sfx = [] }) => {
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: '#0b0a09' }}>
      {slots.map((s, i) => {
        const from = ms(s.start, fps);
        const fade = s.fade ?? 14;
        const frames = ms(s.end, fps) - from + (i === slots.length - 1 ? 0 : fade);
        return (
          <Sequence key={`slot-${i}`} from={from} durationInFrames={Math.max(1, frames)} name={`${s.type} ${s.file || ''}`.slice(0, 60)}>
            <Slot slot={s} frames={frames} fade={i === 0 ? 0 : fade} fps={fps} />
          </Sequence>
        );
      })}

      {chapters.map((c, i) => (
        <Sequence key={`look-${i}`} from={ms(c.start, fps)} durationInFrames={Math.max(1, ms(c.end, fps) - ms(c.start, fps))} name={`Film look ${i}`}>
          <FilmLook vignette={c.vignette} grain={c.grain} scanlines={c.scanlines || 0} />
        </Sequence>
      ))}

      {overlays.map((o, i) => (
        <Sequence key={`ov-${i}`} from={ms(o.start, fps)} durationInFrames={Math.max(1, ms(o.dur, fps))} name={`${o.kind}: ${o.text || o.name || ''}`.slice(0, 60)}>
          <KimOverlay o={o} fonts={FONTS_K} />
        </Sequence>
      ))}

      {voice.map((s, i) => {
        const len = ms(s.src_end, fps) - ms(s.src_start, fps);
        return (
          <Sequence key={`voice-${i}`} from={ms(s.out_start, fps)} durationInFrames={len} name={`Voice ${s.file}`}>
            <Audio
              src={staticFile(s.file)}
              trimBefore={ms(s.src_start, fps)}
              trimAfter={ms(s.src_end, fps)}
              volume={(f) => s.gain * Math.min(1, f / 2, Math.max(0, (len - f) / 2))}
            />
          </Sequence>
        );
      })}

      {music.map((seg, i) => <MusicSeg key={i} seg={seg} fps={fps} />)}
      {sfx.map((s, i) => <Sfx key={i} s={s} fps={fps} />)}
    </AbsoluteFill>
  );
};
