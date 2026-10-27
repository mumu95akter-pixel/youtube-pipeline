import React from 'react';
import * as THREE from 'three';
import {CONFIG, V0, WINNER_INDEX, WINNER_TIME, truckPhysics, truckS} from './config';
import {LANE_W, REAR_AXLE, TRUCK_LEN, TS, laneX} from './layout';
import {Box} from './world';

const WHEEL_R = 0.55;
const AXLES = [1.5, 7.3, 8.6]; // z of each axle in truck-local metres (front axle, rear tandem)

const shade = (hex: string, k: number) => '#' + new THREE.Color(hex).multiplyScalar(k).getHexString();

/** nose-dip pitch (radians, negative = nose down): ramps in on the brake, springs back after the stop */
function pitchFor(i: number, t: number) {
  const p = truckPhysics[i];
  const dt = t - CONFIG.brakeTimeSec;
  if (dt < 0) return 0;
  const strength = Math.min(1, p.decel / 8.5);
  if (dt < p.stopDuration) return -0.075 * strength * Math.min(1, dt / 0.18);
  const ts = dt - p.stopDuration;
  return -0.075 * strength * Math.exp(-ts * 5) * Math.cos(ts * 14);
}

const Wheel: React.FC<{x: number; z: number; spin: number; width?: number}> = ({x, z, spin, width = 0.5}) => (
  <group position={[x, WHEEL_R, z]} rotation={[spin, 0, 0]}>
    <mesh rotation={[0, 0, Math.PI / 2]}>
      <cylinderGeometry args={[WHEEL_R, WHEEL_R, width, 18]} />
      <meshLambertMaterial color="#15171c" />
    </mesh>
    {/* hub + cross bars so the rotation is visible */}
    <mesh rotation={[0, 0, Math.PI / 2]} position={[Math.sign(x) * (width / 2 + 0.01), 0, 0]}>
      <cylinderGeometry args={[WHEEL_R * 0.62, WHEEL_R * 0.62, 0.04, 14]} />
      <meshLambertMaterial color="#cfd5dd" />
    </mesh>
    <Box p={[Math.sign(x) * (width / 2 + 0.05), 0, 0]} s={[0.04, WHEEL_R * 1.1, 0.1]} c="#3a3f48" />
    <Box p={[Math.sign(x) * (width / 2 + 0.05), 0, 0]} s={[0.04, 0.1, WHEEL_R * 1.1]} c="#3a3f48" />
  </group>
);

export const Truck: React.FC<{i: number; t: number}> = ({i, t}) => {
  const cfg = truckPhysics[i];
  const s = truckS(i, t);
  const braking = t >= CONFIG.brakeTimeSec;
  const spin = -(s + V0 * CONFIG.brakeTimeSec) / WHEEL_R; // total rolled distance / radius
  const body = cfg.color;
  const dark = shade(cfg.color, 0.72);
  const pitch = pitchFor(i, t);
  const lightOn = braking;
  const glow = lightOn ? 1 : 0;

  return (
    <group position={[laneX(i), 0, -s]} scale={TS}>
      {/* blob shadow */}
      <mesh position={[0, 0.03, 5.2]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[3.2, 11.2]} />
        <meshBasicMaterial color="#000" transparent opacity={0.33} depthWrite={false} />
      </mesh>

      {/* wheels stay on the ground, only spin */}
      {AXLES.map((az, k) => (
        <group key={k}>
          <Wheel x={-1.15} z={az} spin={spin} />
          <Wheel x={1.15} z={az} spin={spin} />
          {k > 0 && (
            <>
              <Wheel x={-0.62} z={az} spin={spin} />
              <Wheel x={0.62} z={az} spin={spin} />
            </>
          )}
        </group>
      ))}

      {/* sprung body: pitches about the middle of the wheelbase */}
      <group position={[0, 0.9, 4.6]} rotation={[pitch, 0, 0]}>
        <group position={[0, -0.9, -4.6]}>
          {/* chassis rails */}
          <Box p={[0, 0.85, 5.3]} s={[1.6, 0.35, 9.4]} c="#23262d" />
          {/* bumper, grille, headlights */}
          <Box p={[0, 0.62, 0.18]} s={[2.5, 0.42, 0.36]} c="#d7dde6" />
          <Box p={[0, 1.55, 0.42]} s={[1.9, 1.15, 0.12]} c="#1b1d22" />
          {[-0.36, 0, 0.36].map((gy, k) => (
            <Box key={k} p={[0, 1.55 + gy, 0.35]} s={[1.75, 0.07, 0.06]} c="#e9edf3" />
          ))}
          <Box p={[-1.0, 1.85, 0.4]} s={[0.4, 0.3, 0.1]} c="#fff7c2" basic />
          <Box p={[1.0, 1.85, 0.4]} s={[0.4, 0.3, 0.1]} c="#fff7c2" basic />
          {/* cab */}
          <Box p={[0, 1.95, 1.5]} s={[2.5, 2.3, 2.2]} c={body} />
          <Box p={[0, 2.4, 0.43]} s={[2.2, 0.95, 0.1]} c="#1d3a5a" />
          <Box p={[-1.27, 2.45, 1.4]} s={[0.05, 0.85, 1.2]} c="#1d3a5a" />
          <Box p={[1.27, 2.45, 1.4]} s={[0.05, 0.85, 1.2]} c="#1d3a5a" />
          <Box p={[0, 1.2, 1.5]} s={[2.54, 0.12, 2.24]} c="#ffffff" />
          {/* roof fairing + sleeper */}
          <Box p={[0, 3.35, 1.7]} s={[2.4, 0.7, 1.8]} c={dark} r={[0.22, 0, 0]} />
          <Box p={[0, 2.3, 3.4]} s={[2.5, 3.0, 1.3]} c={body} />
          {/* tanks */}
          {[-1.3, 1.3].map((tx) => (
            <mesh key={tx} position={[tx, 1.0, 4.6]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.38, 0.38, 2.0, 12]} />
              <meshLambertMaterial color="#c8d0da" />
            </mesh>
          ))}
          {/* cargo box in the lane colour with a white band */}
          <Box p={[0, 2.5, 7.55]} s={[2.5, 3.3, 5.7]} c={body} />
          <Box p={[0, 2.5, 7.55]} s={[2.54, 0.75, 5.74]} c="#ffffff" />
          <Box p={[0, 4.17, 7.55]} s={[2.4, 0.06, 5.5]} c={dark} />
          {/* rear: bumper bar, tail lights */}
          <Box p={[0, 0.7, 10.35]} s={[2.5, 0.3, 0.2]} c="#2b2e35" />
          {[-0.95, 0.95].map((lx) => (
            <React.Fragment key={lx}>
              <Box p={[lx, 1.3, 10.42]} s={[0.55, 0.38, 0.1]} c={lightOn ? '#ff2630' : '#5b0d12'} basic />
              {lightOn && (
                <mesh position={[lx, 1.3, 10.6]}>
                  <sphereGeometry args={[0.5, 12, 8]} />
                  <meshBasicMaterial color="#ff2a2a" transparent opacity={0.3 * glow} depthWrite={false} blending={THREE.AdditiveBlending} />
                </mesh>
              )}
            </React.Fragment>
          ))}
        </group>
      </group>
    </group>
  );
};

/** Short tyre-skid marks behind the rear tandem, only as long as the last ~20 m. */
export const SkidMarks: React.FC<{i: number; t: number}> = ({i, t}) => {
  const s = truckS(i, t);
  if (s <= 0.2) return null;
  const SKID_MAX = 20;
  // rear axle travels from sBrake-REAR_AXLE to s-REAR_AXLE
  const endS = s - REAR_AXLE;
  const startS = Math.max(-REAR_AXLE, endS - SKID_MAX);
  const len = endS - startS;
  const midZ = -(startS + endS) / 2;
  const x0 = laneX(i);
  return (
    <group>
      {[-1.72, -0.93, 0.93, 1.72].map((dx) => (
        <mesh key={dx} position={[x0 + dx, 0.06, midZ]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[0.32, len]} />
          <meshBasicMaterial color="#0a0b0d" transparent opacity={0.78} depthWrite={false} />
        </mesh>
      ))}
    </group>
  );
};

const PUFF_STEP = 0.07;
const PUFF_LIFE = 1.3;

export const Smoke: React.FC<{i: number; t: number}> = ({i, t}) => {
  const p = truckPhysics[i];
  const tb = CONFIG.brakeTimeSec;
  const emitFor = Math.min(p.stopDuration, 1.8);
  const puffs: React.ReactNode[] = [];
  for (let k = 0; k * PUFF_STEP < emitFor; k++) {
    const t0 = tb + k * PUFF_STEP;
    const age = t - t0;
    if (age < 0 || age > PUFF_LIFE) continue;
    const u = age / PUFF_LIFE;
    const wz = -(truckS(i, t0) - REAR_AXLE); // rear axle at emission time
    for (const side of [-1, 1]) {
      const jitter = Math.sin(k * 12.9898 + side * 3.1) * 0.5;
      puffs.push(
        <mesh
          key={`${k}-${side}`}
          position={[laneX(i) + side * (1.15 * TS + age * (1.1 + jitter)), 0.5 + age * 2.0 + jitter * 0.3, wz + age * 3 + jitter]}
          scale={0.5 + 2.0 * Math.sqrt(u)}
        >
          <sphereGeometry args={[0.8, 10, 8]} />
          <meshBasicMaterial color="#eef0f2" transparent opacity={0.5 * Math.pow(1 - u, 1.5)} depthWrite={false} />
        </mesh>,
      );
    }
  }
  return <group>{puffs}</group>;
};

const MEASURE_RUN = 0.55;
const ease = (x: number) => 1 - Math.pow(1 - Math.min(1, Math.max(0, x)), 3);

/** Yellow measuring line from the brake line to the stopped truck's nose. */
export const MeasureLine: React.FC<{i: number; t: number}> = ({i, t}) => {
  const p = truckPhysics[i];
  const k = ease((t - p.stopTime - 0.1) / MEASURE_RUN);
  if (k <= 0) return null;
  const len = p.stopDistance * k;
  const x = laneX(i);
  return (
    <group>
      <Box p={[x, 0.09, -len / 2]} s={[0.55, 0.03, len]} c="#ffd400" basic />
      <Box p={[x, 0.1, 0]} s={[LANE_W * 0.7, 0.03, 0.5]} c="#ffd400" basic />
      {k > 0.98 && <Box p={[x, 0.1, -p.stopDistance - 0.6]} s={[LANE_W * 0.7, 0.03, 0.5]} c="#ffd400" basic />}
    </group>
  );
};

/** Pulsing gold pad under the winning truck. */
export const WinnerGlow: React.FC<{t: number}> = ({t}) => {
  if (t < WINNER_TIME) return null;
  const age = t - WINNER_TIME;
  const k = Math.min(1, age / 0.35);
  const pulse = 0.65 + 0.35 * Math.sin(age * 9);
  const p = truckPhysics[WINNER_INDEX];
  return (
    <group position={[laneX(WINNER_INDEX), 0.1, -(p.stopDistance - TRUCK_LEN / 2 + 1)]} scale={[k, 1, k]}>
      {[-1, 1].map((sx) => (
        <Box key={sx} p={[(sx * LANE_W * 0.9) / 2, 0, 0]} s={[0.4, 0.03, TRUCK_LEN + 3]} c="#ffd21f" basic o={0.45 + 0.5 * pulse} />
      ))}
      {[-1, 1].map((sz) => (
        <Box key={sz} p={[0, 0, (sz * (TRUCK_LEN + 3)) / 2]} s={[LANE_W * 0.9, 0.03, 0.4]} c="#ffd21f" basic o={0.45 + 0.5 * pulse} />
      ))}
    </group>
  );
};
