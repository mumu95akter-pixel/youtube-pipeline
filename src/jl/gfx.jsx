import React from 'react';
import { AbsoluteFill, Img, OffthreadVideo, interpolate, random, staticFile, useCurrentFrame, useVideoConfig, Easing } from 'remotion';
import { C, sans, serif, mono, Words, syncTimes, useEnv, Photo, Paper, Stamp, FilePage, Folder, Center, Ground, Label, fmt, prog, p3, expo, backOut, sine, clamp, useState2, STARS } from './kit.jsx';
import { LensHead, Particles } from './three.jsx';

const T = ({ s }) => s.durF;
// ---------------- kinetic text / lists ----------------
const Kinetic = ({ s, arg, size }) => {
  const n = arg.replace(/\|/g, ' ').split(/\s+/).length;
  const sz = size || (n > 9 ? 78 : n > 5 ? 96 : 120);
  return <Center><Words text={arg} size={sz} durF={s.durF} timesF={syncTimes(arg.replace(/\*/g, ''), s.words)} weight={600} /></Center>;
};
const List = ({ s }) => {
  const st = useState2(s); const items = st.arg.split('|'); const f = st.f;
  const firstSeen = items.map((it) => { const k = st.args.findIndex((a) => a.split('|').includes(it)); return st.at[Math.max(0, k)]; });
  const out = interpolate(f, [s.durF - 10, s.durF], [1, 0], clamp);
  return (
    <Center><div style={{ display: 'flex', flexDirection: 'column', gap: 18, alignItems: 'flex-start', opacity: out }}>
      {items.map((it, i) => {
        const p = prog(f, firstSeen[i] + i * 0 , firstSeen[i] + 14, p3); const acc = it.startsWith('*');
        return (<div key={i} style={{ overflow: 'hidden' }}><div style={{ transform: `translateY(${(1 - p) * 110}%)`, fontFamily: sans, fontWeight: 600, fontSize: items.length > 4 ? 72 : 92, color: acc ? C.amber : C.ink }}>
          {acc && <span style={{ display: 'inline-block', width: 12, height: 12, borderRadius: 6, background: C.amber, marginRight: 24, verticalAlign: 'middle' }} />}{it.replace(/\*/g, '')}</div></div>);
      })}
    </div></Center>
  );
};
// ---------------- quote card (per word, synced) ----------------
export const QuoteCard = ({ s }) => {
  const words = s.quote.split(/\s+/).filter(Boolean); const n = words.length;
  const size = n > 18 ? 58 : n > 10 ? 70 : n > 4 ? 88 : 130;
  const txt = '“' + s.quote + '”';
  return <Center><div style={{ maxWidth: 1460 }}><Words text={txt} size={size} family={serif} durF={s.durF} timesF={syncTimes(txt, s.words)} weight={600} /></div></Center>;
};
// ---------------- cards ----------------
export const FileCard = ({ s }) => {
  const f = useCurrentFrame(); const [a, b] = (s.title || 'FILE|').split('|');
  const x = interpolate(f, [0, 16], [-1300, 0], { ...clamp, easing: expo }); const out = interpolate(f, [s.durF - 9, s.durF], [0, 1400], { ...clamp, easing: Easing.in(Easing.quad) });
  return (
    <Ground grade="warm"><Center>
      <div style={{ transform: `translateX(${x + out}px) rotate(-1.5deg)` }}>
        <div style={{ position: 'relative', width: 980, height: 520 }}>
          <div style={{ position: 'absolute', left: 40, top: -58, width: 340, height: 74, background: C.manilaDark, borderRadius: '14px 14px 0 0' }} />
          <div style={{ position: 'absolute', inset: 0, background: `linear-gradient(180deg, ${C.manila}, #C3A469)`, borderRadius: 14, boxShadow: '0 40px 100px rgba(0,0,0,0.6)' }}>
            <div style={{ position: 'absolute', left: 80, top: 90, fontFamily: sans, fontWeight: 700, fontSize: 210, color: C.paperInk, letterSpacing: -4 }}>{a}</div>
            <div style={{ position: 'absolute', left: 88, top: 350, fontFamily: mono, fontWeight: 600, fontSize: 52, letterSpacing: 10, color: '#3d3220', textTransform: 'uppercase' }}>{b}</div>
          </div>
        </div>
      </div>
    </Center></Ground>
  );
};
export const ChapterCard = ({ s }) => {
  const f = useCurrentFrame(); const y = interpolate(f, [2, 22], [105, 0], { ...clamp, easing: expo }) + interpolate(f, [s.durF - 11, s.durF], [0, -105], { ...clamp, easing: Easing.in(Easing.quad) });
  const l = interpolate(f, [5, 28], [0, 1], { ...clamp, easing: expo }) * interpolate(f, [s.durF - 11, s.durF], [1, 0], clamp);
  return (<AbsoluteFill style={{ background: '#080807', justifyContent: 'center', alignItems: 'center' }}><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
    <div style={{ overflow: 'hidden', paddingBottom: 10 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 600, fontSize: 80, color: C.ink, letterSpacing: -0.5 }}>{s.title}</div></div>
    <div style={{ height: 2, width: 240 * l, background: C.gold }} /></div></AbsoluteFill>);
};
export const VideoTitle = ({ s }) => (
  <Ground grade="cold"><Center><div style={{ maxWidth: 1500 }}><Words text={"What Happened to *Jennifer Lawrence's Face?*|And 19 More Stars"} size={86} durF={s.durF} stagger={0.06} /></div></Center></Ground>
);
const Senpai = ({ s, end }) => {
  const f = useCurrentFrame(); const a = prog(f, 0, 16, expo); const sc = 1.0 + 0.04 * prog(f, 0, s.durF);
  return (<Ground grade="cold"><Center><div style={{ transform: `scale(${sc})`, opacity: a * interpolate(f, [s.durF - 10, s.durF], [1, 0], clamp), textAlign: 'center' }}>
    <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 170, letterSpacing: 26, color: C.ink }}>SENPAI</div>
    <div style={{ height: 3, width: 280 * a, background: C.amber, margin: '10px auto 24px' }} />
    <Label size={30} color={C.mute}>{end ? 'thanks for watching' : 'with Amuse'}</Label></div></Center></Ground>);
};
const EndScreen = ({ s }) => {
  const f = useCurrentFrame(); const a = prog(f, 0, 30, p3);
  return (<Ground grade="warm"><AbsoluteFill style={{ opacity: a }}>
    <div style={{ position: 'absolute', left: 140, top: 150, fontFamily: sans, fontWeight: 700, fontSize: 92, color: C.ink }}>SENPAI</div>
    <div style={{ position: 'absolute', left: 140, top: 270, fontFamily: sans, fontSize: 40, color: C.mute }}>Which file would you put her in? Tell me in the comments.</div>
    {[0, 1].map((i) => (<div key={i} style={{ position: 'absolute', left: 140 + i * 860, top: 420, width: 800, height: 450, border: `2px solid ${C.line}`, borderRadius: 18, display: 'flex', alignItems: 'center', justifyContent: 'center' }}><Label size={28}>{i ? 'next video' : 'subscribe'}</Label></div>))}
  </AbsoluteFill></Ground>);
};
// ---------------- 01 ----------------
const Social = ({ s }) => {
  const st = useState2(s); const reddit = st.arg === 'reddit'; const f = st.local;
  const target = reddit ? 4000 : 2500000; const n = target * prog(f, 6, 46, sine); const env = useEnv(s.durF);
  return (<Center><div style={{ opacity: env, transform: `translateY(${(1 - prog(f, 0, 14, p3)) * 40}px)` }}>
    <div style={{ width: 920, borderRadius: 26, background: '#15191f', border: '1px solid #2a3038', padding: 46, boxShadow: '0 30px 90px rgba(0,0,0,0.6)' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 20 }}><div style={{ width: 64, height: 64, borderRadius: 32, background: '#2c333d' }} />
        <div><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 30, color: C.ink }}>{reddit ? 'r/popculture · thread' : 'a viral post'}</div><div style={{ fontFamily: sans, fontSize: 24, color: C.mute }}>{reddit ? 'Oct 2026' : 'Oct 27-28, 2026'}</div></div></div>
      <div style={{ fontFamily: sans, fontSize: 40, color: C.ink, margin: '34px 0' }}>{reddit ? '“What happened to Jennifer Lawrence’s face?”' : '“She’s unrecognizable.”'}</div>
      <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 96, color: C.amber, fontVariantNumeric: 'tabular-nums' }}>{reddit ? fmt(n) : (n / 1e6).toFixed(1) + 'M'} <span style={{ fontSize: 42, color: C.mute, fontWeight: 500 }}>{reddit ? 'comments' : 'views'}</span></div>
      <Label size={20} style={{ marginTop: 18 }}>Recreated card · no real usernames</Label>
    </div></div></Center>);
};
const Split = ({ s, photos }) => {
  const st = useState2(s); const f = st.f; const rightOn = st.arg === 'confident' ? prog(st.local, 0, 16, p3) : 0;
  const a = prog(f, 0, 14, p3);
  return (<AbsoluteFill style={{ flexDirection: 'row', opacity: useEnv(s.durF) }}>
    <div style={{ flex: 1, position: 'relative', overflow: 'hidden', opacity: 0.55 + 0.45 * (1 - rightOn * 0.6), transform: `translateX(${(1 - a) * -80}px)` }}>
      {photos && photos[0] && <Photo src={photos[0]} style={{ filter: 'saturate(0.9)' }} />}<AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(0,0,0,0.75), rgba(0,0,0,0) 55%)' }} />
      <div style={{ position: 'absolute', left: 70, bottom: 80 }}><Label size={34} color={C.ink}>Her words</Label><div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 10 }}>Botox · surgery · a facelift someday</div></div></div>
    <div style={{ width: 4, background: C.amber }} />
    <div style={{ flex: 1, position: 'relative', background: '#11161c', opacity: 0.5 + 0.5 * rightOn, transform: `translateX(${(1 - a) * 80}px)` }}>
      <Center><div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>{[0, 1, 2, 3].map((i) => (<div key={i} style={{ width: 640, height: 92, borderRadius: 16, background: '#1c232c', opacity: prog(st.local, i * 4, i * 4 + 10, p3) * (st.arg === 'confident' ? 1 : 0.5) }} />))}</div></Center>
      <div style={{ position: 'absolute', left: 70, bottom: 80 }}><Label size={34} color={C.ink}>The internet's eyes</Label><div style={{ fontFamily: sans, fontSize: 40, color: C.ink, marginTop: 10 }}>a lot of very confident people</div></div></div>
  </AbsoluteFill>);
};
const NAMES19 = ['Jennifer Grey', 'Heidi Montag', 'Bella Hadid', 'Khloé Kardashian', 'Megan Fox', 'Chrissy Teigen', 'Courteney Cox', 'Melanie Griffith', 'Kristin Davis', 'Ariana Grande', 'Simon Cowell', 'Kylie Jenner', 'Linda Evangelista', 'Renée Zellweger', 'Erin Moriarty', 'Zac Efron', 'Madonna', 'Nicole Kidman', 'Meg Ryan'];
const Grid19 = ({ s }) => { const f = useCurrentFrame(); const env = useEnv(s.durF);
  return (<Center><div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 380px)', gap: 16, opacity: env }}>{NAMES19.map((n, i) => (<div key={n} style={{ opacity: prog(f, i * 2, i * 2 + 8, p3), border: `1px solid ${C.line}`, borderRadius: 10, padding: '14px 18px', fontFamily: mono, fontSize: 26, color: C.ink }}>{n}</div>))}</div></Center>); };
const NoCount = ({ s }) => { const f = useCurrentFrame(); const env = useEnv(s.durF);
  return (<Center><div style={{ opacity: env, display: 'flex', flexDirection: 'column', gap: 40, alignItems: 'center' }}>{['COUNTDOWN', 'RANKED WORST TO BEST'].map((w, i) => { const sp = prog(f, 30 + i * 22, 44 + i * 22, p3);
    return (<div key={w} style={{ position: 'relative', fontFamily: sans, fontWeight: 700, fontSize: 110, color: C.ink, opacity: prog(f, i * 8, i * 8 + 12, p3) * (1 - 0.5 * sp) }}>{w}<div style={{ position: 'absolute', left: -10, top: '52%', height: 10, width: `${sp * 104}%`, background: C.amber }} /></div>); })}</div></Center>); };
// four folders (01 fan / labels / which; 17 verdict; 19 close)
const LABELS = ['Said yes', 'Undid it', 'Wrongly accused', 'Said nothing'];
const Folders4 = ({ s, photos, mode }) => {
  const st = useState2(s); const f = st.f; const a = st.arg;
  const lifted = { '1-2': [1, 1, 0, 0], '3': [1, 1, 1, 0], '4': [1, 1, 1, 1], which: [1, 1, 1, 1], fan: [0, 0, 0, 0] }[a] || [1, 1, 1, 1];
  return (<Center><div style={{ position: 'relative', width: 1700, height: 700, opacity: useEnv(s.durF) }}>
    {a === 'which' && photos && photos[0] && (<div style={{ position: 'absolute', left: 700, top: -10, width: 300, height: 360, opacity: prog(st.local, 0, 14, p3), transform: `translateY(${(1 - prog(st.local, 0, 16, p3)) * -60}px)` }}>
      <div style={{ width: '100%', height: '100%', border: '8px solid #f1ebdf', boxShadow: '0 20px 60px rgba(0,0,0,0.6)' }}><Photo src={photos[0]} /></div>
      <div style={{ marginTop: 14, textAlign: 'center' }}><Label size={30} color={C.amber}>→ FILE ?</Label></div></div>)}
    {LABELS.map((lb, i) => { const p = prog(f, i * 3, i * 3 + 18, expo); const lift = lifted[i] ? prog(f - (st.at[Math.max(0, st.args.findIndex((x) => (({ '1-2': [0, 1], '3': [2], '4': [3] })[x] || []).includes(i)))] || 0), 0, 12, p3) : 0;
      return (<div key={i} style={{ position: 'absolute', left: 30 + i * 420, top: (a === 'which' ? 400 : 240) - 30 * lift, transform: `translateY(${(1 - p) * 500}px) rotate(${(i - 1.5) * 3 * (1 - p)}deg)` }}><Folder n={i + 1} label={lb} w={360} h={250} /></div>); })}
  </div></Center>);
};
const Locked = ({ s }) => {
  const st = useState2(s); const a = st.arg; const opening = a.endsWith('open'); const f = st.local;
  const items = [{ n: 1, t: 'damage no doctor could reverse' }, { n: 2, t: a === '2b' || a === '2open' ? 'a photo ten years old' : 'same host · same accusation' }];
  const show = a.startsWith('1') ? [items[0]] : a.startsWith('2') && opening ? [items[1]] : items;
  return (<Center><div style={{ display: 'flex', gap: 120, opacity: useEnv(s.durF) }}>{show.map((it, i) => (<div key={i} style={{ transform: `translateY(${(1 - prog(st.f, i * 6, i * 6 + 16, p3)) * 80}px)`, opacity: prog(st.f, i * 6, i * 6 + 12) }}>
    <Folder n={opening ? null : '?'} label={it.t} w={520} h={340} lock={!opening || f < 10} open={opening ? prog(f, 10, 34, p3) : 0}>{opening && <Paper style={{ height: 300, padding: 30 }}><Label size={22} color="#6b655b">Opened</Label><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 40, marginTop: 14 }}>{it.t}</div></Paper>}</Folder></div>))}</div></Center>);
};
// ---------------- 02 ----------------
const Silh = ({ w = 120, tint = '#9a9184' }) => (<svg width={w} height={w * 1.25} viewBox="0 0 100 125"><rect width="100" height="125" fill="#e9e3d6" /><circle cx="50" cy="48" r="22" fill={tint} /><path d="M14 125c4-30 18-44 36-44s32 14 36 44z" fill={tint} /></svg>);
const BeforeAfter = ({ s }) => { const f = useCurrentFrame(); return (<Center><div style={{ display: 'flex', gap: 80, opacity: useEnv(s.durF) }}>{['BEFORE', 'AFTER'].map((l, i) => (<div key={l} style={{ textAlign: 'center', transform: `translateY(${(1 - prog(f, i * 6, i * 6 + 16, p3)) * 60}px)` }}><div style={{ padding: 14, background: '#f1ebdf', boxShadow: '0 20px 60px rgba(0,0,0,0.5)' }}><Silh w={400} tint={i ? '#8d857a' : '#a39a8c'} /></div><Label size={34} color={C.ink} style={{ marginTop: 24 }}>{l}</Label></div>))}</div></Center>); };
const NameCard = ({ arg, s }) => { const [n, r] = arg.split('|'); const f = useCurrentFrame();
  return (<Center><div style={{ opacity: useEnv(s.durF), textAlign: 'center' }}><div style={{ width: 230, height: 230, borderRadius: 115, border: `2px solid ${C.line}`, margin: '0 auto 36px', display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: sans, fontSize: 80, color: C.mute }}>RJ</div>
    <Words text={n} size={96} durF={s.durF} /><div style={{ fontFamily: sans, fontSize: 40, color: C.mute, marginTop: 10, opacity: prog(f, 12, 26) }}>{r}</div><Label size={20} style={{ marginTop: 26 }}>no verified photo · name card</Label></div></Center>); };
// 40 photo tiles (two illustrated people) sorted into piles (FLIP)
const pileLayout = (mode, i) => {
  const who = i % 2; const k = Math.floor(i / 2);
  if (mode === 'deal' || mode === 'two' || mode === 'dutch') { const c = i % 8, r = Math.floor(i / 8); return [-735 + c * 210, -330 + r * 165, 0]; }
  const piles = { '9': 9, '16': 16, '2': 2, split5: 5, callback: 2, years: 2 }[mode] || 9; const p = mode === '2' || mode === 'callback' || mode === 'years' ? who : (i * 7) % piles;
  const cols = Math.min(piles, piles > 8 ? 6 : piles); const px = -((cols - 1) * 290) / 2 + (p % cols) * 290; const py = piles > 6 ? -180 + Math.floor(p / cols) * 330 : 0;
  return [px + (random('jx' + i) - 0.5) * 30, py + (random('jy' + i) - 0.5) * 30 + (i % 4) * -6, (random('r' + i) - 0.5) * 16];
};
const Piles = ({ s }) => {
  const st = useState2(s); const mode = st.arg; const prev = st.i > 0 ? st.args[st.i - 1] : mode; const p = prog(st.local, 0, 22, sine);
  const tint = mode !== 'deal'; const env = useEnv(s.durF);
  return (<AbsoluteFill style={{ opacity: env }}><Center>
    {Array.from({ length: 40 }).map((_, i) => { const a = pileLayout(prev, i), b = pileLayout(mode, i); const deal = st.i === 0 ? prog(st.f, i * 0.8, i * 0.8 + 12, p3) : 1;
      return (<div key={i} style={{ position: 'absolute', transform: `translate(${a[0] + (b[0] - a[0]) * p}px, ${(a[1] + (b[1] - a[1]) * p) + (1 - deal) * 700}px) rotate(${a[2] + (b[2] - a[2]) * p}deg)`, padding: 6, background: '#f4efe4', boxShadow: '0 6px 18px rgba(0,0,0,0.45)' }}>
        <Silh w={110} tint={tint ? (i % 2 ? '#8a7f70' : '#6f8796') : '#9b9286'} /></div>); })}
  </Center>
  <div style={{ position: 'absolute', left: 0, right: 0, bottom: 70, textAlign: 'center' }}><Label size={32} color={C.ink}>{{ deal: '40 photos · sort them, one pile per person', two: 'only 2 people', dutch: '2 Dutch women', '9': 'strangers: 9 people', '16': 'some: 16 piles', '2': 'people who knew them: 2', split5: 'one woman → four or five', callback: 'think back to the Dutch experiment', years: 'same person, different years' }[mode]}</Label><Label size={18} style={{ marginTop: 10 }}>Illustration · Jenkins et al. 2011</Label></div>
  </AbsoluteFill>);
};
const LENS = { near: [0.3, 'selfie distance · ~1 ft'], pull: [1.5, '5 ft'], flat: [6, 'long telephoto'], madonna: [6, 'long lens'], recall: [0.3, 'selfie distance · ~1 ft'] };
const Lens3D = ({ s }) => {
  const st = useState2(s); const mode = st.arg; const f = st.f;
  let dist;
  if (s.scene === 2) { const t1 = st.at[1] ?? s.durF, t2 = st.at[2] ?? s.durF; dist = f < t1 ? 0.3 : f < t2 ? 0.3 + 1.2 * prog(f, t1, t1 + 45, sine) : 1.5 + 4.5 * prog(f, t2, t2 + 30, sine); }
  else if (mode === 'madonna') dist = 1.2 + 4.8 * prog(f, 10, 70, sine); else dist = 0.3 + 1.2 * prog(f, 25, 90, sine);
  const label = dist < 0.8 ? 'selfie distance · ~1 ft' : dist < 2.5 ? '5 ft' : 'long telephoto lens';
  return (<AbsoluteFill style={{ opacity: useEnv(s.durF) }}><Ground grade="minimal" />
    <AbsoluteFill><LensHead dist={dist} yaw={0.3} /></AbsoluteFill>
    <div style={{ position: 'absolute', left: 120, top: 120 }}><Label size={30} color={C.amber}>{label}</Label><div style={{ fontFamily: mono, fontSize: 24, color: C.mute, marginTop: 10 }}>camera {dist.toFixed(1)} m away · same framing</div></div>
    {(s.scene === 2 && dist < 0.6 && st.i >= 1) && <div style={{ position: 'absolute', right: 140, top: 430, fontFamily: sans, fontWeight: 700, fontSize: 70, color: C.ink }}>~30% wider nose</div>}
    <Label size={18} style={{ position: 'absolute', left: 120, bottom: 80 }}>Illustration · one neutral 3D head (not a real person)</Label></AbsoluteFill>);
};
const Evidence = ({ s }) => { const st = useState2(s); const n = +st.arg || 0; const it = ['Their own words', 'A medical record', 'A lawsuit', 'A date that checks out'];
  return (<Center><Paper style={{ width: 1100, padding: '50px 70px', borderRadius: 6, opacity: useEnv(s.durF) }}><Label size={24} color="#6b655b">Evidence we accept</Label>
    {it.map((x, i) => (<div key={x} style={{ display: 'flex', alignItems: 'center', gap: 26, marginTop: 26, opacity: i < n ? 1 : 0.18 }}><div style={{ width: 40, height: 40, border: `3px solid ${C.paperInk}`, borderRadius: 6, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 30 }}>{i < n ? '✓' : ''}</div><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 52 }}>{x}</div></div>))}
    <div style={{ marginTop: 34, fontFamily: sans, fontSize: 34, color: '#7a2a20', opacity: 0.0 }} /><div style={{ fontFamily: mono, fontSize: 24, color: '#6b655b', marginTop: 30 }}>A side-by-side photo is a clue, not a confession.</div></Paper></Center>); };
// ---------------- 03-07 ----------------
const StatPhoto = ({ s, photos, arg }) => { const f = useCurrentFrame(); const n = 6 * prog(f, 8, 50, sine); const kb = 1 + 0.05 * prog(f, 0, s.durF);
  return (<AbsoluteFill><AbsoluteFill style={{ transform: `scale(${kb})` }}>{photos[0] && <Photo src={photos[0]} />}</AbsoluteFill><AbsoluteFill style={{ background: 'linear-gradient(90deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.7))' }} />
    <div style={{ position: 'absolute', right: 120, bottom: 120, textAlign: 'right', opacity: useEnv(s.durF) }}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 170, color: C.amber, fontVariantNumeric: 'tabular-nums' }}>${n.toFixed(0)}M</div><Label size={30} color={C.ink}>budget · one of the biggest hits of the decade</Label></div></AbsoluteFill>); };
const PageWithState = ({ s, photos, claim }) => {
  const st = useState2(s); const star = (s.kind.split('=')[1] || '').split('+')[0]; const f = st.f; const p = prog(f, 0, 18, expo);
  const nodeb = st.args.some((a) => a.includes('nodebate')) && st.f >= st.at[st.args.findIndex((a) => a.includes('nodebate'))];
  const claimTxt = claim ? ({ zell: 'eye surgery', moriarty: 'extreme plastic surgery', efron: 'jaw filler / implants', madonna: 'a whole new face', kidman: 'Botox (2007: "completely natural")', ryan: 'a changed smile' }[star] || 'surgery') : null;
  return (<Center><div style={{ transform: `translateY(${(1 - p) * 300}px) rotate(${-1.2 + (1 - p) * 4}deg)`, opacity: useEnv(s.durF) }}>
    <div style={{ position: 'relative' }}><FilePage star={star} photo={photos[0]} claim={claimTxt} extra={nodeb && <div style={{ marginTop: 26, fontFamily: mono, fontSize: 26, color: '#4a463f' }}>NO SIDE-BY-SIDE DEBATE · SHE TOLD US</div>} />
      {(s.stamps || []).map(([sf, w], k) => (f >= sf ? <div key={k} style={{ position: 'absolute', right: 60 + k * 40, bottom: 70 + k * 150 }}><Stamp text={w} size={70} rot={-8 + k * 5} delayF={sf} /></div> : null))}</div></div></Center>);
};
const Checklist = ({ s }) => { const st = useState2(s); const n = +st.arg || 0; const f = st.f;
  const items = ['Mini brow lift', 'Botox', 'Fat injected into cheeks', 'Nose job revision', 'Chin reduction', 'Ears pinned back', 'Liposuction', 'Breast augmentation', 'Neck', 'Back / waist'];
  return (<Center><div style={{ opacity: useEnv(s.durF) }}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 64, color: C.ink, marginBottom: 30 }}>10 procedures · <span style={{ color: C.amber }}>1 operation</span> <span style={{ fontFamily: mono, fontSize: 30, color: C.mute }}>Nov 2009</span></div>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 640px)', columnGap: 60, rowGap: 14 }}>{items.map((x, i) => { const on = i < n; const k = st.args.findIndex((a) => +a > i); const t0 = st.at[Math.max(0, k)] || 0; const p = on ? prog(f, t0 + (i % 2) * 2.4, t0 + (i % 2) * 2.4 + 8, p3) : 0;
      return (<div key={x} style={{ display: 'flex', alignItems: 'center', gap: 20, fontFamily: sans, fontSize: 40, color: C.ink, opacity: 0.25 + 0.75 * p }}><div style={{ width: 34, height: 34, border: `3px solid ${C.ink}`, borderRadius: 6, textAlign: 'center', lineHeight: '28px', color: C.amber }}>{p > 0.5 ? '✓' : ''}</div>{x}</div>); })}</div>
    <Label size={18} style={{ marginTop: 26 }}>As listed in her own interviews (People, Jan 2010)</Label></div></Center>); };
const GoldenRatio = ({ s }) => { const st = useState2(s); const f = st.f; const d = prog(f, 4, 50, sine);
  return (<Center><div style={{ position: 'relative', opacity: useEnv(s.durF) }}>
    <svg width="760" height="900" viewBox="0 0 760 900"><ellipse cx="380" cy="430" rx="250" ry="330" fill="none" stroke={C.ink} strokeOpacity="0.6" strokeWidth="3" />
      <circle cx="290" cy="380" r="22" fill="none" stroke={C.ink} strokeOpacity="0.5" strokeWidth="3" /><circle cx="470" cy="380" r="22" fill="none" stroke={C.ink} strokeOpacity="0.5" strokeWidth="3" />
      <path d="M380 400 L360 520 L400 520" fill="none" stroke={C.ink} strokeOpacity="0.5" strokeWidth="3" /><path d="M320 600 Q380 630 440 600" fill="none" stroke={C.ink} strokeOpacity="0.5" strokeWidth="3" />
      {[[130, 380, 630, 380], [380, 100, 380, 760], [160, 520, 600, 520], [200, 600, 560, 600], [290, 260, 470, 260]].map((l, i) => <line key={i} x1={l[0]} y1={l[1]} x2={l[0] + (l[2] - l[0]) * d} y2={l[1] + (l[3] - l[1]) * d} stroke={C.gold} strokeWidth="2.5" />)}</svg>
    {st.arg === 'crown' || st.arg === 'edited' ? <div style={{ position: 'absolute', top: 40, left: '50%', transform: `translate(-50%, ${-60 * prog(st.local, 0, 24, sine)}px)`, opacity: st.arg === 'edited' ? 0.3 : 1 }}><Label size={30} color={C.amber}>“most beautiful”</Label></div> : null}
    {st.arg === 'edited' && <div style={{ position: 'absolute', bottom: 60, left: 0, right: 0, textAlign: 'center' }}><Label size={34} color={C.ink}>surgically edited at 14</Label></div>}
    <Label size={18} style={{ position: 'absolute', bottom: 10, left: 0, right: 0, textAlign: 'center' }}>Illustration · neutral diagram, not her face</Label></div></Center>); };
const HEAD = { hadid2019: ['UK press, 2019', 'Bella Hadid has the world’s most mathematically beautiful face, says surgeon'], variety: ['Variety · 2016', 'Renée Zellweger: If I Don’t Look Like Myself Anymore, Did I Become a Different Actress?'] };
const Headline = ({ s, arg }) => { const [src, h] = HEAD[arg] || ['', arg]; const f = useCurrentFrame(); const kb = 1 + 0.04 * prog(f, 0, s.durF);
  return (<Center><Paper style={{ width: 1350, padding: '60px 80px', borderRadius: 4, transform: `scale(${kb}) rotate(-0.8deg)`, opacity: useEnv(s.durF) }}><Label size={24} color="#6b655b">{src}</Label><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 70, lineHeight: 1.15, marginTop: 20 }}>{h}</div><Label size={18} color="#6b655b" style={{ marginTop: 30 }}>Recreated headline (not a screenshot)</Label></Paper></Center>); };
const Tweets = ({ s }) => { const st = useState2(s); const f = st.f; const msgs = ['face transplant lol', 'her 3rd face transplant', 'new face who dis', '12th face transplant', 'face transplant season', 'the face transplant era'];
  const cnt = st.arg === '1' ? '1st' : st.arg === '12' ? (st.local < 8 ? '3rd' : '12th') : '12th';
  return (<AbsoluteFill style={{ opacity: useEnv(s.durF) }}>{msgs.map((m, i) => { const p = prog(f, i * 5, i * 5 + 10, backOut); const scatter = st.arg === 'loved' ? prog(st.local, 0, 20, sine) : 0;
    return (<div key={i} style={{ position: 'absolute', left: 300 + (i % 3) * 420 + scatter * (i % 2 ? 300 : -300), top: 180 + Math.floor(i / 3) * 260 + scatter * 80, transform: `scale(${p}) rotate(${(i % 2 ? 3 : -3)}deg)`, opacity: 1 - 0.6 * scatter, width: 400, background: '#15191f', border: '1px solid #2a3038', borderRadius: 18, padding: 26, fontFamily: sans, fontSize: 32, color: C.ink }}>{m}</div>); })}
    <div style={{ position: 'absolute', right: 120, bottom: 110, fontFamily: sans, fontWeight: 700, fontSize: 120, color: C.amber }}>{cnt}</div><Label size={18} style={{ position: 'absolute', left: 120, bottom: 60 }}>Recreated posts (text only)</Label></AbsoluteFill>); };
const TwoLine = ({ s }) => <Center><div style={{ opacity: useEnv(s.durF) }}><Words text={'One nose job.|*Some fillers and Botox in the past.*'} size={84} durF={s.durF} /></div></Center>;
const MedChart = ({ s }) => { const st = useState2(s); const f = st.f; const had = ['Nose job (early 20s)', 'Botox', 'Filler', 'Breast augmentation']; const never = ['Facelift', 'Thread lift', 'Buccal fat removal'];
  const nh = st.arg === 'had' ? 1 : 4; const showNever = st.arg === 'never';
  const col = (title, items, n, t0) => (<div style={{ width: 620 }}><Label size={30} color={C.paperInk}>{title}</Label><div style={{ height: 3, background: C.paperInk, margin: '14px 0 20px' }} />
    {items.map((x, i) => (<div key={x} style={{ fontFamily: sans, fontSize: 46, padding: '10px 0', opacity: i < n ? prog(f, t0 + i * 3, t0 + i * 3 + 8, p3) : 0 }}>{x}</div>))}</div>);
  return (<Center><Paper style={{ padding: '60px 80px', display: 'flex', gap: 90, borderRadius: 6, opacity: useEnv(s.durF) }}>{col('HAD', had, nh, st.at[Math.min(st.i, 1)] - (st.i ? 0 : 0))}{col('NEVER HAD', never, showNever ? 3 : 0, st.at[st.args.indexOf('never')] || 0)}</Paper></Center>); };
const Trap = ({ s, photos }) => { const f = useCurrentFrame(); const p = prog(f, 0, 20, expo);
  return (<Center><div style={{ transform: `translateY(${(1 - p) * 500}px)`, opacity: useEnv(s.durF), textAlign: 'center' }}><div style={{ width: 460, height: 560, border: '10px solid #f1ebdf', boxShadow: '0 30px 80px rgba(0,0,0,0.6)' }}>{photos[0] && <Photo src={photos[0]} />}</div><Label size={40} color={C.amber} style={{ marginTop: 30 }}>→ FILE ?</Label></div></Center>); };
const IGStory = ({ s }) => (<Center><div style={{ width: 560, height: 900, borderRadius: 40, background: 'linear-gradient(160deg,#2a2230,#15121a)', border: '2px solid #3a3340', padding: 50, opacity: useEnv(s.durF), display: 'flex', flexDirection: 'column', justifyContent: 'center' }}>
  <Label size={20}>Instagram story · Sept 2021 (recreated, text only)</Label><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 52, color: C.ink, marginTop: 40 }}>“that Dr. Diamond buccal fat removal thing”</div><div style={{ fontFamily: sans, fontSize: 36, color: C.amber, marginTop: 40 }}>no shame in my Dr. Diamond game</div></div></Center>);
const Buccal = ({ s }) => { const st = useState2(s); const a = st.arg; const pad = a === '0' ? 0 : 1; const out = a === 'out' || a === 'nogrow' || a === 'callback' ? prog(st.local, 0, 30, sine) : 0;
  return (<Center><div style={{ position: 'relative', opacity: useEnv(s.durF) }}><svg width="900" height="760" viewBox="0 0 900 760">
    <path d={`M200 80 Q120 360 ${230 + 40 * out} 560 Q330 700 450 700 Q570 700 ${670 - 40 * out} 560 Q780 360 700 80`} fill="none" stroke={C.ink} strokeWidth="4" strokeOpacity="0.7" />
    <path d="M340 600 Q450 640 560 600" fill="none" stroke={C.ink} strokeWidth="4" strokeOpacity="0.5" />
    {[290, 610].map((x, i) => <ellipse key={i} cx={x + (i ? -20 : 20) * out} cy={470} rx={70 * (1 - out)} ry={48 * (1 - out)} fill={C.amber} fillOpacity={0.75 * pad} />)}
    {out > 0 && <path d="M450 640 L450 700" stroke={C.amber} strokeWidth="4" strokeDasharray="8 8" />}</svg>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: -10, textAlign: 'center' }}><Label size={30} color={C.ink}>{{ '0': 'cheek, cross-section', pad: 'the buccal fat pad', out: 'removed through the mouth', nogrow: 'once it’s out, it doesn’t grow back', callback: 'buccal fat · the Chrissy Teigen procedure' }[a]}</Label><Label size={18} style={{ marginTop: 10 }}>Illustration (simple vector, not a surgical photo)</Label></div></div></Center>); };
const Tease = ({ s }) => { const st = useState2(s); return (<Center><div style={{ opacity: useEnv(s.durF), textAlign: 'center' }}><Folder label={st.arg === 'buccal2' ? "…and why she can't" : "one famous actress: she'd love it"} w={720} h={420} lock /></div></Center>); };
// ---------------- 08-10 ----------------
const Hyal = ({ s }) => { const st = useState2(s); const mix = st.arg === 'gel' ? 0 : st.arg === 'dissolve' ? prog(st.local, 0, 60, sine) : 1;
  return (<AbsoluteFill style={{ opacity: useEnv(s.durF) }}><Ground grade="warm" /><AbsoluteFill><Particles mode="gel" mix={mix} /></AbsoluteFill>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 90, textAlign: 'center' }}><Label size={34} color={C.ink}>{st.arg === 'gel' ? 'filler: hyaluronic acid gel' : 'hyaluronidase: an enzyme that dissolves it'}</Label><Label size={18} style={{ marginTop: 10 }}>Illustration</Label></div></AbsoluteFill>); };
const ThreePages = ({ s, photos }) => { const f = useCurrentFrame(); const stars = ['cox', 'griffith', 'davis'];
  return (<Center><div style={{ display: 'flex', gap: 30, opacity: useEnv(s.durF) }}>{stars.map((x, i) => (<div key={x} style={{ position: 'relative', transform: `translateY(${(1 - prog(f, i * 5, i * 5 + 16, expo)) * 600}px)` }}><FilePage star={x} photo={photos[i]} w={580} h={380} compact />
    <div style={{ position: 'absolute', right: 20, bottom: 20 }}><Stamp text="REVERSED" size={38} delayF={20 + i * 6} /></div></div>))}</div></Center>); };
const Bars = ({ s }) => { const st = useState2(s); const p = prog(st.f, 6, 40, sine);
  return (<Center><div style={{ width: 1400, opacity: useEnv(s.durF) }}>{[['Coverage of women’s faces on this list', 1], ['Coverage of Simon’s face', 0.09]].map(([l, v], i) => (<div key={l} style={{ marginBottom: 60 }}><div style={{ fontFamily: sans, fontSize: 42, color: C.ink, marginBottom: 16 }}>{l}</div><div style={{ height: 70, width: 1400 * v * p, background: i ? C.blue : C.amber, borderRadius: 6 }} /></div>))}
    <Label size={22}>Illustration, not data</Label></div></Center>); };
const TL = ({ s, points }) => { const st = useState2(s); const shown = points.filter((p) => p.state <= st.i); const f = st.f;
  return (<Center><div style={{ position: 'relative', width: 1600, height: 420, opacity: useEnv(s.durF) }}>
    <div style={{ position: 'absolute', left: 0, top: 200, height: 4, width: 1600 * Math.min(1, prog(f, 0, 30, sine) * (shown.length / points.length) + 0.05), background: C.ink, opacity: 0.6 }} />
    {shown.map((p, i) => { const x = (1600 * (points.indexOf(p) + 0.5)) / points.length; const t0 = st.at[p.state] || 0; const a = prog(f, t0 + i * 0, t0 + 12, p3);
      return (<div key={i} style={{ position: 'absolute', left: x - 170, width: 340, top: 120, textAlign: 'center', opacity: a, transform: `translateY(${(1 - a) * 30}px)` }}><div style={{ fontFamily: mono, fontSize: 34, color: C.amber }}>{p.y}</div><div style={{ width: 22, height: 22, borderRadius: 11, background: C.ink, margin: '22px auto 30px' }} /><div style={{ fontFamily: sans, fontSize: 32, color: C.ink, lineHeight: 1.2 }}>{p.t}</div></div>); })}
  </div></Center>); };
const KYLIE = [{ y: '2014', t: 'credits lip liner', state: 0 }, { y: '2015', t: '“temporary lip fillers”', state: 1 }, { y: '2018', t: 'filler dissolved', state: 1 }, { y: 'later', t: 'it came back', state: 1 }];
const LINDA = [{ y: '2015-16', t: 'CoolSculpting treatments', state: 0 }, { y: 'Sept 2021', t: 'Instagram post', state: 0 }, { y: '2022', t: 'lawsuit settled', state: 0 }, { y: 'Sept 2022', t: 'British Vogue cover', state: 0 }];
const KIDMAN = [{ y: '2007', t: '“completely natural”', state: 0 }, { y: '2011', t: 'tried Botox, stopped', state: 1 }];
const JLTL = [{ y: '2013', t: 'Oscar', state: 0 }, { y: '~2017', t: 'nose-job rumors', state: 1 }, { y: '2022', t: 'first son (icon)', state: 2 }, { y: '2023', t: 'Interview magazine', state: 2 }, { y: '2025', t: 'second son (icon) · New Yorker', state: 3 }, { y: '2026', t: 'baby Botox · “buccal fat”', state: 4 }, { y: 'Oct 27 2026', t: 'The Cut', state: 5 }];
const RareStat = ({ s }) => { const f = useCurrentFrame(); return (<Center><div style={{ display: 'flex', gap: 160, opacity: useEnv(s.durF) }}>{[['1 in 3,000', 'manufacturer figure'], ['~1 in 100', 'some independent studies']].map(([a, b], i) => (<div key={a} style={{ textAlign: 'center', opacity: prog(f, 10 + i * 60, 30 + i * 60, sine) }}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 120, color: C.ink }}>{a}</div><Label size={26} style={{ marginTop: 14 }}>{b}</Label></div>))}</div></Center>); };
// ---------------- 11-15 ----------------
const Compare = ({ s, photos }) => { const st = useState2(s); const f = st.f; const labels = ['same feature', 'same accusation', 'same denial'];
  return (<Center><div style={{ opacity: useEnv(s.durF), textAlign: 'center' }}><div style={{ display: 'flex', gap: 50 }}>{['zell', 'jl'].map((x, i) => (<div key={x} style={{ transform: `translateX(${(1 - prog(f, i * 6, i * 6 + 18, expo)) * (i ? 900 : -900)}px)` }}><FilePage star={x} photo={photos[i]} claim="eye surgery" w={720} h={440} compact /></div>))}</div>
    {st.arg === 'same' && <div style={{ display: 'flex', gap: 60, justifyContent: 'center', marginTop: 50 }}>{labels.map((l, i) => <Label key={l} size={34} color={C.amber} style={{ opacity: prog(st.local, i * 18, i * 18 + 10, p3) }}>{l}</Label>)}</div>}</div></Center>); };
const ViralPost = ({ s, photos }) => { const st = useState2(s); const a = st.arg; const f = st.f;
  const reveal = a === 'reveal' || a === 'teen'; const rp = reveal ? (a === 'reveal' ? st.local : 99) : -1;
  const glitch = rp >= 0 && rp < 9;
  return (<Center><div style={{ position: 'relative', opacity: useEnv(s.durF) }}>
    <div style={{ width: 760, background: '#15191f', borderRadius: 22, padding: 26, border: '1px solid #2a3038', boxShadow: '0 30px 80px rgba(0,0,0,0.6)' }}>
      <Label size={18}>The viral comparison · Jan 2024 · via Know Your Meme</Label>
      <div style={{ marginTop: 18, height: 380, overflow: 'hidden', borderRadius: 10, position: 'relative' }}>{photos[0] && <Photo src={photos[0]} style={{ objectPosition: '50% 30%' }} />}
        {(a === 'labels' || reveal) && ['BEFORE', 'AFTER'].map((l, i) => <div key={l} style={{ position: 'absolute', top: 14, left: i ? 'auto' : 14, right: i ? 14 : 'auto', background: 'rgba(0,0,0,0.65)', padding: '6px 14px', fontFamily: mono, fontSize: 22, color: C.ink }}>{l}</div>)}</div></div>
    {reveal && (<div style={{ position: 'absolute', left: -40, top: 230, transform: `rotate(-6deg) scale(${interpolate(rp, [0, 7], [1.6, 1], { ...clamp, easing: backOut })})` }}>
      {glitch && <div style={{ position: 'absolute', inset: 0, transform: 'translate(6px,0)', background: 'rgba(255,0,60,0.55)', mixBlendMode: 'screen', padding: '14px 26px' }} />}
      {glitch && <div style={{ position: 'absolute', inset: 0, transform: 'translate(-6px,0)', background: 'rgba(0,200,255,0.55)', mixBlendMode: 'screen' }} />}
      <div style={{ position: 'relative', background: C.amber, color: C.paperInk, fontFamily: mono, fontWeight: 600, fontSize: 52, padding: '14px 26px' }}>BEFORE: PHOTO ~10 YEARS OLD</div>
      {a === 'teen' && <div style={{ marginTop: 14, fontFamily: sans, fontSize: 36, color: C.ink }}>she was a teenager in it</div>}</div>)}
  </div></Center>); };
const Rumor = ({ s }) => { const st = useState2(s); const x = st.arg === 'x' ? prog(st.local, 0, 16, p3) : 0;
  return (<Center><div style={{ position: 'relative', opacity: useEnv(s.durF) }}><Paper style={{ padding: '50px 90px', borderRadius: 6 }}><Label size={30} color="#6b655b">Rumor · April 2021</Label><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 80, marginTop: 14 }}>filler · implants · bad surgery</div></Paper>
    <svg style={{ position: 'absolute', inset: -40 }} width="100%" height="100%" viewBox="0 0 100 100" preserveAspectRatio="none"><path d="M4 60 Q50 40 96 30" stroke={C.char} strokeWidth="2.2" fill="none" strokeDasharray="120" strokeDashoffset={120 * (1 - x)} /></svg></div></Center>); };
const Masseter = ({ s }) => { const st = useState2(s); const g = st.arg === 'grow' ? 1 + 0.15 * prog(st.local, 0, 60, sine) : 1;
  return (<Center><div style={{ position: 'relative', opacity: useEnv(s.durF) }}><svg width="820" height="760" viewBox="0 0 820 760"><path d="M220 80 Q140 320 230 520 Q330 690 410 700 Q490 690 590 520 Q680 320 600 80" fill="none" stroke={C.ink} strokeWidth="4" strokeOpacity="0.6" />
    {[1, -1].map((sx) => <ellipse key={sx} cx={410 + sx * 165} cy={500} rx={52 * g} ry={95 * g} fill={C.amber} fillOpacity="0.7" transform={`rotate(${sx * -14} ${410 + sx * 165} 500)`} />)}</svg>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: -10, textAlign: 'center' }}><Label size={30} color={C.ink}>the masseters (jaw muscles){st.arg === 'grow' ? ' · “they just grew”' : ''}</Label><Label size={18} style={{ marginTop: 10 }}>Illustration</Label></div></div></Center>); };
const PhoneCall = ({ s }) => { const f = useCurrentFrame(); const pulse = 1 + 0.03 * Math.sin(f / 4);
  return (<Center><div style={{ width: 520, height: 880, borderRadius: 60, background: '#111418', border: '3px solid #2c3138', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', opacity: useEnv(s.durF) }}>
    <Label size={24}>incoming call</Label><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 80, color: C.ink, marginTop: 20 }}>Mom</div><div style={{ width: 120, height: 120, borderRadius: 60, background: '#3d8b5a', marginTop: 260, transform: `scale(${pulse})` }} /></div></Center>); };
const NotYet = ({ s, arg }) => { const f = useCurrentFrame(); const u = prog(f, 14, 34, p3); const toYes = arg === 'yes' ? prog(f, 40, 70, sine) : 0;
  return (<Center><div style={{ textAlign: 'center', opacity: useEnv(s.durF) }}><div style={{ position: 'relative', fontFamily: serif, fontWeight: 700, fontSize: 170, color: arg ? C.amber : C.ink }}>
    <span style={{ opacity: 1 - toYes }}>“Not yet.”</span>{arg === 'yes' && <span style={{ position: 'absolute', left: 0, right: 0, opacity: toYes }}>“yes?”</span>}</div><div style={{ height: 6, width: 520 * u, background: C.amber, margin: '6px auto 0' }} /></div></Center>); };
const Posters = ({ s, photos }) => { const f = useCurrentFrame(); return (<Center><div style={{ display: 'flex', gap: 46, opacity: useEnv(s.durF) }}>{photos.map((p, i) => (<div key={i} style={{ width: 420, height: 630, transform: `translateY(${(1 - prog(f, i * 8, i * 8 + 18, expo)) * 700}px) rotate(${(i - 1) * 2}deg)`, boxShadow: '0 30px 80px rgba(0,0,0,0.6)' }}><Photo src={p} /></div>))}</div></Center>); };
const GRID = [['grey', 'CONFIRMED'], ['montag', 'CONFIRMED'], ['hadid', 'CONFIRMED'], ['khloe', 'CONFIRMED'], ['fox', 'CONFIRMED'], ['teigen', 'CONFIRMED'], ['cox', 'REVERSED'], ['griffith', 'REVERSED'], ['davis', 'REVERSED'], ['ariana', 'REVERSED'], ['cowell', 'REVERSED'], ['kylie', 'REVERSED'], ['linda', ''], ['zell', 'DENIED'], ['moriarty', 'DENIED'], ['efron', 'DENIED'], ['madonna', 'DENIED'], ['kidman', 'REVERSED'], ['ryan', 'NO COMMENT']];
const StampGrid = ({ s, photos }) => { const st = useState2(s); const f = st.f; const hi = { heidi: ['montag', 'fox'], renee: ['zell'], meg: ['ryan'] }[st.arg] || [];
  return (<Center><div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 230px)', gap: 18, opacity: useEnv(s.durF) }}>{GRID.map(([k, w], i) => (<div key={k} style={{ position: 'relative', height: 220, background: C.paper, borderRadius: 6, overflow: 'hidden', opacity: prog(f, i * 1.2, i * 1.2 + 8, p3) * (hi.length && !hi.includes(k) ? 0.35 : 1), transform: `scale(${hi.includes(k) ? 1.08 : 1})` }}>
    <div style={{ height: 130 }}>{photos[i] && <Photo src={photos[i]} />}</div><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 20, color: C.paperInk, padding: '6px 10px' }}>{(STARS[k] || [k])[0]}</div>
    {w && <div style={{ position: 'absolute', right: 8, bottom: 8 }}><Stamp text={w} size={18} rot={-6} /></div>}</div>))}</div></Center>); };
// ---------------- 16-19 ----------------
const Surgeons = ({ s }) => { const st = useState2(s); const f = st.f; const none = st.arg === 'none';
  if (none) return <Center><Words text={'Not one of them has *ever examined her.*'} size={84} durF={s.durF} /></Center>;
  return (<Center><div style={{ display: 'flex', gap: 60, opacity: useEnv(s.durF) }}>{[['Surgeon 1', 'Consistent with eyelid surgery + a brow lift'], ['Surgeon 2', 'Could be Botox, a little filler and lasers · “didn’t look done”']].map(([a, b], i) => (
    <Paper key={a} style={{ width: 700, padding: '40px 50px', borderRadius: 6, opacity: i === 0 || st.i >= 1 ? prog(f, st.at[i] || 0, (st.at[i] || 0) + 14, p3) : 0 }}><Label size={24} color="#6b655b">{a} · Page Six, 2026</Label><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 46, marginTop: 16, lineHeight: 1.2 }}>{b}</div><div style={{ marginTop: 26, fontFamily: mono, fontSize: 24, color: '#6b655b' }}>HAS NOT EXAMINED HER</div></Paper>))}</div></Center>); };
const ALTS = ['36', 'two babies in three years', 'Botox lifts the brow', 'top makeup artist', 'lit and retouched'];
const Alts = ({ s }) => { const st = useState2(s); const n = +st.arg || 2; const f = st.f;
  return (<Center><div style={{ display: 'flex', flexWrap: 'wrap', gap: 24, justifyContent: 'center', maxWidth: 1500, opacity: useEnv(s.durF) }}>{ALTS.map((x, i) => { const k = st.args.findIndex((a) => +a > i); const t0 = st.at[Math.max(0, k)] || 0;
    return (<div key={x} style={{ border: `2px solid ${C.line}`, borderRadius: 50, padding: '18px 36px', fontFamily: sans, fontWeight: 600, fontSize: 52, color: i < n ? C.ink : 'transparent', opacity: i < n ? prog(f, t0 + (i % 3) * 3, t0 + (i % 3) * 3 + 10, p3) : 0 }}>{x}</div>); })}</div></Center>); };
const NoResponse = ({ s }) => (<Center><Paper style={{ padding: '60px 90px', borderRadius: 6, opacity: useEnv(s.durF) }}><Label size={30} color="#6b655b">Jennifer Lawrence · file 2026</Label><div style={{ fontFamily: mono, fontWeight: 600, fontSize: 76, marginTop: 20 }}>AS OF NOW: NO PUBLIC RESPONSE</div></Paper></Center>);
const VER = { folders: -1, all: -1, f1: 0, f2: 1, f2b: 1, f3: 2, f3b: 2, f4: 3, claim: 4, notproven: 4, drift: 5 };
const Verdict = ({ s, photos }) => { const st = useState2(s); const k = VER[st.arg] ?? -1; const f = st.f; const drift = st.arg === 'drift' ? prog(st.local, 0, 60, sine) : 0;
  const push = 1 + 0.06 * prog(f, 0, s.durF); const claim = k === 4;
  return (<AbsoluteFill style={{ opacity: useEnv(s.durF) * (1 - drift * 0.9), transform: `scale(${push})` }}><Center>
    <div style={{ position: 'relative', width: 1700, height: 700 }}>{LABELS.map((lb, i) => (<div key={i} style={{ position: 'absolute', left: 30 + i * 420 + (i - 1.5) * 220 * drift, top: 280 + (i % 2 ? 60 : -60) * drift, transform: `translateY(${(1 - prog(f, i * 3, i * 3 + 18, expo)) * 500}px)`, opacity: claim ? 0.35 : 1 }}>
      <Folder n={i + 1} label={lb} w={360} h={250} />{(k >= i || st.arg === 'all') && k < 4 && photos[0] && <div style={{ position: 'absolute', left: 110, top: -150, width: 140, height: 170, border: '5px solid #f1ebdf', opacity: k === i || st.arg === 'all' ? 1 : 0.5 }}><Photo src={photos[0]} /></div>}</div>))}
      {claim && (<div style={{ position: 'absolute', left: 250, top: 120, width: 1200, textAlign: 'center' }}><div style={{ fontFamily: serif, fontWeight: 700, fontSize: 96, color: C.ink }}>“she got her eyes done”</div><Label size={26} style={{ marginTop: 12 }}>the internet's verdict · CLAIM</Label>
        {st.arg === 'notproven' && <div style={{ display: 'flex', justifyContent: 'center', marginTop: 30 }}><Stamp text="NOT PROVEN" size={96} light /></div>}</div>)}
      {st.arg === 'f4' && <div style={{ position: 'absolute', right: 40, top: 40 }}><Label size={28} color={C.amber}>NO RESPONSE YET</Label></div>}</div></Center></AbsoluteFill>); };
const Holistic = ({ s }) => { const f = useCurrentFrame(); const a = prog(f, 10, 50, sine);
  return (<Center><div style={{ position: 'relative', opacity: useEnv(s.durF) }}><svg width="700" height="820" viewBox="0 0 700 820"><ellipse cx="350" cy="410" rx="230" ry="310" fill="none" stroke={C.ink} strokeWidth="4" strokeOpacity={0.3 + 0.5 * a} />
    {[[270, 350], [430, 350]].map(([x, y], i) => <circle key={i} cx={x} cy={y} r="20" fill={C.ink} fillOpacity={0.6} />)}<path d="M350 370 L335 470 L370 470" stroke={C.ink} strokeWidth="4" fill="none" strokeOpacity="0.6" /><path d="M290 550 Q350 590 410 550" stroke={C.ink} strokeWidth="4" fill="none" strokeOpacity="0.6" />
    <rect x="80" y="70" width="540" height="690" rx="30" fill="none" stroke={C.amber} strokeWidth="3" strokeDasharray="14 10" strokeOpacity={a} /></svg>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: -20, textAlign: 'center' }}><Label size={30} color={C.ink}>we read a face as a whole</Label><Label size={18} style={{ marginTop: 8 }}>Illustration</Label></div></div></Center>); };
const AvgFace = ({ s }) => { const st = useState2(s); const mix = st.arg === 'dissolve' ? (st.local < 70 ? prog(st.local, 0, 60, sine) : 1 - prog(st.local, 80, 140, sine)) : 0.15 + 0.1 * Math.sin(st.f / 30);
  return (<AbsoluteFill style={{ opacity: useEnv(s.durF) }}><Ground grade="minimal" /><AbsoluteFill><Particles mode="face" mix={mix} N={2200} /></AbsoluteFill>
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 80, textAlign: 'center' }}><Label size={32} color={C.ink}>{st.arg === 'dissolve' ? 'a few millimetres → the "average" face' : 'memory keeps what differs from the average face'}</Label><Label size={18} style={{ marginTop: 8 }}>Illustration</Label></div></AbsoluteFill>); };
const FEAT = { grey: ['Jennifer Grey, 1987', 'the nose'], zell: ['Renée Zellweger, 2001', 'the squint'], ryan: ['Meg Ryan, 1989', 'the crooked smile'], hadid: ['Bella Hadid, 2015', 'the original nose'], jl: ['Jennifer Lawrence, 2013', 'the hooded eyes'] };
const Features = ({ s, photos }) => { const st = useState2(s); const keys = ['grey', 'zell', 'ryan', 'hadid', 'jl']; const f = st.f;
  return (<Center><div style={{ display: 'flex', gap: 26, opacity: useEnv(s.durF) }}>{keys.map((k, i) => { const idx = st.args.indexOf(k); const on = idx >= 0 && st.i >= idx; const t0 = idx >= 0 ? st.at[idx] : 0; const p = on ? prog(f, t0, t0 + 14, expo) : 0; const cur = st.args[st.i] === k;
    return (<div key={k} style={{ width: 320, transform: `translateY(${(1 - p) * 600}px) scale(${cur ? 1.06 : 1})`, opacity: p * (cur || st.args[st.i] === '0' ? 1 : 0.7) }}><div style={{ height: 430, border: '8px solid #f1ebdf', boxShadow: '0 20px 60px rgba(0,0,0,0.5)' }}>{photos[i] && <Photo src={photos[i]} />}</div>
      <div style={{ marginTop: 14 }}><Label size={20} color={C.gold}>signature · {FEAT[k][1]}</Label><div style={{ fontFamily: sans, fontSize: 24, color: C.ink, marginTop: 6 }}>{FEAT[k][0]}</div></div></div>); })}</div></Center>); };
const ASPS = ({ s }) => { const st = useState2(s); const bot = st.arg === 'botox'; const f = st.local; const v = (bot ? 9.8 : 120000) * prog(f, 6, 50, sine);
  return (<Center><div style={{ textAlign: 'center', opacity: useEnv(s.durF) }}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 190, color: C.amber, fontVariantNumeric: 'tabular-nums' }}>{bot ? v.toFixed(1) + 'M' : fmt(v) + '+'}</div><div style={{ fontFamily: sans, fontSize: 52, color: C.ink }}>{bot ? 'Botox-style injections' : 'eyelid surgeries'} · US, 2024</div><Label size={22} style={{ marginTop: 18 }}>Source: ASPS 2024</Label></div></Center>); };
const Millimetres = ({ s }) => { const f = useCurrentFrame(); const g = 40 + 30 * prog(f, 10, 60, sine);
  return (<Center><div style={{ opacity: useEnv(s.durF), textAlign: 'center' }}><svg width="1200" height="220" viewBox="0 0 1200 220"><line x1="0" y1="120" x2="1200" y2="120" stroke={C.ink} strokeWidth="3" />{Array.from({ length: 61 }).map((_, i) => <line key={i} x1={i * 20} y1={120} x2={i * 20} y2={i % 10 ? 95 : 70} stroke={C.ink} strokeWidth="2" />)}<rect x={560} y={40} width={g} height={60} fill={C.amber} fillOpacity="0.8" /></svg><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 72, color: C.ink, marginTop: 30 }}>a few millimetres</div></div></Center>); };
const Mirror = ({ s }) => { const f = useCurrentFrame(); const a = prog(f, 0, 16, p3);
  return (<AbsoluteFill style={{ flexDirection: 'row', opacity: useEnv(s.durF) }}>{[0, 1].map((i) => (<div key={i} style={{ flex: 1, position: 'relative', overflow: 'hidden', transform: `translateX(${(1 - a) * (i ? 120 : -120)}px)` }}>
    <OffthreadVideo src={staticFile(s.file)} muted style={{ width: '100%', height: '100%', objectFit: 'cover', transform: i ? 'scaleX(-1)' : undefined }} />
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 70, textAlign: 'center' }}><Label size={32} color={C.ink}>{i ? 'what you see (mirror)' : 'what your friends see'}</Label></div></div>))}
    <div style={{ position: 'absolute', left: 959, top: 0, bottom: 0, width: 3, background: C.amber }} /><Label size={18} style={{ position: 'absolute', left: 60, top: 50 }}>Stock model · illustration of the mere-exposure study</Label></AbsoluteFill>); };
const CloseFolders = ({ s, photos }) => { const st = useState2(s); const a = st.arg; const n = { folders: 0, '1': 1, '2': 2, '2b': 2, '3': 3, '4': 4 }[a] ?? 0; const f = st.f; const stamps = ['CONFIRMED', 'REVERSED', 'DENIED', 'NO COMMENT'];
  return (<Center><div style={{ position: 'relative', width: 1700, height: 600, opacity: useEnv(s.durF) }}>{LABELS.map((lb, i) => { const closed = i < n; const t0 = st.at[st.args.findIndex((x) => ({ folders: 0, '1': 1, '2': 2, '2b': 2, '3': 3, '4': 4 }[x] ?? 0) > i)] || 0; const p = closed ? prog(f, t0, t0 + 14, p3) : 0;
    return (<div key={i} style={{ position: 'absolute', left: 30 + i * 420, top: 200 }}><Folder n={i + 1} label={lb} w={360} h={250} open={0.5 * (1 - p)} />{p > 0.5 && <div style={{ position: 'absolute', left: 30, top: 80 }}><Stamp text={stamps[i]} size={34} delayF={t0 + 8} /></div>}</div>); })}
    {a === '2b' && <div style={{ position: 'absolute', left: 0, right: 0, top: 40, textAlign: 'center' }}><Label size={30} color={C.ink}>Linda: the “gentle option”</Label></div>}
    {a === '3' && <div style={{ position: 'absolute', left: 0, right: 0, top: 40, textAlign: 'center' }}><Label size={30} color={C.ink}>a lens · a fall · a teenage photo</Label></div>}</div></Center>); };
const Ask = ({ s }) => { const st = useState2(s); const qs = { before: 'How old is the “before”?', lens: 'What lens was the “after” shot on?', conf: 'A confession, or a confident stranger?' }; const keys = ['before', 'lens', 'conf'];
  return (<Center><div style={{ display: 'flex', flexDirection: 'column', gap: 34, opacity: useEnv(s.durF) }}>{keys.map((k) => { const idx = st.args.indexOf(k); const on = idx >= 0 && st.i >= idx; const p = on ? prog(st.f, st.at[idx], st.at[idx] + 14, p3) : 0;
    return (<div key={k} style={{ overflow: 'hidden' }}><div style={{ transform: `translateY(${(1 - p) * 110}%)`, display: 'flex', gap: 26, alignItems: 'center', fontFamily: sans, fontWeight: 600, fontSize: 70, color: st.args[st.i] === k ? C.ink : '#9a948a' }}><div style={{ width: 46, height: 46, border: `4px solid ${C.amber}`, borderRadius: 8 }} />{qs[k]}</div></div>); })}</div></Center>); };
const LogoCard = ({ s, photos }) => (<Center><div style={{ opacity: useEnv(s.durF), textAlign: 'center' }}><Paper style={{ width: 900, padding: 40, borderRadius: 8 }}><div style={{ height: 420 }}>{photos[0] && <Photo src={photos[0]} cover={false} />}</div></Paper><Label size={28} color={C.ink} style={{ marginTop: 30 }}>podcast · March 2024</Label></div></Center>);

// dispatcher
export const Gfx = ({ s }) => {
  const kind = s.kind || ''; const name = kind.split('=')[0]; const arg = kind.includes('=') ? kind.split('=').slice(1).join('=') : ''; const photos = s.photos || [];
  const grade = s.grade;
  const body = (() => {
    switch (name) {
      case 'kinetic': return <Kinetic s={s} arg={arg} />;
      case 'list': return <List s={s} />;
      case 'social': return <Social s={s} />;
      case 'split': return <Split s={s} photos={photos} />;
      case 'grid19': return <Grid19 s={s} />;
      case 'nocount': return <NoCount s={s} />;
      case 'folders': return <Folders4 s={s} photos={photos} />;
      case 'locked': return <Locked s={s} />;
      case 'senpai': return <Senpai s={s} end={arg === 'end'} />;
      case 'endscreen': return <EndScreen s={s} />;
      case 'beforeafter': return <BeforeAfter s={s} />;
      case 'namecard': return <NameCard s={s} arg={arg} />;
      case 'piles': return <Piles s={s} />;
      case 'lens3d': return <Lens3D s={s} />;
      case 'evidence': return <Evidence s={s} />;
      case 'statphoto': return <StatPhoto s={s} photos={photos} arg={arg} />;
      case 'filepage': return <PageWithState s={s} photos={photos} />;
      case 'claimpage': return <PageWithState s={s} photos={photos} claim />;
      case 'checklist': return <Checklist s={s} />;
      case 'goldenratio': return <GoldenRatio s={s} />;
      case 'headline': return <Headline s={s} arg={arg} />;
      case 'tweets': return <Tweets s={s} />;
      case 'twoline': return <TwoLine s={s} />;
      case 'medchart': return <MedChart s={s} />;
      case 'logocard': return <LogoCard s={s} photos={photos} />;
      case 'trap': return <Trap s={s} photos={photos} />;
      case 'igstory': return <IGStory s={s} />;
      case 'buccal': return <Buccal s={s} />;
      case 'tease': return <Tease s={s} />;
      case 'hyal': return <Hyal s={s} />;
      case 'three': return <ThreePages s={s} photos={photos} />;
      case 'bars': return <Bars s={s} />;
      case 'kylie': return <TL s={s} points={KYLIE} />;
      case 'linda_tl': return <TL s={s} points={LINDA} />;
      case 'kidman': return <TL s={s} points={KIDMAN} />;
      case 'jltl': return <TL s={s} points={JLTL} />;
      case 'rarestat': return <RareStat s={s} />;
      case 'compare': return <Compare s={s} photos={photos} />;
      case 'viralpost': return <ViralPost s={s} photos={photos} />;
      case 'rumor': return <Rumor s={s} />;
      case 'masseter': return <Masseter s={s} />;
      case 'phonecall': return <PhoneCall s={s} />;
      case 'notyet': return <NotYet s={s} arg={arg} />;
      case 'posters': return <Posters s={s} photos={photos} />;
      case 'stampgrid': return <StampGrid s={s} photos={photos} />;
      case 'surgeons': return <Surgeons s={s} />;
      case 'alts': return <Alts s={s} />;
      case 'noresponse': return <NoResponse s={s} />;
      case 'verdict': return <Verdict s={s} photos={photos} />;
      case 'holistic': return <Holistic s={s} />;
      case 'avgface': return <AvgFace s={s} />;
      case 'features': return <Features s={s} photos={photos} />;
      case 'asps': return <ASPS s={s} />;
      case 'millimetres': return <Millimetres s={s} />;
      case 'mirror': return <Mirror s={s} />;
      case 'close': return <CloseFolders s={s} photos={photos} />;
      case 'ask': return <Ask s={s} />;
      default: return <Center><Label size={30} color={C.ink}>{kind}</Label></Center>;
    }
  })();
  const own = ['senpai', 'endscreen', 'lens3d', 'hyal', 'avgface', 'split', 'mirror', 'statphoto'].includes(name);
  return own ? body : <Ground grade={grade}>{body}</Ground>;
};
