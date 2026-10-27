# Brake Test – 3D truck brake-power-test Short

6–8 s vertical video (1080×1920, 30 fps, MP4 with audio) made with **Remotion + @remotion/three (React Three Fiber)**.
Three trucks brake at the same line; stopping distances **38 m / 46 m / 55 m**; the shortest wins.
Everything is driven by the frame number (no randomness), and all sound effects are synthesised by `scripts/make-audio.mjs`.

## Preview locally
```bash
cd brake-test
npm install
npm run audio      # (re)generate public/audio/*.wav
npm run dev        # Remotion Studio
npm run render     # -> out/brake-test.mp4  (--gl=angle)
```

## Make a new version
Edit **`src/config.ts`**: title text, speed, brake time, and the `trucks` list
(name, colour, stopDistance). Add more entries for 4–6 trucks; the shortest `stopDistance` wins automatically.
Keep `durationSec` long enough for the slowest truck to stop + 1 s end card
(stop time = brakeTime + 2·distance/speed).

## Download from GitHub Actions
Workflow: `.github/workflows/render-brake-test.yml` (runs on pushes touching `brake-test/` and on **Run workflow**).
1. Repo → **Actions** tab → *Render Brake Test* → latest run.
2. Scroll to **Artifacts** → download **brake-test** (zip containing `brake-test.mp4`).
3. The workflow also commits the MP4 to `brake-test/out/brake-test.mp4` on `main`.
