"""Build src/jdn/Jaden.jsx (+ index.js, Root.jsx) from the proven JL engine src/jl/JL.jsx, with this video's grades and R3 handling."""
s = open("src/jl/JL.jsx", encoding="utf-8").read()
R = [
("import { C, sans, mono, serif, Stamp, useEnv, prog, p3, expo, sine, clamp, Label, fmt } from './kit.jsx';\nimport { Gfx, QuoteCard, FileCard, ChapterCard, VideoTitle } from './gfx.jsx';",
 "import { C, sans, mono, serif, useEnv, prog, p3, expo, sine, clamp, Label, fmt } from '../jl/kit.jsx';\nimport { QuoteCard, ChapterCard } from '../jl/gfx.jsx';\nimport { Gfx, VideoTitleJ, VerdictCover, NStamp, Married, K } from './gfx.jsx';"),
("""const GRADE = {
  warm: 'contrast(1.04) saturate(1.04) sepia(0.07)',
  cold: 'contrast(1.04) saturate(0.95) hue-rotate(-6deg) brightness(0.99)',
  minimal: 'contrast(1.03) saturate(0.97)',
  dark: 'contrast(1.08) saturate(0.72) brightness(0.9)',
  golden: 'contrast(1.04) saturate(1.12) sepia(0.14) brightness(1.03)',
};""",
"""// Film/TV/news clips keep their own colour with a light match (s.light).
const GRADE = {
  dark_pink: 'contrast(1.08) saturate(0.85) brightness(0.92)', noir_gold: 'contrast(1.06) saturate(0.75) sepia(0.08) brightness(0.95)',
  golden: 'contrast(1.04) saturate(1.12) sepia(0.14) brightness(1.03)', bright: 'contrast(1.06) saturate(1.14) brightness(1.04)',
  warmdoc: 'contrast(1.04) saturate(1.04) sepia(0.07)', paris: 'contrast(1.05) saturate(1.06) sepia(0.06) hue-rotate(-3deg) brightness(1.03)',
  dark: 'contrast(1.08) saturate(0.8) brightness(0.92)', warm: 'contrast(1.04) saturate(1.04) sepia(0.07)',
};
const coldBlue = (d) => `contrast(1.05) saturate(${(0.92 - 0.5 * d).toFixed(3)}) hue-rotate(-8deg) brightness(0.98)`;
const LIGHT = { dark_pink: 'contrast(1.04) saturate(0.95)', noir_gold: 'contrast(1.03) saturate(0.9)', golden: 'saturate(1.05) sepia(0.06)', bright: 'saturate(1.05)', warmdoc: 'sepia(0.04)', paris: 'sepia(0.03)', dark: 'contrast(1.04) saturate(0.92)', warm: 'sepia(0.04)' };
const gradeOf = (s) => (s.grade === 'coldblue' ? coldBlue(s.desat || 0) : (s.light ? LIGHT[s.grade] : GRADE[s.grade]) || GRADE.warm);"""),
("""  return (
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted={!s.bite} volume={vol} style={{ ...fill, objectFit: 'contain' }} />
    </AbsoluteFill>
  );""",
"""  const cover = s.picfix && (frame < s.picfix[0] || frame > s.picfix[1]);
  if (s.fake) {   // R3: blurred (baked into the clip) inset, stamped, never full-screen sharp
    return (<AbsoluteFill style={{ background: '#0b090b' }}>
      <div style={{ position: 'absolute', left: 300, top: 150, width: 1320, height: 742, overflow: 'hidden', boxShadow: '0 40px 100px rgba(0,0,0,0.7)' }}>
        <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted style={fill} /></div>
      <div style={{ position: 'absolute', left: 300, top: 920, fontFamily: mono, fontSize: 26, letterSpacing: 4, color: '#bdb6aa' }}>REPORTED AS AI-MADE OR EDITED · BLURRED ON PURPOSE</div>
      <div style={{ position: 'absolute', right: 330, top: 640 }}><NStamp text="UNVERIFIED / AI?" size={84} col={K.pink} delayF={8} bounce /></div>
    </AbsoluteFill>);
  }
  return (
    <AbsoluteFill style={{ transform: `scale(${push})` }}>
      <OffthreadVideo src={staticFile(s.file)} startFrom={s.handleF || 0} muted={!s.bite} volume={vol} style={{ ...fill, objectFit: 'contain' }} />
      {cover && <AbsoluteFill><VerdictCover durF={s.durF} /></AbsoluteFill>}
    </AbsoluteFill>
  );"""),
("    if (s.kind === 'video_title') return <VideoTitle s={s} />;\n    if (s.kind === 'file') return <FileCard s={s} />;", "    if (s.kind === 'video_title') return <VideoTitleJ s={s} />;"),
("still={['lens3d', 'hyal', 'avgface', 'mirror', 'senpai', 'endscreen'].includes((s.kind || '').split('=')[0])}",
 "still={['split28', 'parissplit', 'splitcall', 'senpai', 'endscreen', 'kinetic', 'fourteen', 'isitreal', 'tower', 'married', 'map', 'mappin', 'blankpost'].includes((s.kind || '').split('=')[0])}"),
("<AbsoluteFill style={{ filter: GRADE[s.grade] || GRADE.warm }}>", "<AbsoluteFill style={{ filter: gradeOf(s) }}>"),
("  const dark = s.grade === 'dark';", "  const dark = s.grade !== 'golden' && s.grade !== 'warmdoc';"),
("  if (kind === 'leak') {", """  if (kind === 'glitch') {   // the ONE RGB split (04 -> 05), 7 frames
    if (f >= 7) return children; const d = (7 - f) * 6;
    return (<AbsoluteFill>{children}<AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.7, transform: `translateX(${d}px)`, filter: 'sepia(1) saturate(8) hue-rotate(-50deg)' }}>{children}</AbsoluteFill>
      <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.6, transform: `translateX(${-d}px)`, filter: 'sepia(1) saturate(8) hue-rotate(160deg)' }}>{children}</AbsoluteFill></AbsoluteFill>);
  }
  if (kind === 'leak') {"""),
("const StampOv = ({ o }) => { const f = useCurrentFrame(); const a = interpolate(f, [o.durF - 8, o.durF], [1, 0], clamp);\n  return <div style={{ position: 'absolute', right: 300, top: 600, opacity: a }}><Stamp text={o.text} size={78} /></div>; };",
 """const StampOv = ({ o }) => { const f = useCurrentFrame(); const a = interpolate(f, [o.durF - 8, o.durF], [1, 0], clamp);
  return <div style={{ position: 'absolute', right: 260, top: 640, opacity: a }}><NStamp text={o.text} size={70} col={o.pink ? K.pink : '#D9D3C7'} /></div>; };
const Chips = ({ o }) => { const st = useOv(o.durF); return (<div style={{ position: 'absolute', left: 96, top: 80 }}><Mask y={st.y}><div style={{ fontFamily: mono, fontWeight: 600, fontSize: 34, letterSpacing: 6, color: K.gold, background: 'rgba(8,8,8,0.6)', border: `2px solid ${K.gold}`, padding: '8px 20px' }}>{o.text}</div></Mask></div>); };
const MarriedOv = ({ o }) => (<AbsoluteFill style={{ justifyContent: 'center', alignItems: 'center', background: 'rgba(0,0,0,0.45)' }}><Married durF={o.durF} small /></AbsoluteFill>);"""),
("    case 'sub': return <Sub o={o} />; case 'stat': return <Stat o={o} />; case 'stamp': return <StampOv o={o} />; default: return null;",
 "    case 'sub': return <Sub o={o} />; case 'stat': return <Stat o={o} />; case 'stamp': return <StampOv o={o} />; case 'chips': return <Chips o={o} />; case 'married': return <MarriedOv o={o} />; default: return null;"),
("export const JenniferLawrence = (", "export const JadenSmith = ("),
]
for a, b in R:
    assert a in s, a[:80]; s = s.replace(a, b)
open("src/jdn/Jaden.jsx", "w", encoding="utf-8").write(s)
open("src/jdn/index.js", "w").write("import { registerRoot } from 'remotion';\nimport { JadenRoot } from './Root.jsx';\n\nregisterRoot(JadenRoot);\n")
open("src/jdn/Root.jsx", "w").write("""import React from 'react';
import { Composition } from 'remotion';
import { JadenSmith } from './Jaden.jsx';
import props from '../../renders/jaden-smith.json';

// Separate entry point so this video renders without the other videos' compositions.
export const JadenRoot = () => (
  <Composition id="JadenSmith" component={JadenSmith} durationInFrames={30} fps={30} width={1920} height={1080}
    defaultProps={props} calculateMetadata={({ props: p }) => ({ durationInFrames: p.totalF })} />
);
""")
print("ok")
