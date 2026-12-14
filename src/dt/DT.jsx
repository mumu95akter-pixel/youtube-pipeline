// Dan Thy tribute (SENPAI). Main composition: one <Sequence premountFor={30}> per slot, each a plain muted video
// (footage as cut, photos with baked Ken Burns, pre-rendered cards). Grades / blurs / Ken Burns are baked (B7);
// grain + vignette come only in the final ffmpeg encode (R5). Dissolves: the incoming slot fades in over 10 frames
// while the outgoing slot runs 10 spare frames underneath. One premixed audio file (VO + music).
import React from 'react';
import { AbsoluteFill, Audio, OffthreadVideo, Sequence, staticFile, useCurrentFrame } from 'remotion';
import { serif, serifItalic, sans, PINK, INK, power3Out, power2In, prog } from './kit.jsx';

const fill = { width: '100%', height: '100%' };
const Slot = ({ s }) => {
  const f = useCurrentFrame(); const a = s.fadeIn ? prog(f, 0, s.fadeIn, (x) => x) : 1;
  return (<AbsoluteFill style={{ opacity: a, background: '#000' }}>
    {s.file && <OffthreadVideo src={staticFile(s.file)} muted startFrom={s.startFrom || 0} style={{ ...fill, objectFit: 'cover' }} />}
  </AbsoluteFill>);
};
const inOut = (f, len, a = 12, b = 10) => Math.min(prog(f, 0, a, power3Out), 1 - prog(f, len - b, len, power2In));
// small caps label, bottom left, thin blush line
const Lower = ({ o }) => { const f = useCurrentFrame(); const len = o.f1 - o.f0; const k = inOut(f, len);
  return (<div style={{ position: 'absolute', left: 96, bottom: 92, opacity: k, transform: `translateY(${(1 - prog(f, 0, 14, power3Out)) * 14}px)` }}>
    <div style={{ height: 2, width: 64, background: PINK, marginBottom: 14 }} />
    <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, letterSpacing: 7, color: INK, textShadow: '0 2px 14px rgba(0,0,0,0.6)' }}>{o.text}</div></div>); };
const Name = ({ o }) => { const f = useCurrentFrame(); const k = inOut(f, o.f1 - o.f0, 14, 10);
  return (<div style={{ position: 'absolute', left: 0, right: 0, bottom: 110, textAlign: 'center', opacity: k }}>
    <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 86, letterSpacing: 6, color: INK, textShadow: '0 4px 30px rgba(0,0,0,0.55)' }}>{o.text}</div></div>); };
const Sub = ({ o }) => { const f = useCurrentFrame(); const k = inOut(f, o.f1 - o.f0, 10, 10);
  return (<div style={{ position: 'absolute', left: 0, right: 0, bottom: 96, textAlign: 'center', opacity: k }}>
    <span style={{ fontFamily: serifItalic, fontWeight: 400, fontSize: 60, color: INK, padding: '10px 30px', background: 'rgba(14,11,16,0.55)', borderRadius: 8 }}>{o.text}</span></div>); };
const Words = ({ o }) => { const f = useCurrentFrame(); const out = 1 - prog(f, o.f1 - o.f0 - 10, o.f1 - o.f0, power2In);
  return (<div style={{ position: 'absolute', left: 0, right: 0, bottom: 100, display: 'flex', gap: 46, justifyContent: 'center', opacity: out }}>
    {o.words.map(([w, at]) => <span key={w} style={{ fontFamily: serifItalic, fontSize: 64, color: INK, textShadow: '0 3px 20px rgba(0,0,0,0.6)', opacity: prog(f, at - 2, at + 8, power3Out) }}>{w}</span>)}</div>); };
const OV = { lower: Lower, name: Name, sub: Sub, words: Words };

export const DanThy = ({ slots, overlays, audio }) => (
  <AbsoluteFill style={{ background: '#000' }}>
    {slots.map((s, i) => <Sequence key={i} from={s.f0} durationInFrames={s.len} premountFor={30}><Slot s={s} /></Sequence>)}
    {overlays.map((o, i) => { const C = OV[o.kind]; return <Sequence key={'o' + i} from={o.f0} durationInFrames={o.f1 - o.f0}><C o={o} /></Sequence>; })}
    {audio && <Audio src={staticFile(audio)} />}
  </AbsoluteFill>
);
