p = "src/jdn/gfx.jsx"; s = open(p, encoding="utf-8").read()
R = [
 # GSAP elastic.out(1, 0.3): Remotion's Easing.out(Easing.elastic(1)) stays ~0 most of the way and snaps late
 ("const elastic = Easing.out(Easing.elastic(1));",
  "const elastic = (t) => (t <= 0 ? 0 : t >= 1 ? 1 : Math.pow(2, -10 * t) * Math.sin((t - 0.075) * (2 * Math.PI) / 0.3) + 1);   // GSAP elastic.out(1, 0.3)"),
 # 80% count to the free top-right corner (cards stack down the middle)
 ("<div style={{ position: 'absolute', right: 150, bottom: 160, fontFamily: sans, fontWeight: 700, fontSize: 240, color: K.pink,",
  "<div style={{ position: 'absolute', right: 110, top: 60, fontFamily: sans, fontWeight: 700, fontSize: 220, color: K.pink,"),
]
for a, b in R:
    assert a in s, a[:80]; s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
# name label on the right panel when the person is on the right of a split
p = "src/jdn/Jaden.jsx"; s = open(p, encoding="utf-8").read()
a = "  <div style={{ position: 'absolute', left: 96, bottom: 96 }}>\n    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 58, color: C.ink, textShadow: shadow }}>{o.text}</div></Mask>\n    <div style={{ height: 3, width: 320 * st.l, background: C.amber, margin: '4px 0 10px' }} />"
b = "  <div style={{ position: 'absolute', ...(o.side === 'right' ? { right: 96, textAlign: 'right', display: 'flex', flexDirection: 'column', alignItems: 'flex-end' } : { left: 96 }), bottom: 96 }}>\n    <Mask y={st.y}><div style={{ fontFamily: sans, fontWeight: 700, fontSize: 58, color: C.ink, textShadow: shadow }}>{o.text}</div></Mask>\n    <div style={{ height: 3, width: 320 * st.l, background: C.amber, margin: '4px 0 10px' }} />"
assert a in s; s = s.replace(a, b); open(p, "w", encoding="utf-8").write(s)
p = "jdn/build_props.py"; s = open(p, encoding="utf-8").read()
a = 'seen.add(nm); ov("name", t0 + 0.35, min(3.2, end - t0 - 0.4), text=nm, role=role, scene=sc)'
b = 'seen.add(nm); ov("name", t0 + 0.35, min(3.2, end - t0 - 0.4), text=nm, role=role, scene=sc, side=("right" if fam == "split28" and nm.startswith("Mich") else "left"))'
assert a in s; s = s.replace(a, b); open(p, "w", encoding="utf-8").write(s)
# the ABC verdict cover already shows the quote: no duplicate subtitle under it
p = "jdn/build_slots.py"; s = open(p, encoding="utf-8").read()
a = '"u1_EvuzJKK0": ["src:ABC 10 News", "sub:\\"Numerous fact checkers confirmed there is zero truth to the claims.\\""]'
assert a in s, "abc"; s = s.replace(a, '"u1_EvuzJKK0": ["src:ABC 10 News"]'); open(p, "w", encoding="utf-8").write(s)
print("ok")
