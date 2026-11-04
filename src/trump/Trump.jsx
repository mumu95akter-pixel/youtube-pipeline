import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { FilmLook } from '../components/Chrome.jsx';
import { useGsap } from '../lib/useGsap.js';
import { BG, INK, GOLD, RED, serif, sans, accentFor, Words, Gfx, LensFlare, Silhouette } from './gfx.jsx';

const fill = { width: '100%', height: '100%', objectFit: 'cover' };
// Scene grades (CSS filter on footage only). Archive keeps its own colour with a light match.
const GRADE = {
  warm: 'contrast(1.05) saturate(1.03) sepia(0.08) brightness(1.0)',
  vintage: 'contrast(1.06) saturate(0.82) sepia(0.22) brightness(0.99)',
  golden: 'contrast(1.06) saturate(1.18) sepia(0.16) hue-rotate(-5deg) brightness(1.03)',
  dark: 'contrast(1.14) saturate(0.72) brightness(0.86)',
  teal: 'contrast(1.07) saturate(1.04) hue-rotate(-7deg) brightness(0.98)',
};
const ease = Easing.inOut(Easing.sin);
const prog = (frame, durF) => interpolate(frame, [0, Math.max(1, durF)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });

// ---------- footage ----------
// Pre-cut 30fps CFR file; plays 1:1 from its handle. Never looped, held or retimed (playbackRate 1).
const VideoSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const push = 1 + 0.03 * prog(frame, s.durF);
  return (
    <AbsoluteFill style={{ filter: s.bw ? 'grayscale(1) contrast(1.08)' : undefined }}>
      {s.pillar && (
        // 4:3 archive: a blurred, darkened copy fills the sides; the real picture stays uncropped
        <AbsoluteFill style={{ transform: `scale(${(1920 / (s.pillarW || 1440)) * 1.15})`, filter: 'blur(36px) brightness(0.42) saturate(0.8)' }}>
          <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted style={{ ...fill, objectFit: 'cover' }} />
        </AbsoluteFill>
      )}
      <AbsoluteFill style={{ transform: `scale(${push})` }}>
        <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted style={{ ...fill, objectFit: 'contain' }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const MOVES = {
  in: (p) => ({ sc: 1.0 + 0.08 * p, x: 0 }),
  out: (p) => ({ sc: 1.08 - 0.08 * p, x: 0 }),
  panL: (p) => ({ sc: 1.06, x: 1.8 - 3.6 * p }),
  panR: (p) => ({ sc: 1.06, x: -1.8 + 3.6 * p }),
};
// Still: always moving (Ken Burns 1.00->1.08 or a 3.6% pan, sine.inOut)
const PhotoSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const { sc, x } = (MOVES[s.move] || MOVES.in)(prog(frame, s.durF));
  const portrait = (s.w || 1920) / (s.h || 1080) < 1.3;
  return (
    <AbsoluteFill style={{ backgroundColor: BG, filter: s.bw ? 'grayscale(1) contrast(1.08)' : undefined }}>
      <AbsoluteFill style={{ transform: `scale(${sc}) translateX(${x}%)` }}>
        <Img src={staticFile(s.file)} style={fill} onLoad={undefined} />
      </AbsoluteFill>
      {s.flare && <LensFlare durF={s.durF} />}
    </AbsoluteFill>
  );
};

// ---------- cards ----------
const Card = ({ s }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const total = s.durF / fps;
  if (s.kind === 'black') return <AbsoluteFill style={{ backgroundColor: '#000' }} />;
  if (s.kind === 'video_title') {
    const words = s.title.split(' ');
    return (
      <AbsoluteFill style={{ backgroundColor: BG, justifyContent: 'center', alignItems: 'center' }}>
        <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 48%, rgba(120,92,48,0.30) 0%, rgba(11,10,9,0) 60%)' }} />
        <Words words={words} accentIdx={words.map((w, i) => (w.startsWith('$') ? i : -1)).filter((i) => i >= 0)} accent={GOLD} size={84} family={serif} durF={s.durF} enter={0.1} stagger={0.07} maxWidth={1500} />
      </AbsoluteFill>
    );
  }
  // chapter title: centered clean sans, expo.out in / power2.in out
  return (
    <AbsoluteFill style={{ backgroundColor: '#070706', justifyContent: 'center', alignItems: 'center' }}>
      <ChapterTitle text={s.title} total={total} />
    </AbsoluteFill>
  );
};
const ChapterTitle = ({ text, total }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const st = useGsap((tl, s) => {
    s.y = { v: 105 }; s.o = { v: 0 }; s.l = { v: 0 };
    tl.fromTo(s.y, { v: 105 }, { v: 0, duration: 0.7, ease: 'expo.out' }, 0.05);
    tl.fromTo(s.l, { v: 0 }, { v: 1, duration: 0.8, ease: 'expo.out' }, 0.15);
    tl.to(s.y, { v: -105, duration: 0.35, ease: 'power2.in' }, Math.max(0.9, total - 0.4));
    tl.to(s.l, { v: 0, duration: 0.35, ease: 'power2.in' }, Math.max(0.9, total - 0.4));
  }, frame / fps, [text, total]);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ overflow: 'hidden', paddingBottom: 10 }}>
        <div style={{ transform: `translateY(${st.y.v}%)`, fontFamily: sans, fontWeight: 600, fontSize: 72, color: INK, letterSpacing: -0.5 }}>{text}</div>
      </div>
      <div style={{ height: 2, width: 220 * st.l.v, background: GOLD, opacity: 0.85 }} />
    </div>
  );
};

// ---------- quote card (per-word masked reveal, words land 2f before they are heard) ----------
const norm = (w) => w.toLowerCase().normalize('NFKD').replace(/[^a-z0-9]/g, '');
const ACCENTS = ['everything', 'allowance', 'pacify', '1', '900', 'million', '450000', 'month', 'love', 'masterpiece'];
const QuoteSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const words = s.quote.split(/\s+/).filter(Boolean);
  // match quote words to spoken words (in order) for timing
  const times = []; let j = 0;
  words.forEach((w) => {
    const k = s.words.findIndex((x, i) => i >= j && norm(x.w) === norm(w));
    if (k >= 0) { times.push(s.words[k].f - 2); j = k + 1; } else times.push(times.length ? times[times.length - 1] + 3 : 4);
  });
  const acc = words.map((w, i) => (ACCENTS.includes(norm(w)) || w.startsWith('$') ? i : -1)).filter((i) => i >= 0);
  const push = 1 + 0.035 * prog(frame, s.durF);
  const size = words.length > 14 ? 64 : words.length > 8 ? 76 : 92;
  return (
    <AbsoluteFill style={{ backgroundColor: BG, justifyContent: 'center', alignItems: 'center' }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, ${s.grade === 'dark' ? 'rgba(70,30,26,0.30)' : 'rgba(90,70,40,0.30)'} 0%, rgba(11,10,9,0) 62%)` }} />
      <div style={{ transform: `scale(${push})` }}>
        <Words words={words.map((w, i) => (i === 0 ? '“' : '') + w + (i === words.length - 1 ? '”' : ''))} accentIdx={acc} accent={accentFor(s.scene)} size={size} family={serif} durF={s.durF} timesF={times} maxWidth={1450} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- overlays ----------
const useOverlayTl = (durF, enterDur = 0.6) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const total = durF / fps;
  return useGsap((tl, s) => {
    s.y = { v: 112 }; s.l = { v: 0 };
    tl.fromTo(s.y, { v: 112 }, { v: 0, duration: enterDur, ease: 'power3.out' }, 0);
    tl.fromTo(s.l, { v: 0 }, { v: 1, duration: 0.7, ease: 'power3.out' }, 0.15);
    tl.to(s.y, { v: -112, duration: 0.32, ease: 'power2.in' }, Math.max(enterDur + 0.2, total - 0.36));
    tl.to(s.l, { v: 0, duration: 0.32, ease: 'power2.in' }, Math.max(enterDur + 0.2, total - 0.36));
  }, frame / fps, [total]);
};
const shadow = '0 2px 16px rgba(0,0,0,0.8)';
const NameLabel = ({ o }) => {
  const st = useOverlayTl(o.durF, 0.7);
  return (
    <div style={{ position: 'absolute', left: 96, bottom: 92 }}>
      <div style={{ overflow: 'hidden', paddingBottom: 8 }}>
        <div style={{ transform: `translateY(${st.y.v}%)`, fontFamily: serif, fontSize: 64, fontWeight: 700, color: INK, textShadow: shadow }}>{o.text}</div>
      </div>
      <div style={{ height: 3, width: 380 * st.l.v, background: accentFor(o.scene), margin: '2px 0 10px' }} />
      <div style={{ overflow: 'hidden' }}>
        <div style={{ transform: `translateY(${st.y.v}%)`, fontFamily: sans, fontSize: 28, fontWeight: 500, color: INK, textShadow: shadow }}>{o.role}</div>
      </div>
    </div>
  );
};
// small bottom-left source / location tags (sentence case, no boxes)
const Tag = ({ o }) => {
  const st = useOverlayTl(o.durF, 0.5);
  const isTag = o.kind === 'tag';
  const style = isTag ? { right: 96, bottom: 60 } : { left: 96, bottom: 56 };
  const label = o.kind === 'src' ? `Source: ${o.text}` : o.text;
  return (
    <div style={{ position: 'absolute', ...style }}>
      <div style={{ overflow: 'hidden', paddingBottom: 4 }}>
        <div style={{ transform: `translateY(${st.y.v}%)`, fontFamily: sans, fontSize: isTag ? 22 : o.kind === 'loc' ? 30 : 24, fontWeight: o.kind === 'loc' ? 600 : 500, fontStyle: isTag ? 'italic' : 'normal', color: INK, opacity: isTag ? 0.75 : 0.95, textShadow: shadow }}>{label}</div>
      </div>
      {o.kind === 'loc' && <div style={{ height: 2, width: 120 * st.l.v, background: accentFor(o.scene), marginTop: 6 }} />}
    </div>
  );
};
const fmt = (n) => Math.round(n).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ',');
// count-up stat over footage (sine.inOut), bottom-right
const Stat = ({ o }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const total = o.durF / fps;
  const neg = o.text.trim().startsWith('-') || o.text.trim().startsWith('−');
  const target = parseFloat(o.text.replace(/[^0-9.]/g, '')) || 0;
  const st = useGsap((tl, s) => {
    s.n = { v: 0 }; s.y = { v: 110 };
    tl.fromTo(s.y, { v: 110 }, { v: 0, duration: 0.55, ease: 'power3.out' }, 0);
    tl.fromTo(s.n, { v: 0 }, { v: target, duration: Math.min(1.45, total - 0.7), ease: 'sine.inOut' }, 0.12);
    tl.to(s.y, { v: -110, duration: 0.32, ease: 'power2.in' }, Math.max(1.2, total - 0.36));
  }, frame / fps, [total, target]);
  return (
    <div style={{ position: 'absolute', right: 96, bottom: 84, textAlign: 'right', overflow: 'hidden', paddingBottom: 8 }}>
      <div style={{ transform: `translateY(${st.y.v}%)`, fontFamily: serif, fontWeight: 700, fontSize: 132, lineHeight: 1, color: neg ? RED : GOLD, textShadow: '0 4px 30px rgba(0,0,0,0.75)', fontVariantNumeric: 'tabular-nums' }}>
        {neg ? '−' : ''}${fmt(st.n.v)}
      </div>
    </div>
  );
};
const Hook = ({ o }) => {
  const st = useOverlayTl(o.durF, 0.5);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 70, display: 'flex', justifyContent: 'center' }}>
      <div style={{ overflow: 'hidden', paddingBottom: 6 }}>
        <div style={{ transform: `translateY(${st.y.v}%)`, fontFamily: sans, fontSize: 36, fontWeight: 500, color: '#fff', textShadow: shadow }}>{o.text}</div>
      </div>
    </div>
  );
};
const Inset = ({ o }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [0, 9, o.durF - 8, o.durF], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const y = interpolate(frame, [0, 12], [40, 0], { extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) });
  const p = prog(frame, o.durF);
  return (
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: a }}>
      <div style={{ transform: `translateY(${y}px) scale(${1 + 0.04 * p})`, boxShadow: '0 30px 90px rgba(0,0,0,0.7)', border: '6px solid #f1ebdf' }}>
        <Img src={staticFile(o.file)} style={{ height: 620, width: 'auto', display: 'block' }} />
      </div>
    </AbsoluteFill>
  );
};
const Overlay = ({ o }) => {
  if (o.kind === 'name') return <NameLabel o={o} />;
  if (o.kind === 'stat') return <Stat o={o} />;
  if (o.kind === 'hook') return <Hook o={o} />;
  if (o.kind === 'inset') return <Inset o={o} />;
  if (o.kind === 'sil') return <Silhouette durF={o.durF} overlay />;
  if (o.kind === 'tlmark') return null;
  return <Tag o={o} />;
};

// piecewise volume keys (absolute seconds), smoothstep between keys
const keyVol = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) {
    if (t <= keys[i][0]) {
      const [t0, v0] = keys[i - 1]; const [t1, v1] = keys[i];
      const u = Math.min(1, Math.max(0, (t - t0) / Math.max(1e-6, t1 - t0)));
      return v0 + (v1 - v0) * (u * u * (3 - 2 * u));
    }
  }
  return keys[keys.length - 1][1];
};

// Graphics, quote cards and title cards never hold still: a slow camera push (1.02 -> 1.08, never exposing an edge) and a 1.5% pan
// across the whole slot (sine.inOut), so there is always one living thing on screen (R4, QC freezedetect).
const Drift = ({ durF, children }) => {
  const frame = useCurrentFrame();
  const p = prog(frame, durF);
  return <AbsoluteFill style={{ transform: `scale(${1.02 + 0.06 * p}) translateX(${-0.75 + 1.5 * p}%)` }}>{children}</AbsoluteFill>;
};
// Film grain that also shows on near-black (screen blend; the shared overlay grain vanishes on dark grounds)
const DarkGrain = () => {
  const frame = useCurrentFrame();
  const x = Math.floor(random(`dg-x-${frame}`) * 512), y = Math.floor(random(`dg-y-${frame}`) * 512);
  return <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, backgroundSize: '512px 512px', backgroundPosition: `${x}px ${y}px`, mixBlendMode: 'screen', opacity: 0.045, pointerEvents: 'none' }} />;
};
const SlotBody = ({ s, ad }) => {
  if (s.type === 'card' && s.kind === 'black') return <AbsoluteFill style={{ backgroundColor: '#000' }} />;
  if (s.type === 'card') return <Drift durF={s.durF}><Card s={s} /></Drift>;
  if (s.type === 'black') return <AbsoluteFill style={{ backgroundColor: '#000' }} />;
  if (s.type === 'quote') return <Drift durF={s.durF}><QuoteSlot s={s} /></Drift>;
  if (s.type === 'gfx') return <Drift durF={s.durF}><Gfx s={s} ad={ad} /></Drift>;
  return (
    <AbsoluteFill style={{ filter: GRADE[s.grade] || GRADE.warm }}>
      {s.type === 'video' && <VideoSlot s={s} />}
      {s.type === 'photo' && <PhotoSlot s={s} />}
      {s.scan && <FilmLook vignette={0} grain={0.05} scanlines={0.18} />}
    </AbsoluteFill>
  );
};

export const TrumpPlaza = ({ slots = [], overlays = [], voice = [], music = [], sfx = [], ad = [] }) => (
  <AbsoluteFill style={{ backgroundColor: BG }}>
    {slots.map((s) => (
      <Sequence key={s.id + s.startF} from={s.startF} durationInFrames={Math.max(1, s.durF)} premountFor={30} name={`${s.id} ${s.type} ${s.kind || ''}`}>
        <SlotBody s={s} ad={ad} />
      </Sequence>
    ))}
    <FilmLook vignette={0.42} grain={0.06} />
    <DarkGrain />
    {overlays.map((o, i) => (
      <Sequence key={'ov' + i} from={o.startF} durationInFrames={Math.max(1, o.durF)} premountFor={15} name={`${o.kind}: ${o.text || o.file || ''}`}>
        <Overlay o={o} />
      </Sequence>
    ))}
    {voice.map((v, i) => (
      <Sequence key={'v' + i} from={v.startF} durationInFrames={v.durF} name={`VO ${v.file}`}>
        <Audio src={staticFile(v.file)} volume={1} />
      </Sequence>
    ))}
    {music.map((m, i) => (
      <Sequence key={'m' + i} from={m.startF} durationInFrames={m.durF} name={`music ${m.file}`}>
        <Audio src={staticFile(m.file)} volume={(f) => {
          const fin = Math.min(1, f / Math.max(1, m.fadeInF));
          const fout = Math.min(1, (m.durF - f) / Math.max(1, m.fadeOutF));
          return keyVol(m.keys, (m.startF + f) / 30) * Math.max(0, Math.min(fin, fout));
        }} />
      </Sequence>
    ))}
    {sfx.map((x, i) => (
      <Sequence key={'x' + i} from={x.startF} durationInFrames={Math.max(1, x.durF)} name={`sfx ${x.name}`}>
        <Audio src={staticFile(x.file)} loop={!!x.loop} volume={(f) => {
          if (!x.fadeF) return x.vol;
          return x.vol * Math.max(0, Math.min(1, f / x.fadeF, (x.durF - f) / x.fadeF));
        }} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
