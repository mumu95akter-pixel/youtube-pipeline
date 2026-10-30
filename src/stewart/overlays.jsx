import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import geo from './geo.json';

const WARM_WHITE = '#F5EDE0';
const AMBER = '#E6B876';
const GOLD = '#D9A441';
const MUTED = 'rgba(245,237,224,0.72)';
const DARK = '10,9,8';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
const out = Easing.out(Easing.cubic);
const soft = Easing.inOut(Easing.sin);
const expo = Easing.out(Easing.exp);
const back = Easing.out(Easing.back(1.6)); // only used in scene 06 / 09 overlays

const useT = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};
// 0 -> 1 -> 0 envelope in seconds
const useEnv = (inS, outS, easing = soft) => {
  const t = useT();
  const { fps, durationInFrames } = useVideoConfig();
  const total = durationInFrames / fps;
  return Math.min(
    interpolate(t, [0, inS], [0, 1], { ...clamp, easing }),
    interpolate(t, [total - outS, total], [1, 0], { ...clamp, easing }),
  );
};
const reveal = (t, start, dur = 0.8, easing = out) => interpolate(t, [start, start + dur], [0, 1], { ...clamp, easing });

const center = { position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' };
const shadow = '0 2px 18px rgba(0,0,0,0.55)';

// ---------- full-screen black (pattern interrupt) ----------
const Black = ({ o }) => {
  const env = useEnv(o.fadeIn ?? 0.3, o.fadeOut ?? 0.3);
  return <AbsoluteFill style={{ backgroundColor: '#050505', opacity: env }} />;
};

// ---------- chapter title: full screen, centred, clean sans, fade in / out ----------
const ChapterCard = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(interpolate(t, [0, 0.5], [0, 1], clamp), interpolate(t, [total - 0.5, total], [1, 0], clamp));
  const text = interpolate(t, [0.2, 1.0, total - 0.6, total - 0.1], [0, 1, 1, 0], { ...clamp, easing: soft });
  const line = interpolate(t, [0.5, 1.4], [0, 1], { ...clamp, easing: out });
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},${o.solid ? 1 : 0.86})` }} />
      <div style={{ ...center, opacity: text }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 500, fontSize: 96, letterSpacing: 6, color: WARM_WHITE, padding: '0 80px', transform: `translateY(${(1 - text) * 8}px)` }}>{o.text}</div>
        <div style={{ marginTop: 36, height: 2, width: 150 * line, background: AMBER, opacity: 0.85 }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- video title card (after "This is the life of Patrick Stewart.") ----------
const VideoTitle = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.9, 1.0);
  const a = reveal(t, 0.3, 1.2, expo);
  const b = reveal(t, 1.0, 1.2, expo);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(${DARK},0.78) 0%, rgba(${DARK},0.5) 80%)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 500, fontSize: 104, lineHeight: 1.1, color: WARM_WHITE, maxWidth: 1500, opacity: a, transform: `translateY(${(1 - a) * 12}px)`, textShadow: shadow }}>{o.line1}</div>
        <div style={{ marginTop: 26, fontFamily: fonts.serifItalic, fontStyle: 'italic', fontSize: 66, color: AMBER, opacity: b, transform: `translateY(${(1 - b) * 12}px)` }}>{o.line2}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- name label / location tag ----------
const Label = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.6);
  const bar = reveal(t, 0, 0.6);
  const x = (1 - reveal(t, 0.1, 0.8)) * -24;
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

const Tag = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.9, 0.9);
  const line = reveal(t, 0.1, 0.9);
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

// ---------- map: UK pin on Mirfield, or UK -> LA arc ----------
const MapCard = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.9, 0.9);
  const m = geo[o.map];
  const isArc = o.map === 'arc';
  const scale = isArc ? 1.0 : 0.62;
  const p0 = m.pins.Mirfield;
  const p1 = m.pins['Los Angeles'];
  const pin = reveal(t, isArc ? 0.3 : 0.8, 0.9);
  const grow = reveal(t, 1.0, 2.2, soft);
  let arc = null;
  if (isArc) {
    const [x0, y0] = p0;
    const [x1, y1] = p1;
    const cx = (x0 + x1) / 2;
    const cy = Math.min(y0, y1) - 190;
    arc = `M${x0},${y0} Q${cx},${cy} ${x1},${y1}`;
  }
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.82)` }} />
      <div style={{ position: 'absolute', left: '50%', top: '50%', width: m.w * scale, height: m.h * scale, transform: 'translate(-50%, -50%)' }}>
        <svg viewBox={`0 0 ${m.w} ${m.h}`} width={m.w * scale} height={m.h * scale} style={{ overflow: 'visible' }}>
          {Object.entries(m.paths).map(([id, d]) => (
            <path key={id} d={d} fill={id === 'GBR' || id === 'USA' ? 'rgba(245,237,224,0.16)' : 'rgba(245,237,224,0.07)'} stroke="rgba(245,237,224,0.35)" strokeWidth={isArc ? 1.2 : 1.6} />
          ))}
          {isArc && <path d={arc} fill="none" stroke={AMBER} strokeWidth="3" strokeDasharray="10 9" pathLength="1" style={{ strokeDasharray: `${grow} 1`, strokeDashoffset: 0 }} />}
          {[['Mirfield', p0], ...(isArc ? [['Los Angeles', p1]] : [])].map(([n, p]) => {
            const s = n === 'Los Angeles' ? reveal(t, 3.0, 0.8) : pin;
            return (
              <g key={n} opacity={s}>
                <circle cx={p[0]} cy={p[1]} r={(isArc ? 9 : 12) + 20 * (1 - s)} fill={AMBER} />
                <circle cx={p[0]} cy={p[1]} r={(isArc ? 20 : 26)} fill="none" stroke={AMBER} strokeWidth="2" opacity={0.5} />
              </g>
            );
          })}
        </svg>
        <div style={{ position: 'absolute', left: p0[0] * scale + (isArc ? -20 : 46), top: p0[1] * scale - (isArc ? 72 : 20), transform: isArc ? 'translateX(-100%)' : undefined, opacity: pin, fontFamily: fonts.body, fontWeight: 600, fontSize: 32, letterSpacing: 5, textTransform: 'uppercase', color: WARM_WHITE, whiteSpace: 'nowrap', textShadow: shadow }}>{isArc ? 'Mirfield' : 'Mirfield, West Yorkshire'}</div>
        {isArc && <div style={{ position: 'absolute', left: p1[0] * scale + 28, top: p1[1] * scale - 18, opacity: reveal(t, 3.0, 0.8), fontFamily: fonts.body, fontWeight: 600, fontSize: 32, letterSpacing: 5, textTransform: 'uppercase', color: WARM_WHITE, whiteSpace: 'nowrap', textShadow: shadow }}>Los Angeles</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- stat ----------
const Stat = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.7);
  const line = reveal(t, 0.15, 1.0);
  const num = o.to != null ? Math.round(interpolate(t, [0.3, 2.2], [0, o.to], { ...clamp, easing: soft })) : null;
  return (
    <div style={{ position: 'absolute', left: 120, bottom: 150 + lift, opacity: env, textShadow: shadow }}>
      <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 150, color: AMBER, lineHeight: 1.0, transform: `translateY(${(1 - reveal(t, 0, 0.8)) * 14}px)` }}>
        {num != null ? `${num}${o.suffix || ''}` : o.big}
      </div>
      <div style={{ marginTop: 10, height: 3, width: 560 * line, background: AMBER }} />
      <div style={{ marginTop: 14, fontFamily: fonts.display, fontWeight: 500, fontSize: 52, letterSpacing: 4, color: WARM_WHITE, textTransform: 'uppercase' }}>{o.text}</div>
      {o.sub && <div style={{ marginTop: 6, fontFamily: fonts.body, fontSize: 30, color: MUTED }}>{o.sub}</div>}
    </div>
  );
};

// ---------- timeline ----------
const Timeline = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.8);
  const n = o.items.length;
  const x0 = 260;
  const w = 1400;
  const xs = o.items.map((_, i) => x0 + (n === 1 ? w / 2 : (w * i) / (n - 1)));
  const shown = o.items.map((it) => reveal(t, it.at / 1000, 0.8));
  const progress = o.items.reduce((acc, it, i) => {
    const prev = i === 0 ? x0 : xs[i - 1];
    return acc + (xs[i] - prev) * shown[i];
  }, 0);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(${DARK},0) 58%, rgba(${DARK},0.82) 100%)` }} />
      <div style={{ position: 'absolute', left: x0, top: 905, width: w, height: 2, background: 'rgba(245,237,224,0.22)' }} />
      <div style={{ position: 'absolute', left: x0, top: 905, width: progress, height: 3, background: AMBER, marginTop: -0.5 }} />
      {o.items.map((it, i) => {
        const s = shown[i];
        return (
          <div key={i} style={{ position: 'absolute', left: xs[i] - 180, top: 826, width: 360, textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * 10}px)`, textShadow: shadow }}>
            <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 52, color: WARM_WHITE, letterSpacing: 2 }}>{it.year}</div>
            <div style={{ height: 14 }} />
            <div style={{ margin: '0 auto', width: 16, height: 16, borderRadius: 8, background: AMBER, boxShadow: '0 0 0 6px rgba(230,184,118,0.22)' }} />
            <div style={{ marginTop: 16, fontFamily: fonts.body, fontWeight: 400, fontSize: 28, color: MUTED }}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- quote card (+ gold underline motif that pays off the McKellen open loop) ----------
const Quote = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const env = useEnv(0.9, 0.8);
  const lines = o.text.split('\n');
  const rise = (1 - reveal(t, 0.1, 1.1)) * 14;
  const ul = reveal(t, 0.8, 1.4, soft);
  const size = o.size || (lines.length > 3 ? 62 : 74);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},${o.scrim ?? 0.74})` }} />
      <div style={{ ...center, transform: `translateY(${rise}px)` }}>
        {o.mark && <div style={{ fontFamily: fonts.serif, fontSize: 150, lineHeight: 0.6, color: AMBER, opacity: 0.8, marginBottom: 20 }}>{'“'}</div>}
        {lines.map((l, i) => (
          <div key={i} style={{ fontFamily: fonts.serifItalic, fontStyle: 'italic', fontWeight: 500, fontSize: size, lineHeight: 1.26, color: WARM_WHITE, maxWidth: 1400, padding: '0 60px', textShadow: shadow }}>{l}</div>
        ))}
        {o.gold ? (
          <div style={{ marginTop: 34, height: 4, width: 520 * ul, background: GOLD, boxShadow: '0 0 18px rgba(217,164,65,0.55)' }} />
        ) : (
          <div style={{ marginTop: 38, height: 2, width: 120 * reveal(t, 0.5, 1.0), background: AMBER }} />
        )}
        {o.attr && <div style={{ marginTop: 30, fontFamily: fonts.body, fontWeight: 600, fontSize: 32, letterSpacing: 6, textTransform: 'uppercase', color: AMBER, opacity: reveal(t, 1.2, 0.9) }}>{o.attr}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- a soft gold underline that sits under "one line we'll come back to" ----------
const GoldMark = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 1.0);
  const ul = reveal(t, 0.2, 1.4, soft);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: 260, textAlign: 'center' }}>
        <div style={{ display: 'inline-block' }}>
          <div style={{ fontFamily: fonts.serifItalic, fontStyle: 'italic', fontSize: 60, color: WARM_WHITE, textShadow: shadow }}>{o.text}</div>
          <div style={{ marginTop: 12, height: 4, width: `${100 * ul}%`, background: GOLD, boxShadow: '0 0 18px rgba(217,164,65,0.55)' }} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- animated subtitles: bites and key phrases ----------
const Caption = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.25, 0.25);
  const rise = (1 - reveal(t, 0, 0.45)) * 10;
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(0deg, rgba(10,9,8,0.62) 0%, rgba(10,9,8,0) 26%)' }} />
      <div style={{ position: 'absolute', left: 0, right: 0, bottom: o.key ? 210 : 96, textAlign: 'center', opacity: env, transform: `translateY(${rise}px)`, textShadow: '0 2px 14px rgba(0,0,0,0.8)' }}>
        <span style={{ fontFamily: o.key ? fonts.serifItalic : fonts.body, fontStyle: o.key ? 'italic' : 'normal', fontWeight: o.key ? 500 : 600, fontSize: o.key ? 66 : 46, color: WARM_WHITE, padding: '0 140px', display: 'inline-block', lineHeight: 1.28 }}>{o.text}</span>
      </div>
    </>
  );
};

// ---------- "Make it so." / "Engage." kinetic type (scene 06 only: one spring allowed) ----------
const Kinetic = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.15, 0.5);
  const words = o.text.split(' ');
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.55)` }} />
      <div style={{ ...center, flexDirection: 'row', gap: 44 }}>
        {words.map((w, i) => {
          const s = reveal(t, 0.05 + i * 0.22, 0.7, back);
          return <span key={i} style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: o.size || 210, letterSpacing: 8, color: i === words.length - 1 ? AMBER : WARM_WHITE, opacity: Math.min(1, s * 1.6), transform: `scale(${0.82 + 0.18 * s}) translateY(${(1 - s) * 30}px)`, textTransform: 'uppercase', textShadow: shadow }}>{w}</span>;
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- awards: stagger-reveal list over stage stills (scene 08) ----------
const Awards = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.8, 0.9);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(90deg, rgba(${DARK},0.86) 0%, rgba(${DARK},0.55) 55%, rgba(${DARK},0.1) 100%)` }} />
      <div style={{ position: 'absolute', left: 140, top: 0, bottom: 0, display: 'flex', flexDirection: 'column', justifyContent: 'center', gap: 34 }}>
        {o.items.map((it, i) => {
          const s = reveal(t, it.at / 1000, 1.0, expo);
          return (
            <div key={i} style={{ opacity: s, transform: `translateX(${(1 - s) * -30}px)`, textShadow: shadow }}>
              <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 70, letterSpacing: 3, color: WARM_WHITE, textTransform: 'uppercase' }}>{it.title}</div>
              <div style={{ marginTop: 6, fontFamily: fonts.body, fontSize: 32, color: AMBER, letterSpacing: 1 }}>{it.sub}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- "Sir Patrick." alone on screen, with the one lens flare ----------
const Solo = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.7);
  const s = reveal(t, 0.15, 1.3, expo);
  const flare = interpolate(t, [0.1, 0.9, 1.9], [0, 1, 0], { ...clamp, easing: soft });
  const fx = interpolate(t, [0, 2.2], [18, 78], clamp);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.8)` }} />
      {o.flare && (
        <AbsoluteFill style={{ opacity: flare * 0.9, mixBlendMode: 'screen' }}>
          <div style={{ position: 'absolute', left: `${fx}%`, top: '44%', width: 560, height: 560, marginLeft: -280, marginTop: -280, borderRadius: '50%', background: 'radial-gradient(circle, rgba(255,226,170,0.9) 0%, rgba(255,190,110,0.35) 28%, rgba(255,170,90,0) 68%)' }} />
          <div style={{ position: 'absolute', left: 0, right: 0, top: '44%', height: 3, background: 'linear-gradient(90deg, rgba(255,214,150,0) 0%, rgba(255,214,150,0.65) 50%, rgba(255,214,150,0) 100%)' }} />
        </AbsoluteFill>
      )}
      <div style={center}>
        <div style={{ fontFamily: fonts.serif, fontWeight: 500, fontSize: 190, letterSpacing: 4, color: WARM_WHITE, opacity: s, transform: `translateY(${(1 - s) * 14}px)`, textShadow: shadow }}>{o.text}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- a single big date (Avengers: Doomsday) ----------
const DateHold = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(1.0, 1.0);
  const a = reveal(t, 0.2, 1.2, expo);
  const b = reveal(t, 1.0, 1.2, expo);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.74)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.body, fontWeight: 400, fontSize: 40, letterSpacing: 10, textTransform: 'uppercase', color: MUTED, opacity: a }}>{o.l1}</div>
        <div style={{ marginTop: 18, fontFamily: fonts.display, fontWeight: 500, fontSize: 250, letterSpacing: 6, color: WARM_WHITE, lineHeight: 1, opacity: b, transform: `translateY(${(1 - b) * 14}px)` }}>{o.date}</div>
        <div style={{ marginTop: 18, height: 3, width: 420 * b, background: AMBER }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- warm light leak, once, on the cut into the bowler hats ----------
const LightLeak = ({ o }) => {
  const t = useT();
  const total = o.dur / 1000;
  const v = interpolate(t, [0, total * 0.4, total], [0, 0.85, 0], { ...clamp, easing: soft });
  const x = interpolate(t, [0, total], [-10, 70], clamp);
  return (
    <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: v }}>
      <div style={{ position: 'absolute', left: `${x}%`, top: -200, width: 900, height: 1500, transform: 'rotate(14deg)', background: 'linear-gradient(90deg, rgba(255,150,70,0) 0%, rgba(255,170,80,0.55) 45%, rgba(255,220,150,0.35) 60%, rgba(255,150,70,0) 100%)', filter: 'blur(40px)' }} />
    </AbsoluteFill>
  );
};

// ---------- SENPAI end card ----------
const EndCard = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const env = Math.min(interpolate(t, [0, 1.5], [0, 1], { ...clamp, easing: soft }), interpolate(t, [total - 2.5, total], [1, 0], { ...clamp, easing: soft }));
  const a = reveal(t, 0.6, 1.6, expo);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.94)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.display, fontWeight: 500, fontSize: 130, letterSpacing: 40, paddingLeft: 40, color: WARM_WHITE, opacity: a, transform: `translateY(${(1 - a) * 10}px)` }}>{o.channel}</div>
        <div style={{ marginTop: 28, height: 2, width: 140 * a, background: AMBER }} />
        <div style={{ marginTop: 28, fontFamily: fonts.body, fontWeight: 400, fontSize: 34, letterSpacing: 8, textTransform: 'uppercase', color: MUTED, opacity: reveal(t, 1.6, 1.4) }}>{o.sub}</div>
      </div>
    </AbsoluteFill>
  );
};

const MAP = {
  black: Black, chapter: ChapterCard, videotitle: VideoTitle, name: Label, location: Tag, map: MapCard, stat: Stat,
  timeline: Timeline, quote: Quote, goldmark: GoldMark, caption: Caption, kinetic: Kinetic, awards: Awards,
  solo: Solo, datehold: DateHold, lightleak: LightLeak, endcard: EndCard,
};

export const Overlay = ({ o, lift, fonts }) => {
  const C = MAP[o.kind];
  return C ? <C o={o} lift={lift} fonts={fonts} /> : null;
};
