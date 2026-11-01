import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';

const WARM_WHITE = '#F5EDE0';
const AMBER = '#E6B876';
const MUTED = 'rgba(245,237,224,0.72)';
const DARK = '10,9,8';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
const out = Easing.out(Easing.cubic);
const soft = Easing.inOut(Easing.sin);

// 0 -> 1 -> 0 envelope in seconds
const useEnv = (inS, outS, easing = soft) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const t = frame / fps;
  const total = durationInFrames / fps;
  const a = interpolate(t, [0, inS], [0, 1], { ...clamp, easing });
  const b = interpolate(t, [total - outS, total], [1, 0], { ...clamp, easing });
  return Math.min(a, b);
};
const useT = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};
const reveal = (t, start, dur = 0.6, easing = out) => interpolate(t, [start, start + dur], [0, 1], { ...clamp, easing });

const center = { position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' };
const shadow = '0 2px 18px rgba(0,0,0,0.55)';

// ---------- chapter title card (only the text after the colon) ----------
const ChapterCard = ({ o, fonts }) => {
  const t = useT();
  const fadeIn = (o.fadeIn || 550) / 1000;
  const bg = interpolate(t, [0, 0.35], [0, 1], { ...clamp });
  const bgOut = interpolate(t, [o.dur / 1000 - 0.3, o.dur / 1000], [1, 0], { ...clamp });
  const text = interpolate(t, [0.15, 0.15 + fadeIn, o.dur / 1000 - 0.5, o.dur / 1000 - 0.1], [0, 1, 1, 0], { ...clamp, easing: soft });
  const line = interpolate(t, [0.4, 1.2], [0, 1], { ...clamp, easing: out });
  return (
    <AbsoluteFill style={{ opacity: Math.min(bg, bgOut) }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.84)`, backdropFilter: 'blur(7px)' }} />
      <div style={{ ...center, opacity: text }}>
        <div style={{
          fontFamily: fonts.serif, fontWeight: 500, fontSize: 92, lineHeight: 1.12, letterSpacing: 1,
          color: WARM_WHITE, maxWidth: 1480, padding: '0 80px', transform: `translateY(${(1 - text) * 10}px)`,
        }}>{o.text}</div>
        <div style={{ marginTop: 34, height: 2, width: 150 * line, background: AMBER, opacity: 0.85 }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- hook ----------
const HookTitle = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.7);
  const name = reveal(t, 0.15, 2.0, Easing.out(Easing.quad));
  const years = reveal(t, 1.4, 1.6, Easing.out(Easing.quad));
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(${DARK},0.55) 0%, rgba(${DARK},0.25) 70%)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 168, letterSpacing: 22, color: WARM_WHITE, opacity: name, textShadow: shadow, paddingLeft: 22 }}>{o.name}</div>
        <div style={{ marginTop: 26, fontFamily: fonts.body, fontWeight: 400, fontSize: 44, letterSpacing: 14, color: AMBER, opacity: years, paddingLeft: 14 }}>{o.years}</div>
      </div>
    </AbsoluteFill>
  );
};

const Black34 = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.7);
  const num = reveal(t, 0.35, 1.2, Easing.out(Easing.quad));
  return (
    <AbsoluteFill style={{ opacity: env, backgroundColor: '#050505' }}>
      <div style={{ ...center, opacity: num }}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 400, fontSize: 420, color: WARM_WHITE, lineHeight: 1, opacity: 0.92 }}>{o.text}</div>
      </div>
    </AbsoluteFill>
  );
};

const Tile = ({ sym, num, name, fonts, s }) => (
  <div style={{
    width: 190, height: 220, border: `3px solid ${WARM_WHITE}`, borderRadius: 10, position: 'relative',
    transform: `scale(${0.94 + 0.06 * s})`, opacity: s, color: WARM_WHITE, background: 'rgba(255,255,255,0.04)',
  }}>
    <div style={{ position: 'absolute', top: 12, left: 16, fontFamily: fonts.body, fontSize: 26 }}>{num}</div>
    <div style={{ position: 'absolute', top: 46, width: '100%', textAlign: 'center', fontFamily: fonts.display, fontWeight: 500, fontSize: 118 }}>{sym}</div>
    <div style={{ position: 'absolute', bottom: 12, width: '100%', textAlign: 'center', fontFamily: fonts.body, fontSize: 22, letterSpacing: 2 }}>{name}</div>
  </div>
);

// Typographic nod to the show (periodic-table style) - not the AMC logo
const ShowLogo = ({ fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.6);
  const a = reveal(t, 0.2, 0.7);
  const b = reveal(t, 0.55, 0.7);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.72)` }} />
      <div style={center}>
        <div style={{ display: 'flex', gap: 18, alignItems: 'center' }}>
          <Tile sym="Br" num="35" name="BREAKING" fonts={fonts} s={a} />
          <Tile sym="Ba" num="56" name="BAD" fonts={fonts} s={b} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- labels ----------
const Label = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.5);
  const bar = reveal(t, 0, 0.5);
  const x = (1 - reveal(t, 0.1, 0.6)) * -24;
  return (
    <>
    <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(0deg, rgba(10,9,8,0.7) 0%, rgba(10,9,8,0) 28%)' }} />
    <div style={{ position: 'absolute', left: 120, bottom: 130 + lift, opacity: env, display: 'flex', alignItems: 'stretch', gap: 20, transform: `translateX(${x}px)` }}>
      <div style={{ width: 4, background: AMBER, transform: `scaleY(${bar})`, transformOrigin: 'top' }} />
      <div style={{ padding: '6px 0', textShadow: shadow }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 40, color: WARM_WHITE, letterSpacing: 0.5 }}>{o.name}</div>
        {o.role && <div style={{ fontFamily: fonts.body, fontWeight: 400, fontSize: 28, color: MUTED, marginTop: 4 }}>{o.role}</div>}
      </div>
    </div>
    </>
  );
};

const Tag = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.9, 0.9);
  const line = reveal(t, 0.1, 0.8);
  return (
    <>
    <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(180deg, rgba(10,9,8,0.62) 0%, rgba(10,9,8,0) 30%)' }} />
    <div style={{ position: 'absolute', left: 120, top: 110 + (o.row || 0) * 58, opacity: env, display: 'flex', alignItems: 'center', gap: 18, textShadow: shadow }}>
      <div style={{ width: 54 * line, height: 2, background: AMBER }} />
      <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 28, letterSpacing: 7, textTransform: 'uppercase', color: WARM_WHITE }}>{o.text}</div>
    </div>
    </>
  );
};

const Stat = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.6);
  const line = reveal(t, 0.15, 0.9);
  const sub = reveal(t, 0.7, 0.7);
  return (
    <div style={{ position: 'absolute', left: 120, bottom: 150 + lift, opacity: env, textShadow: shadow }}>
      <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: o.sub ? 62 : 84, letterSpacing: 2, color: WARM_WHITE, textTransform: o.sub ? 'uppercase' : 'none', transform: `translateY(${(1 - reveal(t, 0, 0.7)) * 14}px)` }}>{o.text}</div>
      <div style={{ marginTop: 14, height: 3, width: 560 * line, background: AMBER }} />
      {o.sub && <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 150, color: AMBER, opacity: sub, lineHeight: 1.05, marginTop: 6 }}>{o.sub}</div>}
    </div>
  );
};

// ---------- timeline ----------
const Timeline = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.7);
  const n = o.items.length;
  const x0 = 220;
  const w = 1480;
  const xs = o.items.map((_, i) => x0 + (n === 1 ? w / 2 : (w * i) / (n - 1)));
  const shown = o.items.map((it) => reveal(t, it.at / 1000, 0.6));
  let lastX = x0;
  o.items.forEach((it, i) => { if (shown[i] > 0) lastX = xs[i]; });
  const progress = o.items.reduce((acc, it, i) => (shown[i] > 0 ? Math.max(acc, xs[i] - x0 + (i === 0 ? 0 : 0)) : acc), 0);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(${DARK},0) 62%, rgba(${DARK},0.78) 100%)` }} />
      <div style={{ position: 'absolute', left: x0, top: 905, width: w, height: 2, background: 'rgba(245,237,224,0.22)' }} />
      <div style={{ position: 'absolute', left: x0, top: 905, width: progress, height: 3, background: AMBER, marginTop: -0.5 }} />
      {o.items.map((it, i) => {
        const s = shown[i];
        return (
          <div key={i} style={{ position: 'absolute', left: xs[i] - 160, top: 826, width: 320, textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * 10}px)`, textShadow: shadow }}>
            <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 52, color: WARM_WHITE, letterSpacing: 2 }}>{it.year}</div>
            <div style={{ height: 14 }} />
            <div style={{ margin: '0 auto', width: 16, height: 16, borderRadius: 8, background: AMBER, boxShadow: `0 0 0 6px rgba(230,184,118,0.22)` }} />
            <div style={{ marginTop: 16, fontFamily: fonts.body, fontWeight: 400, fontSize: 28, color: MUTED }}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- quote cards ----------
const Quote = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const env = useEnv(0.8, 0.7);
  const plain = o.style === 'plain';
  const long = o.style === 'long';
  const push = o.style === 'push';
  const lines = o.text.split('\n');
  const rise = (1 - reveal(t, 0.1, 1.0)) * 14;
  // "push": warm colour surge on arrival that settles back
  const surge = push ? interpolate(t, [0, 0.8, 2.4], [0, 0.55, 0], { ...clamp, easing: soft }) : 0;
  const scale = push ? interpolate(t, [0, total], [1.035, 1], clamp) : 1;
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},${plain ? 0.9 : 0.66})` }} />
      {push && <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, #ffb35e 0%, #8a4a1c 70%)', mixBlendMode: 'soft-light', opacity: surge * env }} />}
      <div style={{ ...center, transform: `scale(${scale}) translateY(${rise}px)` }}>
        {lines.map((l, i) => (
          <div key={i} style={{
            fontFamily: plain ? fonts.serif : fonts.serifItalic, fontStyle: plain ? 'normal' : 'italic', fontWeight: 500,
            fontSize: plain ? 150 : long ? 70 : 78, lineHeight: 1.28, color: WARM_WHITE, maxWidth: 1380, padding: '0 60px', textShadow: shadow,
          }}>{l}</div>
        ))}
        {!plain && <div style={{ marginTop: 40, height: 2, width: 120 * reveal(t, 0.5, 1.0), background: AMBER }} />}
      </div>
    </AbsoluteFill>
  );
};

// ---------- ch4: the date ----------
const CountUp = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.8);
  const from = o.to - 12;
  const v = Math.round(interpolate(t, [0.3, 1.9], [from, o.to], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const landed = reveal(t, 1.9, 0.5);
  const sub = reveal(t, 2.3, 0.9);
  const pulse = 1 + 0.025 * Math.sin(Math.min(1, landed) * Math.PI) ;
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.74)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 380, letterSpacing: 8, color: WARM_WHITE, lineHeight: 1, transform: `scale(${pulse})`, opacity: reveal(t, 0, 0.5) }}>{v}</div>
        <div style={{ marginTop: 20, fontFamily: fonts.serifItalic, fontStyle: 'italic', fontSize: 74, color: AMBER, opacity: sub, transform: `translateY(${(1 - sub) * 12}px)` }}>{o.sub}</div>
      </div>
    </AbsoluteFill>
  );
};

const Split = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.7);
  const l = reveal(t, 0.1, 0.8);
  const r = reveal(t, 0.9, 0.8);
  const div = reveal(t, 0, 0.9);
  const Col = ({ label, num, s, dx }) => (
    <div style={{ flex: 1, textAlign: 'center', opacity: s, transform: `translateX(${(1 - s) * dx}px)` }}>
      <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 34, letterSpacing: 10, textTransform: 'uppercase', color: AMBER }}>{label}</div>
      <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 250, color: WARM_WHITE, lineHeight: 1.05, marginTop: 8 }}>{num}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.72)` }} />
      <div style={{ ...center, flexDirection: 'row', padding: '0 120px' }}>
        <Col label={o.left[0]} num={o.left[1]} s={l} dx={-40} />
        <div style={{ width: 2, height: 360 * div, background: 'rgba(245,237,224,0.45)' }} />
        <Col label={o.right[0]} num={o.right[1]} s={r} dx={40} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- ch3: award graphic ----------
const Document = ({ fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.8);
  const s = reveal(t, 0, 1.0);
  const ink = '#3a2e22';
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <div style={{
        position: 'absolute', right: 170, top: 150, width: 560, height: 740, background: '#efe6d4', color: ink,
        transform: `translateY(${(1 - s) * 60}px) rotate(${-2.2 + (1 - s) * 3}deg)`, boxShadow: '0 30px 80px rgba(0,0,0,0.55)',
        border: `1px solid rgba(58,46,34,0.4)`, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center',
      }}>
        <div style={{ position: 'absolute', inset: 18, border: `3px double ${ink}`, opacity: 0.55 }} />
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 26, letterSpacing: 8 }}>SAG-AFTRA</div>
        <div style={{ fontFamily: fonts.body, fontSize: 22, letterSpacing: 6, marginTop: 10, opacity: 0.8 }}>MEDIA ACCESS AWARDS</div>
        <div style={{ width: 90, height: 2, background: ink, margin: '38px 0', opacity: 0.6 }} />
        <div style={{ fontFamily: fonts.serif, fontWeight: 600, fontSize: 74, lineHeight: 1.05 }}>Harold<br />Russell<br />Award</div>
        <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 96, marginTop: 38, letterSpacing: 4 }}>2013</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- support lines ----------
const Line988 = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.8, 0.8);
  const a = reveal(t, 0.2, 0.8);
  const b = reveal(t, 0.7, 0.9);
  const long = o.l2.length > 20;
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.94)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.body, fontWeight: 400, fontSize: 50, letterSpacing: 3, color: MUTED, opacity: a }}>{o.l1}</div>
        <div style={{ marginTop: 24, fontFamily: fonts.display, fontWeight: 500, fontSize: long ? 96 : 150, letterSpacing: long ? 4 : 6, color: '#fff', opacity: b, transform: `translateY(${(1 - b) * 10}px)` }}>{o.l2}</div>
      </div>
    </AbsoluteFill>
  );
};

const Final = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const scrim = interpolate(t, [0, 2.2], [0, 0.82], { ...clamp, easing: soft });
  const lines = o.text.split('|').map((l) => l.split(' '));
  const flat = lines.flat();
  let k = 0;
  const brand = interpolate(t, [total - 3.2, total - 1.4], [0, 1], { ...clamp, easing: soft });
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(${DARK},${scrim})` }} />
      <div style={{ ...center, justifyContent: 'center', transform: 'translateY(-90px)' }}>
        {lines.map((ws, li) => (
          <div key={li} style={{ display: 'flex', gap: 22, justifyContent: 'center', marginTop: li ? 10 : 0 }}>
            {ws.map((w) => {
              const at = (o.words.length === flat.length ? o.words[k].at : (k * 500)) / 1000;
              const s = reveal(t, at, 0.9, soft);
              k += 1;
              return <span key={k} style={{ fontFamily: fonts.serif, fontWeight: 500, fontSize: 96, color: WARM_WHITE, opacity: s, transform: `translateY(${(1 - s) * 12}px)`, display: 'inline-block' }}>{w}</span>;
            })}
          </div>
        ))}
      </div>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 150, textAlign: 'center', opacity: brand }}>
        <div style={{ margin: '0 auto 26px', width: 90, height: 2, background: AMBER }} />
        <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 64, letterSpacing: 30, paddingLeft: 30, color: WARM_WHITE }}>{o.channel}</div>
      </div>
    </AbsoluteFill>
  );
};

const MAP = {
  chapter: ChapterCard, hooktitle: HookTitle, black34: Black34, showlogo: ShowLogo, name: Label, location: Tag,
  stat: Stat, timeline: Timeline, quote: Quote, countup: CountUp, split: Split, document: Document, line988: Line988, final: Final,
};

export const Overlay = ({ o, lift, fonts }) => {
  const C = MAP[o.kind];
  return C ? <C o={o} lift={lift} fonts={fonts} /> : null;
};
