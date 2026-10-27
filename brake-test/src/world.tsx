import React, {useEffect, useMemo, useState} from 'react';
import * as THREE from 'three';
import {continueRender, delayRender, useCurrentFrame, useVideoConfig} from 'remotion';
import {camSpeed, getCamera} from './camera';
import {V0} from './config';
import {LANE_W, N, ROAD_FAR_Z, ROAD_HALF, ROAD_NEAR_Z} from './layout';
import {fontFamily, waitUntilDone} from './fonts';

export const SKY_HORIZON = '#d9f0ff';
export const SKY_TOP = '#49aaff';

// small deterministic PRNG so scenery is identical on every frame / every machine
function prng(seed: number) {
  let s = seed >>> 0;
  return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296);
}

const ROAD_LEN = ROAD_NEAR_Z - ROAD_FAR_Z;
const ROAD_MID = (ROAD_NEAR_Z + ROAD_FAR_Z) / 2;

export const Sky: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const cam = getCamera(frame / fps);
  const geo = useMemo(() => {
    const g = new THREE.SphereGeometry(900, 32, 20);
    const pos = g.attributes.position;
    const cols: number[] = [];
    const top = new THREE.Color(SKY_TOP);
    const hor = new THREE.Color(SKY_HORIZON);
    for (let i = 0; i < pos.count; i++) {
      const k = Math.pow(Math.min(1, Math.max(0, pos.getY(i) / 900)), 0.55);
      const c = hor.clone().lerp(top, k);
      cols.push(c.r, c.g, c.b);
    }
    g.setAttribute('color', new THREE.Float32BufferAttribute(cols, 3));
    return g;
  }, []);
  const clouds = useMemo(() => {
    const r = prng(7);
    return Array.from({length: 14}, () => ({
      x: (r() - 0.5) * 1100,
      y: 90 + r() * 160,
      z: -(450 + r() * 200),
      s: 22 + r() * 40,
    }));
  }, []);
  return (
    <group position={[cam.pos[0], 0, cam.pos[2]]}>
      <mesh geometry={geo}>
        <meshBasicMaterial vertexColors side={THREE.BackSide} fog={false} depthWrite={false} />
      </mesh>
      {clouds.map((c, i) => (
        <group key={i} position={[c.x, c.y, c.z]}>
          {[-1, 0, 1].map((k) => (
            <mesh key={k} position={[k * c.s * 0.7, Math.abs(k) * -c.s * 0.05, 0]} scale={[c.s, c.s * 0.28, c.s * 0.5]}>
              <sphereGeometry args={[1, 12, 8]} />
              <meshBasicMaterial color="#ffffff" fog={false} transparent opacity={0.92} />
            </mesh>
          ))}
        </group>
      ))}
    </group>
  );
};

export const Lights: React.FC = () => (
  <>
    <ambientLight intensity={1.05} />
    <hemisphereLight args={['#cfeaff', '#7bb450', 0.7]} />
    <directionalLight position={[40, 90, 30]} intensity={1.7} color="#fff3dc" />
  </>
);

export const Box: React.FC<{
  p: [number, number, number];
  s: [number, number, number];
  c: string;
  basic?: boolean;
  o?: number;
  r?: [number, number, number];
}> = ({p, s, c, basic, o, r}) => (
  <mesh position={p} scale={s} rotation={r}>
    <boxGeometry args={[1, 1, 1]} />
    {basic ? (
      <meshBasicMaterial color={c} transparent={o !== undefined} opacity={o ?? 1} depthWrite={o === undefined} />
    ) : (
      <meshLambertMaterial color={c} />
    )}
  </mesh>
);

export const Road: React.FC = () => {
  const items = useMemo(() => {
    const dashes: number[] = [];
    for (let z = ROAD_NEAR_Z; z > ROAD_FAR_Z; z -= 12) dashes.push(z);
    const bands: number[] = [];
    for (let z = ROAD_NEAR_Z; z > ROAD_FAR_Z; z -= 20) bands.push(z);
    const dividers: number[] = [];
    for (let i = 1; i < N; i++) dividers.push((i - N / 2) * LANE_W);
    const r = prng(42);
    const posts: number[] = [];
    for (let z = ROAD_NEAR_Z; z > -300; z -= 18) posts.push(z);
    const trees = Array.from({length: 70}, () => {
      const side = r() < 0.5 ? -1 : 1;
      return {x: side * (ROAD_HALF + 9 + r() * 55), z: ROAD_NEAR_Z - r() * 420, h: 5 + r() * 6, hue: r()};
    });
    return {dashes, bands, dividers, posts, trees};
  }, []);
  const edge = ROAD_HALF - 0.7;
  return (
    <group>
      {/* asphalt + subtle alternating bands that make speed readable */}
      <Box p={[0, -0.02, ROAD_MID]} s={[ROAD_HALF * 2, 0.04, ROAD_LEN]} c="#3b3f47" />
      {items.bands.map((z) => (
        <Box key={z} p={[0, 0.005, z - 5]} s={[ROAD_HALF * 2, 0.02, 10]} c="#444851" />
      ))}
      {/* grass with mown stripes */}
      {[-1, 1].map((side) => (
        <group key={side}>
          <Box p={[side * (ROAD_HALF + 200), -0.1, ROAD_MID]} s={[400, 0.04, ROAD_LEN]} c="#4fb83a" />
          {items.bands.map((z, i) =>
            i % 2 === 0 ? <Box key={z} p={[side * (ROAD_HALF + 200), -0.07, z - 10]} s={[400, 0.02, 20]} c="#5ccb42" /> : null,
          )}
          <Box p={[side * (ROAD_HALF + 0.5), -0.01, ROAD_MID]} s={[1, 0.05, ROAD_LEN]} c="#8a8f98" />
        </group>
      ))}
      {/* edge lines + dashed lane dividers */}
      {[-edge, edge].map((x) => (
        <Box key={x} p={[x, 0.03, ROAD_MID]} s={[0.3, 0.02, ROAD_LEN]} c="#ffffff" />
      ))}
      {items.dividers.map((x) =>
        items.dashes.map((z) => <Box key={`${x}-${z}`} p={[x, 0.03, z]} s={[0.28, 0.02, 5]} c="#ffffff" />),
      )}
      {/* roadside posts */}
      {[-1, 1].map((side) =>
        items.posts.map((z) => (
          <group key={`${side}-${z}`} position={[side * (ROAD_HALF + 1.6), 0, z]}>
            <Box p={[0, 0.7, 0]} s={[0.25, 1.4, 0.25]} c="#ffffff" />
            <Box p={[0, 1.15, 0]} s={[0.27, 0.35, 0.27]} c="#ff3b30" />
          </group>
        )),
      )}
      {/* low-poly trees */}
      {items.trees.map((t, i) => (
        <group key={i} position={[t.x, 0, t.z]}>
          <mesh position={[0, t.h * 0.2, 0]}>
            <cylinderGeometry args={[0.35, 0.5, t.h * 0.4, 6]} />
            <meshLambertMaterial color="#7a4a24" />
          </mesh>
          <mesh position={[0, t.h * 0.65, 0]}>
            <coneGeometry args={[t.h * 0.32, t.h * 0.8, 7]} />
            <meshLambertMaterial color={t.hue < 0.5 ? '#2f9e44' : '#3fb950'} />
          </mesh>
        </group>
      ))}
    </group>
  );
};

/** Red/white checker stripe + painted BRAKE lettering across every lane. */
export const BrakeLine: React.FC = () => {
  const [tex, setTex] = useState<THREE.CanvasTexture | null>(null);
  useEffect(() => {
    const h = delayRender('brake-line-text');
    waitUntilDone()
      .then(() => document.fonts.load(`900 220px ${fontFamily}`))
      .then(() => {
        const c = document.createElement('canvas');
        c.width = 2048;
        c.height = 512;
        const g = c.getContext('2d')!;
        g.font = `900 400px ${fontFamily}`;
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.lineJoin = 'round';
        g.lineWidth = 34;
        g.strokeStyle = '#d4101a';
        g.strokeText('BRAKE', c.width / 2, c.height / 2 + 12);
        g.fillStyle = '#ffffff';
        g.fillText('BRAKE', c.width / 2, c.height / 2 + 12);
        const t = new THREE.CanvasTexture(c);
        t.colorSpace = THREE.SRGBColorSpace;
        t.anisotropy = 8;
        setTex(t);
        continueRender(h);
      })
      .catch(() => continueRender(h));
  }, []);

  const w = (ROAD_HALF - 0.7) * 2;
  const cells = Math.round(w / 1.3);
  const cw = w / cells;
  return (
    <group>
      {[0, 1].map((row) =>
        Array.from({length: cells}, (_, k) => (
          <Box
            key={`${row}-${k}`}
            p={[-w / 2 + cw * (k + 0.5), 0.045, -0.5 + row]}
            s={[cw, 0.02, 1.0]}
            c={(k + row) % 2 === 0 ? '#e0101a' : '#ffffff'}
          />
        )),
      )}
      {tex && (
        <mesh position={[0, 0.05, 5.2]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[w * 0.92, (w * 0.92) / 4]} />
          <meshBasicMaterial map={tex} transparent depthWrite={false} />
        </mesh>
      )}
    </group>
  );
};

/** White speed streaks that fade in/out with the camera's speed. */
export const Streaks: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const speedK = (camSpeed(t) / V0) * Math.min(1, Math.max(0, (t - 0.35) / 0.35));
  const streaks = useMemo(() => {
    const r = prng(99);
    return Array.from({length: 150}, () => {
      const onRoad = r() < 0.6;
      return {
        x: onRoad ? (r() - 0.5) * ROAD_HALF * 2 : (r() < 0.5 ? -1 : 1) * (ROAD_HALF + r() * 14),
        y: onRoad ? 0.07 : 0.2 + r() * 5,
        z: 110 - r() * 270,
        len: 10 + r() * 24,
        w: 0.12 + r() * 0.25,
      };
    });
  }, []);
  const camZ = getCamera(t).pos[2];
  if (speedK <= 0.01) return null;
  return (
    <group>
      {streaks.filter((s) => s.z + s.len / 2 < camZ - 14 && s.z > camZ - 230).map((s, i) => (
        <mesh key={i} position={[s.x, s.y, s.z]} rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[s.w, s.len]} />
          <meshBasicMaterial color="#ffffff" transparent opacity={0.5 * speedK} depthWrite={false} />
        </mesh>
      ))}
    </group>
  );
};
