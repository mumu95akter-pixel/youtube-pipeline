// Live text cards and light graphics (one component per card kind in renders/allison-mack.json).
// Text only for people we must not show (S2: Nicole, Jay); no brand/symbol drawings (S3); no "sex cult" text (S7).
import React from 'react';
import { AbsoluteFill, interpolate, useCurrentFrame } from 'remotion';
import { sans, serif, mono, INK, MUTE, ACC, LINE, prog, p3, p2in, back, sine, expo, clamp, env, maskY, Ground, Drift, Center, Rule, Label, Acc, Words, syncTimes } from './kit.jsx';

const W = 1920, H = 1080;
const out = (f, durF) => 1 - prog(f, durF - 9, durF, p2in);
// per-line cue times -> per-token times for <Words>
const lineTimes = (text, cueF, spread = 2) => { const t = []; text.split('|').forEach((ln, li) => ln.split(/\s+/).filter(Boolean).forEach((_, k) => t.push((cueF[li] ?? cueF[cueF.length - 1] ?? 0) + k * spread))); return t; };
const Src = ({ text, f, at = 14, style }) => text ? <div style={{ display: 'flex', alignItems: 'center', gap: 18, opacity: prog(f, at, at + 14, p3), ...style }}>
  <Rule w={60 * prog(f, at, at + 16, expo)} /><div style={{ fontFamily: mono, fontSize: 24, letterSpacing: 2.5, color: MUTE }}>{text}</div></div> : null;

const Statement = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const size = p.size || (p.text.length > 40 ? 76 : 96);
  const times = p.cueF ? lineTimes(p.text, p.cueF) : p.fast ? null : syncTimes(p.text, p.spoken);
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.02}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 30 }}>
    {p.label && <div style={{ opacity: env(f, s.durF) }}><Label size={26}>{p.label}</Label></div>}
    <Words text={p.text} size={size} durF={s.durF} timesF={times} stagger={p.fast ? 0.03 : 0.07} />
    <Rule w={140 * prog(f, 6, 26, expo) * out(f, s.durF)} />
  </div></Center></Drift></Ground>);
};

const Quote = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const L = p.text.replace(/\*/g, '').length;
  const size = L > 90 ? 60 : L > 55 ? 70 : 84; const coda = p.codaF != null;
  const shift = coda ? -50 * prog(f, p.codaF - 4, p.codaF + 14, p3) : 0;
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.02}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'flex-start', maxWidth: 1440, transform: `translateY(${shift}px)` }}>
    <div style={{ fontFamily: serif, fontSize: 200, lineHeight: 0.6, color: ACC, height: 90, opacity: env(f, s.durF) }}>“</div>
    <Words text={p.text} size={size} family={serif} italic weight={400} durF={s.durF} timesF={syncTimes(p.text, p.spoken)} stagger={0.05} maxWidth={1440} align="left" />
    <Src text={p.src} f={f} at={10} style={{ marginTop: 34, opacity: Math.min(prog(f, 10, 24, p3), out(f, s.durF)) }} />
    {coda && <div style={{ marginTop: 50, fontFamily: sans, fontWeight: 600, fontSize: 52, color: INK, opacity: prog(f, p.codaF, p.codaF + 14, p3) * out(f, s.durF) }}>{p.coda}</div>}
  </div></Center></Drift></Ground>);
};

const DateCard = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const y = maskY(f, s.durF);
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
    {p.label && <div style={{ overflow: 'hidden' }}><div style={{ transform: `translateY(${y}%)` }}><Label size={28}>{p.label}</Label></div></div>}
    <div style={{ overflow: 'hidden', paddingBottom: 8, marginTop: 18 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 800, fontSize: 120, color: INK, letterSpacing: -1, fontVariantNumeric: 'tabular-nums' }}>{p.text}</div></div>
    <Rule w={260 * prog(f, 6, 26, expo) * out(f, s.durF)} style={{ marginTop: 10 }} /></div></Center></Ground>);
};

const Note = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const a = env(f, s.durF);
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 26, maxWidth: 1400, textAlign: 'center' }}>
    {p.label && <div style={{ opacity: a }}><Label size={26}>{p.label}</Label></div>}
    <Words text={p.text} size={p.text.length > 50 ? 60 : 72} weight={600} durF={s.durF} timesF={syncTimes(p.text, p.spoken)} stagger={0.04} maxWidth={1400} />
    <Rule w={110 * prog(f, 6, 24, expo) * out(f, s.durF)} /></div></Center></Ground>);
};

const List = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF); const n = p.cues.length;
  const size = n > 3 ? 58 : 66;
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.015}><AbsoluteFill style={{ justifyContent: 'center', paddingLeft: 230, paddingRight: 200 }}>
    <div style={{ opacity: prog(f, 0, 12, p3) * o }}><Label size={28}>{p.label}</Label></div>
    <Rule w={120 * prog(f, 4, 22, expo) * o} style={{ margin: '18px 0 34px' }} />
    {p.cues.map(([t, at], i) => { const st = p.all_at_once ? 6 + i * 4 : Math.max(2, at - 3); const k = prog(f, st, st + 14, p3);
      return <div key={i} style={{ display: 'flex', alignItems: 'baseline', gap: 26, marginBottom: 22, opacity: k * o, transform: `translateY(${(1 - k) * 24}px)` }}>
        <div style={{ width: 22, height: 2, background: ACC, transform: 'translateY(-14px)' }} />
        <div style={{ fontFamily: sans, fontWeight: 600, fontSize: size, color: INK, lineHeight: 1.18 }}><Acc text={t} /></div></div>; })}
    <Src text={p.src} f={f} at={16} style={{ marginTop: 26, opacity: Math.min(prog(f, 16, 30, p3), o) }} />
  </AbsoluteFill></Drift></Ground>);
};

const Letter = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF); const a = prog(f, 0, 14, p3) * o;
  return (<Ground durF={s.durF}><Center><div style={{ width: 1380, padding: '70px 90px', border: `1px solid ${LINE}`, background: 'rgba(243,241,236,0.035)', opacity: a, transform: `translateY(${(1 - prog(f, 0, 16, p3)) * 30}px) scale(${1 + 0.015 * prog(f, 0, s.durF, (x) => x)})` }}>
    <Label size={24}>{p.label}</Label><Rule w={90 * prog(f, 4, 22, expo)} style={{ margin: '16px 0 40px' }} />
    {p.cues.map(([t, at], i) => { const st = Math.max(4, at - 3); const k = prog(f, st, st + 16, p3); const q = t.startsWith('“');
      return <div key={i} style={{ fontFamily: q ? serif : sans, fontStyle: q ? 'italic' : 'normal', fontWeight: q ? 400 : 500, fontSize: q ? 58 : 50, color: INK, lineHeight: 1.25, marginBottom: 30, opacity: k, transform: `translateY(${(1 - k) * 20}px)` }}>{t}</div>; })}
    <div style={{ fontFamily: mono, fontSize: 20, letterSpacing: 2, color: MUTE, marginTop: 10, opacity: prog(f, 20, 34, p3) }}>paraphrased, except the words in quotation marks</div>
  </div></Center></Ground>);
};

const Witness = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const y = maskY(f, s.durF);
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.02}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 22 }}>
    <div style={{ opacity: env(f, s.durF) }}><Label size={26}>{p.label}</Label></div>
    <div style={{ overflow: 'hidden', paddingBottom: 12 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: serif, fontStyle: 'italic', fontSize: 150, color: INK }}>{p.name}</div></div>
    <Rule w={160 * prog(f, 8, 28, expo) * out(f, s.durF)} />
    <Src text={p.src} f={f} at={18} style={{ opacity: Math.min(prog(f, 18, 32, p3), out(f, s.durF)) }} /></div></Center></Drift></Ground>);
};

const Headline = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF);
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.025}><Center><div style={{ width: 1440 }}>
    <div style={{ opacity: prog(f, 0, 12, p3) * o }}><Label size={24}>headline</Label></div>
    <Rule w={1440 * prog(f, 2, 26, expo) * o} color={LINE} style={{ margin: '18px 0 36px' }} />
    <Words text={p.text} size={88} family={serif} weight={600} durF={s.durF} stagger={0.06} maxWidth={1440} align="left" />
    <Rule w={1440 * prog(f, 10, 34, expo) * o} color={LINE} style={{ margin: '40px 0 22px' }} />
    <Src text={p.src} f={f} at={22} style={{ opacity: Math.min(prog(f, 22, 36, p3), o) }} /></div></Center></Drift></Ground>);
};

// waveform: bars move only while a word is being spoken (a voice, not music); no real audio is drawn
const rnd = (i) => { const x = Math.sin(i * 12.9898 + 78.233) * 43758.5453; return x - Math.floor(x); };
const Wave = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF); const a = prog(f, 0, 14, p3) * o;
  const talk = (p.spoken || []).some((w, i, arr) => f >= w.f && f < (arr[i + 1] ? Math.min(arr[i + 1].f, w.f + 12) : w.f + 10)) ? 1 : 0.18;
  const N = 64;
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: a }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 9, height: 300 }}>
      {Array.from({ length: N }, (_, i) => { const env2 = Math.sin(Math.PI * (i + 0.5) / N);
        const h = 10 + 250 * env2 * talk * (0.35 + 0.65 * Math.abs(Math.sin(f * (0.21 + 0.17 * rnd(i)) + 6.28 * rnd(i + 99))));
        return <div key={i} style={{ width: 12, height: h, borderRadius: 6, background: i % 9 === 4 ? ACC : INK, opacity: 0.85 }} />; })}
    </div>
    <div style={{ marginTop: 40, fontFamily: sans, fontWeight: 700, fontSize: 64, color: INK }}>{p.label}</div>
    <Rule w={140 * prog(f, 8, 26, expo)} style={{ margin: '16px 0' }} />
    <Label size={26}>{p.sub}</Label></div></Center></Ground>);
};

// dots join one by one into a closed group (a ring drawn around them)
const Dots = ({ s }) => {
  const f = useCurrentFrame(); const o = out(f, s.durF); const N = 14;
  const ring = prog(f, s.durF * 0.55, s.durF * 0.85, sine);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: prog(f, 0, 8, p3) * o }}>
    <svg width={W} height={H}>
      {Array.from({ length: N }, (_, i) => { const t0 = 4 + i * (s.durF * 0.45 / N); const k = prog(f, t0, t0 + 18, p3);
        const ang = (i / N) * Math.PI * 2; const sx = W / 2 + Math.cos(ang * 3.1) * (620 + 120 * rnd(i)), sy = H / 2 + Math.sin(ang * 2.3) * (360 + 60 * rnd(i + 5));
        const tx = W / 2 + Math.cos(ang) * (110 + 70 * rnd(i + 9)), ty = H / 2 + Math.sin(ang) * (110 + 70 * rnd(i + 3));
        return <circle key={i} cx={sx + (tx - sx) * k} cy={sy + (ty - sy) * k} r={13} fill={INK} opacity={0.25 + 0.75 * k} />; })}
      <circle cx={W / 2} cy={H / 2} r={250} fill="none" stroke={ACC} strokeWidth={3} strokeDasharray={2 * Math.PI * 250} strokeDashoffset={2 * Math.PI * 250 * (1 - ring)} transform={`rotate(-90 ${W / 2} ${H / 2})`} />
    </svg>
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 120, opacity: ring }}><Label size={28}>{s.p.label}</Label></AbsoluteFill>
  </AbsoluteFill></Ground>);
};

// locked file "collateral" -> an arrow up to one node at the top
const FileG = ({ s }) => {
  const f = useCurrentFrame(); const o = out(f, s.durF); const a = prog(f, 0, 14, p3); const up = prog(f, s.durF * 0.42, s.durF * 0.75, sine); const node = prog(f, s.durF * 0.7, s.durF * 0.85, back);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: o }}>
    <div style={{ position: 'absolute', left: W / 2 - 150, top: 600, width: 300, height: 360, border: `3px solid ${INK}`, borderRadius: 10, opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}>
      <div style={{ position: 'absolute', left: 40, right: 40, top: 60, height: 4, background: LINE, boxShadow: `0 40px 0 ${LINE}, 0 80px 0 ${LINE}` }} />
      <div style={{ position: 'absolute', left: 115, top: 190, width: 70, height: 56, background: INK, borderRadius: 6 }} />
      <div style={{ position: 'absolute', left: 128, top: 150, width: 44, height: 56, border: `7px solid ${INK}`, borderBottom: 'none', borderRadius: '24px 24px 0 0' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 26, textAlign: 'center' }}><Label size={24} color={INK}>{s.p.label}</Label></div></div>
    <div style={{ position: 'absolute', left: W / 2 - 1.5, top: 560 - 380 * up, width: 3, height: 380 * up, background: ACC }} />
    <div style={{ position: 'absolute', left: W / 2 - 34, top: 120, width: 68, height: 68, borderRadius: 34, border: `3px solid ${INK}`, background: node > 0.5 ? INK : 'transparent', transform: `scale(${Math.max(0, node)})` }} />
  </AbsoluteFill></Ground>);
};

const Stamp = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF);
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o }}>
    {p.cues.map(([t, at], i) => { const k = prog(f, Math.max(2, at - 3), Math.max(2, at - 3) + 14, p3);
      return <div key={i} style={{ overflow: 'hidden', paddingBottom: 6 }}><div style={{ transform: `translateY(${(1 - k) * 105}%)`, fontFamily: i ? mono : sans, fontWeight: i ? 500 : 800, fontSize: i ? 64 : 160, letterSpacing: i ? 14 : -2, color: i === 2 ? INK : (i ? MUTE : INK), marginTop: i ? 10 : 0 }}>{t}</div></div>; })}
    <Rule w={220 * prog(f, 6, 26, expo)} style={{ marginTop: 20 }} /></div></Center></Ground>);
};

const Count = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF);
  const land = Math.min(s.durF - 30, 40); const k = f >= land ? 1 : prog(f, 4, land, expo); const v = Math.round(p.value * k / 10) * 10;
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: prog(f, 0, 10, p3) * o }}>
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 190, color: INK, fontVariantNumeric: 'tabular-nums', transform: `scale(${0.96 + 0.04 * prog(f, land - 4, land + 8, back)})` }}>{p.prefix}{v.toLocaleString('en-US')}</div>
    <Label size={30} style={{ marginTop: 10 }}>{p.label}</Label>
    <Src text={p.src} f={f} at={16} style={{ marginTop: 30 }} /></div></Center></Ground>);
};

// rank sashes: plain diagonal bands, no NXIVM imagery
const SASH = ['#e9e6df', '#d9c25a', '#d38a3a', '#5f9a64', '#5d79b5', '#8a5aa3', '#b8433a'];
const Sash = ({ s }) => {
  const f = useCurrentFrame(); const o = out(f, s.durF);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: o }}>
    {SASH.map((c, i) => { const k = prog(f, 2 + i * 3, 16 + i * 3, p3); return <div key={i} style={{ position: 'absolute', left: 300 + i * 190, top: 200, width: 70, height: 560, background: c, borderRadius: 6, transform: `rotate(24deg) translateY(${(1 - k) * 80}px)`, opacity: k * 0.92 }} />; })}
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 110, opacity: prog(f, 12, 26, p3) }}><Label size={28}>{s.p.label}</Label></AbsoluteFill>
  </AbsoluteFill></Ground>);
};

// pay for courses / bring in people: dots climb a narrowing funnel
const Funnel = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: o }}>
    <svg width={W} height={H}>
      <path d={`M ${W * 0.56} 900 L ${W * 0.67} 180 L ${W * 0.73} 180 L ${W * 0.84} 900`} fill="none" stroke={LINE} strokeWidth={3} opacity={prog(f, 0, 12, p3)} />
      {Array.from({ length: 22 }, (_, i) => { const t = ((f + i * 9) % 70) / 70; const x = W * 0.7 + (rnd(i) - 0.5) * 300 * (1 - t); const y = 880 - 690 * t;
        return <circle key={i} cx={x} cy={y} r={9} fill={i % 6 === 0 ? ACC : INK} opacity={prog(f, i * 1.2, i * 1.2 + 10, p3) * (1 - t * 0.6)} />; })}
    </svg>
    <div style={{ position: 'absolute', left: 200, top: 380 }}>
      {p.cues.map(([t, at], i) => { const k = prog(f, Math.max(2, at - 3), Math.max(2, at - 3) + 14, p3);
        return <div key={i} style={{ fontFamily: sans, fontWeight: 700, fontSize: 64, color: INK, marginBottom: 26, opacity: k, transform: `translateY(${(1 - k) * 24}px)` }}><span style={{ color: ACC }}>{i ? '+ ' : '$ '}</span>{t}</div>; })}
    </div></AbsoluteFill></Ground>);
};

const Timeline = ({ s }) => {
  const f = useCurrentFrame(); const p = s.p; const o = out(f, s.durF); const k = prog(f, 6, s.durF * 0.7, sine);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: o }}>
    <div style={{ position: 'absolute', left: 300, right: 300, top: 560, height: 2, background: LINE }} />
    <div style={{ position: 'absolute', left: 300, top: 559, height: 4, width: 1320 * k, background: ACC }} />
    {[[p.a, 0], [p.b, 1]].map(([t, x], i) => <div key={i} style={{ position: 'absolute', left: 300 + 1320 * x - 200, width: 400, top: 470, textAlign: 'center', opacity: i ? prog(f, s.durF * 0.55, s.durF * 0.7, p3) : prog(f, 0, 12, p3) }}>
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 58, color: INK }}>{t}</div>
      <div style={{ width: 16, height: 16, borderRadius: 8, background: i ? ACC : INK, margin: '28px auto 0' }} /></div>)}
  </AbsoluteFill></Ground>);
};

// pyramid of nodes, an arrow climbs to the top node
const Arrow = ({ s }) => {
  const f = useCurrentFrame(); const o = out(f, s.durF); const k = prog(f, 8, s.durF * 0.8, sine);
  const rows = [1, 3, 5, 7]; const nodes = []; rows.forEach((n, r) => { for (let i = 0; i < n; i++) nodes.push([W / 2 + (i - (n - 1) / 2) * 120, 260 + r * 170]); });
  const path = [[W / 2 + 240, 770], [W / 2 + 120, 600], [W / 2, 430], [W / 2, 260]];
  const seg = path.length - 1; const pos = k * seg; const j = Math.min(seg - 1, Math.floor(pos)); const u = pos - j;
  const pts = path.slice(0, j + 1).concat([[path[j][0] + (path[j + 1][0] - path[j][0]) * u, path[j][1] + (path[j + 1][1] - path[j][1]) * u]]);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: prog(f, 0, 10, p3) * o }}><svg width={W} height={H}>
    {nodes.map(([x, y], i) => <circle key={i} cx={x} cy={y} r={26} fill="none" stroke={i === 0 ? INK : LINE} strokeWidth={3} />)}
    <polyline points={pts.map((p) => p.join(',')).join(' ')} fill="none" stroke={ACC} strokeWidth={5} strokeLinecap="round" strokeLinejoin="round" />
    <circle cx={W / 2} cy={260} r={26} fill={INK} opacity={prog(f, s.durF * 0.78, s.durF * 0.9, p3)} />
  </svg></AbsoluteFill></Ground>);
};

const MapPin = ({ s }) => {
  const f = useCurrentFrame(); const o = out(f, s.durF); const drop = prog(f, 4, 20, back);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: o }}>
    <svg width={W} height={H}>
      {[0, 1, 2].map((i) => { const t = ((f + i * 20) % 60) / 60; return <circle key={i} cx={W / 2} cy={520} r={20 + 180 * t} fill="none" stroke={ACC} strokeWidth={2} opacity={(1 - t) * prog(f, 14, 24, p3)} />; })}
      <g transform={`translate(${W / 2} ${520 - (1 - drop) * 120})`} opacity={prog(f, 2, 10, p3)}>
        <path d="M0 0 C -40 -60 -48 -95 -48 -118 A 48 48 0 1 1 48 -118 C 48 -95 40 -60 0 0 Z" fill={INK} /><circle cx={0} cy={-118} r={18} fill="#0e0f13" /></g>
    </svg>
    <AbsoluteFill style={{ alignItems: 'center', justifyContent: 'flex-end', paddingBottom: 220, opacity: prog(f, 14, 28, p3) }}>
      <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 64, color: INK }}>{s.p.label}</div>
      <Label size={24} style={{ marginTop: 12 }}>20.65° N · 105.23° W</Label></AbsoluteFill>
  </AbsoluteFill></Ground>);
};

const Ident = ({ s }) => {
  const f = useCurrentFrame(); const y = maskY(f, s.durF, 0, 12);
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
    <div style={{ overflow: 'hidden', paddingBottom: 8 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 800, fontSize: 150, letterSpacing: 26, color: INK, paddingLeft: 26 }}>SENPAI</div></div>
    <Rule w={340 * prog(f, 4, 22, expo) * out(f, s.durF)} style={{ marginTop: 8 }} /></div></Center></Ground>);
};

const End = ({ s }) => {
  const f = useCurrentFrame(); const o = 1 - prog(f, s.durF - 60, s.durF - 6, sine);
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: o }}>
    <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 78, color: INK, opacity: prog(f, 0, 14, p3) }}>Was three years enough?</div>
    <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 44, color: MUTE, marginTop: 22, opacity: prog(f, 8, 22, p3) }}>Tell me in the comments.</div>
    <Rule w={200 * prog(f, 10, 34, expo)} style={{ margin: '70px 0 50px' }} />
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 96, letterSpacing: 18, color: INK, paddingLeft: 18, opacity: prog(f, 30, 46, p3) }}>SENPAI</div>
    <Label size={24} style={{ marginTop: 18, opacity: prog(f, 40, 56, p3) }}>narrated by Amuse</Label></div></Center></Ground>);
};

const Pause = ({ s }) => {
  const f = useCurrentFrame();
  return (<Ground durF={s.durF}><Center><Rule w={420 * prog(f, 0, s.durF, sine)} h={2} style={{ opacity: out(f, s.durF) }} /></Center></Ground>);
};

export const CARDS = { statement: Statement, quote: Quote, date: DateCard, note: Note, list: List, letter: Letter, witness: Witness, headline: Headline,
  wave: Wave, dots: Dots, file: FileG, stamp: Stamp, count: Count, sash: Sash, funnel: Funnel, timeline: Timeline, arrow: Arrow, map: MapPin,
  ident: Ident, end: End, pause: Pause };
