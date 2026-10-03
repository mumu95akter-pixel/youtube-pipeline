export const msToFrames = (ms, fps) => Math.round((ms / 1000) * fps);

// Every image/clip stays on screen at least this long (avoids flicker)
export const MIN_SLOT_MS = 3000;

const tokens = (text) => (text.toLowerCase().replace(/’/g, "'").match(/[a-z0-9]+(?:'[a-z]+)?/g) || []);

// Time (ms, relative to the scene) when a word or phrase is spoken, from the
// word timings voice_sync.py stores; null if unknown
export const spokenAt = (scene, phrase) => {
  const words = scene.words || [];
  const want = tokens(phrase).slice(0, 2);
  if (!want.length) return null;
  for (let i = 0; i + want.length <= words.length; i++) {
    if (want.every((w, k) => words[i + k][0] === w)) return words[i][1];
  }
  return null;
};

// Split a scene into equal media slots of at least MIN_SLOT_MS, alternating
// real images and stock/YouTube clips (ms, relative to the scene start)
export const planMediaSlots = (scene) => {
  const total = scene.duration_ms;
  const images = (scene.image_files || []).map((i) => ({ type: 'image', file: i.file }));
  const clips = (scene.clip_files || []).map((c) => ({ type: 'video', file: c.file, clipMs: c.end_ms - c.start_ms }));

  const items = [];
  for (let i = 0; i < Math.max(images.length, clips.length); i++) {
    if (images[i]) items.push(images[i]);
    if (clips[i]) items.push(clips[i]);
  }
  const n = Math.min(items.length, Math.max(1, Math.floor(total / MIN_SLOT_MS)));
  return items.slice(0, n).map((item, i) => ({
    ...item,
    start: (total * i) / n,
    end: (total * (i + 1)) / n,
    key: `${item.type}-${i}`,
  }));
};

const LOWER_THIRD_S = 4.5;
const CALLOUT_S = 4.5;
const MIN_OVERLAY_S = 2;

// Schedule chapter labels, lower thirds and call-outs (absolute frames).
// `title` is the title card's {from, frames} so nothing overlaps it.
export const planOverlays = (scenes, fps, title) => {
  const overlays = [];
  const chaptered = scenes.some((s) => s.chapter);
  let chapterNo = 0;

  scenes.forEach((s, i) => {
    const sceneEnd = s.from + s.frames - Math.round(0.3 * fps);
    const titleOverlaps = title && title.from < s.from + s.frames && title.from + title.frames > s.from;
    const earliest = titleOverlaps ? Math.max(s.from, title.from + title.frames + Math.round(0.4 * fps)) : s.from;
    const add = (type, key, from, seconds, props) => {
      const frames = Math.min(Math.round(seconds * fps), sceneEnd - from);
      if (frames < MIN_OVERLAY_S * fps) return null;
      overlays.push({ type, key, from, frames, props });
      return from + frames + Math.round(0.3 * fps);
    };

    // Unchaptered videos label every scene; chaptered ones get a lower third per chapter
    if (!chaptered && (i > 0 || !title)) {
      overlays.push({
        type: 'chapter', key: `chapter-${s.index}`, from: s.from + 8,
        frames: Math.min(Math.round(4 * fps), s.frames - 8),
        props: { number: s.index, title: s.title },
      });
    }

    const lowers = [
      ...(chaptered && s.chapter ? [{ name: s.chapter, role: `Chapter ${++chapterNo}` }] : []),
      ...(s.lower_thirds || []),
    ];
    let t = Math.max(earliest, s.from + Math.round(0.6 * fps));
    for (const [k, item] of lowers.entries()) {
      const next = add('lower', `lower-${s.index}-${k}`, t, LOWER_THIRD_S, item);
      if (next === null) break;
      t = next;
    }

    // Call-outs appear when their words are spoken (else ~30% into the scene)
    let calloutFree = earliest;
    for (const [k, text] of (s.callouts || []).entries()) {
      const at = spokenAt(s, text);
      const start = Math.max(calloutFree, at === null
        ? s.from + Math.round(Math.max(1.2 * fps, s.frames * 0.3))
        : s.from + msToFrames(at, fps));
      const next = add('callout', `callout-${s.index}-${k}`, start, CALLOUT_S, { text });
      if (next !== null) calloutFree = next;
    }
  });
  return overlays;
};
