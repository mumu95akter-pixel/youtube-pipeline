export const msToFrames = (ms, fps) => Math.round((ms / 1000) * fps);

const MIN_IMAGE_MS = 1500;
const MIN_CLIP_MS = 500;
const SNAP_WINDOW_MS = 400;

const snapToBeat = (target, beats, low, high) => {
  let best = target;
  for (const b of beats) {
    if (b >= low && b <= high && Math.abs(b - target) <= SNAP_WINDOW_MS
        && Math.abs(b - target) < Math.abs(best - target)) {
      best = b;
    }
    if (best !== target && b > target) break;
  }
  return best;
};

// Split a scene into media slots (ms, relative to the scene start).
// Clips keep their own length; images share the remaining time and switch on
// beats. Order: first image, then clips, then the remaining images.
export const planMediaSlots = (scene) => {
  const total = scene.duration_ms;
  const beats = scene.beats_ms || [];

  const clips = [];
  let clipTotal = 0;
  for (const c of scene.clip_files || []) {
    const clipMs = c.end_ms - c.start_ms;
    const length = Math.min(clipMs, total - clipTotal);
    if (length < MIN_CLIP_MS) break;
    clips.push({ type: 'video', file: c.file, length, clipMs });
    clipTotal += length;
  }

  const room = total - clipTotal;
  const images = (scene.image_files || [])
    .slice(0, Math.floor(room / MIN_IMAGE_MS))
    .map((i) => ({ type: 'image', file: i.file }));

  if (!images.length && clips.length) {
    clips[clips.length - 1].length += room; // last clip holds its final frame
  }

  const ordered = images.length ? [images[0], ...clips, ...images.slice(1)] : clips;
  const imageMs = images.length ? room / images.length : 0;

  let start = 0;
  return ordered.map((item, i) => {
    const isLast = i === ordered.length - 1;
    let end = isLast ? total : start + (item.type === 'video' ? item.length : imageMs);
    if (!isLast && item.type === 'image') {
      const itemsLeft = ordered.length - i - 1;
      end = snapToBeat(end, beats, start + 1000, total - itemsLeft * 800);
    }
    const slot = { ...item, start, end, key: `${item.type}-${i}` };
    start = end;
    return slot;
  });
};

const LOWER_THIRD_S = 4.5;
const CALLOUT_S = 4.5;
const MIN_OVERLAY_S = 2;

// Schedule chapter labels, lower thirds and call-outs (absolute frames)
export const planOverlays = (scenes, fps, titleFrames) => {
  const overlays = [];
  scenes.forEach((s, i) => {
    const sceneEnd = s.from + s.frames - Math.round(0.3 * fps);
    // Nothing else may start before the title card has gone
    const earliest = Math.max(s.from, titleFrames ? titleFrames + Math.round(0.4 * fps) : 0);

    if (i > 0 || !titleFrames) {
      overlays.push({
        type: 'chapter', key: `chapter-${s.index}`, from: s.from + 8,
        frames: Math.min(Math.round(4 * fps), s.frames - 8),
        props: { number: s.index, title: s.title },
      });
    }

    const place = (items, type, startAt, seconds) => {
      let t = startAt;
      for (const item of items) {
        const frames = Math.min(Math.round(seconds * fps), sceneEnd - t);
        if (frames < MIN_OVERLAY_S * fps) break;
        overlays.push({ type, key: `${type}-${s.index}-${t}`, from: t, frames, props: item });
        t += frames + Math.round(0.3 * fps);
      }
    };

    place(s.lower_thirds || [], 'lower', Math.max(earliest, s.from + fps), LOWER_THIRD_S);
    place((s.callouts || []).map((text) => ({ text })), 'callout',
      Math.max(earliest, s.from + Math.round(Math.max(1.2 * fps, s.frames * 0.3))), CALLOUT_S);
  });
  return overlays;
};
