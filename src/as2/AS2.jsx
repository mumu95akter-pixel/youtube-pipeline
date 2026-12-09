import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { sans, serif, mono, prog, p3, expo, sine, clamp, backOut } from '../jl/kit.jsx';

// 50 More Adult Film Stars: Where Are They Now? (Part 2) — SENPAI. Strictly SFW: gentle Ken Burns (1.00-1.05) only, no zoom punches,
// crops/grades are baked into the media. Era accent colours live in the graphics: amber, teal, violet, electric blue.
const ERA = {
  0: { bg: '#0f0e0d', ink: '#f4efe6', acc: '#E8A840', mute: '#a59c8f' },
  1: { bg: '#15110b', ink: '#f6ecd9', acc: '#E8A840', mute: '#b09c7a' },
  2: { bg: '#0b1615', ink: '#e8f6f3', acc: '#19B3A6', mute: '#86a9a4' },
  3: { bg: '#130f1d', ink: '#efeafb', acc: '#8B5CF6', mute: '#a197bd' },
  4: { bg: '#0b1020', ink: '#e9effd', acc: '#2F7BFF', mute: '#8b9ac0' },
};
const eraOf = (sc) => (sc >= 2 && sc <= 11 ? 1 : sc >= 12 && sc <= 25 ? 2 : sc >= 26 && sc <= 40 ? 3 : sc >= 41 && sc <= 51 ? 4 : 0);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };
const KB = { in: (p) => [1 + 0.05 * p, 0], out: (p) => [1.05 - 0.05 * p, 0], panL: (p) => [1.05, 1.5 - 3 * p], panR: (p) => [1.05, -1.5 + 3 * p] };
const Mask = ({ y, children, style }) => <div style={{ overflow: 'hidden', paddingBottom: 6, ...style }}><div style={{ transform: `translateY(${y}%)` }}>{children}</div></div>;
const Lock = ({ size = 40, color = '#fff' }) => (
  <svg width={size} height={size * 1.2} viewBox="0 0 40 48"><path d="M10 20v-6a10 10 0 0 1 20 0v6" fill="none" stroke={color} strokeWidth="5" /><rect x="3" y="20" width="34" height="26" rx="5" fill={color} /></svg>
);
const Chip = ({ text, e }) => (
  <div style={{ position: 'absolute', left: 80, top: 70, fontFamily: mono, fontWeight: 600, fontSize: 30, letterSpacing: 6, color: '#fff',
    background: 'rgba(10,10,10,0.55)', padding: '8px 20px', borderLeft: `6px solid ${ERA[e].acc}` }}>{text}</div>
);

// ---------- media ----------
const Photo = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, s.durF, sine); const [k, x] = (KB[s.move] || KB.in)(p);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <AbsoluteFill><Img src={staticFile(s.file.replace('images/as2/', 'images/as2/bg/'))} style={fill} /></AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${k}) translateX(${x}%)` }}><Img src={staticFile(s.file)} style={{ ...fill, objectFit: 'contain' }} /></AbsoluteFill>
      {s.chip && <Chip text={s.chip} e={eraOf(s.scene)} />}
      {s.label && <div style={{ position: 'absolute', left: 90, bottom: 110, fontFamily: sans, fontWeight: 700, fontSize: 54, color: '#fff', textShadow: '0 2px 16px rgba(0,0,0,0.85)' }}>{s.label}</div>}
    </AbsoluteFill>
  );
};
const Video = ({ s }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted style={fill} />
  </AbsoluteFill>
);

// ---------- entry template ----------
const Number_ = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[s.era]; const p = prog(f, 0, 15, expo); const drift = prog(f, 0, s.durF, sine);
  return (
    <AbsoluteFill style={{ background: E.bg, justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 538, height: 4, background: E.acc, opacity: 0.35, transform: `scaleX(${prog(f, 0, 20, expo)})` }} />
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 30, transform: `translateX(${(1 - p) * 260 - drift * 30}px)`, opacity: p }}>
        <div style={{ fontFamily: mono, fontSize: 40, letterSpacing: 10, color: E.mute }}>NO.</div>
        <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 380, lineHeight: 1, color: E.ink }}>{s.n}</div>
        <div style={{ fontFamily: mono, fontSize: 40, letterSpacing: 6, color: E.acc }}>/ 50</div>
      </div>
    </AbsoluteFill>
  );
};
const Panel = ({ src, label, d, e, delay, children }) => {
  const f = useCurrentFrame(); const p = prog(f, delay, delay + 16, expo); const k = prog(f, 0, d, sine);
  return (
    <div style={{ width: 790, height: 520, position: 'relative', overflow: 'hidden', background: '#222', opacity: p, transform: `translateY(${(1 - p) * 40}px)` }}>
      {src && <Img src={staticFile(src.replace('images/as2/', 'images/as2/bg/'))} style={fill} />}
      {src && <Img src={staticFile(src)} style={{ ...fill, position: 'absolute', left: 0, top: 0, objectFit: 'contain', transform: `scale(${1 + 0.04 * k})` }} />}
      {children}
      <div style={{ position: 'absolute', left: 18, top: 16, fontFamily: mono, fontWeight: 600, fontSize: 26, letterSpacing: 6, color: '#fff', background: 'rgba(0,0,0,0.55)', padding: '4px 14px', borderLeft: `5px solid ${ERA[e].acc}` }}>{label}</div>
    </div>
  );
};
const PanelText = ({ children, bg, color }) => (
  <AbsoluteFill style={{ background: bg, justifyContent: 'center', alignItems: 'center', flexDirection: 'column', gap: 18, fontFamily: sans, fontWeight: 700, fontSize: 44, color, textAlign: 'center', padding: 40 }}>{children}</AbsoluteFill>
);
const IdCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[s.era]; const d = s.durF;
  const tn = prog(f, 10, 28, p3); const tb = prog(f, 16, 34, p3); const div = prog(f, 4, 22, expo);
  const ap = prog(f, 14, 40, sine); const m = /^\d+$/.test(s.age) ? s.age : null;
  const ageTxt = ap >= 1 || !m ? s.age : s.age.replace(m, String(Math.round(Number(m) * ap)));
  return (
    <AbsoluteFill style={{ background: E.bg }}>
      <div style={{ position: 'absolute', left: 150, top: 80, display: 'flex', gap: 40 }}>
        <Panel src={s.then} label="THEN" d={d} e={s.era} delay={0}>
          {!s.then && <PanelText bg="#262626" color="#fff">{s.name}</PanelText>}
        </Panel>
        <div style={{ width: 4, height: 520 * div, background: E.acc }} />
        <Panel src={s.priv ? null : s.now} label="NOW" d={d} e={s.era} delay={6}>
          {s.priv && <PanelText bg="#1a1a1a" color="#fff"><Lock size={54} /><div>Living privately</div></PanelText>}
          {!s.priv && !s.now && <PanelText bg={E.acc} color="#fff">{s.badge}</PanelText>}
        </Panel>
      </div>
      <div style={{ position: 'absolute', left: 150, top: 640 }}>
        <Mask y={(1 - tn) * 100}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 96, lineHeight: 1.05, color: E.ink }}>{s.name}</div></Mask>
        <div style={{ height: 4, width: 520 * tn, background: E.acc, margin: '10px 0 18px' }} />
        <div style={{ display: 'flex', gap: 70, opacity: tb, transform: `translateY(${(1 - tb) * 20}px)` }}>
          <div><div style={{ fontFamily: mono, fontSize: 26, letterSpacing: 6, color: E.mute }}>BORN</div>
            <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 46, color: E.ink, maxWidth: 1150 }}>{s.born}</div></div>
          <div><div style={{ fontFamily: mono, fontSize: 26, letterSpacing: 6, color: E.mute }}>AGE NOW</div>
            <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 60, lineHeight: 1.05, color: E.acc, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' }}>{ageTxt}</div></div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
const Priv = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 16, p3); const k = prog(f, 0, s.durF, sine); const E = ERA[eraOf(s.scene)];
  return (<AbsoluteFill style={{ background: '#101010' }}>
    {s.photo && <AbsoluteFill style={{ opacity: 0.4, filter: 'grayscale(1)', transform: `scale(${1 + 0.04 * k})` }}><Img src={staticFile(s.photo)} style={{ ...fill, objectFit: 'contain' }} /></AbsoluteFill>}
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ opacity: p, marginBottom: 20 }}><Lock size={70} color={E.acc} /></div>
      <Mask y={(1 - p) * 100}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 92, color: '#fff' }}>NOW: living privately</div></Mask>
      <div style={{ fontFamily: mono, fontSize: 28, letterSpacing: 6, color: '#ddd', opacity: p, marginTop: 16 }}>{s.name.toUpperCase()}{s.photo ? ' · WORKING-YEARS PHOTO' : ''}</div>
    </AbsoluteFill>
  </AbsoluteFill>);
};
const NameCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[s.era || eraOf(s.scene)]; const p = prog(f, 0, 16, p3);
  return (<AbsoluteFill style={{ background: E.bg, justifyContent: 'center', alignItems: 'center' }}>
    <Mask y={(1 - p) * 100}><div style={{ fontFamily: sans, fontWeight: 800, fontSize: 130, color: E.ink }}>{s.name}</div></Mask>
    <div style={{ height: 5, width: 600 * p, background: E.acc, marginTop: 10 }} />
  </AbsoluteFill>);
};
const Hold = ({ s }) => {
  const E = ERA[eraOf(s.scene)]; const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${40 + 20 * prog(f, 0, s.durF)}% 50%, ${E.acc}55 0%, ${E.bg} 60%)` }} />;
};

// ---------- cards ----------
const EraCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[s.era]; const a = Math.min(prog(f, 0, 16, p3), 1 - prog(f, s.durF - 10, s.durF, Easing.in(Easing.quad)));
  return (<AbsoluteFill style={{ background: E.bg, justifyContent: 'center', alignItems: 'center' }}>
    <div style={{ opacity: a, textAlign: 'center', transform: `translateY(${(1 - prog(f, 0, 18, expo)) * 30}px)` }}>
      <div style={{ fontFamily: mono, fontSize: 32, letterSpacing: 12, color: E.acc }}>{s.title}</div>
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 120, color: E.ink, marginTop: 10 }}>{s.sub}</div>
      <div style={{ display: 'flex', gap: 18, justifyContent: 'center', marginTop: 50 }}>
        {[1, 2, 3, 4].map((k) => <div key={k} style={{ width: 160, height: 10, borderRadius: 5, background: k === s.era ? E.acc : 'rgba(255,255,255,0.18)', transform: `scaleX(${k === s.era ? prog(f, 6, 26, expo) : 1})` }} />)}
      </div>
    </div>
  </AbsoluteFill>);
};
const TextCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[eraOf(s.scene)]; const p = prog(f, 0, 16, p3); const k = prog(f, 0, s.durF, sine);
  return (<AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, ${E.acc}22 0%, ${E.bg} ${45 + 25 * k}%)`, justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    {s.top && <div style={{ fontFamily: mono, fontSize: 40, letterSpacing: 10, color: E.acc, opacity: p, marginBottom: 14 }}>{s.top.toUpperCase()}</div>}
    <Mask y={(1 - p) * 100}><div style={{ fontFamily: sans, fontWeight: 800, fontSize: s.big.length > 40 ? 80 : 100, lineHeight: 1.12, color: E.ink, maxWidth: 1550, transform: `scale(${1 + 0.02 * k})` }}>{s.big}</div></Mask>
    <div style={{ height: 5, width: 300 * p, background: E.acc, marginTop: 26 }} />
  </AbsoluteFill>);
};
const HEADS = { foglio: { date: 'NOVEMBER 26, 2026', h: 'Cicciolina, 75, announces she wants to run for mayor of Rome', src: 'As reported by Il Foglio and IBTimes' } };
const Head = ({ s }) => {
  const f = useCurrentFrame(); const H = HEADS[s.key]; const p = prog(f, 0, 18, expo); const k = prog(f, 0, s.durF, sine);
  return (<AbsoluteFill style={{ background: '#e9e4da', justifyContent: 'center', alignItems: 'center' }}>
    <div style={{ width: 1400, background: '#fbf9f4', padding: '60px 70px', boxShadow: '0 30px 70px rgba(0,0,0,0.25)', transform: `translateY(${(1 - p) * 80}px) rotate(${-1 + k * 0.6}deg) scale(${1 + 0.03 * k})`, opacity: p }}>
      <div style={{ fontFamily: mono, fontSize: 26, letterSpacing: 6, color: '#8a1c1c' }}>{H.date}</div>
      <div style={{ height: 2, background: '#222', margin: '16px 0 26px' }} />
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 78, lineHeight: 1.1, color: '#151515' }}>{H.h}</div>
      <div style={{ fontFamily: sans, fontSize: 28, color: '#555', marginTop: 28 }}>{H.src}</div>
    </div>
  </AbsoluteFill>);
};
const COUNTRIES = ['ITALY', 'FRANCE', 'GERMANY', 'JAPAN', 'BRAZIL', 'TAIWAN', 'SPAIN', 'HUNGARY', 'POLAND', 'NORWAY', 'COLOMBIA', 'U.K.'];
const MapCard = ({ s }) => {
  const f = useCurrentFrame(); const split = Math.floor(s.durF * 0.42); const a = prog(f, 0, 14, p3); const b = prog(f, split, split + 14, p3);
  return (<AbsoluteFill style={{ background: '#0f0e0d', justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    <div style={{ fontFamily: mono, fontWeight: 600, fontSize: 50, letterSpacing: 10, color: '#e6dccb', opacity: a * (1 - 0.3 * b) }}>PART ONE · MOSTLY AMERICAN</div>
    <Mask y={(1 - b) * 100}><div style={{ fontFamily: sans, fontWeight: 800, fontSize: 150, color: '#f4efe6', marginTop: 10 }}>PART TWO GOES GLOBAL</div></Mask>
    <div style={{ display: 'flex', flexWrap: 'wrap', gap: 14, justifyContent: 'center', maxWidth: 1500, marginTop: 40 }}>
      {COUNTRIES.map((c, i) => { const q = prog(f, split + 8 + i * 3, split + 20 + i * 3, backOut); return (
        <div key={c} style={{ fontFamily: mono, fontWeight: 600, fontSize: 28, letterSpacing: 4, color: '#fff', border: `2px solid ${ERA[1 + (i % 4)].acc}`, padding: '8px 18px', borderRadius: 30, opacity: Math.min(1, q), transform: `scale(${q})` }}>{c}</div>); })}
    </div>
  </AbsoluteFill>);
};
const Stat50 = ({ s }) => {
  const f = useCurrentFrame(); const n = Math.round(50 * prog(f, 2, 30, sine)); const r = prog(f, 20, 40, p3);
  return (<AbsoluteFill style={{ background: '#0f0e0d', justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 260, lineHeight: 1, color: '#f4efe6', fontVariantNumeric: 'tabular-nums' }}>{n}</div>
    <div style={{ fontFamily: mono, fontSize: 38, letterSpacing: 12, color: '#E8A840' }}>MORE WOMEN</div>
    <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 52, color: '#cfc6b8', marginTop: 30, opacity: r }}>oldest → youngest · then → now</div>
  </AbsoluteFill>);
};
const Center = ({ s, top, big, sub }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 16, p3); const k = prog(f, 0, s.durF, sine);
  return (<AbsoluteFill style={{ background: '#0f0e0d', justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    {top && <div style={{ fontFamily: mono, fontSize: 30, letterSpacing: 10, color: '#E8A840', opacity: p }}>{top}</div>}
    <Mask y={(1 - p) * 100}><div style={{ fontFamily: sans, fontWeight: 800, fontSize: 150, color: '#f4efe6', transform: `scale(${1 + 0.02 * k})` }}>{big}</div></Mask>
    {sub && <div style={{ fontFamily: sans, fontSize: 40, color: '#cfc6b8', marginTop: 14, opacity: prog(f, 10, 26, p3) }}>{sub}</div>}
  </AbsoluteFill>);
};
const Counter = ({ s }) => {
  const f = useCurrentFrame(); const v = 13000000 * Math.pow(prog(f, 6, Math.min(s.durF - 20, 150), sine), 1.4); const E = ERA[3];
  return (<AbsoluteFill style={{ background: E.bg, justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    <div style={{ fontFamily: mono, fontSize: 34, letterSpacing: 10, color: E.mute }}>WEIBO FOLLOWERS · 2010 → 2012</div>
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 220, color: E.ink, fontVariantNumeric: 'tabular-nums' }}>{Math.round(v).toLocaleString('en-US')}{v >= 12999999 ? '+' : ''}</div>
    <div style={{ height: 8, width: 1000, background: 'rgba(255,255,255,0.15)', borderRadius: 4 }}><div style={{ height: 8, width: 1000 * (v / 13000000), background: E.acc, borderRadius: 4 }} /></div>
  </AbsoluteFill>);
};
const Grid100 = ({ s }) => {
  const f = useCurrentFrame(); const files = s.files || []; const cols = 20, w = 1840 / cols, h = 980 / 5; const step = Math.max(1, Math.floor((s.durF * 0.6) / 100));
  return (<AbsoluteFill style={{ background: '#0f0e0d' }}>
    {files.map((src, i) => { const p = prog(f, i * step, i * step + 8, p3); const e = i < 50 ? 0 : eraOf(2 + (i - 50)); return (
      <div key={i} style={{ position: 'absolute', left: 40 + (i % cols) * w, top: 50 + Math.floor(i / cols) * h, width: w - 6, height: h - 6, overflow: 'hidden', opacity: p, transform: `scale(${0.9 + 0.1 * p})`, background: '#262626', borderBottom: `4px solid ${i < 50 ? '#a59c8f' : ERA[e].acc}` }}>
        {src ? <Img src={staticFile(src)} style={{ ...fill, objectPosition: '50% 25%' }} /> : <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}><Lock size={30} color="#888" /></AbsoluteFill>}
      </div>); })}
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 120, background: 'linear-gradient(transparent, rgba(0,0,0,0.85))' }} />
    <div style={{ position: 'absolute', right: 60, bottom: 30, fontFamily: sans, fontWeight: 800, fontSize: 60, color: '#fff', opacity: prog(f, s.durF * 0.5, s.durF * 0.5 + 15, p3) }}>100 WOMEN</div>
  </AbsoluteFill>);
};
const EndScreen = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 18, p3);
  return (<AbsoluteFill style={{ background: '#0f0e0d' }}>
    <div style={{ position: 'absolute', left: 150, top: 300, width: 760, height: 428, border: '4px solid #E8A840', borderRadius: 14, opacity: p, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ fontFamily: mono, fontSize: 34, letterSpacing: 8, color: '#E8A840' }}>WATCH PART ONE</div></div>
    <div style={{ position: 'absolute', right: 230, top: 364, width: 300, height: 300, borderRadius: 150, border: '4px solid #f4efe6', opacity: prog(f, 10, 28, p3), display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ fontFamily: mono, fontSize: 28, letterSpacing: 6, color: '#f4efe6' }}>SUBSCRIBE</div></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 120, textAlign: 'center', fontFamily: sans, fontWeight: 800, fontSize: 72, color: '#f4efe6', opacity: p }}>SENPAI</div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 820, textAlign: 'center', fontFamily: sans, fontSize: 40, color: '#cfc6b8', opacity: prog(f, 20, 40, p3) }}>See you in the next one.</div>
  </AbsoluteFill>);
};
const Gfx = ({ s }) => {
  switch (s.g) {
    case 'number': return <Number_ s={s} />;
    case 'idcard': return <IdCard s={s} />;
    case 'era': return <EraCard s={s} />;
    case 'priv': return <Priv s={s} />;
    case 'namecard': return <NameCard s={s} />;
    case 'text': return <TextCard s={s} />;
    case 'head': return <Head s={s} />;
    case 'map': return <MapCard s={s} />;
    case 'stat50': return <Stat50 s={s} />;
    case 'senpai': return <Center s={s} top="I'M AMUSE" big="SENPAI" />;
    case 'counter': return <Counter s={s} />;
    case 'grid100': return <Grid100 s={s} />;
    case 'endscreen': return <EndScreen s={s} />;
    case 'hold': return <Hold s={s} />;
    default: return <AbsoluteFill style={{ background: '#000' }} />;
  }
};
const Body = ({ s }) => (s.kind === 'photo' ? <Photo s={s} /> : s.kind === 'video' ? <Video s={s} /> : <Gfx s={s} />);
const Enter = ({ kind, children }) => {
  const f = useCurrentFrame();
  if (kind === 'push') { const p = prog(f, 0, 14, expo); return <AbsoluteFill style={{ transform: `translateX(${(1 - p) * 100}%)` }}>{children}</AbsoluteFill>; }
  if (kind === 'wipe') { const p = prog(f, 0, 14, p3); return <AbsoluteFill style={{ clipPath: `inset(0 ${(1 - p) * 100}% 0 0)` }}>{children}</AbsoluteFill>; }
  if (kind === 'dissolve') return <AbsoluteFill style={{ opacity: prog(f, 0, 12, sine) }}>{children}</AbsoluteFill>;
  return children;
};

// ---------- overlays ----------
const shadow = '0 2px 16px rgba(0,0,0,0.85)';
const Badge = ({ o }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 14, backOut); const out = 1 - prog(f, o.durF - 8, o.durF, Easing.in(Easing.quad));
  return (<div style={{ position: 'absolute', right: 90, bottom: 110, opacity: out, transform: `scale(${p})`, transformOrigin: 'right bottom', display: 'flex', alignItems: 'center', gap: 16,
    fontFamily: sans, fontWeight: 800, fontSize: 44, color: '#fff', background: ERA[o.era].acc, padding: '14px 30px', borderRadius: 50, boxShadow: '0 8px 24px rgba(0,0,0,0.35)' }}>
    <span style={{ fontFamily: mono, fontWeight: 600, fontSize: 28, letterSpacing: 4, opacity: 0.85 }}>NOW</span>{o.text}</div>);
};
const Src = ({ o }) => {
  const f = useCurrentFrame(); const y = interpolate(f, [0, 12, o.durF - 9, o.durF], [110, 0, 0, -110], { ...clamp, easing: p3 });
  return <div style={{ position: 'absolute', left: 90, bottom: 40 }}><Mask y={y}><div style={{ fontFamily: sans, fontSize: 22, color: '#fff', opacity: 0.9, textShadow: shadow, background: 'rgba(0,0,0,0.35)', padding: '2px 10px' }}>{`Source: ${o.text}`}</div></Mask></div>;
};
const Overlay = ({ o }) => (o.kind === 'badge' ? <Badge o={o} /> : o.kind === 'src' ? <Src o={o} /> : null);
const Progress = ({ progress, totalF }) => {
  const f = useCurrentFrame(); let n = 0; for (const p of progress) if (f >= p.startF) n = p.n;
  if (!n) return null;
  const acc = ERA[n <= 10 ? 1 : n <= 24 ? 2 : n <= 39 ? 3 : 4].acc;
  return (<div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 8, background: 'rgba(0,0,0,0.25)' }}>
    <div style={{ height: 8, width: `${(f / totalF) * 100}%`, background: acc }} />
    <div style={{ position: 'absolute', right: 20, top: 14, fontFamily: mono, fontWeight: 600, fontSize: 22, color: '#fff', textShadow: shadow }}>{n} / 50</div>
  </div>);
};

export const AdultStarsPart2 = ({ slots = [], overlays = [], progress = [], totalF = 1, audio }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    {slots.map((s) => (
      <Sequence key={s.id} from={s.startF} durationInFrames={s.durF} premountFor={30} name={`${s.id} ${s.kind} ${s.g || ''} sc${s.scene}`}>
        <Enter kind={s.trans}><Body s={s} /></Enter>
      </Sequence>
    ))}
    {overlays.map((o, i) => (<Sequence key={'o' + i} from={o.startF} durationInFrames={o.durF} premountFor={15} name={`${o.kind}: ${o.text || ''}`}><Overlay o={o} /></Sequence>))}
    <Progress progress={progress} totalF={totalF} />
    {audio && <Audio src={staticFile(audio)} />}
  </AbsoluteFill>
);
