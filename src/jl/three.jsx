import React, { useLayoutEffect, useMemo, useRef } from 'react';
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from 'remotion';
import * as THREE from 'three';

// Deterministic three.js: the scene is built once per mount, and each Remotion frame sets the camera/particles
// from the frame number and renders synchronously (preserveDrawingBuffer) before the frame is captured.
const useThree = (build, W = 1920, H = 1080) => {
  const ref = useRef(null); const st = useRef(null);
  if (typeof window !== 'undefined' && !st.current && ref.current) st.current = null;
  const ensure = () => {
    if (st.current || !ref.current) return st.current;
    const renderer = new THREE.WebGLRenderer({ canvas: ref.current, antialias: true, alpha: true, preserveDrawingBuffer: true });
    renderer.setPixelRatio(1); renderer.setSize(W, H, false); renderer.setClearColor(0x000000, 0);
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    st.current = { renderer, ...build() }; return st.current;
  };
  return { ref, ensure };
};

// ---------- the neutral 3D head (no real person) ----------
const buildHead = () => {
  const scene = new THREE.Scene();
  const skin = new THREE.MeshStandardMaterial({ color: 0xd9c3a8, roughness: 0.62, metalness: 0.0, flatShading: false });
  const dark = new THREE.MeshStandardMaterial({ color: 0x2b2420, roughness: 0.4 });
  const g = new THREE.Group();
  const head = new THREE.Mesh(new THREE.SphereGeometry(0.1, 64, 64), skin); head.scale.set(0.78, 1.0, 0.86); g.add(head);
  const jaw = new THREE.Mesh(new THREE.SphereGeometry(0.075, 48, 48), skin); jaw.scale.set(0.9, 0.62, 0.9); jaw.position.set(0, -0.06, 0.012); g.add(jaw);
  const nose = new THREE.Mesh(new THREE.ConeGeometry(0.016, 0.05, 32), skin); nose.rotation.x = Math.PI / 2; nose.position.set(0, -0.004, 0.096); g.add(nose);
  const tip = new THREE.Mesh(new THREE.SphereGeometry(0.0125, 32, 32), skin); tip.position.set(0, -0.016, 0.112); g.add(tip);
  [-1, 1].forEach((sx) => {
    const eye = new THREE.Mesh(new THREE.SphereGeometry(0.0105, 32, 32), dark); eye.position.set(0.032 * sx, 0.02, 0.078); g.add(eye);
    const ear = new THREE.Mesh(new THREE.SphereGeometry(0.02, 24, 24), skin); ear.scale.set(0.4, 1, 0.7); ear.position.set(0.079 * sx, 0.0, 0.0); g.add(ear);
    const brow = new THREE.Mesh(new THREE.BoxGeometry(0.028, 0.004, 0.01), dark); brow.position.set(0.032 * sx, 0.042, 0.083); brow.rotation.z = -0.08 * sx; g.add(brow);
  });
  const mouth = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.004, 0.008), new THREE.MeshStandardMaterial({ color: 0x8a5a4c })); mouth.position.set(0, -0.05, 0.083); g.add(mouth);
  const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.12, 32), skin); neck.position.set(0, -0.13, -0.01); g.add(neck);
  scene.add(g);
  scene.add(new THREE.HemisphereLight(0xfff4e6, 0x30261e, 1.0));
  const key = new THREE.DirectionalLight(0xffffff, 1.6); key.position.set(0.6, 0.8, 1.2); scene.add(key);
  const rim = new THREE.DirectionalLight(0x9fb8ff, 0.7); rim.position.set(-1, 0.4, -0.6); scene.add(rim);
  const camera = new THREE.PerspectiveCamera(50, 16 / 9, 0.01, 50);
  return { scene, camera, g };
};
// dist in metres (0.3 = ~1 ft "selfie distance", 1.5 = ~5 ft, 6 = long telephoto). The frame height is held constant
// so the head stays the same size and only the perspective changes (that is what the lens study measured).
export const LensHead = ({ dist = 0.3, yaw = 0.35, frameH = 0.36 }) => {
  const { ref, ensure } = useThree(buildHead);
  useLayoutEffect(() => {
    const s = ensure(); if (!s) return;
    const fov = 2 * Math.atan(frameH / (2 * dist)) * 180 / Math.PI;
    s.camera.fov = fov; s.camera.position.set(Math.sin(yaw) * dist, 0.0, Math.cos(yaw) * dist); s.camera.lookAt(0, -0.01, 0); s.camera.updateProjectionMatrix();
    s.renderer.render(s.scene, s.camera);
  });
  return <canvas ref={ref} width={1920} height={1080} style={{ width: '100%', height: '100%' }} />;
};

// ---------- soft particles (08: filler gel dissolving; 18: a face dissolving into an 'average' blur and back) ----------
const rnd = (i) => { const x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
const buildPts = (N, mode) => () => {
  const scene = new THREE.Scene(); const camera = new THREE.OrthographicCamera(-960, 960, 540, -540, -1000, 1000);
  const geo = new THREE.BufferGeometry(); const pos = new Float32Array(N * 3); geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  const canvas = document.createElement('canvas'); canvas.width = canvas.height = 64; const cx = canvas.getContext('2d');
  const gr = cx.createRadialGradient(32, 32, 0, 32, 32, 32); gr.addColorStop(0, 'rgba(255,255,255,1)'); gr.addColorStop(0.4, 'rgba(255,255,255,0.45)'); gr.addColorStop(1, 'rgba(255,255,255,0)'); cx.fillStyle = gr; cx.fillRect(0, 0, 64, 64);
  const mat = new THREE.PointsMaterial({ size: mode === 'gel' ? 12 : 9, map: new THREE.CanvasTexture(canvas), transparent: true, depthWrite: false, opacity: 0.85, color: mode === 'gel' ? 0xbfe3ff : 0xf3e2c4, blending: THREE.AdditiveBlending });
  scene.add(new THREE.Points(geo, mat));
  // targets: gel = beads clustered in blobs; face = points on a simple face outline (oval, eyes, nose line, mouth)
  const home = new Float32Array(N * 2); const away = new Float32Array(N * 2);
  for (let i = 0; i < N; i++) {
    let x, y;
    if (mode === 'gel') { const b = Math.floor(rnd(i) * 9); const bx = -520 + (b % 3) * 520, by = -230 + Math.floor(b / 3) * 230; const r = 70 * Math.sqrt(rnd(i + 7)), a = rnd(i + 3) * 6.283; x = bx + r * Math.cos(a); y = by + r * Math.sin(a); }
    else {
      const u = rnd(i); const a = rnd(i + 9) * 6.283;
      if (u < 0.55) { x = 260 * Math.cos(a); y = 340 * Math.sin(a); } else if (u < 0.7) { const s = rnd(i + 2) < 0.5 ? -1 : 1; x = s * 95 + 38 * Math.cos(a); y = 70 + 18 * Math.sin(a); }
      else if (u < 0.82) { x = 6 * Math.cos(a); y = 40 - 140 * rnd(i + 4); } else { x = -80 + 160 * rnd(i + 5); y = -150 + 14 * Math.sin(x / 26); }
      x += (rnd(i + 11) - 0.5) * 8; y += (rnd(i + 12) - 0.5) * 8;
    }
    home[i * 2] = x; home[i * 2 + 1] = y;
    const r = (mode === 'gel' ? 900 : 380) * Math.sqrt(rnd(i + 21)), a2 = rnd(i + 23) * 6.283; away[i * 2] = r * Math.cos(a2) * (mode === 'gel' ? 1 : 0.8); away[i * 2 + 1] = r * Math.sin(a2);
  }
  return { scene, camera, geo, pos, home, away, mat, N };
};
// mix: 0 = formed (beads / face), 1 = dissolved (drifted, faded / averaged blur)
export const Particles = ({ mode = 'gel', mix = 0, N = mode === 'gel' ? 4200 : 1600 }) => {
  const frame = useCurrentFrame();
  const builder = useMemo(() => buildPts(N, mode), [N, mode]);
  const { ref, ensure } = useThree(builder);
  useLayoutEffect(() => {
    const s = ensure(); if (!s) return;
    for (let i = 0; i < s.N; i++) {
      const wob = Math.sin(frame * 0.05 + i) * 3;
      s.pos[i * 3] = s.home[i * 2] * (1 - mix) + s.away[i * 2] * mix + wob; s.pos[i * 3 + 1] = s.home[i * 2 + 1] * (1 - mix) + s.away[i * 2 + 1] * mix + Math.cos(frame * 0.04 + i) * 3; s.pos[i * 3 + 2] = 0;
    }
    s.geo.attributes.position.needsUpdate = true; s.mat.opacity = mode === 'gel' ? 0.85 * (1 - 0.6 * mix) : 0.9 - 0.35 * mix;
    s.renderer.render(s.scene, s.camera);
  });
  return <canvas ref={ref} width={1920} height={1080} style={{ width: '100%', height: '100%', filter: mode === 'face' ? `blur(${mix * 6}px)` : undefined }} />;
};
