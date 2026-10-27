import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {getCamera} from './camera';
import {CONFIG, V0, WINNER_TIME, truckPhysics, truckV} from './config';
import {Overlay} from './overlay';
import {Lights, Road, BrakeLine, Sky, Streaks, SKY_HORIZON} from './world';
import {MeasureLine, SkidMarks, Smoke, Truck, WinnerGlow} from './truck';

const Scene: React.FC = () => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const t = frame / fps;
  const camera = useThree((s) => s.camera) as import('three').PerspectiveCamera;
  const c = getCamera(t);
  camera.position.set(...c.pos);
  camera.fov = c.fov;
  camera.near = 0.5;
  camera.far = 1600;
  camera.lookAt(...c.look);
  camera.updateProjectionMatrix();

  return (
    <>
      <fog attach="fog" args={[SKY_HORIZON, 110, 470]} />
      <Lights />
      <Sky />
      <Road />
      <BrakeLine />
      <Streaks />
      {truckPhysics.map((_, i) => (
        <React.Fragment key={i}>
          <SkidMarks i={i} t={t} />
          <MeasureLine i={i} t={t} />
          <Truck i={i} t={t} />
          <Smoke i={i} t={t} />
        </React.Fragment>
      ))}
      <WinnerGlow t={t} />
    </>
  );
};

const Sfx: React.FC = () => {
  const {fps, durationInFrames} = useVideoConfig();
  const f = (sec: number) => Math.round(sec * fps);
  const engineVol = (frame: number) => {
    const t = frame / fps;
    const avg = truckPhysics.reduce((a, _, i) => a + truckV(i, t), 0) / truckPhysics.length / V0;
    const fadeIn = Math.min(1, t / 0.25);
    const fadeOut = Math.min(1, (durationInFrames - frame) / (0.6 * fps));
    return (0.08 + 0.3 * avg) * fadeIn * fadeOut;
  };
  return (
    <>
      <Audio src={staticFile('audio/engine.wav')} loop volume={engineVol} />
      <Sequence from={0}>
        <Audio src={staticFile('audio/whoosh.wav')} volume={0.75} />
      </Sequence>
      <Sequence from={f(0.12)}>
        <Audio src={staticFile('audio/thud.wav')} volume={0.7} />
      </Sequence>
      <Sequence from={f(CONFIG.brakeTimeSec)}>
        <Audio src={staticFile('audio/screech.wav')} volume={0.8} />
      </Sequence>
      <Sequence from={f(WINNER_TIME)}>
        <Audio src={staticFile('audio/ding.wav')} volume={0.85} />
        <Audio src={staticFile('audio/thud.wav')} volume={0.6} />
      </Sequence>
    </>
  );
};

export const BrakeTest: React.FC = () => (
  <AbsoluteFill style={{background: SKY_HORIZON}}>
    <ThreeCanvas
      width={CONFIG.width}
      height={CONFIG.height}
      flat
      gl={{antialias: true}}
      camera={{fov: 60, near: 0.5, far: 1600, position: [0, 7, 40]}}
    >
      <Scene />
    </ThreeCanvas>
    <Overlay />
    <Sfx />
  </AbsoluteFill>
);
