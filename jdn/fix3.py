p = "jdn/music.py"; s = open(p, encoding="utf-8").read()
a = s[s.index("track(3, sf0 - 1.0, T,"):s.index("for t in tracks:")]
b = '''track(3, sf0 - 1.0, fa1 + 2.0, [[sf0, 12], [bl1, 12], [bl1 + 0.5, 35], [fa0 - 0.2, 35], [fa0, 22], [fa1 + 0.3, 22], [fa1 + 2.0, 0]], 2.0, 1.5,
      "Clean Soul returns (callback to 03); swell 35% after 'how fast the world believed it.'")
# end screen: Blue Skies (Silent Partner; levelled copy already in the repo as audio/n/11_endscreen_BlueSkies.mp3) after "I'm Amuse, this is Senpai.", up to 35%, 8s fade out
track(10, fa1 + 0.2, T, [[fa1 + 0.2, 0], [fa1 + 2.2, 35], [T - 8, 35], [T, 0]], 0.5, 0.2, "end screen: Blue Skies crossfades in, 35%, 8s fade out")
'''
s = s.replace(a, b)
s = s.replace('10: "10_endscreen_BlueSkies"}', '10: "11_endscreen_BlueSkies"}')
s = s.replace("missing=(n == 10)", "missing=False")
open(p, "w", encoding="utf-8").write(s)
p = ".github/workflows/render-jaden-smith.yml"; s = open(p, encoding="utf-8").read()
a = 'for n in $(seq -w 1 9); do'; assert a in s; s = s.replace(a, 'for n in $(seq -f %02g 1 9); do')
open(p, "w", encoding="utf-8").write(s)
p = "jdn/credits.py"; s = open(p, encoding="utf-8").read()
s = s.replace(' (also under the end card: Blue Skies was not supplied)"', '"').replace('"- Jazz in Paris, Media Right Productions (YouTube Audio Library)",', '"- Jazz in Paris, Media Right Productions (YouTube Audio Library)",\n      "- Blue Skies, Silent Partner (YouTube Audio Library)",')
open(p, "w", encoding="utf-8").write(s); print("ok")
