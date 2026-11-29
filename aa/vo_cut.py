"""VO EDITS for the adult-actresses video: remove listed word ranges from the scene WAVs.
Always cuts from public/audio/_original/ (idempotent). Word timings come from the ORIGINAL ASR
(out/adult-actresses-then-vs-now/asr_orig/asr_XX.json). Each cut boundary is moved to the quietest
10 ms point inside the neighbouring speech gap, joins get a 15 ms crossfade, and a join pause shorter
than MIN_GAP is filled with the file's own room tone. Writes vo_edits.md + 6 s before/after MP3s."""
import json, os, re, shutil, subprocess
import numpy as np, soundfile as sf

OUT = "out/adult-actresses-then-vs-now"; ORIG = "public/audio/_original"; SNIP = f"{OUT}/vo_edits"
XF = 0.015; TAIL = 0.45
# scene: list of (first_word_idx, last_word_idx, min_pause_after_join_s)   (indices in the original ASR)
CUTS = {
 "01": [(26, 36, 0.38)],          # and now walks into a courthouse in Texas as a lawyer.
 "05": [(4, 13, 0.40)],           # born January 18th, 1956 in New Jersey. Verify, she's 70.
 "06": [(4, 10, 0.25)],           # Born November 27th, 1956 in Las Vegas,
 "11": [(59, 86, None)],          # She also guest starred on 30 Rock ... Fox News late night show.  (optional cut)
 "14": [(57, 58, 0.18), (60, 79, 0.08)],  # "in 1999," + "actually retired ... and today" -> "Now, she lives mostly out of the spotlight."
 "18": [(72, 97, None)],          # In July 2026 she reported ... as an attorney.
 "21": [(8, 8, 0.12)],            # verify,
 "22": [(60, 72, None)],          # She later moved to Italy with her daughter and married an Italian lawyer.
 "24": [(51, 63, None)],          # and she appeared in a TV series called <studio> Valley back in 2005.
 "32": [(8, 8, 0.12), (54, 72, None)],    # verify, / including one in 2026 ... the band Deafheaven.
 "33": [(51, 65, None)],          # And that same year she ran for the Australian Senate with a small political party.
 "41": [(4, 10, 0.25)],           # Born August 24th, 1987, in San Diego,
 "43": [(38, 46, None)],          # and today she's married and a mom of two.
 "47": [(52, 60, None)],          # In late 2025, she said she'd started filming again.
 "50": [(55, 67, None)],          # So in a few years, this list could have two attorneys on it.
 "52": [(10, 11, 0.20)],          # A lawyer,
}

def rms_frames(x, sr, hop=0.005, win=0.01):
    h, w = int(sr*hop), int(sr*win)
    n = max(1, (len(x)-w)//h)
    return np.array([np.sqrt(np.mean(x[i*h:i*h+w]**2)+1e-12) for i in range(n)]), h

def quiet_point(x, sr, t0, t1):
    """quietest point in [t0,t1] (seconds); falls back to the midpoint for tiny gaps."""
    if t1 - t0 < 0.03: return (t0+t1)/2
    a, b = int(t0*sr), int(t1*sr); seg = x[a:b]
    r, h = rms_frames(seg, sr)
    return t0 + (int(np.argmin(r))*h + int(0.005*sr))/sr

def room_tone(x, sr, dur):
    w = int(0.3*sr); r, h = rms_frames(x, sr, 0.01, 0.3)
    i = int(np.argmin(r))*h; tone = x[i:i+w].copy()
    reps = int(np.ceil(dur*sr/len(tone)))+1
    out = np.concatenate([tone if k % 2 == 0 else tone[::-1] for k in range(reps)])
    return out[:int(dur*sr)]

def join(a, b, sr):
    n = int(XF*sr)
    if len(a) < n or len(b) < n: return np.concatenate([a, b])
    f = np.linspace(0, 1, n)
    return np.concatenate([a[:-n], a[-n:]*(1-f)+b[:n]*f, b[n:]])

def lead_sil(x, sr):
    r, h = rms_frames(x[:int(sr*1.5)], sr); thr = 10**(-42/20)
    k = np.argmax(r > thr) if (r > thr).any() else len(r); return k*h/sr
def tail_sil(x, sr):
    r, h = rms_frames(x[-int(sr*1.5):], sr); thr = 10**(-42/20)
    k = np.argmax(r[::-1] > thr) if (r > thr).any() else len(r); return k*h/sr

def mp3(x, sr, path):
    tmp = path[:-4]+".wav"; sf.write(tmp, x, sr, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp, "-b:a", "128k", path], check=True); os.remove(tmp)

os.makedirs(ORIG, exist_ok=True); os.makedirs(SNIP, exist_ok=True); os.makedirs(f"{OUT}/asr_orig", exist_ok=True)
md = ["# VO edits (cuts made on the recorded v1 scene WAVs)", "",
      "Originals: `public/audio/_original/`. Snippets: `out/adult-actresses-then-vs-now/vo_edits/` (before = original around the cut, after = edited around the join).", "",
      "| scene | words removed | old length | new length | snippets |", "|---|---|---|---|---|"]
for sc, cuts in CUTS.items():
    src = f"public/audio/scene_{sc}.wav"; o = f"{ORIG}/scene_{sc}.wav"
    if not os.path.exists(o): shutil.copy2(src, o)
    ap = f"{OUT}/asr_orig/asr_{sc}.json"
    if not os.path.exists(ap): shutil.copy2(f"{OUT}/asr_{sc}.json", ap)
    W = json.load(open(ap, encoding="utf-8"))
    x, sr = sf.read(o, dtype="float32"); dur = len(x)/sr
    keep, t = [], 0.0; joins = []
    for (a, b, mg) in cuts:
        prev_end = W[a-1][2] if a > 0 else 0.0
        c0 = quiet_point(x, sr, prev_end, W[a][1])
        if b+1 < len(W):
            c1 = quiet_point(x, sr, W[b][2], W[b+1][1])
        else:
            c1 = dur; mg = None
        keep.append([t, c0, mg]); t = c1
        joins.append((c0, c1, " ".join(w[0] for w in W[a:b+1])))
    keep.append([t, dur, None])
    out = x[int(keep[0][0]*sr):int(keep[0][1]*sr)]
    jpos = []
    for i in range(1, len(keep)):
        seg = x[int(keep[i][0]*sr):int(keep[i][1]*sr)]
        mg = keep[i-1][2]
        if len(seg) < int(0.02*sr):   # cut ran to the end: keep a natural tail of room tone
            pad = max(0.0, TAIL - tail_sil(out, sr))
            if pad > 0: out = join(out, room_tone(x, sr, pad+XF), sr)
            f = int(0.02*sr); out[-f:] *= np.linspace(1, 0, f); jpos.append(len(out)/sr - 0.001); continue
        if mg:
            have = tail_sil(out, sr) + lead_sil(seg, sr)
            if have < mg: out = join(out, room_tone(x, sr, mg-have+XF), sr)
        jpos.append(len(out)/sr); out = join(out, seg, sr)
    sf.write(src, out, sr, subtype="PCM_16")
    nd = len(out)/sr; links = []
    for k, ((c0, c1, words), jp) in enumerate(zip(joins, jpos)):
        b4 = x[int(max(0, c0-3)*sr):int(min(dur, c1+3)*sr)] if c1-c0 < 6 else np.concatenate([x[int(max(0, c0-3)*sr):int(c0*sr)], x[int(c1*sr):int(min(dur, c1+3)*sr)]])
        af = out[int(max(0, jp-3)*sr):int(min(nd, jp+3)*sr)]
        bn, an = f"{SNIP}/scene_{sc}_cut{k+1}_before.mp3", f"{SNIP}/scene_{sc}_cut{k+1}_after.mp3"
        if c1-c0 >= 6: bn = bn.replace("_before", "_before_edges")
        mp3(b4, sr, bn); mp3(af, sr, an)
        links.append(f"[before]({os.path.relpath(bn, OUT).replace(os.sep,'/')}) / [after]({os.path.relpath(an, OUT).replace(os.sep,'/')})")
        shown = re.sub(r"called (\S+) Valley", "called [studio name] Valley", words)
        md.append(f"| {sc} | \"{shown}\" ({c1-c0:.2f}s) | {dur:.2f}s | {nd:.2f}s | {links[-1]} |")
    print(sc, f"{dur:.2f} -> {nd:.2f}", flush=True)
open(f"{OUT}/vo_edits.md", "w", encoding="utf-8").write("\n".join(md)+"\n")
