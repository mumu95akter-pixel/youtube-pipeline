import React, { useMemo } from 'react';
import { AbsoluteFill, random, useCurrentFrame, useVideoConfig } from 'remotion';
import { gsap } from 'gsap';

// ---------------------------------------------------------------------------------------------
// Every animation here is a GSAP timeline: built paused, registered on window.__timelines, and
// seeked to the current frame (Remotion renders frames out of order, so nothing runs in real time).
// Every tween passes an explicit ease. Groups of 3+ elements are staggered 0.08-0.12s.
// ---------------------------------------------------------------------------------------------
export const C = {
  white: '#FFFFFF', ink: '#0B0D12', panel: 'rgba(11,13,18,0.82)', muted: 'rgba(255,255,255,0.74)',
  gold: '#FFC83D', red: '#EF4444', senpai: '#D7262E', green: '#1FA855', amber: '#E8A317', grey: '#6B7280', cold: '#9CC3FF',
};
const shadow = '0 3px 22px rgba(0,0,0,0.65)';
const center = { position: 'absolute', inset: 0, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', textAlign: 'center' };

// easings (named once so nothing falls back to a default)
const E = {
  in: 'power3.out', inBig: 'expo.out', out: 'power2.in', bouncy: 'elastic.out(1, 0.3)', snap: 'back.out(1.7)',
  data: 'sine.inOut', drama: 'expo.inOut',
};

const STAG = 0.1;
// plain-object state: every tweened property must exist before GSAP touches it
const ensure = (target, vals) => (Array.isArray(target) ? target : [target]).forEach((o) => {
  Object.keys(vals).forEach((k) => { if (o[k] === undefined) o[k] = vals[k]; });
});
const tw = (tl, target, from, to, at, dur, ease, extra = {}) => {
  ensure(target, from);
  ensure(target, to);
  return tl.fromTo(target, from, { ...to, duration: dur, ease, ...extra }, at);
};
const go = (tl, target, to, at, dur, ease, extra = {}) => {
  ensure(target, to);
  return tl.to(target, { ...to, duration: dur, ease, ...extra }, at);
};

const useTL = (key, build, deps = []) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const anim = useMemo(() => {
    const state = {};
    const tl = gsap.timeline({ paused: true });
    build(tl, state);
    if (typeof window !== 'undefined') {
      window.__timelines = window.__timelines || {};
      window.__timelines[key] = tl;
    }
    return { tl, state };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  anim.tl.seek(Math.max(0, frame / fps), true);
  return anim.state;
};

const D = (o) => o.dur / 1000;
const fmt = (n, dec = 0) => Number(n).toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });

// short exit shared by most cards
const exit = (tl, s, keys, d, len = 0.4) => go(tl, s, keys, Math.max(0, d - len), len, E.out);

// ---------------- icons ----------------
const Check = () => <svg width="34" height="34" viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7" fill="none" stroke="#fff" strokeWidth="3.4" strokeLinecap="round" strokeLinejoin="round" /></svg>;
const Paper = () => <svg width="34" height="34" viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="2" fill="none" stroke="#fff" strokeWidth="2.2" /><path d="M7.5 9h9M7.5 12.5h9M7.5 16h5" stroke="#fff" strokeWidth="2" strokeLinecap="round" /></svg>;
const QuestionIcon = () => <svg width="34" height="34" viewBox="0 0 24 24"><path d="M8.5 9a3.5 3.5 0 117 0c0 2.2-3.5 2.6-3.5 5" fill="none" stroke="#fff" strokeWidth="2.6" strokeLinecap="round" /><circle cx="12" cy="18.6" r="1.6" fill="#fff" /></svg>;
const Cross = ({ size = 34, color = '#fff' }) => <svg width={size} height={size} viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18" stroke={color} strokeWidth="3.4" strokeLinecap="round" /></svg>;

export const BirdShape = ({ size = 220, color = '#fff', open = 0 }) => (
  <svg width={size} height={size * 0.8} viewBox="0 0 200 160">
    <g fill={color}>
      <path d="M20 96c10-34 44-56 84-52 14 1 24 6 34 14l32-8-20 22c0 40-30 74-72 74-34 0-54-22-58-50z" />
      <path d={`M138 58l${34 + open * 6} ${-6 - open * 8}-${6 + open * 2} ${14 + open * 6}z`} />
      <rect x="84" y="140" width="6" height="18" rx="3" /><rect x="104" y="140" width="6" height="18" rx="3" />
    </g>
    <circle cx="140" cy="62" r="5" fill="#0B0D12" />
  </svg>
);

// ---------------- chapter card: only the text after the colon ----------------
const ChapterCard = ({ o, fonts }) => {
  const d = D(o);
  const gossip = o.mood === 'gossip';
  const section = o.mood === 'section';
  const s = useTL(`chapter-${o.id}`, (tl, s) => {
    if (gossip) {
      tw(tl, s, { bg: 0, t: 0, sc: 1.75, line: 0, y: 0 }, { bg: 1, t: 1, sc: 1, line: 1 }, 0, 0.22, E.in);
      go(tl, s, { sc: 1 }, 0.06, 0.55, E.snap); // the slam
    } else {
      // soft fade: no slam, no scale pop
      tw(tl, s, { bg: 0, t: 0, sc: 1.035, line: 0, y: 8 }, { bg: 1, t: 1, sc: 1, line: 1, y: 0 }, 0, o.mood === 'slow' ? 0.7 : 0.9, E.data);
      go(tl, s, { sc: 1 }, 0, d, E.in);
      go(tl, s, { t: 1 }, 0.1, o.mood === 'slow' ? 0.9 : 1.2, E.data);
    }
    tw(tl, s, { line: 0 }, { line: 1 }, gossip ? 0.25 : 0.5, 0.7, E.inBig);
    exit(tl, s, { bg: 0, t: 0 }, d, gossip ? 0.3 : 0.5);
  }, [o.dur, o.mood]);
  const size = section ? 128 : o.text.length > 36 ? 92 : 118;
  return (
    <AbsoluteFill style={{ opacity: s.bg }}>
      <AbsoluteFill style={{ background: gossip ? 'linear-gradient(135deg, #0b0d12 0%, #151a2b 100%)' : '#0b0d12' }} />
      <div style={{ ...center, opacity: s.t, transform: `translateY(${s.y || 0}px) scale(${s.sc})`, padding: '0 120px' }}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size, lineHeight: 1.06, letterSpacing: 3, color: C.white, textTransform: 'uppercase', maxWidth: 1620, textShadow: shadow }}>{o.text}</div>
        <div style={{ marginTop: 34, height: 6, width: 220 * s.line, background: gossip ? C.gold : 'rgba(255,255,255,0.7)' }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------- label badges (reusable): slide in from the right, hold 2s, fade ----------------
const BADGE = {
  confirmed: { bg: C.green, text: 'CONFIRMED', icon: <Check /> },
  reported: { bg: C.amber, text: 'REPORTED', icon: <Paper /> },
  unverified: { bg: C.grey, text: 'UNVERIFIED', icon: <QuestionIcon /> },
  unknown: { bg: C.grey, text: 'UNKNOWN', icon: <QuestionIcon /> },
  skip: { bg: '#374151', text: '', icon: <Cross /> },
};
const Badge = ({ o, fonts }) => {
  const cfg = BADGE[o.type] || BADGE.reported;
  const d = D(o);
  const s = useTL(`badge-${o.id}`, (tl, s) => {
    if (o.quiet) {
      tw(tl, s, { a: 0, x: 0 }, { a: 1 }, 0, 1.1, E.data);
    } else {
      tw(tl, s, { a: 0, x: 560 }, { a: 1, x: 0 }, 0, 0.55, E.snap);
    }
    exit(tl, s, o.quiet ? { a: 0 } : { a: 0, x: 40 }, d, 0.4);
  }, [o.dur, o.quiet]);
  const label = `${cfg.text}${o.sub ? ` · ${o.sub}` : ''}`.trim() || o.sub;
  return (
    <div style={{
      position: 'absolute', right: 70, top: 64 + (o.row || 0) * 92, display: 'flex', alignItems: 'center', gap: 14,
      background: cfg.bg, borderRadius: 12, padding: '14px 26px 14px 18px', opacity: s.a, transform: `translateX(${s.x}px)`,
      boxShadow: '0 12px 40px rgba(0,0,0,0.45)',
    }}>
      {cfg.icon}
      <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 38, letterSpacing: 3, color: '#fff' }}>{label}</div>
    </div>
  );
};

// animated rubber-stamp version of the REPORTED label (chapter 1)
const Stamp = ({ o, fonts }) => {
  const cfg = BADGE[o.type] || BADGE.reported;
  const d = D(o);
  const s = useTL(`stamp-${o.id}`, (tl, s) => {
    tw(tl, s, { sc: 2.6, a: 0, rot: -22, fl: 0 }, { sc: 1, a: 1, rot: -8 }, 0, 0.42, E.snap);
    tw(tl, s, { fl: 0 }, { fl: 1 }, 0.3, 0.06, E.in);
    go(tl, s, { fl: 0 }, 0.36, 0.5, E.in);
    exit(tl, s, { a: 0 }, d, 0.4);
  }, [o.dur]);
  return (
    <>
      <AbsoluteFill style={{ background: '#fff', opacity: s.fl * 0.22 }} />
      <div style={{ ...center, alignItems: 'flex-end', paddingRight: 190, justifyContent: 'flex-start', paddingTop: 170, opacity: s.a }}>
        <div style={{ transform: `rotate(${s.rot}deg) scale(${s.sc})`, border: `10px solid ${cfg.bg}`, borderRadius: 18, padding: '10px 40px', background: 'rgba(11,13,18,0.55)' }}>
          <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 150, letterSpacing: 8, color: cfg.bg, lineHeight: 1.05 }}>{cfg.text}</div>
          {o.sub && <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 34, letterSpacing: 6, color: '#fff', textAlign: 'center', textTransform: 'uppercase' }}>{o.sub}</div>}
        </div>
      </div>
    </>
  );
};

// ---------------- name label / location tag ----------------
const NameLabel = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`name-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0, y: 30, u: 0 }, { a: 1, y: 0 }, 0, 0.5, E.in);
    tw(tl, s, { u: 0 }, { u: 1 }, 0.15, 0.7, E.inBig);
    exit(tl, s, { a: 0, y: -14 }, d, 0.4);
  }, [o.dur]);
  const top = o.pos === 'top';
  return (
    <>
      <AbsoluteFill style={{ opacity: s.a, background: top ? 'linear-gradient(180deg, rgba(11,13,18,0.7) 0%, rgba(11,13,18,0) 24%)' : 'linear-gradient(0deg, rgba(11,13,18,0.72) 0%, rgba(11,13,18,0) 26%)' }} />
      <div style={{ position: 'absolute', left: 100, ...(top ? { top: 90 + (o.row || 0) * 96 } : { bottom: 110 + (o.row || 0) * 96 }), opacity: s.a, transform: `translateY(${s.y}px)`, textShadow: shadow }}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 56, color: C.white, letterSpacing: 1.5, textTransform: 'uppercase' }}>{o.name}</div>
        {o.role && <div style={{ fontFamily: fonts.body, fontWeight: 400, fontSize: 30, color: C.muted, marginTop: 2 }}>{o.role}</div>}
        <div style={{ marginTop: 10, height: 5, width: 280 * s.u, background: o.color || C.senpai }} />
      </div>
    </>
  );
};

const LocationTag = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`loc-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0, x: -40, l: 0 }, { a: 1, x: 0 }, 0, 0.5, E.in);
    tw(tl, s, { l: 0 }, { l: 1 }, 0.1, 0.6, E.inBig);
    exit(tl, s, { a: 0 }, d, 0.4);
  }, [o.dur]);
  return (
    <div style={{ position: 'absolute', left: 100, top: 90, display: 'flex', alignItems: 'center', gap: 16, opacity: s.a, transform: `translateX(${s.x}px)`, textShadow: shadow }}>
      <svg width="40" height="52" viewBox="0 0 24 32"><path d="M12 31C5 21 2 16 2 11a10 10 0 0120 0c0 5-3 10-10 20z" fill={C.senpai} stroke="#fff" strokeWidth="2" /><circle cx="12" cy="11" r="4" fill="#fff" /></svg>
      <div style={{ width: 60 * s.l, height: 3, background: '#fff' }} />
      <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 34, letterSpacing: 6, color: '#fff', textTransform: 'uppercase' }}>{o.text}</div>
    </div>
  );
};

// ---------------- colour push (a warm or cool surge on reveals) ----------------
const PushLayer = ({ s, color = 'rgba(255,214,120,0.9)' }) => (
  <>
    <AbsoluteFill style={{ background: `radial-gradient(ellipse at center, ${color} 0%, rgba(0,0,0,0) 62%)`, mixBlendMode: 'screen', opacity: 0.45 * (s.push || 0) }} />
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at center, rgba(255,255,255,0.5) 0%, rgba(255,255,255,0) 55%)', mixBlendMode: 'soft-light', opacity: s.push || 0 }} />
  </>
);

const PushOverlay = ({ o }) => {
  const d = D(o);
  const s = useTL(`push-${o.id}`, (tl, s) => {
    tw(tl, s, { push: 0 }, { push: 1 }, 0, 0.25, E.inBig);
    go(tl, s, { push: 0 }, 0.25, d - 0.25, E.data);
  }, [o.dur]);
  return <PushLayer s={s} color={o.color} />;
};

// ---------------- slam text ($15,000) and RGB-glitch reveal (NO AUDIO) ----------------
const Slam = ({ o, fonts }) => {
  const d = D(o);
  const glitch = !!o.glitch;
  const frame = useCurrentFrame();
  const s = useTL(`slam-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0, sc: glitch ? 1.08 : 2.3, g: 1, push: 0, sub: 0 }, { a: 1, sc: 1 }, 0, glitch ? 0.2 : 0.4, glitch ? E.inBig : E.snap);
    if (glitch) go(tl, s, { g: 0 }, 0.05, 0.9, E.inBig);
    tw(tl, s, { push: 0 }, { push: 1 }, 0.05, 0.2, E.inBig);
    go(tl, s, { push: 0 }, 0.25, 1.1, E.data);
    tw(tl, s, { sub: 0 }, { sub: 1 }, 0.5, 0.6, E.in);
    exit(tl, s, { a: 0 }, d, 0.4);
  }, [o.dur, o.glitch]);
  const color = o.color === 'red' ? C.red : o.color === 'gold' ? C.gold : C.white;
  const jx = (random(`gx-${frame}`) - 0.5) * 70 * s.g;
  const jy = (random(`gy-${frame}`) - 0.5) * 18 * s.g;
  const size = o.size || 360;
  const text = { fontFamily: fonts.display, fontWeight: 700, fontSize: size, lineHeight: 1, letterSpacing: 6, textTransform: 'uppercase', whiteSpace: 'nowrap' };
  const flick = glitch && random(`gf-${frame}`) < 0.18 * s.g ? 0.35 : 1;
  return (
    <AbsoluteFill style={{ opacity: s.a }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.55)' }} />
      <PushLayer s={s} color={o.color === 'red' ? 'rgba(239,68,68,0.9)' : 'rgba(255,200,61,0.9)'} />
      <div style={{ ...center, transform: `scale(${s.sc}) translate(${jx * 0.3}px, ${jy}px)`, opacity: flick }}>
        {glitch && <div style={{ ...text, position: 'absolute', color: '#00e5ff', transform: `translate(${-12 * s.g - 3}px, ${2 * s.g}px)`, mixBlendMode: 'screen', opacity: 0.85 }}>{o.text}</div>}
        {glitch && <div style={{ ...text, position: 'absolute', color: '#ff2a6d', transform: `translate(${12 * s.g + 3}px, ${-2 * s.g}px)`, mixBlendMode: 'screen', opacity: 0.85 }}>{o.text}</div>}
        <div style={{ ...text, color, textShadow: o.color === 'gold' ? '0 0 60px rgba(255,200,61,0.55), 0 6px 30px rgba(0,0,0,0.65)' : '0 0 40px rgba(239,68,68,0.5), 0 6px 30px rgba(0,0,0,0.6)', clipPath: glitch ? `inset(${(random(`gc-${frame}`) * 40 * s.g)}% 0 ${(random(`gd-${frame}`) * 30 * s.g)}% 0)` : 'none' }}>{o.text}</div>
        {o.sub && <div style={{ marginTop: 18, fontFamily: fonts.body, fontWeight: 600, fontSize: 48, letterSpacing: 12, color: '#fff', textTransform: 'uppercase', opacity: s.sub, textShadow: shadow }}>{o.sub}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- stats that count up ----------------
const Stat = ({ o, fonts }) => {
  const d = D(o);
  const count = o.countS || 1.4;
  const gentle = o.style === 'gentle';
  const s = useTL(`stat-${o.id}`, (tl, s) => {
    s.v = o.from || 0;
    tw(tl, s, { a: 0, y: 40 }, { a: 1, y: 0 }, 0, gentle ? 0.9 : 0.5, gentle ? E.data : E.inBig);
    go(tl, s, { v: o.to }, 0.25, count, E.data);
    tw(tl, s, { pop: 1 }, { pop: gentle ? 1 : 1.1 }, 0.25 + count, 0.14, E.in);
    go(tl, s, { pop: 1 }, 0.25 + count + 0.14, 0.5, E.in);
    tw(tl, s, { push: 0 }, { push: gentle ? 0 : 1 }, 0.25 + count - 0.05, 0.2, E.inBig);
    go(tl, s, { push: 0 }, 0.25 + count + 0.15, 1.0, E.data);
    tw(tl, s, { sub: 0 }, { sub: 1 }, 0.4, 0.6, E.in);
    tw(tl, s, { sec: 0, secY: 40 }, { sec: 1, secY: 0 }, (o.secondAt || 900) / 1000, 0.6, E.snap);
    exit(tl, s, { a: 0 }, d, 0.45);
  }, [o.dur, o.to]);
  const size = o.size || (gentle ? 190 : 270);
  const color = o.color === 'white' ? C.white : C.gold;
  return (
    <AbsoluteFill style={{ opacity: s.a }}>
      <AbsoluteFill style={{ background: gentle ? 'linear-gradient(0deg, rgba(11,13,18,0.7) 0%, rgba(11,13,18,0.1) 60%)' : 'rgba(11,13,18,0.58)' }} />
      <PushLayer s={s} />
      <div style={{ ...center, transform: `translateY(${s.y}px)`, justifyContent: gentle ? 'flex-end' : 'center', paddingBottom: gentle ? 120 : 0 }}>
        <div style={{ display: 'flex', alignItems: 'baseline', gap: 22, transform: `scale(${s.pop})` }}>
          <span style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size, lineHeight: 1, color, textShadow: '0 0 50px rgba(255,200,61,0.4), 0 6px 30px rgba(0,0,0,0.6)' }}>{o.prefix}{fmt(s.v, o.decimals || 0)}{o.suffix}</span>
          {o.unit && <span style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: size * 0.4, letterSpacing: 4, color: '#fff', textShadow: shadow }}>{o.unit}</span>}
        </div>
        <div style={{ marginTop: 14, fontFamily: fonts.body, fontWeight: 600, fontSize: 46, letterSpacing: 9, color: '#fff', textTransform: 'uppercase', opacity: s.sub, textShadow: shadow }}>{o.label}</div>
        {o.second && <div style={{ marginTop: 24, fontFamily: fonts.display, fontWeight: 700, fontSize: 130, color: C.gold, opacity: s.sec, transform: `translateY(${s.secY}px)`, textShadow: shadow }}>{o.second}</div>}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- split screens ----------------
const SplitCard = ({ side, s, fonts, big }) => (
  <div style={{
    flex: 1, background: side.accent ? 'rgba(215,38,46,0.92)' : 'rgba(11,13,18,0.9)', border: '2px solid rgba(255,255,255,0.35)', borderRadius: 16,
    padding: big ? '34px 40px' : '22px 30px', opacity: s.a, transform: `translateX(${s.x}px)`, boxShadow: '0 18px 60px rgba(0,0,0,0.5)',
  }}>
    <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: big ? 34 : 26, letterSpacing: 8, color: C.gold, textTransform: 'uppercase' }}>{side.label}</div>
    <div style={{ marginTop: 8, fontFamily: fonts.display, fontWeight: 700, fontSize: big ? 78 : 50, lineHeight: 1.08, color: '#fff', textTransform: 'uppercase' }}>{side.text}</div>
    {side.sub && <div style={{ marginTop: 8, fontFamily: fonts.body, fontWeight: 400, fontSize: big ? 32 : 26, color: C.muted }}>{side.sub}</div>}
  </div>
);
const Split = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`split-${o.id}`, (tl, s) => {
    s.l = { a: 0, x: -90 };
    s.r = { a: 0, x: 90 };
    s.vs = { a: 0 };
    tw(tl, s.l, { a: 0, x: -90 }, { a: 1, x: 0 }, 0, 0.6, E.in);
    tw(tl, s.r, { a: 0, x: 90 }, { a: 1, x: 0 }, (o.rightAt || 700) / 1000, 0.6, E.snap);
    tw(tl, s.vs, { a: 0 }, { a: 1 }, (o.rightAt || 700) / 1000 + 0.2, 0.4, E.in);
    s.fade = 1;
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.45), 0.45, E.out);
  }, [o.dur, o.rightAt]);
  const big = o.layout === 'big';
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      {big && <AbsoluteFill style={{ background: 'rgba(11,13,18,0.6)' }} />}
      <div style={{ position: 'absolute', left: 90, right: 90, ...(big ? { top: 250 } : { bottom: 100 }), display: 'flex', gap: 36, alignItems: 'stretch' }}>
        <SplitCard side={o.left} s={s.l} fonts={fonts} big={big} />
        <div style={{ alignSelf: 'center', fontFamily: fonts.display, fontWeight: 700, fontSize: 46, color: C.gold, opacity: s.vs.a, letterSpacing: 4 }}>VS</div>
        <SplitCard side={o.right} s={s.r} fonts={fonts} big={big} />
      </div>
    </AbsoluteFill>
  );
};

// Mariah's 22 weeks (scattered Decembers) vs Ella's 23 in a row
const WeeksSplit = ({ o, fonts }) => {
  const d = D(o);
  const clusters = [4, 5, 4, 5, 4];
  const s = useTL(`weeks-${o.id}`, (tl, s) => {
    s.fade = 1;
    s.cl = clusters.map(() => ({ a: 0, y: 30 }));
    s.cells = Array.from({ length: 24 }, () => ({ a: 0, sc: 0.4 }));
    s.head = { a: 0 };
    tw(tl, s.head, { a: 0 }, { a: 1 }, 0, 0.5, E.in);
    tl.fromTo(s.cl, { a: 0, y: 30 }, { a: 1, y: 0, duration: 0.5, ease: E.in, stagger: STAG }, 0.3);
    tl.fromTo(s.cells, { a: 0, sc: 0.4 }, { a: 1, sc: 1, duration: 0.35, ease: E.snap, stagger: 0.08 }, 1.4);
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  const cell = 34;
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.82)' }} />
      <div style={{ position: 'absolute', left: 90, top: 190, width: 800, opacity: s.head.a }}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 64, letterSpacing: 4, color: '#fff', textTransform: 'uppercase' }}>Mariah · 22 weeks</div>
        <div style={{ fontFamily: fonts.body, fontSize: 30, color: C.muted, marginTop: 6 }}>Scattered across holiday seasons</div>
        <div style={{ display: 'flex', gap: 22, marginTop: 70, alignItems: 'flex-end' }}>
          {clusters.map((n, ci) => (
            <div key={ci} style={{ textAlign: 'center', opacity: s.cl[ci].a, transform: `translateY(${s.cl[ci].y}px)` }}>
              <div style={{ display: 'grid', gridTemplateColumns: `repeat(2, ${cell}px)`, gap: 6 }}>
                {Array.from({ length: n }, (_, k) => <div key={k} style={{ width: cell, height: cell, background: C.red, borderRadius: 4 }} />)}
              </div>
              <div style={{ marginTop: 14, fontFamily: fonts.display, fontWeight: 500, fontSize: 28, letterSpacing: 3, color: C.muted }}>DEC</div>
            </div>
          ))}
        </div>
      </div>
      <div style={{ position: 'absolute', left: 959, top: 190, width: 3, height: 700, background: 'rgba(255,255,255,0.35)' }} />
      <div style={{ position: 'absolute', left: 1010, top: 190, width: 840, opacity: s.head.a }}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 64, letterSpacing: 4, color: C.gold, textTransform: 'uppercase' }}>Ella · 23 in a row</div>
        <div style={{ fontFamily: fonts.body, fontSize: 30, color: C.muted, marginTop: 6 }}>One stretch, spring into summer</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(8, 84px)', gap: 12, marginTop: 56 }}>
          {s.cells.map((c, k) => (
            <div key={k} style={{
              width: 84, height: 84, borderRadius: 8, background: k === 23 ? '#fff' : C.gold, color: '#2a1c08', fontFamily: fonts.display, fontWeight: 700, fontSize: 36,
              display: 'flex', alignItems: 'center', justifyContent: 'center', opacity: c.a, transform: `scale(${c.sc})`,
              boxShadow: k === 23 ? '0 0 50px rgba(255,255,255,0.8)' : 'none', outline: k === 23 ? 'none' : 'none',
            }}>{k + 1}</div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- timeline ----------------
const Timeline = ({ o, fonts }) => {
  const d = D(o);
  const n = o.items.length;
  const x0 = 250;
  const w = 1420;
  const xs = o.items.map((_, i) => x0 + (n === 1 ? w / 2 : (w * i) / (n - 1)));
  const s = useTL(`timeline-${o.id}`, (tl, s) => {
    s.fade = 1;
    s.line = { w: 0 };
    s.items = o.items.map(() => ({ a: 0, y: 24 }));
    // reveal order follows the spoken order (it() may differ from left-to-right position)
    o.items.forEach((it, i) => {
      tw(tl, s.items[i], { a: 0, y: 24 }, { a: 1, y: 0 }, it.at / 1000, 0.55, E.snap);
      go(tl, s.line, { w: xs[i] - x0 }, it.at / 1000, 0.55, E.data);
    });
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  const top = o.top || 760;
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(11,13,18,0) 48%, rgba(11,13,18,0.9) 100%)' }} />
      <div style={{ position: 'absolute', left: x0, top: top + 150, width: w, height: 4, background: 'rgba(255,255,255,0.25)' }} />
      <div style={{ position: 'absolute', left: x0, top: top + 149, width: s.line.w, height: 6, background: C.senpai }} />
      {o.items.map((it, i) => (
        <div key={i} style={{ position: 'absolute', left: xs[i] - 230, top, width: 460, textAlign: 'center', opacity: s.items[i].a, transform: `translateY(${s.items[i].y}px)`, textShadow: shadow }}>
          <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: it.hero ? 92 : 74, lineHeight: 1, color: it.hero ? C.gold : '#fff', textTransform: 'uppercase' }}>{it.top}</div>
          <div style={{ margin: '22px auto 0', width: 24, height: 24, borderRadius: 12, background: it.hero ? C.gold : '#fff', boxShadow: '0 0 0 7px rgba(215,38,46,0.45)' }} />
          <div style={{ marginTop: 16, fontFamily: fonts.body, fontWeight: 600, fontSize: 32, color: it.hero ? '#fff' : C.muted }}>{it.label}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

// ---------------- quote card: words in with a 0.1s stagger (or on the spoken words) ----------------
const Quote = ({ o, fonts }) => {
  const d = D(o);
  const words = o.text.split(' ');
  const s = useTL(`quote-${o.id}`, (tl, s) => {
    s.bg = 0; s.bar = { w: 0 }; s.words = words.map(() => ({ a: 0, y: 26 }));
    tw(tl, s, { bg: 0 }, { bg: 1 }, 0, 0.5, E.data);
    tw(tl, s.bar, { w: 0 }, { w: 1 }, 0.1, 0.7, E.inBig);
    if (o.wordAt) {
      let last = 0.4;
      words.forEach((_, i) => {
        const at = Math.max(o.wordAt[i] / 1000, last + 0.06);
        last = at;
        tw(tl, s.words[i], { a: 0, y: 26 }, { a: 1, y: 0 }, at, 0.45, E.in);
      });
    } else {
      tl.fromTo(s.words, { a: 0, y: 26 }, { a: 1, y: 0, duration: 0.5, ease: E.in, stagger: STAG }, 0.4);
    }
    exit(tl, s, { bg: 0 }, d, 0.5);
  }, [o.dur]);
  return (
    <AbsoluteFill style={{ opacity: s.bg }}>
      <AbsoluteFill style={{ background: `rgba(11,13,18,${o.dim ?? 0.78})` }} />
      <div style={{ ...center, padding: '0 170px' }}>
        <div style={{ width: 110 * s.bar.w, height: 6, background: C.senpai, marginBottom: 42 }} />
        <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: 24, rowGap: 6, maxWidth: 1560 }}>
          {words.map((w, i) => (
            <span key={i} style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: o.size || (words.length > 14 ? 70 : 96), lineHeight: 1.18, color: '#fff', textShadow: shadow, opacity: s.words[i].a, transform: `translateY(${s.words[i].y}px)`, display: 'inline-block', textTransform: 'uppercase' }}>{w}</span>
          ))}
        </div>
        <div style={{ marginTop: 42, height: 5, width: 160 * s.bar.w, background: C.gold }} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------- chain / flow diagram ----------------
const Chain = ({ o, fonts }) => {
  const d = D(o);
  const n = o.steps.length;
  const s = useTL(`chain-${o.id}`, (tl, s) => {
    s.fade = 1; s.nodes = o.steps.map(() => ({ a: 0, y: 40, sc: 0.8 })); s.arrows = o.steps.map(() => ({ w: 0 }));
    o.steps.forEach((st, i) => {
      const at = st.at / 1000;
      tw(tl, s.nodes[i], { a: 0, y: 40, sc: 0.8 }, { a: 1, y: 0, sc: 1 }, at, 0.55, E.snap);
      if (i > 0) tw(tl, s.arrows[i], { w: 0 }, { w: 1 }, at - 0.2, 0.4, E.inBig);
    });
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'linear-gradient(180deg, rgba(11,13,18,0) 45%, rgba(11,13,18,0.88) 100%)' }} />
      <div style={{ position: 'absolute', left: 80, right: 80, bottom: 120, display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 0 }}>
        {o.steps.map((st, i) => (
          <React.Fragment key={i}>
            {i > 0 && (
              <div style={{ width: 90, height: 8, position: 'relative', margin: '0 12px' }}>
                <div style={{ width: `${s.arrows[i].w * 100}%`, height: 8, background: '#fff', borderRadius: 4 }} />
                <div style={{ position: 'absolute', right: -6, top: -10, borderLeft: '22px solid #fff', borderTop: '14px solid transparent', borderBottom: '14px solid transparent', opacity: s.arrows[i].w }} />
              </div>
            )}
            <div style={{
              minWidth: 260, padding: '22px 26px', borderRadius: 16, textAlign: 'center', opacity: s.nodes[i].a, transform: `translateY(${s.nodes[i].y}px) scale(${s.nodes[i].sc})`,
              background: st.final ? C.senpai : 'rgba(11,13,18,0.92)', border: '2px solid rgba(255,255,255,0.5)', boxShadow: '0 16px 50px rgba(0,0,0,0.5)',
            }}>
              <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: n > 4 ? 40 : 46, color: '#fff', textTransform: 'uppercase', letterSpacing: 2, lineHeight: 1.1 }}>{st.text}</div>
              {st.sub && <div style={{ fontFamily: fonts.body, fontSize: 24, color: C.muted, marginTop: 6 }}>{st.sub}</div>}
            </div>
          </React.Fragment>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- the three birds ----------------
const ThreeBirds = ({ o, fonts }) => {
  const d = D(o);
  const birds = o.birds;
  const s = useTL(`birds-${o.id}`, (tl, s) => {
    s.fade = 1; s.b = birds.map(() => ({ a: 0, y: 70, sc: 0.6, rot: -12 })); s.bg = { a: 0 };
    tw(tl, s.bg, { a: 0 }, { a: 1 }, 0, 0.5, E.data);
    birds.forEach((b, i) => {
      const at = b.at / 1000;
      tw(tl, s.b[i], { a: 0, y: 70, sc: 0.6, rot: -12 }, { a: 1, y: 0, sc: 1, rot: 0 }, at, 0.7, E.bouncy);
    });
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.74)', opacity: s.bg.a }} />
      <div style={{ ...center, flexDirection: 'row', gap: 70 }}>
        {birds.map((b, i) => (
          <div key={i} style={{ width: 460, textAlign: 'center', opacity: s.b[i].a, transform: `translateY(${s.b[i].y}px) scale(${s.b[i].sc}) rotate(${s.b[i].rot}deg)` }}>
            <div style={{ background: 'rgba(255,255,255,0.08)', border: '2px solid rgba(255,255,255,0.35)', borderRadius: 24, padding: '36px 20px 30px' }}>
              <BirdShape size={230} color={b.color || '#fff'} open={1} />
              <div style={{ marginTop: 14, fontFamily: fonts.display, fontWeight: 700, fontSize: 92, color: C.gold, lineHeight: 1 }}>{b.price}</div>
              <div style={{ marginTop: 8, fontFamily: fonts.body, fontWeight: 600, fontSize: 30, letterSpacing: 5, color: '#fff', textTransform: 'uppercase' }}>{b.label}</div>
            </div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- document reveal (headline card / released-files card / sanction card) ----------------
const DocReveal = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`doc-${o.id}`, (tl, s) => {
    s.fade = 1; s.card = { x: 900, rot: 6, a: 0 }; s.lines = o.lines.map(() => ({ a: 0, x: -20 })); s.scan = { y: 0 };
    tw(tl, s.card, { x: 900, rot: 6, a: 0 }, { x: 0, rot: o.tilt ?? -2, a: 1 }, 0, 0.7, E.inBig);
    tl.fromTo(s.lines, { a: 0, x: -20 }, { a: 1, x: 0, duration: 0.45, ease: E.in, stagger: STAG }, 0.55);
    tw(tl, s.scan, { y: 0 }, { y: 1 }, 0.2, Math.max(1, d - 0.8), E.data);
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  const dark = o.style !== 'paper';
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.55)' }} />
      <div style={{ ...center }}>
        <div style={{
          width: 1180, padding: '44px 56px', borderRadius: 10, opacity: s.card.a, transform: `translateX(${s.card.x}px) rotate(${s.card.rot}deg)`, position: 'relative', overflow: 'hidden',
          background: dark ? '#0f1320' : '#f4f1ea', color: dark ? '#fff' : '#111', border: `3px solid ${dark ? 'rgba(255,255,255,0.4)' : '#bbb'}`, boxShadow: '0 40px 100px rgba(0,0,0,0.6)', textAlign: 'left',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
            <div style={{ width: 16, height: 16, background: C.senpai, borderRadius: 8 }} />
            <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 28, letterSpacing: 9, color: dark ? C.gold : '#7a0f14', textTransform: 'uppercase' }}>{o.head}</div>
          </div>
          <div style={{ height: 3, background: dark ? 'rgba(255,255,255,0.25)' : '#999', margin: '20px 0 26px' }} />
          {o.lines.map((l, i) => (
            <div key={i} style={{ fontFamily: l.big ? fonts.display : fonts.body, fontWeight: l.big ? 700 : 600, fontSize: l.big ? 72 : 40, lineHeight: 1.18, marginTop: l.big ? 0 : 14, opacity: s.lines[i].a, transform: `translateX(${s.lines[i].x}px)`, textTransform: l.big ? 'uppercase' : 'none', color: l.dim ? (dark ? C.muted : '#555') : 'inherit' }}>{l.text}</div>
          ))}
          {o.scan && <div style={{ position: 'absolute', left: 0, right: 0, top: `${s.scan.y * 100}%`, height: 90, background: 'linear-gradient(180deg, rgba(120,200,255,0) 0%, rgba(120,200,255,0.18) 50%, rgba(120,200,255,0) 100%)' }} />}
          {o.scan && <div style={{ position: 'absolute', inset: 0, backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.22) 0px, rgba(0,0,0,0.22) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)' }} />}
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- LVMH stake graphic ----------------
const StakeDonut = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`stake-${o.id}`, (tl, s) => {
    s.fade = 1; s.p = 0; s.a = 0; s.n = 0;
    tw(tl, s, { a: 0 }, { a: 1 }, 0, 0.5, E.inBig);
    tw(tl, s, { p: 0 }, { p: 0.5 }, 0.3, 1.5, E.data);
    tw(tl, s, { n: 0 }, { n: 50 }, 0.3, 1.5, E.data);
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  const r = 150;
  const circ = 2 * Math.PI * r;
  return (
    <AbsoluteFill style={{ opacity: s.fade * s.a }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.72)' }} />
      <div style={{ ...center, flexDirection: 'row', gap: 90 }}>
        <svg width="420" height="420" viewBox="-210 -210 420 420">
          <circle r={r} fill="none" stroke="rgba(255,255,255,0.18)" strokeWidth="46" />
          <circle r={r} fill="none" stroke={C.gold} strokeWidth="46" strokeDasharray={`${circ * s.p} ${circ}`} transform="rotate(-90)" />
          <text y="26" textAnchor="middle" fontFamily={fonts.display} fontWeight="700" fontSize="104" fill="#fff">{Math.round(s.n)}%</text>
        </svg>
        <div style={{ textAlign: 'left' }}>
          <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 120, color: '#fff', lineHeight: 1 }}>LVMH</div>
          <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 42, letterSpacing: 6, color: C.gold, textTransform: 'uppercase', marginTop: 10 }}>reported half of Fenty Beauty</div>
          <div style={{ fontFamily: fonts.body, fontSize: 32, color: C.muted, marginTop: 14 }}>Jay-Z's firm said to be close to buying it</div>
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- "what I'm not covering": list with X marks ----------------
const SkipList = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`list-${o.id}`, (tl, s) => {
    s.panel = { a: 0, x: 140 };
    s.rows = o.items.map(() => ({ a: 0, x: 80 }));
    s.xs = o.items.map(() => ({ sc: 0, rot: -40 }));
    s.fade = 1;
    tw(tl, s.panel, { a: 0, x: 140 }, { a: 1, x: 0 }, 0, 0.7, E.inBig);
    o.items.forEach((it, i) => {
      const at = it.at / 1000;
      tw(tl, s.rows[i], { a: 0, x: 80 }, { a: 1, x: 0 }, at, 0.5, E.in);
      tw(tl, s.xs[i], { sc: 0, rot: -40 }, { sc: 1, rot: 0 }, at + 0.55, 0.4, E.snap);
    });
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.6), 0.6, E.out);
  }, [o.dur]);
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <div style={{ position: 'absolute', right: 56, top: 96, width: 860, padding: '26px 30px 18px', borderRadius: 18, background: 'rgba(11,13,18,0.86)', border: '2px solid rgba(255,255,255,0.28)', opacity: s.panel.a, transform: `translateX(${s.panel.x}px)` }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 24, letterSpacing: 10, color: C.gold, marginBottom: 14, textTransform: 'uppercase' }}>Left alone · 9</div>
        {o.items.map((it, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 16, height: 82, borderTop: i ? '1px solid rgba(255,255,255,0.14)' : 'none', opacity: s.rows[i].a, transform: `translateX(${s.rows[i].x}px)` }}>
            <div style={{ width: 44, height: 44, borderRadius: 22, background: C.red, display: 'flex', alignItems: 'center', justifyContent: 'center', transform: `scale(${s.xs[i].sc}) rotate(${s.xs[i].rot}deg)`, flexShrink: 0 }}><Cross size={26} /></div>
            <div style={{ flex: 1 }}>
              <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 31, color: '#fff', lineHeight: 1.1 }}>{it.text}</div>
              <div style={{ marginTop: 4, display: 'inline-block', fontFamily: fonts.body, fontWeight: 600, fontSize: 19, letterSpacing: 4, color: '#fff', background: '#374151', borderRadius: 6, padding: '3px 10px', textTransform: 'uppercase' }}>{it.why}</div>
            </div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- scoreboard: 4 / 7 / 9 count up one by one ----------------
const Scoreboard = ({ o, fonts }) => {
  const d = D(o);
  const cols = o.cols; // [{n, label, color, at}]
  const s = useTL(`score-${o.id}`, (tl, s) => {
    s.fade = 1; s.bg = { a: 0 };
    s.c = cols.map(() => ({ a: 0, y: 70, v: 0, pop: 1, push: 0 }));
    tw(tl, s.bg, { a: 0 }, { a: 1 }, 0, 0.5, E.data);
    cols.forEach((c, i) => {
      const at = c.at / 1000;
      tw(tl, s.c[i], { a: 0, y: 70 }, { a: 1, y: 0 }, at, 0.5, E.in);
      go(tl, s.c[i], { v: c.n }, at + 0.1, 0.9, E.data);
      tw(tl, s.c[i], { pop: 1 }, { pop: 1.14 }, at + 1.0, 0.14, E.in);
      go(tl, s.c[i], { pop: 1 }, at + 1.14, 0.45, E.in);
    });
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.6), 0.6, E.out);
  }, [o.dur]);
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.84)', opacity: s.bg.a }} />
      <div style={{ ...center, flexDirection: 'row', gap: 120 }}>
        {cols.map((c, i) => (
          <div key={i} style={{ width: 460, opacity: s.c[i].a, transform: `translateY(${s.c[i].y}px) scale(${s.c[i].pop})` }}>
            <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 330, lineHeight: 1, color: c.color, textShadow: `0 0 60px ${c.color}55, 0 6px 30px rgba(0,0,0,0.6)` }}>{Math.round(s.c[i].v)}</div>
            <div style={{ marginTop: 6, height: 8, width: 220, background: c.color, margin: '6px auto 0' }} />
            <div style={{ marginTop: 18, fontFamily: fonts.display, fontWeight: 700, fontSize: 64, letterSpacing: 6, color: '#fff', textTransform: 'uppercase' }}>{c.label}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

// ---------------- small text lines ----------------
const Retention = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`ret-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0, y: 14 }, { a: 1, y: 0 }, 0, 0.45, E.in);
    exit(tl, s, { a: 0, y: -8 }, d, 0.4);
  }, [o.dur]);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, top: 60, textAlign: 'center', opacity: s.a, transform: `translateY(${s.y}px)` }}>
      <span style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 42, color: '#fff', letterSpacing: 1, textShadow: '0 2px 14px rgba(0,0,0,0.85)', padding: '10px 26px', background: 'rgba(0,0,0,0.42)', borderRadius: 8 }}>{o.text}</span>
    </div>
  );
};

const Line988 = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`l988-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0 }, { a: 1 }, 0, 0.5, E.data);
    exit(tl, s, { a: 0 }, d, 0.4);
  }, [o.dur]);
  return (
    <div style={{ position: 'absolute', left: 0, right: 0, bottom: 150, textAlign: 'center', opacity: s.a }}>
      <div style={{ display: 'inline-block', padding: '22px 46px', background: 'rgba(11,13,18,0.7)', borderRadius: 10 }}>
        <div style={{ fontFamily: fonts.body, fontWeight: 600, fontSize: 50, color: '#fff', letterSpacing: 0.5 }}>If you need support: call or text <span style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 68, letterSpacing: 4 }}>988</span></div>
      </div>
    </div>
  );
};

const QuietText = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`quiet-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0, y: 10 }, { a: 1, y: 0 }, 0, 1.4, E.data);
    exit(tl, s, { a: 0 }, d, 1.0);
  }, [o.dur]);
  return (
    <div style={{ position: 'absolute', left: 90, bottom: 110, opacity: s.a * 0.9, transform: `translateY(${s.y}px)`, fontFamily: fonts.body, fontStyle: 'italic', fontWeight: 400, fontSize: 36, color: 'rgba(255,255,255,0.9)', letterSpacing: 1, textShadow: shadow }}>{o.text}</div>
  );
};

// ---------------- bird icon (hook / close) ----------------
const BirdIcon = ({ o }) => {
  const d = D(o);
  const s = useTL(`bird-${o.id}`, (tl, s) => {
    s.notes = [0, 1, 2].map(() => ({ a: 0, sc: 0.4 }));
    tw(tl, s, { a: 0, y: 60, rot: -14, open: 0 }, { a: 1, y: 0, rot: 0 }, 0, 0.8, E.bouncy);
    tl.fromTo(s.notes, { a: 0, sc: 0.4 }, { a: 1, sc: 1, duration: 0.35, ease: E.snap, stagger: STAG }, 0.45);
    tw(tl, s, { open: 0 }, { open: 1 }, 0.4, 0.2, E.in);
    exit(tl, s, { a: 0, y: -30 }, d, 0.45);
  }, [o.dur]);
  return (
    <div style={{ position: 'absolute', right: 150, bottom: 150, opacity: s.a, transform: `translateY(${s.y}px) rotate(${s.rot}deg)`, filter: 'drop-shadow(0 12px 30px rgba(0,0,0,0.6))' }}>
      <BirdShape size={290} color="#fff" open={s.open} />
      <svg width="140" height="120" viewBox="0 0 140 120" style={{ position: 'absolute', right: -90, top: -30 }}>
        {[0, 1, 2].map((i) => <path key={i} d={`M${20 + i * 26} ${70 - i * 22} q22 -${18 + i * 6} 44 0`} fill="none" stroke="#FFC83D" strokeWidth="7" strokeLinecap="round" opacity={s.notes[i].a} transform={`scale(${s.notes[i].sc})`} />)}
      </svg>
    </div>
  );
};

// ---------------- SENPAI name reveal (hook) and final fade-in (close) ----------------
const SenpaiMark = ({ o, fonts }) => {
  const d = D(o);
  const letters = 'SENPAI'.split('');
  const s = useTL(`senpai-${o.id}`, (tl, s) => {
    s.fade = 1; s.bg = { a: 0 }; s.l = letters.map(() => ({ a: 0, y: 90 })); s.sub = { a: 0 }; s.bar = { w: 0 };
    tw(tl, s.bg, { a: 0 }, { a: 1 }, 0, o.final ? 1.6 : 0.4, E.data);
    tl.fromTo(s.l, { a: 0, y: 90 }, { a: 1, y: 0, duration: o.final ? 1.0 : 0.6, ease: E.inBig, stagger: STAG }, o.final ? 0.6 : 0.1);
    tw(tl, s.bar, { w: 0 }, { w: 1 }, 0.9, 0.8, E.inBig);
    tw(tl, s.sub, { a: 0 }, { a: 1 }, 1.1, 0.7, E.data);
    if (!o.final) go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur, o.final]);
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: `rgba(11,13,18,${(o.final ? 0.9 : 0.7) * s.bg.a})` }} />
      <div style={center}>
        <div style={{ display: 'flex', gap: 30 }}>
          {letters.map((l, i) => <span key={i} style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 230, letterSpacing: 8, color: '#fff', opacity: s.l[i].a, transform: `translateY(${s.l[i].y}px)`, textShadow: '0 0 60px rgba(215,38,46,0.6), 0 6px 30px rgba(0,0,0,0.6)' }}>{l}</span>)}
        </div>
        <div style={{ marginTop: 6, height: 8, width: 520 * s.bar.w, background: C.senpai }} />
        <div style={{ marginTop: 22, fontFamily: fonts.body, fontWeight: 600, fontSize: 40, letterSpacing: 18, color: C.gold, opacity: s.sub.a, textTransform: 'uppercase', paddingLeft: 18 }}>Celebrity News</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- close: next-video cards and the question ----------------
const NextCards = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`cards-${o.id}`, (tl, s) => {
    s.fade = 1; s.bg = { a: 0 }; s.c = o.cards.map(() => ({ a: 0, y: 90, sc: 0.85 }));
    tw(tl, s.bg, { a: 0 }, { a: 1 }, 0, 0.5, E.data);
    tl.fromTo(s.c, { a: 0, y: 90, sc: 0.85 }, { a: 1, y: 0, sc: 1, duration: 0.6, ease: E.snap, stagger: STAG }, 0.2);
    go(tl, s, { fade: 0 }, Math.max(0, d - 0.5), 0.5, E.out);
  }, [o.dur]);
  const grads = ['linear-gradient(135deg,#1b2a4a,#4a6fa5)', 'linear-gradient(135deg,#2d1b3a,#7b3f8c)', 'linear-gradient(135deg,#3a1b1b,#c0392b)', 'linear-gradient(135deg,#3a2c0c,#d4a017)'];
  return (
    <AbsoluteFill style={{ opacity: s.fade }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.78)', opacity: s.bg.a }} />
      <div style={{ ...center, flexDirection: 'row', gap: 34, padding: '0 70px' }}>
        {o.cards.map((c, i) => (
          <div key={i} style={{ width: 410, opacity: s.c[i].a, transform: `translateY(${s.c[i].y}px) scale(${s.c[i].sc})` }}>
            <div style={{ position: 'relative', height: 230, borderRadius: 14, background: grads[i % 4], border: '2px solid rgba(255,255,255,0.4)', display: 'flex', alignItems: 'center', justifyContent: 'center', boxShadow: '0 20px 60px rgba(0,0,0,0.5)' }}>
              <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 64, color: '#fff', letterSpacing: 3, textShadow: shadow, textTransform: 'uppercase' }}>{c.top}</div>
              <div style={{ position: 'absolute', right: 16, bottom: 14, width: 58, height: 58, borderRadius: 29, background: C.senpai, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <div style={{ borderLeft: '22px solid #fff', borderTop: '14px solid transparent', borderBottom: '14px solid transparent', marginLeft: 6 }} />
              </div>
            </div>
            <div style={{ marginTop: 14, fontFamily: fonts.body, fontWeight: 600, fontSize: 28, color: '#fff', lineHeight: 1.15 }}>{c.text}</div>
          </div>
        ))}
      </div>
    </AbsoluteFill>
  );
};

const Question = ({ o, fonts }) => {
  const d = D(o);
  const s = useTL(`q-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0, y: 40, q: 0, rot: -30 }, { a: 1, y: 0 }, 0, 0.6, E.in);
    tw(tl, s, { q: 0, rot: -30 }, { q: 1, rot: 0 }, 0.5, 1.0, E.bouncy);
    exit(tl, s, { a: 0 }, d, 0.45);
  }, [o.dur]);
  return (
    <AbsoluteFill style={{ opacity: s.a }}>
      <AbsoluteFill style={{ background: 'rgba(11,13,18,0.5)' }} />
      <div style={{ ...center, transform: `translateY(${s.y}px)` }}>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 118, color: '#fff', letterSpacing: 4, textShadow: shadow, textTransform: 'uppercase' }}>Which story next?</div>
        <div style={{ fontFamily: fonts.display, fontWeight: 700, fontSize: 250, lineHeight: 1, color: C.gold, transform: `scale(${s.q}) rotate(${s.rot}deg)` }}>?</div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- VFX ----------------
const Scan = ({ o }) => {
  const d = D(o);
  const s = useTL(`scan-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0 }, { a: 1 }, 0, 0.4, E.data);
    exit(tl, s, { a: 0 }, d, 0.4);
  }, [o.dur]);
  return <AbsoluteFill style={{ opacity: s.a * 0.16, backgroundImage: 'repeating-linear-gradient(0deg, rgba(0,0,0,1) 0px, rgba(0,0,0,1) 1px, rgba(0,0,0,0) 2px, rgba(0,0,0,0) 4px)' }} />;
};

// pattern interrupt: a quick white flash + vignette punch
const Flash = ({ o }) => {
  const d = D(o);
  const s = useTL(`flash-${o.id}`, (tl, s) => {
    tw(tl, s, { a: 0 }, { a: 0.55 }, 0, 0.06, E.inBig);
    go(tl, s, { a: 0 }, 0.06, Math.max(0.2, d - 0.06), E.in);
  }, [o.dur]);
  return <AbsoluteFill style={{ background: '#fff', opacity: s.a, mixBlendMode: 'screen' }} />;
};

const MAP = {
  chapter: ChapterCard, badge: Badge, stamp: Stamp, name: NameLabel, location: LocationTag, push: PushOverlay, slam: Slam, stat: Stat,
  split: Split, weeks: WeeksSplit, timeline: Timeline, quote: Quote, chain: Chain, birds: ThreeBirds, doc: DocReveal, stake: StakeDonut,
  list: SkipList, score: Scoreboard, retention: Retention, line988: Line988, quiet: QuietText, bird: BirdIcon, senpai: SenpaiMark,
  cards: NextCards, question: Question, scan: Scan, flash: Flash,
};

export const Overlay = ({ o, fonts }) => {
  const Comp = MAP[o.kind];
  return Comp ? <Comp o={o} fonts={fonts} /> : null;
};
