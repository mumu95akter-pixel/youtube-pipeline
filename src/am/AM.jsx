// Allison Mack: "A Slave As Well As A Master" (SENPAI). renders/allison-mack.json from tools/am_props.py.
// One <Sequence> per item; footage plays as cut (B2 transcodes, crops baked in); grain + vignette only in the final ffmpeg pass (B7).
// Audio: ONE premixed stem (tools/am_mix.py: VO + music + SFX, the mix measured in loudness_table.md).
import React from 'react';
import { AbsoluteFill, Audio, Img, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { sans, mono, INK, ACC, BG, prog, p3, sine, expo, maskY } from './kit.jsx';
import { CARDS } from './Cards.jsx';

const fill = { width: '100%', height: '100%' };
const Video = ({ s }) => <OffthreadVideo src={staticFile(s.file)} startFrom={s.fromF || 0} muted style={{ ...fill, objectFit: 'cover' }} />;
// B3 Ken Burns 1.00 -> 1.05 (or a 3% pan at 1.05), sine.inOut; non-16:9 photos sit on their own pre-blurred fill
const MOVES = { in: (p) => [1 + 0.05 * p, 0], out: (p) => [1.05 - 0.05 * p, 0], panL: (p) => [1.05, 1.5 - 3 * p], panR: (p) => [1.05, -1.5 + 3 * p] };
const Photo = ({ s }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, s.durF, sine); const [sc, x] = MOVES[s.move](p);
  return (<AbsoluteFill style={{ background: BG }}>
    {s.bg && <Img src={staticFile(s.bg)} style={fill} />}
    <AbsoluteFill style={{ transform: `scale(${sc}) translateX(${x}%)` }}><Img src={staticFile(s.file)} style={{ ...fill, objectFit: s.fit }} /></AbsoluteFill>
  </AbsoluteFill>);
};
const Body = ({ s }) => {
  if (s.type === 'video') return <Video s={s} />;
  if (s.type === 'photo') return <Photo s={s} />;
  if (s.type === 'black') return <AbsoluteFill style={{ background: '#000' }} />;
  const C = CARDS[s.kind]; return C ? <C s={s} /> : <AbsoluteFill style={{ background: '#f0f' }} />;
};
// overlays: name strap (thin accent line, no box) and a small source label
const shade = '0 2px 12px rgba(0,0,0,0.85)';
const Name = ({ o }) => { const f = useCurrentFrame(); const y = maskY(f, o.durF, 0, 14); const l = prog(f, 4, 22, expo) * (1 - prog(f, o.durF - 9, o.durF, p3));
  return (<AbsoluteFill><AbsoluteFill style={{ background: 'linear-gradient(0deg, rgba(6,7,9,0.6) 0%, rgba(6,7,9,0) 30%)', opacity: l > 0 ? 1 : 0 }} />
    <div style={{ position: 'absolute', left: 96, bottom: 96 }}>
      <div style={{ overflow: 'hidden', paddingBottom: 6 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 700, fontSize: 52, color: INK, textShadow: shade }}>{o.text}</div></div>
      <div style={{ height: 2, width: 240 * l, background: ACC, margin: '6px 0 10px' }} />
      {o.role && <div style={{ overflow: 'hidden' }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 500, fontSize: 28, color: INK, textShadow: shade }}>{o.role}</div></div>}
    </div></AbsoluteFill>); };
const Src = ({ o }) => { const f = useCurrentFrame(); const a = prog(f, 0, 10, p3) * (1 - prog(f, o.durF - 8, o.durF, p3));
  return <div style={{ position: 'absolute', right: 60, top: 44, fontFamily: mono, fontSize: 19, letterSpacing: 1.5, color: INK, opacity: 0.8 * a, textShadow: shade, background: 'rgba(6,7,9,0.45)', padding: '5px 10px', borderRadius: 3 }}>{o.text}</div>; };
const OV = { name: Name, src: Src };

export const AllisonMack = ({ slots = [], overlays = [], audio }) => (
  <AbsoluteFill style={{ backgroundColor: '#000' }}>
    {slots.map((s) => (
      <Sequence key={s.id + s.startF} from={s.startF} durationInFrames={Math.max(1, s.durF)} premountFor={30} name={`${s.id} ${s.type} ${s.kind || ''}`}><Body s={s} /></Sequence>
    ))}
    {overlays.map((o, i) => { const C = OV[o.kind]; return C && o.durF > 0 ? (
      <Sequence key={'ov' + i} from={o.startF} durationInFrames={o.durF} premountFor={15} name={`${o.kind}: ${o.text}`}><C o={o} /></Sequence>) : null; })}
    {audio && <Audio src={staticFile(audio)} />}
  </AbsoluteFill>
);
