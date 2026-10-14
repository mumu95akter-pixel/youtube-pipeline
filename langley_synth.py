"""Original (synthesised) effects for the Langley video: warm rising drone, sub bass hit, room tone.
Written to public/assets/langley/sfx/*.wav; no third-party licence needed."""
import os
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR, OUT = 44100, "public/assets/langley/sfx"
rng = np.random.default_rng(11)
os.makedirs(OUT, exist_ok=True)

def save(name, x, peak=0.9):
    x = x / (np.max(np.abs(x)) + 1e-9) * peak
    wavfile.write(f"{OUT}/{name}.wav", SR, (x * 32767).astype(np.int16))

def lp(x, hz):
    b, a = butter(2, hz / (SR / 2), "low"); return lfilter(b, a, x)

# warm rising drone (open fifth, slow swell, gentle noise shimmer) - tense but not dark
n = SR * 14; t = np.arange(n) / SR
rise = (t / t[-1]) ** 1.6
f = 110 * (1 + 0.08 * rise)
d = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.6 * np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) + 0.35 * np.sin(2 * np.pi * np.cumsum(f * 2.0) / SR)
d += 0.5 * lp(rng.standard_normal(n), 3000) * rise
d *= (0.15 + 0.85 * rise) * np.minimum(1, t / 1.5)
save("drone", d, 0.8)

# sub bass hit with a soft click
n = int(SR * 2.2); t = np.arange(n) / SR
f = 48 + 90 * np.exp(-t * 18)
b = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 2.2) + 0.3 * lp(rng.standard_normal(n), 900) * np.exp(-t * 40)
save("bass-hit", b, 0.95)

# room tone, seamless 20 s loop
n = SR * 20; t = np.arange(n) / SR
r = lp(rng.standard_normal(n), 380) * 0.6 + lp(rng.standard_normal(n), 90) * 1.2
r *= 1 + 0.1 * np.sin(2 * np.pi * t / 10)
save("room-tone", r, 0.5)
print("ok")
