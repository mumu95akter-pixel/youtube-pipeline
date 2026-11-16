import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { FilmLook } from '../components/Chrome.jsx';
import { C, sans, mono, serif, useEnv, prog, p3, expo, sine, clamp, Label, fmt } from '../jl/kit.jsx';
import { QuoteCard, ChapterCard } from '../jl/gfx.jsx';
import { Gfx, VideoTitleJ, VerdictCover, NStamp, Married, K } from './gfx.jsx';

// Scene grades (footage only). Natural, flattering skin on every face; nothing graded to look worse.
// Film/TV/news clips keep their own colour with a light match (s.light).
const GRADE = {
  dark_pink: 'contrast(1.08) saturate(0.85) brightness(0.92)', noir_gold: 'contrast(1.06) saturate(0.75) sepia(0.08) brightness(0.95)',
  golden: 'contrast(1.04) saturate(1.12) sepia(0.14) brightness(1.03)', bright: 'contrast(1.06) saturate(1.14) brightness(1.04)',
  warmdoc: 'contrast(1.04) saturate(1.04) sepia(0.07)', paris: 'contrast(1.05) saturate(1.06) sepia(0.06) hue-rotate(-3deg) brightness(1.03)',
  dark: 'contrast(1.08) saturate(0.8) brightness(0.92)', warm: 'contrast(1.04) saturate(1.04) sepia(0.07)',
};
const coldBlue = (d) => `contrast(1.05) saturate(${(0.92 - 0.5 * d).toFixed(3)}) hue-rotate(-8deg) brightness(0.98)`;
const LIGHT = { dark_pink: 'contrast(1.04) saturate(0.95)', noir_gold: 'contrast(1.03) saturate(0.9)', golden: 'saturate(1.05) sepia(0.06)', bright: 'saturate(1.05)', warmdoc: 'sepia(0.04)', paris: 'sepia(0.03)', dark: 'contrast(1.04) saturate(0.92)', warm: 'sepia(0.04)' };
const gradeOf = (s) => (s.grade === 'coldblue' ? coldBlue(s.desat || 0) : (s.light ? LIGHT[s.grade] : GRADE[s.grade]) || GRADE.warm);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };
const MOVES = { in: (p) => [1 + 0.06 * p, 0], out: (p) => [1.06 - 0.06 * p, 0], panL: (p) => [1.06, 1.6 - 3.2 * p], panR: (p) => [1.06, -1.6 + 3.2 * p] };

const VideoSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const push = 1 + 0.025 * prog(frame, 0, s.durF);
  const vol = s.bite ? (f) => s.biteVol * Math.min(1, f / 4, (s.durF - f) / 6) : 0;
  const cover = s.picfix && (frame < s.picfix[0] || frame > s.picfix[1]);
  if (s.fake) {   // R3: blurred (baked into the clip) inset, stamped, never full-screen sharp
    return (<AbsoluteFill style={{ background: '#0b090b' }}>
      <div style={{ position: 'absolute', left: 300, top: 150, width: 1320, height: 742, overflow: 'hidden', boxShadow: '0 40px 100px rgba(0,0,0,0.7)' }}>
        <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted style={fill} /></div>
      <div style={{ position: 'absolute', left: 300, top: 920, fontFamily: mono, fontSize: 26, letterSpacing: 4, color: '#bdb6aa' }}>REPORTED AS AI-MADE OR EDITED · BLURRED ON PURPOSE</div>
      <div style={{ position: 'absolute', right: 330, top: 640 }}><NStamp text="UNVERIFIED / AI?" size={84} col={K.pink} delayF={8} bounce /></div>
    </AbsoluteFill>);
  }
  return (
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted={!s.bite} volume={vol} style={{ ...fill, objectFit: 'contain' }} />
      {cover && <AbsoluteFill><VerdictCover durF={s.durF} /></AbsoluteFill>}
    </AbsoluteFill>
  );
};
// stills: Ken Burns 1.00->1.06 or a 3.2% pan (sine.inOut), gentle on faces; long stills switch to a framed print at mid
const PhotoSlot = ({ s }) => {
  const frame = useCurrentFrame();
  const half = s.reframe ? Math.floor(s.durF / 2) : s.durF;
  const second = s.reframe && frame >= half;
  const p = prog(second ? frame - half : frame, 0, second ? s.durF - half : half);
  const [sc, x] = (MOVES[s.move] || MOVES.in)(p);
  if (second) {
    return (
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, #2a241c 0%, ${C.bg} 75%)`, justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ height: 860, transform: `scale(${1 + 0.035 * p}) rotate(${-1 + 0.6 * p}deg)`, padding: 18, background: '#f3eee4', boxShadow: '0 40px 100px rgba(0,0,0,0.65)' }}>
          <Img src={staticFile(s.file)} style={{ height: 824, width: 'auto', display: 'block' }} />
        </div>
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      {/* blurred fill so portrait photos never show bars */}
      <AbsoluteFill><Img src={staticFile(s.file.replace('/img/', '/bg/'))} style={fill} /></AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${sc}) translateX(${x}%)` }}><Img src={staticFile(s.file)} style={{ ...fill, objectFit: 'contain' }} /></AbsoluteFill>
      {s.flare && <Flare durF={s.durF} />}
    </AbsoluteFill>
  );
};
const Flare = ({ durF }) => {
  const f = useCurrentFrame(); const p = prog(f, 8, Math.min(durF, 70)); const a = interpolate(f, [8, 24, Math.min(durF, 70) - 12, Math.min(durF, 70)], [0, 0.7, 0.5, 0], clamp);
  const x = 20 + 30 * p;
  return <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: a, background: `radial-gradient(circle at ${x}% 24%, rgba(255,214,150,0.85) 0%, rgba(255,170,80,0.3) 6%, rgba(0,0,0,0) 22%)` }} />;
};
const Black = () => <AbsoluteFill style={{ backgroundColor: '#000' }} />;
// floating dust over cards and graphics: specks travel at a fixed 1-2 px per frame whatever the slot length,
// so a settled graphic (chapter card, end screen) never repeats a frame. The full render's QC found 27 holds of 0.7-1.6 s
// where eased drifts (sine: ~0 speed at both ends) and still graphics left identical frames; x264 drops the post-pass grain there.
const DUST = Array.from({ length: 46 }, (_, i) => ({ x: random(`dx${i}`) * 1920, y: random(`dy${i}`) * 1080, r: 2 + random(`dr${i}`) * 4,
  vx: (random(`dvx${i}`) - 0.5) * 2.4, vy: -(0.6 + random(`dvy${i}`) * 1.2), a: 0.22 + random(`da${i}`) * 0.3 }));
const Dust = () => {
  const f = useCurrentFrame(); const m = (v, n) => ((v % n) + n) % n;
  return <AbsoluteFill style={{ pointerEvents: 'none' }}>{DUST.map((d, i) => (
    <div key={i} style={{ position: 'absolute', left: m(d.x + d.vx * f, 1960) - 20, top: m(d.y + d.vy * f, 1120) - 20, width: d.r * 2, height: d.r * 2,
      borderRadius: '50%', background: `rgba(255,236,210,${d.a})`, boxShadow: `0 0 ${d.r * 2}px rgba(255,220,180,${d.a * 0.6})` }} />))}</AbsoluteFill>;
};
const Body = ({ s }) => {
  const dust = (s.type === 'card' && s.kind !== 'black') || s.type === 'gfx';
  return dust ? <AbsoluteFill><Body0 s={s} /><Dust /></AbsoluteFill> : <Body0 s={s} />;
};
const Body0 = ({ s }) => {
  if (s.type === 'black') return <Black />;
  if (s.type === 'card') {
    if (s.kind === 'black') return <Black />;
    if (s.kind === 'video_title') return <VideoTitleJ s={s} />;
    return <ChapterCard s={s} />;
  }
  if (s.type === 'quote') return <QuoteGround s={s}><Drift durF={s.durF}><QuoteCard s={s} /></Drift></QuoteGround>;
  if (s.type === 'gfx') return <Drift durF={s.durF} still={['split28', 'parissplit', 'splitcall', 'senpai', 'endscreen', 'kinetic', 'fourteen', 'isitreal', 'tower', 'married', 'map', 'mappin', 'blankpost'].includes((s.kind || '').split('=')[0])}><Gfx s={s} /></Drift>;
  return (
    <AbsoluteFill style={{ filter: gradeOf(s) }}>
      {s.type === 'video' ? <VideoSlot s={s} /> : <PhotoSlot s={s} />}
      {s.scan && <FilmLook vignette={0} grain={0.06} scanlines={0.16} />}
    </AbsoluteFill>
  );
};
// quote-card ground: a soft light slowly travels behind the words, so even near-black cards never hold still
// (the near-black scene-10 cards froze for ~1 s in QC: grain is clipped to black there)
const QuoteGround = ({ s, children }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, s.durF);
  const dark = s.grade !== 'golden' && s.grade !== 'warmdoc'; const x = 38 + 24 * p, y = 40 + 6 * Math.sin(p * Math.PI);
  const bg = dark ? `radial-gradient(ellipse 60% 70% at ${x}% ${y}%, #1d1a17 0%, #0d0c0b 55%, #070707 100%)`
                  : `radial-gradient(ellipse 65% 75% at ${x}% ${y}%, #2a2219 0%, ${C.bg} 70%)`;
  return <AbsoluteFill style={{ background: bg }}>{children}</AbsoluteFill>;
};
// graphics never hold still: a slow push across the slot
const Drift = ({ durF, children, still }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, durF);
  return <AbsoluteFill style={{ transform: still ? undefined : `scale(${1.0 + 0.07 * p}) translateX(${-0.9 + 1.8 * p}%)` }}>{children}</AbsoluteFill>;
};
// transitions INTO a scene, applied to its first slot
const TRANS_F = { dissolve: 12, slowdissolve: 24 };
const Enter = ({ kind, children }) => {
  const f = useCurrentFrame();
  if (!kind || kind === 'cut') return children;
  const st = (n) => prog(f, 0, n, kind === 'whip' ? Easing.out(Easing.cubic) : expo);
  if (kind === 'dissolve' || kind === 'slowdissolve') return <AbsoluteFill style={{ opacity: prog(f, 0, TRANS_F[kind], sine) }}>{children}</AbsoluteFill>;
  if (kind === 'fadeblack') return <AbsoluteFill>{children}<AbsoluteFill style={{ background: '#000', opacity: 1 - prog(f, 0, 24, sine) }} /></AbsoluteFill>;
  if (kind === 'whip') { const p = st(10); return <AbsoluteFill style={{ transform: `translateX(${(1 - p) * 100}%)`, filter: `blur(${(1 - p) * 18}px)` }}>{children}</AbsoluteFill>; }
  if (kind === 'slideup') { const p = st(14); return <AbsoluteFill style={{ transform: `translateY(${(1 - p) * 100}%)` }}>{children}</AbsoluteFill>; }
  if (kind === 'folder') { const p = st(16); return <AbsoluteFill style={{ transform: `translateX(${(1 - p) * 105}%) rotate(${(1 - p) * 2}deg)`, boxShadow: '-40px 0 80px rgba(0,0,0,0.6)' }}>{children}</AbsoluteFill>; }
  if (kind === 'pageturn') { const p = st(16); return <AbsoluteFill style={{ transformOrigin: '0% 50%', transform: `perspective(2400px) rotateY(${(1 - p) * -80}deg)`, boxShadow: '0 0 120px rgba(0,0,0,0.7)' }}>{children}</AbsoluteFill>; }
  if (kind === 'depth') { const p = st(20); return <AbsoluteFill style={{ transform: `scale(${1.3 - 0.3 * p})`, filter: `blur(${(1 - p) * 10}px)`, opacity: Math.min(1, p * 2) }}>{children}</AbsoluteFill>; }
  if (kind === 'glitch') {   // the ONE RGB split (04 -> 05), 7 frames
    if (f >= 7) return children; const d = (7 - f) * 6;
    return (<AbsoluteFill>{children}<AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.7, transform: `translateX(${d}px)`, filter: 'sepia(1) saturate(8) hue-rotate(-50deg)' }}>{children}</AbsoluteFill>
      <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.6, transform: `translateX(${-d}px)`, filter: 'sepia(1) saturate(8) hue-rotate(160deg)' }}>{children}</AbsoluteFill></AbsoluteFill>);
  }
  if (kind === 'leak') { const a = interpolate(f, [0, 8, 34], [0.0, 0.55, 0], clamp); return <AbsoluteFill>{children}<AbsoluteFill style={{ mixBlendMode: 'screen', opacity: a, background: 'radial-gradient(ellipse at 15% 30%, rgba(255,170,90,0.95) 0%, rgba(255,120,40,0.4) 30%, rgba(0,0,0,0) 65%)' }} /></AbsoluteFill>; }
  return children;
};
// ---------- overlays ----------
const shadow = '0 2px 18px rgba(0,0,0,0.85)';
const useOv = (durF) => {
  const f = useCurrentFrame();
  return { y: interpolate(f, [0, 14], [110, 0], { ...clamp, easing: p3 }) + interpolate(f, [durF - 10, durF], [0, -110], { ...clamp, easing: Easing.in(Easing.quad) }), l: interpolate(f, [4, 22], [0, 1], { ...clamp, easing: p3 }) * interpolate(f, [durF - 10, durF], [1, 0], clamp) };
};
const Mask = ({ y, children, style }) => <div style={{ overflow: 'hidden', paddingBottom: 6, ...style }}><div style={{ transform: `translateY(${y}%)` }}>{children}</div></div>;
const NameLabel = ({ o }) => { const st = useOv(o.durF); return (
  <div style={{ position: 'absolute', ...(o.side === 'right' ? { right: 96, textAlign: 'right', display: 'flex', flexDirection: 'column', alignItems: 'flex-end' } : { left: 96 }), bottom: 96 }}>
    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 58, color: C.ink, textShadow: shadow }}>{o.text}</div></Mask>
    <div style={{ height: 3, width: 320 * st.l, background: C.amber, margin: '4px 0 10px' }} />
    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, color: C.ink, textShadow: shadow }}>{o.role}</div></Mask>
  </div>); };
const Src = ({ o }) => { const st = useOv(o.durF); return <div style={{ position: 'absolute', left: 96, bottom: 46 }}><Mask y={st.y}><div style={{ fontFamily: sans, fontSize: 22, color: C.ink, opacity: 0.85, textShadow: shadow }}>Source: {o.text}</div></Mask></div>; };
const Tag = ({ o }) => { const st = useOv(o.durF); return (
  <div style={{ position: 'absolute', right: 96, top: 70 }}><Mask y={st.y}><div style={{ fontFamily: mono, fontWeight: 600, fontSize: 24, letterSpacing: 3, color: C.paperInk, background: 'rgba(236,230,216,0.92)', padding: '8px 16px', textTransform: 'uppercase' }}>{o.text}</div></Mask></div>); };
const Hook = ({ o }) => { const st = useOv(o.durF); return <div style={{ position: 'absolute', left: 0, right: 0, bottom: 64, display: 'flex', justifyContent: 'center' }}><Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 36, color: '#fff', textShadow: shadow }}>{o.text}</div></Mask></div>; };
const Sub = ({ o }) => { const st = useOv(o.durF); return <div style={{ position: 'absolute', left: 0, right: 0, bottom: 130, display: 'flex', justifyContent: 'center' }}><Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 44, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '8px 22px', borderRadius: 6 }}>{o.text}</div></Mask></div>; };
const Stat = ({ o }) => {
  const { fps } = useVideoConfig(); const f = useCurrentFrame(); const st = useOv(o.durF);
  const m = o.text.match(/^([~$]?)([\d,.]+)(%?)\s*(.*)$/); const target = m ? parseFloat(m[2].replace(/,/g, '')) : 0;
  const v = target * prog(f, 4, Math.min(o.durF - 8, 46), sine);
  const shown = m ? `${m[1]}${target >= 1000 ? fmt(v) : Math.round(v)}${m[3]}` : o.text;
  return (<div style={{ position: 'absolute', right: 96, bottom: 90, textAlign: 'right' }}><Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 110, lineHeight: 1, color: C.amber, textShadow: shadow, fontVariantNumeric: 'tabular-nums' }}>{shown}</div></Mask>
    {m && m[4] && <Mask y={st.y}><div style={{ fontFamily: sans, fontSize: 32, color: C.ink, textShadow: shadow }}>{m[4]}</div></Mask>}</div>);
};
const StampOv = ({ o }) => { const f = useCurrentFrame(); const a = interpolate(f, [o.durF - 8, o.durF], [1, 0], clamp);
  return <div style={{ position: 'absolute', right: 260, top: 640, opacity: a }}><NStamp text={o.text} size={70} col={o.pink ? K.pink : '#D9D3C7'} /></div>; };
const Chips = ({ o }) => { const st = useOv(o.durF); return (<div style={{ position: 'absolute', left: 96, top: 80 }}><Mask y={st.y}><div style={{ fontFamily: mono, fontWeight: 600, fontSize: 34, letterSpacing: 6, color: K.gold, background: 'rgba(8,8,8,0.6)', border: `2px solid ${K.gold}`, padding: '8px 20px' }}>{o.text}</div></Mask></div>); };
const MarriedOv = ({ o }) => (<AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', background: 'rgba(0,0,0,0.45)' }}><Married durF={o.durF} small /></AbsoluteFill>);
const Overlay = ({ o }) => {
  switch (o.kind) {
    case 'name': return <NameLabel o={o} />; case 'src': return <Src o={o} />; case 'tag': return <Tag o={o} />; case 'hook': return <Hook o={o} />;
    case 'sub': return <Sub o={o} />; case 'stat': return <Stat o={o} />; case 'stamp': return <StampOv o={o} />; case 'chips': return <Chips o={o} />; case 'married': return <MarriedOv o={o} />; default: return null;
  }
};
// smoothstep between volume keys (absolute seconds)
const keyVol = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, v0] = keys[i - 1]; const [t1, v1] = keys[i]; const u = Math.min(1, Math.max(0, (t - t0) / Math.max(1e-6, t1 - t0))); return v0 + (v1 - v0) * (u * u * (3 - 2 * u)); }
  return keys[keys.length - 1][1];
};

export const JadenSmith = ({ slots = [], overlays = [], voice = [], music = [], sfx = [] }) => (
  <AbsoluteFill style={{ backgroundColor: C.bg }}>
    {slots.map((s, i) => {
      const next = slots[i + 1]; const ext = next && TRANS_F[next.trans] ? TRANS_F[next.trans] : 0;
      return (
        <Sequence key={s.id + s.startF} from={s.startF} durationInFrames={Math.max(1, s.durF + ext)} premountFor={30} name={`${s.id} ${s.type} ${s.kind || ''}`}>
          <Enter kind={s.trans}><Body s={s} /></Enter>
        </Sequence>
      );
    })}
    {/* film grain + vignette are applied in the final ffmpeg pass (workflow): full-frame blend modes are too slow in software rendering */}
    {overlays.map((o, i) => (
      <Sequence key={'ov' + i} from={o.startF} durationInFrames={Math.max(1, o.durF)} premountFor={15} name={`${o.kind}: ${o.text || ''}`}><Overlay o={o} /></Sequence>
    ))}
    {voice.map((v, i) => (
      <Sequence key={'v' + i} from={v.startF} durationInFrames={v.durF} name={`VO ${v.file}`}><Audio src={staticFile(v.file)} startFrom={v.fromF} volume={1} /></Sequence>
    ))}
    {music.map((m, i) => (
      <Sequence key={'m' + i} from={m.startF} durationInFrames={m.durF} name={`music ${m.name}`}>
        <Audio src={staticFile(m.file)} loop volume={(f) => {
          const fin = Math.min(1, f / Math.max(1, m.fadeInF)); const fout = Math.min(1, (m.durF - f) / Math.max(1, m.fadeOutF));
          return Math.min(1, keyVol(m.keys, (m.startF + f) / 30)) * Math.max(0, Math.min(fin, fout));
        }} />
      </Sequence>
    ))}
    {sfx.map((x, i) => (
      <Sequence key={'x' + i} from={x.startF} durationInFrames={Math.max(1, x.durF)} name={`sfx ${x.name}`}>
        <Audio src={staticFile(x.file)} loop={!!x.loop} volume={(f) => (x.fadeF ? x.vol * Math.max(0, Math.min(1, f / x.fadeF, (x.durF - f) / x.fadeF)) : x.vol)} />
      </Sequence>
    ))}
  </AbsoluteFill>
);
