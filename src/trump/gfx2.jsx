import React from 'react';
import { AbsoluteFill, Easing, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import geo from './geo.json';

// Shared look: Playfair (display) + Inter (labels); one accent per scene; grounds are lit surfaces, never flat swatches.
export const C = { bg: '#0b0a09', ink: '#f4efe6', dim: 'rgba(244,239,230,0.55)', gold: '#E3B04B', red: '#E0463A', green: '#5DBB7A', paper: '#ebe1cb', paperInk: '#1d1913' };
export const E = {
  p3o: Easing.out(Easing.poly(4)),       // power3.out
  expo: Easing.out(Easing.exp),          // expo.out
  p2i: Easing.in(Easing.cubic),          // power2.in
  sio: Easing.inOut(Easing.sin),         // sine.inOut
  back: Easing.out(Easing.back(1.7)),    // back.out(1.7): only 03 stamp, 05 tower, 09 pins
};
const cl = { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' };
export const tw = (f, f0, dur, a, b, ease = E.p3o) => interpolate(f, [f0, f0 + Math.max(1, dur)], [a, b], { ...cl, easing: ease });
const nrm = (w) => (w || '').toLowerCase().normalize('NFKD').replace(/[^a-z0-9]/g, '');
// relative frame a word is spoken in this slot (2 f early); fallback if not found
export const wf = (s, token, fb = 6, nth = 0) => {
  const hits = (s.words || []).filter((w) => nrm(w.w).startsWith(nrm(token)));
  return hits.length > nth ? Math.max(0, hits[nth].f - 2) : fb;
};
const fmt = (n, dec = 0) => (dec ? n.toFixed(dec) : Math.round(n).toString()).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
const FS = { serif: 'Playfair Display', sans: 'Inter' };
export const setFonts = (serif, sans) => { FS.serif = serif; FS.sans = sans; };

// ---------- grounds ----------
const TONE = { warm: 'rgba(120,92,52,0.32)', dark: 'rgba(110,34,28,0.30)', teal: 'rgba(40,96,110,0.30)', gold: 'rgba(170,120,40,0.34)', paper: null };
export const toneFor = (scene) => (scene === 7 || scene === 8 ? 'dark' : scene === 9 || scene === 10 ? 'teal' : scene === 5 || scene === 6 ? 'gold' : 'warm');
export const Ground = ({ tone = 'warm', durF = 90 }) => {
  const f = useCurrentFrame();
  const x = 50 + 10 * Math.sin(f / 26), y = 44 + 6 * Math.cos(f / 34);   // light keeps drifting during holds
  if (tone === 'paper') return (
    <AbsoluteFill style={{ backgroundColor: C.paper }}>
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, opacity: 0.4, mixBlendMode: 'multiply' }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${x}% ${y}%, rgba(255,250,235,0.0) 35%, rgba(110,85,50,0.35) 100%)` }} />
    </AbsoluteFill>
  );
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at ${x}% ${y}%, ${TONE[tone] || TONE.warm} 0%, rgba(11,10,9,0) 62%)` }} />
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, opacity: 0.08, mixBlendMode: 'overlay' }} />
    </AbsoluteFill>
  );
};

// masked rise: enters at `at` (frames), optional exit at `out`
export const Rise = ({ at = 0, out = null, children, style }) => {
  const f = useCurrentFrame();
  let y = tw(f, at, 18, 110, 0, E.p3o);
  if (out != null) y = f < out ? y : tw(f, out, 10, 0, -110, E.p2i);
  return (
    <div style={{ overflow: 'hidden', paddingBottom: '0.16em', marginBottom: '-0.16em', ...style }}>
      <div style={{ transform: `translateY(${y}%)` }}>{children}</div>
    </div>
  );
};
// count-up number (sine.inOut)
export const Count = ({ at = 0, dur = 40, from = 0, to, prefix = '', suffix = '', dec = 0 }) => {
  const f = useCurrentFrame();
  return <span style={{ fontVariantNumeric: 'tabular-nums' }}>{prefix}{fmt(tw(f, at, dur, from, to, E.sio), dec)}{suffix}</span>;
};
const T = ({ size = 80, color = C.ink, serif = true, weight, italic, children, style }) => (
  <div style={{ fontFamily: serif ? FS.serif : FS.sans, fontSize: size, fontWeight: weight || (serif ? 700 : 500), fontStyle: italic ? 'italic' : 'normal', color, lineHeight: 1.08, textAlign: 'center', ...style }}>{children}</div>
);
const Center = ({ children, gap = 18, style }) => (
  <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', ...style }}><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center', gap }}>{children}</div></AbsoluteFill>
);
const Push = ({ durF, amt = 0.04, children }) => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ transform: `scale(${1 + amt * tw(f, 0, durF, 0, 1, E.sio)})` }}>{children}</AbsoluteFill>;
};
const Strike = ({ at, color = C.red, w = '100%' }) => {
  const f = useCurrentFrame();
  return <div style={{ position: 'absolute', left: 0, top: '52%', height: 6, width: w, background: color, transformOrigin: 'left', transform: `scaleX(${tw(f, at, 12, 0, 1, E.expo)})` }} />;
};
const Label = ({ children, at = 0 }) => (
  <AbsoluteFill style={{ pointerEvents: 'none' }}>
    <div style={{ position: 'absolute', right: 96, bottom: 60, fontFamily: FS.sans, fontStyle: 'italic', fontSize: 22, color: C.ink, opacity: 0.75 }}>{children}</div>
  </AbsoluteFill>
);

// ---------- figure: a number or statement paced to the voice ----------
const Figure = ({ s, tone, lines }) => (
  <AbsoluteFill>
    <Ground tone={tone || toneFor(s.scene)} durF={s.durF} />
    <Push durF={s.durF}>
      <Center gap={14}>{lines.map((l, i) => <Rise key={i} at={l.at} out={l.out}><T size={l.size || 80} color={l.color} serif={l.serif !== false} italic={l.italic} weight={l.weight}>{l.el || l.t}</T></Rise>)}</Center>
    </Push>
  </AbsoluteFill>
);

// ---------- newspaper clipping (recreated) ----------
const Headline = ({ s, kicker, head, sub, slam = true }) => {
  const f = useCurrentFrame();
  const sc = slam ? tw(f, 0, 8, 1.35, 1, E.p3o) : 1;
  const rot = slam ? tw(f, 0, 8, -6, -1.5, E.p3o) : -1.2;
  const drift = tw(f, 8, s.durF, 0, 1, E.sio);
  return (
    <AbsoluteFill>
      <Ground tone={toneFor(s.scene)} durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ width: 1500, padding: '56px 80px 64px', background: C.paper, boxShadow: '0 50px 120px rgba(0,0,0,0.7)', transform: `scale(${sc * (1 + 0.04 * drift)}) rotate(${rot}deg)`, position: 'relative', overflow: 'hidden' }}>
          <div style={{ position: 'absolute', inset: 0, backgroundImage: `url(${staticFile('grain.png')})`, opacity: 0.4, mixBlendMode: 'multiply' }} />
          <div style={{ borderTop: '5px solid #2a241c', borderBottom: '1.5px solid #2a241c', height: 8, marginBottom: 22 }} />
          <div style={{ fontFamily: 'Old Standard TT', fontSize: 30, color: '#3a3226', letterSpacing: 1, marginBottom: 18 }}>{kicker}</div>
          <div style={{ fontFamily: 'Old Standard TT', fontWeight: 700, fontSize: 96, lineHeight: 1.02, color: C.paperInk }}>{head}</div>
          {sub && <div style={{ fontFamily: 'Old Standard TT', fontStyle: 'italic', fontSize: 40, color: '#3a3226', marginTop: 24 }}>{sub}</div>}
          <div style={{ marginTop: 28, display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 22 }}>
            {[0, 1, 2, 3].map((c) => <div key={c} style={{ borderTop: '1px solid #8a7d66', height: 60, opacity: 0.6 }} />)}
          </div>
        </div>
      </AbsoluteFill>
      <Label>Recreation</Label>
    </AbsoluteFill>
  );
};

// ---------- logo card (logo set on warm paper; arrives decelerating from oversize) ----------
const LogoCard = ({ s, file, caption, capAt }) => {
  const f = useCurrentFrame();
  const sc = tw(f, 0, 16, 1.6, 1, E.expo) * (1 + 0.03 * tw(f, 16, s.durF, 0, 1, E.sio));
  return (
    <AbsoluteFill>
      <Ground tone="paper" durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <Img src={staticFile(file)} style={{ height: 380, width: 'auto', mixBlendMode: 'multiply', transform: `scale(${sc})`, opacity: tw(f, 0, 6, 0, 1) }} />
      </AbsoluteFill>
      {caption && <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 150 }}><Rise at={capAt}><T size={46} color={C.paperInk} serif={false} weight={500}>{caption}</T></Rise></AbsoluteFill>}
    </AbsoluteFill>
  );
};

// ---------- bars (loan / guarantee) ----------
const BAR_W = 1400;
const Bars = ({ s, mode }) => {
  const f = useCurrentFrame();
  const a0 = wf(s, 'four', 4), a1 = wf(s, 'more', 50), a2 = wf(s, 'extra', 120), g0 = wf(s, 'personally', 30), g1 = wf(s, 'trump', 70);
  const loanW = BAR_W, priceW = BAR_W * 407 / 425, guarW = BAR_W * 125 / 425;
  const loan = mode === 'loan' ? tw(f, a0, 30, 0, 1, E.expo) : 1;
  const price = mode === 'loan' ? tw(f, a1, 24, 0, 1, E.expo) : 0;
  const ext = mode === 'loan' ? tw(f, a2, 14, 0, 1) : 0;
  const gStart = mode === 'guar' ? g0 : mode === 'red' ? 8 : -1;
  const g = gStart < 0 ? 0 : tw(f, gStart, 26, 0, 1, E.expo);
  const gCol = mode === 'red' ? C.red : C.gold;
  return (
    <AbsoluteFill>
      <Ground tone={toneFor(s.scene)} durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ width: BAR_W, position: 'relative' }}>
          <Rise at={mode === 'loan' ? a0 : 0}><T size={64} style={{ textAlign: 'left', marginBottom: 18 }}>$425M <span style={{ fontFamily: FS.sans, fontWeight: 500, fontSize: 36, color: C.dim }}>loan from the banks</span></T></Rise>
          <div style={{ height: 70, width: loanW * loan, background: 'rgba(244,239,230,0.85)', position: 'relative' }}>
            <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: guarW * g, background: gCol }} />
            <div style={{ position: 'absolute', left: priceW, top: 0, bottom: 0, width: loanW - priceW, background: C.gold, opacity: ext }} />
          </div>
          {mode === 'loan' && (
            <div style={{ marginTop: 26 }}>
              <div style={{ height: 34, width: priceW * price, background: 'rgba(244,239,230,0.35)' }} />
              <Rise at={a1}><T size={34} serif={false} color={C.dim} style={{ textAlign: 'left', marginTop: 12 }}>$407M price of the Plaza</T></Rise>
              <div style={{ position: 'absolute', left: priceW - 40, top: 30, opacity: ext }}><T size={30} serif={false} color={C.gold}>renovations</T></div>
            </div>
          )}
          {mode !== 'loan' && (
            <div style={{ marginTop: 28 }}>
              <Rise at={mode === 'guar' ? g0 : 8}><T size={56} color={gCol} style={{ textAlign: 'left' }}>$125M personally guaranteed</T></Rise>
              <Rise at={mode === 'guar' ? g1 : wf(s, 'signed', 60)}><T size={40} serif={false} color={C.ink} style={{ textAlign: 'left', marginTop: 10 }}>{mode === 'red' ? 'His own name under the loan' : 'by Donald Trump'}</T></Rise>
            </div>
          )}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- 800 rooms ----------
const COLS = 40, ROWS = 20;
const rnd = (i) => { const x = Math.sin(i * 12.9898) * 43758.5453; return x - Math.floor(x); };
const RoomGrid = ({ s, phase }) => {
  const f = useCurrentFrame();
  const a = wf(s, 'fill', 6), r8 = wf(s, 'eight', 30);
  const lit = (i) => (phase === 'grid' ? f >= a + rnd(i) * Math.max(10, s.durF - a - 14) : true);
  const n365 = wf(s, 'night', 8), n500 = wf(s, 'five', 60);
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', opacity: phase === 'grid' ? 1 : 0.28, transform: `translateY(${phase === 'grid' ? 0 : -60}px)` }}>
        <div style={{ display: 'grid', gridTemplateColumns: `repeat(${COLS}, 26px)`, gap: 8 }}>
          {Array.from({ length: COLS * ROWS }).map((_, i) => <div key={i} style={{ width: 26, height: 30, background: lit(i) ? C.gold : 'rgba(244,239,230,0.10)', boxShadow: lit(i) ? '0 0 10px rgba(227,176,75,0.55)' : 'none' }} />)}
        </div>
      </AbsoluteFill>
      {phase === 'grid' && <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 70 }}><Rise at={r8}><T size={58}>~800 rooms</T></Rise></AbsoluteFill>}
      {phase === 'eq' && (
        <Center gap={8}>
          <Rise at={0}><T size={84}>800 rooms</T></Rise>
          <Rise at={n365}><T size={84}><span style={{ color: C.dim }}>×</span> 365 nights</T></Rise>
          <Rise at={n500}><T size={84} color={C.gold}><span style={{ color: C.dim }}>×</span> $500 a night</T></Rise>
        </Center>
      )}
    </AbsoluteFill>
  );
};
const Meter = ({ s, pct, label, at, punch }) => {
  const f = useCurrentFrame();
  const a = at != null ? at : 4;
  const w = tw(f, a, punch ? 14 : 30, 0, pct / 100, E.expo);
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <Center gap={30}>
        <Rise at={a}><T size={punch ? 220 : 170} color={punch ? C.gold : C.ink}><Count at={a} dur={punch ? 14 : 30} to={pct} suffix="%" /></T></Rise>
        <div style={{ width: 1300, height: 46, background: 'rgba(244,239,230,0.12)', position: 'relative' }}>
          <div style={{ position: 'absolute', left: 0, top: 0, bottom: 0, width: `${w * 100}%`, background: punch ? C.gold : 'rgba(244,239,230,0.75)' }} />
        </div>
        <Rise at={a + 6}><T size={42} serif={false} color={C.dim}>{label}</T></Rise>
      </Center>
    </AbsoluteFill>
  );
};
const RealRate = ({ s }) => {
  const f = useCurrentFrame();
  const a = wf(s, 'less', 30);
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <Center gap={26}>
        <div style={{ width: 1300 }}>
          <T size={44} serif={false} style={{ textAlign: 'left', marginBottom: 10 }}>Needed: <b style={{ color: C.gold }}>$500</b> a night</T>
          <div style={{ height: 52, width: 1300 * tw(f, 2, 20, 0, 1, E.expo), background: C.gold }} />
          <div style={{ height: 40 }} />
          <T size={44} serif={false} style={{ textAlign: 'left', marginBottom: 10, opacity: tw(f, a, 10, 0, 1) }}>The Plaza's real rate: <b>less than half</b></T>
          <div style={{ height: 52, width: 600 * tw(f, a, 22, 0, 1, E.expo), background: 'rgba(244,239,230,0.6)' }} />
        </div>
      </Center>
    </AbsoluteFill>
  );
};
const Calendar = ({ s }) => {
  const f = useCurrentFrame();
  const pages = [['December', '25', 'Christmas', wf(s, 'christmas', 30)], ['January', '2', 'January', wf(s, 'january', 60)], ['February', 'Tue', 'a rainy Tuesday', wf(s, 'rainy', 90)]];
  const cur = pages.reduce((k, p, i) => (f >= p[3] ? i : k), -1);
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <Center gap={30}>
        <div style={{ position: 'relative', width: 620, height: 620, perspective: 1600 }}>
          {pages.map((p, i) => {
            const flip = i < cur ? tw(f, pages[i + 1][3], 9, 0, -100, E.p2i) : 0;
            const shown = i <= cur;
            return (
              <div key={i} style={{ position: 'absolute', inset: 0, background: C.paper, boxShadow: '0 30px 80px rgba(0,0,0,0.6)', display: shown ? 'flex' : 'none', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', transformOrigin: 'top', transform: `rotateX(${flip}deg)`, opacity: flip < -90 ? 0 : 1, zIndex: 10 - i + (i === cur ? 20 : 0) }}>
                <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 110, background: '#8c2b22', color: '#fff', fontFamily: FS.sans, fontWeight: 600, fontSize: 52, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>{p[0]}</div>
                <div style={{ fontFamily: FS.serif, fontWeight: 700, fontSize: 260, color: C.paperInk, marginTop: 80 }}>{p[1]}</div>
                <div style={{ fontFamily: FS.sans, fontSize: 40, color: '#5a4f40' }}>100% full</div>
                {i === 2 && <div style={{ position: 'absolute', inset: 0, background: 'repeating-linear-gradient(105deg, rgba(60,80,110,0.0) 0 18px, rgba(60,80,110,0.25) 18px 20px)', backgroundPosition: `0 ${f * 9}px` }} />}
              </div>
            );
          })}
        </div>
        <div style={{ height: 70 }}>{cur >= 0 && <Rise at={pages[cur][3]} key={cur}><T size={52} serif={false} color={C.ink}>{pages[cur][2]}</T></Rise>}</div>
      </Center>
    </AbsoluteFill>
  );
};

// ---------- debt tower (05 -> 07) ----------
const BLOCKS = [['1987', 'The Art of the Deal'], ['1988', 'The Plaza'], ['1989', 'Trump Shuttle'], ['1990', 'Taj Mahal']];
const Tower = ({ s, mode }) => {
  const f = useCurrentFrame();
  const n = mode === 'plaza' ? 2 : 4;
  const landAt = (i) => (mode === 'plaza' ? (i < 1 ? -99 : 6) : mode === 'full' ? (i < 2 ? -99 : 4 + (i - 2) * 9) : -99);
  const wob = mode === 'wobble' ? tw(f, wf(s, 'together', 0), s.durF, 0, 1, E.sio) : 0;
  const fallAt = mode === 'fall' ? wf(s, 'hit', 40) : 1e9;
  return (
    <AbsoluteFill>
      <Ground tone={mode === 'fall' ? 'dark' : 'gold'} durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center', paddingBottom: 110 }}>
        <div style={{ display: 'flex', flexDirection: 'column-reverse', alignItems: 'center', transformOrigin: 'bottom center', transform: `rotate(${wob * 2.6 * Math.sin(f / 5)}deg)` }}>
          {BLOCKS.slice(0, n).map((b, i) => {
            const la = landAt(i);
            const y = la < -1 ? 0 : tw(f, la, 14, -700, 0, mode === 'fall' ? E.p3o : E.back);
            const fall = f >= fallAt ? tw(f, fallAt + (3 - i) * 4, 22, 0, 1, E.p2i) : 0;
            const sway = (i % 2 ? 1 : -1) * (300 + i * 120);
            return (
              <div key={i} style={{ transform: `translate(${fall * sway}px, ${y + fall * 900}px) rotate(${fall * (i % 2 ? 28 : -34)}deg)`, display: 'flex', flexDirection: 'column-reverse', alignItems: 'center' }}>
                <div style={{ width: 560 - i * 40, height: 46, background: '#7a2620', color: '#f3d5cf', fontFamily: FS.sans, fontSize: 24, fontWeight: 600, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>debt</div>
                <div style={{ width: 520 - i * 40, height: 112, background: C.gold, color: '#241a08', display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', boxShadow: '0 10px 30px rgba(0,0,0,0.45)' }}>
                  <div style={{ fontFamily: FS.sans, fontSize: 26, fontWeight: 600 }}>{b[0]}</div>
                  <div style={{ fontFamily: FS.serif, fontSize: 42, fontWeight: 700 }}>{b[1]}</div>
                </div>
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      {mode === 'wobble' && <AbsoluteFill style={{ justifyContent: 'flex-start', alignItems: 'center', paddingTop: 90 }}><Rise at={wf(s, 'good', 60)}><T size={60}>the good times continuing</T></Rise></AbsoluteFill>}
    </AbsoluteFill>
  );
};

// ---------- pie ----------
const Pie = ({ s, mode }) => {
  const f = useCurrentFrame();
  const R = 250, Cc = 2 * Math.PI * R;
  const sweep = mode === 'callback' ? 1 : tw(f, 4, 30, 0, 1, E.expo);
  const bankHi = mode === 'callback' ? tw(f, 6, 14, 0, 1) : 0;
  const bank = 0.49 * sweep, tr = 0.51 * sweep;
  return (
    <AbsoluteFill>
      <Ground tone="dark" durF={s.durF} />
      <AbsoluteFill style={{ flexDirection: 'row', justifyContent: 'center', alignItems: 'center', gap: 120 }}>
        <svg width={620} height={620} viewBox="-310 -310 620 620" style={{ transform: 'rotate(-90deg)' }}>
          <circle r={R} fill="none" stroke="rgba(244,239,230,0.08)" strokeWidth={120} />
          <circle r={R} fill="none" stroke={C.gold} strokeOpacity={1 - 0.6 * bankHi} strokeWidth={120} strokeDasharray={`${tr * Cc} ${Cc}`} strokeDashoffset={-0.49 * Cc} />
          <circle r={R} fill="none" stroke={bankHi ? '#d9d2c6' : '#a7a196'} strokeWidth={120 + 14 * bankHi} strokeDasharray={`${bank * Cc} ${Cc}`} />
        </svg>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 30 }}>
          <Rise at={wf(s, 'citibank', 8)}><T size={96} color="#d9d2c6" style={{ textAlign: 'left' }}>49%</T><T size={38} serif={false} color={C.dim} style={{ textAlign: 'left' }}>Citibank and the other lenders</T></Rise>
          <Rise at={mode === 'callback' ? 4 : wf(s, 'took', 30)}><T size={96} color={C.gold} style={{ textAlign: 'left', opacity: 1 - 0.6 * bankHi }}>51%</T><T size={38} serif={false} color={C.dim} style={{ textAlign: 'left', opacity: 1 - 0.6 * bankHi }}>Donald Trump, on paper</T></Rise>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- map: Singapore / Riyadh -> New York ----------
const Arc = ({ a, b, at, color }) => {
  const f = useCurrentFrame();
  const mx = (a[0] + b[0]) / 2, my = Math.min(a[1], b[1]) - Math.abs(a[0] - b[0]) * 0.28;
  const d = `M${a[0]},${a[1]} Q${mx},${my} ${b[0]},${b[1]}`;
  const p = tw(f, at, 36, 0, 1, E.sio);
  return <path d={d} fill="none" stroke={color} strokeWidth={5} strokeLinecap="round" pathLength={1} strokeDasharray="1 1" strokeDashoffset={1 - p} />;
};
const Pin = ({ p, at, label, color = C.gold, above }) => {
  const f = useCurrentFrame();
  const sc = tw(f, at, 12, 0, 1, E.back);
  return (
    <g transform={`translate(${p[0]},${p[1]}) scale(${sc})`}>
      <circle r={16} fill={color} /><circle r={30} fill="none" stroke={color} strokeOpacity={0.45} strokeWidth={3} />
      <text x={0} y={above ? -48 : 64} textAnchor="middle" fontFamily={FS.sans} fontSize={40} fontWeight={600} fill={C.ink}>{label}</text>
    </g>
  );
};
const MapG = ({ s }) => {
  const f = useCurrentFrame();
  const st2 = (s.states || []).find((x) => x[1] === 'map_riyadh');
  const r0 = st2 ? st2[0] : wf(s, 'partner', 90);
  const P = geo.pins;
  const zoom = 1 + 0.05 * tw(f, 0, s.durF, 0, 1, E.sio);
  return (
    <AbsoluteFill>
      <Ground tone="teal" durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `scale(${zoom})` }}>
        <svg width={1920} height={1920 * geo.h / geo.w} viewBox={`0 0 ${geo.w} ${geo.h}`}>
          <path d={geo.d} fill="rgba(127,179,196,0.10)" stroke="rgba(127,179,196,0.45)" strokeWidth={1.4} />
          <Arc a={P.Singapore} b={P['New York']} at={10} color={C.gold} />
          <Arc a={P.Riyadh} b={P['New York']} at={r0 + 6} color="#7FB3C4" />
          <Pin p={P['New York']} at={2} label="New York" color={C.ink} />
          <Pin p={P.Singapore} at={6} label="Singapore" />
          <Pin p={P.Riyadh} at={r0} label="Riyadh" color="#7FB3C4" above />
        </svg>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- split screen ----------
const Split = ({ s, left, right, rightAt, hi }) => {
  const f = useCurrentFrame();
  const lx = tw(f, 0, 16, -100, 0, E.expo), rx = tw(f, rightAt, 16, 100, 0, E.expo);
  const dimL = hi === 'right' ? 0.45 : 1;
  const side = (p, x, dim) => (
    <div style={{ flex: 1, position: 'relative', overflow: 'hidden', transform: `translateX(${x}%)`, opacity: dim }}>
      <Img src={staticFile(p.file)} style={{ width: '100%', height: '100%', objectFit: 'cover', filter: p.bw ? 'grayscale(1) contrast(1.05)' : 'contrast(1.04) saturate(0.95)', transform: `scale(${1.04 + 0.04 * tw(f, 0, s.durF, 0, 1, E.sio)})` }} />
      <div style={{ position: 'absolute', inset: 0, background: 'linear-gradient(0deg, rgba(0,0,0,0.85) 0%, rgba(0,0,0,0) 55%)' }} />
      <div style={{ position: 'absolute', left: 60, right: 60, bottom: 70 }}>
        <T size={58} style={{ textAlign: 'left' }}>{p.say}</T>
        <T size={26} serif={false} color={C.dim} style={{ textAlign: 'left', marginTop: 14 }}>{p.src}</T>
      </div>
    </div>
  );
  return (
    <AbsoluteFill style={{ backgroundColor: C.bg, flexDirection: 'row', gap: 8 }}>
      {side(left, lx, dimL)}
      {f >= rightAt - 1 ? side(right, rx, 1) : <div style={{ flex: 1 }} />}
    </AbsoluteFill>
  );
};

// ---------- wall / keyhole (illustrations) ----------
const Keyhole = ({ glow = 1 }) => (
  <svg viewBox="0 0 100 160" style={{ height: 300 }}>
    <defs><radialGradient id="kg"><stop offset="0" stopColor="#ffd9a0" /><stop offset="1" stopColor="#d08a3a" /></radialGradient></defs>
    <path d="M50 8a30 30 0 0 1 16 55l12 85H22l12-85A30 30 0 0 1 50 8z" fill="url(#kg)" opacity={glow} />
  </svg>
);
const Panels = ({ dark }) => (
  <AbsoluteFill style={{ background: dark ? '#2a241b' : '#d9ccb2' }}>
    <AbsoluteFill style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 60, padding: '120px 90px' }}>
      {[0, 1, 2, 3].map((i) => <div key={i} style={{ border: `4px solid ${dark ? '#3c3428' : '#bba982'}`, boxShadow: `inset 0 0 0 14px ${dark ? '#2e271d' : '#d2c3a5'}, inset 0 0 0 18px ${dark ? '#3c3428' : '#bba982'}` }} />)}
    </AbsoluteFill>
    <AbsoluteFill style={{ backgroundImage: `url(${staticFile('grain.png')})`, opacity: 0.25, mixBlendMode: 'multiply' }} />
  </AbsoluteFill>
);
const FakeWall = ({ s }) => {
  const f = useCurrentFrame();
  const z = 1 + 0.35 * tw(f, 0, s.durF, 0, 1, E.sio);
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <AbsoluteFill style={{ transform: `scale(${z})`, filter: 'brightness(0.55) sepia(0.2)' }}>
        <Panels dark />
        <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}><Keyhole glow={tw(f, 8, 30, 0.2, 1)} /></AbsoluteFill>
      </AbsoluteFill>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 50%, rgba(0,0,0,0) 20%, rgba(0,0,0,0.85) 75%)' }} />
    </AbsoluteFill>
  );
};
const WallReveal = ({ s }) => {
  const f = useCurrentFrame();
  const open = tw(f, 24, 30, 0, 1, E.p3o);   // wall slides away at 0.8s (creak SFX)
  return (
    <AbsoluteFill style={{ backgroundColor: '#000' }}>
      <AbsoluteFill style={{ transform: `scale(${1.04 + 0.05 * tw(f, 0, s.durF, 0, 1, E.sio)})`, filter: 'contrast(1.06) saturate(0.9) hue-rotate(-6deg) brightness(0.92)' }}>
        <Img src={staticFile('assets/trump-plaza/img/vanderbilt_3.jpg')} style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
      </AbsoluteFill>
      <div style={{ position: 'absolute', right: 0, top: 0, bottom: 0, width: 720, background: '#050403', overflow: 'hidden' }}>
        <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 50% 70%, rgba(255,190,110,0.22) 0%, rgba(0,0,0,0) 60%)' }} />
        <svg viewBox="0 0 200 400" style={{ position: 'absolute', height: 760, left: 180, bottom: -20, filter: 'blur(1.5px)' }}>
          <path fill="#000" d="M100 30c16 0 27 13 27 29s-11 31-27 31-27-15-27-31 11-29 27-29zM62 104c10-8 24-11 38-11s28 3 38 11c13 10 19 30 21 52l7 92c1 10-6 16-14 16-6 0-10-4-11-10l-6-74-4 0 5 190c0 9-7 16-16 16s-15-6-16-15l-6-148h-6l-6 148c-1 9-7 15-16 15s-16-7-16-16l5-190-4 0-6 74c-1 6-5 10-11 10-8 0-15-6-14-16l7-92c2-22 8-42 21-52z" />
        </svg>
        <div style={{ position: 'absolute', inset: 0, transform: `translateX(${-open * 100}%)` }}><Panels /></div>
      </div>
      <Label>Illustration</Label>
    </AbsoluteFill>
  );
};

// ---------- value timeline (11) ----------
const PTS = [[1988, 407, 'red'], [1995, 325, 'red'], [2004, 675, 'green'], [2018, 600, 'green']];
const VX = (y) => 230 + (y - 1986) / (2020 - 1986) * 1460, VY = (v) => 860 - (v - 200) / (700 - 200) * 560;
const ValueTL = ({ s, upto }) => {
  const f = useCurrentFrame();
  const drawn = upto - 1;  // segments already drawn before this slot
  const segP = tw(f, 6, 34, 0, 1, E.sio);
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <svg width={1920} height={1080} style={{ position: 'absolute' }}>
        <line x1={200} y1={900} x2={1720} y2={900} stroke="rgba(244,239,230,0.3)" strokeWidth={2} />
        {PTS.slice(0, upto + 1).map((p, i) => {
          if (i === 0) return null;
          const a = PTS[i - 1], col = p[2] === 'red' ? C.red : C.green;
          const prog = i <= drawn ? 1 : segP;
          return <line key={i} x1={VX(a[0])} y1={VY(a[1])} x2={VX(a[0]) + (VX(p[0]) - VX(a[0])) * prog} y2={VY(a[1]) + (VY(p[1]) - VY(a[1])) * prog} stroke={col} strokeWidth={8} strokeLinecap="round" />;
        })}
        {PTS.slice(0, upto + 1).map((p, i) => {
          const at = i <= drawn ? -99 : 30;
          const sc = at < 0 ? 1 : tw(f, at, 10, 0, 1, E.p3o);
          const col = p[2] === 'red' ? C.red : C.green;
          return (
            <g key={'p' + i} transform={`translate(${VX(p[0])},${VY(p[1])}) scale(${sc})`}>
              <circle r={16} fill={col} />
              <text y={-38} textAnchor="middle" fontFamily={FS.serif} fontWeight={700} fontSize={48} fill={C.ink}>{(p[0] === 2018 ? '~' : '') + '$' + p[1] + 'M'}</text>
              <text y={ (900 - VY(p[1])) + 60} textAnchor="middle" fontFamily={FS.sans} fontSize={32} fill={C.dim}>{p[0]}</text>
            </g>
          );
        })}
        <text x={VX(1991.5)} y={240} textAnchor="middle" fontFamily={FS.sans} fontWeight={600} fontSize={30} fill={C.red}>Trump</text>
        {upto >= 2 && <text x={VX(2010)} y={240} textAnchor="middle" fontFamily={FS.sans} fontWeight={600} fontSize={30} fill={C.green}>Kwek and the prince, then later owners</text>}
      </svg>
    </AbsoluteFill>
  );
};

// ---------- channel cards ----------
const Senpai = ({ s, end }) => {
  const f = useCurrentFrame();
  const sc = tw(f, 0, 14, 2.4, 1, E.expo);
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <Center gap={16}>
        <div style={{ transform: `scale(${sc})`, opacity: tw(f, 0, 5, 0, 1), fontFamily: FS.sans, fontWeight: 600, fontSize: 150, color: C.ink, letterSpacing: 6 }}>SENPAI</div>
        <Rise at={end ? wf(s, 'see', 40) : 12}><T size={40} serif={false} color={C.dim}>{end ? 'See you next time.' : 'with Amuse'}</T></Rise>
      </Center>
    </AbsoluteFill>
  );
};

// ---------- dispatch ----------
const red = C.red, gold = C.gold;
export const GFX2 = {
  mini_headline_1992: (s) => <Headline s={s} slam={false} kicker="New York, 1992" head="The Plaza goes to bankruptcy court" />,
  stat_minus83: (s) => <Figure s={s} lines={[{ at: 2, size: 190, color: red, el: <Count at={2} dur={40} to={83000000} prefix={'−$'} /> }, { at: wf(s, 'less', 30), size: 46, serif: false, color: C.dim, t: 'less than he paid' }]} />,
  fake_wall: (s) => <FakeWall s={s} />,
  one_number: (s) => <Figure s={s} lines={[{ at: wf(s, 'one', 4), size: 150, t: 'One number.' }]} />,
  number_tease: (s) => <Figure s={s} lines={[{ at: 4, size: 170, color: gold, el: <span style={{ filter: 'blur(16px)' }}>$146,000,000</span> }, { at: wf(s, 'never', 40), size: 46, serif: false, color: C.dim, t: 'could never work' }]} />,
  senpai_card: (s) => <Senpai s={s} />,
  plaza_accord: (s) => {
    const p = wf(s, 'push', 10), n = wf(s, 'plaza', 90, 0);
    return <Figure s={s} tone="warm" lines={[{ at: 2, out: n - 8, size: 230, color: gold, el: <span style={{ display: 'inline-block', transform: `translateY(${0}px)` }}><DollarDown at={p} /></span> }, { at: n, size: 120, t: 'The Plaza Accord' }, { at: n + 8, size: 40, serif: false, color: C.dim, t: 'Signed at the Plaza, September 1985' }]} />;
  },
  timeline_02: (s) => <Timeline s={s} />,
  for_sale: (s) => { const u = wf(s, 'until', 40); return <Figure s={s} lines={[{ at: u, size: 140, color: gold, t: 'For sale' }, { at: u + 8, size: 46, serif: false, color: C.dim, t: '1987' }]} />; },
  logo_westin: (s) => <LogoCard s={s} file="assets/trump-plaza/img/westin_0.jpg" caption="1987: the Plaza's owner sells the whole chain" capAt={wf(s, 'sold', 20)} />,
  logo_citi: (s) => <LogoCard s={s} file="assets/trump-plaza/img/citi_logo_1.jpg" caption="leads the group of banks" capAt={wf(s, 'citibank', 20)} />,
  logo_katara: (s) => <LogoCard s={s} file="assets/trump-plaza/img/katara_0.jpg" caption="2018" capAt={wf(s, 'katara', 20)} />,
  nego_bar: (s) => <Nego s={s} />,
  stamp_nocont: (s) => <Stamp s={s} />,
  price_card_1: (s) => <Figure s={s} lines={[{ at: wf(s, 'three', 10), size: 120, el: <><Count at={wf(s, 'three', 10)} dur={30} to={390} prefix="$" suffix="M" /></> }, { at: wf(s, 'three', 10) + 6, size: 44, serif: false, color: C.dim, t: 'the hotel itself' }]} />,
  price_card_2: (s) => <Figure s={s} lines={[{ at: 0, size: 60, color: C.dim, t: '$390M hotel' }, { at: wf(s, 'neighbouring', 10), size: 60, t: '+ the building next door' }, { at: wf(s, 'costs', 40), size: 60, t: '+ the costs of the deal' }, { at: wf(s, 'four', 80), size: 140, color: gold, el: <>{'≈ '}<Count at={wf(s, 'four', 80)} dur={30} from={390} to={407} prefix="$" suffix="M" /></> }, { at: wf(s, 'reporters', 150), size: 40, serif: false, color: C.dim, t: 'the most ever paid for a single hotel' }]} />,
  per_room: (s) => <Figure s={s} lines={[{ at: wf(s, 'four', 6), size: 170, color: gold, el: <>{'≈ '}<Count at={wf(s, 'four', 6)} dur={40} to={495000} prefix="$" /></> }, { at: wf(s, 'room', 60), size: 52, serif: false, t: 'per room' }]} />,
  big407: (s) => <Figure s={s} lines={[{ at: 2, size: 260, color: gold, t: '$407M' }, { at: wf(s, 'title', 30), size: 44, serif: false, color: C.dim, t: 'the number in the title' }]} />,
  big407_out: (s) => <Figure s={s} lines={[{ at: -20, size: 260, color: 'rgba(227,176,75,0.35)', el: <span style={{ position: 'relative', display: 'inline-block' }}>$407M<Strike at={wf(s, 'isn', 10)} color="rgba(244,239,230,0.7)" /></span> }, { at: wf(s, 'sank', 30), size: 50, serif: false, t: "isn't the number that sank him" }]} />,
  loan_bar: (s) => <Bars s={s} mode="loan" />,
  guarantee_bar: (s) => <Bars s={s} mode="guar" />,
  guarantee_callback: (s) => <Bars s={s} mode="red" />,
  book_card: (s) => <BookCard s={s} title="Trump Revealed" by="Michael Kranish & Marc Fisher, 2016" color="#1f2b3a" />,
  book_comeback: (s) => <BookCard s={s} title="The Art of the Comeback" by="Donald J. Trump, 1997" color="#3a1f1b" />,
  room_grid: (s) => <RoomGrid s={s} phase="grid" />,
  x365: (s) => <RoomGrid s={s} phase="eq" />,
  real_rate: (s) => <RealRate s={s} />,
  meter90: (s) => <Meter s={s} pct={90} at={wf(s, 'ninety', 30)} label="not ninety percent full" />,
  meter100: (s) => <Meter s={s} pct={100} at={2} label="every room, every night" punch />,
  calendar_flip: (s) => <Calendar s={s} />,
  x2: (s) => <Figure s={s} lines={[{ at: 1, size: 260, color: gold, t: '×2' }, { at: 6, size: 50, serif: false, t: 'the price' }]} />,
  snap_black: (s) => <AbsoluteFill style={{ backgroundColor: '#000' }}><Center><Rise at={wf(s, 'no', 2)}><T size={70} weight={600}>No hotel on Earth does that.</T></Rise></Center></AbsoluteFill>,
  stat25x: (s) => <Figure s={s} lines={[{ at: wf(s, 'twenty', 20), size: 260, color: gold, el: <><Count at={wf(s, 'twenty', 20)} dur={30} to={25} />{'×'}</> }, { at: wf(s, 'expected', 60), size: 46, serif: false, color: C.dim, t: 'what the hotel was expected to earn in a year' }]} />,
  tower_plaza: (s) => <Tower s={s} mode="plaza" />,
  tower_full: (s) => <Tower s={s} mode="full" />,
  tower_wobble: (s) => <Tower s={s} mode="wobble" />,
  tower_fall: (s) => <Tower s={s} mode="fall" />,
  split_ha2_a: (s) => <Split s={s} rightAt={wf(s, 'trump', 40)} left={{ file: 'assets/trump-plaza/img/columbus92_2.jpg', bw: true, say: 'Columbus: it was his condition', src: 'Chris Columbus to Business Insider, 2020' }} right={{ file: 'assets/trump-plaza/img/trump90_1.jpg', say: 'Trump: they were begging me', src: 'Donald Trump on Truth Social, 2023' }} />,
  split_ha2_b: (s) => <Split s={s} rightAt={-20} hi="right" left={{ file: 'assets/trump-plaza/img/columbus92_2.jpg', bw: true, say: 'Columbus: it was his condition', src: 'Chris Columbus to Business Insider, 2020' }} right={{ file: 'assets/trump-plaza/img/trump90_1.jpg', say: 'Trump: they were begging me', src: 'Donald Trump on Truth Social, 2023' }} />,
  headline_re: (s) => <Headline s={s} kicker="New York, 1990" head="Real estate market collapses" sub="Banks that lent freely now want their money back" />,
  headline_gulf: (s) => <Headline s={s} kicker="1990-91" head="Gulf War keeps tourists at home" sub="Hotels and airlines feel the pinch" />,
  stat34b: (s) => <Figure s={s} lines={[{ at: wf(s, 'three', 10), size: 200, el: <Count at={wf(s, 'three', 10)} dur={36} to={3.4} dec={1} prefix="$" suffix=" billion" /> }, { at: wf(s, 'debt', 30), size: 46, serif: false, color: C.dim, t: 'total debt, 1990' }]} />,
  stat800: (s) => <Figure s={s} lines={[{ at: wf(s, 'eight', 10), size: 200, color: red, el: <Count at={wf(s, 'eight', 10)} dur={36} to={800} prefix="$" suffix="M+" /> }, { at: wf(s, 'personally', 40), size: 46, serif: false, color: C.dim, t: 'personally guaranteed' }]} />,
  silhouette_callback: (s) => <SilCallback s={s} />,
  missed_payment: (s) => <Figure s={s} lines={[{ at: 2, size: 46, serif: false, color: C.dim, t: 'Debt payment due, 1992' }, { at: wf(s, 'couldn', 6), size: 140, color: red, t: 'Missed' }]} />,
  stat550: (s) => <Figure s={s} lines={[{ at: wf(s, 'five', 10), size: 200, color: red, el: <Count at={wf(s, 'five', 10)} dur={36} to={550} prefix="$" suffix="M+" /> }, { at: wf(s, 'five', 10) + 10, size: 46, serif: false, color: C.dim, t: 'owed by 1992' }]} />,
  headline_ch11: (s) => <Headline s={s} kicker="November 1992" head="Plaza files for Chapter 11" sub="Prepackaged plan: banks take 49%" />,
  pie_49: (s) => <Pie s={s} />,
  pie_callback: (s) => <Pie s={s} mode="callback" />,
  ceo_card_a: (s) => <Figure s={s} lines={[{ at: wf(s, 'title', 4), size: 120, t: 'Chief executive' }]} />,
  ceo_card: (s) => <Figure s={s} lines={[{ at: 0, size: 110, t: 'CEO' }, { at: wf(s, 'salary', 30), size: 70, color: C.dim, t: 'no salary' }, { at: wf(s, 'day', 80), size: 70, color: C.dim, t: 'no day-to-day role' }]} />,
  almost_nobody: (s) => <AbsoluteFill style={{ backgroundColor: '#000' }}><Center><Rise at={wf(s, 'almost', 2)}><T size={84} weight={600}>Almost nobody.</T></Rise></Center></AbsoluteFill>,
  map_sg: (s) => <MapG s={s} />,
  wall_reveal: (s) => <WallReveal s={s} />,
  keyhole_callback: (s) => <FakeWall s={s} />,
  stat_407_325: (s) => <Figure s={s} lines={[{ at: wf(s, 'in', 4), size: 170, color: 'rgba(244,239,230,0.5)', el: <span style={{ position: 'relative', display: 'inline-block' }}>$407M</span> }, { at: wf(s, 'bought', 30), size: 46, serif: false, color: C.dim, t: '1995: Kwek and the prince buy at a value of…' }]} />,
  stat_325: (s) => <Figure s={s} lines={[{ at: 0, size: 220, color: '#7FB3C4', el: <Count at={0} dur={30} from={407} to={325} prefix="$" suffix="M" /> }]} />,
  minus83_callback: (s) => <RedPush s={s} />,
  stat_80pct: (s) => <Figure s={s} lines={[{ at: wf(s, 'eighty', 40), size: 200, color: '#7FB3C4', el: <Count at={wf(s, 'eighty', 40)} dur={24} to={80} suffix="%" /> }, { at: wf(s, 'eighty', 40) + 8, size: 46, serif: false, color: C.dim, t: 'of the hotel for a little over $100M in cash' }]} />,
  fortune_page: (s) => <Figure s={s} tone="paper" lines={[{ at: 4, size: 120, color: C.paperInk, t: 'Fortune' }, { at: wf(s, 'december', 24), size: 52, serif: false, color: '#3a3226', t: 'December 1995' }, { at: wf(s, 'trump', 40), size: 40, serif: false, color: '#3a3226', italic: true, t: 'Kwek Leng Beng on Donald Trump' }]} />,
  owner_allowance: (s) => { const so = wf(s, 'so', 1e4); return <Figure s={s} lines={[{ at: 2, out: so - 8, size: 90, color: C.dim, el: <span style={{ position: 'relative', display: 'inline-block' }}>Owner, 1988<Strike at={wf(s, 'allowance', 30) - 6} /></span> }, { at: wf(s, 'allowance', 30), out: so - 8, size: 110, color: gold, t: 'On an allowance, 1995' }]} />; },
  value_tl_a: (s) => <ValueTL s={s} upto={1} />,
  value_tl_b: (s) => <ValueTL s={s} upto={2} />,
  value_tl_c: (s) => <ValueTL s={s} upto={3} />,
  other_people: (s) => <AbsoluteFill style={{ backgroundColor: '#000' }}><Center><Rise at={wf(s, 'just', 2)}><T size={84} weight={600}>Just for other people.</T></Rise></Center></AbsoluteFill>,
  no_guarantees: (s) => <Figure s={s} lines={[{ at: 2, size: 110, el: <span style={{ position: 'relative', display: 'inline-block' }}>Personal guarantees<Strike at={wf(s, 'stopped', 40)} /></span> }, { at: wf(s, 'stopped', 40) + 4, size: 46, serif: false, color: C.dim, t: 'none after the early nineties' }]} />,
  recap3: (s) => <Figure s={s} lines={[{ at: wf(s, 'record', 6), size: 78, t: 'A record price' }, { at: wf(s, 'borrowed', 40), size: 78, t: 'Almost all borrowed money' }, { at: wf(s, 'name', 80), size: 78, color: gold, t: 'Your own name under the loan' }]} />,
  kwek_rule: (s) => <Figure s={s} tone="teal" lines={[{ at: wf(s, 'wait', 30), size: 100, el: <><span style={{ color: '#7FB3C4' }}>Wait</span> for the bottom.</> }, { at: wf(s, 'bring', 60), size: 100, el: <><span style={{ color: '#7FB3C4' }}>Bring</span> cash.</> }, { at: wf(s, 'talk', 90), size: 100, el: <><span style={{ color: '#7FB3C4' }}>Talk</span> less.</> }]} />,
  split_end: (s) => <Split s={s} rightAt={wf(s, 'other', 60)} left={{ file: 'assets/trump-plaza/img/trump89_2.jpg', bw: true, say: 'Called it the Mona Lisa', src: 'Donald Trump, 1988' }} right={{ file: 'assets/trump-plaza/img/kwek_old_3.jpg', say: 'Bought it on sale', src: 'Kwek Leng Beng, 1995' }} />,
  senpai_end: (s) => <Senpai s={s} end />,
};

// small pieces used above
const DollarDown = ({ at }) => {
  const f = useCurrentFrame();
  const y = tw(f, at, 26, 0, 120, E.p3o);
  return (
    <span style={{ position: 'relative', display: 'inline-block', transform: `translateY(${y}px)` }}>$
      <span style={{ position: 'absolute', left: '110%', top: '20%', fontSize: '0.4em', color: C.red, opacity: tw(f, at, 10, 0, 1) }}>{'↓'}</span>
    </span>
  );
};
const TL = [[1907, 'Opens'], [1964, 'The Beatles'], [1966, "Capote's ball"], [1985, 'Plaza Accord'], [1986, 'National Historic Landmark']];
const Timeline = ({ s }) => {
  const f = useCurrentFrame();
  const draw = tw(f, 2, 30, 0, 1, E.sio);
  const X = (y) => 200 + (y - 1900) / (1990 - 1900) * 1520;
  return (
    <AbsoluteFill style={{ filter: 'sepia(0.25)' }}>
      <Ground tone="warm" durF={s.durF} />
      <svg width={1920} height={1080} style={{ position: 'absolute' }}>
        <line x1={160} y1={560} x2={160 + 1600 * draw} y2={560} stroke={C.ink} strokeOpacity={0.6} strokeWidth={3} />
        {TL.map(([y, l], i) => {
          const at = 4 + i * 6 + (i === 4 ? wf(s, 'national', 30) - 28 : 0);
          const sc = tw(f, at, 10, 0, 1, E.p3o), last = i === 4;
          const up = i % 2 === 0;
          return (
            <g key={y} transform={`translate(${X(y)},560)`} opacity={sc}>
              <circle r={last ? 16 : 10} fill={last ? C.gold : C.ink} />
              <text y={up ? -46 : 76} textAnchor="middle" fontFamily={FS.serif} fontWeight={700} fontSize={last ? 54 : 44} fill={last ? C.gold : C.ink}>{y}</text>
              <text y={up ? -100 : 120} textAnchor="middle" fontFamily={FS.sans} fontSize={28} fill={C.dim}>{l}</text>
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
const Nego = ({ s }) => {
  const f = useCurrentFrame();
  const a = wf(s, 'three', 10), b = wf(s, 'four', 50), m = wf(s, 'met', 100);
  const X = (v) => 260 + (v - 300) / (500 - 300) * 1400;
  const meet = tw(f, m, 26, 0, 1, E.p3o);
  const lx = X(350) + (X(398) - X(350)) * meet, rx = X(450) + (X(402) - X(450)) * meet;
  const mark = (x, at, label, sub, col) => (
    <g transform={`translate(${x},560)`} opacity={tw(f, at, 8, 0, 1)}>
      <rect x={-6} y={-60} width={12} height={120} fill={col} />
      <text y={-90} textAnchor="middle" fontFamily={FS.serif} fontWeight={700} fontSize={60} fill={col}>{label}</text>
      <text y={120} textAnchor="middle" fontFamily={FS.sans} fontSize={32} fill={C.dim}>{sub}</text>
    </g>
  );
  return (
    <AbsoluteFill>
      <Ground tone="warm" durF={s.durF} />
      <svg width={1920} height={1080} style={{ position: 'absolute' }}>
        <line x1={X(300)} y1={560} x2={X(500)} y2={560} stroke="rgba(244,239,230,0.35)" strokeWidth={4} />
        {mark(lx, a, '$350M', 'Trump opens', C.ink)}
        {mark(rx, b, '$450M', 'Bass asks', '#9DB8CF')}
        <g opacity={tw(f, m + 20, 10, 0, 1)}><text x={X(400)} y={780} textAnchor="middle" fontFamily={FS.serif} fontWeight={700} fontSize={56} fill={C.gold}>they meet near the middle</text></g>
      </svg>
    </AbsoluteFill>
  );
};
const Stamp = ({ s }) => {
  const f = useCurrentFrame();
  const at = wf(s, 'contingencies', 10);
  const sc = tw(f, at, 9, 2.2, 1, E.back);
  return (
    <AbsoluteFill>
      <Ground tone="paper" durF={s.durF} />
      <AbsoluteFill style={{ padding: '160px 260px', opacity: 0.55 }}>
        {Array.from({ length: 12 }).map((_, i) => <div key={i} style={{ height: 3, background: '#8a7d66', margin: '30px 0', width: `${70 + (i * 37) % 30}%` }} />)}
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ opacity: f >= at ? 1 : 0, transform: `scale(${sc}) rotate(-8deg)`, border: '10px solid #b3271d', color: '#b3271d', padding: '20px 50px', fontFamily: FS.sans, fontWeight: 600, fontSize: 120, letterSpacing: 4, mixBlendMode: 'multiply' }}>NO CONTINGENCIES</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const BookCard = ({ s, title, by, color }) => {
  const f = useCurrentFrame();
  const y = tw(f, 0, 18, 60, 0, E.p3o);
  return (
    <AbsoluteFill>
      <Ground tone={toneFor(s.scene)} durF={s.durF} />
      <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center' }}>
        <div style={{ width: 560, height: 820, background: color, boxShadow: '0 40px 100px rgba(0,0,0,0.7), inset 18px 0 0 rgba(0,0,0,0.25)', display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', padding: 50, transform: `translateY(${y}px) rotate(-3deg) scale(${1 + 0.04 * tw(f, 0, s.durF, 0, 1, E.sio)})`, opacity: tw(f, 0, 8, 0, 1) }}>
          <T size={70} color="#f1ebdf">{title}</T>
          <div style={{ height: 3, width: 160, background: C.gold, margin: '36px 0' }} />
          <T size={32} serif={false} color="#d8cfbf">{by}</T>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
const SilCallback = ({ s }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{ background: 'radial-gradient(ellipse at 66% 40%, rgba(255,196,120,0.30) 0%, rgba(40,28,18,0.9) 45%, #0b0a09 80%)' }} />
      <svg viewBox="0 0 200 400" style={{ position: 'absolute', height: 820, right: 420, bottom: 0, filter: 'blur(1.2px)' }}>
        <path fill="#070605" d="M100 30c16 0 27 13 27 29s-11 31-27 31-27-15-27-31 11-29 27-29zM62 104c10-8 24-11 38-11s28 3 38 11c13 10 19 30 21 52l7 92c1 10-6 16-14 16-6 0-10-4-11-10l-6-74-4 0 5 190c0 9-7 16-16 16s-15-6-16-15l-6-148h-6l-6 148c-1 9-7 15-16 15s-16-7-16-16l5-190-4 0-6 74c-1 6-5 10-11 10-8 0-15-6-14-16l7-92c2-22 8-42 21-52z" />
      </svg>
      <div style={{ position: 'absolute', left: 140, top: 300, display: 'flex', flexDirection: 'column', gap: 40 }}>
        <Rise at={wf(s, 'man', 20)}><T size={40} serif={false} color={C.dim} style={{ textAlign: 'left' }}>The man on the sidewalk</T><T size={110} style={{ textAlign: 'left' }}>$0</T></Rise>
        <Rise at={wf(s, 'paper', 10)}><T size={40} serif={false} color={C.dim} style={{ textAlign: 'left' }}>Trump, on paper</T><T size={110} color={C.red} style={{ textAlign: 'left' }}>{'−'}$900M</T></Rise>
      </div>
      <Label>Illustration</Label>
    </AbsoluteFill>
  );
};
// the one red colour push of the video (09): -$83M, same graphic as 01
const RedPush = ({ s }) => {
  const f = useCurrentFrame();
  const push = tw(f, 2, 10, 0, 1, E.p3o) * (1 - tw(f, 26, 30, 0, 1, E.sio));
  return (
    <AbsoluteFill>
      <Ground tone="dark" durF={s.durF} />
      <AbsoluteFill style={{ background: `rgba(224,70,58,${0.22 * push})`, mixBlendMode: 'screen' }} />
      <Center gap={14}>
        <Rise at={2}><T size={190} color={C.red}><Count at={2} dur={30} to={83000000} prefix={'−$'} /></T></Rise>
        <Rise at={wf(s, 'less', 20)}><T size={46} serif={false} color={C.dim}>less than Trump had paid</T></Rise>
      </Center>
    </AbsoluteFill>
  );
};
