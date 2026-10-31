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
export const FONTS_S = { serif, serifItalic, display: FONTS.display, body: FONTS.body };

const ms = (v, fps) => Math.round((v / 1000) * fps);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };

// ---- grades: Warm Documentary base, Golden Hour for 09 / 12, archive = light warm match only.
// Nothing here desaturates Patrick footage.
const GRADE = {
  warm: {
    filter: 'contrast(1.04) saturate(1.0) sepia(0.08) brightness(1.0)',
    layers: [{ background: 'linear-gradient(180deg, #ffbe82 0%, #c98a52 100%)', mixBlendMode: 'soft-light', opacity: 0.18 }],
  },
  golden: {
    filter: 'contrast(1.05) saturate(1.06) sepia(0.14) brightness(1.02)',
    layers: [
      { background: 'linear-gradient(180deg, #ffc27a 0%, #d98c3c 100%)', mixBlendMode: 'soft-light', opacity: 0.30 },
      { background: 'radial-gradient(ellipse at 70% 20%, rgba(255,196,120,0.30) 0%, rgba(255,196,120,0) 60%)', mixBlendMode: 'screen', opacity: 0.55 },
    ],
  },
  archive: {
    filter: 'contrast(1.02) saturate(1.0) sepia(0.05)',
    layers: [{ background: '#ffb878', mixBlendMode: 'soft-light', opacity: 0.10 }],
  },
};

// ---- media ----
const MOVES = {
  in: (p) => ({ s: 1.04 + 0.10 * p, x: 0, y: 0 }),
  out: (p) => ({ s: 1.14 - 0.10 * p, x: 0, y: 0 }),
  panL: (p) => ({ s: 1.10, x: 1.8 - 3.6 * p, y: 0 }),
  panR: (p) => ({ s: 1.10, x: -1.8 + 3.6 * p, y: 0 }),
  rise: (p) => ({ s: 1.09, x: 0, y: 1.6 - 3.2 * p }),
};

const KenBurns = ({ m, frames }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, Math.max(frames, 1)], [0, 1], { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) });
  const { s, x, y } = (MOVES[m.move] || MOVES.in)(p);
  const portrait = m.w / m.h < 1.45;
  if (m.paper) {
    // papercut layer: a sharp print lifted off a blurred, drifting copy of itself
    return (
      <AbsoluteFill>
        <Img src={staticFile(m.file)} style={{ ...fill, filter: 'blur(30px) brightness(0.5) sepia(0.2)', transform: `scale(${1.25 + 0.04 * p}) translateX(${x * -3}%)` }} />
        <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'center' }}>
          <div style={{
            width: '78%', height: '82%', transform: `scale(${s - 0.06}) translateX(${x * 1.4}%) rotate(${-0.6 + 1.2 * p}deg)`,
            boxShadow: '0 28px 70px rgba(0,0,0,0.65), 0 4px 14px rgba(0,0,0,0.5)', border: '14px solid #efe6d4', background: '#efe6d4',
          }}>
            <Img src={staticFile(m.file)} style={{ ...fill, objectFit: 'cover' }} />
          </div>
        </AbsoluteFill>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill>
      {portrait && <Img src={staticFile(m.file)} style={{ ...fill, filter: 'blur(36px) brightness(0.55)', transform: 'scale(1.25)' }} />}
      <AbsoluteFill style={{ transform: `scale(${s}) translate(${x}%, ${y}%)` }}>
        <Img src={staticFile(m.file)} style={{ ...fill, objectFit: portrait ? 'contain' : 'cover' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Clip = ({ m, frames, fps }) => {
  const frame = useCurrentFrame();
  const startFrom = ms(m.in_ms || 0, fps);
  const play = Math.max(1, Math.min(ms(m.play_ms, fps), frames));
  const p = interpolate(frame, [0, Math.max(frames, 1)], [0, 1], { extrapolateRight: 'clamp' });
  const push = m.push ? 1.0 + 0.045 * p : 1; // slow push-in on the cold open / close
  return (
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <Sequence durationInFrames={play} layout="none">
        <OffthreadVideo src={staticFile(m.file)} startFrom={startFrom} style={fill} muted={!m.audio} volume={m.audio ? (m.vol ?? 1) : 0} />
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
  return (
    <AbsoluteFill style={{ opacity, isolation: 'isolate', filter: slot.type === 'black' ? undefined : look.filter, backgroundColor: '#0b0a09' }}>
      {slot.type === 'image' && <KenBurns m={slot} frames={frames} />}
      {slot.type === 'video' && <Clip m={slot} frames={frames} fps={fps} />}
      {slot.type !== 'black' && look.layers.map((l, i) => <AbsoluteFill key={i} style={l} />)}
      {slot.scan && (
        <AbsoluteFill style={{
          backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,1) 0px, rgba(0,0,0,1) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)',
          opacity: 0.05,
        }} />
      )}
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

// one continuous piece of a music bed: volume is an absolute-time envelope, with its own fade edges
const MusicSeg = ({ seg, fps }) => {
  const from = ms(seg.start, fps);
  const len = Math.max(1, ms(seg.end, fps) - from);
  const fin = Math.max(1, ms(seg.fade_in, fps));
  const fout = Math.max(1, ms(seg.fade_out, fps));
  // Remotion turns a per-frame volume into one nested ffmpeg if() chain per <Audio>; a long ramp overflows
  // ffmpeg's expression parser, so the segment is cut into short frame-aligned pieces (the join is seamless).
  const CH = 30;
  const off = ms(seg.src_off, fps);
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
  const fade = Math.max(1, ms(s.fade, fps));
  return (
    <Sequence from={ms(s.start, fps)} durationInFrames={frames} name={`SFX ${s.file}`}>
      <Audio src={staticFile(s.file)} loop={s.loop} volume={(f) => s.volume * Math.min(1, f / fade, Math.max(0, (frames - f) / fade))} />
    </Sequence>
  );
};

export const StewartVideo = ({ chapters = [], slots = [], overlays = [], voice = [], music = [], sfx = [] }) => {
  const { fps } = useVideoConfig();
  const timelines = overlays.filter((o) => o.kind === 'timeline');
  return (
    <AbsoluteFill style={{ backgroundColor: '#0b0a09' }}>
      {slots.map((s, i) => {
        const from = ms(s.start, fps);
        const fade = s.fade ?? 12;
        const frames = ms(s.end, fps) - from + (i === slots.length - 1 ? 0 : fade);
        return (
          <Sequence key={`slot-${i}`} from={from} durationInFrames={Math.max(1, frames)} name={`${s.type} ${s.file || ''}`.slice(0, 60)}>
            <Slot slot={s} frames={frames} fade={i === 0 ? 0 : fade} fps={fps} />
          </Sequence>
        );
      })}

      {chapters.map((c, i) => (
        <Sequence key={`look-${i}`} from={ms(c.start, fps)} durationInFrames={Math.max(1, ms(c.end, fps) - ms(c.start, fps))} name={`Film look ${i}`}>
          <FilmLook vignette={c.vignette} grain={c.grain} scanlines={0} />
        </Sequence>
      ))}

      {overlays.map((o, i) => {
        const lift = timelines.some((t) => o !== t && o.start >= t.start && o.start < t.start + t.dur) ? 200 : 0;
        return (
          <Sequence key={`ov-${i}`} from={ms(o.start, fps)} durationInFrames={Math.max(1, ms(o.dur, fps))} name={`${o.kind}: ${o.text || o.name || ''}`.slice(0, 60)}>
            <Overlay o={o} lift={lift} fonts={FONTS_S} />
          </Sequence>
        );
      })}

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
