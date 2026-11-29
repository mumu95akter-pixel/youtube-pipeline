"""REVIEW copies (<=360p) into SCRATCH/yt/<id>.mp4, one at a time. Long sources: a section only. Dropped IDs are skipped."""
import json, os, sys, yt_dlp
from yt_dlp.utils import download_range_func
sys.path.insert(0, "aa"); from cliplist import C
S = open("aa/.scratch").read().strip(); D = f"{S}/yt"; os.makedirs(D, exist_ok=True)
M = json.load(open("out/adult-actresses-then-vs-now/clipmeta.json"))
DROP = {"CxAedq5ev0g": "adult-studio channel (VIXEN PLUS+)", "q6t1J7Bv834": "adult-brand channel (Fleshlight)", "Rox87lX_CYU": "adult-site-branded PSA",
        "J1CNfveB9bc": "adult-industry brand channel (AVNOmnibus)", "QLVWWAyhEJg": "adult-lifestyle site channel (CarnalNation)",
        "YHpb1B0VosY": "title names an adult studio; audio-only podcast art", "S4CnngSHEzc": "explicit title; James Gunn promo clip used instead"}
ONLY = {"VX-KarBaQ3Y","5ma1tPgNxMw","gLWjedddfDs","i56AcS28Vi4","Utk0HURml4U","Nu-6dyjvNiY","hucLM3CG6bE","QTOfHlVLkE0","9YfubdHYYkE","IWo9CXbPDZ4",
        "h9euqA24z5E","chfaYFx1amA","j8k3sScz1-0","jRkYv_8dZHs","6PylP3k0zeA","l2A3OEMqya4","Ja1uXmx2Zxw","oJ30jlh9MoE","F98PrfeNPjA","S-WbDBQFo9I",
        "b1pjA7lW7Hk","gzCXdkFN3mQ","86MjLYwLsJg","9j7jaGjdrbE","nzAOmGe1S00","cU08bnCNAEA","wZfs22E7JmI","AF53vF-BvmI","gpFIOVHLEW8","HaR-T5-9WlY",
        "TOawjiVKaOU","5eKUhl5M1AM","B9l96IvaQ8U","ckjsu_vc6V4","PlvJd6s4ZJM","ReUGoaV3bOM","bruDG_bRW1w","8g7TQd-IHlk","nMuXdTrays4","KaIDt9bcpvk",
        "a1nlCAE62ng","FOGu8gwXlic","hCUDujyVrBo","NS2pJcfPLco","CctuWR6ufVw","HlSSzzaaRVs","Bnd3sxR8Jnw"}
SECT = {"VX-KarBaQ3Y": (100, 520), "8g7TQd-IHlk": (600, 1200)}
for sc, ids in C.items():
    for v in ids:
        m = M[v]; out = f"{D}/{v}.mp4"
        if "error" in m or v in DROP or v not in ONLY or os.path.exists(out): continue
        d = m["dur"] or 0; sect = SECT.get(v) or ((0, 600) if d > 900 else None)
        o = dict(quiet=True, no_warnings=True, format="bv*[height<=360][ext=mp4]+ba[ext=m4a]/b[height<=360]/wv*+ba/w", merge_output_format="mp4", outtmpl=f"{D}/{v}.%(ext)s")
        if sect: o.update(download_ranges=download_range_func(None, [sect]), force_keyframes_at_cuts=True)
        try:
            with yt_dlp.YoutubeDL(o) as y: y.download(["https://www.youtube.com/watch?v=" + v])
            print("OK", sc, v, sect or "", flush=True)
        except Exception as e: print("FAIL", sc, v, str(e)[:150], flush=True)
json.dump({"drop": DROP, "sect": SECT}, open("out/adult-actresses-then-vs-now/review_sections.json", "w"))
