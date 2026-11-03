import React from 'react';
import { AbsoluteFill, Easing, Sequence, interpolate, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { loadFont as loadSerif } from '@remotion/google-fonts/PlayfairDisplay';
import { loadFont as loadSans } from '@remotion/google-fonts/Inter';
import { loadFont as loadNews } from '@remotion/google-fonts/OldStandardTT';
import { useGsap } from '../lib/useGsap.js';
import { GFX2, setFonts } from './gfx2.jsx';

// Two families on screen: Playfair Display (display/quotes) + Inter (labels). Old Standard only inside the 1988 newspaper page.
export const { fontFamily: serif } = loadSerif('normal', { weights: ['400', '600', '700'], subsets: ['latin'] });
export const { fontFamily: sans } = loadSans('normal', { weights: ['400', '500', '600'], subsets: ['latin'] });
const { fontFamily: news } = loadNews('normal', { weights: ['400', '700'], subsets: ['latin'] });
setFonts(serif, sans);
export const BG = '#0b0a09';
export const INK = '#f4efe6';
export const GOLD = '#E3B04B';
export const RED = '#E0463A';
export const GREEN = '#5DBB7A';
const ACC = { 7: '#C9C2B6', 8: '#C9C2B6', 9: '#7FB3C4', 10: GOLD };
export const accentFor = (scene) => ACC[scene] || GOLD;
const ease = Easing.inOut(Easing.sin);

// ---------- word-by-word masked type (yPercent 100 -> 0, power3.out; exit power2.in) ----------
// timesF: optional per-word entry frame (synced to VO); otherwise a fixed stagger.
export const Words = ({ words, accentIdx = [], accent = GOLD, size = 80, family = serif, color = INK, durF, enter = 0.1, stagger = 0.08, timesF, maxWidth = 1500, weight = 600, exit = true, align = 'center' }) => {
  const { fps } = useVideoConfig();
  const frame = useCurrentFrame();
  const total = durF / fps;
  const st = useGsap((tl, s) => {
    words.forEach((w, i) => {
      s['w' + i] = { y: 110 };
      const t0 = timesF ? Math.max(0, timesF[i]) / fps : enter + i * stagger;
      tl.fromTo(s['w' + i], { y: 110 }, { y: 0, duration: 0.7, ease: 'power3.out' }, t0);
    });
    if (exit) words.forEach((w, i) => tl.to(s['w' + i], { y: -110, duration: 0.34, ease: 'power2.in' }, Math.max(0.9, total - 0.42) + i * 0.012));
  }, frame / fps, [words.join('|'), total, (timesF || []).join(',')]);
  return (
    <div style={{ display: 'flex', flexWrap: 'wrap', justifyContent: align === 'center' ? 'center' : 'flex-start', columnGap: size * 0.26, maxWidth, fontFamily: family, fontSize: size, fontWeight: weight, lineHeight: 1.14, color }}>
      {words.map((w, i) => (
        <span key={i} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: size * 0.2, marginBottom: -size * 0.2 }}>
          <span style={{ display: 'inline-block', transform: `translateY(${st['w' + i].y}%)`, color: accentIdx.includes(i) ? accent : color }}>{w}</span>
        </span>
      ))}
    </div>
  );
};

// ---------- one warm lens flare on the Plaza dusk shot ----------
export const LensFlare = ({ durF }) => {
  const frame = useCurrentFrame();
  const p = interpolate(frame, [12, Math.min(durF, 66)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
  const a = interpolate(frame, [12, 30, Math.min(durF, 66) - 14, Math.min(durF, 66)], [0, 0.75, 0.55, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const x = 18 + 30 * p, y = 22 + 6 * p;
  return (
    <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: a, pointerEvents: 'none' }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${x}% ${y}%, rgba(255,214,150,0.85) 0%, rgba(255,170,80,0.35) 6%, rgba(255,140,60,0) 22%)` }} />
      <AbsoluteFill style={{ background: `linear-gradient(0deg, rgba(0,0,0,0) ${y - 0.5}%, rgba(255,200,140,0.35) ${y}%, rgba(0,0,0,0) ${y + 0.5}%)` }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${100 - x}% ${100 - y}%, rgba(255,190,120,0.18) 0%, rgba(0,0,0,0) 7%)` }} />
    </AbsoluteFill>
  );
};

// ---------- silhouette (no real face): a standing figure, back-lit, labelled Illustration ----------
export const Silhouette = ({ durF, overlay = false }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [0, 12, durF - 10, durF], [0, 1, 1, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' });
  const drift = interpolate(frame, [0, durF], [0, -24], { extrapolateRight: 'clamp' });
  return (
    <AbsoluteFill style={{ opacity: a, pointerEvents: 'none' }}>
      {!overlay && <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 62% 40%, rgba(255,196,120,0.38) 0%, rgba(40,28,18,0.9) 45%, #0b0a09 80%)' }} />}
      <svg viewBox="0 0 200 400" style={{ position: 'absolute', height: overlay ? 720 : 820, right: overlay ? 260 : 520 + drift, bottom: 0, filter: 'blur(1.2px)', opacity: overlay ? 0.92 : 1 }}>
        <path fill="#070605" d="M100 30c16 0 27 13 27 29s-11 31-27 31-27-15-27-31 11-29 27-29zM62 104c10-8 24-11 38-11s28 3 38 11c13 10 19 30 21 52l7 92c1 10-6 16-14 16-6 0-10-4-11-10l-6-74-4 0 5 190c0 9-7 16-16 16s-15-6-16-15l-6-148h-6l-6 148c-1 9-7 15-16 15s-16-7-16-16l5-190-4 0-6 74c-1 6-5 10-11 10-8 0-15-6-14-16l7-92c2-22 8-42 21-52z" />
      </svg>
    </AbsoluteFill>
  );
};

// ---------- the 1988 "Mona Lisa" full-page ad (recreated, not a scan) ----------
// One page, one camera. Each slot that shows the ad shares the same page and camera clock (global frames),
// so cuts between ad slots hand off cleanly. Words land 2 f before they are heard.
const PAGE_W = 1500, PAGE_H = 2100;
const LINE_Y = [700, 880, 1080, 1480, 1650];  // centre y of each quote line on the page
const LINE_SIZE = [84, 84, 132, 70, 70];
// camera windows (page y at frame centre) chosen so no line is ever cut by the frame edge at scale 1.45
const CAM = [890, 890, 890, 1565, 1565];
export const AdPage = ({ s, ad, mode = 'live' }) => {
  const frame = useCurrentFrame();
  const g = s.startF + frame;                              // global frame
  const firsts = ad.map((ln) => (ln.length ? ln[0].f : 1e9));
  let camY = 400, sc = 1.32;
  if (mode === 'live') {
    // before the quote: a slow designed push into the title ("took out a full-page ad")
    sc = 1.32 + 0.3 * interpolate(g, [firsts[0] - 110, firsts[0] - 8], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: ease });
    let prev = 400;
    firsts.forEach((f0, i) => {
      if (CAM[i] === prev) return;
      // line 4 follows a cut away to footage: move while the ad is off screen, so it is already framed when we cut back
      const win = i === 3 ? [f0 - 34, f0 - 8] : [f0 - 8, f0 + 14];
      const u = interpolate(g, win, [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.exp) });
      camY += (CAM[i] - prev) * u; if (i === 0) sc += (1.45 - 1.62) * u; prev = CAM[i];
    });
  } else { camY = 1040; sc = 1.3; }
  // page arrives: slides up from below and settles (document reveal), only in the ad_page slot
  const enter = s.kind === 'ad_page' ? interpolate(frame, [0, 20], [0.55, 0], { extrapolateRight: 'clamp', easing: Easing.out(Easing.exp) }) : 0;
  const push = 1 + 0.025 * interpolate(frame, [0, s.durF], [0, 1], { extrapolateRight: 'clamp', easing: ease });
  const visible = (f) => mode !== 'live' || g >= f - 2;
  const wordY = (f) => (mode !== 'live' ? 0 : interpolate(g, [f - 2, f + 9], [110, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp', easing: Easing.out(Easing.cubic) }));
  const dark = mode === 'dark';
  return (
    <AbsoluteFill style={{ backgroundColor: '#100d0a', overflow: 'hidden', filter: dark ? 'brightness(0.55) contrast(1.15) saturate(0.6)' : undefined }}>
      <div style={{ position: 'absolute', left: '50%', top: '50%', width: PAGE_W, height: PAGE_H,
        transform: `translate(-50%, -50%) scale(${sc * push}) translate(0px, ${PAGE_H / 2 - camY + enter * 1400}px) rotate(-0.6deg)`,
        background: '#ebe1cb', boxShadow: '0 40px 140px rgba(0,0,0,0.75)' }}>
        <div style={{ position: 'absolute', inset: 0, backgroundImage: `url(${staticFile('grain.png')})`, opacity: 0.35, mixBlendMode: 'multiply' }} />
        <div style={{ position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 40%, rgba(255,250,235,0.0) 40%, rgba(120,95,55,0.28) 100%)' }} />
        {/* page furniture: rules and folio, like a 1988 broadsheet page */}
        <div style={{ position: 'absolute', left: 90, right: 90, top: 120, borderTop: '6px solid #2a241c', borderBottom: '1.5px solid #2a241c', height: 10 }} />
        <div style={{ position: 'absolute', left: 90, right: 90, top: 150, display: 'flex', justifyContent: 'space-between', fontFamily: news, fontSize: 30, color: '#3a3226' }}>
          <span>New York, 1988</span><span style={{ letterSpacing: 2 }}>ADVERTISEMENT</span><span>Page A17</span>
        </div>
        <div style={{ position: 'absolute', left: 90, right: 90, top: 330, textAlign: 'center', fontFamily: news, fontWeight: 700, fontSize: 118, color: '#1d1913' }}>The Plaza</div>
        <div style={{ position: 'absolute', left: 560, right: 560, top: 500, borderTop: '2px solid #2a241c' }} />
        {ad.map((ln, i) => (
          <div key={i} style={{ position: 'absolute', left: 110, right: 110, top: LINE_Y[i] - LINE_SIZE[i] * 0.62, display: 'flex', justifyContent: 'center', flexWrap: 'wrap', columnGap: LINE_SIZE[i] * 0.26,
            fontFamily: news, fontStyle: i === 2 ? 'normal' : 'italic', fontWeight: i === 2 ? 700 : 400, fontSize: LINE_SIZE[i], lineHeight: 1.15, color: i === 2 ? '#8a6418' : '#1d1913' }}>
            {ln.map((w, k) => (
              <span key={k} style={{ display: 'inline-block', overflow: 'hidden', paddingBottom: 14, marginBottom: -14 }}>
                <span style={{ display: 'inline-block', transform: `translateY(${wordY(w.f)}%)`, opacity: visible(w.f) ? 1 : 0 }}>{(k === 0 ? '“' : '') + w.w + (k === ln.length - 1 ? '”' : '')}</span>
              </span>
            ))}
          </div>
        ))}
        <div style={{ position: 'absolute', left: 110, right: 110, top: 1800, textAlign: 'right', fontFamily: news, fontStyle: 'italic', fontSize: 40, color: '#3a3226', opacity: visible(firsts[0]) ? 1 : 0 }}>Donald J. Trump, 1988</div>
        <div style={{ position: 'absolute', left: 90, right: 90, top: 1950, borderTop: '1.5px solid #2a241c' }} />
      </div>
      <div style={{ position: 'absolute', right: 96, bottom: 60, fontFamily: sans, fontStyle: 'italic', fontSize: 22, color: '#2a241c', opacity: 0.8 }}>Recreation</div>
    </AbsoluteFill>
  );
};

// ---------- placeholder for graphics not built yet (never shipped: the full render waits for these) ----------
const Pending = ({ s }) => (
  <AbsoluteFill style={{ backgroundColor: BG, justifyContent: 'center', alignItems: 'center' }}>
    <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 45%, rgba(90,70,40,0.25) 0%, rgba(11,10,9,0) 62%)' }} />
    <Words words={(s.see || s.kind).replace(/['"]/g, '').split(/\s+/).slice(0, 14)} size={60} family={serif} durF={s.durF} />
  </AbsoluteFill>
);

// a merged graphic with sub-states renders each state in its own window (local frames + its own words)
export const Gfx = ({ s, ad }) => {
  const k = s.kind;
  const st = s.states || [];
  if (st.length > 1 && !/^ad_/.test(k) && k !== 'map_sg') {
    return (
      <AbsoluteFill>
        {st.map(([f0, kind], i) => {
          const f1 = i + 1 < st.length ? st[i + 1][0] : s.durF;
          const sub = { ...s, kind, states: [], durF: f1 - f0, words: s.words.map((w) => ({ ...w, f: w.f - f0 })) };
          return <Sequence key={i} from={f0} durationInFrames={Math.max(1, f1 - f0)} layout="none"><AbsoluteFill><GfxOne s={sub} ad={ad} /></AbsoluteFill></Sequence>;
        })}
      </AbsoluteFill>
    );
  }
  return <GfxOne s={s} ad={ad} />;
};
const GfxOne = ({ s, ad }) => {
  const k = s.kind;
  if (k === 'ad_page' || /^ad_quote/.test(k)) return <AdPage s={s} ad={ad} />;
  if (k === 'ad_callback' || k === 'ad_callback_final') return <AdPage s={s} ad={ad} mode="static" />;
  if (k === 'ad_callback_dark') return <AdPage s={s} ad={ad} mode="dark" />;
  if (k === 'silhouette') return <Silhouette durF={s.durF} />;
  if (GFX2[k]) return GFX2[k](s);
  return <Pending s={s} />;
};
