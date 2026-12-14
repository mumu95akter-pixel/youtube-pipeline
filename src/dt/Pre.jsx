// Pre-rendered pieces (B7): chapter cards, comment cards, calendar, ALIEN card, name / counter / award / risk / cost cards,
// quote cards, the blurred thumbnail grid, end card, helpline card, end screen.
// Rendered locally by videos/dan-thy/render_pre.mjs to public/clips/dt_pre_<name>.mp4 and played as plain video in the main render.
// All event times (at, events.*) are LOCAL frames, computed from vo_words.json by videos/dan-thy/build.py.
import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { serif, serifItalic, sans, BG, PINK, GOLD, INK, DIM, power3Out, expoOut, power2In, sineInOut, clamp, prog, fade, Ground, Drift, Center, Line } from './kit.jsx';

const fill = { width: '100%', height: '100%' };
// appear: fade + 24 px rise from frame `at` (calm, no overshoot)
const useIn = (at, len = 16) => { const f = useCurrentFrame(); const a = at == null ? 1 : prog(f, at, at + len, power3Out); return { a, y: (1 - a) * 24 }; };
const Rise = ({ at, len, children, style }) => { const { a, y } = useIn(at, len); return <div style={{ opacity: a, transform: `translateY(${y}px)`, ...style }}>{children}</div>; };
const Out = ({ durF, b = 12, children }) => { const f = useCurrentFrame(); return <AbsoluteFill style={{ opacity: 1 - prog(f, durF - b, durF, power2In) }}>{children}</AbsoluteFill>; };

// 1.5 s chapter card: soft fade, thin blush line under the title (no slide)
const Chapter = ({ p }) => {
  const f = useCurrentFrame(); const a = fade(f, p.durF, 10, 10); const l = prog(f, 4, 30, expoOut);
  return (<Ground durF={p.durF}><Drift durF={p.durF} amt={0.02}><Center><div style={{ textAlign: 'center', opacity: a }}>
    <div style={{ fontFamily: serif, fontWeight: 500, fontSize: 92, letterSpacing: 10, color: INK }}>{p.title}</div>
    <Line w={320 * l} /></div></Center></Drift></Ground>);
};

// "Huss. Huss. Huss." three small words, one by one
const Huss = ({ p }) => (<Ground durF={p.durF}><Out durF={p.durF}><Center><div style={{ display: 'flex', gap: 56 }}>
  {p.events.words.map((at, i) => <Rise key={i} at={at} len={10}><div style={{ fontFamily: sans, fontWeight: 400, fontSize: 64, letterSpacing: 6, color: INK }}>Huss.</div></Rise>)}
</div></Center></Out></Ground>);

// recreated comments: plain text on dark cards, no names / avatars (S2); `blur` substrings are blurred heavily (baked here)
const BlurText = ({ text, blur = [], size }) => {
  if (!blur.length) return <>{text}</>;
  const re = new RegExp(`(${blur.map((b) => b.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')).join('|')})`, 'g');
  return <>{text.split(re).map((t, i) => (blur.includes(t)
    ? <span key={i} style={{ filter: `blur(${Math.round(size * 0.32)}px)`, display: 'inline-block', padding: '0 4px' }}>{t}</span> : <span key={i}>{t}</span>))}</>;
};
const Card = ({ c, size }) => (
  <div style={{ padding: '26px 44px', borderRadius: 18, maxWidth: 1250,
    background: c.warm ? 'rgba(242,184,198,0.16)' : 'rgba(255,255,255,0.06)', border: `1px solid ${c.warm ? 'rgba(242,184,198,0.45)' : 'rgba(255,255,255,0.10)'}`,
    fontFamily: sans, fontWeight: 400, fontSize: size, lineHeight: 1.3, color: c.warm ? '#FFF4F7' : INK }}>
    {c.full ? <span style={{ filter: `blur(${Math.round(size * 0.3)}px)`, display: 'inline-block' }}>{c.text}</span> : <BlurText text={c.text} blur={c.blur} size={size} />}
  </div>);
// S2: every comment on screen is recreated - say so, small, bottom right
const Recreated = () => <div style={{ position: 'absolute', right: 70, bottom: 56, fontFamily: sans, fontWeight: 500, fontSize: 20, letterSpacing: 6, color: 'rgba(255,255,255,0.45)' }}>COMMENTS RECREATED</div>;
// a phone of recreated comments scrolling past, every line blurred (replaces the thumbnail grids)
const Feed = ({ p }) => {
  const f = useCurrentFrame(); const a = fade(f, p.durF, 12, 12); const y = -interpolate(f, [0, p.durF], [0, p.scroll ?? 420]);
  const rows = Array.from({ length: 16 }, (_, i) => ((i * 7 + (p.seed || 0) * 3) % 5));
  return (<Ground durF={p.durF}><AbsoluteFill style={{ opacity: a }}><Center>
    <div style={{ width: 500, height: 900, borderRadius: 56, border: '3px solid rgba(255,255,255,0.22)', background: 'rgba(8,6,10,0.85)', overflow: 'hidden', position: 'relative' }}>
      <div style={{ position: 'absolute', left: 0, right: 0, top: 60, transform: `translateY(${y}px)` }}>
        {rows.map((r, i) => <div key={i} style={{ display: 'flex', gap: 16, padding: '18px 26px', alignItems: 'flex-start' }}>
          <div style={{ width: 44, height: 44, borderRadius: 22, background: 'rgba(255,255,255,0.14)', filter: 'blur(6px)', flex: 'none' }} />
          <div style={{ filter: 'blur(9px)' }}>
            <div style={{ width: 120 + r * 18, height: 14, borderRadius: 7, background: 'rgba(255,255,255,0.35)', marginBottom: 10 }} />
            <div style={{ width: 200 + ((r * 53) % 170), height: 18, borderRadius: 9, background: 'rgba(255,255,255,0.6)' }} />
            {r % 2 === 0 && <div style={{ width: 140 + r * 20, height: 18, borderRadius: 9, background: 'rgba(255,255,255,0.6)', marginTop: 8 }} />}
          </div></div>)}
      </div></div></Center>
    {p.label && <div style={{ position: 'absolute', left: 0, right: 0, bottom: 70, textAlign: 'center', fontFamily: sans, fontWeight: 500, fontSize: 26, letterSpacing: 8, color: DIM }}>{p.label}</div>}
    <Recreated /></AbsoluteFill></Ground>);
};
const Comments = ({ p }) => {
  const f = useCurrentFrame(); const drift = -interpolate(f, [0, p.durF], [0, p.rise ?? 70]); const size = p.size || 46;
  return (<Ground durF={p.durF} tint={p.warm ? '58,36,44' : '34,28,38'}><Out durF={p.durF} b={10}>
    <AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', transform: `translateY(${drift}px)` }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 28, alignItems: 'center' }}>
        {p.cards.map((c, i) => <Rise key={i} at={c.at} len={18} style={{ alignSelf: c.side === 'l' ? 'flex-start' : c.side === 'r' ? 'flex-end' : 'center', margin: c.side ? '0 80px' : 0 }}><Card c={c} size={size} /></Rise>)}
      </div></AbsoluteFill><Recreated /></Out></Ground>);
};

// NOVEMBER 2026 month page, dim, nothing marked yet (loop 1 opens here, closes on the scene_06 calendar)
const NovGrid = ({ p }) => {
  const f = useCurrentFrame(); const a = fade(f, p.durF, 14, 12); const days = Array.from({ length: 30 }, (_, i) => i + 1); const lead = 6; // Nov 1 2026 = Sunday -> Mon-first offset 6
  return (<Ground durF={p.durF}><Drift durF={p.durF} amt={0.04}><Center><div style={{ opacity: a * 0.85 }}>
    <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 34, letterSpacing: 12, color: DIM, textAlign: 'center', marginBottom: 34 }}>NOVEMBER 2026</div>
    <div style={{ display: 'grid', gridTemplateColumns: 'repeat(7, 120px)', gap: 10 }}>
      {Array.from({ length: lead }).map((_, i) => <div key={'e' + i} />)}
      {days.map((d) => { const m = p.events && p.events.mark != null && d === 13 ? prog(f, p.events.mark, p.events.mark + 24, expoOut) : 0;
        return <div key={d} style={{ position: 'relative', height: 92, borderTop: '1px solid rgba(255,255,255,0.12)', fontFamily: sans, fontSize: 26, color: m ? INK : 'rgba(255,255,255,0.4)', paddingTop: 10 }}>{d}
          {m > 0 && <div style={{ position: 'absolute', left: -14, top: -2, width: 66, height: 66, borderRadius: 33, border: `3px solid ${PINK}`, opacity: m, transform: `scale(${0.85 + 0.15 * m})` }} />}</div>; })}
    </div></div></Center></Drift></Ground>);
};

// name card: text left, her portrait right (Ken Burns 1.00 -> 1.05)
const NameCard = ({ p }) => {
  const f = useCurrentFrame(); const kb = 1 + 0.05 * prog(f, 0, p.durF, sineInOut); const e = p.events; const l = prog(f, e.line, e.line + 24, expoOut);
  return (<AbsoluteFill style={{ background: BG }}><Out durF={p.durF}>
    <AbsoluteFill style={{ left: 900, width: 1020, overflow: 'hidden', opacity: prog(f, 0, 16) }}><Img src={staticFile(p.photo)} style={{ ...fill, objectFit: 'cover', objectPosition: p.pos || '50% 30%', transform: `scale(${kb})` }} /></AbsoluteFill>
    <AbsoluteFill style={{ background: `linear-gradient(90deg, ${BG} 0%, ${BG} 46%, rgba(14,11,16,0.75) 58%, rgba(14,11,16,0) 78%)` }} />
    <div style={{ position: 'absolute', left: 150, top: 330 }}>
      <Rise at={e.small}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, letterSpacing: 7, color: PINK }}>CATARINA BÙI NGỌC ĐAN THY</div></Rise>
      <Rise at={e.big}><div style={{ fontFamily: serif, fontWeight: 500, fontSize: 150, letterSpacing: 4, color: INK, marginTop: 6 }}>DAN THY</div></Rise>
      <div style={{ height: 2, width: 360 * l, background: PINK, margin: '14px 0 30px' }} />
      <Rise at={e.meta}><div style={{ fontFamily: sans, fontWeight: 400, fontSize: 34, color: INK }}>Born June 2003 · Ho Chi Minh City</div></Rise>
      <Rise at={e.meta2}><div style={{ fontFamily: sans, fontWeight: 300, fontSize: 32, color: DIM, marginTop: 14 }}>~17M TikTok followers</div></Rise>
    </div></Out></AbsoluteFill>);
};

// follower counter: 17,000,000 counts up on the spoken number, then Instagram and likes rows
const fmt = (n) => Math.round(n).toLocaleString('en-US');
const Counter = ({ p }) => {
  const f = useCurrentFrame(); const e = p.events; const n = 17000000 * prog(f, e.count, e.count + 54, sineInOut);
  return (<Ground durF={p.durF}><Out durF={p.durF}><Drift durF={p.durF} amt={0.02}><Center><div style={{ textAlign: 'center' }}>
    <Rise at={e.count - 6}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 168, letterSpacing: 2, color: INK, fontVariantNumeric: 'tabular-nums' }}>{fmt(n)}</div>
      <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 30, letterSpacing: 10, color: PINK, marginTop: 4 }}>FOLLOWERS ON TIKTOK</div></Rise>
    <div style={{ display: 'flex', gap: 120, justifyContent: 'center', marginTop: 70 }}>
      <Rise at={e.ig}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 54, color: INK }}>~1,000,000</div><div style={{ fontFamily: sans, fontSize: 24, letterSpacing: 8, color: DIM, marginTop: 6 }}>MORE ON INSTAGRAM</div></Rise>
      <Rise at={e.likes}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 54, color: INK }}>750,000,000+</div><div style={{ fontFamily: sans, fontSize: 24, letterSpacing: 8, color: DIM, marginTop: 6 }}>LIKES</div></Rise>
    </div></div></Center></Drift></Out></Ground>);
};

// award card
const Award = ({ p }) => {
  const f = useCurrentFrame(); const e = p.events; const l = prog(f, e.a, e.a + 30, expoOut);
  return (<Ground durF={p.durF}><Out durF={p.durF}><Drift durF={p.durF} amt={0.02}><Center><div style={{ textAlign: 'center' }}>
    <Rise at={e.a}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 40, letterSpacing: 12, color: INK }}>TIKTOK AWARDS SOUTHEAST ASIA 2026</div></Rise>
    <Line w={420 * l} style={{ margin: '30px auto' }} />
    <Rise at={e.b}><div style={{ fontFamily: sans, fontWeight: 400, fontSize: 32, letterSpacing: 10, color: PINK }}>VIETNAM NOMINEE</div></Rise>
    <Rise at={e.c}><div style={{ fontFamily: serif, fontWeight: 500, fontSize: 84, color: INK, marginTop: 26 }}>Popular Video of the Year</div></Rise>
  </div></Center></Drift></Out></Ground>);
};

// generic text card: lines rise on their own frames
const FONTS = { serif: [serif, 500], italic: [serifItalic, 400], sans: [sans, 400], sansb: [sans, 600] };
const TextCard = ({ p }) => (<Ground durF={p.durF}><Out durF={p.durF}><Drift durF={p.durF} amt={0.025}><Center><div style={{ textAlign: 'center', maxWidth: 1500 }}>
  {p.lines.map((ln, i) => { const [fam, w] = FONTS[ln.font || 'serif'];
    return <Rise key={i} at={ln.at ?? 0} style={{ marginTop: i ? (ln.gap ?? 26) : 0 }}><div style={{ fontFamily: fam, fontWeight: w, fontSize: ln.size || 72, letterSpacing: ln.ls || 0, lineHeight: 1.25, color: ln.color === 'pink' ? PINK : ln.color === 'dim' ? DIM : INK }}>{ln.text}</div></Rise>; })}
  {p.line && <Line w={260} />}
</div></Center></Drift></Out></Ground>);

// quote card: serif italic, words light up on the narrator's timing (English translation of her words)
const Quote = ({ p }) => {
  const f = useCurrentFrame();
  return (<Ground durF={p.durF}><Out durF={p.durF}><Drift durF={p.durF} amt={0.025}><Center><div style={{ maxWidth: 1450, textAlign: 'center' }}>
    <div style={{ fontFamily: serifItalic, fontWeight: 400, fontSize: p.size || 76, lineHeight: 1.3, color: INK }}>
      {p.words.map((w, i) => <span key={i} style={{ opacity: 0.22 + 0.78 * prog(f, w.at - 3, w.at + 6) }}>{w.w} </span>)}</div>
    <Rise at={p.whoAt ?? 8}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 26, letterSpacing: 8, color: PINK, marginTop: 40 }}>{p.who}</div></Rise>
  </div></Center></Drift></Out></Ground>);
};

// risk factors: list builds on the spoken words; a bubble-tea cup arrives and is NOT added (it fades)
const Cup = () => (<div style={{ position: 'relative', width: 120, height: 170 }}>
  <div style={{ position: 'absolute', left: 52, top: -40, width: 14, height: 80, background: PINK, borderRadius: 7, transform: 'rotate(10deg)' }} />
  <div style={{ position: 'absolute', left: 6, top: 14, width: 108, height: 18, borderRadius: 9, background: '#e9dfe3' }} />
  <div style={{ position: 'absolute', left: 14, top: 30, width: 92, height: 140, background: 'linear-gradient(180deg,#e8d3c4,#cfae98)', clipPath: 'polygon(0 0,100% 0,88% 100%,12% 100%)' }} />
  {[0, 1, 2, 3, 4, 5].map((i) => <div key={i} style={{ position: 'absolute', left: 30 + (i % 3) * 22, top: 128 + Math.floor(i / 3) * 18, width: 16, height: 16, borderRadius: 8, background: '#3a2a26' }} />)}
</div>);
const Risk = ({ p }) => {
  const f = useCurrentFrame(); const e = p.events; const items = ['RADIATION', 'BENZENE', 'CERTAIN DRUGS', 'GENETICS'];
  const cupA = prog(f, e.cup, e.cup + 16) * (1 - prog(f, e.cupOut, e.cupOut + 24, power2In)); const cupX = (1 - prog(f, e.cup, e.cup + 20)) * 40;
  return (<Ground durF={p.durF}><Out durF={p.durF}><Drift durF={p.durF} amt={0.02}>
    <div style={{ position: 'absolute', left: 300, top: 250 }}>
      <Rise at={0}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 28, letterSpacing: 9, color: PINK }}>KNOWN RISK FACTORS FOR LEUKEMIA</div></Rise>
      <div style={{ marginTop: 40 }}>{items.map((t, i) => <Rise key={t} at={e.items[i]}><div style={{ fontFamily: sans, fontWeight: 500, fontSize: 64, letterSpacing: 4, color: INK, padding: '14px 0', borderBottom: '1px solid rgba(255,255,255,0.12)', width: 720 }}>{t}</div></Rise>)}</div>
      <div style={{ marginTop: 36, height: 74, width: 720, border: '2px dashed rgba(255,255,255,0.14)', opacity: cupA }} />
      <Rise at={e.items[0]}><div style={{ fontFamily: sans, fontWeight: 300, fontSize: 24, color: DIM, marginTop: 40 }}>Source: Hong Kong Hospital Authority</div></Rise>
    </div>
    <div style={{ position: 'absolute', left: 1280, top: 560, opacity: cupA, transform: `translateX(${cupX}px)` }}><Cup /></div>
  </Drift></Out></Ground>);
};

// cost card
const Cost = ({ p }) => (<Ground durF={p.durF}><Out durF={p.durF}><Drift durF={p.durF} amt={0.02}><Center><div style={{ textAlign: 'center' }}>
  <Rise at={p.events.vnd}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 140, letterSpacing: 2, color: INK }}>300,000,000 VND</div></Rise>
  <Rise at={p.events.usd}><div style={{ fontFamily: sans, fontWeight: 400, fontSize: 70, color: PINK, marginTop: 24 }}>≈ US$11,500</div></Rise>
</div></Center></Drift></Out></Ground>);

// THE CALENDAR: vertical timeline, rows placed by day (gap before DEC 6 is real); dates appear on the spoken words
const ROWS = [
  { k: 'nov13', d: 13, date: 'NOV 13', label: 'TREND STARTS' },
  { k: 'mid', d: 16, date: 'MID-NOV', label: 'BACK IN HOSPITAL', sub: '(not announced)' },
  { k: 'nov26', d: 26, date: 'NOV 26', label: 'HOME' },
  { k: 'nov27', d: 27.6, date: 'NOV 27', label: 'FINAL TIKTOK' },
  { k: 'dec6', d: 36, date: 'DEC 6', label: '' },
];
const yOf = (d) => 140 + (d - 13) * 36;
const Calendar = ({ p }) => {
  const f = useCurrentFrame(); const e = p.events; const X = 820;
  const lineH = e.start == null ? 1 : prog(f, e.start, e.start + 40, power3Out); const hide = p.hide || [];
  const br = e.bracket == null ? 0 : prog(f, e.bracket, e.bracket + 30, expoOut);
  const lit = e.light == null ? 0 : prog(f, e.light, e.light + 20, power3Out);
  return (<Ground durF={p.durF}><Out durF={p.durF} b={p.outB ?? 12}><Drift durF={p.durF} amt={0.02}>
    <div style={{ position: 'absolute', left: X, top: yOf(13) - 30, width: 2, height: (yOf(hide.includes('dec6') ? 28.6 : 36) - yOf(13) + 60) * lineH, background: 'rgba(255,255,255,0.18)' }} />
    {ROWS.filter((r) => !hide.includes(r.k)).map((r) => { const at = e[r.k]; const a = at == null ? 1 : prog(f, at, at + 16, power3Out); const isDec = r.k === 'dec6';
      const op = isDec ? a * (0.28 + 0.72 * lit) : a; const y = yOf(r.d);
      return <div key={r.k} style={{ position: 'absolute', top: y - 30, left: 0, width: 1920, height: 60, opacity: op, transform: `translateY(${(1 - a) * 16}px)` }}>
        <div style={{ position: 'absolute', right: 1920 - X + 50, top: 4, fontFamily: sans, fontWeight: 600, fontSize: 44, letterSpacing: 6, color: isDec ? (lit > 0 ? GOLD : INK) : INK }}>{r.date}</div>
        <div style={{ position: 'absolute', left: X - 9, top: 21, width: 20, height: 20, borderRadius: 10, background: isDec ? 'transparent' : INK, border: isDec ? `2px solid ${lit > 0 ? GOLD : INK}` : 'none' }} />
        <div style={{ position: 'absolute', left: X + 50, top: 8, fontFamily: sans, fontWeight: 400, fontSize: 38, letterSpacing: 5, color: INK }}>{r.label}{r.sub && <span style={{ fontWeight: 300, fontSize: 28, letterSpacing: 2, color: DIM, marginLeft: 18 }}>{r.sub}</span>}</div>
      </div>; })}
    {/* soft pink bracket NOV 13 -> NOV 27 */}
    <div style={{ position: 'absolute', left: X + 780, top: yOf(13) - 20, width: 26, height: (yOf(27.6) - yOf(13) + 40) * br, borderTop: `3px solid ${PINK}`, borderRight: `3px solid ${PINK}`, borderBottom: br > 0.98 ? `3px solid ${PINK}` : 'none', borderRadius: '0 14px 14px 0', opacity: 0.85 * br }} />
    <div style={{ position: 'absolute', left: X + 830, top: (yOf(13) + yOf(27.6)) / 2 - 22, fontFamily: sans, fontWeight: 500, fontSize: 28, letterSpacing: 6, color: PINK, opacity: br }}>HER HUSS HUSS<br />VIDEO</div>
  </Drift></Out></Ground>);
};

// ALIEN: plain white sans on black, held still through the 1 s silence, then blurs out; "not cringe / not overacting"; second "Alien." returns softly
const Alien = ({ p }) => {
  const f = useCurrentFrame(); const e = p.events;
  const b1 = prog(f, e.blur, e.blur + 18, power2In);               // first blur-out after the still hold
  const back = e.again == null ? 0 : prog(f, e.again - 2, e.again + 8, power3Out); const b2 = prog(f, p.durF - 22, p.durF, power2In);
  const blur = Math.max(b1 * (1 - back), b2) * 26; const shown = e.show == null ? 1 : prog(f, e.show - 1, e.show + 3, power3Out); const op = Math.max(1 - b1, back) * (1 - b2) * shown;
  const small = e.not == null ? 0 : prog(f, e.not, e.not + 14) * (1 - prog(f, e.again - 8, e.again, power2In));
  return (<AbsoluteFill style={{ background: '#000' }}><Center>
    <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 210, letterSpacing: 36, paddingLeft: 36, color: INK, filter: `blur(${blur}px)`, opacity: op }}>ALIEN</div></Center>
    <Center><div style={{ marginTop: 330, display: 'flex', gap: 70, opacity: small }}>
      {['not cringe', 'not overacting'].map((t, i) => <div key={t} style={{ fontFamily: sans, fontWeight: 300, fontSize: 40, letterSpacing: 6, color: DIM, opacity: prog(f, e.not + i * 22, e.not + i * 22 + 12) }}>{t}</div>)}</div></Center>
  </AbsoluteFill>);
};

// blurred grid of compilation thumbnails (S2: never playable, every face blurred)
const Grid = ({ p }) => {
  const f = useCurrentFrame(); const x = interpolate(f, [0, p.durF], [0, -120]); const a = fade(f, p.durF, 12, 12);
  return (<AbsoluteFill style={{ background: BG }}><AbsoluteFill style={{ opacity: a }}>
    <div style={{ position: 'absolute', left: 60 + x, top: 90, display: 'grid', gridTemplateColumns: 'repeat(5, 400px)', gap: 24 }}>
      {p.thumbs.map((t, i) => <div key={i} style={{ width: 400, height: 225, overflow: 'hidden', borderRadius: 10, opacity: prog(f, (i % 5) * 3, (i % 5) * 3 + 14) }}>
        <Img src={staticFile(t)} style={{ ...fill, objectFit: 'cover' }} /></div>)}</div>
    {p.label && <div style={{ position: 'absolute', left: 0, right: 0, bottom: 70, textAlign: 'center', fontFamily: sans, fontWeight: 500, fontSize: 26, letterSpacing: 8, color: DIM }}>{p.label}</div>}
  </AbsoluteFill></AbsoluteFill>);
};

// end card: portrait, ĐAN THY, gold dates, small line
const EndCard = ({ p }) => {
  const f = useCurrentFrame(); const e = p.events; const kb = 1 + 0.05 * prog(f, 0, p.durF, sineInOut);
  return (<AbsoluteFill style={{ background: BG }}><Out durF={p.durF} b={16}>
    <AbsoluteFill style={{ left: 0, width: 1060, overflow: 'hidden', opacity: prog(f, 0, 24) }}><Img src={staticFile(p.photo)} style={{ ...fill, objectFit: 'cover', objectPosition: p.pos || '50% 30%', transform: `scale(${kb})` }} /></AbsoluteFill>
    <AbsoluteFill style={{ background: `linear-gradient(270deg, ${BG} 0%, ${BG} 44%, rgba(14,11,16,0.7) 56%, rgba(14,11,16,0) 74%)` }} />
    <div style={{ position: 'absolute', left: 1120, top: 370, textAlign: 'center', width: 640 }}>
      <Rise at={e.name}><div style={{ fontFamily: serif, fontWeight: 500, fontSize: 124, letterSpacing: 6, color: INK }}>ĐAN THY</div></Rise>
      <Rise at={e.dates}><div style={{ fontFamily: sans, fontWeight: 400, fontSize: 46, letterSpacing: 12, color: GOLD, marginTop: 18 }}>2003 – 2026</div></Rise>
      <Line w={220 * prog(f, e.dates, e.dates + 24, expoOut)} />
      <Rise at={e.rip}><div style={{ fontFamily: serifItalic, fontWeight: 400, fontSize: 36, color: INK, marginTop: 30 }}>Rest in peace, Transition Queen</div></Rise>
    </div></Out></AbsoluteFill>);
};
// end screen (last 20 s): dark and quiet, subscribe + one video
const EndScreen = ({ p }) => {
  const f = useCurrentFrame(); const a = prog(f, 0, 30) * (1 - prog(f, p.durF - 40, p.durF, power2In));
  return (<Ground durF={p.durF}><AbsoluteFill style={{ opacity: a }}>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 120, textAlign: 'center', fontFamily: serif, fontWeight: 500, fontSize: 64, letterSpacing: 8, color: INK }}>SENPAI</div>
    <div style={{ position: 'absolute', left: 0, right: 0, top: 210, textAlign: 'center', fontFamily: sans, fontWeight: 300, fontSize: 28, letterSpacing: 4, color: DIM }}>In memory of Đan Thy, 2003 – 2026</div>
    <div style={{ position: 'absolute', left: 300, top: 400, width: 380, height: 380, borderRadius: 190, border: '2px solid rgba(255,255,255,0.14)' }} />
    <div style={{ position: 'absolute', left: 820, top: 365, width: 800, height: 450, borderRadius: 14, border: '2px solid rgba(255,255,255,0.14)' }} />
  </AbsoluteFill></Ground>);
};

export const PreRoll = (p) => {
  const M = { chapter: Chapter, huss: Huss, comments: Comments, novgrid: NovGrid, namecard: NameCard, counter: Counter, award: Award, text: TextCard,
    quote: Quote, risk: Risk, cost: Cost, calendar: Calendar, alien: Alien, grid: Grid, feed: Feed, endcard: EndCard, endscreen: EndScreen };
  const C = M[p.piece]; return C ? <C p={p} /> : <AbsoluteFill style={{ background: '#f0f' }} />;
};
