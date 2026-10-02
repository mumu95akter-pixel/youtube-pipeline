import { useGsap } from './useGsap.js';

// Length of each transition in frames. The incoming scene starts exactly on
// its (beat-snapped) cut and the outgoing scene stays underneath this long.
export const TRANSITION_FRAMES = { cut: 0, fade: 18, zoom: 16, slide: 20, wipe: 18, glitch: 10 };

const IDENTITY = { opacity: 1, scale: 1, x: 0, blur: 0, brightness: 1, wipe: 0, glitch: 0, flash: 0 };

// Timelines are normalised to 1 second and seeked by progress (0-1)
const ENTER = {
  fade: (tl, s) => tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: 1, ease: 'sine.inOut' }),
  zoom: (tl, s) =>
    tl.fromTo(s, { scale: 1.3, opacity: 0, blur: 18 }, { scale: 1, opacity: 1, blur: 0, duration: 1, ease: 'expo.out' }),
  slide: (tl, s) => tl.fromTo(s, { x: 100 }, { x: 0, duration: 1, ease: 'power4.inOut' }),
  wipe: (tl, s) => tl.fromTo(s, { wipe: 100 }, { wipe: 0, duration: 1, ease: 'power3.inOut' }),
  glitch: (tl, s) =>
    tl.fromTo(s, { glitch: 1, flash: 0.55 }, { glitch: 0, flash: 0, duration: 1, ease: 'steps(5)' }),
};

// What the outgoing scene does while the next one comes in
const EXIT = {
  fade: (tl, s) => tl.fromTo(s, { brightness: 1 }, { brightness: 0.55, duration: 1, ease: 'sine.inOut' }),
  zoom: (tl, s) => tl.fromTo(s, { scale: 1, blur: 0 }, { scale: 1.25, blur: 10, duration: 1, ease: 'expo.in' }),
  slide: (tl, s) =>
    tl.fromTo(s, { x: 0, brightness: 1 }, { x: -30, brightness: 0.4, duration: 1, ease: 'power4.inOut' }),
  wipe: (tl, s) => tl.fromTo(s, { x: 0 }, { x: -8, duration: 1, ease: 'power3.inOut' }),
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
  };
};
