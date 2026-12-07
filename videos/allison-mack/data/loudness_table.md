# Loudness table (Allison Mack)

VO = normalized scene WAV (public/audio/vo48). Music bed = music-only stem over the scene. Mix = VO + music (preview_mix.wav), before the final limiter.

| scene | VO LUFS | VO true peak | music | music bed LUFS | bed below VO | mix LUFS | mix true peak |
|---|---|---|---|---|---|---|---|
| scene_01 | -16.1 | -1.5 dBTP | Hidden Agenda, Clean Soul | -29.5 | 13.4 dB | -16.0 | -2.5 dBTP |
| scene_02 | -16.3 | -1.5 dBTP | Clean Soul | -30.2 | 13.9 dB | -16.2 | -3.1 dBTP |
| scene_03 | -16.4 | -1.5 dBTP | Clean Soul | -28.6 | 12.2 dB | -16.2 | -2.7 dBTP |
| scene_04 | -16.4 | -1.5 dBTP | Deliberate Thought, Investigations | -29.4 | 13.0 dB | -16.1 | -3.0 dBTP |
| scene_05 | -16.4 | -1.5 dBTP | Investigations, Lightless Dawn | -29.3 | 12.9 dB | -16.2 | -2.9 dBTP |
| scene_06 | -16.3 | -1.5 dBTP | Lightless Dawn, Unanswered Questions | -30.0 | 13.7 dB | -16.2 | -3.1 dBTP |
| scene_07 | -16.3 | -1.5 dBTP | Lightless Dawn, Unanswered Questions, Long Note Four | -32.1 | 15.8 dB | -16.2 | -3.2 dBTP |
| scene_08 | -16.8 | -1.5 dBTP | Unanswered Questions, Long Note Four, Hidden Agenda | -32.2 | 15.4 dB | -16.6 | -3.1 dBTP |
| scene_09 | -16.1 | -1.5 dBTP | Hidden Agenda, Investigations | -29.6 | 13.5 dB | -16.0 | -3.3 dBTP |
| scene_10 | -16.4 | -1.5 dBTP | Hidden Agenda, Investigations, Deliberate Thought | -29.3 | 12.9 dB | -16.2 | -2.6 dBTP |
| scene_11 | -16.6 | -1.5 dBTP | Investigations, Deliberate Thought, Heartbreaking | -29.3 | 12.7 dB | -16.4 | -2.9 dBTP |
| scene_12 | -16.1 | -1.5 dBTP | Deliberate Thought, Heartbreaking, Clean Soul | -28.9 | 12.8 dB | -16.1 | -2.0 dBTP |
| scene_13 | -16.4 | -1.5 dBTP | Clean Soul | -29.5 | 13.1 dB | -16.3 | -3.2 dBTP |

**Whole mix:** -16.2 LUFS, true peak -2.0 dBTP before the limiter; **-16.2 LUFS, -2.0 dBTP after** `alimiter=limit=0.8414:attack=5:release=50:level=false` (goes into the single final FFmpeg encode, audio only).
