// Everything you'd want to change for a new version of the video lives here.
// Add/remove entries in `trucks` (1–6 work well) and change stopDistance to pick the winner.

export type TruckConfig = {
  name: string; // shown on the speed badge
  color: string; // cab paint
  stopDistance: number; // metres from the brake line to the front bumper once stopped
};

export const CONFIG = {
  fps: 30,
  width: 1080,
  height: 1920,
  durationSec: 8,

  title: 'BRAKE TEST 🛑',
  subtitle: 'Which truck stops first?',
  followText: 'Follow for more tests',

  speedKmh: 90, // all trucks start at this speed
  brakeTimeSec: 1.7, // moment every truck hits the brakes at the line
  endCardSec: 1, // length of the closing card

  trucks: [
    { name: 'TRUCK A', color: '#1f6bff', stopDistance: 38 },
    { name: 'TRUCK B', color: '#ff8a00', stopDistance: 46 },
    { name: 'TRUCK C', color: '#ee1c25', stopDistance: 55 },
  ] as TruckConfig[],
};

// ---------------------------------------------------------------------------
// Derived values (don't edit)
// ---------------------------------------------------------------------------
export const TOTAL_FRAMES = Math.round(CONFIG.durationSec * CONFIG.fps);
export const V0 = CONFIG.speedKmh / 3.6; // m/s

export const truckPhysics = CONFIG.trucks.map((t) => {
  const decel = (V0 * V0) / (2 * t.stopDistance); // v² = 2ad
  const stopDuration = V0 / decel; // = 2d / v
  return { ...t, decel, stopDuration, stopTime: CONFIG.brakeTimeSec + stopDuration };
});

export const WINNER_INDEX = truckPhysics.reduce(
  (best, t, i, arr) => (t.stopDistance < arr[best].stopDistance ? i : best),
  0,
);
export const ALL_STOPPED_TIME = Math.max(...truckPhysics.map((t) => t.stopTime));
export const WINNER_TIME = ALL_STOPPED_TIME + 0.1;
export const END_CARD_TIME = CONFIG.durationSec - CONFIG.endCardSec;

/** Distance travelled past the brake line (negative = still approaching). Closed form, frame-driven. */
export function truckS(i: number, t: number): number {
  const p = truckPhysics[i];
  const dt = t - CONFIG.brakeTimeSec;
  if (dt <= 0) return V0 * dt;
  if (dt >= p.stopDuration) return p.stopDistance;
  return V0 * dt - 0.5 * p.decel * dt * dt;
}

/** Current speed in m/s. */
export function truckV(i: number, t: number): number {
  const p = truckPhysics[i];
  const dt = t - CONFIG.brakeTimeSec;
  if (dt <= 0) return V0;
  if (dt >= p.stopDuration) return 0;
  return V0 - p.decel * dt;
}
