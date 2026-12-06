// Warren Buffett ($157B / 99%) - shared look. Navy ground, off-white ink, gold money, muted teal "given away",
// red-amber only for "0" and "not yet". R9: no particles, no blur, no SVG filters, no live shadows on big layers.
import React, { useMemo } from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { gsap } from 'gsap';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { loadFont as loadSerif } from '@remotion/google-fonts/SourceSerif4';
import { loadFont as loadMono } from '@remotion/google-fonts/IBMPlexMono';

export const { fontFamily: sans } = loadSans('normal', { weights: ['400', '500', '600', '700', '800'], subsets: ['latin'] });
export const { fontFamily: serif } = loadSerif('normal', { weights: ['400', '600', '700'], subsets: ['latin'] });
export const { fontFamily: mono } = loadMono('normal', { weights: ['400', '500', '600'], subsets: ['latin'] });

export const NAVY = '#0a1424';
export const INK = '#F2EDE4';
export const MUTE = '#8d96a6';
export const GOLD = '#D4AE5C';
export const TEAL = '#6FA9A2';
export const AMBER = '#E0703A';
export const LINE = 'rgba(242,237,228,0.16)';
export const PAPER = '#EFE9DC';
export const PAPER_INK = '#1d1b18';

// GSAP-named eases as Remotion easings (no linear anywhere)
export const p3 = Easing.out(Easing.cubic);            // power3.out-ish (entries)
export const expo = Easing.out(Easing.exp);            // expo.out (entries)
export const p2in = Easing.in(Easing.quad);            // power2.in (exits)
export const back = Easing.out(Easing.back(1.7));      // back.out(1.7) (money figures, cards)
export const sine = Easing.inOut(Easing.sin);          // sine.inOut (data)
export const expoIO = Easing.inOut(Easing.exp);        // expo.inOut (Hook counter, final card only)
export const elastic = Easing.elastic(1.1);            // coin drops only
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
export const prog = (f, a, b, ease = sine) => interpolate(f, [a, Math.max(a + 1, b)], [0, 1], { ...clamp, easing: ease });
// block envelope: power3.out in, power2.in out
export const env = (f, durF, inF = 14, outF = 10) => Math.min(prog(f, 0, inF, p3), 1 - prog(f, durF - outF, durF, p2in));
export const maskY = (f, durF, a = 2, b = 18) => interpolate(f, [a, b], [105, 0], { ...clamp, easing: p3 }) + interpolate(f, [durF - 10, durF], [0, -105], { ...clamp, easing: p2in });

// GSAP timeline, paused, seeked to the frame; registered on window.__timelines (data-composition-id)
export const useTl = (id, build, deps = []) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const anim = useMemo(() => {
    const state = {}; const tl = gsap.timeline({ paused: true, defaults: { lazy: false } }); build(tl, state);
    if (typeof window !== 'undefined') { window.__timelines = window.__timelines || {}; window.__timelines[id] = tl; }
    return { tl, state };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, deps);
  anim.tl.seek(Math.max(0, f / fps), true);
  return { ...anim.state };
};

// navy ground with a slow travelling light: a settled graphic never repeats a frame (no particles)
export const Ground = ({ durF, children, tone = 'navy' }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, durF, (x) => x);
  const x = 30 + 40 * p, y = 40 + 8 * Math.sin(p * Math.PI);
  const c = { navy: ['#16263f', '#0a1424', '#050a13'], cold: ['#132a40', '#08131f', '#03080e'], warm: ['#2b2216', '#120e09', '#070504'], dark: ['#151a22', '#07090c', '#020304'] }[tone];
  return <AbsoluteFill data-composition-id="wb" style={{ background: `radial-gradient(ellipse 65% 75% at ${x}% ${y}%, ${c[0]} 0%, ${c[1]} 58%, ${c[2]} 100%)` }}>{children}</AbsoluteFill>;
};
export const Drift = ({ durF, children, amt = 0.035 }) => {
  const f = useCurrentFrame(); return <AbsoluteFill style={{ transform: `scale(${1 + amt * prog(f, 0, durF, (x) => x)})` }}>{children}</AbsoluteFill>;
};
export const Center = ({ children, style }) => <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...style }}>{children}</AbsoluteFill>;
export const Rule = ({ w, color = GOLD, h = 2, style }) => <div style={{ height: h, width: w, background: color, ...style }} />;

// money formatting for count-ups: value in units, keeps the target's decimals and commas
export const money = (v, target) => {
  const dec = (String(target).split('.')[1] || '').length;
  return v.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec });
};
// word-by-word masked reveal (power3.out, stagger 0.08), synced to spoken frames when given; exit power2.in
const nrm = (w) => w.toLowerCase().normalize('NFKD').replace(/[^a-z0-9%]/g, '');
export const syncTimes = (text, spoken) => {
  const toks = text.replace(/\|/g, ' ').split(/\s+/).filter(Boolean); const out = []; let j = 0;
  toks.forEach((w) => {
    const k = (spoken || []).findIndex((x, i) => i >= j && nrm(x.w) === nrm(w.replace(/\*/g, '')));
    if (k >= 0) { out.push(spoken[k].f - 2); j = k + 1; } else out.push(out.length ? out[out.length - 1] + 3 : 4);
  });
  return out;
};
export const Words = ({ text, size = 96, family = sans, color = INK, accent = GOLD, durF, timesF, stagger = 0.08, enter = 0.1, weight = 700, maxWidth = 1560, exit = true, id = 'words' }) => {
  const { fps } = useVideoConfig(); const total = durF / fps;
  const lines = text.split('|'); const toks = [];
  lines.forEach((ln, li) => ln.split(/\s+/).filter(Boolean).forEach((w) => toks.push({ w, li })));
  let on = false; toks.forEach((x) => { const st = x.w.startsWith('*'); const en = x.w.endsWith('*'); if (st) on = true; x.acc = on; x.w = x.w.replace(/\*/g, ''); if (en) on = false; });
  const st = useTl(id, (tl, s) => {
    toks.forEach((x, i) => {
      s['w' + i] = { y: 110 };
      const t0 = timesF && timesF[i] != null ? Math.max(0, timesF[i]) / fps : enter + i * stagger;
      tl.fromTo(s['w' + i], { y: 110 }, { y: 0, duration: 0.55, ease: 'power3.out' }, t0);
    });
    if (exit) toks.forEach((x, i) => tl.to(s['w' + i], { y: -110, duration: 0.3, ease: 'power2.in' }, Math.max(0.9, total - 0.36) + i * 0.008));
  }, [text, total, (timesF || []).join(',')]);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', maxWidth }}>
      {lines.map((ln, li) => (
        <div key={li} style={{ display: 'flex', flexWrap: 'wrap', justifyContent: 'center', columnGap: size * 0.26, fontFamily: family, fontSize: size, fontWeight: weight, lineHeight: 1.12, color }}>
          {toks.map((x, i) => (x.li !== li ? null : (
            <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: size * 0.16, marginBottom: -size * 0.16 }}>
              <span style={{ display: 'inline-block', transform: `translateY(${st['w' + i].y}%)`, color: x.acc ? accent : color }}>{x.w}</span>
            </span>)))}
        </div>))}
    </div>);
};
// recreated paper document (no outlet branding imitation: plain paper, outlet named in a mono label)
export const Paper = ({ children, style = {} }) => (
  <div style={{ position: 'relative', background: `linear-gradient(180deg, #F4EFE4 0%, ${PAPER} 65%, #E3DCCD 100%)`, color: PAPER_INK, border: '1px solid #cfc6b4', ...style }}>
    <div style={{ position: 'absolute', inset: 0, background: 'repeating-linear-gradient(0deg, rgba(0,0,0,0.018) 0 1px, rgba(0,0,0,0) 1px 3px)' }} />
    {children}
  </div>);
