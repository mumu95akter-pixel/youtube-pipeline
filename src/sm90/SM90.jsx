import React from 'react';
import { AbsoluteFill, Audio, Easing, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { sans, serif, mono, prog, p3, expo, sine, clamp, backOut } from '../jl/kit.jsx';

// 50 Forgotten 90s Supermodels: Where Are They Now? — SENPAI. Clean editorial motion, magazine-cover type (Playfair numerals/names,
// Inter body, Plex Mono labels). No zoom punches, no glitch: gentle Ken Burns (1.00-1.05) only. Archive clips keep their own look.
// Era accents from the brief: champagne gold, magazine red, silver-blue, electric teal. Grain + vignette over everything (R5).
const ERA = {
  0: { bg: '#0f0e0c', ink: '#f6f1e7', acc: '#D8B26E', mute: '#a89f90' },
  1: { bg: '#14110c', ink: '#f7efdf', acc: '#D8B26E', mute: '#b3a27f' },
  2: { bg: '#170c0d', ink: '#fbeceb', acc: '#C8323C', mute: '#b48d8f' },
  3: { bg: '#0d1118', ink: '#eef3fa', acc: '#8FA9C8', mute: '#8e9bb0' },
  4: { bg: '#081413', ink: '#e8f8f6', acc: '#1FB5A8', mute: '#86aaa6' },
};
const eraOf = (sc) => (sc >= 2 && sc <= 13 ? 1 : sc >= 14 && sc <= 25 ? 2 : sc >= 26 && sc <= 40 ? 3 : sc >= 41 && sc <= 51 ? 4 : 0);
const fill = { width: '100%', height: '100%', objectFit: 'cover' };
const bgOf = (f) => f.replace('images/sm90/', 'images/sm90/bg/');
const KB = { in: (p) => [1 + 0.05 * p, 0], out: (p) => [1.05 - 0.05 * p, 0], panL: (p) => [1.05, 1.5 - 3 * p], panR: (p) => [1.05, -1.5 + 3 * p] };
const Mask = ({ y, children, style }) => <div style={{ overflow: 'hidden', paddingBottom: 6, ...style }}><div style={{ transform: `translateY(${y}%)` }}>{children}</div></div>;
const Lock = ({ size = 40, color = '#fff' }) => (
  <svg width={size} height={size * 1.2} viewBox="0 0 40 48"><path d="M10 20v-6a10 10 0 0 1 20 0v6" fill="none" stroke={color} strokeWidth="5" /><rect x="3" y="20" width="34" height="26" rx="5" fill={color} /></svg>
);
const shadow = '0 2px 16px rgba(0,0,0,0.85)';

// ---------- media ----------
const Photo = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, s.durF, sine); const [k, x] = (KB[s.move] || KB.in)(p); const E = ERA[eraOf(s.scene)];
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <AbsoluteFill><Img src={staticFile(bgOf(s.file))} style={fill} /></AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${k}) translateX(${x}%)` }}><Img src={staticFile(s.file)} style={{ ...fill, objectFit: 'contain' }} /></AbsoluteFill>
      {s.chip && <div style={{ position: 'absolute', right: 80, top: 64, fontFamily: mono, fontWeight: 600, fontSize: 28, letterSpacing: 6, color: '#fff',
        background: 'rgba(10,10,10,0.55)', padding: '6px 18px', borderRight: `6px solid ${E.acc}` }}>{s.chip}</div>}
      {s.label && <div style={{ position: 'absolute', left: 90, bottom: 110, fontFamily: serif, fontWeight: 700, fontSize: 60, color: '#fff', textShadow: shadow }}>{s.label}</div>}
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
  const f = useCurrentFrame(); const E = ERA[s.era]; const p = prog(f, 0, 15, expo); const drift = prog(f, 0, Math.max(s.durF, 60), sine);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 55%, ${E.acc}33 0%, ${E.bg} 62%)`, justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 560, height: 3, background: E.acc, opacity: 0.4, transform: `scaleX(${prog(f, 0, 20, expo)})` }} />
      <div style={{ display: 'flex', alignItems: 'baseline', gap: 30, transform: `translateX(${(1 - p) * 300 - drift * 24}px)`, opacity: p }}>
        <div style={{ fontFamily: mono, fontSize: 40, letterSpacing: 10, color: E.mute }}>NO.</div>
        <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 400, lineHeight: 1, color: E.ink }}>{s.n}</div>
        <div style={{ fontFamily: mono, fontSize: 40, letterSpacing: 6, color: E.acc }}>/ 50</div>
      </div>
    </AbsoluteFill>
  );
};
const Panel = ({ src, label, d, e, delay, children }) => {
  const f = useCurrentFrame(); const p = prog(f, delay, delay + 16, expo); const k = prog(f, 0, d, sine);
  return (
    <div style={{ width: 790, height: 520, position: 'relative', overflow: 'hidden', background: '#222', opacity: p, transform: `translateY(${(1 - p) * 40}px)` }}>
      {src && <Img src={staticFile(bgOf(src))} style={fill} />}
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
  const ageTxt = ap >= 1 || !m ? s.age : String(Math.round(Number(m) * ap));
  return (
    <AbsoluteFill style={{ background: E.bg }}>
      <div style={{ position: 'absolute', left: 150, top: 80, display: 'flex', gap: 40 }}>
        <Panel src={s.then} label="THEN" d={d} e={s.era} delay={0}>
          {!s.then && <PanelText bg="#262626" color="#fff"><div style={{ fontFamily: serif, fontSize: 64 }}>{s.name}</div></PanelText>}
        </Panel>
        <div style={{ width: 4, height: 520 * div, background: E.acc }} />
        <Panel src={s.priv ? null : s.now} label="NOW" d={d} e={s.era} delay={6}>
          {s.priv && <PanelText bg="#1a1a1a" color="#fff"><Lock size={54} color={E.acc} /><div>NOW: living privately</div></PanelText>}
          {!s.priv && !s.now && <PanelText bg={E.acc} color="#fff">{s.badge}</PanelText>}
        </Panel>
      </div>
      <div style={{ position: 'absolute', left: 150, top: 630 }}>
        <Mask y={(1 - tn) * 100}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 104, lineHeight: 1.05, color: E.ink }}>{s.name}</div></Mask>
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
    {s.photo && <AbsoluteFill style={{ opacity: 0.35, filter: 'grayscale(1)', transform: `scale(${1 + 0.04 * k})` }}><Img src={staticFile(s.photo)} style={{ ...fill, objectFit: 'contain' }} /></AbsoluteFill>}
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ opacity: p, marginBottom: 20 }}><Lock size={70} color={E.acc} /></div>
      <Mask y={(1 - p) * 100}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 92, color: '#fff' }}>NOW: living privately</div></Mask>
      <div style={{ fontFamily: mono, fontSize: 28, letterSpacing: 6, color: '#ddd', opacity: p, marginTop: 16 }}>{s.name.toUpperCase()}{s.photo ? ' · NINETIES PHOTO' : ''}</div>
    </AbsoluteFill>
  </AbsoluteFill>);
};
const NameCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[s.era || eraOf(s.scene)]; const p = prog(f, 0, 16, p3);
  return (<AbsoluteFill style={{ background: E.bg, justifyContent: 'center', alignItems: 'center' }}>
    <Mask y={(1 - p) * 100}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 130, color: E.ink }}>{s.name}</div></Mask>
    <div style={{ height: 5, width: 600 * p, background: E.acc, marginTop: 10 }} />
  </AbsoluteFill>);
};
const Hold = ({ s }) => {
  const E = ERA[eraOf(s.scene)]; const f = useCurrentFrame();
  return <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${40 + 20 * prog(f, 0, s.durF)}% 50%, ${E.acc}55 0%, ${E.bg} 60%)` }} />;
};

// ---------- cards ----------
const EraCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[s.era]; const a = Math.min(prog(f, 0, 14, p3), 1 - prog(f, s.durF - 8, s.durF, Easing.in(Easing.quad)));
  const t = s.teaseF != null ? prog(f, s.teaseF, s.teaseF + 16, p3) : 0;
  return (<AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, ${E.acc}26 0%, ${E.bg} 65%)`, justifyContent: 'center', alignItems: 'center' }}>
    <div style={{ opacity: a, textAlign: 'center', transform: `translateY(${(1 - prog(f, 0, 18, expo)) * 30 - t * 170}px)` }}>
      <div style={{ fontFamily: mono, fontSize: 36, letterSpacing: 14, color: E.acc }}>{s.title}</div>
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 128, color: E.ink, marginTop: 6 }}>{s.sub}</div>
      <div style={{ display: 'flex', gap: 18, justifyContent: 'center', marginTop: 40 }}>
        {[1, 2, 3, 4].map((k) => <div key={k} style={{ width: 160, height: 8, borderRadius: 4, background: k === s.era ? E.acc : 'rgba(255,255,255,0.18)', transform: `scaleX(${k === s.era ? prog(f, 6, 26, expo) : 1})` }} />)}
      </div>
    </div>
    {s.tile && t > 0 && (
      <div style={{ position: 'absolute', top: 640, left: '50%', marginLeft: -150, width: 300, height: 340, overflow: 'hidden', borderRadius: 10, opacity: t * a,
        transform: `translateY(${(1 - t) * 40}px)`, border: `3px solid ${E.acc}`, background: '#000' }}>
        <Img src={staticFile(s.tile)} style={{ ...fill, objectPosition: '50% 25%', filter: 'blur(14px) brightness(0.5) contrast(1.6) grayscale(1)', transform: 'scale(1.15)' }} />
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', fontFamily: serif, fontWeight: 700, fontSize: 150, color: E.acc }}>?</AbsoluteFill>
      </div>)}
  </AbsoluteFill>);
};
const TextCard = ({ s }) => {
  const f = useCurrentFrame(); const E = ERA[eraOf(s.scene)]; const p = prog(f, 0, 16, p3); const k = prog(f, 0, s.durF, sine);
  const big = s.big || ''; const fs = big.length > 48 ? 72 : big.length > 28 ? 88 : 110;
  return (<AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, ${E.acc}22 0%, ${E.bg} ${45 + 25 * k}%)`, justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    {s.top && <div style={{ fontFamily: mono, fontSize: 38, letterSpacing: 10, color: E.acc, opacity: p, marginBottom: 14 }}>{s.top.toUpperCase()}</div>}
    <Mask y={(1 - p) * 100}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: fs, lineHeight: 1.12, color: E.ink, maxWidth: 1600, transform: `scale(${1 + 0.02 * k})` }}>{big}</div></Mask>
    <div style={{ height: 4, width: 300 * p, background: E.acc, marginTop: 26 }} />
    {s.small && <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 36, color: E.mute, marginTop: 22, opacity: prog(f, 10, 26, p3) }}>{s.small}</div>}
  </AbsoluteFill>);
};
const SIX = ['Naomi', 'Cindy', 'Claudia', 'Linda', 'Christy', 'Kate'];
const BigSix = ({ s }) => {
  const f = useCurrentFrame(); const strike = (s.anchor || '').startsWith('this video'); const E = ERA[0];
  return (<AbsoluteFill style={{ background: E.bg, justifyContent: 'center', alignItems: 'center' }}>
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', gap: '10px 60px', maxWidth: 1500, position: 'relative' }}>
      {SIX.map((n, i) => { const q = strike ? 1 : prog(f, i * 6, i * 6 + 14, p3); return (
        <div key={n} style={{ fontFamily: serif, fontWeight: 700, fontSize: 130, color: strike ? '#5a5650' : E.ink, opacity: q, transform: `translateY(${(1 - q) * 30}px)` }}>{n}</div>); })}
      {strike && <div style={{ position: 'absolute', left: -40, right: -40, top: '50%', height: 12, background: '#C8323C', transform: `scaleX(${prog(f, 0, 14, expo)})`, transformOrigin: 'left' }} />}
    </div>
    {strike && <div style={{ position: 'absolute', bottom: 150, fontFamily: mono, fontWeight: 600, fontSize: 60, letterSpacing: 18, color: '#C8323C', opacity: prog(f, 10, 24, p3) }}>NOT THEM</div>}
  </AbsoluteFill>);
};
const Faces = ({ s }) => {
  const f = useCurrentFrame(); const files = s.files || []; const cols = 6, w = 290, h = 362;
  return (<AbsoluteFill style={{ background: ERA[0].bg }}>
    {files.map((src, i) => { const p = prog(f, i * 3, i * 3 + 12, backOut); return (
      <div key={i} style={{ position: 'absolute', left: 60 + (i % cols) * (w + 10), top: 160 + Math.floor(i / cols) * (h + 14), width: w, height: h, overflow: 'hidden', borderRadius: 6,
        opacity: Math.min(1, p), transform: `scale(${0.85 + 0.15 * p})`, borderBottom: `5px solid ${ERA[eraOf([3, 16, 2, 34, 51, 5, 43, 48, 7, 8, 24, 50][i])].acc}` }}>
        <Img src={staticFile(src)} style={fill} /></div>); })}
    <div style={{ position: 'absolute', left: 0, right: 0, top: 48, textAlign: 'center', fontFamily: serif, fontWeight: 700, fontSize: 80, color: ERA[0].ink, opacity: prog(f, 6, 22, p3) }}>The other fifty</div>
  </AbsoluteFill>);
};
const Grid50 = ({ s }) => {
  const f = useCurrentFrame(); const files = s.files || []; const cols = 10, w = 184, h = 196; const step = Math.max(1, Math.floor((s.durF * 0.55) / 50));
  return (<AbsoluteFill style={{ background: ERA[0].bg }}>
    {files.map((src, i) => { const p = prog(f, i * step, i * step + 8, p3); return (
      <div key={i} style={{ position: 'absolute', left: 40 + (i % cols) * w, top: 40 + Math.floor(i / cols) * h, width: w - 8, height: h - 8, overflow: 'hidden', opacity: p,
        transform: `scale(${0.9 + 0.1 * p})`, background: '#262626', borderBottom: `4px solid ${ERA[eraOf(i + 2)].acc}` }}>
        <Img src={staticFile(src)} style={{ ...fill, objectPosition: '50% 25%' }} /></div>); })}
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 0, height: 140, background: 'linear-gradient(transparent, rgba(0,0,0,0.85))' }} />
    <div style={{ position: 'absolute', right: 60, bottom: 26, fontFamily: serif, fontWeight: 700, fontSize: 64, color: '#fff', opacity: prog(f, s.durF * 0.5, s.durF * 0.5 + 15, p3) }}>Fifty faces</div>
  </AbsoluteFill>);
};
const Senpai = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 16, p3); const k = prog(f, 0, s.durF, sine);
  return (<AbsoluteFill style={{ background: ERA[0].bg, justifyContent: 'center', alignItems: 'center', textAlign: 'center' }}>
    <div style={{ fontFamily: mono, fontSize: 32, letterSpacing: 12, color: ERA[0].acc, opacity: p }}>I'M AMUSE</div>
    <Mask y={(1 - p) * 100}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 170, color: ERA[0].ink, transform: `scale(${1 + 0.02 * k})` }}>SENPAI</div></Mask>
  </AbsoluteFill>);
};
const EndScreen = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 18, p3); const E = ERA[0];
  return (<AbsoluteFill style={{ background: E.bg }}>
    <div style={{ position: 'absolute', left: 150, top: 300, width: 760, height: 428, border: `4px solid ${E.acc}`, borderRadius: 14, opacity: p, display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ fontFamily: mono, fontSize: 34, letterSpacing: 8, color: E.acc }}>WATCH NEXT</div></div>
    <div style={{ position: 'absolute', right: 230, top: 364, width: 300, height: 300, borderRadius: 150, border: `4px solid ${E.ink}`, opacity: prog(f, 10, 28, p3), display: 'flex', justifyContent: 'center', alignItems: 'center' }}>
      <div style={{ fontFamily: mono, fontSize: 28, letterSpacing: 6, color: E.ink }}>SUBSCRIBE</div></div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 110, textAlign: 'center', fontFamily: serif, fontWeight: 700, fontSize: 84, color: E.ink, opacity: p }}>SENPAI</div>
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
    case 'bigsix': return <BigSix s={s} />;
    case 'faces': return <Faces s={s} />;
    case 'grid50': return <Grid50 s={s} />;
    case 'senpai': return <Senpai s={s} />;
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
const Badge = ({ o }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, 14, backOut); const out = 1 - prog(f, o.durF - 8, o.durF, Easing.in(Easing.quad));
  return (<div style={{ position: 'absolute', right: 90, bottom: 110, opacity: out, transform: `scale(${p})`, transformOrigin: 'right bottom', display: 'flex', alignItems: 'center', gap: 16,
    fontFamily: sans, fontWeight: 800, fontSize: 44, color: '#fff', background: ERA[o.era].acc, padding: '14px 30px', borderRadius: 50, boxShadow: '0 8px 24px rgba(0,0,0,0.35)' }}>
    <span style={{ fontFamily: mono, fontWeight: 600, fontSize: 28, letterSpacing: 4, opacity: 0.85 }}>NOW</span>{o.text}</div>);
};
const Label = ({ o }) => {
  const f = useCurrentFrame(); const y = interpolate(f, slideIn(o.durF), [110, 0, 0, -110], { ...clamp, easing: p3 });
  return <div style={{ position: 'absolute', left: 70, top: 46 }}><Mask y={y}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 34, color: '#fff', textShadow: shadow,
    background: 'rgba(10,10,10,0.5)', padding: '6px 18px', borderLeft: `6px solid ${ERA[o.era].acc}` }}>{o.text}</div></Mask></div>;
};
// in/out keyframes that stay strictly increasing for any overlay length (a 21-frame src crashed run 48954015355)
const slideIn = (d) => { const a = Math.min(12, Math.floor(d / 2)); const b = Math.max(a + 1, d - 9); return [0, a, b, Math.max(b + 1, d)]; };
const Src = ({ o }) => {
  const f = useCurrentFrame(); const y = interpolate(f, slideIn(o.durF), [110, 0, 0, -110], { ...clamp, easing: p3 });
  return <div style={{ position: 'absolute', left: 90, bottom: 40 }}><Mask y={y}><div style={{ fontFamily: sans, fontSize: 22, color: '#fff', opacity: 0.9, textShadow: shadow, background: 'rgba(0,0,0,0.35)', padding: '2px 10px' }}>{`Source: ${o.text}`}</div></Mask></div>;
};
const Overlay = ({ o }) => (o.kind === 'badge' ? <Badge o={o} /> : o.kind === 'label' ? <Label o={o} /> : o.kind === 'src' ? <Src o={o} /> : null);
const Progress = ({ progress, totalF }) => {
  const f = useCurrentFrame(); let n = 0; for (const p of progress) if (f >= p.startF) n = p.n;
  if (!n) return null;
  const acc = ERA[eraOf(n + 1)].acc;
  return (<div style={{ position: 'absolute', left: 0, right: 0, top: 0, height: 6, background: 'rgba(0,0,0,0.3)' }}>
    <div style={{ height: 6, width: `${(n / 50) * 100}%`, background: acc }} />
    <div style={{ position: 'absolute', right: 22, top: 14, fontFamily: mono, fontWeight: 600, fontSize: 24, color: '#fff', textShadow: shadow }}>{n} / 50</div>
  </div>);
};
// R5: subtle film grain (4 pre-made noise tiles, cycled) + soft vignette. Cheap: no per-pixel work in the browser.
const Finish = () => {
  const f = useCurrentFrame(); const i = f % 4; const ox = (f * 137) % 512, oy = (f * 251) % 512;
  return (<>
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.38) 100%)', pointerEvents: 'none' }} />
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile(`images/sm90/fx/grain_${i}.png`)})`, backgroundPosition: `${ox}px ${oy}px`, backgroundRepeat: 'repeat', mixBlendMode: 'overlay', opacity: 0.55, pointerEvents: 'none' }} />
  </>);
};

export const Supermodels90s = ({ slots = [], overlays = [], progress = [], totalF = 1, audio }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    {slots.map((s) => (
      <Sequence key={s.id} from={s.startF} durationInFrames={s.durF} premountFor={30} name={`${s.id} ${s.kind} ${s.g || ''} sc${s.scene}`}>
        <Enter kind={s.trans}><Body s={s} /></Enter>
      </Sequence>
    ))}
    <Finish />
    {overlays.map((o, i) => (<Sequence key={'o' + i} from={o.startF} durationInFrames={o.durF} premountFor={15} name={`${o.kind}: ${o.text || ''}`}><Overlay o={o} /></Sequence>))}
    <Progress progress={progress} totalF={totalF} />
    {audio && <Audio src={staticFile(audio)} />}
  </AbsoluteFill>
);
