"""Generate the Allison Mack voiceover with Gemini TTS, one WAV per scene.

Usage:
    python tools/gen_vo.py                 # all 13 scenes
    python tools/gen_vo.py --scenes 01     # one scene
    python tools/gen_vo.py --scenes 03,07  # several
    python tools/gen_vo.py --dry-run       # print cleaned text + word counts only
"""
import argparse
import math
import os
import re
import struct
import sys
import time
import wave
from array import array
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "scripts" / "allison-mack-script-v2.txt"
OUT_DIR = ROOT / "public" / "audio" / "vo"
REPORT = ROOT / "public" / "data" / "vo_report.md"

MODEL = "gemini-3.8-flash-tts"
VOICE = "Mako"
STYLE = ("Read this as an energetic, punchy YouTube promo: confident, upbeat, fast but clear, "
         "with dramatic pauses before the big reveals.")

MAX_WORDS = 220
JOIN_SILENCE = 0.4
RETRY_WAITS = [10, 30, 60]
WPM_MIN, WPM_MAX = 100, 210
MAX_INTERNAL_SILENCE = 2.0

stripped = []  # chunks whose spoken style prompt was cut, for the report
missing = []  # chunks where whisper found script words that were not spoken
sys.path.insert(0, str(Path(__file__).resolve().parent))

HEADING = re.compile(r"^===\s*(scene_(\d\d))\.wav\s*:\s*(.*?)\s*===\s*$", re.M)


# ---------------------------------------------------------------- script parsing
def clean(text: str) -> str:
    paras = re.split(r"\n\s*\n", text)
    paras = [p for p in paras if not p.strip().startswith("CUT IF UNVERIFIED:")]
    text = "\n\n".join(paras)
    text = re.sub(r"\s*\[VERIFY:[^\]]*\]", "", text)
    # tidy whitespace only: never touch words
    paras = [re.sub(r"[ \t]+", " ", p).strip() for p in re.split(r"\n\s*\n", text)]
    return "\n\n".join(p for p in paras if p)


def parse_scenes():
    raw = SCRIPT.read_text(encoding="utf-8")
    heads = list(HEADING.finditer(raw))
    scenes = {}
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(raw)
        scenes[m.group(2)] = {"name": m.group(1), "title": m.group(3),
                              "text": clean(raw[m.end():end])}
    return scenes


def words(t: str) -> int:
    return len(t.split())


def chunk(text: str):
    """Split at paragraph breaks into chunks of <= MAX_WORDS. A single paragraph
    over the limit is split at sentence ends (never inside a sentence)."""
    units = []
    for p in text.split("\n\n"):
        if words(p) <= MAX_WORDS:
            units.append(p)
        else:
            units.extend(s for s in re.split(r"(?<=[.!?][\"”']?)\s+", p) if s)
    chunks, cur = [], []
    for u in units:
        if cur and words("\n\n".join(cur + [u])) > MAX_WORDS:
            chunks.append("\n\n".join(cur))
            cur = []
        cur.append(u)
    if cur:
        chunks.append("\n\n".join(cur))
    return chunks


# ---------------------------------------------------------------- TTS
def get_client():
    from google import genai
    from google.genai import types
    if not os.environ.get("GEMINI_API_KEY"):
        sys.exit("GEMINI_API_KEY is not set.")
    client = genai.Client(api_key=os.environ["GEMINI_API_KEY"],
                          http_options=types.HttpOptions(api_version="v1beta"))
    return client, types


def tts(client, types, text: str):
    contents = [types.Content(role="user", parts=[
        types.Part.from_text(text=f"{STYLE}\n\n## Transcript:\n{text}")])]
    config = types.GenerateContentConfig(
        temperature=1, response_modalities=["audio"],
        speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(
            prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=VOICE))))
    pcm, mime = bytearray(), None
    for ch in client.models.generate_content_stream(model=MODEL, contents=contents, config=config):
        if not ch.candidates or not ch.candidates[0].content or not ch.candidates[0].content.parts:
            continue
        part = ch.candidates[0].content.parts[0]
        if part.inline_data and part.inline_data.data:
            pcm.extend(part.inline_data.data)
            mime = mime or part.inline_data.mime_type
    if not pcm:
        raise RuntimeError("no audio returned")
    rate = 24000
    m = re.search(r"rate=(\d+)", mime or "")
    if m:
        rate = int(m.group(1))
    return bytes(pcm), rate


def tts_retry(client, types, text, label):
    retries = 0
    for attempt in range(len(RETRY_WAITS) + 1):
        try:
            return (*tts(client, types, text), retries)
        except Exception as e:  # noqa: BLE001
            if attempt == len(RETRY_WAITS):
                raise RuntimeError(f"{label}: failed after {attempt + 1} tries: {e}") from e
            w = RETRY_WAITS[attempt]
            print(f"  {label}: error ({type(e).__name__}: {str(e)[:160]}), retry in {w}s")
            retries += 1
            time.sleep(w)


# ---------------------------------------------------------------- audio checks
def longest_internal_silence(pcm: bytes, rate: int, thresh_db=-45.0, win=0.05):
    a = array("h")
    a.frombytes(pcm[: len(pcm) - len(pcm) % 2])
    if sys.byteorder == "big":
        a.byteswap()
    n = int(rate * win)
    loud = []
    for i in range(0, len(a) - n + 1, n):
        seg = a[i:i + n]
        rms = math.sqrt(sum(x * x for x in seg) / n) or 1e-9
        loud.append(20 * math.log10(rms / 32768) > thresh_db)
    if True not in loud:
        return 0.0
    first, last = loud.index(True), len(loud) - 1 - loud[::-1].index(True)
    best = run = 0
    for v in loud[first:last + 1]:
        run = 0 if v else run + 1
        best = max(best, run)
    return best * win


def write_wav(path: Path, pcm: bytes, rate: int):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(pcm)


CHUNK_DIR = ROOT / "out" / "allison-mack" / "vo_chunks"


def read_wav(path: Path):
    with wave.open(str(path), "rb") as w:
        return w.readframes(w.getnframes()), w.getframerate()


def generate_scene(client, types, sid, sc, only_chunk=None):
    """Generate every chunk (or only chunk `only_chunk`, reusing the others from
    CHUNK_DIR), strip a spoken style prompt, check no script words were dropped,
    and join the chunks with JOIN_SILENCE."""
    from strip_style import strip, missing_runs
    parts = chunk(sc["text"])
    pcm, rate, retries = bytearray(), None, 0
    stripped.clear()
    missing.clear()
    for i, c in enumerate(parts, 1):
        label = f"{sc['name']} chunk {i}/{len(parts)}"
        cpath = CHUNK_DIR / f"{sc['name']}_c{i}.wav"
        if only_chunk and i != only_chunk:
            if not cpath.exists():
                raise RuntimeError(f"{label}: no saved chunk at {cpath}")
            data, r = read_wav(cpath)
            print(f"  {label}: reused {cpath.name}")
        else:
            print(f"  {label}: {words(c)} words")
            data, r, n = tts_retry(client, types, c, label)
            retries += n
            # Gemini sometimes reads the STYLE line aloud: cut it out (prompt only, never narration)
            data, removed, spans, spoken = strip(data, r)
            if spans:
                print(f"  {label}: removed spoken style prompt ({removed:.1f} s)")
                stripped.append(f"c{i} -{removed:.1f}s")
            gone = missing_runs(c, spoken)
            if gone:
                print(f"  {label}: WARNING words not spoken: {gone}")
                missing.append(f"c{i} MISSING: " + " / ".join(gone))
            write_wav(cpath, data, r)
        if rate is None:
            rate = r
        elif r != rate:
            raise RuntimeError(f"{label}: sample rate changed {rate} -> {r}")
        if pcm:
            pcm.extend(bytes(2 * int(rate * JOIN_SILENCE)))
        pcm.extend(data)
    return bytes(pcm), rate, len(parts), retries


def check(pcm, rate, nwords):
    secs = len(pcm) / 2 / rate
    wpm = nwords / (secs / 60) if secs else 0
    sil = longest_internal_silence(pcm, rate)
    problems = []
    if wpm < WPM_MIN or wpm > WPM_MAX:
        problems.append(f"wpm {wpm:.0f} outside {WPM_MIN}-{WPM_MAX}")
    if sil > MAX_INTERNAL_SILENCE:
        problems.append(f"internal silence {sil:.1f}s")
    return secs, wpm, sil, problems


# ---------------------------------------------------------------- report
def load_report():
    rows = {}
    if REPORT.exists():
        for line in REPORT.read_text(encoding="utf-8").splitlines():
            m = re.match(r"\|\s*scene_(\d\d)\s*\|", line)
            if m:
                rows[m.group(1)] = line
    return rows


def save_report(rows):
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"# VO report ({MODEL}, voice {VOICE})", "",
             f"Style: {STYLE}", "",
             "| scene | title | words | seconds | wpm | max inner silence | chunks | retries | flags |",
             "|---|---|---|---|---|---|---|---|---|"]
    lines += [rows[k] for k in sorted(rows)]
    tot = re.findall(r"\|\s*scene_\d\d\s*\|[^|]*\|\s*(\d+)\s*\|\s*([\d.]+)\s*\|", "\n".join(rows.values()))
    if tot:
        w = sum(int(a) for a, _ in tot)
        s = sum(float(b) for _, b in tot)
        lines += ["", f"**Total:** {w} words, {s:.1f} s ({s / 60:.1f} min), {w / (s / 60):.0f} wpm "
                      f"(+0.6 s gaps between scenes)"]
    REPORT.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenes", help="e.g. 01 or 03,07 (default: all)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--chunk", help="redo one chunk of one scene, e.g. 01:2 (other chunks reused)")
    ap.add_argument("--recheck", action="store_true",
                    help="no API calls: re-measure existing public/audio/vo wavs and refresh their report rows")
    args = ap.parse_args()

    scenes = parse_scenes()
    if len(scenes) != 13:
        sys.exit(f"expected 13 scenes, found {len(scenes)}")
    only_chunk = None
    if args.chunk:
        cs, cn = args.chunk.split(":")
        args.scenes, only_chunk = cs, int(cn)
    ids = sorted(scenes) if not args.scenes else [s.strip().zfill(2) for s in args.scenes.split(",")]
    for s in ids:
        if s not in scenes:
            sys.exit(f"unknown scene {s}")

    for s in ids:
        t = scenes[s]["text"]
        assert "[VERIFY" not in t and "CUT IF UNVERIFIED" not in t, s
    if args.dry_run:
        for s in ids:
            sc = scenes[s]
            print(f"=== {sc['name']} : {sc['title']} ({words(sc['text'])} words, "
                  f"{len(chunk(sc['text']))} chunks) ===\n{sc['text']}\n")
        return

    if args.recheck:
        rows = load_report()
        untrimmed = ROOT / "out" / "allison-mack" / "vo_untrimmed"
        for s in ids:
            sc = scenes[s]
            out = OUT_DIR / f"{sc['name']}.wav"
            if not out.exists() or s not in rows:
                continue
            pcm, rate = read_wav(out)
            n = words(sc["text"])
            secs, wpm, sil, problems = check(pcm, rate, n)
            cells = [c.strip() for c in rows[s].strip("|").split("|")]
            flags = [f for f in cells[8].split("; ") if f and f != "ok"]
            flags = [f for f in flags if not f.startswith(("wpm ", "internal silence"))] + problems
            if (untrimmed / out.name).exists() and not any("style prompt cut" in f for f in flags):
                flags.append("style prompt cut (post-hoc)")
            rows[s] = (f"| {sc['name']} | {sc['title']} | {n} | {secs:.1f} | {wpm:.0f} | {sil:.1f} s | "
                       f"{cells[6]} | {cells[7]} | {'; '.join(flags) or 'ok'} |")
            print(rows[s])
        save_report(rows)
        return

    client, types = get_client()
    rows = load_report()
    for s in ids:
        sc = scenes[s]
        n = words(sc["text"])
        print(f"{sc['name']} ({sc['title']}): {n} words")
        pcm, rate, nchunks, retries = generate_scene(client, types, s, sc, only_chunk)
        secs, wpm, sil, problems = check(pcm, rate, n)
        flags = ""
        if problems and not only_chunk:
            print(f"  FLAG: {'; '.join(problems)}. Regenerating once.")
            pcm2, rate2, nchunks2, r2 = generate_scene(client, types, s, sc)
            retries += r2
            secs2, wpm2, sil2, problems2 = check(pcm2, rate2, n)
            if len(problems2) <= len(problems):
                pcm, rate, nchunks, secs, wpm, sil = pcm2, rate2, nchunks2, secs2, wpm2, sil2
                problems = problems2
            flags = "REGENERATED; " + ("; ".join(problems) if problems else "ok after regen")
        if problems and only_chunk:
            flags = "; ".join(problems)
        if missing:
            flags = (flags + "; " if flags else "") + "; ".join(missing)
        if stripped:
            flags = (flags + "; " if flags else "") + "style prompt cut " + ", ".join(stripped)
        out = OUT_DIR / f"{sc['name']}.wav"
        write_wav(out, pcm, rate)
        print(f"  -> {out.relative_to(ROOT)}  {secs:.1f}s  {wpm:.0f} wpm  silence {sil:.1f}s  {rate} Hz")
        rows[s] = (f"| {sc['name']} | {sc['title']} | {n} | {secs:.1f} | {wpm:.0f} | {sil:.1f} s | "
                   f"{nchunks} | {retries} | {flags or 'ok'} |")
        save_report(rows)


if __name__ == "__main__":
    main()
