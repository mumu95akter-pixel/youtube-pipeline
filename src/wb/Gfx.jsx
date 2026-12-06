// Live graphics for the Warren Buffett video. Every figure is the narration's own (C5). Max 3 animating layers each.
import React from 'react';
import { AbsoluteFill, Img, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { sans, serif, mono, INK, MUTE, GOLD, TEAL, AMBER, LINE, PAPER_INK, Ground, Drift, Center, Rule, Words, Paper, syncTimes,
  prog, env, maskY, p3, expo, p2in, back, sine, expoIO, clamp, money } from './kit.jsx';

const nrm = (w) => (w || '').toLowerCase().normalize('NFKD').replace(/[^a-z0-9%.]/g, '').replace(/\.$/, '');
// frame (slot-local) of the k-th spoken word matching w; fallback d
export const wf = (s, w, d = 6, k = 0) => { const h = (s.words || []).filter((x) => nrm(x.w) === nrm(w)); return h[k] ? Math.max(0, h[k].f - 2) : d; };
const fill = { width: '100%', height: '100%' };
const Label = ({ children, color = MUTE, size = 26, style }) => <div style={{ fontFamily: mono, fontSize: size, letterSpacing: size * 0.22, color, textTransform: 'uppercase', ...style }}>{children}</div>;
// "$157B" / "$2.61" / "40%" / "$31,500" -> animated number landing at frame `land`
const parse = (v) => { const m = String(v).match(/^([^\d]*)([\d,]*\.?\d+)(.*)$/); return m ? { pre: m[1], num: +m[2].replace(/,/g, ''), raw: m[2], suf: m[3] } : null; };
export const Count = ({ v, f, a, land, ease = sine, style }) => {
  const p = parse(v); if (!p) return <span style={style}>{v}</span>;
  // C5: a fast linear run that snaps to the exact figure 4 frames early, so no near-miss figure ($150B/$156B…) ever holds on screen
  const st = Math.max(a, land - 16), snap = land - 4;
  const x = p.num * interpolate(f, [st, Math.max(st + 1, snap)], [0, 1], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }); const dec = (p.raw.split('.')[1] || '').length;
  const s = x.toLocaleString('en-US', { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: p.raw.includes(',') });
  // before the run starts the exact figure is laid out but invisible: no '$0B' or other near-miss value is ever readable
  return <span style={{ fontVariantNumeric: 'tabular-nums', ...style, opacity: f < st ? 0 : style?.opacity }}>{p.pre}{f >= snap ? p.raw : s}{p.suf}</span>;
};

// ---------- HOOK ----------
// split screen: "Given away|$66B|teal||Still in his name|$157B|gold"
const Split = ({ s }) => {
  const f = useCurrentFrame(); const [L, R] = s.arg.split('||').map((x) => x.split('|'));
  // spec order: "value|label" per side (left teal = given away, right gold = still his); label-first also accepted
  const side = (parts, i) => {
    const vf = /^\$?\d/.test(parts[0]); const val = vf ? parts[0] : parts[1]; const lab = vf ? parts[1] : parts[0]; const col = parts[2] || (i ? 'gold' : 'teal');
    const num = parse(val);
    const land = 18 + i * 10;                        // C5: both figures land early and hold (the spoken '$66 billion' comes at the slot's very end)
    const a = prog(f, i * 5, i * 5 + 16, p3);
    return (<div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', justifyContent: 'center', borderLeft: i ? `2px solid ${LINE}` : 'none', opacity: a * env(f, s.durF, 1, 10) }}>
      <Label size={30} color={col === 'teal' ? TEAL : col === 'amber' ? AMBER : GOLD}>{lab}</Label>
      <div style={{ height: 24 }} />
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 210, lineHeight: 1, color: col === 'teal' ? TEAL : col === 'amber' ? AMBER : GOLD, transform: `scale(${0.9 + 0.1 * prog(f, land - 6, land + 6, back)})` }}>
        <Count v={val} f={f} a={i * 5 + 2} land={land} /></div>
    </div>);
  };
  return <Ground durF={s.durF} tone={s.tone || 'navy'}><Drift durF={s.durF} amt={0.02}><AbsoluteFill style={{ flexDirection: 'row' }}>{[L, R].map(side)}</AbsoluteFill></Drift></Ground>;
};
// four foundation names flash on "four foundations run by his own children"
const FOUND = ['Susan Thompson Buffett Foundation', 'Sherwood Foundation', 'Howard G. Buffett Foundation', 'NoVo Foundation'];
const Four = ({ s }) => {
  const f = useCurrentFrame(); const t0 = wf(s, 'four', 4);
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', gap: 26, alignItems: 'center' }}>
    {FOUND.map((n, i) => { const a = prog(f, t0 + i * 3, t0 + i * 3 + 10, back);
      return <div key={i} style={{ fontFamily: sans, fontWeight: 700, fontSize: 70, color: INK, opacity: Math.min(1, a) * env(f, s.durF, 1, 8), transform: `translateY(${(1 - a) * 40}px)` }}>{n}</div>; })}
    <div style={{ height: 10 }} />
    <Label size={30} color={GOLD} style={{ opacity: prog(f, t0 + 16, t0 + 28, p3) * env(f, s.durF, 1, 8) }}>run by his own children</Label>
  </div></Center></Ground>);
};
// three silhouettes ("who decides"); |reveal fills them with the children's photos as their names are spoken
const Person = ({ w = 300, h = 400, col = 'rgba(242,237,228,0.14)' }) => (<div style={{ width: w, height: h, position: 'relative' }}>
  <div style={{ position: 'absolute', left: w * 0.31, top: h * 0.06, width: w * 0.38, height: w * 0.38, borderRadius: '50%', background: col }} />
  <div style={{ position: 'absolute', left: w * 0.12, top: h * 0.42, width: w * 0.76, height: h * 0.58, borderRadius: `${w * 0.38}px ${w * 0.38}px 0 0`, background: col }} /></div>);
const Silhouettes = ({ s }) => {
  const f = useCurrentFrame(); const [mode, caption] = s.arg.split('|'); const names = ['Susie', 'Howard', 'Peter']; const ages = ['73', '71', '68'];
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.03}><Center><div style={{ display: 'flex', gap: 90 }}>
    {names.map((n, i) => { const a = prog(f, i * 4, i * 4 + 16, p3); const at = mode === 'reveal' ? wf(s, n, 10 + i * Math.min(30, Math.floor((s.durF - 40) / 3))) : 1e9; const r = prog(f, at, at + 12, p3);
      return (<div key={i} style={{ width: 340, textAlign: 'center', opacity: a * env(f, s.durF, 1, 10), transform: `translateY(${(1 - a) * 30}px)` }}>
        <div style={{ width: 340, height: 440, position: 'relative', overflow: 'hidden', border: `2px solid ${r > 0.5 ? GOLD : LINE}` }}>
          <AbsoluteFill style={{ justifyContent: 'flex-end', alignItems: 'center' }}><Person w={300} h={400} /></AbsoluteFill>
          {mode === 'reveal' && s.photos && <AbsoluteFill style={{ opacity: r }}><Img src={staticFile(s.photos[i])} style={{ ...fill, objectFit: 'cover', objectPosition: '50% 25%', transform: `scale(${1.04 - 0.04 * r})` }} /></AbsoluteFill>}
        </div>
        <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 40, color: INK, marginTop: 18, opacity: mode === 'reveal' ? r : 0.0 }}>{n}{mode === 'reveal' ? `, ${ages[i]}` : ''}</div>
      </div>); })}
  </div></Center>
  {caption && <div style={{ position: 'absolute', left: 0, right: 0, bottom: 90, textAlign: 'center' }}><Label size={34} color={GOLD} style={{ opacity: prog(f, 10, 26, p3) * env(f, s.durF, 1, 10) }}>{caption}</Label></div>}
  </Drift></Ground>);
};

// ---------- DOCUMENT REVEALS (recreated, labelled) ----------
const DOCS = {
  pledge: { head: 'The Giving Pledge · Letter from Warren Buffett · 2010', tag: 'Recreated from givingpledge.org',
    body: 'Moreover, *more than 99%* of my wealth will go to philanthropy during my lifetime or at death.', hl: ['99%', 'percent'] },
  wsj: { head: 'The Wall Street Journal · 2024', tag: 'As reported',
    body: 'Nearly all of his remaining fortune will go to *a new charitable trust,* run by his three children after his death.|Rule: all three must agree on every grant.', hl: ['trust'] },
  july: { head: "Buffett's note · July 2026", tag: 'Summary',
    body: 'Remaining Berkshire shares go to *four foundations,* one way or the other,|by December 31, 2034.', hl: ['four'] },
  nov: { head: 'Thanksgiving note · November 16, 2026', tag: 'Summary',
    body: 'He repeated the plan:|*four foundations,* by December 31, 2034.', hl: ['repeated'] },
  f990: { head: 'Form 990-PF · Return of Private Foundation', tag: 'IRS form, recreated',
    body: 'Grants reported every year.|Minimum payout: *5% of assets* every year.', hl: ['5', 'percent'] },
  kindness: { head: "Buffett's last public note · November 2026", tag: 'Summary',
    body: 'Much of his good fortune came from people who were *kind to him* and expected nothing in return.', hl: ['kindness', 'kind'] },
};
const Doc = ({ s }) => {
  const f = useCurrentFrame(); const d = DOCS[s.arg]; const a = prog(f, 0, 18, expo);
  const hlAt = d.hl.map((w) => wf(s, w, -1)).filter((x) => x >= 0)[0] ?? 22; const h = prog(f, hlAt, hlAt + 14, sine);
  const parts = d.body.split('|');
  return (<Ground durF={s.durF} tone={s.tone || 'navy'}><Drift durF={s.durF} amt={0.025}><Center>
    <Paper style={{ width: 1320, padding: '70px 96px 80px', transform: `translateY(${(1 - a) * 120}px) rotate(${-0.8 + 0.8 * a}deg)`, opacity: Math.min(1, a * 1.3) * env(f, s.durF, 1, 10) }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', fontFamily: mono, fontSize: 21, letterSpacing: 3, color: '#5f584d', textTransform: 'uppercase', gap: 30 }}><span>{d.head}</span><span style={{ color: '#8a8173' }}>{d.tag}</span></div>
      <div style={{ height: 2, background: '#bcb19d', margin: '22px 0 40px' }} />
      {parts.map((p, i) => (<div key={i} style={{ fontFamily: serif, fontWeight: 600, fontSize: 60, lineHeight: 1.3, marginTop: i ? 26 : 0, color: PAPER_INK }}>
        {p.split(/(\*[^*]+\*)/).map((t, j) => t.startsWith('*')
          ? <span key={j} style={{ backgroundImage: `linear-gradient(rgba(212,174,92,0.55), rgba(212,174,92,0.55))`, backgroundSize: `${h * 100}% 100%`, backgroundRepeat: 'no-repeat', padding: '0 6px' }}>{t.slice(1, -1)}</span>
          : <span key={j}>{t}</span>)}</div>))}
    </Paper></Center></Drift></Ground>);
};
// quote card: "text|who|when"
const Quote = ({ s }) => {
  const f = useCurrentFrame(); const [q, who, when] = s.arg.split('|'); const txt = `“${q}”`; const n = q.split(' ').length;
  return (<Ground durF={s.durF} tone={s.tone || 'navy'}><Drift durF={s.durF} amt={0.025}><Center><div style={{ maxWidth: 1560, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
    <Words id={'q' + s.startF} text={txt} size={n > 9 ? 80 : n > 5 ? 96 : 120} family={serif} weight={600} durF={s.durF} timesF={syncTimes(txt, s.words)} />
    <Rule w={240 * prog(f, 10, 30, expo)} style={{ margin: '40px 0 22px' }} />
    <Label size={28} color={GOLD} style={{ opacity: prog(f, 14, 28, p3) * env(f, s.durF, 1, 10) }}>{who}{when ? ` · ${when}` : ''}</Label>
  </div></Center></Drift></Ground>);
};
const Kinetic = ({ s }) => { const n = s.arg.replace(/\|/g, ' ').split(/\s+/).length;
  return (<Ground durF={s.durF} tone={s.tone || 'navy'}><Drift durF={s.durF}><Center><Words id={'k' + s.startF} text={s.arg} size={n > 6 ? 104 : 140} durF={s.durF} timesF={syncTimes(s.arg, s.words)} weight={800} /></Center></Drift></Ground>); };
// "500 pages a day": a stack of pages builds while the number counts
const Books = ({ s }) => {
  const f = useCurrentFrame(); const land = wf(s, '500', 20) + 6;
  return (<Ground durF={s.durF} tone="warm"><Drift durF={s.durF} amt={0.03}><AbsoluteFill style={{ flexDirection: 'row', alignItems: 'center', justifyContent: 'center', gap: 140 }}>
    <div style={{ width: 460, height: 640, position: 'relative' }}>
      {Array.from({ length: 16 }, (_, i) => { const a = prog(f, 2 + i * 2, 12 + i * 2, back); return <div key={i} style={{ position: 'absolute', left: 20 + ((i * 37) % 28) - 14, bottom: i * 38, width: 420, height: 32,
        background: ['#e9e1cf', '#d8ccb2', '#c9b994', '#efe8d8'][i % 4], border: '1px solid #a89878', opacity: Math.min(1, a), transform: `translateY(${(1 - a) * -200}px) rotate(${((i * 13) % 7) - 3}deg)` }} />; })}
    </div>
    <div style={{ opacity: env(f, s.durF, 10, 10) }}>
      <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 260, lineHeight: 1, color: GOLD }}><Count v="500" f={f} a={4} land={land} /></div>
      <Label size={40} color={INK}>pages of reading a day</Label>
      <Label size={30} style={{ marginTop: 26, opacity: prog(f, wf(s, 'email', 60), wf(s, 'email', 60) + 10, p3) }}>no email</Label>
    </div></AbsoluteFill></Drift></Ground>);
};

// ---------- PLAN ----------
// flow chart built step by step: arg = stage 1..5 (5 = dotted "?" link highlighted)
const Box = ({ title, sub, a, x, y, w = 460, col = INK, dim, fs = 50 }) => (<div style={{ position: 'absolute', left: x - w / 2, top: y - 80, width: w, height: 160, border: `2px solid ${col}`, background: 'rgba(10,20,36,0.9)',
  display: 'flex', flexDirection: 'column', justifyContent: 'center', alignItems: 'center', opacity: Math.min(1, a) * (dim ? 0.45 : 1), transform: `scale(${0.85 + 0.15 * Math.min(1, a)})` }}>
  <div style={{ fontFamily: sans, fontWeight: 800, fontSize: fs, color: col, whiteSpace: 'nowrap' }}>{title}</div>{sub && <div style={{ fontFamily: mono, fontSize: 22, letterSpacing: 3, color: MUTE, marginTop: 8, textAlign: 'center' }}>{sub}</div>}</div>);
const Arrow = ({ x1, x2, y, a, dotted, col = GOLD }) => (<div style={{ position: 'absolute', left: x1, top: y - 2, width: (x2 - x1) * a, height: 4, overflow: 'hidden' }}>
  <div style={{ width: x2 - x1, height: 4, background: dotted ? `repeating-linear-gradient(90deg, ${col} 0 18px, transparent 18px 32px)` : col }} /></div>);
const Flow = ({ s }) => {
  const f = useCurrentFrame(); const st = +s.arg; const fresh = (k) => (st === k ? prog(f, 4, 22, back) : st > k ? 1 : 0);
  const q = st >= 5 ? prog(f, wf(s, 'links', 10), wf(s, 'links', 10) + 14, p3) : 0;
  const X = [210, 690, 1210, 1700]; const Y = 470;
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.02}><AbsoluteFill style={{ opacity: env(f, s.durF, 1, 10) }}>
    <Box title="BUFFETT" sub="the shares" a={fresh(1) || 1} x={X[0]} y={Y} w={300} col={INK} />
    {st >= 2 && <><Arrow x1={X[0] + 150} x2={X[1] - 210} y={Y} a={fresh(2)} /><Box title="TRUST" sub="run by his three children" a={fresh(2)} x={X[1]} y={Y} w={420} col={GOLD} />
      <div style={{ position: 'absolute', left: X[1] - 230, top: Y + 110, width: 460, textAlign: 'center', opacity: prog(f, 18, 34, p3) * (st === 2 ? 1 : 1) }}><Label size={26} color={GOLD}>all three must agree</Label></div></>}
    {st >= 3 && <><Arrow x1={X[1] + 210} x2={X[2] - 220} y={Y} a={st >= 5 ? 1 : fresh(3)} dotted={st >= 5} col={st >= 5 ? AMBER : GOLD} />
      <Box title="4 FOUNDATIONS" sub="by Dec 31, 2034" a={fresh(3)} x={X[2]} y={Y} w={440} col={TEAL} /></>}
    {st >= 4 && <><Arrow x1={X[2] + 220} x2={X[3] - 170} y={Y} a={fresh(4)} col={TEAL} /><Box title="THE WORLD" sub="grants" a={fresh(4)} x={X[3]} y={Y} w={340} col={INK} fs={44} /></>}
    {st >= 5 && <div style={{ position: 'absolute', left: (X[1] + X[2]) / 2 - 60, top: Y - 190, width: 120, height: 120, borderRadius: '50%', border: `3px solid ${AMBER}`, display: 'flex', alignItems: 'center', justifyContent: 'center',
      fontFamily: sans, fontWeight: 800, fontSize: 80, color: AMBER, opacity: q, transform: `scale(${0.6 + 0.4 * q})` }}>?</div>}
    {st >= 5 && <div style={{ position: 'absolute', left: 0, right: 0, top: Y + 230, textAlign: 'center', opacity: q }}><Label size={28} color={AMBER}>the full text linking the two is not public</Label></div>}
  </AbsoluteFill></Drift></Ground>);
};
// four foundation cards; the one being described lights up (arg: 0-3), the others stay dim
const FC = [['Susan Thompson Buffett Foundation', 'Named for his late first wife', 'Reproductive health · College scholarships'],
  ['Sherwood Foundation', 'Run by his daughter Susie', 'Early childhood education · Omaha nonprofits'],
  ['Howard G. Buffett Foundation', 'Run by his son Howard', 'Food security · Conflict · Migration'],
  ['NoVo Foundation', 'Run by his son Peter', 'Women and girls · Indigenous communities']];
const FCards = ({ s }) => {
  const f = useCurrentFrame(); const k = +s.arg; const first = k === 0;
  return (<Ground durF={s.durF}><Center><div style={{ display: 'flex', gap: 34 }}>
    {FC.map(([n, who, cause], i) => { const a = first ? prog(f, i * 3, i * 3 + 14, back) : 1; const on = i === k; const lit = on ? prog(f, 0, 10, p3) : i < k ? 1 : 0;
      return (<div key={i} style={{ width: 410, height: 560, padding: '44px 34px', border: `2px solid ${on ? GOLD : LINE}`, background: on ? 'rgba(212,174,92,0.08)' : 'rgba(255,255,255,0.02)',
        opacity: Math.min(1, a) * (on ? 1 : i < k ? 0.62 : 0.4) * env(f, s.durF, 1, k === 3 ? 10 : 0), transform: `translateY(${(1 - Math.min(1, a)) * 60 - (on ? 14 * lit : 0)}px)` }}>
        <Label size={22} color={on ? GOLD : MUTE}>{`0${i + 1}`}</Label>
        <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 46, lineHeight: 1.1, color: INK, marginTop: 18 }}>{n}</div>
        <Rule w={120} style={{ margin: '28px 0' }} color={on ? GOLD : LINE} />
        <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 30, color: INK }}>{who}</div>
        <div style={{ fontFamily: sans, fontSize: 28, lineHeight: 1.35, color: MUTE, marginTop: 20 }}>{cause}</div></div>); })}
  </div></Center></Ground>);
};
// countdown to Dec 31, 2034; |rate adds "over $15B a year" with 10 yearly blocks
const Countdown = ({ s }) => {
  const f = useCurrentFrame(); const rate = s.arg === 'rate'; const a = prog(f, 0, 16, expo);
  const yrs = Array.from({ length: 10 }, (_, i) => i); const land = rate ? wf(s, '$15', 20) + 6 : 0;
  return (<Ground durF={s.durF} tone="cold"><Drift durF={s.durF} amt={0.02}><Center><div style={{ textAlign: 'center', opacity: env(f, s.durF, 1, 10) }}>
    <Label size={30} color={MUTE}>Deadline</Label>
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 170, color: INK, letterSpacing: 4, transform: `translateY(${(1 - a) * 40}px)`, opacity: a }}>DEC 31, 2034</div>
    <div style={{ display: 'flex', gap: 14, justifyContent: 'center', marginTop: 40 }}>
      {yrs.map((i) => { const b = prog(f, 8 + i * 3, 20 + i * 3, sine); return <div key={i} style={{ width: 110, height: 70, border: `2px solid ${GOLD}`, position: 'relative', opacity: 0.35 + 0.65 * b }}>
        <div style={{ position: 'absolute', left: 0, bottom: 0, width: '100%', height: `${(rate ? prog(f, land - 20 + i * 2, land + i * 2, sine) : 0) * 100}%`, background: GOLD }} />
        <div style={{ position: 'absolute', inset: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: mono, fontSize: 20, color: rate ? '#0a1424' : MUTE }}>YR {i + 1}</div></div>; })}
    </div>
    <Label size={30} color={MUTE} style={{ marginTop: 26 }}>10 years after the estate is settled</Label>
    {rate && <div style={{ marginTop: 34, fontFamily: sans, fontWeight: 800, fontSize: 96, color: GOLD, transform: `scale(${0.9 + 0.1 * prog(f, land - 6, land + 6, back)})`, opacity: prog(f, land - 14, land, p3) }}>
      OVER <Count v="$15B" f={f} a={land - 14} land={land} /> A YEAR</div>}
  </div></Center></Drift></Ground>);
};

// ---------- TAX ----------
// equation builds: 1 = $157B, 2 = × 40% (above a $15M exemption), 3 = = $63B
const Equation = ({ s }) => {
  const f = useCurrentFrame(); const st = +s.arg;
  const piece = (k, node) => { const a = st === k ? prog(f, 4, 20, back) : st > k ? 1 : 0; return <div style={{ opacity: Math.min(1, a), transform: `translateY(${(1 - Math.min(1, a)) * 50}px)` }}>{node}</div>; };
  const l1 = st === 1 ? wf(s, '$157', 10) + 8 : 0; const l3 = st === 3 ? wf(s, '$63', 20) + 6 : 0;
  return (<Ground durF={s.durF} tone="cold"><Drift durF={s.durF} amt={0.02}><Center><div style={{ opacity: env(f, s.durF, 1, 10), textAlign: 'center' }}>
    <div style={{ display: 'flex', alignItems: 'center', gap: 50, fontFamily: sans, fontWeight: 800, fontSize: 170 }}>
      {piece(1, <span style={{ color: GOLD }}>{st === 1 ? <Count v="$157B" f={f} a={2} land={l1} /> : '$157B'}</span>)}
      {st >= 2 && piece(2, <span style={{ color: INK }}>× 40%</span>)}
      {st >= 3 && piece(3, <span style={{ color: INK }}>= <span style={{ color: GOLD }}>{st === 3 ? <Count v="$63B" f={f} a={4} land={l3} /> : '$63B'}</span></span>)}
    </div>
    <div style={{ display: 'flex', justifyContent: 'center', gap: 120, marginTop: 30 }}>
      <Label size={28}>fortune at death</Label>{st >= 2 && <Label size={28} style={{ opacity: prog(f, st === 2 ? wf(s, 'exemption', 30) : 0, (st === 2 ? wf(s, 'exemption', 30) : 0) + 12, p3) }}>top estate tax rate · above a $15M exemption</Label>}
    </div></div></Center></Drift></Ground>);
};
// the $63B bar falls to $0 on "erases"
const Erase = ({ s }) => {
  const f = useCurrentFrame(); const t = wf(s, 'erases', 30); const k = prog(f, t, t + 22, sine); const v = Math.round(63 * (1 - k));
  return (<Ground durF={s.durF} tone="cold"><Drift durF={s.durF} amt={0.02}><AbsoluteFill style={{ opacity: env(f, s.durF, 12, 10) }}>
    <div style={{ position: 'absolute', left: 260, top: 230 }}><Label size={30}>estate tax bill</Label></div>
    <div style={{ position: 'absolute', left: 260, top: 300, width: 1400, height: 160, border: `2px solid ${LINE}` }}><div style={{ width: `${100 * (1 - k)}%`, height: '100%', background: GOLD }} /></div>
    <div style={{ position: 'absolute', left: 260, top: 500, fontFamily: sans, fontWeight: 800, fontSize: 150, color: k > 0.98 ? TEAL : GOLD }}>${v}B</div>
    <div style={{ position: 'absolute', left: 260, top: 700, opacity: prog(f, wf(s, 'charity', 6), wf(s, 'charity', 6) + 12, p3) }}><Label size={34} color={TEAL}>gift to charity · deductible</Label></div>
  </AbsoluteFill></Drift></Ground>);
};
// Tait's range $33B-$56B against the simple $63B
const Range = ({ s }) => {
  const f = useCurrentFrame(); const X = (b) => 200 + (b / 70) * 1520; const a = prog(f, wf(s, '$33', 10), wf(s, '$56', 30) + 6, sine);
  return (<Ground durF={s.durF} tone="cold"><Drift durF={s.durF} amt={0.02}><AbsoluteFill style={{ opacity: env(f, s.durF, 10, 10) }}>
    <div style={{ position: 'absolute', left: 200, top: 250 }}><Label size={30}>estimates of the estate tax saved</Label></div>
    <div style={{ position: 'absolute', left: 200, top: 520, width: 1520, height: 4, background: LINE }} />
    {[0, 10, 20, 30, 40, 50, 60, 70].map((b) => <div key={b} style={{ position: 'absolute', left: X(b) - 40, top: 600, width: 80, textAlign: 'center', fontFamily: mono, fontSize: 22, color: MUTE }}>${b}B</div>)}
    <div style={{ position: 'absolute', left: X(33), top: 470, width: (X(56) - X(33)) * a, height: 100, background: 'rgba(111,169,162,0.75)' }} />
    <div style={{ position: 'absolute', left: X(33), top: 360, fontFamily: sans, fontWeight: 800, fontSize: 70, color: TEAL, opacity: prog(f, wf(s, '$33', 10), wf(s, '$33', 10) + 10, p3) }}>$33B – $56B</div>
    <div style={{ position: 'absolute', left: X(33), top: 680, opacity: prog(f, wf(s, 'tait', 6), wf(s, 'tait', 6) + 12, p3) }}><Label size={26} color={TEAL}>Allison Tait · law professor</Label></div>
    <div style={{ position: 'absolute', left: X(63) - 2, top: 440, width: 4, height: 160, background: GOLD }} />
    <div style={{ position: 'absolute', left: X(63) - 120, top: 372, width: 240, textAlign: 'center', fontFamily: sans, fontWeight: 800, fontSize: 52, color: GOLD }}>$63B</div>
    <div style={{ position: 'absolute', left: X(63) - 160, top: 336, width: 320, textAlign: 'center' }}><Label size={22} color={GOLD}>simple math</Label></div>
  </AbsoluteFill></Drift></Ground>);
};
// stepped-up basis: price at purchase -> price at death -> reset
const StepUp = ({ s }) => {
  const f = useCurrentFrame(); const tr = wf(s, 'reset', 40); const a = prog(f, 4, 30, sine); const r = prog(f, tr, tr + 16, back);
  const bar = (h, col, lab, sub, x, p) => (<div style={{ position: 'absolute', left: x, bottom: 240, width: 320, textAlign: 'center' }}>
    <div style={{ height: h * p, background: col, marginBottom: 20 }} /><Label size={26} color={INK}>{lab}</Label><Label size={22} style={{ marginTop: 8 }}>{sub}</Label></div>);
  return (<Ground durF={s.durF} tone="cold"><Drift durF={s.durF} amt={0.02}><AbsoluteFill style={{ opacity: env(f, s.durF, 10, 10) }}>
    <div style={{ position: 'absolute', left: 200, top: 120 }}><Label size={30}>stepped-up basis</Label></div>
    {bar(50, MUTE, 'Price paid', 'decades ago', 270, a)}
    {bar(440, GOLD, 'Value at death', 'gain on paper', 800, a)}
    <div style={{ position: 'absolute', left: 800, bottom: 330, width: 320, height: 440 * a, border: `3px dashed ${AMBER}`, opacity: 1 - r }} />
    {bar(440, TEAL, 'New basis', 'reset on the day he died', 1330, r)}
    <div style={{ position: 'absolute', left: 1160, top: 520, fontFamily: sans, fontWeight: 800, fontSize: 90, color: TEAL, opacity: r }}>→</div>
  </AbsoluteFill></Drift></Ground>);
};

// ---------- GATES ----------
// "$47B since 2006": the yearly bar grows 2006->2025 and stops; 2026 shows 0 in red-amber
const Gates47 = ({ s }) => {
  const f = useCurrentFrame(); const yrs = Array.from({ length: 21 }, (_, i) => 2006 + i); const land = wf(s, '$47', 30) + 6;
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.02}><AbsoluteFill style={{ opacity: env(f, s.durF, 10, 10) }}>
    <div style={{ position: 'absolute', left: 180, top: 140 }}><Label size={30}>Buffett's gifts to the Gates Foundation</Label></div>
    <div style={{ position: 'absolute', left: 180, top: 200, fontFamily: sans, fontWeight: 800, fontSize: 150, color: TEAL }}><Count v="$47B" f={f} a={4} land={land} /><span style={{ fontSize: 60, color: INK }}> since 2006</span></div>
    {yrs.map((y, i) => { const g = prog(f, 4 + i * 2, 16 + i * 2, sine); const last = y === 2026;
      return <div key={y} style={{ position: 'absolute', left: 180 + i * 75, bottom: 180, width: 56, textAlign: 'center' }}>
        <div style={{ height: last ? 4 : (110 + i * 9) * g, background: last ? AMBER : TEAL, marginBottom: 12 }} />
        {(i % 5 === 0 || last) && <div style={{ fontFamily: mono, fontSize: 20, color: last ? AMBER : MUTE }}>{y}</div>}</div>; })}
  </AbsoluteFill></Drift></Ground>);
};
// recreated report card, outlet named, no outlet branding: "OUTLET|text|side"
const Headline = ({ s }) => {
  const f = useCurrentFrame(); const [outlet, text, kind] = s.arg.split('|'); const a = prog(f, 0, 16, expo);
  return (<Ground durF={s.durF} tone="dark"><Drift durF={s.durF} amt={0.02}><Center>
    <div style={{ width: 1440, padding: '60px 80px', borderLeft: `6px solid ${kind === 'denial' ? TEAL : INK}`, background: 'rgba(255,255,255,0.04)', opacity: a * env(f, s.durF, 1, 10), transform: `translateX(${(1 - a) * 80}px)` }}>
      <Label size={26} color={kind === 'denial' ? TEAL : GOLD}>{outlet}</Label>
      <div style={{ height: 24 }} />
      <Words id={'h' + s.startF} text={text} size={66} family={serif} weight={600} durF={s.durF} timesF={syncTimes(text, s.words)} />
    </div></Center></Drift></Ground>);
};
// timeline: 2006 pledge -> 2024 trust plan -> July 2026 -> Nov 2026 -> Dec 1 2026 -> Dec 31 2034
const TL = [['2006', 'Pledge begins'], ['2024', 'Trust plan'], ['JUL 2026', '$6B · Gates 0'], ['NOV 2026', '$5.5B · Gates 0'], ['DEC 1, 2026', 'His death'], ['DEC 31, 2034', 'Deadline']];
const Timeline = ({ s }) => {
  const f = useCurrentFrame(); const W = 1600; const step = Math.max(6, Math.floor((s.durF - 30) / TL.length));
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: env(f, s.durF, 1, 10) }}>
    <div style={{ position: 'absolute', left: 160, top: 540, width: W * prog(f, 0, step * TL.length, sine), height: 3, background: GOLD }} />
    {TL.map(([d, t], i) => { const a = prog(f, i * step, i * step + 12, back); const x = 160 + (W / (TL.length - 1)) * i; const last = i === TL.length - 1;
      return <div key={i} style={{ position: 'absolute', left: x - 160, top: i % 2 ? 580 : 330, width: 320, textAlign: 'center', opacity: Math.min(1, a), transform: `translateY(${(1 - Math.min(1, a)) * (i % 2 ? 30 : -30)}px)` }}>
        <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 40, color: last ? GOLD : INK }}>{d}</div><Label size={22} style={{ marginTop: 8 }}>{t}</Label></div>; })}
    {TL.map((_, i) => <div key={'d' + i} style={{ position: 'absolute', left: 160 + (W / (TL.length - 1)) * i - 9, top: 532, width: 18, height: 18, borderRadius: 9, background: i === TL.length - 1 ? GOLD : INK, opacity: prog(f, i * step, i * step + 6, p3) }} />)}
  </AbsoluteFill></Ground>);
};

// ---------- CLOSE ----------
const Verdict = ({ s }) => {
  const f = useCurrentFrame(); const rows = [['PROMISE', '✓', TEAL, 'promise'], ['PLAN', '✓', TEAL, 'plan'], ['FINISHED FACT', '✗', AMBER, 'finished']];
  const ny = wf(s, 'not', -1);
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.02}><Center><div style={{ opacity: env(f, s.durF, 1, 10) }}>
    {rows.map(([t, m, c, w], i) => { const at = wf(s, w, 8 + i * 30); const a = prog(f, at, at + 12, back);
      return <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 50, margin: '26px 0', opacity: Math.min(1, a), transform: `translateX(${(1 - Math.min(1, a)) * -60}px)` }}>
        <div style={{ width: 760, fontFamily: sans, fontWeight: 800, fontSize: 96, color: INK }}>{t}</div>
        <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 110, color: c }}>{m}</div>
        {i === 2 && ny >= 0 && <div style={{ fontFamily: sans, fontWeight: 700, fontSize: 64, color: AMBER, opacity: prog(f, ny, ny + 10, p3) }}>not yet</div>}</div>; })}
  </div></Center></Drift></Ground>);
};
// big "$157B" (callback to the Hook): arg "caption" adds the Class A close, "waiting" adds WAITING
const Big157 = ({ s }) => {
  const f = useCurrentFrame(); const land = wf(s, '$157', 14) + 8; const cap = s.arg === 'caption';
  return (<Ground durF={s.durF}><Drift durF={s.durF} amt={0.025}><Center><div style={{ textAlign: 'center', opacity: env(f, s.durF, 1, 10) }}>
    <div style={{ fontFamily: sans, fontWeight: 800, fontSize: 300, lineHeight: 1, color: GOLD }}><Count v="$157B" f={f} a={2} land={land} ease={sine} /></div>
    {cap ? <Label size={30} color={INK} style={{ marginTop: 40, opacity: prog(f, land, land + 14, p3) }}>Berkshire Class A closed at $859,800 on Dec 1, 2026</Label>
      : <div style={{ fontFamily: mono, fontSize: 64, letterSpacing: 30, color: INK, marginTop: 40, opacity: prog(f, 10, 30, p3) }}>WAITING</div>}
  </div></Center></Drift></Ground>);
};
// final line card over the opening portrait (holds longest; expo.inOut)
const Final = ({ s }) => {
  const f = useCurrentFrame(); const kb = 1.03 + 0.05 * prog(f, 0, s.durF, (x) => x); const t = prog(f, 6, 40, expoIO);
  return (<AbsoluteFill style={{ background: '#05090f' }}>
    <AbsoluteFill style={{ left: 760, transform: `scale(${kb})`, transformOrigin: '60% 40%' }}><Img src={staticFile(s.photo)} style={{ ...fill, objectFit: 'cover', objectPosition: '40% 25%' }} /></AbsoluteFill>
    <AbsoluteFill style={{ background: 'linear-gradient(90deg, #05090f 0%, #05090f 40%, rgba(5,9,15,0.6) 56%, rgba(5,9,15,0) 76%)' }} />
    <div style={{ position: 'absolute', left: 140, top: 330, width: 820, opacity: t, transform: `translateY(${(1 - t) * 30}px)` }}>
      <div style={{ fontFamily: serif, fontWeight: 600, fontSize: 70, lineHeight: 1.2, color: INK }}>Warren Buffett is not the one deciding what happens to it.</div>
      <div style={{ height: 2, width: 300 * t, background: GOLD, margin: '34px 0' }} />
      <div style={{ fontFamily: mono, fontSize: 36, letterSpacing: 12, color: GOLD }}>WARREN BUFFETT · 1930–2026</div></div>
  </AbsoluteFill>);
};
const EndScreen = ({ s }) => { const f = useCurrentFrame(); const a = prog(f, 0, 30, p3) * interpolate(f, [s.durF - 30, s.durF], [1, 0], clamp);
  return (<Ground durF={s.durF}><AbsoluteFill style={{ opacity: a }}>
    <div style={{ position: 'absolute', left: 140, top: 140, fontFamily: sans, fontWeight: 800, fontSize: 92, letterSpacing: 14, color: INK }}>SENPAI</div>
    <div style={{ position: 'absolute', left: 140, top: 262, fontFamily: mono, fontSize: 30, letterSpacing: 6, color: GOLD }}>WITH AMUSE</div>
    {[0, 1].map((i) => <div key={i} style={{ position: 'absolute', left: 140 + i * 860, top: 420, width: 800, height: 450, border: `2px solid ${LINE}`, borderRadius: 18, display: 'flex', alignItems: 'center', justifyContent: 'center', fontFamily: mono, fontSize: 28, letterSpacing: 6, color: MUTE }}>{i ? 'NEXT VIDEO' : 'SUBSCRIBE'}</div>)}
  </AbsoluteFill></Ground>); };

export const GFX = { split: Split, four: Four, silhouettes: Silhouettes, doc: Doc, quote: Quote, kinetic: Kinetic, books: Books, flow: Flow, fcards: FCards, countdown: Countdown,
  equation: Equation, erase: Erase, range: Range, stepup: StepUp, gates47: Gates47, headline: Headline, timeline: Timeline, verdict: Verdict, big157: Big157, final: Final, endscreen: EndScreen };
