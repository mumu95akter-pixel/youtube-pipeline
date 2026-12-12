# Music plan (as built)

Mix: public/audio/sm90_mix.wav, 1651.70s = 49551 frames @30, integrated -16.2 LUFS (VO -16, beds -29).

## Beds (music layer before VO)

| span | start | end | LUFS | peak dBFS |
|---|---|---|---|---|
| scene_01 Funkorama | 0.00 | 63.42 | -28.5 | -7.6 |
| Era 1 Bossa Antigua | 63.42 | 480.24 | -28.9 | -6.9 |
| Era 2 Cool Vibes | 480.24 | 839.89 | -29.1 | -9.9 |
| Era 3 Wallpaper | 839.89 | 1265.72 | -29.0 | -13.1 |
| Era 4 Local Forecast | 1265.72 | 1606.22 | -28.6 | -6.8 |
| Close Clean Soul | 1606.22 | 1651.70 | -34.1 | -16.8 |

## Gymnopedie No 1 (soft spans; main bed out, 2 s crossfades)

- scene_17: 603.09-612.35
- scene_21: 703.18-711.81
- scene_42: 1311.24-1318.35

## Cues

- era swell +8 dB at 02: 62.42-63.42
- era swell +8 dB at 14: 479.24-480.24
- era swell +8 dB at 26: 838.89-839.89
- era swell +8 dB at 41 card: 1265.72-1267.57
- 0.5 s silence before "I'm Amuse": 59.60
- scene_02 quote dip -10 dB: 97.08 .. scene_03
- scene_03 1 s silence after "the twist": 139.66
- scene_03 -4 dB under "It's early in the case...": 153.75
- scene_21 +3 dB swell "she came back" .. "thirty-one years": 711.91-719.58
- scene_51 -5.5 dB under the rudder line 1595.71-1598.05; +7 dB swell after "front of the fleet" 1605.27
- 8 s fade-out: 1643.20-1651.70

## Log

- 01_opening_Funkorama.mp3: 201.4s, -16.1 LUFS -> gain -12.9 dB, 328 beats
- 02_era1_BossaAntigua.mp3: 283.3s, -21.7 LUFS -> gain -7.3 dB, 643 beats
- 03_era2_CoolVibes.mp3: 218.3s, -29.6 LUFS -> gain +0.6 dB, 287 beats
- 04_soft_GymnopedieNo1.mp3: 187.0s, -20.0 LUFS -> gain -9.0 dB, 218 beats
- 05_era3_Wallpaper.mp3: 220.0s, -11.3 LUFS -> gain -17.7 dB, 320 beats
- 06_era4_LocalForecastElevator.mp3: 189.1s, -19.3 LUFS -> gain -9.7 dB, 331 beats
- 07_close_CleanSoul.mp3: 306.7s, -25.7 LUFS -> gain -3.3 dB, 774 beats
- bossa: loop at 326.44s (src 264.48 -> 17.62), pause distance 0.00s
- cool: loop at 654.22s (src 174.99 -> 36.20), pause distance 0.12s
- cool: loop at 793.01s (src 174.99 -> 36.20), pause distance 0.31s
- wall: loop at 1042.81s (src 203.92 -> 38.75), pause distance 0.00s
- wall: loop at 1177.00s (src 172.94 -> 28.42), pause distance 0.00s
- fore: loop at 1442.08s (src 177.15 -> 32.07), pause distance 0.15s
- fore: loop at 1561.52s (src 151.51 -> 25.22), pause distance 0.44s
- pre-limiter peak -2.07 dBFS; 0 samples above -1.5 dBFS -> alimiter -1.6 dB (3 ms attack)
