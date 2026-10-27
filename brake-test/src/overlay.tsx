import React from 'react';
import * as THREE from 'three';
import {interpolate, spring, useCurrentFrame, useVideoConfig} from 'remotion';
import {getCamera} from './camera';
import {
  ALL_STOPPED_TIME,
  CONFIG,
  END_CARD_TIME,
  WINNER_INDEX,
  WINNER_TIME,
  truckPhysics,
  truckS,
  truckV,
} from './config';
import {LANE_W, TRUCK_H, TRUCK_LEN, laneX} from './layout';
import {fontFamily} from './fonts';

const W = CONFIG.width;
const H = CONFIG.height;
const SAFE_TOP = H * 0.15 + 12;

export const strokeText = (px: number, stroke = 12): React.CSSProperties => ({
  fontFamily,
  fontWeight: 900,
  fontSize: px,
  lineHeight: 1.05,
  color: '#fff',
  WebkitTextStroke: `${stroke}px #000`,
  paintOrder: 'stroke fill',
  strokeLinejoin: 'round',
  letterSpacing: 1,
  textAlign: 'center',
  whiteSpace: 'nowrap',
});

const niceName = (n: string) =>
  n
    .split(' ')
    .map((w) => (w.length > 1 ? w[0].toUpperCase() + w.slice(1).toLowerCase() : w.toUpperCase()))
    .join(' ');

function project(pos: [number, number, number], t: number) {
  const c = getCamera(t);
  const cam = new THREE.PerspectiveCamera(c.fov, W / H, 0.5, 1600);
  cam.position.set(...c.pos);
  cam.lookAt(...c.look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...pos).project(cam);
  return {x: ((v.x + 1) / 2) * W, y: ((1 - v.y) / 2) * H, visible: v.z < 1};
}

const Crown: React.FC<{size: number}> = ({size}) => (
  <svg width={size} height={size * 0.8} viewBox="0 0 120 96" style={{filter: 'drop-shadow(0 0 14px #ffc400)'}}>
    <defs>
      <linearGradient id="gold" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stopColor="#fff3a0" />
        <stop offset="0.5" stopColor="#ffc400" />
        <stop offset="1" stopColor="#e08a00" />
      </linearGradient>
    </defs>
    <path
      d="M8 78 L16 26 L40 52 L60 12 L80 52 L104 26 L112 78 Z"
      fill="url(#gold)"
      stroke="#000"
      strokeWidth="7"
      strokeLinejoin="round"
    />
    <rect x="8" y="78" width="104" height="12" rx="3" fill="url(#gold)" stroke="#000" strokeWidth="6" />
    {[16, 60, 104].map((cx) => (
      <circle key={cx} cx={cx} cy={cx === 60 ? 12 : 26} r="7" fill="#ff3b3b" stroke="#000" strokeWidth="4" />
    ))}
  </svg>
);

const SpeedBadge: React.FC<{i: number; t: number; frame: number}> = ({i, t, frame}) => {
  const {fps} = useVideoConfig();
  const cfg = truckPhysics[i];
  const isWinner = i === WINNER_INDEX;
  const s = truckS(i, t);
  const kmh = Math.round(truckV(i, t) * 3.6);
  const pop = spring({frame: frame - 0.5 * fps - i * 3, fps, config: {damping: 11, stiffness: 150}});
  const showWinner = t >= WINNER_TIME;
  const winPop = spring({frame: frame - Math.round(WINNER_TIME * fps), fps, config: {damping: 7, stiffness: 150, mass: 0.7}});
  const colH = (isWinner && showWinner ? 330 : 150) * 0.9;
  const a = project([laneX(i), TRUCK_H + 1.2, -s + TRUCK_LEN * 0.45], t);
  const b = project([laneX(i) + LANE_W, TRUCK_H + 1.2, -s + TRUCK_LEN * 0.45], t);
  const fit = Math.min(1.05, Math.max(0.5, Math.abs(b.x - a.x) / 250));
  const fadeOthers = isWinner ? 1 : 1 - Math.min(1, Math.max(0, (t - (WINNER_TIME - 0.15)) / 0.3));
  if (!a.visible || pop <= 0.001 || fadeOthers <= 0) return null;
  const y = Math.max(a.y, SAFE_TOP + colH);
  const stopped = kmh === 0;
  const glowPulse = 0.6 + 0.4 * Math.sin((t - WINNER_TIME) * 9);
  return (
    <div style={{position: 'absolute', left: a.x, top: y, transform: `translate(-50%,-100%) scale(${pop * fit})`, transformOrigin: '50% 100%', opacity: fadeOthers, display: 'flex', flexDirection: 'column', alignItems: 'center'}}>
      {isWinner && showWinner && (
        <div style={{transform: `scale(${winPop})`, display: 'flex', flexDirection: 'column', alignItems: 'center', marginBottom: 8, filter: `drop-shadow(0 0 ${20 + 26 * glowPulse}px rgba(255,196,0,${0.55 + 0.4 * glowPulse}))`}}>
          <Crown size={150} />
          <div style={{...strokeText(60, 14), color: '#ffd21f', marginTop: 4}}>WINNER</div>
        </div>
      )}
      <div
        style={{
          background: 'rgba(8,12,24,0.88)',
          border: `7px solid ${cfg.color}`,
          borderRadius: 26,
          padding: '8px 22px 10px',
          minWidth: 205,
          boxShadow: '0 8px 22px rgba(0,0,0,0.45)',
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
        }}
      >
        <div style={{fontFamily, fontWeight: 800, fontSize: 30, color: '#fff', letterSpacing: 2}}>{cfg.name}</div>
        <div style={{display: 'flex', alignItems: 'baseline', gap: 8, color: stopped ? '#ff4d4d' : '#7dff8a', fontFamily, fontWeight: 900}}>
          <span style={{fontSize: 72, lineHeight: 1}}>{kmh}</span>
          <span style={{fontSize: 30}}>km/h</span>
        </div>
      </div>
    </div>
  );
};

const DistanceLabel: React.FC<{i: number; t: number; frame: number}> = ({i, t, frame}) => {
  const {fps} = useVideoConfig();
  const p = truckPhysics[i];
  const start = p.stopTime + 0.1 + 0.4;
  const pop = spring({frame: frame - Math.round(start * fps), fps, config: {damping: 9, stiffness: 170}});
  if (t < start || pop <= 0.001) return null;
  const mid = Math.max(4, (p.stopDistance - TRUCK_LEN) / 2);
  const a = project([laneX(i), 0.6, -mid], t);
  if (!a.visible) return null;
  return (
    <div style={{position: 'absolute', left: a.x, top: a.y, transform: `translate(-50%,-50%) scale(${pop})`}}>
      <div style={{...strokeText(76, 14), background: 'transparent', color: '#ffe14d'}}>{p.stopDistance} m</div>
    </div>
  );
};

const Title: React.FC<{frame: number; t: number}> = ({frame, t}) => {
  const {fps} = useVideoConfig();
  const drop = spring({frame, fps, config: {damping: 9, stiffness: 110, mass: 0.9}});
  const sub = spring({frame: frame - 7, fps, config: {damping: 10, stiffness: 120}});
  const exit = interpolate(t, [CONFIG.brakeTimeSec + 0.5, CONFIG.brakeTimeSec + 0.95], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'});
  if (exit >= 1) return null;
  return (
    <div style={{position: 'absolute', left: 0, right: 0, top: SAFE_TOP, display: 'flex', flexDirection: 'column', alignItems: 'center', gap: 6, opacity: 1 - exit, transform: `translateY(${-exit * 120}px)`}}>
      <div style={{...strokeText(112, 18), transform: `translateY(${interpolate(drop, [0, 1], [-620, 0])}px) rotate(${interpolate(drop, [0, 1], [-5, 0])}deg)`}}>{CONFIG.title}</div>
      <div style={{...strokeText(56, 12), color: '#ffe14d', transform: `translateY(${interpolate(sub, [0, 1], [-760, 0])}px)`}}>{CONFIG.subtitle}</div>
    </div>
  );
};

const EndCard: React.FC<{frame: number; t: number}> = ({frame, t}) => {
  const {fps} = useVideoConfig();
  const inK = spring({frame: frame - Math.round(END_CARD_TIME * fps), fps, config: {damping: 14, stiffness: 140}});
  if (t < END_CARD_TIME) return null;
  const w = niceName(truckPhysics[WINNER_INDEX].name);
  return (
    <div
      style={{
        position: 'absolute',
        left: 0,
        right: 0,
        top: 1100,
        height: 270,
        background: 'rgba(8,10,20,0.72)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        gap: 14,
        transform: `translateX(${interpolate(inK, [0, 1], [W, 0])}px)`,
        borderTop: '6px solid #ffd21f',
        borderBottom: '6px solid #ffd21f',
      }}
    >
      <div style={strokeText(98, 16)}>{w} wins! 🏆</div>
      <div style={{...strokeText(58, 11), color: '#ffe14d'}}>{CONFIG.followText}</div>
    </div>
  );
};

export const Overlay: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const flash = t >= CONFIG.brakeTimeSec ? Math.max(0, 1 - (t - CONFIG.brakeTimeSec) / 0.18) * 0.35 : 0;
  const showBadges = t >= 0.5;
  return (
    <div style={{position: 'absolute', inset: 0, overflow: 'hidden'}}>
      <div style={{position: 'absolute', inset: 0, background: 'radial-gradient(ellipse at 50% 55%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.22) 100%)'}} />
      {flash > 0 && <div style={{position: 'absolute', inset: 0, background: `rgba(255,255,255,${flash})`}} />}
      {showBadges && truckPhysics.map((_, i) => <SpeedBadge key={i} i={i} t={t} frame={frame} />)}
      {t >= ALL_STOPPED_TIME - 3 && truckPhysics.map((_, i) => <DistanceLabel key={i} i={i} t={t} frame={frame} />)}
      <Title frame={frame} t={t} />
      <EndCard frame={frame} t={t} />
    </div>
  );
};
