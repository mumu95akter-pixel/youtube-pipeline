import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/PlayfairDisplay';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { FilmLook } from '../components/Chrome.jsx';
import { useGsap } from '../lib/useGsap.js';

// Two typefaces only: Playfair Display (display) + Inter (text).
const { fontFamily: serif } = loadSerif('normal', { weights: ['400', '600', '700'], subsets: ['latin'] });
const { fontFamily: sans } = loadSans('normal', { weights: ['400', '500', '600'], subsets: ['latin'] });

const BG = '#0b0a09';
const INK = '#f4efe6';
const fill = { width: '100%', height: '100%', objectFit: 'cover' };
// one accent colour per scene
const ACCENT = { 1: '#E9B44C', 2: '#E9B44C', 3: '#9DB8CF', 4: '#E9B44C', 5: '#E9B44C', 6: '#E8473A', 7: '#E9B44C' };

// Per-scene grade (CSS filter on the footage only)
const GRADE = {
  warm: 'contrast(1.04) saturate(1.02) sepia(0.07) brightness(1.01)',
  cool: 'contrast(1.06) saturate(0.88) brightness(0.97) hue-rotate(-4deg)',
  bright: 'contrast(1.05) saturate(1.18) brightness(1.03)',
};

// ---------- footage ----------
// Pre-trimmed 30fps CFR file, plays 1:1 from frame 0. Never looped, held or retimed (playbackRate stays 1).
const VideoSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const push = s.push
    ? 1 + 0.03 * interpolate(frame, [0, Math.max(1, s.durF)], [0, 1], { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) })
    : 1;
  return (
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <OffthreadVideo src={staticFile(s.file)} startFrom={0} endAt={s.durF} muted style={fill} />
    </AbsoluteFill>
  );
};

const MOVES = {
  in: (p) => ({ sc: 1.0 + 0.08 * p, x: 0, y: 0 }),
  panL: (p) => ({ sc: 1.06, x: 1.8 - 3.6 * p, y: 0 }),
  panR: (p) => ({ sc: 1.06, x: -1.8 + 3.6 * p, y: 0 }),
};
// Still: always moving (scale 1.00->1.08 or a 3-4% pan, sine.inOut) for its whole duration
const PhotoSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [0, Math.max(1, s.durF)], [0, 1], { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) });
  const { sc, x, y } = (MOVES[s.move] || MOVES.in)(p);
  const portrait = (s.w || 1920) / (s.h || 1080) < 1.45;
  return (
    <AbsoluteFill style={{ backgroundColor: BG }}>
      {portrait && <Img src={staticFile(s.file)} style={{ ...fill, filter: 'blur(40px) brightness(0.45)', transform: 'scale(1.3)' }} />}
      <AbsoluteFill style={{ transform: `scale(${sc}) translate(${x}%, ${y}%)` }}>
        <Img src={staticFile(s.file)} style={{ ...fill, objectFit: portrait ? 'contain' : 'cover' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- type: per-word masked reveal (GSAP, deterministic seek) ----------
const Words = ({ words, accent, size, family, color = INK, durF, enter = 0, shadow = false, maxWidth = 1500 }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const t = frame / fps;
  const total = durF / fps;
  const st = useGsap((tl, s) => {
    words.forEach((w, i) => { s['w' + i] = { y: 108 }; });
    words.forEach((w, i) => tl.fromTo(s['w' + i], { y: 108 }, { y: 0, duration: 0.8, ease: 'power3.out' }, enter + i * 0.085));
    // exit with intent: power2.in, quick
    words.forEach((w, i) => tl.to(s['w' + i], { y: -108, duration: 0.34, ease: 'power2.in' }, Math.max(enter + 0.9, total - 0.4) + i * 0.02));
  }, t, [words.join('|'), total, enter]);
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: size * 0.28, rowGap: 0, maxWidth, fontFamily: family, fontSize: size, fontWeight: 600, lineHeight: 1.12, color, textShadow: shadow ? '0 2px 22px rgba(0,0,0,0.8)' : undefined }}>
      {words.map((w, i) => (
        <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: size * 0.18, marginBottom: -size * 0.18 }}>
          <span style={{ display: 'inline-block', transform: 'translateY(' + st['w' + i].y + '%)', color: accent.includes(i) ? accent.color : color }}>{w}</span>
        </span>
      ))}
    </div>
  );
};

// Text card: near-black, serif words, one accent word, slow push-in so it is never a frozen frame
const CardSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const push = 1 + 0.04 * interpolate(frame, [0, Math.max(1, s.durF)], [0, 1], { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) });
  const words = ((s.card && s.card.text) || s.text).split(/\s+/).filter(Boolean);
  const acc = (s.card && s.card.accent) || [];
  const accent = { color: ACCENT[s.scene] || '#E9B44C', includes: (i) => acc.includes(i) };
  const black = s.card && s.card.black;
  return (
    <AbsoluteFill style={{ backgroundColor: BG, justifyContent: 'center', alignItems: 'center' }}>
      {!black && <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, rgba(60,48,34,0.35) 0%, rgba(11,10,9,0) 62%)' }} />}
      {words.length > 0 && (
        <div style={{ transform: 'scale(' + push + ')', display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
          <Words words={words} accent={accent} size={(s.card && s.card.size) || 96} family={serif} durF={s.durF} enter={(s.card && s.card.enter) || 0.15} />
        </div>
      )}
    </AbsoluteFill>
  );
};

// ---------- overlays ----------
// Tag (location / source): small Inter caps, masked line reveal, bottom-left, 90px side / 80px bottom margins
const Tag = ({ o }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const t = frame / fps;
  const total = o.durF / fps;
  const st = useGsap((tl, s) => {
    s.y = { v: 110 };
    s.line = { v: 0 };
    tl.fromTo(s.y, { v: 110 }, { v: 0, duration: 0.6, ease: 'expo.out' }, 0);
    tl.fromTo(s.line, { v: 0 }, { v: 1, duration: 0.7, ease: 'power3.out' }, 0.1);
    tl.to(s.y, { v: -110, duration: 0.3, ease: 'power2.in' }, Math.max(0.8, total - 0.35));
    tl.to(s.line, { v: 0, duration: 0.3, ease: 'power2.in' }, Math.max(0.8, total - 0.35));
  }, t, [total]);
  return (
    <div style={{ position: 'absolute', left: 90, bottom: 80, fontFamily: sans, color: INK }}>
      <div style={{ overflow: 'hidden', paddingBottom: 6 }}>
        <div style={{ transform: 'translateY(' + st.y.v + '%)', fontSize: 30, fontWeight: 600, letterSpacing: o.kind === 'source' ? 1 : 5, textTransform: 'uppercase', textShadow: '0 1px 10px rgba(0,0,0,0.65)' }}>{o.text}</div>
      </div>
      <div style={{ height: 2, width: 140 * st.line.v, background: ACCENT[o.scene] || '#E9B44C', marginTop: 6 }} />
    </div>
  );
};

// Name label: the name set in the display face, role in the text face, one ink underline (pen motif). No boxes.
const NameLabel = ({ o }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const t = frame / fps;
  const total = o.durF / fps;
  const st = useGsap((tl, s) => {
    s.n = { v: 112 };
    s.r = { v: 112 };
    s.line = { v: 0 };
    tl.fromTo(s.n, { v: 112 }, { v: 0, duration: 0.7, ease: 'power3.out' }, 0);
    tl.fromTo(s.line, { v: 0 }, { v: 1, duration: 0.7, ease: 'power3.out' }, 0.25);
    tl.fromTo(s.r, { v: 112 }, { v: 0, duration: 0.6, ease: 'power3.out' }, 0.45);
    const x = Math.max(1.2, total - 0.4);
    tl.to(s.r, { v: -112, duration: 0.3, ease: 'power2.in' }, x);
    tl.to(s.n, { v: -112, duration: 0.3, ease: 'power2.in' }, x + 0.06);
    tl.to(s.line, { v: 0, duration: 0.3, ease: 'power2.in' }, x);
  }, t, [total]);
  return (
    <div style={{ position: 'absolute', left: 90, bottom: 80 }}>
      <div style={{ overflow: 'hidden', paddingBottom: 8 }}>
        <div style={{ transform: 'translateY(' + st.n.v + '%)', fontFamily: serif, fontSize: 70, fontWeight: 700, color: INK, textShadow: '0 2px 18px rgba(0,0,0,0.75)' }}>{o.text}</div>
      </div>
      <div style={{ height: 3, width: 420 * st.line.v, background: ACCENT[o.scene] || '#E9B44C', margin: '4px 0 8px' }} />
      <div style={{ overflow: 'hidden' }}>
        <div style={{ transform: 'translateY(' + st.r.v + '%)', fontFamily: sans, fontSize: 28, fontWeight: 500, color: INK, letterSpacing: 1, textShadow: '0 1px 10px rgba(0,0,0,0.75)' }}>{o.role}</div>
      </div>
    </div>
  );
};

// Quote over footage: centred words on a soft scrim, per-word masked reveal
const QuoteOverlay = ({ o }) => {
  const words = o.text.split(/\s+/).filter(Boolean);
  const acc = o.accent || [];
  const accent = { color: ACCENT[o.scene] || '#E9B44C', includes: (i) => acc.includes(i) };
  const frame = useCurrentFrame();
  const fade = interpolate(frame, [0, 8, o.durF - 8, o.durF], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.25) 70%)', opacity: fade }} />
      <Words words={words} accent={accent} size={o.size || 84} family={serif} durF={o.durF} enter={0.05} shadow maxWidth={1400} />
    </AbsoluteFill>
  );
};

// Stat: number counts up (sine.inOut), small label beneath
const StatOverlay = ({ o }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const t = frame / fps;
  const total = o.durF / fps;
  const st = useGsap((tl, s) => {
    s.n = { v: 0 };
    s.y = { v: 110 };
    tl.fromTo(s.y, { v: 110 }, { v: 0, duration: 0.6, ease: 'power3.out' }, 0);
    tl.fromTo(s.n, { v: 0 }, { v: o.value, duration: Math.min(1.4, total - 0.6), ease: 'sine.inOut' }, 0.1);
    tl.to(s.y, { v: -110, duration: 0.3, ease: 'power2.in' }, Math.max(1, total - 0.35));
  }, t, [total, o.value]);
  return (
    <div style={{ position: 'absolute', right: 90, bottom: 80, textAlign: 'right' }}>
      <div style={{ overflow: 'hidden', paddingBottom: 6 }}>
        <div style={{ transform: 'translateY(' + st.y.v + '%)', fontFamily: serif, fontSize: 190, fontWeight: 700, lineHeight: 1, color: INK, textShadow: '0 3px 26px rgba(0,0,0,0.8)' }}>
          <span style={{ color: ACCENT[o.scene] || '#E9B44C' }}>{Math.round(st.n.v)}</span>{o.suffix || ''}
        </div>
      </div>
      <div style={{ overflow: 'hidden' }}>
        <div style={{ transform: 'translateY(' + st.y.v + '%)', fontFamily: sans, fontSize: 30, fontWeight: 600, letterSpacing: 3, textTransform: 'uppercase', color: INK, textShadow: '0 1px 10px rgba(0,0,0,0.8)' }}>{o.label}</div>
      </div>
    </div>
  );
};

// Inset still (cover / photo) over footage: eases in with a slow drift, never a static hold
const InsetOverlay = ({ o }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [0, 10, o.durF - 8, o.durF], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const p = interpolate(frame, [0, Math.max(1, o.durF)], [0, 1], { extrapolateRight: 'clamp', easing: Easing.inOut(Easing.sin) });
  const h = 640;
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: a }}>
      <div style={{ transform: 'scale(' + (1 + 0.05 * p) + ') translateY(' + (8 - 16 * p) + 'px)', boxShadow: '0 24px 80px rgba(0,0,0,0.65)' }}>
        <Img src={staticFile(o.file)} style={{ height: h, width: 'auto', display: 'block' }} />
      </div>
    </AbsoluteFill>
  );
};

// Retention hook: small white text, bottom centre, power3.out in / power2.in out
const Hook = ({ o }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const t = frame / fps;
  const total = o.durF / fps;
  const st = useGsap((tl, s) => {
    s.y = { v: 120 };
    tl.fromTo(s.y, { v: 120 }, { v: 0, duration: 0.5, ease: 'power3.out' }, 0);
    tl.to(s.y, { v: -120, duration: 0.3, ease: 'power2.in' }, Math.max(0.6, total - 0.35));
  }, t, [total]);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 80, display: 'flex', justifyContent: 'center' }}>
      <div style={{ overflow: 'hidden', paddingBottom: 6 }}>
        <div style={{ transform: 'translateY(' + st.y.v + '%)', fontFamily: sans, fontSize: 38, fontWeight: 500, color: '#fff', textShadow: '0 2px 14px rgba(0,0,0,0.85)' }}>{o.text}</div>
      </div>
    </div>
  );
};

const Overlay = ({ o }) => {
  if (o.kind === 'name') return <NameLabel o={o} />;
  if (o.kind === 'quote') return <QuoteOverlay o={o} />;
  if (o.kind === 'stat') return <StatOverlay o={o} />;
  if (o.kind === 'inset') return <InsetOverlay o={o} />;
  if (o.kind === 'hook') return <Hook o={o} />;
  return <Tag o={o} />;
};

// piecewise volume keys, times in absolute seconds, smooth between keys
const keyVol = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const [t0, v0] = keys[i - 1];
      const [t1, v1] = keys[i];
      const u = Math.min(1, Math.max(0, (t - t0) / Math.max(1e-6, t1 - t0)));
      return v0 + (v1 - v0) * (u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1][1];
};

// ---------- timeline ----------
export const Kim4 = ({ slots = [], overlays = [], voice = [], music = [], sfx = [] }) => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    {slots.map((s) => (
      <Sequence key={s.id} from={s.startF} durationInFrames={Math.max(1, s.durF)} premountFor={30} name={s.id + ' ' + s.type}>
        <AbsoluteFill style={{ filter: s.type === 'card' ? undefined : GRADE[s.grade || 'warm'] }}>
          {s.type === 'video' && <VideoSlot s={s} />}
          {s.type === 'photo' && <PhotoSlot s={s} />}
          {s.type === 'card' && <CardSlot s={s} />}
        </AbsoluteFill>
      </Sequence>
    ))}
    <FilmLook vignette={0.5} grain={0.07} />
    {overlays.map((o, i) => (
      <Sequence key={'ov' + i} from={o.startF} durationInFrames={Math.max(1, o.durF)} premountFor={15} name={o.kind + ': ' + (o.text || o.file || '')}>
        <Overlay o={o} />
      </Sequence>
    ))}
    {voice.map((v, i) => (
      <Sequence key={'v' + i} from={v.startF} durationInFrames={v.durF}>
        <Audio src={staticFile(v.file)} volume={v.gain == null ? 1 : v.gain} />
      </Sequence>
    ))}
    {music.map((m, i) => (
      <Sequence key={'m' + i} from={m.startF} durationInFrames={m.durF}>
        <Audio
          src={staticFile(m.file)}
          trimBefore={m.trimF || 0}
          volume={(f) => {
            const fin = Math.min(1, f / Math.max(1, m.fadeInF));
            const fout = Math.min(1, (m.durF - f) / Math.max(1, m.fadeOutF));
            const base = m.keys ? keyVol(m.keys, (m.startF + f) / 30) : m.vol;
            return base * Math.max(0, Math.min(fin, fout));
          }}
        />
      </Sequence>
    ))}
    {sfx.map((x, i) => (
      <Sequence key={'x' + i} from={x.startF} durationInFrames={x.durF}>
        <Audio src={staticFile(x.file)} volume={x.vol} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
