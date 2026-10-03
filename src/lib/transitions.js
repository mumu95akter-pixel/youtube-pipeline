import { useGsap } from './useGsap.js';

// Length of each transition in frames. The incoming scene starts exactly on
// its cut and the outgoing scene stays underneath this long.
export const TRANSITION_FRAMES = { cut: 0, fade: 22, zoom: 12, slide: 20, wipe: 18, glitch: 12 };

const IDENTITY = { opacity: 1, scale: 1, x: 0, blur: 0, brightness: 1, wipe: 0, glitch: 0, flash: 0, leak: 0 };

// Timelines are normalised to 1 second and seeked by progress (0-1).
// Every transition except cut/slide/wipe carries a zoom.
const ENTER = {
  // Slow zoom-through crossfade
  fade: (tl, s) =>
    tl.fromTo(s, { opacity: 0, scale: 1.12 }, { opacity: 1, scale: 1, duration: 1, ease: 'power2.out' }),
  // Fast punch-in with a light leak flash
  zoom: (tl, s) =>
    tl.fromTo(s, { scale: 1.45, blur: 14 }, { scale: 1, blur: 0, duration: 1, ease: 'expo.out' }, 0)
      .fromTo(s, { opacity: 0 }, { opacity: 1, duration: 0.25, ease: 'none' }, 0)
      .fromTo(s, { leak: 0.9 }, { leak: 0, duration: 1, ease: 'power2.out' }, 0),
  slide: (tl, s) => tl.fromTo(s, { x: 100 }, { x: 0, duration: 1, ease: 'power4.inOut' }),
  wipe: (tl, s) => tl.fromTo(s, { wipe: 100 }, { wipe: 0, duration: 1, ease: 'power3.inOut' }),
  // Zoom plus digital break-up
  glitch: (tl, s) =>
    tl.fromTo(s, { scale: 1.25 }, { scale: 1, duration: 1, ease: 'expo.out' }, 0)
      .fromTo(s, { glitch: 1, flash: 0.55 }, { glitch: 0, flash: 0, duration: 1, ease: 'steps(5)' }, 0),
};

// What the outgoing scene does while the next one comes in
const EXIT = {
  fade: (tl, s) =>
    tl.fromTo(s, { brightness: 1, scale: 1 }, { brightness: 0.5, scale: 1.08, duration: 1, ease: 'sine.inOut' }),
  zoom: (tl, s) => tl.fromTo(s, { scale: 1, blur: 0 }, { scale: 1.5, blur: 14, duration: 1, ease: 'expo.in' }),
  slide: (tl, s) =>
    tl.fromTo(s, { x: 0, brightness: 1 }, { x: -30, brightness: 0.4, duration: 1, ease: 'power4.inOut' }),
  wipe: (tl, s) => tl.fromTo(s, { x: 0 }, { x: -8, duration: 1, ease: 'power3.inOut' }),
  glitch: (tl, s) => tl.fromTo(s, { scale: 1, blur: 0 }, { scale: 1.3, blur: 6, duration: 1, ease: 'expo.in' }),
};

const progress = (frame, length) => (length ? frame / length : 1);

export const useTransition = (enterType, exitType, frame, sceneFrames) => {
  const enter = useGsap(
    (tl, s) => {
      Object.assign(s, IDENTITY);
      ENTER[enterType]?.(tl, s);
    },
    progress(frame, TRANSITION_FRAMES[enterType]),
    [enterType],
  );
  const exit = useGsap(
    (tl, s) => {
      Object.assign(s, IDENTITY);
      EXIT[exitType]?.(tl, s);
    },
    exitType ? (frame - sceneFrames) / (TRANSITION_FRAMES[exitType] || 1) : 0,
    [exitType],
  );

  return {
    opacity: enter.opacity * exit.opacity,
    scale: enter.scale * exit.scale,
    x: enter.x + exit.x,
    blur: Math.max(enter.blur, exit.blur),
    brightness: enter.brightness * exit.brightness,
    wipe: enter.wipe,
    glitch: enter.glitch,
    flash: enter.flash,
    leak: enter.leak,
  };
};
