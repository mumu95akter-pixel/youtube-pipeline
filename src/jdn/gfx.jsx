import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, interpolate, staticFile, useCurrentFrame, Easing } from 'remotion';
import { C, sans, serif, mono, Words, syncTimes, Center, Label, fmt, prog, p3, expo, backOut, sine, clamp, useState2 } from '../jl/kit.jsx';

// Jaden Smith / Michèle Lamy graphics. R3: Jaden and Lamy are only ever shown in SEPARATE panels with a visible divider.
export const K = { pink: '#FF3D9A', gold: '#C9A052', red: '#C8102E', ink: '#F4F1EA', paper: '#F7F5F0', paperInk: '#18171A', char: '#4A4846', mute: '#9A958C', blue: '#8FB4D6' };
const IMG = (k) => staticFile(`assets/jaden-smith/img/${k}.jpg`);
const elastic = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t - 0.075) * (2 * Math.PI) / 0.3) + 1);   // GSAP elastic.out(1, 0.3)
const out2 = (f, durF, n = 10) => interpolate(f, [durF - n, durF], [1, 0], { ...clamp, easing: Easing.in(Easing.quad) });
const Ground = ({ tone = 'dark', children }) => {
  const bg = { dark: 'radial-gradient(ellipse at 50% 42%, #1a1418 0%, #09080a 72%)', noir: 'radial-gradient(ellipse at 50% 42%, #1b1812 0%, #080706 72%)',
    golden: 'radial-gradient(ellipse at 50% 40%, #33261a 0%, #120d09 74%)', cold: 'radial-gradient(ellipse at 50% 40%, #16202b 0%, #070b10 72%)',
    bright: 'radial-gradient(ellipse at 50% 40%, #2a2340 0%, #120f1c 74%)', warm: 'radial-gradient(ellipse at 50% 40%, #2c2219 0%, #0f0c09 74%)',
    paris: 'radial-gradient(ellipse at 50% 40%, #ffffff 0%, #ECE9E3 80%)', black: 'radial-gradient(ellipse at 50% 45%, #141414 0%, #0e0e0e 70%)' }[tone];
  return <AbsoluteFill style={{ background: bg }}>{children}</AbsoluteFill>;
};
// neutral stamp: readable on dark and light grounds (never multiply on black)
export const NStamp = ({ text, size = 64, rot = -7, col = '#D9D3C7', delayF = 0, bounce = false }) => {
  const f = useCurrentFrame(); const p = interpolate(f - delayF, [0, 9], [0, 1], { ...clamp, easing: bounce ? backOut : expo });
  return (<div style={{ transform: `rotate(${rot}deg) scale(${1.9 - 0.9 * p})`, opacity: Math.min(1, p * 1.5), border: `${Math.max(4, size * 0.08)}px solid ${col}`, borderRadius: 8,
    padding: `${size * 0.1}px ${size * 0.3}px`, fontFamily: mono, fontWeight: 600, fontSize: size, letterSpacing: size * 0.08, color: col, whiteSpace: 'nowrap', background: 'rgba(10,10,12,0.35)' }}>{text}</div>);
};
const Mask = ({ p, children, style }) => <div style={{ overflow: 'hidden', paddingBottom: 8, ...style }}><div style={{ transform: `translateY(${(1 - p) * 110}%)` }}>{children}</div></div>;
const Pic = ({ k, style = {}, pos = '50% 30%' }) => <Img src={IMG(k)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: pos, ...style }} />;
const Count = ({ to, f, a, b, prefix = '', suffix = '' }) => <>{prefix}{to >= 1000 ? fmt(to * prog(f, a, b, sine)) : Math.round(to * prog(f, a, b, sine))}{suffix}</>;

// ---------- 01 / 09: split screen, Jaden | Lamy (two panels, divider) ----------
const Split28 = ({ s }) => {
  const st = useState2(s); const f = st.f; const mirror = st.arg === 'mirror'; const [ja, la] = s.photos;
  const lamyOn = mirror || st.args.indexOf('lamy') >= 0 && f >= st.at[st.args.indexOf('lamy')];
  const lamyAt = mirror ? 0 : st.at[Math.max(0, st.args.indexOf('lamy'))];
  const div = prog(f, 4, 26, expo); const pull = mirror ? 1 - 0.12 * prog(f, 0, s.durF, sine) : 1;
  const dimR = mirror ? 1 : interpolate(f, [lamyAt, lamyAt + 12], [0.18, 1], clamp);
  const n1 = <Count to={28} f={f} a={6} b={30} />; const n2 = <Count to={82} f={f} a={mirror ? 6 : lamyAt + 4} b={mirror ? 30 : lamyAt + 28} />;
  const fade = mirror ? interpolate(f, [s.durF - 24, s.durF], [1, 0], clamp) : 1;
  return (<Ground tone="dark"><AbsoluteFill style={{ opacity: fade }}>
    <div style={{ position: 'absolute', left: 0, top: 0, width: 954, height: 1080, overflow: 'hidden' }}><div style={{ width: '100%', height: '100%', transform: `scale(${pull * (1 + 0.04 * prog(f, 0, s.durF))})` }}><Pic k={ja} pos="50% 22%" /></div>
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 35%, rgba(0,0,0,0) 65%, rgba(0,0,0,0.6) 100%)' }} />
      <div style={{ position: 'absolute', top: 60, width: '100%', textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 190, color: K.ink, textShadow: '0 4px 30px rgba(0,0,0,0.7)' }}>{n1}</div></div>
    <div style={{ position: 'absolute', left: 966, top: 0, width: 954, height: 1080, overflow: 'hidden', opacity: dimR }}><div style={{ width: '100%', height: '100%', transform: `scale(${pull})` }}><Pic k={la} pos="50% 25%" /></div>
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0) 55%, rgba(0,0,0,0.75) 100%)' }} />
      {lamyOn && <div style={{ position: 'absolute', top: 60, width: '100%', textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 190, color: K.ink, textShadow: '0 4px 30px rgba(0,0,0,0.7)' }}>{n2}</div>}</div>
    <div style={{ position: 'absolute', left: 954, top: 540 - 540 * div, width: 12, height: 1080 * div, background: K.ink }} />
  </AbsoluteFill></Ground>);
};
// ---------- 01: recreated X posts (handles + avatars redacted, RECREATED tag, CLAIM stamps) ----------
const POSTS = { blessing: 'Jaden went to Michèle Lamy’s home to ask for her blessing.', engagement: 'Jaden Smith and Michèle Lamy have announced their engagement.',
  80: 'She’s so in love she promised Jaden 80% of her properties.', wild: '' };
export const XPost = ({ text, w = 860, pink, claim = true, faceDown, stampF = 10 }) => (
  <div style={{ width: w, background: K.paper, borderRadius: 22, padding: '30px 36px', boxShadow: '0 30px 80px rgba(0,0,0,0.55)', position: 'relative', fontFamily: sans }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
      <div style={{ width: 64, height: 64, borderRadius: 32, background: '#B9B6B0' }} />
      <div><div style={{ width: 230, height: 22, background: '#1d1d1f', borderRadius: 4 }} /><div style={{ marginTop: 8, width: 150, height: 16, background: '#8a8780', borderRadius: 4 }} /></div>
      <div style={{ marginLeft: 'auto', fontFamily: mono, fontSize: 20, letterSpacing: 3, color: '#8a8780' }}>RECREATED</div>
    </div>
    <div style={{ marginTop: 22, fontSize: 40, lineHeight: 1.25, color: '#141416', minHeight: 100 }}>{faceDown ? '' : text}</div>
    {claim && !faceDown && <div style={{ position: 'absolute', right: 30, bottom: 22 }}><NStamp text="CLAIM" size={40} col={pink ? K.pink : K.char} delayF={stampF} bounce /></div>}
  </div>);
const XStack = ({ s }) => {
  const st = useState2(s); const f = st.f; const items = st.arg.split('|');
  const enterAt = (it) => st.at[Math.max(0, st.args.findIndex((a) => a.split('|').includes(it)))];
  return (<Ground tone="dark"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    {items.map((it, i) => { const a = enterAt(it); const p = interpolate(f - a - i * 3, [0, 14], [0, 1], { ...clamp, easing: backOut }); const fd = it === 'wild';
      return (<div key={it} style={{ position: 'absolute', left: 300 + i * 110, top: 110 + i * 250, transform: `translateY(${(1 - p) * 220}px) rotate(${(i - 1) * 2.5}deg)`, opacity: p }}>
        <XPost text={POSTS[it]} pink={it === '80'} faceDown={fd} stampF={a + 12} w={1120} /></div>); })}
    {items.includes('80') && (() => { const a = enterAt('80'); const p = prog(f, a + 4, a + 30, sine);
      return (<><div style={{ position: 'absolute', right: 110, top: 60, fontFamily: sans, fontWeight: 700, fontSize: 220, color: K.pink, opacity: Math.min(1, p * 3) }}><Count to={80} f={f} a={a + 4} b={a + 30} suffix="%" /></div>
        <AbsoluteFill style={{ background: K.pink, mixBlendMode: 'soft-light', opacity: 0.35 * interpolate(f, [a + 2, a + 10, a + 26], [0, 1, 0.35], clamp) }} /></>); })()}
  </AbsoluteFill></Ground>);
};
// ---------- kinetic words on black (one word per beat) ----------
const KineticBeat = ({ s }) => {
  const st = useState2(s); const f = st.f; const words = st.arg.split('|'); const w = words[words.length - 1];
  const p = interpolate(st.local, [0, 9], [0, 1], { ...clamp, easing: expo });
  return (<Ground tone="black"><Center><div style={{ overflow: 'hidden', padding: 20 }}><div style={{ transform: `translateY(${(1 - p) * 100}%) scale(${1 + 0.03 * prog(st.local, 0, 40)})`,
    fontFamily: sans, fontWeight: 700, fontSize: 230, letterSpacing: 6, color: w.includes('JOKE') ? K.pink : K.ink, opacity: out2(f, s.durF, 6) }}>{w}</div></div></Center></Ground>);
};
// ---------- 02: Lamy vertical kinetic timeline (gold DrawSVG line) + panel ----------
const LAMY = ['Criminal defense lawyer', 'Dancer', 'Hotel Chelsea', 'Her own LA label', 'Hollywood restaurant'];
const LamyTL = ({ s }) => {
  const st = useState2(s); const f = st.f; const n = parseInt(st.arg, 10) || 1;
  const panel = s.panels && s.panels[n - 1];
  const pp = interpolate(st.local, [0, 14], [0, 1], { ...clamp, easing: expo });
  return (<Ground tone="noir"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ position: 'absolute', left: 180, top: 230 }}>
      <svg width="20" height="620" style={{ position: 'absolute', left: 0, top: 0 }}><line x1="10" y1="0" x2="10" y2={20 + 120 * Math.max(0, n - 2) + (n > 1 ? 120 * prog(st.local, 0, 16, expo) : 0)} stroke={K.gold} strokeWidth="3" /></svg>
      {LAMY.slice(0, n).map((t, i) => { const k = st.args.findIndex((x) => parseInt(x, 10) > i); const a0 = k >= 0 ? st.at[k] : 0; const p = prog(f, a0 + 2, a0 + 18, p3);
        return (<div key={i} style={{ position: 'absolute', left: 0, top: i * 120, display: 'flex', alignItems: 'center', gap: 34 }}>
          <div style={{ width: 20, height: 20, borderRadius: 10, background: K.gold, transform: `scale(${p})` }} />
          <Mask p={p}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 58, whiteSpace: 'nowrap', color: i === n - 1 ? K.ink : '#bdb6a8' }}>{t}</div></Mask></div>); })}
    </div>
    {panel && (<div style={{ position: 'absolute', right: 140, top: 170, width: 640, height: 740, overflow: 'hidden', opacity: pp, boxShadow: '0 40px 100px rgba(0,0,0,0.6)', border: `2px solid ${K.gold}` }}>
      {panel.endsWith('.mp4') ? <OffthreadVideo src={staticFile(panel)} muted style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(0.6) contrast(1.05)' }} />
        : <Img src={staticFile(panel)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: 'grayscale(0.8)', transform: `scale(${1 + 0.05 * prog(st.local, 0, 90)})` }} />}</div>)}
  </AbsoluteFill></Ground>);
};
// ---------- 02 / 09: the gold MARRIED line ----------
export const Married = ({ durF, small = false }) => {
  const f = useCurrentFrame(); const p = prog(f, 2, 26, expo); const r = small ? 60 : 120; const C2 = 2 * Math.PI * r;
  return (<div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', opacity: out2(f, durF) }}>
    <svg width={r * 2 + 10} height={r * 2 + 10}><circle cx={r + 5} cy={r + 5} r={r} fill="none" stroke={K.gold} strokeWidth={small ? 2.5 : 3} strokeDasharray={C2} strokeDashoffset={C2 * (1 - p)} transform={`rotate(-90 ${r + 5} ${r + 5})`} /></svg>
    <Mask p={prog(f, 8, 24, p3)}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: small ? 54 : 110, letterSpacing: small ? 14 : 28, color: K.gold, marginTop: small ? 10 : 26 }}>MARRIED</div></Mask></div>);
};
const Rewind = ({ s }) => { const f = useCurrentFrame(); const y = Math.round(2026 - 28 * prog(f, 6, s.durF - 12, Easing.inOut(Easing.cubic)));
  return <Ground tone="noir"><Center><div style={{ fontFamily: mono, fontWeight: 500, fontSize: 220, letterSpacing: 18, color: K.ink, opacity: out2(f, s.durF) }}>{y}</div><Label size={28} color={K.gold} style={{ marginTop: 20 }}>back to the start</Label></Center></Ground>; };
// ---------- 03 ----------
const Award = ({ s }) => { const f = useCurrentFrame(); const p = prog(f, 0, 16, expo);
  return (<Ground tone="golden"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ position: 'absolute', left: 170, top: 170, width: 560, height: 740, overflow: 'hidden', transform: `translateX(${(1 - p) * -60}px)`, opacity: p, boxShadow: '0 40px 100px rgba(0,0,0,0.6)' }}><Pic k={s.photos[0]} pos="50% 20%" /></div>
    <div style={{ position: 'absolute', left: 840, top: 360 }}><Label size={32} color={K.gold}><Mask p={prog(f, 6, 20, p3)}>MTV Movie Awards · 2007</Mask></Label>
      <Mask p={prog(f, 10, 26, p3)}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 92, color: K.ink, marginTop: 16, lineHeight: 1.05 }}>Breakthrough<br />Performance</div></Mask>
      <Mask p={prog(f, 16, 30, p3)}><div style={{ fontFamily: sans, fontSize: 40, color: '#d8cdb8', marginTop: 20 }}>Jaden Smith, The Pursuit of Happyness</div></Mask></div>
  </AbsoluteFill></Ground>); };
const NextWill = ({ s }) => { const f = useCurrentFrame(); const crackAt = Math.max(20, (s.words.find((w) => /^It$/.test(w.w)) || { f: s.durF - 30 }).f);
  const c = prog(f, crackAt, crackAt + 16, Easing.in(Easing.quad));
  return (<Ground tone="golden"><Center><div style={{ position: 'relative', opacity: 1 - c }}>
    <Words text="THE NEXT *WILL SMITH?*" size={120} durF={s.durF + 40} exit={false} />
    <div style={{ position: 'absolute', inset: 0, clipPath: 'polygon(0 0, 52% 0, 47% 100%, 0 100%)', transform: `translate(${-30 * c}px, ${40 * c}px) rotate(${-3 * c}deg)` }} />
    <svg width="1300" height="200" style={{ position: 'absolute', left: -50, top: 0, opacity: c > 0 ? 1 : 0 }}><polyline points="680,0 640,60 700,100 650,200" fill="none" stroke="#000" strokeWidth={6 * Math.min(1, c * 3)} /></svg>
  </div></Center></Ground>); };
// ---------- 04 ----------
const Razzie = ({ s }) => { const st = useState2(s); const f = st.f; const items = st.arg.split('|');
  const p = interpolate(f, [0, 10], [0, 1], { ...clamp, easing: expo }); const at = (k) => st.at[Math.max(0, st.args.findIndex((a) => a.split('|').includes(k)))];
  return (<Ground tone="cold"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ position: 'absolute', left: 240, top: 150, width: 1120, height: 760, background: '#ECE6D8', transform: `scale(${1.25 - 0.25 * p}) rotate(-1.5deg)`, opacity: p, boxShadow: '0 50px 120px rgba(0,0,0,0.7)', padding: '70px 80px' }}>
      <Label size={30} color="#5a5248">The Razzie Awards · 2014 · recreated</Label>
      <div style={{ height: 3, width: 960, background: '#1e1c19', margin: '22px 0 40px' }} />
      {items.includes('actor') && <Mask p={prog(f, at('actor') + 6, at('actor') + 20, p3)}><div style={{ fontFamily: serif, fontSize: 70, color: '#1e1c19' }}><b>WORST ACTOR:</b> Jaden Smith</div></Mask>}
      {items.includes('combo') && <Mask p={prog(f, at('combo'), at('combo') + 14, p3)} style={{ marginTop: 30 }}><div style={{ fontFamily: serif, fontSize: 62, color: '#1e1c19' }}><b>WORST SCREEN COMBO:</b><br />Jaden &amp; Will Smith</div></Mask>}
      {items.includes('together') && <div style={{ position: 'absolute', left: 80, bottom: 70 }}><NStamp text="TOGETHER." size={58} col="#3A3835" delayF={at('together')} /></div>}
      <div style={{ position: 'absolute', right: 70, bottom: 60, width: 220, height: 185 }}><Img src={IMG(s.photos[0])} style={{ width: '100%', height: '100%', objectFit: 'cover' }} /></div>
    </div></AbsoluteFill></Ground>); };
const Fourteen = ({ s }) => { const f = useCurrentFrame(); return <Ground tone="black"><Center><Mask p={prog(f, 2, 14, p3)}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 120, color: '#fff', opacity: out2(f, s.durF, 14) }}>He was fourteen.</div></Mask></Center></Ground>; };
// ---------- 05 tweets (rebuilt cards, Every Word Capitalized, elastic pop) ----------
const TWEETS = { mirrors: 'How Can Mirrors Be Real If Our Eyes Aren’t Real', trees: 'Most Trees Are Blue', school: 'If Everybody In The World Dropped Out Of School We Would Have A Much More Intelligent Society.', recap: 'How Can Mirrors Be Real If Our Eyes Aren’t Real' };
const Tweet = ({ text, caps, p }) => (
  <div style={{ width: 1180, background: K.paper, borderRadius: 26, padding: '40px 50px', boxShadow: '0 40px 100px rgba(0,0,0,0.5)', transform: `scale(${0.6 + 0.4 * p})`, opacity: Math.min(1, p * 2) }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}><div style={{ width: 72, height: 72, borderRadius: 36, background: '#B9B6B0' }} />
      <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 34, color: '#111' }}>Jaden Smith</div><div style={{ marginLeft: 'auto', fontFamily: mono, fontSize: 20, letterSpacing: 3, color: '#8a8780' }}>REBUILT</div></div>
    <div style={{ marginTop: 26, fontFamily: sans, fontSize: 60, lineHeight: 1.22, color: '#111' }}>
      {text.split(' ').map((w, i) => <span key={i}><span style={{ color: caps ? K.pink : '#111', fontWeight: caps ? 700 : 400 }}>{w[0]}</span>{w.slice(1)} </span>)}</div></div>);
const Tweets = ({ s }) => { const st = useState2(s); const f = st.f; const key = st.arg.split('|')[0]; const caps = st.arg.includes('caps');
  const p = interpolate(f, [0, 22], [0, 1], { ...clamp, easing: elastic });
  return (<Ground tone="bright"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    {s.plate && <AbsoluteFill style={{ opacity: 0.55 }}><OffthreadVideo src={staticFile(s.plate)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} /></AbsoluteFill>}
    <Center><Tweet text={TWEETS[key]} caps={caps} p={p} /></Center></AbsoluteFill></Ground>); };
const Early = ({ s }) => (<Ground tone="bright"><Center><Words text={"He wasn't trying to be strange.|*He was trying to be early.*"} size={96} durF={s.durF} accent={K.gold} timesF={syncTimes("He wasn't trying to be strange. He was trying to be early.", s.words)} /></Center></Ground>);
const LabelType = ({ s }) => { const f = useCurrentFrame(); const t = 'UNPREDICTABLE · OTHERWORLDLY · CAPABLE OF ANYTHING'; const n = Math.round(t.length * prog(f, 6, Math.min(s.durF - 12, 80), (x) => x));
  return (<Ground tone="bright"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ position: 'absolute', left: 120, top: 120, width: 620, height: 840, overflow: 'hidden' }}><Pic k={s.photos[0]} pos="50% 30%" style={{ transform: `scale(${1 + 0.05 * prog(f, 0, s.durF)})` }} /></div>
    <div style={{ position: 'absolute', left: 840, top: 330, width: 960 }}><Label size={30} color={K.gold}>Jaden Smith</Label>
      <div style={{ marginTop: 20, fontFamily: mono, fontWeight: 600, fontSize: 60, lineHeight: 1.35, color: K.ink }}>{t.slice(0, n).split(' · ').map((x, i) => <div key={i}>{x}</div>)}</div></div>
  </AbsoluteFill></Ground>); };
// ---------- 06 ----------
const Headlines = ({ s }) => { const f = useCurrentFrame(); const H = [['E! NEWS', 'Jaden Smith Calls Tyler, the Creator His Boyfriend Again'], ['RECREATED HEADLINE', 'Jaden Smith says Tyler, the Creator is his boyfriend at Camp Flog Gnaw']];
  return (<Ground tone="bright"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>{H.map(([src, h], i) => { const p = prog(f, i * 14, i * 14 + 16, expo);
    return (<div key={i} style={{ position: 'absolute', left: 260 + i * 90, top: 230 + i * 260, width: 1300, background: K.paper, padding: '34px 44px', transform: `translateY(${(1 - p) * 140}px) rotate(${i ? 1.5 : -1.5}deg)`, opacity: p, boxShadow: '0 30px 80px rgba(0,0,0,0.5)' }}>
      <Label size={24} color="#6c675e">{src}</Label><div style={{ marginTop: 10, fontFamily: serif, fontWeight: 700, fontSize: 58, color: '#111', lineHeight: 1.12 }}>{h}</div></div>); })}</AbsoluteFill></Ground>); };
const Sarcasm = ({ s }) => { const f = useCurrentFrame();
  return (<Ground tone="bright"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}><div style={{ position: 'absolute', left: 560, top: 140, width: 800, height: 800, boxShadow: '0 40px 100px rgba(0,0,0,0.6)' }}><Pic k={s.photos[0]} /></div>
    <div style={{ position: 'absolute', left: 820, top: 700 }}><NStamp text="SARCASM" size={90} col="#F2EEE6" delayF={12} /></div></AbsoluteFill></Ground>); };
const BlankPost = ({ s }) => { const f = useCurrentFrame(); return (<Ground tone="bright"><Center><div style={{ transform: `scale(${1 + 0.12 * prog(f, 0, s.durF)})`, opacity: interpolate(f, [s.durF - 20, s.durF], [1, 0], clamp) }}><XPost text="" claim={false} w={1000} /></div></Center></Ground>); };
// ---------- 07 ----------
const Hoax = ({ s }) => { const f = useCurrentFrame(); const p = prog(f, 0, 14, expo);
  return (<Ground tone="warm"><Center><div style={{ width: 1200, background: '#ECE6D8', padding: '70px 90px', transform: `scale(${1.1 - 0.1 * p})`, opacity: p * out2(f, s.durF), boxShadow: '0 40px 100px rgba(0,0,0,0.6)', position: 'relative' }}>
    <Label size={30} color="#5a5248">2023</Label><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 96, color: '#1e1c19', marginTop: 14 }}>HOAX</div>
    <div style={{ fontFamily: sans, fontSize: 60, color: '#1e1c19', marginTop: 10 }}>Jaden Smith is alive.</div>
    <div style={{ position: 'absolute', right: 80, bottom: 70 }}><NStamp text="HOAX" size={76} col="#3A3835" delayF={14} /></div></div></Center></Ground>); };
const FakeStack = ({ s }) => { const st = useState2(s); const f = st.f; const items = st.arg.split('|'); const L = { death: 'FAKE DEATH', boyfriend: 'FAKE BOYFRIEND', fiancee: 'FAKE FIANCÉE?' };
  return (<Ground tone="warm"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>{items.map((k, i) => { const a = st.at[Math.max(0, st.args.findIndex((x) => x.split('|').includes(k)))]; const p = interpolate(f - a - i * 4, [0, 14], [0, 1], { ...clamp, easing: backOut });
    return (<div key={k} style={{ position: 'absolute', left: 380 + i * 110, top: 220 + i * 200, width: 1000, padding: '40px 60px', background: K.paper, transform: `translateY(${(1 - p) * 200}px) rotate(${(i - 1) * 2}deg)`, opacity: p, boxShadow: '0 30px 80px rgba(0,0,0,0.5)',
      fontFamily: sans, fontWeight: 700, fontSize: 92, color: k === 'fiancee' ? K.pink : '#151417' }}>{L[k]}</div>); })}</AbsoluteFill></Ground>); };
// ---------- maps (Anime.js-style path draw + pin pop) ----------
const MapPin = ({ s, from }) => { const f = useCurrentFrame(); const L = [560, 470], P = [1130, 300];
  const d = prog(f, 4, 40, Easing.inOut(Easing.cubic)); const pin = interpolate(f, [from ? 40 : 6, from ? 54 : 20], [0, 1], { ...clamp, easing: backOut });
  return (<Ground tone={from ? 'paris' : 'warm'}><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <svg width="1920" height="1080"><g opacity="0.28" fill="none" stroke={from ? '#1a1a1a' : '#e8dcc8'} strokeWidth="2">
      <path d="M200 380 Q 320 300 520 330 T 760 420 T 640 640 T 420 700 Z" /><path d="M980 240 Q 1080 180 1220 220 T 1380 340 T 1240 470 T 1040 430 Z" /><path d="M1050 520 Q 1150 500 1250 560 T 1260 800 T 1100 860 Z" /></g>
      {from && <path d={`M${L[0]} ${L[1]} Q 850 120 ${P[0]} ${P[1]}`} fill="none" stroke={K.red} strokeWidth="5" strokeDasharray="1200" strokeDashoffset={1200 * (1 - d)} />}
      {from && <circle cx={L[0]} cy={L[1]} r="12" fill={K.red} />}
      <g transform={`translate(${P[0]} ${P[1]}) scale(${pin})`}><path d="M0 0 C -22 -30 -30 -48 -30 -60 A 30 30 0 1 1 30 -60 C 30 -48 22 -30 0 0 Z" fill={K.red} /><circle cx="0" cy="-60" r="11" fill="#fff" /></g></svg>
    {from && <div style={{ position: 'absolute', left: L[0] - 140, top: L[1] + 30, fontFamily: mono, fontSize: 30, letterSpacing: 4, color: '#222' }}>LOS ANGELES</div>}
    <div style={{ position: 'absolute', left: P[0] + 50, top: P[1] - 90, fontFamily: mono, fontSize: 34, letterSpacing: 5, color: from ? '#222' : K.ink, opacity: pin }}>PARIS</div>
  </AbsoluteFill></Ground>); };
// ---------- 08 ----------
const Announce = ({ s }) => { const f = useCurrentFrame(); const p = prog(f, 0, 12, expo);
  const flareA = interpolate(f, [10, 22, 60], [0, 0.75, 0], clamp);
  return (<Ground tone="paris"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ position: 'absolute', left: 150, top: 150, width: 960, height: 780, background: '#fff', transform: `scale(${1.2 - 0.2 * p}) rotate(-1deg)`, opacity: p, boxShadow: '0 40px 110px rgba(0,0,0,0.25)', padding: '80px 90px' }}>
      <div style={{ fontFamily: serif, fontWeight: 700, fontSize: 54, color: K.red, letterSpacing: 2 }}>Christian Louboutin</div>
      <div style={{ height: 3, width: 140, background: K.red, margin: '22px 0 40px' }} />
      {["First Men's Creative Director", 'Jaden Smith', 'September 2025'].map((t, i) => <Mask key={i} p={prog(f, 10 + i * 8, 26 + i * 8, p3)}><div style={{ fontFamily: sans, fontWeight: i === 1 ? 700 : 500, fontSize: i === 1 ? 104 : 50, color: '#151417', marginTop: i ? 18 : 0 }}>{t}</div></Mask>)}
    </div>
    <div style={{ position: 'absolute', right: 140, top: 180, width: 560, height: 720, overflow: 'hidden', opacity: prog(f, 14, 30, p3), boxShadow: '0 40px 110px rgba(0,0,0,0.25)' }}><Pic k={s.photos[0]} pos="60% 30%" /></div>
    <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: flareA, background: 'radial-gradient(circle at 70% 22%, rgba(255,226,170,0.9) 0%, rgba(255,170,90,0.3) 7%, rgba(0,0,0,0) 24%)' }} />
  </AbsoluteFill></Ground>); };
const PanelPair = ({ s, left, right, lt, rt, lsub, rsub, ldesat }) => { const f = useCurrentFrame(); const div = prog(f, 4, 24, expo);
  const Panel = ({ src, x, desat, warm }) => (<div style={{ position: 'absolute', left: x, top: 0, width: 954, height: 1080, overflow: 'hidden' }}>
    {src.endsWith('.mp4') ? <OffthreadVideo src={staticFile(src)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} /> : <Img src={staticFile(src)} style={{ width: '100%', height: '100%', objectFit: 'cover', objectPosition: '50% 25%', transform: `scale(${1 + 0.04 * prog(f, 0, s.durF)})` }} />}
    <AbsoluteFill style={{ background: desat ? 'rgba(40,70,110,0.35)' : warm ? 'rgba(255,170,90,0.10)' : 'transparent', mixBlendMode: 'color' }} />
    <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(180deg, rgba(0,0,0,0) 60%, rgba(0,0,0,0.75) 100%)' }} /></div>);
  return (<Ground tone="black"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ filter: ldesat ? 'grayscale(0.85) brightness(0.85)' : undefined }}><Panel src={left} x={0} desat={ldesat} /></div><Panel src={right} x={966} warm={ldesat} />
    <div style={{ position: 'absolute', left: 954, top: 540 - 540 * div, width: 12, height: 1080 * div, background: '#F4F1EA' }} />
    {[[lt, lsub, 70], [rt, rsub, 1036]].map(([t, sub, x], i) => (<div key={i} style={{ position: 'absolute', left: x, bottom: 80 }}><Mask p={prog(f, 10 + i * 8, 26 + i * 8, p3)}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 64, color: '#fff' }}>{t}</div></Mask>
      {sub && <Mask p={prog(f, 14 + i * 8, 30 + i * 8, p3)}><div style={{ fontFamily: mono, fontSize: 26, letterSpacing: 4, color: '#e6e0d4', marginTop: 6 }}>{sub}</div></Mask>}</div>))}
  </AbsoluteFill></Ground>); };
const Tower = ({ s, collapse }) => { const f = useCurrentFrame();
  const blocks = [0, 1, 2]; const fall = collapse ? prog(f, 6, 40, Easing.inOut(Easing.exp)) : 0;
  return (<Ground tone={collapse ? 'dark' : 'paris'}><AbsoluteFill style={{ opacity: out2(f, s.durF) }}>
    <div style={{ position: 'absolute', left: 660, top: 820, width: 600, height: 120, background: collapse ? '#e8e3da' : '#151417', color: collapse ? '#151417' : '#fff', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: sans, fontWeight: 700, fontSize: 44 }}>TRUE: both in Paris</div>
    {blocks.map((i) => { const p = collapse ? 1 : interpolate(f - 8 - i * 10, [0, 14], [0, 1], { ...clamp, easing: p3 }); const wob = collapse ? 0 : Math.sin((f + i * 9) / 7) * (2 + i * 1.6) * p;
      const dx = fall * (i % 2 ? 1 : -1) * (180 + i * 160), dy = fall * (420 + i * 140 - (2 - i) * 40), rot = fall * (i % 2 ? 1 : -1) * (40 + i * 25);
      return (<div key={i} style={{ position: 'absolute', left: 700 + (i % 2) * 30, top: 690 - i * 130 - (1 - p) * 300, width: 520, height: 120, border: `4px solid ${collapse ? '#cfc8bb' : '#3A3835'}`, background: collapse ? 'rgba(20,20,22,0.6)' : '#fff',
        display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: mono, fontWeight: 600, fontSize: 48, letterSpacing: 8, color: collapse ? '#cfc8bb' : '#3A3835', opacity: p * (1 - 0.6 * fall),
        transform: `translate(${dx}px, ${dy}px) rotate(${wob + rot}deg)` }}>CLAIM</div>); })}
    {collapse && <div style={{ position: 'absolute', left: 0, right: 0, top: 220, textAlign: 'center', opacity: prog(f, 24, 40, p3) }}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 110, color: K.ink }}>it isn’t real.</div></div>}
  </AbsoluteFill></Ground>); };
const IsItReal = ({ s }) => (<Ground tone="black"><Center><Words text="So. *Is it real?*" size={130} durF={s.durF} accent={K.ink} timesF={syncTimes('So. Is it real?', s.words)} /></Center></Ground>);
// ---------- 09 ----------
const ROWS = { title: ['WHAT WE ACTUALLY KNOW', null], who: ['Jaden Smith · Michèle Lamy: no statement (mid-November 2026)', null], rel: ['Relationship', 'NOT CONFIRMED'], eng: ['Engagement', 'NOT CONFIRMED'], prop: ['Property deal', 'NOT CONFIRMED'] };
const Checklist = ({ s }) => { const st = useState2(s); const f = st.f; const items = st.arg.split('|');
  return (<Ground tone="dark"><AbsoluteFill style={{ opacity: out2(f, s.durF) }}><div style={{ position: 'absolute', left: 200, top: 150, width: 1520 }}>
    {items.map((k, i) => { const a = st.at[Math.max(0, st.args.findIndex((x) => x.split('|').includes(k)))]; const p = prog(f, a, a + 14, p3); const [t, v] = ROWS[k];
      return (<div key={k} style={{ display: 'flex', alignItems: 'center', height: i === 0 ? 150 : 150, borderBottom: i ? '1px solid rgba(244,241,234,0.15)' : 'none' }}>
        <Mask p={p}><div style={{ fontFamily: i ? sans : mono, fontWeight: i ? 500 : 600, fontSize: i === 0 ? 46 : i === 1 ? 42 : 62, letterSpacing: i ? 0 : 8, color: i ? K.ink : K.gold }}>{t}</div></Mask>
        {v && <div style={{ marginLeft: 'auto' }}><NStamp text={v} size={46} col="#CFC8BB" delayF={a + 8} /></div>}</div>); })}</div></AbsoluteFill></Ground>); };
const Headline = ({ s, which }) => { const f = useCurrentFrame(); const p = prog(f, 0, 14, expo);
  const H = { parade: ['PARADE', 'None of it had been backed up.', 'Parade reported none of the claims were backed up'], fashiontimes: ['FASHION TIMES', 'The “couple” photos: fake or AI-generated.', 'Fashion Times reported the photos as fake or AI-generated'] }[which];
  return (<Ground tone="dark"><Center><div style={{ width: 1400, background: K.paper, padding: '70px 90px', transform: `translateY(${(1 - p) * 120}px)`, opacity: p * out2(f, s.durF), boxShadow: '0 40px 100px rgba(0,0,0,0.6)' }}>
    <Label size={30} color="#6c675e">{H[0]} · recreated headline</Label><div style={{ height: 2, background: '#151417', margin: '18px 0 30px' }} />
    <Mask p={prog(f, 8, 24, p3)}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 84, lineHeight: 1.1, color: '#151417' }}>{H[1]}</div></Mask></div></Center></Ground>); };
const Claim80 = ({ s }) => { const f = useCurrentFrame();
  return (<Ground tone="dark"><Center><div style={{ textAlign: 'left', opacity: out2(f, s.durF) }}>
    {['80% of her properties?', 'Source: anonymous posts.', 'Documents: none.'].map((t, i) => <Mask key={i} p={prog(f, 4 + i * 16, 20 + i * 16, p3)}><div style={{ fontFamily: sans, fontWeight: i ? 500 : 700, fontSize: i ? 72 : 104, color: i ? '#d6d0c4' : K.ink, marginTop: i ? 22 : 0 }}>{t}</div></Mask>)}
    <div style={{ marginTop: 50 }}><NStamp text="CLAIM" size={60} col="#CFC8BB" delayF={40} /></div></div></Center></Ground>); };
const Senpai = ({ s, end }) => { const f = useCurrentFrame(); const a = prog(f, 0, 16, expo); const sc = 1.0 + 0.04 * prog(f, 0, s.durF);
  return (<Ground tone="dark"><Center><div style={{ transform: `scale(${sc})`, opacity: a * (end ? 1 : out2(f, s.durF)), textAlign: 'center' }}>
    <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 170, letterSpacing: 26, color: K.ink }}>SENPAI</div>
    <div style={{ height: 3, width: 280 * a, background: K.pink, margin: '10px auto 24px' }} />
    <Label size={30} color={K.mute}>{end ? 'what’s real and what isn’t' : 'with Amuse'}</Label></div>
    {end && <div style={{ display: 'flex', gap: 80, marginTop: 90, opacity: prog(f, 20, 40, p3) }}>{[0, 1].map((i) => <div key={i} style={{ width: 620, height: 349, border: '2px solid rgba(244,241,234,0.35)', borderRadius: 10 }} />)}</div>}
  </Center></Ground>); };

export const Gfx = ({ s }) => {
  const k = (s.kind || '').split('=')[0]; const arg = (s.kind || '').split('=').slice(1).join('=');
  switch (k) {
    case 'split28': return <Split28 s={s} />; case 'xstack': return <XStack s={s} />; case 'kinetic': return <KineticBeat s={s} />;
    case 'lamytl': return <LamyTL s={s} />; case 'married': return <Ground tone="black"><Center><Married durF={s.durF} /></Center></Ground>; case 'rewind': return <Rewind s={s} />;
    case 'award': return <Award s={s} />; case 'nextwill': return <NextWill s={s} />; case 'razzie': return <Razzie s={s} />; case 'fourteen': return <Fourteen s={s} />;
    case 'tweets': return <Tweets s={s} />; case 'early': return <Early s={s} />; case 'label': return <LabelType s={s} />;
    case 'headlines': return <Headlines s={s} />; case 'sarcasm': return <Sarcasm s={s} />; case 'blankpost': return <BlankPost s={s} />;
    case 'hoax': return <Hoax s={s} />; case 'fakestack': return <FakeStack s={s} />; case 'mappin': return <MapPin s={s} />; case 'map': return <MapPin s={s} from />;
    case 'announce': return <Announce s={s} />;
    case 'splitcall': return <PanelPair s={s} left={`assets/jaden-smith/img/${s.photos[0]}.jpg`} right={`assets/jaden-smith/img/${s.photos[1]}.jpg`} lt="Worst Actor, 2013" lsub="AGE 14" rt="Creative Director, 2025" rsub="CHRISTIAN LOUBOUTIN" ldesat />;
    case 'parissplit': return <PanelPair s={s} left={`assets/jaden-smith/img/${s.photos[0]}.jpg`} right={s.panel} lt="he’s in Paris" lsub="LOUBOUTIN · PARIS · 2026" rt="she’s in Paris" rsub="RICK OWENS SS27 · PARIS · 2026" />;
    case 'tower': return <Tower s={s} collapse={arg === 'collapse'} />; case 'isitreal': return <IsItReal s={s} />;
    case 'checklist': return <Checklist s={s} />; case 'headline': return <Headline s={s} which={arg} />; case 'claim80': return <Claim80 s={s} />;
    case 'senpai': return <Senpai s={s} />; case 'endscreen': return <Senpai s={s} end />;
    default: return <Ground tone="dark"><Center><Label size={40} color="#fff">{s.kind}</Label></Center></Ground>;
  }
};
export const VideoTitleJ = ({ s }) => (<Ground tone="dark"><Center><div style={{ maxWidth: 1560 }}>
  <Words text={'Jaden Smith & Michèle Lamy *“Engaged”?*|The Truth About Will Smith’s Son'} size={84} durF={s.durF} stagger={0.06} accent={K.pink} /></div></Center></Ground>);
export const VerdictCover = ({ durF }) => { const f = useCurrentFrame();
  return (<Ground tone="dark"><Center><div style={{ maxWidth: 1400, textAlign: 'center' }}><Label size={30} color={K.gold}>ABC 10 News · Fact or Fiction · verdict</Label>
    <div style={{ marginTop: 30, fontFamily: serif, fontWeight: 600, fontSize: 76, lineHeight: 1.2, color: K.ink }}>“Numerous fact checkers confirmed there is zero truth to the claims.”</div></div></Center></Ground>); };
