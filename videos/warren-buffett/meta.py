"""Metadata only (no download) for every clip in the prompt -> out/warren-buffett/clipmeta.json."""
import json, os, yt_dlp
IDS = {"Hook": "0wS4rEr92oc AKx5yxyMB3E ikQ8n6XBrv8 NGL3uQAQ3gE", "Promise": "IouSy8FQm8Y mwva_Z0IYbw BXYjgKylAKE RepELjUv6MY pgG8RIt7nXo JQVIRz_nD9c HufQqzCidmI",
       "Plan": "3R9qqTfpND8 wj4Xzlk4ywE Yc-sZnsW_1U N0ni48RFHpg", "Tax": "p923Yk6KFms PzFEs_9eNsU y08LYTSN2CM dB6PzaB9HLY SzsiPXLwCBI MjBpI_u3N0s 7NCpOfswLmk EUj0nCxVmpQ",
       "Gates": "-EkuHx8kCEQ vhYXB3bz3vo kZvizxvPwSc ZYO6wAYGyQo r5aYQo7Ubl0 EZWZmOKAjHI _WHySMcUzK8 iRfB9Tuwnjc m96G5i9xoXs zPPh6WeW034 Zidlfeyq3qg",
       "Close": "9-iTKZFoapk nHL7Komquyo KRGnBNlqc-M"}
MP = "out/warren-buffett/clipmeta.json"; meta = json.load(open(MP, encoding="utf-8")) if os.path.exists(MP) else {}
for sec, ids in IDS.items():
    for v in ids.split():
        if v in meta and "error" not in meta[v]: continue
        try:
            with yt_dlp.YoutubeDL(dict(quiet=True, no_warnings=True)) as y: i = y.extract_info("https://www.youtube.com/watch?v=" + v, download=False)
            meta[v] = dict(section=sec, title=i.get("title"), channel=i.get("channel"), duration=i.get("duration"), height=i.get("height"), width=i.get("width"),
                           upload_date=i.get("upload_date"), url="https://www.youtube.com/watch?v=" + v, subs=sorted((i.get("subtitles") or {}).keys())[:3])
        except Exception as e: meta[v] = dict(section=sec, error=str(e)[:200])
        m = meta[v]; print(sec, v, m.get("duration"), f"{m.get('width')}x{m.get('height')}", "|", m.get("channel"), "|", (m.get("title") or m.get("error"))[:90], flush=True)
        json.dump(meta, open(MP, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
