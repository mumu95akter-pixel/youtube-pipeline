p = "src/jdn/gfx.jsx"; s = open(p, encoding="utf-8").read()
R = [
 # 1. split-screen numbers to the top of each panel (name labels live bottom-left)
 ("<div style={{ position: 'absolute', bottom: 70, width: '100%', textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 190, color: K.ink }}>{n1}</div>",
  "<div style={{ position: 'absolute', top: 60, width: '100%', textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 190, color: K.ink, textShadow: '0 4px 30px rgba(0,0,0,0.7)' }}>{n1}</div>"),
 ("{lamyOn && <div style={{ position: 'absolute', bottom: 70, width: '100%', textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 190, color: K.ink }}>{n2}</div>}",
  "{lamyOn && <div style={{ position: 'absolute', top: 60, width: '100%', textAlign: 'center', fontFamily: sans, fontWeight: 700, fontSize: 190, color: K.ink, textShadow: '0 4px 30px rgba(0,0,0,0.7)' }}>{n2}</div>}"),
 ("background: 'linear-gradient(180deg, rgba(0,0,0,0) 55%, rgba(0,0,0,0.75) 100%)' }} />\n      <div style={{ position: 'absolute', top: 60",
  "background: 'linear-gradient(180deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0) 35%, rgba(0,0,0,0) 65%, rgba(0,0,0,0.6) 100%)' }} />\n      <div style={{ position: 'absolute', top: 60"),
 # 2. bigger, more central X-post stack
 ("<div key={it} style={{ position: 'absolute', left: 240 + i * 120, top: 120 + i * 210,", "<div key={it} style={{ position: 'absolute', left: 300 + i * 110, top: 110 + i * 250,"),
 ("<XPost text={POSTS[it]} pink={it === '80'} faceDown={fd} stampF={a + 12} />", "<XPost text={POSTS[it]} pink={it === '80'} faceDown={fd} stampF={a + 12} w={1120} />"),
 # 3. Lamy timeline lines never wrap
 ("<Mask p={p}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 58, color: i === n - 1 ? K.ink : '#bdb6a8' }}>{t}</div></Mask>",
  "<Mask p={p}><div style={{ fontFamily: sans, fontWeight: 600, fontSize: 58, whiteSpace: 'nowrap', color: i === n - 1 ? K.ink : '#bdb6a8' }}>{t}</div></Mask>"),
 # 4. Razzie: statuette bottom-right, TOGETHER stamp bottom-left
 ("{items.includes('together') && <div style={{ position: 'absolute', right: 70, bottom: 70 }}>", "{items.includes('together') && <div style={{ position: 'absolute', left: 80, bottom: 70 }}>"),
 ("<div style={{ position: 'absolute', right: 70, top: 60, width: 190, height: 160 }}>", "<div style={{ position: 'absolute', right: 70, bottom: 60, width: 220, height: 185 }}>"),
]
for a, b in R:
    assert a in s, a[:90]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
# 5. remove subtitles that duplicate the big on-screen text
p = "jdn/spec.py"; s = open(p, encoding="utf-8").read()
for a, b in [('"keep; low bass hit", ["sfx:bass_hit", "sub:He was fourteen."]', '"keep; low bass hit; the card IS the animated subtitle", ["sfx:bass_hit"]'),
             ('"music at 0", ["sub:So. Is it real?"]', '"music at 0; the card IS the animated subtitle", []')]:
    assert a in s, a; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s); print("ok")
