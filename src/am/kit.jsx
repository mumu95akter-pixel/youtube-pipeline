// Allison Mack ("A Slave As Well As A Master") - shared look.
// Brief: one clean sans (Inter), white on dark with a thin accent line, quotes in a serif italic with the source underneath.
// B6 GSAP easing; B7 no live blur / particles / SVG filters (grain + vignette only in the final ffmpeg pass).
import React, { useMemo } from 'react';
import { AbsoluteFill, Easing, interpolate, useCurrentFrame, useVideoConfig } from 'remotion';
import { gsap } from 'gsap';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { loadFont as loadSerif } from '@remotion/google-fonts/SourceSerif4';
import { loadFont as loadMono } from '@remotion/google-fonts/IBMPlexMono';

export const { fontFamily: sans } = loadSans('normal', { weights: ['400', '500', '600', '700', '800'], subsets: ['latin'] });
export const { fontFamily: serif } = loadSerif('italic', { weights: ['400', '600'], subsets: ['latin'] });
loadSerif('normal', { weights: ['600'], subsets: ['latin'] });  // upright serif for the headline card
export const { fontFamily: mono } = loadMono('normal', { weights: ['400', '500'], subsets: ['latin'] });

export const BG = '#0b0c0f';
export const INK = '#F3F1EC';
export const MUTE = '#8f939b';
export const ACC = '#B8433A';      // thin accent line / accent words (muted red)
export const LINE = 'rgba(243,241,236,0.14)';

export const p3 = Easing.out(Easing.cubic);        // power3.out (entries)
export const expo = Easing.out(Easing.exp);        // expo.out
export const p2in = Easing.in(Easing.quad);        // power2.in (exits)
export const back = Easing.out(Easing.back(1.4));  // back.out (numbers only)
export const sine = Easing.inOut(Easing.sin);      // sine.inOut (data, drift)
export const clamp = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
export const prog = (f, a, b, ease = sine) => interpolate(f, [a, Math.max(a + 1, b)], [0, 1], { ...clamp, easing: ease });
// block envelope: power3.out in, power2.in out
export const env = (f, durF, inF = 12, outF = 9) => Math.min(prog(f, 0, inF, p3), 1 - prog(f, durF - outF, durF, p2in));
export const maskY = (f, durF, a = 2, b = 16) => interpolate(f, [a, b], [105, 0], { ...clamp, easing: p3 }) + interpolate(f, [durF - 9, durF], [0, -105], { ...clamp, easing: p2in });

// GSAP timeline, paused and seeked to the current frame (deterministic per frame)
export const useTl = (build, deps = []) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const anim = useMemo(() => { const state = {}; const tl = gsap.timeline({ paused: true, defaults: { lazy: false } }); build(tl, state); return { tl, state }; }, deps); // eslint-disable-line react-hooks/exhaustive-deps
  anim.tl.seek(Math.max(0, f / fps), true);
  return anim.state;
};

// dark ground with a slow travelling light: a settled card never repeats a frame (QC freezedetect)
export const Ground = ({ durF, children }) => {
  const f = useCurrentFrame(); const p = prog(f, 0, Math.max(1, durF), (x) => x);
  const x = 28 + 44 * p, y = 42 + 10 * Math.sin(p * Math.PI);
  return <AbsoluteFill style={{ background: `radial-gradient(ellipse 62% 72% at ${x}% ${y}%, #1b1d23 0%, #0e0f13 55%, #060709 100%)` }}>{children}</AbsoluteFill>;
};
export const Drift = ({ durF, children, amt = 0.03 }) => {
  const f = useCurrentFrame(); return <AbsoluteFill style={{ transform: `scale(${1 + amt * prog(f, 0, Math.max(1, durF), (x) => x)})` }}>{children}</AbsoluteFill>;
};
export const Center = ({ children, style }) => <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...style }}>{children}</AbsoluteFill>;
export const Rule = ({ w, color = ACC, h = 2, style }) => <div style={{ height: h, width: w, background: color, ...style }} />;
export const Label = ({ children, color = MUTE, size = 26, style }) => <div style={{ fontFamily: mono, fontSize: size, letterSpacing: size * 0.18, color, textTransform: 'uppercase', ...style }}>{children}</div>;

// *accent* markup -> spans
export const Acc = ({ text, color = ACC }) => text.split(/(\*[^*]+\*)/).map((s, i) => s.startsWith('*') ? <span key={i} style={{ color }}>{s.slice(1, -1)}</span> : <span key={i}>{s}</span>);

// word-by-word masked reveal (power3.out, stagger 0.07 s) synced to spoken frames when the word is heard; exit power2.in
const nrm = (w) => w.toLowerCase().normalize('NFKD').replace(/[^a-z0-9$%]/g, '');
export const syncTimes = (text, spoken) => {
  const toks = text.replace(/\|/g, ' ').split(/\s+/).filter(Boolean); const out = []; let j = 0;
  toks.forEach((w) => {
    const k = (spoken || []).findIndex((x, i) => i >= j && nrm(x.w) && nrm(x.w) === nrm(w.replace(/\*/g, '')));
    if (k >= 0) { out.push(Math.max(0, spoken[k].f - 3)); j = k + 1; } else out.push(out.length ? out[out.length - 1] + 2 : 3);
  });
  return out;
};
export const Words = ({ text, size = 96, family = sans, color = INK, accent = ACC, durF, timesF, stagger = 0.07, weight = 700, maxWidth = 1560, italic = false, align = 'center' }) => {
  const { fps } = useVideoConfig(); const total = durF / fps;
  const lines = text.split('|'); const toks = [];
  lines.forEach((ln, li) => ln.split(/\s+/).filter(Boolean).forEach((w) => toks.push({ w, li })));
  let on = false; toks.forEach((x) => { const st = x.w.startsWith('*'); const en = x.w.endsWith('*'); if (st) on = true; x.acc = on; x.w = x.w.replace(/\*/g, ''); if (en) on = false; });
  const st = useTl((tl, s) => {
    toks.forEach((x, i) => {
      s['w' + i] = { y: 110 };
      const t0 = timesF && timesF[i] != null ? timesF[i] / fps : 0.08 + i * stagger;
      tl.fromTo(s['w' + i], { y: 110 }, { y: 0, duration: 0.5, ease: 'power3.out' }, Math.min(t0, Math.max(0, total - 0.9)));
    });
    toks.forEach((x, i) => tl.to(s['w' + i], { y: -110, duration: 0.28, ease: 'power2.in' }, Math.max(0.6, total - 0.32) + i * 0.006));
  }, [text, total, (timesF || []).join(',')]);
  return (
    <div style={{ display: 'flex', flexDirection: 'column', alignItems: align === 'center' ? 'center' : 'flex-start', maxWidth }}>
      {lines.map((ln, li) => (
        <div key={li} style={{ display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : 'flex-start', columnGap: size * 0.26, fontFamily: family, fontStyle: italic ? 'italic' : 'normal', fontSize: size, fontWeight: weight, lineHeight: 1.14, color }}>
          {toks.map((x, i) => (x.li !== li ? null : (
            <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: size * 0.18, marginBottom: -size * 0.18 }}>
              <span style={{ display: 'inline-block', transform: `translateY(${st['w' + i].y}%)`, color: x.acc ? accent : color }}>{x.w}</span>
            </span>)))}
        </div>))}
    </div>);
};
