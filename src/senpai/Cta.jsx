import React, { useMemo } from 'react';
import { AbsoluteFill, Freeze, OffthreadVideo, Sequence, interpolate, random, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { Lottie } from '@remotion/lottie';
import { animate } from 'animejs';
import { DARK, FONT, GOLD, PINK, WHITE, toFrame } from './theme.js';
import { Burst, Flash, PinkLeak, WARM_FILTER, WarmGrade, clamp } from './parts.jsx';
import { fireworks } from './lottie.js';
import { useGsap } from '../lib/useGsap.js';

const FREEZE_AT_MS = 34000;

// Falling pink / gold ticker tape, wraps around so it never runs out
const Tape = ({ startMs }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  return (
    <AbsoluteFill style={{ pointerEvents: 'none' }}>
      {Array.from({ length: 90 }, (_, i) => {
        const x0 = random(`tape-x-${i}`) * 1920;
        const sp = 260 + random(`tape-v-${i}`) * 320;
        const y = ((random(`tape-y-${i}`) * 1500 + sp * t) % 1400) - 160;
        const sway = Math.sin(t * (1.5 + random(`tape-w-${i}`) * 2) + i) * 60;
        const col = [PINK, GOLD, WHITE, GOLD][i % 4];
        const grow = interpolate(t, [0, 0.4], [0, 1], clamp);
        return (
          <div
            key={i}
            style={{
              position: 'absolute', left: x0 + sway, top: y, width: 14 + (i % 3) * 5, height: 70 + (i % 5) * 18,
              backgroundColor: col, opacity: 0.95 * grow,
              transform: `rotateX(${t * 300 + i * 40}deg) rotateZ(${Math.sin(t + i) * 40}deg) scaleY(${grow})`,
              boxShadow: `0 0 10px ${col}`,
            }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// Subscribe button: GSAP bounce-in, Anime.js pulse, ringing bell
const Subscribe = ({ moveAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { y: 700, sc: 0.6 }, { y: 0, sc: 1, duration: 0.9, ease: 'bounce.out' }, 0)
      .fromTo(s, { dock: 0 }, { dock: 1, duration: 0.7, ease: 'power3.inOut' }, moveAt);
  }, t, [moveAt]);

  // Anime.js drives the pulse; it is paused and seeked per frame for deterministic renders
  const pulse = useMemo(() => {
    const state = { p: 1, r: 0 };
    const a = animate(state, { p: [1, 1.12], r: [-14, 14], duration: 460, loop: true, alternate: true, ease: 'inOutSine', autoplay: false });
    return { state, a };
  }, []);
  pulse.a.seek(t * 1000);
  const ring = t > 0.9 ? Math.sin((t - 0.9) * 22) * Math.exp(-(t - 0.9) * 0.6) * 26 : 0;

  const scale = s.sc * pulse.state.p * (1 - 0.32 * s.dock);
  const y = 760 + s.y + (880 - 760) * 0 + 150 * s.dock;
  return (
    <div
      style={{
        position: 'absolute', left: 960, top: y, transform: `translate(-50%, -50%) scale(${scale})`, display: 'flex', alignItems: 'center', gap: 26,
        background: '#ff0000', borderRadius: 26, padding: '22px 60px 22px 44px', boxShadow: `0 10px 0 #a60000, 0 0 70px rgba(255,0,0,0.65), 0 0 0 6px ${WHITE}`,
      }}
    >
      <svg width="90" height="90" viewBox="0 0 24 24" style={{ transformOrigin: '50% 8%', transform: `rotate(${ring}deg)` }}>
        <path fill={WHITE} d="M12 22a2.4 2.4 0 0 0 2.4-2.4h-4.8A2.4 2.4 0 0 0 12 22Zm7-6.4V11c0-3.3-1.8-6-5-6.8V3a2 2 0 0 0-4 0v1.2C6.8 5 5 7.7 5 11v4.6L3 17.6V19h18v-1.4l-2-2Z" />
      </svg>
      <div style={{ fontFamily: FONT.sans, fontWeight: 900, fontSize: 92, color: WHITE, letterSpacing: 3 }}>SUBSCRIBE</div>
    </div>
  );
};

// Slams in huge, with a little shake
const Slam = ({ text, y, size, color = WHITE, outAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { sc: 2.8, o: 0 }, { sc: 1, o: 1, duration: 0.5, ease: 'elastic.out(0.9, 0.5)' }, 0)
      .fromTo(s, { shake: 30 }, { shake: 0, duration: 0.45, ease: 'power2.out' }, 0);
  }, t, []);
  const out = outAt ? interpolate(t, [outAt, outAt + 0.3], [1, 0], clamp) : 1;
  const jx = Math.sin(frame * 3.1) * s.shake;
  const jy = Math.cos(frame * 2.3) * s.shake;
  return (
    <div
      style={{
        position: 'absolute', left: 0, right: 0, top: y, textAlign: 'center', opacity: Math.min(1, s.o * 3) * out,
        transform: `translate(${jx}px, ${jy}px) scale(${Math.max(0.05, s.sc * (0.7 + 0.3 * out))})`, fontFamily: FONT.sans, fontWeight: 900, fontSize: size, color,
        lineHeight: 1, letterSpacing: 6, textShadow: `0 8px 0 #d81b7a, 0 0 70px ${PINK}`, WebkitTextStroke: `4px ${DARK}`, paintOrder: 'stroke fill',
      }}
    >
      {text}
    </div>
  );
};

// "THE NEXT ONE'S A GOOD ONE", word by word as spoken
const Words = ({ words, outAt }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const t = frame / fps;
  const out = interpolate(t, [outAt, outAt + 0.3], [1, 0], clamp);
  return (
    <div style={{ position: 'absolute', left: 80, right: 80, top: 470, display: 'flex', justifyContent: 'center', gap: 24, flexWrap: 'nowrap', opacity: out }}>
      {words.map(([w, at], i) => {
        const p = interpolate(t, [at, at + 0.22], [0, 1], { ...clamp, easing: (x) => 1 + 2.7 * Math.pow(x - 1, 3) + 1.7 * Math.pow(x - 1, 2) });
        return (
          <span
            key={i}
            style={{
              fontFamily: FONT.sans, fontWeight: 900, fontSize: 88, color: i >= 3 ? GOLD : WHITE, opacity: Math.min(1, p * 2),
              transform: `scale(${p}) translateY(${(1 - p) * 40}px)`, textShadow: `0 6px 0 #d81b7a, 0 0 40px ${PINK}`,
              WebkitTextStroke: `3px ${DARK}`, paintOrder: 'stroke fill', display: 'inline-block',
            }}
          >
            {w}
          </span>
        );
      })}
    </div>
  );
};

const Logo = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = useGsap((tl, s) => {
    tl.fromTo(s, { sc: 2.8, o: 0 }, { sc: 1, o: 1, duration: 0.9, ease: 'elastic.out(0.9, 0.45)' }, 0)
      .fromTo(s, { am: 0 }, { am: 1, duration: 0.5, ease: 'back.out(2)' }, 0.5);
  }, frame / fps, []);
  return (
    <>
      <div
        style={{
          position: 'absolute', left: 0, right: 0, top: 205, textAlign: 'center', opacity: Math.min(1, s.o * 4), transform: `scale(${Math.max(0.05, s.sc)})`,
          fontFamily: FONT.sans, fontWeight: 900, fontSize: 340, letterSpacing: 12, color: WHITE, lineHeight: 1,
          textShadow: `0 9px 0 #d81b7a, 0 0 30px rgba(255,215,0,0.95), 0 0 100px ${PINK}`,
        }}
      >
        SENPAI
      </div>
      <div
        style={{
          position: 'absolute', left: 0, right: 0, top: 560, textAlign: 'center', opacity: s.am, transform: `scale(${s.am})`,
          fontFamily: FONT.sans, fontWeight: 800, fontSize: 70, letterSpacing: 14, color: WHITE, textShadow: `0 4px 0 #8e1456, 0 0 30px ${PINK}`, WebkitTextStroke: `2px #8e1456`, paintOrder: 'stroke fill',
        }}
      >
        with Amuse
      </div>
    </>
  );
};

const Content = ({ scene, keyMoments, clips }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const rel = (ms) => toFrame(ms - scene.start_ms, fps);
  const subs = rel(keyMoments.subscribe);
  const trust = rel(keyMoments.trust);
  const end = rel(keyMoments.voice_end);
  const fw = useMemo(() => fireworks(), []);
  const nextWords = keyMoments.cta_words.filter(([w]) => ['next', "one's", 'a', 'good', 'one'].includes(w));
  const words = [['THE', nextWords[0][1] - 100], ['NEXT', nextWords[0][1]], ["ONE'S", nextWords[1][1]], ['A', nextWords[2][1]], ['GOOD', nextWords[3][1]], ['ONE', nextWords[4][1]]]
    .map(([w, ms]) => [w, (ms - scene.start_ms) / 1000]);

  // colour push at the subscribe moment
  const push = interpolate(frame - subs, [0, 4, 28], [2.6, 2.6, 1.38], clamp);
  const base = frame >= subs ? push : 1.38;

  return (
    <AbsoluteFill style={{ backgroundColor: PINK }}>
      <AbsoluteFill style={{ filter: `saturate(${base}) contrast(1.08) brightness(1.05)` }}>
        <AbsoluteFill style={{ background: `linear-gradient(135deg, #e0338a 0%, ${PINK} 40%, #ffb347 78%, ${GOLD} 100%)` }} />
        <AbsoluteFill style={{ mixBlendMode: 'overlay', opacity: 0.45 }}>
          <OffthreadVideo src={staticFile(clips[0].file)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
        </AbsoluteFill>
        <Sequence from={subs} durationInFrames={150} name="Celebration crowd">
          <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.55 }}>
            <OffthreadVideo src={staticFile(clips[1].file)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </AbsoluteFill>
        </Sequence>
        <Sequence from={trust} name="Firework footage">
          <AbsoluteFill style={{ mixBlendMode: 'screen', opacity: 0.8 }}>
            <OffthreadVideo src={staticFile(clips[2].file)} muted style={{ width: '100%', height: '100%', objectFit: 'cover' }} />
          </AbsoluteFill>
        </Sequence>
      </AbsoluteFill>
      <WarmGrade />

      <Sequence from={trust} name="Fireworks"><Lottie animationData={fw} style={{ position: 'absolute', width: 1920, height: 1080 }} /></Sequence>
      <Sequence from={trust + 150} name="Fireworks 2"><Lottie animationData={fw} style={{ position: 'absolute', width: 1920, height: 1080 }} /></Sequence>
      <Sequence from={trust + 300} name="Fireworks 3"><Lottie animationData={fw} style={{ position: 'absolute', width: 1920, height: 1080 }} /></Sequence>

      <Sequence from={trust} name="Ticker tape"><Tape /></Sequence>

      <Sequence from={subs} name="Subscribe button"><Subscribe moveAt={(end - subs) / fps} /></Sequence>
      <Sequence from={trust} durationInFrames={end - trust + 3} name="TRUST ME">
        <Slam text="TRUST ME" y={170} size={250} color={GOLD} outAt={(end - trust) / fps - 0.1} />
      </Sequence>
      <Sequence from={trust + 20} durationInFrames={end - trust - 17} name="Next one">
        <Words words={words.map(([w, s]) => [w, s - trust / fps - 0.66])} outAt={(end - trust - 20) / fps - 0.1} />
      </Sequence>

      {/* finale: logo + particle burst */}
      <Sequence from={end} name="Logo"><Logo /></Sequence>
      <Sequence from={end} name="Finale burst"><Burst x={960} y={400} count={240} power={1.25} seed="finale" life={1.8} size={[10, 30]} /></Sequence>
      <Sequence from={end} durationInFrames={14} name="Finale leak"><PinkLeak frames={13} strength={1} at="50% 40%" /></Sequence>

      {[0, subs, trust, end].map((f, i) => (
        <Sequence key={i} from={f} durationInFrames={4} name={`Flash ${i + 1}`}><Flash frames={3} strength={i === 3 ? 1 : 0.85} /></Sequence>
      ))}
    </AbsoluteFill>
  );
};

// Freeze frame on the logo for the last 2 seconds
export const Cta = (props) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const at = toFrame(FREEZE_AT_MS - props.scene.start_ms, fps);
  return frame >= at ? (
    <Freeze frame={at}><Content {...props} /></Freeze>
  ) : (
    <Content {...props} />
  );
};
