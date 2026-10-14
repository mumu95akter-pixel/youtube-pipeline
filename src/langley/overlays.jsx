import React, { useMemo } from 'react';
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig } from 'remotion';
import geo from './geo.json';

export const WHITE = '#FFF8F0';
export const GOLD = '#D4A853';
export const RED = '#C0392B';
const MUTED = 'rgba(255,248,240,0.74)';
const DARK = '18,12,7';

const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
const out = Easing.out(Easing.cubic);
const soft = Easing.inOut(Easing.sin);
const back = Easing.out(Easing.back(2.2));

const useT = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  return frame / fps;
};
const useTotal = () => {
  const { fps, durationInFrames } = useVideoConfig();
  return durationInFrames / fps;
};
// 0 -> 1 -> 0 envelope (seconds)
const useEnv = (inS, outS, easing = soft) => {
  const t = useT();
  const total = useTotal();
  const a = interpolate(t, [0, inS], [0, 1], { ...clamp, easing });
  const b = interpolate(t, [total - outS, total], [1, 0], { ...clamp, easing });
  return Math.min(a, b);
};
const reveal = (t, start, dur = 0.6, easing = out) => interpolate(t, [start, start + dur], [0, 1], { ...clamp, easing });

const center = { position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' };
const shadow = '0 3px 22px rgba(0,0,0,0.6)';
const goldText = { color: GOLD, textShadow: '0 0 40px rgba(212,168,83,0.35), 0 4px 24px rgba(0,0,0,0.6)' };
const fmt = (n) => Math.round(n).toLocaleString('en-US');

// gold colour push: warm radial surge that settles - used on stat moments
const Push = ({ strength = 1, at = 0, len = 1.1 }) => {
  const t = useT();
  const a = interpolate(t, [at, at + 0.12, at + len], [0, 1, 0], { ...clamp, easing: soft }) * strength;
  if (a <= 0.001) return null;
  return (
    <>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, #ffc15e 0%, #b8741f 70%)', mixBlendMode: 'soft-light', opacity: 0.85 * a }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, rgba(255,214,120,0.9) 0%, rgba(255,214,120,0) 60%)', mixBlendMode: 'screen', opacity: 0.32 * a }} />
    </>
  );
};

// ---------- chapter card: only the text after the colon ----------
const ChapterCard = ({ o, fonts }) => {
  const t = useT();
  const total = o.dur / 1000;
  const bg = interpolate(t, [0, 0.3, total - 0.3, total], [0, 1, 1, 0], clamp);
  const text = interpolate(t, [0.12, 0.62, total - 0.5, total - 0.1], [0, 1, 1, 0], { ...clamp, easing: soft });
  const line = reveal(t, 0.35, 0.8);
  return (
    <AbsoluteFill style={{ opacity: bg }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.86)`, backdropFilter: 'blur(8px)' }} />
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, rgba(212,168,83,0.16) 0%, rgba(0,0,0,0) 62%)' }} />
      <div style={{ ...center, opacity: text }}>
        <div style={{
          fontFamily: fonts.body, fontWeight: 600, fontSize: 96, lineHeight: 1.12, letterSpacing: 1, color: WHITE,
          maxWidth: 1560, padding: '0 80px', textShadow: shadow, transform: `translateY(${(1 - text) * 12}px)`,
        }}>{o.text}</div>
        <div style={{ marginTop: 36, height: 3, width: 170 * line, background: GOLD }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- slam text ("7 YEARS", "24 WEEKS"): the same animation opens and closes the video ----------
const Slam = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.12, 0.5);
  const p = reveal(t, 0, 0.32, Easing.out(Easing.back(1.6)));
  const scale = interpolate(p, [0, 1], [2.1, 1]);
  const shake = interpolate(t, [0.3, 0.7], [1, 0], clamp);
  const dx = Math.sin(t * 90) * 9 * shake;
  const dy = Math.cos(t * 77) * 7 * shake;
  const gold = o.color === 'gold';
  const sub = reveal(t, 0.55, 0.6);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},${o.scrim ?? 0.62})` }} />
      {gold && <Push strength={0.8} at={0.1} len={1.4} />}
      <div style={{ ...center, transform: `translate(${dx}px, ${dy + (o.y || 0)}px)` }}>
        <div style={{
          fontFamily: fonts.display, fontWeight: 700, fontSize: o.size || 340, lineHeight: 1, letterSpacing: 6,
          color: gold ? GOLD : WHITE, opacity: Math.min(1, p * 3), transform: `scale(${scale})`,
          textShadow: gold ? '0 0 60px rgba(212,168,83,0.45), 0 6px 30px rgba(0,0,0,0.65)' : shadow,
        }}>{o.text}</div>
        {o.sub && <div style={{ marginTop: 14, fontFamily: fonts.body, fontWeight: 600, fontSize: 46, letterSpacing: 12, color: gold ? WHITE : GOLD, opacity: sub, textTransform: 'uppercase' }}>{o.sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// "No. 1" gold number in the hook
const GoldNumber = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.15, 0.4);
  const p = reveal(t, 0, 0.5, Easing.out(Easing.back(2)));
  const rot = interpolate(p, [0, 1], [-6, 0]);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.62)` }} />
      <Push strength={0.6} at={0} len={1.2} />
      <div style={{ ...center, transform: `translateY(${o.y || 0}px)` }}>
        <div style={{
          fontFamily: fonts.display, fontWeight: 700, fontSize: 420, lineHeight: 1, letterSpacing: 4, ...goldText,
          transform: `scale(${0.6 + 0.4 * p}) rotate(${rot}deg)`, opacity: Math.min(1, p * 2.5),
        }}>{o.text}</div>
      </div>
    </AbsoluteFill>
  );
};

// brief "23" flash: shown for half a second, then cut away
const Flash = ({ o, fonts }) => {
  const t = useT();
  const total = useTotal();
  const a = interpolate(t, [0, 0.06, total - 0.12, total], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ opacity: a, backgroundColor: '#0d0905' }}>
      <div style={center}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 620, lineHeight: 1, ...goldText }}>{o.text}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- digit roll (satisfying number-roll) ----------
const ROW = 1;
const DigitRoll = ({ ch, idx, p, size, fonts, color }) => {
  const turns = 2 + idx;
  const d = Number(ch);
  const e = Easing.out(Easing.cubic)(p);
  const pos = d + 10 * turns * (1 - e);
  const strip = Array.from({ length: 10 * (turns + 2) }, (_, k) => k % 10);
  return (
    <div style={{ height: size * ROW, overflow: 'hidden', width: size * 0.56 }}>
      <div style={{ transform: `translateY(${-pos * size * ROW}px)` }}>
        {strip.map((v, k) => (
          <div key={k} style={{ height: size * ROW, lineHeight: `${size * ROW}px`, fontFamily: fonts.display, fontWeight: 700, fontSize: size, color, textAlign: 'center' }}>{v}</div>
        ))}
      </div>
    </div>
  );
};

// ---------- counting stat: steps = [{at, v}] (ms); the last step is the "earned" number ----------
const Count = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.25, 0.5);
  const steps = o.steps;
  const cur = [...steps].reverse().find((s) => s.at / 1000 <= t) || steps[0];
  const idx = steps.indexOf(cur);
  const since = t - cur.at / 1000;
  const isLast = idx === steps.length - 1;
  const pop = interpolate(since, [0, 0.12, 0.4], [1.0, 1.16, 1], { ...clamp, easing: out }) * (isLast ? 1 : 1);
  const landed = isLast ? since : -1;
  const line2 = o.second ? reveal(t, o.second.at / 1000, 0.5, Easing.out(Easing.back(1.8))) : 0;
  const labelP = reveal(t, steps[0].at / 1000, 0.5);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.58)` }} />
      {isLast && <Push strength={1} at={cur.at / 1000} len={1.5} />}
      <div style={{ ...center, transform: `translateY(${o.second ? -70 : 0}px)` }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 30, transform: `scale(${pop})` }}>
          <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 400, lineHeight: 1, ...goldText, filter: landed >= 0 && landed < 0.25 ? 'brightness(1.5)' : 'none' }}>{cur.v}</div>
          <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 150, letterSpacing: 6, color: WHITE, textShadow: shadow, opacity: labelP }}>{o.label}</div>
        </div>
        {o.second && (
          <div style={{ marginTop: 6, display: 'flex', alignItems: 'baseline', gap: 24, opacity: line2, transform: `translateY(${(1 - line2) * 40}px) scale(${0.85 + 0.15 * line2})` }}>
            <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 190, lineHeight: 1, ...goldText }}>{o.second.v}</div>
            <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 76, letterSpacing: 6, color: WHITE, textShadow: shadow }}>{o.label}</div>
          </div>
        )}
        {o.sub && <div style={{ marginTop: 18, fontFamily: fonts.body, fontWeight: 600, fontSize: 40, letterSpacing: 8, color: MUTED, textTransform: 'uppercase', opacity: reveal(t, o.subAt / 1000 || 0.8, 0.6) }}>{o.sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- rapid-fire stat (counts up fast, gold flash on land) ----------
const Rapid = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.12, 0.2);
  const dur = o.countS || 0.7;
  const p = reveal(t, 0.05, dur, Easing.out(Easing.cubic));
  const v = (o.from || 0) + ((o.to) - (o.from || 0)) * p;
  const landT = 0.05 + dur;
  const land = interpolate(t, [landT, landT + 0.1, landT + 0.5], [1, 1.12, 1], { ...clamp, easing: out });
  const label = reveal(t, 0.15, 0.4);
  const text = o.text;
  const size = o.size || 300;
  const bigText = o.to != null && !o.roll ? `${fmt(v)}${o.suffix || ''}` : null;
  const digits = o.roll ? String(o.to).split('') : [];
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(${DARK},0.35) 0%, rgba(${DARK},0.7) 100%)` }} />
      <Push strength={0.9} at={landT - 0.05} len={1.0} />
      <div style={{ ...center }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 26, transform: `scale(${land})` }}>
          {o.roll ? (
            <>
              <div style={{ display: 'flex' }}>
                {digits.map((d, i) => <DigitRoll key={i} ch={d} idx={i} p={p} size={size} fonts={fonts} color={GOLD} />)}
              </div>
              <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size * 0.42, letterSpacing: 4, color: WHITE, textShadow: shadow }}>{o.suffix}</div>
            </>
          ) : bigText ? (
            <>
              <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size, lineHeight: 1, ...goldText }}>{fmt(v)}</div>
              <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size * 0.42, letterSpacing: 4, color: WHITE, textShadow: shadow }}>{o.suffix}</div>
            </>
          ) : (
            <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size, lineHeight: 1, ...goldText, transform: `scale(${0.7 + 0.3 * p})` }}>{text}</div>
          )}
        </div>
        <div style={{ marginTop: 14, fontFamily: fonts.body, fontWeight: 600, fontSize: 52, letterSpacing: 9, color: WHITE, textTransform: 'uppercase', opacity: label, textShadow: shadow }}>{o.label}</div>
        <div style={{ marginTop: 18, height: 4, width: 520 * label, background: GOLD }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- plain stat in the lower left (68-year history, 20 straight weeks, ...) ----------
const Stat = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.4, 0.5);
  const line = reveal(t, 0.15, 0.8);
  const hi = o.highlight;
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(0deg, rgba(18,12,7,0.78) 0%, rgba(18,12,7,0) 42%)' }} />
      {hi && <Push strength={0.8} at={0.05} len={1.3} />}
      <div style={{ position: 'absolute', left: 120, bottom: 140 + lift, opacity: env, textShadow: shadow }}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: o.big || 150, lineHeight: 1, ...goldText, transform: `translateY(${(1 - reveal(t, 0, 0.6)) * 20}px)` }}>{o.text}</div>
        {o.sub && <div style={{ marginTop: 8, fontFamily: fonts.body, fontWeight: 600, fontSize: 44, letterSpacing: 8, color: WHITE, textTransform: 'uppercase' }}>{o.sub}</div>}
        <div style={{ marginTop: 16, height: 4, width: 560 * line, background: GOLD }} />
      </div>
    </>
  );
};

// ---------- labels ----------
const Label = ({ o, lift, fonts }) => {
  const t = useT();
  const env = useEnv(0.45, 0.45);
  const under = reveal(t, 0.2, 0.7);
  const x = (1 - reveal(t, 0.05, 0.55)) * -26;
  const top = o.pos === 'top';
  const pos = top ? { top: 100 } : { bottom: 120 + lift + (o.row || 0) * 100 };
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: top ? 'linear-gradient(180deg, rgba(18,12,7,0.7) 0%, rgba(18,12,7,0) 26%)' : 'linear-gradient(0deg, rgba(18,12,7,0.7) 0%, rgba(18,12,7,0) 26%)' }} />
      <div style={{ position: 'absolute', left: 110, ...pos, opacity: env, transform: `translateX(${x}px)`, textShadow: shadow }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 38, color: WHITE, letterSpacing: 0.5 }}>{o.name}</div>
        {o.role && <div style={{ fontFamily: fonts.body, fontWeight: 400, fontSize: 27, color: MUTED, marginTop: 4 }}>{o.role}</div>}
        <div style={{ marginTop: 10, height: 3, width: 300 * under, background: GOLD }} />
      </div>
    </>
  );
};

const Tag = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.7, 0.7);
  const line = reveal(t, 0.1, 0.8);
  return (
    <>
      <AbsoluteFill style={{ opacity: env, background: 'linear-gradient(180deg, rgba(18,12,7,0.62) 0%, rgba(18,12,7,0) 28%)' }} />
      <div style={{ position: 'absolute', left: 110, top: 100 + (o.row || 0) * 58, opacity: env, display: 'flex', alignItems: 'center', gap: 18, textShadow: shadow }}>
        <div style={{ width: 20, height: 20, borderRadius: 10, background: o.red ? RED : GOLD, boxShadow: `0 0 0 6px rgba(212,168,83,0.22)` }} />
        <div style={{ width: 54 * line, height: 2, background: GOLD }} />
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 28, letterSpacing: 7, textTransform: 'uppercase', color: WHITE }}>{o.text}</div>
      </div>
    </>
  );
};

// ---------- split-screen comparisons ----------
const Split = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.4, 0.5);
  const l = reveal(t, 0.1, 0.7);
  const r = reveal(t, (o.rightAt || 900) / 1000, 0.7, Easing.out(Easing.back(1.6)));
  const div = reveal(t, 0, 0.8);
  const Col = ({ side, s, dx }) => (
    <div style={{ flex: 1, textAlign: 'center', opacity: s, transform: `translateX(${(1 - s) * dx}px)` }}>
      <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 38, letterSpacing: 10, textTransform: 'uppercase', color: side.gold ? GOLD : WHITE }}>{side.label}</div>
      <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 330, lineHeight: 1.02, marginTop: 6, ...(side.gold ? goldText : { color: WHITE, textShadow: shadow }) }}>{side.num}</div>
      <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 40, letterSpacing: 10, color: side.gold ? WHITE : MUTED, textTransform: 'uppercase' }}>{side.unit}</div>
      {side.note && <div style={{ marginTop: 10, fontFamily: fonts.body, fontSize: 30, color: MUTED }}>{side.note}</div>}
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.72)` }} />
      {o.push && <Push strength={1} at={(o.rightAt || 900) / 1000} len={1.6} />}
      <div style={{ ...center, flexDirection: 'row', padding: '0 110px' }}>
        <Col side={o.left} s={l} dx={-50} />
        <div style={{ width: 3, height: 480 * div, background: 'rgba(255,248,240,0.4)' }} />
        <Col side={o.right} s={r} dx={50} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- weeks split: Mariah's scattered Decembers vs Ella's one straight run ----------
const WeeksSplit = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.6);
  const left = reveal(t, 0.1, 0.7);
  const clusters = [4, 5, 4, 5, 4]; // 22 weeks, scattered over several Decembers (illustrative)
  const cell = 34;
  const nEllaShown = Math.floor(interpolate(t, [o.runAt / 1000, o.runAt / 1000 + o.runS], [0, 24], { ...clamp }));
  const hi = t >= o.hiAt / 1000;
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.78)` }} />
      <Push strength={0.9} at={o.runAt / 1000} len={1.6} />
      <div style={{ position: 'absolute', left: 90, top: 150, width: 800, opacity: left }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 36, letterSpacing: 8, color: WHITE, textTransform: 'uppercase' }}>Mariah · 22 weeks</div>
        <div style={{ fontFamily: fonts.body, fontSize: 28, color: MUTED, marginTop: 6 }}>Collected a few at a time, every December</div>
        <div style={{ display: 'flex', gap: 22, marginTop: 70, alignItems: 'flex-end' }}>
          {clusters.map((n, ci) => (
            <div key={ci} style={{ textAlign: 'center', opacity: reveal(t, 0.3 + ci * 0.25, 0.4) }}>
              <div style={{ display: 'grid', gridTemplateColumns: `repeat(2, ${cell}px)`, gap: 6 }}>
                {Array.from({ length: n }, (_, k) => <div key={k} style={{ width: cell, height: cell, background: RED, borderRadius: 4, opacity: 0.9 }} />)}
              </div>
              <div style={{ marginTop: 14, fontFamily: fonts.display, fontWeight: 500, fontSize: 30, letterSpacing: 3, color: MUTED }}>DEC</div>
            </div>
          ))}
        </div>
      </div>
      <div style={{ position: 'absolute', left: 959, top: 150, width: 3, height: 780, background: 'rgba(255,248,240,0.35)' }} />
      <div style={{ position: 'absolute', left: 1010, top: 150, width: 840 }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 36, letterSpacing: 8, color: GOLD, textTransform: 'uppercase' }}>Ella · one straight run</div>
        <div style={{ fontFamily: fonts.body, fontSize: 28, color: MUTED, marginTop: 6 }}>No holiday, no December to lean on</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(8, 84px)', gap: 12, marginTop: 56 }}>
          {Array.from({ length: 24 }, (_, k) => {
            const on = k < nEllaShown;
            const mark = hi && k === 19;
            return (
              <div key={k} style={{
                width: 84, height: 84, borderRadius: 8, background: on ? GOLD : 'rgba(255,248,240,0.08)', color: '#2a1c08',
                fontFamily: fonts.display, fontWeight: 700, fontSize: 36, display: 'flex', alignItems: 'center', justifyContent: 'center',
                boxShadow: mark ? `0 0 0 5px ${WHITE}, 0 0 50px rgba(212,168,83,0.9)` : 'none', transform: mark ? 'scale(1.12)' : 'none',
              }}>{on ? k + 1 : ''}</div>
            );
          })}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- timeline (records / road ahead) ----------
const Timeline = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.6);
  const n = o.items.length;
  const x0 = 260;
  const w = 1400;
  const xs = o.items.map((_, i) => x0 + (n === 1 ? w / 2 : (w * i) / (n - 1)));
  const shown = o.items.map((it) => reveal(t, it.at / 1000, 0.6, Easing.out(Easing.back(1.4))));
  const progress = o.items.reduce((acc, it, i) => (shown[i] > 0.01 ? Math.max(acc, xs[i] - x0) : acc), 0);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(${DARK},0) 52%, rgba(${DARK},0.86) 100%)` }} />
      <div style={{ position: 'absolute', left: x0, top: 880, width: w, height: 3, background: 'rgba(255,248,240,0.22)' }} />
      <div style={{ position: 'absolute', left: x0, top: 880, width: progress, height: 4, background: GOLD }} />
      {o.items.map((it, i) => {
        const s = shown[i];
        return (
          <div key={i} style={{ position: 'absolute', left: xs[i] - 230, top: 700, width: 460, textAlign: 'center', opacity: Math.min(1, s * 1.5), transform: `translateY(${(1 - s) * 16}px)`, textShadow: shadow }}>
            <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: it.hero ? 120 : 92, lineHeight: 1, ...(it.hero ? goldText : { color: WHITE }) }}>{it.top}</div>
            <div style={{ margin: '22px auto 0', width: 22, height: 22, borderRadius: 11, background: it.hero ? GOLD : WHITE, boxShadow: `0 0 0 7px rgba(212,168,83,0.28)` }} />
            <div style={{ marginTop: 18, fontFamily: fonts.body, fontWeight: 600, fontSize: 34, color: it.hero ? WHITE : MUTED }}>{it.label}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// ---------- quote card: word-by-word reveal ----------
const Quote = ({ o, fonts }) => {
  const t = useT();
  const total = useTotal();
  const env = useEnv(0.6, 0.7);
  const words = o.text.replace(/\n/g, ' \n ').split(' ').filter((w) => w !== '');
  const real = words.filter((w) => w !== '\n');
  const span = (o.revealMs || 2200) / 1000;
  const start = 0.45;
  let k = -1;
  const surge = o.swell ? interpolate(t, [0, 0.9, 2.6], [0, 0.6, 0], { ...clamp, easing: soft }) : 0;
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},${o.dim ?? 0.7})` }} />
      {o.swell && <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, #ffb35e 0%, #8a4a1c 70%)', mixBlendMode: 'soft-light', opacity: surge * env }} />}
      <div style={{ ...center, padding: '0 150px' }}>
        <div style={{ width: 90, height: 4, background: GOLD, marginBottom: 46, opacity: reveal(t, 0.1, 0.6) }} />
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 26, rowGap: 6, maxWidth: 1500 }}>
          {words.map((w, i) => {
            if (w === '\n') return <div key={i} style={{ flexBasis: '100%', height: 0 }} />;
            k += 1;
            const at = o.wordAt ? o.wordAt[k] / 1000 : start + (span * k) / Math.max(1, real.length);
            const s = reveal(t, at, 0.4, soft);
            return (
              <span key={i} style={{
                fontFamily: fonts.body, fontWeight: 600, fontSize: o.size || 84, lineHeight: 1.25, color: WHITE, textShadow: shadow,
                opacity: s, transform: `translateY(${(1 - s) * 16}px)`, display: 'inline-block',
              }}>{w}</span>
            );
          })}
        </div>
        <div style={{ marginTop: 46, height: 3, width: 140 * reveal(t, span, 0.8), background: GOLD }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------- three animated points ----------
const ThreePoints = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.4, 0.6);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `linear-gradient(90deg, rgba(${DARK},0.82) 0%, rgba(${DARK},0.5) 62%, rgba(${DARK},0.2) 100%)` }} />
      <div style={{ position: 'absolute', left: 120, top: 210, width: 1300 }}>
        {o.points.map((p, i) => {
          const s = reveal(t, p.at / 1000, 0.55, Easing.out(Easing.back(1.5)));
          return (
            <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 36, marginBottom: 62, opacity: Math.min(1, s * 1.6), transform: `translateX(${(1 - s) * -70}px)` }}>
              <div style={{ width: 104, height: 104, borderRadius: 52, background: GOLD, color: '#2a1c08', fontFamily: fonts.display, fontWeight: 700, fontSize: 66, display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 0 50px rgba(212,168,83,0.5)', flexShrink: 0 }}>{i + 1}</div>
              <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 64, lineHeight: 1.12, color: WHITE, textShadow: shadow }}>{p.text}</div>
            </div>
          );
        })}
      </div>
    </AbsoluteFill>
  );
};

// ---------- maps ----------
const Pin = ({ x, y, s, label, color = GOLD, fonts, size = 1, labelDx = 24, anchor = 'start' }) => (
  <g transform={`translate(${x},${y})`} opacity={Math.min(1, s * 2)}>
    <g transform={`translate(0,${-(1 - s) * 90 * size}) scale(${size})`}>
      <ellipse cx="0" cy="2" rx={16 * s} ry={5 * s} fill="rgba(0,0,0,0.5)" />
      <path d="M0 0 C -14 -18 -20 -30 -20 -42 A20 20 0 1 1 20 -42 C 20 -30 14 -18 0 0 Z" fill={color} stroke={WHITE} strokeWidth="3" />
      <circle cx="0" cy="-42" r="7" fill={WHITE} />
    </g>
    {label && <text x={labelDx * size} y={-18 * size} textAnchor={anchor} fontFamily={fonts.body} fontWeight="600" fontSize={34 * size} fill={WHITE} stroke="rgba(0,0,0,0.6)" strokeWidth="5" paintOrder="stroke" opacity={reveal(s, 0.5, 0.5)}>{label}</text>}
  </g>
);

const UsMap = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.6, 0.6);
  const { us, pins } = geo;
  const a = pins.Nashville;
  const b = pins.Austin;
  const pa = reveal(t, o.tnAt / 1000, 0.5, Easing.out(Easing.bounce));
  const pb = reveal(t, o.txAt / 1000, 0.5, Easing.out(Easing.bounce));
  const line = reveal(t, o.txAt / 1000 + 0.5, 1.0, soft);
  const mx = (a[0] + b[0]) / 2;
  const my = Math.min(a[1], b[1]) - 70;
  const d = `M${a[0]},${a[1] - 10} Q${mx},${my} ${b[0]},${b[1] - 10}`;
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.8)` }} />
      <svg viewBox={`0 0 ${us.w} ${us.h}`} style={{ position: 'absolute', left: 150, top: 100, width: 1620, height: 'auto' }}>
        {Object.entries(us.states).map(([n, p]) => (
          <path key={n} d={p} fill={n === 'Tennessee' ? GOLD : n === 'Texas' ? RED : 'rgba(255,248,240,0.10)'} stroke="rgba(255,248,240,0.35)" strokeWidth="0.8"
            opacity={n === 'Tennessee' ? 0.35 + 0.65 * pa : n === 'Texas' ? 0.35 + 0.65 * pb : 1} />
        ))}
        <path d={d} fill="none" stroke={WHITE} strokeWidth="4" strokeDasharray="14 10" pathLength="100" style={{ strokeDasharray: `${line * 100} 100` }} />
        <Pin x={a[0]} y={a[1]} s={pa} label="Tennessee" fonts={fonts} labelDx={26} />
        <Pin x={b[0]} y={b[1]} s={pb} label="Texas" color={RED} fonts={fonts} labelDx={26} />
      </svg>
    </AbsoluteFill>
  );
};

const bboxOf = (d) => {
  const n = d.match(/-?\d+\.?\d*/g).map(Number);
  let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
  for (let i = 0; i < n.length; i += 2) { x0 = Math.min(x0, n[i]); x1 = Math.max(x1, n[i]); y0 = Math.min(y0, n[i + 1]); y1 = Math.max(y1, n[i + 1]); }
  return [x0, y0, x1 - x0, y1 - y0];
};

const StateSplit = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.4, 0.5);
  const tn = geo.us.states.Tennessee;
  const tx = geo.us.states.Texas;
  const bTn = useMemo(() => bboxOf(tn), [tn]);
  const bTx = useMemo(() => bboxOf(tx), [tx]);
  const l = reveal(t, 0.1, 0.7);
  const r = reveal(t, 0.55, 0.7);
  const Panel = ({ d, bb, color, label, s, dx }) => (
    <div style={{ flex: 1, textAlign: 'center', opacity: s, transform: `translateX(${(1 - s) * dx}px)` }}>
      <svg viewBox={`${bb[0] - 8} ${bb[1] - 8} ${bb[2] + 16} ${bb[3] + 16}`} style={{ height: 560, width: 760 }}>
        <path d={d} fill={color} fillOpacity="0.9" stroke={WHITE} strokeWidth="2" strokeLinejoin="round" />
      </svg>
      <div style={{ marginTop: 20, fontFamily: fonts.display, fontWeight: 700, fontSize: 96, letterSpacing: 10, color: WHITE, textTransform: 'uppercase', textShadow: shadow }}>{label}</div>
    </div>
  );
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.8)` }} />
      <Push strength={0.5} at={0.5} len={1.2} />
      <div style={{ ...center, flexDirection: 'row', padding: '0 80px' }}>
        <Panel d={tn} bb={bTn} color={GOLD} label="Tennessee" s={l} dx={-60} />
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 70, color: GOLD, letterSpacing: 4, opacity: r }}>VS</div>
        <Panel d={tx} bb={bTx} color={RED} label="Texas" s={r} dx={60} />
      </div>
    </AbsoluteFill>
  );
};

const WorldMap = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.4, 0.5);
  const { world, pins } = geo;
  const hi = { GBR: 'UK', CAN: 'Canada', AUS: 'Australia', NLD: 'Netherlands' };
  const order = o.order; // [{key, at}]
  const s = Object.fromEntries(order.map((p) => [p.key, reveal(t, p.at / 1000, 0.5, Easing.out(Easing.bounce))]));
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.82)` }} />
      <svg viewBox={`0 0 ${world.w} ${world.h}`} style={{ position: 'absolute', left: 60, top: 200, width: 1800, height: 'auto' }}>
        {Object.entries(world.countries).map(([id, p]) => {
          const key = hi[id];
          return <path key={id} d={p} fill={key ? GOLD : 'rgba(255,248,240,0.12)'} fillOpacity={key ? 0.25 + 0.75 * (s[key] || 0) : 1} stroke="rgba(255,248,240,0.25)" strokeWidth="0.6" />;
        })}
        {order.map((p) => <Pin key={p.key} x={pins[p.key][0]} y={pins[p.key][1]} s={s[p.key]} label={p.label || p.key} fonts={fonts} size={1.05} labelDx={p.dx ?? 24} anchor={p.anchor || 'start'} />)}
      </svg>
    </AbsoluteFill>
  );
};

// ---------- document reveals: album-cover style graphics and a trophy ----------
const Album = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.6);
  const s = reveal(t, 0, 0.9, Easing.out(Easing.back(1.3)));
  const dandelion = o.title === 'Dandelion';
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <div style={{
        position: 'absolute', right: 170 + (o.slot || 0) * 0, top: 190, width: 560, height: 560, transform: `translateY(${(1 - s) * 70}px) rotate(${(o.rot ?? -3) * s}deg)`,
        background: dandelion ? 'linear-gradient(155deg, #f0d27a 0%, #d4a853 55%, #8a5a1c 100%)' : 'linear-gradient(155deg, #c9856a 0%, #7d3b2a 60%, #2b1510 100%)',
        boxShadow: '0 34px 90px rgba(0,0,0,0.6)', border: '1px solid rgba(255,248,240,0.25)', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center',
      }}>
        {dandelion && (
          <svg width="260" height="260" viewBox="-100 -100 200 200" style={{ opacity: 0.9 }}>
            {Array.from({ length: 28 }, (_, i) => { const a = (i / 28) * Math.PI * 2; return <g key={i}><line x1="0" y1="0" x2={Math.cos(a) * 80} y2={Math.sin(a) * 80} stroke={WHITE} strokeWidth="2" /><circle cx={Math.cos(a) * 84} cy={Math.sin(a) * 84} r="7" fill={WHITE} /></g>; })}
          </svg>
        )}
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: dandelion ? 84 : 98, letterSpacing: 8, color: WHITE, marginTop: dandelion ? 20 : 0, textTransform: 'uppercase', textShadow: shadow }}>{o.title}</div>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 28, letterSpacing: 10, color: WHITE, opacity: 0.85, marginTop: 14 }}>ELLA LANGLEY</div>
      </div>
      <div style={{ position: 'absolute', right: 170, top: 790, width: 560, textAlign: 'center', fontFamily: fonts.body, fontWeight: 600, fontSize: 32, letterSpacing: 6, color: WHITE, opacity: reveal(t, 0.6, 0.6), textShadow: shadow }}>{o.caption}</div>
    </AbsoluteFill>
  );
};

const Trophy = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.4, 0.5);
  const s = reveal(t, 0, 0.8, Easing.out(Easing.back(1.8)));
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <Push strength={0.7} at={0.1} len={1.2} />
      <div style={{ position: 'absolute', right: 200, top: 170, width: 440, textAlign: 'center', transform: `scale(${0.5 + 0.5 * s}) translateY(${(1 - s) * 40}px)`, opacity: s }}>
        <svg viewBox="0 0 200 260" width="420" height="546">
          <defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#f6dc94" /><stop offset="0.5" stopColor="#d4a853" /><stop offset="1" stopColor="#8f6420" /></linearGradient></defs>
          <path d="M55 20 H145 V80 C145 112 125 132 100 136 C75 132 55 112 55 80 Z" fill="url(#g)" stroke="#fff8f0" strokeWidth="3" />
          <path d="M55 36 C25 36 22 70 56 86" fill="none" stroke="url(#g)" strokeWidth="10" />
          <path d="M145 36 C175 36 178 70 144 86" fill="none" stroke="url(#g)" strokeWidth="10" />
          <rect x="92" y="136" width="16" height="42" fill="url(#g)" />
          <path d="M62 212 H138 L128 178 H72 Z" fill="url(#g)" stroke="#fff8f0" strokeWidth="3" />
          <rect x="52" y="212" width="96" height="22" rx="3" fill="#6e4a14" stroke="#fff8f0" strokeWidth="3" />
          <text x="100" y="92" textAnchor="middle" fontFamily={fonts.display} fontWeight="700" fontSize="64" fill="#3a2608">{o.num}</text>
        </svg>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 34, letterSpacing: 8, color: WHITE, textShadow: shadow, marginTop: 6 }}>{o.caption}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- guess prompt (open loop) ----------
const Guess = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.35, 0.4);
  const p = reveal(t, 0.1, 0.6);
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <AbsoluteFill style={{ background: `rgba(${DARK},0.55)` }} />
      <div style={center}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 76, color: WHITE, textShadow: shadow, opacity: p, transform: `translateY(${(1 - p) * 14}px)` }}>{o.text}</div>
        {!o.noq && <div style={{ marginTop: 22, fontFamily: fonts.display, fontWeight: 700, fontSize: 150, ...goldText, opacity: reveal(t, 0.9, 0.5) }}>?</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------- small retention overlay: white text, bottom centre, 1.5s ----------
const Retention = ({ o, fonts }) => {
  const t = useT();
  const total = useTotal();
  const a = interpolate(t, [0, 0.35, total - 0.35, total], [0, 1, 1, 0], clamp);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 86, textAlign: 'center', opacity: a, transform: `translateY(${(1 - a) * 10}px)` }}>
      <span style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 38, color: '#fff', letterSpacing: 1, textShadow: '0 2px 14px rgba(0,0,0,0.85)', padding: '8px 20px', background: 'rgba(0,0,0,0.28)', borderRadius: 6 }}>{o.text}</span>
    </div>
  );
};

// ---------- VFX ----------
const LightLeak = ({ o }) => {
  const t = useT();
  const total = useTotal();
  const p = t / total;
  const a = Math.sin(Math.PI * p) ** 1.5;
  const x = interpolate(p, [0, 1], [-40, 40]);
  return (
    <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: a * (o.strength || 0.8), pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 120% at ${50 + x}% 40%, rgba(255,190,90,0.95) 0%, rgba(255,120,40,0.45) 45%, rgba(255,120,40,0) 75%)` }} />
      <AbsoluteFill style={{ background: `linear-gradient(100deg, rgba(255,230,170,0) ${20 + x}%, rgba(255,210,130,0.6) ${40 + x}%, rgba(255,230,170,0) ${60 + x}%)` }} />
    </AbsoluteFill>
  );
};

const PushOverlay = ({ o }) => <AbsoluteFill><Push strength={o.strength || 1} at={0} len={o.dur / 1000} /></AbsoluteFill>;

const Scan = () => {
  const env = useEnv(0.25, 0.25);
  return <AbsoluteFill style={{ opacity: env * 0.14, backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,1) 0px, rgba(0,0,0,1) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)' }} />;
};

const BlackCut = () => <AbsoluteFill style={{ backgroundColor: '#000' }} />;

// next-video card
const NextCard = ({ o, fonts }) => {
  const t = useT();
  const env = useEnv(0.5, 0.6);
  const s = reveal(t, 0, 0.8, Easing.out(Easing.back(1.4)));
  return (
    <AbsoluteFill style={{ opacity: env }}>
      <div style={{
        position: 'absolute', right: 110, bottom: 150, width: 680, transform: `translateX(${(1 - s) * 220}px)`,
        background: 'rgba(24,16,9,0.88)', border: `2px solid ${GOLD}`, borderRadius: 14, padding: 22, boxShadow: '0 26px 80px rgba(0,0,0,0.6)',
      }}>
        <div style={{ position: 'relative', height: 330, borderRadius: 8, background: 'linear-gradient(135deg, #6b2a1a 0%, #d4a853 100%)', display: 'flex', alignItems: 'center', justifyContent: 'center', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', left: 26, top: 22, fontFamily: fonts.display, fontWeight: 700, fontSize: 40, letterSpacing: 6, color: WHITE }}>RANKED</div>
          <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 150, color: WHITE, textShadow: shadow, letterSpacing: 4 }}>No. 1</div>
          <div style={{ position: 'absolute', right: 20, bottom: 18, width: 66, height: 66, borderRadius: 33, background: RED, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <div style={{ borderLeft: `26px solid ${WHITE}`, borderTop: '16px solid transparent', borderBottom: '16px solid transparent', marginLeft: 8 }} />
          </div>
        </div>
        <div style={{ marginTop: 16, fontFamily: fonts.body, fontWeight: 600, fontSize: 24, letterSpacing: 6, color: GOLD }}>NEXT VIDEO</div>
        <div style={{ marginTop: 6, fontFamily: fonts.body, fontWeight: 600, fontSize: 36, color: WHITE, lineHeight: 1.18 }}>{o.text}</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------- finale: SENPAI + particle burst on the very last frame ----------
const Finale = ({ o, fonts }) => {
  const t = useT();
  const total = useTotal();
  const scrim = interpolate(t, [0, 1.2], [0, 0.78], { ...clamp, easing: soft });
  const brand = interpolate(t, [total - 3, total - 1.8], [0, 1], { ...clamp, easing: soft });
  const burstT = interpolate(t, [total - 1.0, total], [0, 1], clamp);
  const parts = useMemo(() => Array.from({ length: 90 }, (_, i) => ({
    a: random(`pa-${i}`) * Math.PI * 2, v: 300 + random(`pv-${i}`) * 900, s: 6 + random(`ps-${i}`) * 14,
    c: [GOLD, WHITE, RED, '#f6dc94'][i % 4],
  })), []);
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: `rgba(${DARK},${scrim})` }} />
      <Push strength={0.5} at={0.1} len={1.6} />
      <div style={{ position: 'absolute', left: 0, right: 0, top: 380, textAlign: 'center', opacity: brand, transform: `scale(${0.94 + 0.06 * brand})` }}>
        <div style={{ margin: '0 auto 34px', width: 120, height: 3, background: GOLD }} />
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 190, letterSpacing: 44, paddingLeft: 44, color: WHITE, textShadow: '0 0 60px rgba(212,168,83,0.5), 0 6px 30px rgba(0,0,0,0.6)' }}>{o.channel}</div>
        <div style={{ margin: '34px auto 0', width: 120, height: 3, background: GOLD }} />
      </div>
      {burstT > 0 && (
        <AbsoluteFill>
          {parts.map((p, i) => {
            const e = Easing.out(Easing.cubic)(burstT);
            const x = 960 + Math.cos(p.a) * p.v * e;
            const y = 540 + Math.sin(p.a) * p.v * e + 120 * burstT * burstT;
            return <div key={i} style={{ position: 'absolute', left: x, top: y, width: p.s, height: p.s, borderRadius: i % 3 ? p.s : 2, background: p.c, opacity: 1 - burstT * 0.6, transform: `rotate(${p.a * 90 + burstT * 360}deg)` }} />;
          })}
        </AbsoluteFill>
      )}
    </AbsoluteFill>
  );
};

const MAP = {
  chapter: ChapterCard, slam: Slam, goldnum: GoldNumber, flash: Flash, count: Count, rapid: Rapid, stat: Stat,
  name: Label, location: Tag, split: Split, weeksplit: WeeksSplit, timeline: Timeline, quote: Quote, points: ThreePoints,
  usmap: UsMap, statesplit: StateSplit, worldmap: WorldMap, album: Album, trophy: Trophy, guess: Guess,
  retention: Retention, leak: LightLeak, push: PushOverlay, scan: Scan, black: BlackCut, nextcard: NextCard, finale: Finale,
};

export const Overlay = ({ o, lift, fonts }) => {
  const C = MAP[o.kind];
  return C ? <C o={o} lift={lift} fonts={fonts} /> : null;
};
