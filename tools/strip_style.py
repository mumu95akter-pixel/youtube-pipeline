"""Remove the STYLE prompt when Gemini TTS reads it aloud ("Read this as an energetic...
...before the big reveals.").

Finds it with faster-whisper word timings, then cuts from the first word of the
prompt to just before the next real word, snapping both cut points to the quietest
10 ms inside +-150 ms. Only the prompt is removed; no narration is touched.

Used by gen_vo.py on every chunk. Run directly to fix already generated scenes:
    python tools/strip_style.py public/audio/vo/scene_01.wav [...]
(the untrimmed file is backed up to out/allison-mack/vo_untrimmed/ first)
"""
import math
import os
import re
import shutil
import sys
import wave
from array import array

_model = None
KEYS = ["read", "this", "as", "an", "energetic"]
END_WORDS = ("reveals", "transcript")


def _model_get():
    global _model
    if _model is None:
        from faster_whisper import WhisperModel, download_model
        md = os.path.join(os.path.expanduser("~"), ".cache", "faster-whisper", "small.en")
        if not os.path.exists(os.path.join(md, "model.bin")):
            download_model("small.en", output_dir=md)
        _model = WhisperModel(md, device="cpu", compute_type="int8")
    return _model


def _words(pcm: bytes, rate: int):
    import numpy as np
    import librosa
    a = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / 32768.0
    a = librosa.resample(a, orig_sr=rate, target_sr=16000)
    segs, _ = _model_get().transcribe(a, word_timestamps=True, vad_filter=False, beam_size=5, language="en")
    return [(re.sub(r"[^a-z#]", "", x.word.lower()), x.start, x.end) for s in segs for x in (s.words or [])]


def _quietest(samples, rate, t, span=0.15, win=0.01):
    n = int(rate * win)
    best, best_t = None, t
    lo, hi = max(0, int((t - span) * rate)), min(len(samples) - n, int((t + span) * rate))
    for i in range(lo, hi, n // 2 or 1):
        e = sum(x * x for x in samples[i:i + n])
        if best is None or e < best:
            best, best_t = e, (i + n / 2) / rate
    return best_t


def find_spans(words):
    spans = []
    i = 0
    while i < len(words) - 4:
        if [w[0] for w in words[i:i + 5]] == KEYS:
            j = i + 4
            while j < len(words) and j < i + 40 and words[j][0] not in END_WORDS:
                j += 1
            if j >= len(words) or j >= i + 40:
                i += 1
                continue
            while j + 1 < len(words) and words[j + 1][0] in ("transcript", "#", "##"):
                j += 1
            nxt = words[j + 1][1] if j + 1 < len(words) else None
            spans.append((words[i][1], nxt, " ".join(w[0] for w in words[i:j + 1])))
            i = j + 1
        else:
            i += 1
    return spans


def strip(pcm: bytes, rate: int, lead=0.25):
    """Return (pcm_without_prompt, seconds_removed, n_spans, spoken_words_outside_prompt)."""
    words = _words(pcm, rate)
    spans = find_spans(words)
    if not spans:
        return pcm, 0.0, 0, [w[0] for w in words]
    s = array("h")
    s.frombytes(pcm)
    total = len(s) / rate
    keep, pos, removed = array("h"), 0, 0.0
    for a, nxt, _ in spans:
        a = 0.0 if a < 0.3 else _quietest(s, rate, a - 0.05)
        b = total if nxt is None else _quietest(s, rate, max(a, nxt - lead))
        ia, ib = int(a * rate), int(b * rate)
        keep.extend(s[pos:ia])
        pos = ib
        removed += b - a
    keep.extend(s[pos:])
    spoken = [w[0] for w in words if not any(a - 0.05 <= w[1] and (nxt is None or w[1] < nxt - 0.01)
                                              for a, nxt, _ in spans)]
    return keep.tobytes(), removed, len(spans), spoken


def missing_runs(script_text, spoken, min_run=3):
    """Runs of >= min_run consecutive script words that were never spoken."""
    import difflib
    a = [x for x in (re.sub(r"[^a-z0-9]", "", w.lower()) for w in script_text.split()) if x]
    b = [x for x in (re.sub(r"[^a-z0-9]", "", w) for w in spoken) if x]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op in ("delete", "replace") and (i2 - i1) - (j2 - j1) >= min_run:
            out.append(" ".join(a[i1:i2]))
    return out


def main(paths):
    bak = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out", "allison-mack",
                       "vo_untrimmed")
    os.makedirs(bak, exist_ok=True)
    for p in paths:
        with wave.open(p, "rb") as w:
            rate, pcm = w.getframerate(), w.readframes(w.getnframes())
        b = os.path.join(bak, os.path.basename(p))
        if not os.path.exists(b):
            shutil.copy2(p, b)
        out, removed, n, _ = strip(pcm, rate)
        if n:
            with wave.open(p, "wb") as w:
                w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(out)
        print(f"{os.path.basename(p)}: {n} prompt span(s), removed {removed:.2f} s, now {len(out) / 2 / rate:.2f} s",
              flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
