// Pre-rendered pieces (B7): ACT cards, the DOS pyramid (pyr 64 s, pyr2, pyr3), the sentence chart (5 stages).
// Rendered once locally by tools/am_pre.mjs to public/clips/am_pre_<name>.mp4 and played as plain video in the main render.
// The pyramid is abstract nodes only: no symbol, no brand, no bodies (S3); names as text.
import React from 'react';
import { AbsoluteFill, useCurrentFrame } from 'remotion';
import { sans, serif, mono, INK, MUTE, ACC, LINE, prog, p3, p2in, back, sine, expo, maskY, Ground, Center, Rule, Label } from './kit.jsx';

const W = 1920, H = 1080;
const out = (f, durF) => 1 - prog(f, durF - 9, durF, p2in);

const Act = ({ p }) => {
  const f = useCurrentFrame(); const y = maskY(f, p.durF, 2, 16);
  return (<Ground durF={p.durF}><Center><div style={{ display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
    <div style={{ opacity: prog(f, 0, 10, p3) * out(f, p.durF) }}><Label size={30} color={ACC}>{p.act}</Label></div>
    <div style={{ overflow: 'hidden', paddingBottom: 10, marginTop: 20 }}><div style={{ transform: `translateY(${y}%)`, fontFamily: sans, fontWeight: 800, fontSize: 128, letterSpacing: 6, color: INK }}>{p.title}</div></div>
    <Rule w={320 * prog(f, 4, 26, expo) * out(f, p.durF)} style={{ marginTop: 10 }} /></div></Center></Ground>);
};

// ---- pyramid geometry: row 0 = top node, row 1 = first-line masters, rows below = masters / slaves
const CX = 1290, TOP = 190, RH = 145, GAP = 86;
const ROWS = [1, 4, 6, 8, 10];
const nodeXY = (r, i) => [CX + (i - (ROWS[r] - 1) / 2) * GAP, TOP + r * RH];
const MACK = [1, 1];  // row 1, node 1 (position only; the label says who)

const Pyramid = ({ f, c, durF, focusMack, sealed }) => {
  // visibility per row driven by cues: 3 = slaves (row 3), 2 = masters (row 2), 4 = growth (row 4), 0 = top, 1 = first line
  const rowOn = (r) => {
    if (r === 3) return prog(f, c.slaves, c.slaves + 14, p3);
    if (r === 2) return prog(f, c.masters, c.masters + 14, p3);
    if (r === 4) return prog(f, c.grow, c.grow + 30, p3);
    if (r === 1) return prog(f, c.masters + 6, c.masters + 20, p3);
    return prog(f, c.top, c.top + 12, back);
  };
  const outline = prog(f, c.pyramid, c.pyramid + 24, sine);
  const filled = prog(f, c.raniere, c.raniere + 10, p3);
  const women = prog(f, c.women, c.women + 16, p3);
  const lock = prog(f, c.collateral, c.collateral + 18, p3);
  const first = prog(f, c.firstline, c.firstline + 14, p3);
  const mack = prog(f, c.mack, c.mack + 14, back);
  const per = 2 * (Math.hypot(ROWS[4] * GAP / 2 + 40, RH * 4 + 60)) + ROWS[4] * GAP + 80;
  return (<svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
    <path d={`M ${CX} ${TOP - 70} L ${CX + ROWS[4] * GAP / 2 + 40} ${TOP + RH * 4 + 60} L ${CX - ROWS[4] * GAP / 2 - 40} ${TOP + RH * 4 + 60} Z`} fill="none" stroke={LINE} strokeWidth={3}
      strokeDasharray={per} strokeDashoffset={per * (1 - outline)} />
    {first > 0 && <rect x={CX - 1.5 * GAP - 44} y={TOP + RH - 42} width={3 * GAP + 88} height={84} rx={42} fill="none" stroke={ACC} strokeWidth={2} opacity={first * (1 - 0.6 * mack)} />}
    {ROWS.map((n, r) => Array.from({ length: n }, (_, i) => { const [x, y] = nodeXY(r, i); const k = rowOn(r);
      const isTop = r === 0; const isMack = focusMack && r === MACK[0] && i === MACK[1];
      const fill = isTop ? (sealed ? INK : `rgba(243,241,236,${filled})`) : isMack && mack > 0.05 ? `rgba(184,67,58,${mack})` : `rgba(201,170,160,${0.35 * women})`;
      return <g key={`${r}-${i}`} opacity={k}>
        <circle cx={x} cy={y} r={isTop ? 34 : 24} fill={fill} stroke={isTop ? INK : isMack && mack > 0 ? ACC : 'rgba(243,241,236,0.55)'} strokeWidth={isTop ? 3 : 2.5} />
        {!isTop && lock > 0 && <rect x={x - 7} y={y + 30} width={14} height={11} rx={2} fill={MUTE} opacity={lock} />}
      </g>; }))}
    {sealed && <rect x={CX - 60} y={TOP - 60} width={120} height={120} fill="none" stroke={ACC} strokeWidth={4} opacity={sealed}
      strokeDasharray={480} strokeDashoffset={480 * (1 - sealed)} />}
  </svg>);
};

// caption panel on the left: the current line (each line replaces the previous one; fixed slot, no overlaps)
const Cap = ({ f, at, until, children, top = 420 }) => {
  if (at == null || f < at - 2 || (until != null && f > until + 10)) return null;
  const k = prog(f, at - 2, at + 12, p3) * (until != null ? 1 - prog(f, until - 2, until + 8, p2in) : 1);
  return <div style={{ position: 'absolute', left: 130, top, width: 700, opacity: k, transform: `translateY(${(1 - k) * 22}px)` }}>{children}</div>;
};
const Big = ({ children, color = INK, size = 76 }) => <div style={{ fontFamily: sans, fontWeight: 800, fontSize: size, color, lineHeight: 1.08 }}>{children}</div>;
const Small = ({ children }) => <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 40, color: INK, lineHeight: 1.25, marginTop: 16 }}>{children}</div>;
const RowLabel = ({ f, at, r, text, color = MUTE }) => { if (at == null) return null; const k = prog(f, at, at + 14, p3);
  const [x, y] = nodeXY(r, ROWS[r] - 1); return <div style={{ position: 'absolute', left: x + 50, top: y - 16, opacity: k }}><Label size={22} color={color}>{text}</Label></div>; };

const Pyr = ({ p }) => {
  const f = useCurrentFrame(); const c = p.cues; const D = p.durF;
  return (<Ground durF={D}><AbsoluteFill style={{ opacity: Math.min(prog(f, 0, 12, p3), out(f, D)) }}>
    <Pyramid f={f} c={c} durF={D} focusMack />
    <div style={{ position: 'absolute', left: 130, top: 150, opacity: 1 - prog(f, c.dos - 4, c.dos + 6, p2in) }}><Label size={30}>late 2015</Label></div>
    <div style={{ position: 'absolute', left: 130, top: 150 }}>
      <div style={{ overflow: 'hidden' }}><div style={{ transform: `translateY(${(1 - prog(f, c.dos - 3, c.dos + 12, p3)) * 105}%)`, fontFamily: sans, fontWeight: 800, fontSize: 150, color: INK, letterSpacing: 8 }}>DOS</div></div>
      <div style={{ fontFamily: serif, fontStyle: 'italic', fontSize: 40, color: INK, width: 700, lineHeight: 1.25, marginTop: 6, opacity: prog(f, c.latin + 20, c.latin + 34, p3) }}>“Lord / Master of the Obedient Female Companions”</div>
      <div style={{ fontFamily: mono, fontSize: 20, letterSpacing: 2, color: MUTE, marginTop: 10, opacity: prog(f, c.latin + 26, c.latin + 40, p3) }}>U.S. JUSTICE DEPARTMENT, LOOSE TRANSLATION</div>
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 40, color: INK, marginTop: 26, opacity: prog(f, c.vow, c.vow + 12, p3) }}>members called it <span style={{ color: ACC }}>“the vow”</span></div>
    </div>
    <RowLabel f={f} at={c.slaves} r={3} text="slaves" />
    <RowLabel f={f} at={c.masters} r={2} text="masters" />
    <RowLabel f={f} at={c.grow + 10} r={4} text="new slaves" />
    <RowLabel f={f} at={c.raniere} r={0} text="Keith Raniere" color={INK} />
    <RowLabel f={f} at={c.firstline} r={1} text="first-line masters" color={ACC} />
    <Cap f={f} at={c.top} until={c.raniere + 30} top={640}><Big>One man.</Big></Cap>
    <Cap f={f} at={c.women} until={c.womenonly} top={640}><Small>Every other member: a woman.</Small></Cap>
    <Cap f={f} at={c.womenonly} until={c.collateral - 6} top={640}><Small>Recruits were told: women only, <span style={{ color: ACC }}>no men involved.</span></Small></Cap>
    <Cap f={f} at={c.collateral} until={c.threat - 6} top={600}><Label size={26} color={ACC}>collateral</Label>
      {[['damaging secrets', c.secrets], ['rights to money or property', c.money], ['explicit photos', c.photos]].map(([t, at], i) =>
        <div key={i} style={{ fontFamily: sans, fontWeight: 600, fontSize: 40, color: INK, marginTop: 14, opacity: prog(f, at - 3, at + 10, p3) }}>— {t}</div>)}</Cap>
    <Cap f={f} at={c.threat} until={c.firstline - 6} top={640}><Small>Leave, or talk, and it could all come out.</Small></Cap>
    <Cap f={f} at={c.mack} top={640}><Big color={ACC} size={70}>Allison Mack</Big><Small>one of the first-line masters</Small></Cap>
  </AbsoluteFill></Ground>);
};

// Mack's node: under Raniere AND above her own slaves
const Pyr2 = ({ p }) => {
  const f = useCurrentFrame(); const c = p.cues; const D = p.durF; const all = { slaves: 0, masters: 0, grow: 0, top: 0, raniere: 0, women: 0, collateral: 9999, firstline: 9999, mack: 0, pyramid: 0 };
  const [mx, my] = nodeXY(1, 1); const [tx, ty] = nodeXY(0, 0); const up = prog(f, c.slave - 2, c.slave + 16, sine); const dn = prog(f, 6, 26, sine);
  return (<Ground durF={D}><AbsoluteFill style={{ opacity: Math.min(prog(f, 0, 10, p3), out(f, D)) }}>
    <Pyramid f={f + 2000} c={all} durF={D} focusMack />
    <svg width={W} height={H} style={{ position: 'absolute', inset: 0 }}>
      <line x1={mx} y1={my + 30} x2={mx + (mx - 40 - mx) * 0} y2={my + 30 + (RH - 60) * dn} stroke={ACC} strokeWidth={4} />
      <line x1={mx} y1={my - 30} x2={mx + (tx - mx) * up} y2={my - 30 + (ty + 34 - (my - 30)) * up} stroke={INK} strokeWidth={4} />
    </svg>
    <div style={{ position: 'absolute', left: 130, top: 300, width: 720 }}>
      <Big color={ACC} size={70}>Allison Mack</Big>
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 46, color: INK, marginTop: 26, opacity: prog(f, 6, 18, p3) }}>a master, above her own slaves</div>
      <div style={{ fontFamily: sans, fontWeight: 600, fontSize: 46, color: INK, marginTop: 16, opacity: prog(f, c.slave - 2, c.slave + 10, p3) }}>and a <span style={{ color: ACC }}>slave</span>, under Raniere</div>
      <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 38, color: MUTE, marginTop: 40, opacity: prog(f, c.vow - 2, c.vow + 10, p3) }}>her own vow</div>
      <div style={{ fontFamily: sans, fontWeight: 500, fontSize: 38, color: MUTE, marginTop: 10, opacity: prog(f, c.collateral - 2, c.collateral + 10, p3) }}>her own collateral</div>
    </div></AbsoluteFill></Ground>);
};

// top node sealed: the man at the top never gets out
const Pyr3 = ({ p }) => {
  const f = useCurrentFrame(); const D = p.durF; const all = { slaves: 0, masters: 0, grow: 0, top: 0, raniere: 0, women: 0, collateral: 9999, firstline: 9999, mack: 9999, pyramid: 0 };
  const seal = prog(f, 8, 34, sine);
  return (<Ground durF={D}><AbsoluteFill style={{ opacity: Math.min(prog(f, 0, 8, p3), out(f, D)), transform: `translateX(-300px)` }}>
    <Pyramid f={f + 2000} c={all} durF={D} sealed={seal} />
    <div style={{ position: 'absolute', left: CX + 90, top: TOP - 30, opacity: prog(f, 20, 34, p3) }}><Label size={26} color={INK}>Keith Raniere · 120 years</Label></div>
  </AbsoluteFill></Ground>);
};

// sentence chart (months): stage 1 guideline band 168-210, 2 Mack 36, 3 Bronfman 81, 4 N. Salzman 42, 5 L. Salzman 0
const X0 = 420, X1 = 1760, MAX = 240; const mx = (m) => X0 + (X1 - X0) * m / MAX;
const BARS = [['Allison Mack', 36, 2, ACC], ['Clare Bronfman', 81, 3, INK], ['Nancy Salzman', 42, 4, INK], ['Lauren Salzman', 0, 5, INK]];
const Chart = ({ p }) => {
  const f = useCurrentFrame(); const D = p.durF; const st = p.stage; const c = p.cues || {};
  const now = (stg) => (stg < st ? 1 : stg === st ? prog(f, 3, Math.min(D - 6, 24), expo) : 0);
  const band = st > 1 ? 1 : prog(f, (c.a ?? 6) - 2, (c.b ?? 30) + 6, sine);
  const ticks = [0, 36, 60, 120, 168, 210, 240];
  return (<Ground durF={D}><AbsoluteFill style={{ opacity: st === 1 ? prog(f, 0, 10, p3) : 1 }}>
    <div style={{ position: 'absolute', left: X0, top: 110 }}><Label size={26}>prison sentences · months</Label></div>
    <div style={{ position: 'absolute', left: mx(168), width: mx(210) - mx(168), top: 190, height: 700, background: 'rgba(184,67,58,0.16)', borderLeft: `2px solid ${ACC}`, borderRight: `2px solid ${ACC}`, transformOrigin: 'bottom', transform: `scaleY(${band})` }} />
    <div style={{ position: 'absolute', left: mx(168) - 160, width: mx(210) - mx(168) + 320, top: 150, textAlign: 'center', opacity: band }}><Label size={22} color={INK}>guidelines for what Mack admitted</Label></div>
    <div style={{ position: 'absolute', left: mx(168) - 120, width: mx(210) - mx(168) + 240, top: 900, textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 40, color: INK, opacity: st > 1 ? 1 : prog(f, (c.c ?? 40) - 2, (c.c ?? 40) + 12, p3) }}>14 – 17½ years</div>
    <div style={{ position: 'absolute', left: X0, width: X1 - X0, top: 890, height: 2, background: LINE }} />
    {ticks.map((t) => <div key={t} style={{ position: 'absolute', left: mx(t) - 40, width: 80, top: 960, textAlign: 'center', fontFamily: mono, fontSize: 22, color: MUTE }}>{t}</div>)}
    {BARS.map(([n, m, stg, col], i) => { const k = now(stg); if (stg > st) return null; const y = 250 + i * 150;
      return <div key={n} style={{ position: 'absolute', left: 0, top: y, opacity: Math.min(1, k * 3) }}>
        <div style={{ position: 'absolute', left: 120, width: 280, top: 22, textAlign: 'right', fontFamily: sans, fontWeight: 600, fontSize: 34, color: i ? INK : ACC }}>{n}</div>
        <div style={{ position: 'absolute', left: X0, top: 14, height: 56, width: Math.max(4, (mx(m) - X0) * k), background: col, opacity: i ? 0.85 : 1 }} />
        <div style={{ position: 'absolute', left: Math.max(X0, mx(m * k)) + 18, top: 18, fontFamily: sans, fontWeight: 800, fontSize: 44, color: INK, fontVariantNumeric: 'tabular-nums', whiteSpace: 'nowrap' }}>{m === 0 ? 'no prison time' : Math.round(m * k)}</div>
      </div>; })}
  </AbsoluteFill></Ground>);
};

export const PreRoll = (p) => {
  if (p.piece === 'act') return <Act p={p} />;
  if (p.piece === 'pyr') return <Pyr p={p} />;
  if (p.piece === 'pyr2') return <Pyr2 p={p} />;
  if (p.piece === 'pyr3') return <Pyr3 p={p} />;
  if (p.piece === 'chart') return <Chart p={p} />;
  return <AbsoluteFill style={{ background: '#f0f' }} />;
};
