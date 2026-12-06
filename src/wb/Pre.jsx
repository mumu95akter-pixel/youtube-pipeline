// Pre-rendered pieces (R9): chapter cards, the Hook counter (+ its 1 s freeze), the Gates share table.
// Rendered once locally (videos/warren-buffett/render_pre.mjs) to public/clips/wb_pre_<name>.mp4 and played as plain video.
import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { sans, mono, INK, MUTE, GOLD, TEAL, AMBER, LINE, Ground, Center, Rule, prog, p3, p2in, expo, back, sine, expoIO, clamp, maskY } from './kit.jsx';

const Label = ({ children, color = MUTE, size = 26, style }) => <div style={{ fontFamily: mono, fontSize: size, letterSpacing: size * 0.22, color, textTransform: 'uppercase', ...style }}>{children}</div>;
// chapter card over a softly blurred still (blur baked in prep); ledger figure in the corner; the gold timeline grows card by card
const Chapter = ({ p }) => {
  const f = useCurrentFrame(); const y = maskY(f, p.durF, 2, 18); const l = prog(f, 6, 28, expo) * (1 - prog(f, p.durF - 10, p.durF, p2in));
  const a = Math.min(prog(f, 0, 10, p3), 1 - prog(f, p.durF - 8, p.durF, p2in)); const kb = 1.02 + 0.03 * prog(f, 0, p.durF, (x) => x);
  return (<AbsoluteFill style={{ background: '#050a13' }}>
    {p.bg && <AbsoluteFill style={{ transform: `scale(${kb})`, opacity: 0.55 * a }}><Img src={staticFile(p.bg)} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /></AbsoluteFill>}
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse 70% 70% at 50% 50%, rgba(10,20,36,0.35) 0%, rgba(5,10,19,0.85) 100%)' }} />
    {p.leak && <AbsoluteFill style={{ background: `radial-gradient(ellipse 50% 80% at ${10 + 70 * prog(f, 0, p.durF, sine)}% 30%, rgba(255,190,120,${0.22 * a}) 0%, rgba(255,190,120,0) 70%)` }} />}
    <Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
      <div style={{ overflow: 'hidden', paddingBottom: 10 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 700, fontSize: 124, color: INK, letterSpacing: 1 }}>{p.title}</div></div>
      <Rule w={300 * l} style={{ marginTop: 10 }} /></div></Center>
    <div style={{ position: 'absolute', right: 110, top: 90, textAlign: 'right', opacity: a }}>
      <Label size={20}>ledger</Label><div style={{ fontFamily: mono, fontWeight: 600, fontSize: 46, color: GOLD, marginTop: 6 }}>{p.ledger}</div></div>
    <div style={{ position: 'absolute', left: 160, right: 160, bottom: 110, opacity: a }}>
      <div style={{ height: 2, background: LINE }} />
      <div style={{ height: 2, marginTop: -2, width: `${100 * interpolate(prog(f, 4, 30, sine), [0, 1], [p.tl0, p.tl1])}%`, background: GOLD }} />
      <div style={{ display: 'flex', justifyContent: 'space-between', marginTop: 14 }}>{['1930', '1965', '2006', '2026', '2034'].map((t) => <Label key={t} size={18}>{t}</Label>)}</div></div>
  </AbsoluteFill>);
};
// Hook: $157,000,000,000 counts up (expo.inOut) and lands on the spoken "$157 billion"; "99%?" sits beside it.
// mode 'wait' = the 1 s freeze on "Wait. How does that work?": everything holds, desaturated, the question lands.
const Counter = ({ p }) => {
  const f = useCurrentFrame(); const wait = p.mode === 'wait';
  // C5: the figure sits as dim zeros, then runs fast and linear into $157,000,000,000, snapping 4 frames before 'billion' (no near-miss value holds)
  const st = p.land - 20, snap = p.land - 4; const k = wait ? 1 : interpolate(f, [st, snap], [0, 1], clamp); const v = Math.round(157e9 * k);
  const s = wait || f >= snap ? '$157,000,000,000' : f < st ? '$000,000,000,000' : '$' + v.toLocaleString('en-US'); const a = wait ? 1 : prog(f, 0, 10, p3);
  const q = wait ? 1 : prog(f, p.land + 4, p.land + 16, back);
  return (<Ground durF={p.durF}><AbsoluteFill style={{ filter: undefined }}><Center><div style={{ textAlign: 'center', opacity: a, transform: `scale(${wait ? 1.0 + 0.012 * prog(f, 0, p.durF, sine) : 1})` }}>
    <Label size={30} style={{ marginBottom: 26 }}>still in his name · December 1, 2026</Label>
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 168, lineHeight: 1, color: wait ? '#b9ab86' : (f < p.land - 20 ? MUTE : GOLD), fontVariantNumeric: 'tabular-nums', letterSpacing: -2 }}>{s}</div>
    <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', gap: 30, marginTop: 50, opacity: Math.min(1, q), transform: `translateY(${(1 - Math.min(1, q)) * 30}px)` }}>
      <Label size={30}>promised to give away</Label>
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 110, color: INK }}>99%</div>
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 110, color: GOLD, transform: `rotate(${wait ? 8 : 0}deg)` }}>?</div></div>
    {wait && <div style={{ marginTop: 60, fontFamily: sans, fontWeight: 700, fontSize: 64, color: INK, opacity: prog(f, 0, 6, p3) }}>Wait. How does that work?</div>}
  </div></Center></AbsoluteFill></Ground>);
};
// the July / November 2026 share table; rows stagger 0.1 s, values count (sine), the two Gates zeros land last in red-amber
const ROWS = [['Susan Thompson Buffett Foundation', 9.0, 3.69], ['Sherwood Foundation', 1.0, 1.845], ['Howard G. Buffett Foundation', 1.0, 1.845], ['NoVo Foundation', 1.0, 1.845], ['Gates Foundation', 0, 0]];
const fmt = (x, d) => `${x.toFixed(d)}m`;
const ShareTable = ({ p }) => {
  const f = useCurrentFrame(); const out = 1 - prog(f, p.durF - 10, p.durF, p2in);
  const colX = [120, 1000, 1420]; const top = 250, rh = 104;
  const cell = (v, d, i, col) => { const st = 14 + i * 3 + col * 18; const k = prog(f, st, st + 20, sine); return v === 0 ? null : <span style={{ fontVariantNumeric: 'tabular-nums' }}>{fmt(v * k, d)}</span>; };
  const zero = (col) => { const st = 14 + 4 * 3 + 2 * 18 + 22 + col * 6; const k = prog(f, st, st + 12, back); return <span style={{ display: 'inline-block', color: AMBER, transform: `scale(${0.4 + 0.6 * Math.min(1.2, k)})`, opacity: Math.min(1, k * 1.5) }}>0</span>; };
  return (<Ground durF={p.durF}><AbsoluteFill style={{ opacity: Math.min(prog(f, 0, 10, p3), out) }}>
    <div style={{ position: 'absolute', left: colX[0], top: 110 }}><Label size={28}>Berkshire Class B shares donated</Label></div>
    {[['July 2026', '12.0m total'], ['Nov 2026', '9.225m total']].map(([h, t], c) => (
      <div key={c} style={{ position: 'absolute', left: colX[c + 1], top: 150, width: 360, textAlign: 'right', opacity: prog(f, 4 + c * 6, 16 + c * 6, p3) }}>
        <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 52, color: INK }}>{h}</div><Label size={22} color={GOLD} style={{ marginTop: 6 }}>{t}</Label></div>))}
    {ROWS.map(([n, a, b], i) => { const r = prog(f, 8 + i * 3, 22 + i * 3, p3); const gates = i === 4;
      return (<div key={i} style={{ position: 'absolute', left: colX[0], right: 120, top: top + 60 + i * rh, height: rh, borderTop: `1px solid ${LINE}`, opacity: r, transform: `translateY(${(1 - r) * 24}px)` }}>
        <div style={{ position: 'absolute', left: 0, top: 26, fontFamily: sans, fontWeight: 600, fontSize: 44, color: gates ? MUTE : INK }}>{n}</div>
        {[a, b].map((v, c) => <div key={c} style={{ position: 'absolute', left: colX[c + 1] - colX[0], top: 20, width: 360, textAlign: 'right', fontFamily: sans, fontWeight: 800, fontSize: 56, color: gates ? AMBER : (i === 0 ? GOLD : INK) }}>
          {gates ? zero(c) : cell(v, c ? (v === 3.69 ? 2 : 3) : 1, i, c)}</div>)}
      </div>); })}
  </AbsoluteFill></Ground>);
};
export const PreRoll = (p) => {
  if (p.piece === 'chapter') return <Chapter p={p} />;
  if (p.piece === 'counter') return <Counter p={p} />;
  if (p.piece === 'sharetable') return <ShareTable p={p} />;
  return <AbsoluteFill style={{ background: '#f0f' }} />;
};
