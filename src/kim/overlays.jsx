import React from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';

// Kim video palette — warm, documentary but with modern editorial edge
const CREAM     = '#F5EDE0';
const AMBER     = '#D4924A';
const GOLD      = '#C4802A';
const INK       = '#0C0B0A';
const MUTED     = 'rgba(245,237,224,0.70)';
const DARK_RGB  = '12,11,10';
const RED_FERRARI = '#E8000D';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
const soft  = Easing.inOut(Easing.sin);
const out   = Easing.out(Easing.cubic);
const expo  = Easing.out(Easing.exp);
const back  = Easing.out(Easing.back(1.7));
const elastic = (s) => Easing.out({ ...Easing.elastic(1) });  // simplified

const useT = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};

const useEnv = (inS, outS, easing = soft) => {
  const t = useT();
  const { fps, durationInFrames } = useVideoConfig();
  const total = durationInFrames / fps;
  return Math.min(
    interpolate(t, [0, inS], [0, 1], { ...clamp, easing }),
    interpolate(t, [total - outS, total], [1, 0], { ...clamp, easing }),
  );
};

const reveal = (t, start, dur = 0.8, easing = out) =>
  interpolate(t, [start, start + dur], [0, 1], { ...clamp, easing });

const center = {
  position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column',
  alignItems: 'center', justifyContent: 'center', textAlign: 'center',
};
const shadow = '0 2px 18px rgba(0,0,0,0.55)';

// -------------------------------------------------------- Chapter title card
const ChapterCard = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(
    interpolate(t, [0, 0.5], [0, 1], clamp),
    interpolate(t, [total - 0.5, total], [1, 0], clamp),
  );
  const text = interpolate(t, [0.2, 1.0, total - 0.6, total - 0.1], [0, 1, 1, 0], { ...clamp, easing: soft });
  const line = reveal(t, 0.5, 1.4);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ background: `rgba(${DARK_RGB},${o.solid ? 1 : 0.88})` }} />
      <div style={{ ...center, opacity: text }}>
        <div style={{
          fontFamily: fonts.sans, fontWeight: 600, fontSize: 82, letterSpacing: 8,
          textTransform: 'uppercase', color: CREAM, padding: '0 80px',
          transform: `translateY(${(1 - text) * 10}px)`,
        }}>
          {o.text}
        </div>
        <div style={{ marginTop: 32, height: 2, width: 140 * line, background: AMBER, opacity: 0.9 }} />
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Video title card
const VideoTitle = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.9, 1.0);
  const a = reveal(t, 0.3, 1.2, expo);
  const b = reveal(t, 1.0, 1.2, expo);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(${DARK_RGB},0.82) 0%, rgba(${DARK_RGB},0.5) 80%)` }} />
      <div style={center}>
        <div style={{
          fontFamily: fonts.serif, fontWeight: 600, fontSize: 94, lineHeight: 1.15, color: CREAM,
          maxWidth: 1520, opacity: a, transform: `translateY(${(1 - a) * 14}px)`, textShadow: shadow,
        }}>
          {o.line1}
        </div>
        <div style={{
          marginTop: 28, fontFamily: fonts.serifItalic, fontStyle: 'italic', fontSize: 58,
          color: AMBER, opacity: b, transform: `translateY(${(1 - b) * 12}px)`,
        }}>
          {o.line2}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Name label (lower-third)
const NameLabel = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.6);
  const bar = reveal(t, 0, 0.6);
  const x = (1 - reveal(t, 0.1, 0.8)) * -28;
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(0deg, rgba(12,11,10,0.72) 0%, rgba(12,11,10,0) 30%)' }} />
      <div style={{
        position: 'absolute', left: 120, bottom: 130,
        opacity: env, display: 'flex', alignItems: 'stretch', gap: 20,
        transform: `translateX(${x}px)`,
      }}>
        <div style={{ width: 4, background: AMBER, transform: `scaleY(${bar})`, transformOrigin: 'top' }} />
        <div style={{ padding: '6px 0', textShadow: shadow }}>
          <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 38, color: CREAM, letterSpacing: 0.5 }}>{o.name}</div>
          {o.role && <div style={{ fontFamily: fonts.sans, fontWeight: 400, fontSize: 26, color: MUTED, marginTop: 4 }}>{o.role}</div>}
        </div>
      </div>
    </>
  );
};

// -------------------------------------------------------- Location / source tag (top left)
const LocationTag = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.7);
  const line = reveal(t, 0.1, 0.9);
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(180deg, rgba(12,11,10,0.62) 0%, rgba(12,11,10,0) 28%)' }} />
      <div style={{
        position: 'absolute', left: 120, top: 110,
        opacity: env, display: 'flex', alignItems: 'center', gap: 18, textShadow: shadow,
      }}>
        <div style={{ width: 52 * line, height: 2, background: AMBER }} />
        <div style={{
          fontFamily: fonts.sans, fontWeight: 700, fontSize: 26,
          letterSpacing: 7, textTransform: 'uppercase', color: CREAM,
        }}>
          {o.text}
        </div>
      </div>
    </>
  );
};

// -------------------------------------------------------- Source tag (bottom left, small)
const SourceTag = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.5);
  const x = (1 - reveal(t, 0, 0.7)) * -16;
  return (
    <div style={{
      position: 'absolute', left: 80, bottom: 56, opacity: env * 0.82,
      transform: `translateX(${x}px)`,
      display: 'flex', alignItems: 'center', gap: 12,
    }}>
      <div style={{ width: 3, height: 18, background: AMBER }} />
      <div style={{
        fontFamily: fonts.sans, fontWeight: 500, fontSize: 22,
        color: MUTED, letterSpacing: 1.5, textShadow: '0 1px 10px rgba(0,0,0,0.8)',
      }}>
        {o.text}
      </div>
    </div>
  );
};

// -------------------------------------------------------- Stat count-up
const Stat = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.7);
  const line = reveal(t, 0.15, 1.0);
  const num = o.to != null
    ? Math.round(interpolate(t, [0.3, 2.4], [0, o.to], { ...clamp, easing: soft }))
    : null;
  return (
    <div style={{ position: 'absolute', left: 120, bottom: 150, opacity: env, textShadow: shadow }}>
      <div style={{
        fontFamily: fonts.display, fontWeight: 700, fontSize: 150, color: AMBER, lineHeight: 1.0,
        transform: `translateY(${(1 - reveal(t, 0, 0.8)) * 14}px)`,
      }}>
        {num != null ? `${num}${o.suffix || ''}` : o.big}
      </div>
      <div style={{ marginTop: 10, height: 3, width: 560 * line, background: AMBER }} />
      <div style={{
        marginTop: 14, fontFamily: fonts.display, fontWeight: 600, fontSize: 48,
        letterSpacing: 4, color: CREAM, textTransform: 'uppercase',
      }}>
        {o.text}
      </div>
      {o.sub && <div style={{ marginTop: 6, fontFamily: fonts.sans, fontSize: 28, color: MUTED }}>{o.sub}</div>}
    </div>
  );
};

// -------------------------------------------------------- Timeline draw
const Timeline = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.8);
  const n = o.items.length;
  const x0 = 260, w = 1400;
  const xs = o.items.map((_, i) => x0 + (n === 1 ? w / 2 : (w * i) / (n - 1)));
  const shown = o.items.map((it) => reveal(t, it.at / 1000, 0.8));
  const progress = o.items.reduce((acc, it, i) => {
    const prev = i === 0 ? x0 : xs[i - 1];
    return acc + (xs[i] - prev) * shown[i];
  }, 0);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(${DARK_RGB},0) 58%, rgba(${DARK_RGB},0.84) 100%)` }} />
      <div style={{ position: 'absolute', left: x0, top: 905, width: w, height: 2, background: 'rgba(245,237,224,0.20)' }} />
      <div style={{ position: 'absolute', left: x0, top: 905, width: progress, height: 3, background: AMBER, marginTop: -0.5 }} />
      {o.items.map((it, i) => {
        const s = shown[i];
        return (
          <div key={i} style={{
            position: 'absolute', left: xs[i] - 180, top: 826, width: 360,
            textAlign: 'center', opacity: s, transform: `translateY(${(1 - s) * 10}px)`,
            textShadow: shadow,
          }}>
            <div style={{ fontFamily: fonts.display, fontWeight: 600, fontSize: 50, color: CREAM, letterSpacing: 2 }}>{it.year}</div>
            <div style={{ height: 14 }} />
            <div style={{ margin: '0 auto', width: 16, height: 16, borderRadius: 8, background: AMBER, boxShadow: '0 0 0 6px rgba(212,146,74,0.22)' }} />
            <div style={{ marginTop: 16, fontFamily: fonts.sans, fontWeight: 400, fontSize: 26, color: MUTED }}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Quote card
const Quote = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const env = useEnv(0.9, 0.8);
  const lines = o.text.split('\n');
  const rise = (1 - reveal(t, 0.1, 1.1)) * 14;
  const ul = reveal(t, 0.8, 1.4, soft);
  const size = o.size || (lines.length > 3 ? 60 : 72);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK_RGB},${o.scrim ?? 0.76})` }} />
      <div style={{ ...center, transform: `translateY(${rise}px)` }}>
        {lines.map((l, i) => (
          <div key={i} style={{
            fontFamily: o.size && o.size > 150 ? fonts.display : fonts.serifItalic,
            fontStyle: o.size && o.size > 150 ? 'normal' : 'italic',
            fontWeight: o.size && o.size > 150 ? 700 : 500,
            fontSize: size, lineHeight: 1.28, color: CREAM, maxWidth: 1420, padding: '0 60px',
            textShadow: shadow,
          }}>
            {l}
          </div>
        ))}
        <div style={{ marginTop: 34, height: 2, width: 120 * reveal(t, 0.5, 1.0), background: AMBER }} />
        {o.attr && (
          <div style={{
            marginTop: 28, fontFamily: fonts.sans, fontWeight: 600, fontSize: 30,
            letterSpacing: 6, textTransform: 'uppercase', color: AMBER, opacity: reveal(t, 1.2, 0.9),
          }}>
            {o.attr}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Gun quote card (black, no re-enactment)
const GunQuote = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(
    interpolate(t, [0, 0.8], [0, 1], clamp),
    interpolate(t, [total - 0.8, total], [1, 0], clamp),
  );
  const text = reveal(t, 0.4, 1.4, soft);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ backgroundColor: '#050404' }} />
      <div style={{ ...center, opacity: text, transform: `translateY(${(1 - text) * 10}px)` }}>
        <div style={{
          fontFamily: fonts.serifItalic, fontStyle: 'italic', fontWeight: 500,
          fontSize: 72, lineHeight: 1.35, color: CREAM, maxWidth: 1400, padding: '0 80px',
          textShadow: shadow,
        }}>
          {o.text}
        </div>
        <div style={{ marginTop: 28, height: 2, width: 110 * reveal(t, 0.6, 1.0), background: AMBER }} />
        {o.attr && (
          <div style={{
            marginTop: 24, fontFamily: fonts.sans, fontWeight: 400, fontSize: 24,
            letterSpacing: 5, textTransform: 'uppercase', color: MUTED, opacity: 0.7,
          }}>
            {o.attr}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- UNCONFIRMED label
const Unconfirmed = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.8, 0.8);
  const x = (1 - reveal(t, 0, 0.7)) * -20;
  return (
    <div style={{
      position: 'absolute', left: 120, top: 180, opacity: env,
      transform: `translateX(${x}px)`,
      display: 'flex', alignItems: 'flex-start', gap: 16,
    }}>
      <div style={{ marginTop: 4, width: 4, height: 40, background: '#e05020', flexShrink: 0 }} />
      <div style={{ textShadow: shadow }}>
        {o.text.split('\n').map((l, i) => (
          <div key={i} style={{
            fontFamily: fonts.sans, fontWeight: i === 0 ? 700 : 400,
            fontSize: i === 0 ? 28 : 22,
            letterSpacing: i === 0 ? 3 : 0.5,
            textTransform: i === 0 ? 'uppercase' : 'none',
            color: i === 0 ? '#e05020' : MUTED,
            marginBottom: i === 0 ? 4 : 0,
          }}>
            {l}
          </div>
        ))}
      </div>
    </div>
  );
};

// -------------------------------------------------------- Caption (subtitle)
const Caption = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.25, 0.25);
  const rise = (1 - reveal(t, 0, 0.4)) * 10;
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(0deg, rgba(12,11,10,0.60) 0%, rgba(12,11,10,0) 24%)' }} />
      <div style={{
        position: 'absolute', left: 0, right: 0, bottom: 96,
        textAlign: 'center', opacity: env, transform: `translateY(${rise}px)`,
        textShadow: '0 2px 14px rgba(0,0,0,0.85)',
      }}>
        <span style={{
          fontFamily: fonts.sans, fontWeight: 600, fontSize: 44, color: CREAM,
          padding: '0 140px', display: 'inline-block', lineHeight: 1.3,
        }}>
          {o.text}
        </span>
      </div>
    </>
  );
};

// -------------------------------------------------------- Kinetic text: 3 staggered words
const Kinetic = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.2, 0.5);
  const words = o.words || o.text?.split(' ') || [];
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK_RGB},0.55)` }} />
      <div style={{ ...center, flexDirection: 'row', flexWrap: 'wrap', gap: 36 }}>
        {words.map((w, i) => {
          const s = reveal(t, 0.05 + i * 0.26, 0.75, back);
          return (
            <div key={i} style={{
              fontFamily: fonts.sans, fontWeight: 700, fontSize: 78,
              letterSpacing: 3, textTransform: 'uppercase', color: CREAM,
              opacity: s, transform: `translateY(${(1 - s) * 12}px)`,
              textShadow: shadow,
            }}>
              {w}
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- "IN HER OWN WORDS" header
const Header = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.7);
  const line = reveal(t, 0.2, 1.0);
  const textR = reveal(t, 0, 0.8, expo);
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(180deg, rgba(12,11,10,0.70) 0%, rgba(12,11,10,0) 30%)' }} />
      <div style={{ position: 'absolute', top: 80, left: 0, right: 0, textAlign: 'center', opacity: env }}>
        <div style={{
          fontFamily: fonts.sans, fontWeight: 700, fontSize: 30,
          letterSpacing: 12, textTransform: 'uppercase', color: AMBER,
          opacity: textR, clipPath: `inset(0 ${(1 - textR) * 50}% 0 0)`,
        }}>
          {o.text}
        </div>
        <div style={{ margin: '8px auto 0', height: 2, width: 220 * line, background: AMBER, opacity: 0.7 }} />
      </div>
    </>
  );
};

// -------------------------------------------------------- Document reveal (LARB)
const DocumentReveal = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(
    interpolate(t, [0, 0.6], [0, 1], clamp),
    interpolate(t, [total - 0.6, total], [1, 0], clamp),
  );
  const paper = reveal(t, 0.3, 1.0, soft);
  const text = reveal(t, 0.6, 1.0, out);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ background: `rgba(${DARK_RGB},0.88)` }} />
      <div style={{ ...center, opacity: paper, transform: `scale(${0.95 + 0.05 * paper}) translateY(${(1 - paper) * 16}px)` }}>
        <div style={{
          background: '#f0e8d8', borderRadius: 4, padding: '48px 72px 56px',
          maxWidth: 1100, boxShadow: '0 32px 80px rgba(0,0,0,0.7)',
          transform: `rotate(${(1 - paper) * -0.8}deg)`,
        }}>
          <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 28, letterSpacing: 4, textTransform: 'uppercase', color: '#666', marginBottom: 16 }}>
            {o.headline}
          </div>
          <div style={{ height: 2, background: '#ccc', marginBottom: 28 }} />
          <div style={{ fontFamily: fonts.serifItalic, fontStyle: 'italic', fontWeight: 500, fontSize: 52, lineHeight: 1.45, color: '#1a1a1a', opacity: text }}>
            {o.quote}
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Place strip: scene_06 montage tags
const PlaceStrip = ({ o, fonts }) => {
  const t = useT();
  const places = o.places || [];
  const perPlace = 2.0;
  return (
    <AbsoluteFill>
      {places.map((place, i) => {
        const start = i * perPlace;
        const s = reveal(t, start + 0.05, 0.4, back);
        const fade = interpolate(t, [start + perPlace - 0.3, start + perPlace + 0.1], [1, 0], { ...clamp, easing: out });
        return (
          <div key={i} style={{
            position: 'absolute', left: 120, top: 110, opacity: s * fade,
            display: 'flex', alignItems: 'center', gap: 18, textShadow: shadow,
            transform: `translateY(${(1 - s) * -12}px)`,
          }}>
            <div style={{ width: 4, height: 28, background: AMBER }} />
            <div style={{
              fontFamily: fonts.sans, fontWeight: 700, fontSize: 28,
              letterSpacing: 6, textTransform: 'uppercase', color: CREAM,
            }}>
              {place}
            </div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Retention hook (bottom center)
const Hook = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.25, 0.35);
  const rise = (1 - reveal(t, 0, 0.4)) * 10;
  return (
    <div style={{
      position: 'absolute', left: 0, right: 0, bottom: 170,
      textAlign: 'center', opacity: env, transform: `translateY(${rise}px)`,
    }}>
      <div style={{
        display: 'inline-block', background: 'rgba(12,11,10,0.70)',
        padding: '12px 40px', borderRadius: 2,
      }}>
        <div style={{
          fontFamily: fonts.sans, fontWeight: 600, fontSize: 30,
          color: AMBER, letterSpacing: 1.5, textShadow: shadow,
        }}>
          {o.text}
        </div>
      </div>
    </div>
  );
};

// -------------------------------------------------------- GIRLFRIEND full-screen card
const GirlfriendCard = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(
    interpolate(t, [0, 1.2], [0, 1], { ...clamp, easing: expo }),
    interpolate(t, [total - 1.0, total], [1, 0], { ...clamp, easing: expo }),
  );
  const textP = reveal(t, 0.6, 1.5, expo);
  // Particle shimmer: simple radial glow that expands
  const glow = reveal(t, 0.5, 2.0, soft);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ backgroundColor: '#070605' }} />
      <AbsoluteFill style={{
        background: `radial-gradient(ellipse at center, rgba(212,146,74,${0.18 * glow}) 0%, transparent 60%)`,
      }} />
      <div style={{ ...center, opacity: textP, transform: `scale(${0.96 + 0.04 * textP})` }}>
        <div style={{
          fontFamily: fonts.display, fontWeight: 700, fontSize: 180,
          letterSpacing: 14, textTransform: 'uppercase', color: CREAM,
          textShadow: `0 0 80px rgba(212,146,74,${0.5 * glow}), 0 4px 28px rgba(0,0,0,0.8)`,
        }}>
          Girlfriend.
        </div>
        <div style={{ marginTop: 24, height: 3, width: 600 * reveal(t, 0.8, 1.6, soft), background: AMBER }} />
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Callback panel (three names)
const Callback = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.8, 0.8);
  const names = o.names || [];
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK_RGB},0.72)` }} />
      <div style={{ ...center, flexDirection: 'row', gap: 80 }}>
        {names.map((item, i) => {
          const s = reveal(t, 0.2 + i * 0.22, 0.85, expo);
          return (
            <div key={i} style={{
              display: 'flex', flexDirection: 'column', alignItems: 'center',
              opacity: s, transform: `translateY(${(1 - s) * 16}px)`,
            }}>
              <div style={{ width: 60, height: 4, background: AMBER, marginBottom: 18 }} />
              <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 38, color: CREAM, textAlign: 'center', letterSpacing: 0.5 }}>{item.name}</div>
              <div style={{ fontFamily: fonts.sans, fontWeight: 400, fontSize: 24, color: MUTED, marginTop: 8, textAlign: 'center' }}>{item.role}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- End card
const EndCard = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(
    interpolate(t, [0, 1.0], [0, 1], clamp),
    interpolate(t, [total - 1.2, total], [1, 0], clamp),
  );
  const logo = reveal(t, 0.6, 1.2, expo);
  const sub = reveal(t, 1.1, 0.9, out);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, rgba(${DARK_RGB},0.90) 0%, rgba(${DARK_RGB},0.72) 100%)` }} />
      <div style={{ ...center }}>
        <div style={{
          fontFamily: fonts.display, fontWeight: 700, fontSize: 130,
          letterSpacing: 12, textTransform: 'uppercase', color: CREAM,
          opacity: logo, transform: `scale(${0.9 + 0.1 * logo})`,
          textShadow: shadow,
        }}>
          {o.channel}
        </div>
        <div style={{ marginTop: 18, height: 3, width: 280 * reveal(t, 0.8, 1.0), background: AMBER }} />
        {o.sub && (
          <div style={{
            marginTop: 24, fontFamily: fonts.sans, fontWeight: 500, fontSize: 32,
            letterSpacing: 8, textTransform: 'uppercase', color: AMBER,
            opacity: sub,
          }}>
            {o.sub}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Simple text card (e.g. "Two.")
const Card = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = Math.min(
    interpolate(t, [0, 0.4], [0, 1], clamp),
    interpolate(t, [total - 0.4, total], [1, 0], clamp),
  );
  const s = reveal(t, 0.1, 0.7, expo);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ background: `rgba(${DARK_RGB},0.78)` }} />
      <div style={{ ...center, opacity: s, transform: `translateY(${(1 - s) * 10}px)` }}>
        <div style={{
          fontFamily: fonts.sans, fontWeight: 700,
          fontSize: o.size || 80, lineHeight: 1.3, color: CREAM,
          maxWidth: 1400, padding: '0 80px', textAlign: 'center', textShadow: shadow,
        }}>
          {o.text}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// -------------------------------------------------------- Name tag (dog tag style, scene_06)
const NameTag = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.5);
  const s = reveal(t, 0, 0.6, back);
  return (
    <div style={{
      position: 'absolute', right: 120, bottom: 130,
      opacity: env, transform: `scale(${s})`, transformOrigin: 'bottom right',
    }}>
      <div style={{
        background: 'rgba(12,11,10,0.82)', border: `2px solid ${AMBER}`,
        padding: '12px 28px', borderRadius: 4, textShadow: shadow,
      }}>
        <div style={{ fontFamily: fonts.sans, fontWeight: 700, fontSize: 36, color: CREAM }}>{o.name}</div>
        {o.role && <div style={{ fontFamily: fonts.sans, fontWeight: 400, fontSize: 24, color: MUTED, marginTop: 4 }}>{o.role}</div>}
      </div>
    </div>
  );
};

// -------------------------------------------------------- Sting (comedic visual flash)
const Sting = ({ o, fonts }) => {
  const t = useT();
  const flash = Math.max(0, 1 - t / 0.3);
  return (
    <AbsoluteFill style={{ opacity: flash * 0.15, backgroundColor: '#ffee88' }} />
  );
};

// -------------------------------------------------------- dispatch
export const KimOverlay = ({ o, fonts }) => {
  switch (o.kind) {
    case 'chapter':       return <ChapterCard o={o} fonts={fonts} />;
    case 'videotitle':    return <VideoTitle o={o} fonts={fonts} />;
    case 'name':          return <NameLabel o={o} fonts={fonts} />;
    case 'location':      return <LocationTag o={o} fonts={fonts} />;
    case 'source':        return <SourceTag o={o} fonts={fonts} />;
    case 'stat':          return <Stat o={o} fonts={fonts} />;
    case 'timeline':      return <Timeline o={o} fonts={fonts} />;
    case 'quote':         return <Quote o={o} fonts={fonts} />;
    case 'gunquote':      return <GunQuote o={o} fonts={fonts} />;
    case 'unconfirmed':   return <Unconfirmed o={o} fonts={fonts} />;
    case 'caption':       return <Caption o={o} fonts={fonts} />;
    case 'kinetic':       return <Kinetic o={o} fonts={fonts} />;
    case 'header':        return <Header o={o} fonts={fonts} />;
    case 'document':      return <DocumentReveal o={o} fonts={fonts} />;
    case 'placestrip':    return <PlaceStrip o={o} fonts={fonts} />;
    case 'hook':          return <Hook o={o} fonts={fonts} />;
    case 'girlfriend':    return <GirlfriendCard o={o} fonts={fonts} />;
    case 'callback':      return <Callback o={o} fonts={fonts} />;
    case 'endcard':       return <EndCard o={o} fonts={fonts} />;
    case 'card':          return <Card o={o} fonts={fonts} />;
    case 'nametag':       return <NameTag o={o} fonts={fonts} />;
    case 'sting':         return <Sting o={o} fonts={fonts} />;
    default:              return null;
  }
};
