import {CONFIG, V0, WINNER_INDEX, truckPhysics} from './config';
import {SPREAD, TRUCK_LEN, laneX} from './layout';

const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
const smooth = (x: number) => {
  const u = clamp01(x);
  return u * u * (3 - 2 * u);
};
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

export type Cam = {pos: [number, number, number]; look: [number, number, number]; fov: number};

const TB = CONFIG.brakeTimeSec;
const TC = 1.25; // seconds the chase camera takes to bleed its speed off
const BACK = 41 * SPREAD;

/** Forward position (s, metres past the brake line) of the chase camera, velocity-continuous at the brake. */
export function chaseCamS(t: number) {
  if (t < TB) return V0 * (t - TB) - BACK;
  const u = clamp01((t - TB) / TC);
  return -BACK + ((V0 * TC) / 2) * (1 - (1 - u) * (1 - u));
}

/** Forward speed of the camera in m/s (used to fade the speed streaks). */
export function camSpeed(t: number) {
  if (t < TB) return V0;
  const u = (t - TB) / TC;
  return u >= 1 ? 0 : V0 * (1 - u);
}

export function getCamera(t: number): Cam {
  // 1) chase
  const cs = chaseCamS(t);
  const chase = {
    pos: [0, 9.5 * SPREAD, -cs] as [number, number, number],
    look: [0, 1.0, -(cs + 40)] as [number, number, number],
    fov: 58,
  };
  // 2) overview that shows the line and all the stopping spots
  const overview = {
    pos: [0, 22 * SPREAD, 27 * SPREAD] as [number, number, number],
    look: [0, 0, -(28 + (SPREAD - 1) * 6)] as [number, number, number],
    fov: 52,
  };
  // 3) slow push-in on the winner
  const win = truckPhysics[WINNER_INDEX];
  const wx = laneX(WINNER_INDEX);
  const side = wx <= 0 ? -1 : 1;
  const push = {
    pos: [wx + side * 10, 9, -(win.stopDistance - TRUCK_LEN - 21)] as [number, number, number],
    look: [wx, 2.2, -(win.stopDistance - TRUCK_LEN * 0.55)] as [number, number, number],
    fov: 46,
  };

  const w1 = smooth((t - (TB + 0.45)) / 2.5);
  const w2 = smooth((t - win.stopTime) / (CONFIG.durationSec - win.stopTime));
  const mix = (k: 'pos' | 'look') =>
    [0, 1, 2].map((a) => lerp(lerp(chase[k][a], overview[k][a], w1), push[k][a], w2)) as [number, number, number];
  const pos = mix('pos');
  const look = mix('look');
  const fov = lerp(lerp(chase.fov, overview.fov, w1), push.fov, w2);

  // 4) deterministic handheld-ish shake: strong at speed, a kick on the brake, then settles
  const speedK = clamp01((t - 0.45) / 0.3) * (camSpeed(t) / V0);
  const kick = t > TB ? Math.exp(-(t - TB) * 4.5) : 0;
  const amp = 0.1 * speedK + 0.55 * kick + 0.015;
  const sx = Math.sin(t * 61.3) + 0.6 * Math.sin(t * 97.1 + 1.3);
  const sy = Math.sin(t * 73.7 + 0.4) + 0.6 * Math.sin(t * 113.9 + 2.1);
  pos[0] += sx * amp * 0.6;
  pos[1] += sy * amp * 0.5;
  look[0] += sx * amp * 0.9;
  look[1] += sy * amp * 0.7;

  return {pos, look, fov};
}

