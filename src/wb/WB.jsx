// Warren Buffett: "Buffett Died With $157 Billion. Did He Really Give Away 99%?" (SENPAI).
// One <Sequence premountFor={30}> per slot; footage plays as cut (grades baked in prep); grain + vignette only in the final ffmpeg pass.
import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { sans, mono, INK, GOLD, TEAL, NAVY, prog, p3, p2in, back, elastic, sine, clamp, maskY } from './kit.jsx';
import { GFX, Count } from './Gfx.jsx';

const fill = { width: '100%', height: '100%' };
const Video = ({ s }) => <OffthreadVideo src={staticFile(s.file)} muted={!s.bite} style={{ ...fill, objectFit: 'cover' }} />;
// Ken Burns (R3): 1.00 -> 1.05 or a 3% pan, sine.inOut; portrait shapes sit on their own pre-blurred fill
const MOVES = { in: (p) => [1 + 0.05 * p, 0], out: (p) => [1.05 - 0.05 * p, 0], panL: (p) => [1.05, 1.5 - 3 * p], panR: (p) => [1.05, -1.5 + 3 * p] };
const Photo = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, s.durF, sine); const [sc, x] = MOVES[s.move](p);
  return (<AbsoluteFill style={{ background: NAVY }}>
    {s.portrait && <Img src={staticFile(s.bg)} style={fill} />}
    <AbsoluteFill style={{ transform: `scale(${sc}) translateX(${x}%)` }}><Img src={staticFile(s.file)} style={{ ...fill, objectFit: s.portrait ? 'contain' : 'cover' }} /></AbsoluteFill>
  </AbsoluteFill>);
};
const Body = ({ s }) => {
  if (s.type === 'video' || s.type === 'pre') return <Video s={s} />;
  if (s.type === 'photo') return <Photo s={s} />;
  if (s.type === 'black') return <AbsoluteFill style={{ background: '#000' }} />;
  const G = GFX[s.kind]; return G ? <G s={s} /> : <AbsoluteFill style={{ background: '#f0f' }} />;
};
// ---------- overlays (no boxes, no drop-shadowed lower thirds) ----------
const shade = '0 2px 14px rgba(0,0,0,0.8)';
const useOv = (durF) => { const f = useCurrentFrame(); return { f, y: maskY(f, durF, 0, 14), l: prog(f, 4, 22, p3) * interpolate(f, [durF - 10, durF], [1, 0], clamp) }; };
const Mask = ({ y, children }) => <div style={{ overflow: 'hidden', paddingBottom: 6 }}><div style={{ transform: `translateY(${y}%)` }}>{children}</div></div>;
const Band = ({ side = 'left' }) => <AbsoluteFill style={{ background: side === 'left' ? 'linear-gradient(0deg, rgba(5,10,19,0.62) 0%, rgba(5,10,19,0) 32%)' : 'linear-gradient(180deg, rgba(5,10,19,0.5) 0%, rgba(5,10,19,0) 20%)' }} />;
const NameOv = ({ o }) => { const st = useOv(o.durF); return (<AbsoluteFill style={{ opacity: st.l > 0 ? 1 : 0 }}><Band />
  <div style={{ position: 'absolute', left: 96, bottom: 92 }}>
    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 54, color: INK, textShadow: shade }}>{o.text}</div></Mask>
    <div style={{ height: 2, width: 260 * st.l, background: GOLD, margin: '6px 0 12px' }} />
    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, color: INK, textShadow: shade }}>{o.role}</div></Mask></div></AbsoluteFill>); };
const TagOv = ({ o }) => { const st = useOv(o.durF); return (<div style={{ position: 'absolute', right: 96, top: 70, textAlign: 'right' }}>
  <Mask y={st.y}><div style={{ fontFamily: mono, fontWeight: 600, fontSize: 26, letterSpacing: 5, color: INK, textTransform: 'uppercase', textShadow: shade }}>{o.text}</div></Mask>
  <div style={{ height: 2, width: 120 * st.l, background: GOLD, marginLeft: 'auto', marginTop: 6 }} /></div>); };
const SrcOv = ({ o }) => { const st = useOv(o.durF); return <div style={{ position: 'absolute', left: 96, bottom: 38 }}><Mask y={st.y}><div style={{ fontFamily: mono, fontSize: 20, letterSpacing: 2, color: INK, opacity: 0.8, textShadow: shade }}>{o.text}</div></Mask></div>; };
// animated subtitle (key lines only)
const SubOv = ({ o }) => { const st = useOv(o.durF); return <div style={{ position: 'absolute', left: 0, right: 0, bottom: 120, display: 'flex', justifyContent: 'center' }}><Mask y={st.y}>
  <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 64, color: INK, textShadow: shade }}>{o.text}</div></Mask></div>; };
// retention hook: small white text, bottom centre, 1.5 s
const HookOv = ({ o }) => { const st = useOv(o.durF); return <div style={{ position: 'absolute', left: 0, right: 0, bottom: 64, display: 'flex', justifyContent: 'center' }}><Mask y={st.y}>
  <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 34, color: '#ffffff', textShadow: shade }}>{o.text}</div></Mask></div>; };
// money stat: count-up lands on the spoken word (o.landF), back.out snap
const StatOv = ({ o }) => { const st = useOv(o.durF); const [v, lab] = o.text.split('|'); const land = o.landF ?? 18;
  return (<div style={{ position: 'absolute', right: 96, bottom: 84, textAlign: 'right' }}>
    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 800, fontSize: 116, lineHeight: 1, color: o.teal ? TEAL : GOLD, textShadow: shade, transform: `scale(${0.92 + 0.08 * prog(st.f, land - 5, land + 6, back)})`, transformOrigin: 'right bottom' }}>
      <Count v={v} f={st.f} a={2} land={land} /></div></Mask>
    {lab && <Mask y={st.y}><div style={{ fontFamily: mono, fontSize: 28, letterSpacing: 5, color: INK, textShadow: shade, textTransform: 'uppercase', marginTop: 8 }}>{lab}</div></Mask>}</div>); };
// $2.61 / $2.95 / $3.17 drop in (elastic, coin drops only) on each spoken price
const PricesOv = ({ o }) => { const f = useCurrentFrame(); const out = 1 - prog(f, o.durF - 10, o.durF, p2in);
  return (<div style={{ position: 'absolute', right: 110, top: 140, display: 'flex', flexDirection: 'column', gap: 26, alignItems: 'flex-end', opacity: out }}>
    {o.prices.map(([t, at], i) => { const k = prog(f, at, at + 22, elastic); return <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 18, opacity: f >= at ? 1 : 0, transform: `translateY(${(1 - k) * -180}px)` }}>
      <div style={{ width: 54, height: 54, borderRadius: 27, background: 'radial-gradient(circle at 35% 30%, #f3dc9a 0%, #c99a3c 60%, #9a7428 100%)', border: '2px solid #7d5f22' }} />
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 84, color: GOLD, textShadow: shade }}>{t}</div></div>; })}
  </div>); };
const OV = { name: NameOv, tag: TagOv, src: SrcOv, sub: SubOv, hook: HookOv, stat: StatOv, prices: PricesOv };
// smoothstep between volume keys (absolute seconds)
const keyVol = (keys, t) => {
  if (t <= keys[0][0]) return keys[0][1];
  for (let i = 1; i < keys.length; i++) if (t <= keys[i][0]) { const [t0, v0] = keys[i - 1]; const [t1, v1] = keys[i]; const u = Math.min(1, Math.max(0, (t - t0) / Math.max(1e-6, t1 - t0))); return v0 + (v1 - v0) * (u * u * (3 - 2 * u)); }
  return keys[keys.length - 1][1];
};
export const WarrenBuffett = ({ slots = [], overlays = [], voice = [], music = [], sfx = [] }) => (
  <AbsoluteFill style={{ backgroundColor: NAVY }}>
    {slots.map((s) => (
      <Sequence key={s.id + s.startF} from={s.startF} durationInFrames={Math.max(1, s.durF)} premountFor={30} name={`${s.id} ${s.type} ${s.kind || ''}`}><Body s={s} /></Sequence>
    ))}
    {overlays.map((o, i) => { const C = OV[o.kind]; return C ? (
      <Sequence key={'ov' + i} from={o.startF} durationInFrames={Math.max(1, o.durF)} premountFor={15} name={`${o.kind}: ${o.text || ''}`}><C o={o} /></Sequence>) : null; })}
    {voice.map((v, i) => (
      <Sequence key={'v' + i} from={v.startF} durationInFrames={v.durF} name={`VO ${v.file}`}><Audio src={staticFile(v.file)} startFrom={v.fromF} /></Sequence>
    ))}
    {music.map((m, i) => (
      <Sequence key={'m' + i} from={m.startF} durationInFrames={m.durF} name={`music ${m.name}`}>
        <Audio src={staticFile(m.file)} startFrom={m.offF || 0} volume={(f) => {
          const fin = Math.min(1, f / Math.max(1, m.fadeInF)); const fout = Math.min(1, (m.durF - f) / Math.max(1, m.fadeOutF));
          return Math.min(1, keyVol(m.keys, (m.startF + f) / 30)) * Math.max(0, Math.min(fin, fout));
        }} />
      </Sequence>
    ))}
    {sfx.map((x, i) => (
      <Sequence key={'x' + i} from={x.startF} durationInFrames={Math.max(1, x.durF)} name={`sfx ${x.name}`}><Audio src={staticFile(x.file)} volume={x.vol} /></Sequence>
    ))}
  </AbsoluteFill>
);
