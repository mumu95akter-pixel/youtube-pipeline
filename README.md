# YouTube Pipeline

Turns a tagged script and an audio track into a documentary-style 1080p video:
beat-synced cuts, searched images, YouTube clips, GSAP transitions and Lottie
motion graphics, rendered with Remotion.

## Script format

```
[TITLE: The Race to Mars]
[CHANNEL: Deep Orbit]

[SCENE: The Billionaire Bet]
[TRANSITION: glitch]                      cut, fade, slide, zoom, wipe, glitch
[LOWER: Elon Musk | CEO, SpaceX]          lower third (name | role)
[TEXT: A quote or fact to show on screen] text call-out
[IMAGE: Elon Musk press conference]       image search query (otherwise from keywords)
[CLIP: https://youtu.be/... 1:20-1:25]    YouTube clip section
[KEYWORDS: starship, launch pad]          extra keywords
[DURATION: 6s]                            fixed length (otherwise shared out by narration length)
Narration text for the scene...
```

Also: `[CHAPTER: name]` (chapter lower third), `[MOOD: calm|tense|dramatic|mystery]`
(music swells on dramatic), `[FX: shake, alert@word, archive, slowmo]`,
`[STOCK: pexels query]`, `[SFX: freesound query]`, `[TITLECARD]`, and top-level
`[GRADE: documentary|noir]`.

See `scripts/example.txt` (music video) and `scripts/db-cooper.txt` (voiceover documentary).

## Run locally

```
npm ci
pip install -r requirements.txt

python parse_script.py scripts/example.txt -o out/scenes.json
python beat_sync.py out/scenes.json public/audio/song.mp3   # audio must be inside public/
python image_search.py out/scenes.json
python clip_download.py out/scenes.json
python credits.py out/scenes.json -o out/credits.txt
npm run render                                             # -> out/video.mp4
```

`npm run studio` previews the composition with sample data.
`python demo_audio.py public/audio/demo.wav` makes a royalty-free test beat.

## Voiceover documentary

```
python parse_script.py scripts/db-cooper.txt -o out/cooper.json
python voice_sync.py out/cooper.json public/audio/voiceover.mp3      # cuts follow the voice
python image_search.py out/cooper.json --per-scene 2
python stock_video.py out/cooper.json                                # needs PEXELS_API_KEY
python sfx.py out/cooper.json                                        # needs FREESOUND_API_KEY
python music.py out/cooper.json public/audio/music.mp3 --title "Track by Artist"
# review public/assets/, delete bad files, then:
python prune_media.py out/cooper.json
python credits.py out/cooper.json -o out/credits.txt
npx remotion render src/index.js VideoComposition out/video.mp4 --props=out/cooper.json --crf=18
```

`stock_video.py --only 3,11` re-fetches specific scenes.

## Scripts with ON SCREEN directions

```
python onscreen.py scripts/st-helena.txt -o scripts/st-helena.tagged.txt   # then tidy the tags
python parse_script.py scripts/st-helena.tagged.txt -o out/st-helena.json
python voice_sync.py out/st-helena.json public/audio/v1.mp3
python image_search.py out/st-helena.json --per-scene 3 --assets-dir assets/st-helena
python stock_video.py out/st-helena.json --assets-dir assets/st-helena
python sfx.py out/st-helena.json --assets-dir assets/st-helena
python contact_sheet.py out/st-helena.json -o out/st-helena-contact   # review, delete rejects
python prune_media.py out/st-helena.json
python image_search.py out/st-helena.json --only 1,17 --loose          # refill scenes
```

Section headers like `BEAT 1: The attack (0:45-1:45)` become chapters, each
paragraph becomes a scene, and `[GRADE: cinematic]` gives the dark blue/grey
news look. `--assets-dir` keeps each video's media in its own folder.

## Render in the cloud

Actions tab -> **Render Video** -> **Run workflow**. Choose the script and audio
(a file in the repo, a URL, or empty for the demo beat). Download the video,
`scenes.json` and `credits.txt` from the run's **Artifacts**.

Audio files are git-ignored; to use your own track in the cloud, commit it with
`git add -f public/audio/song.mp3`. YouTube often blocks downloads from cloud
servers, so clips (and YouTube audio URLs) work most reliably locally.

## Before publishing

- Check every image in `public/assets/`. Search results can include logos,
  graphics, or AI-generated images that the filters miss.
- News photos and YouTube clips are usually copyrighted and can trigger
  Content ID claims. `credits.txt` lists every source; `--license commercial`
  limits images to ones licensed for reuse.
