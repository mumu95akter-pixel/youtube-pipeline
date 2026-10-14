"""Freesound (CC0 / CC-BY only) effects for the Ella Langley video -> public/assets/langley/sfx/*.mp3
and out/langley-sfx.json (file, title, author, license, source_page)."""
import json, os, sys
import sfx

sfx.SFX_DIR = "assets/langley/sfx"
WANT = [
    ("whoosh", "whoosh transition swoosh", "[0.3 TO 2.5]"),
    ("ding", "ding bell chime positive", "[0.3 TO 3]"),
    ("cash", "cash register ka-ching", "[0.5 TO 4]"),
    ("cheer", "crowd cheering celebration", "[2 TO 9]"),
    ("applause", "applause audience clapping", "[3 TO 14]"),
    ("drone", "rising tension build drone", "[4 TO 30]"),
    ("bass", "bass drop boom hit impact", "[0.5 TO 5]"),
    ("guitar-amb", "country acoustic guitar", "[15 TO 90]"),
    ("city-hum", "city ambience street traffic", "[15 TO 90]"),
    ("bar-amb", "bar pub ambience crowd chatter", "[15 TO 90]"),
    ("boots", "boots dance floor stomping wood", "[1 TO 12]"),
    ("studio-amb", "quiet room tone ambience", "[10 TO 90]"),
    ("guitar-soft", "soft acoustic guitar strumming", "[8 TO 90]"),
    ("pop", "pop bubble click", "[0.1 TO 1.5]"),
    ("page", "calendar page flip", "[0.2 TO 2.5]"),
    ("clock", "clock ticking", "[3 TO 20]"),
    ("notif", "notification message phone", "[0.3 TO 3]"),
    ("debate", "crowd talking murmur ambience", "[10 TO 90]"),
    ("confetti", "confetti party popper", "[0.5 TO 5]"),
    ("sting", "celebration fanfare sting short", "[1 TO 7]"),
    ("concert", "concert crowd ambience", "[10 TO 90]"),
]
key = os.environ["FREESOUND_API_KEY"]
used, credits = set(), {}
for name, q, dur in WANT:
    got = sfx.fetch(q, dur, key, 1, name, used)
    if got:
        credits[name] = got[0]
json.dump(credits, open("out/langley-sfx.json", "w"), indent=1)
print("missing:", [n for n, _, _ in WANT if n not in credits])
