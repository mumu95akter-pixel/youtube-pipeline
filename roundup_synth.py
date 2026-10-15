"""Original (synthesised) soft piano-style note for the Dolly Parton chapter.
Written to public/assets/roundup/sfx/piano.wav; no third-party licence needed."""
import os

import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

SR, OUT = 44100, "public/assets/roundup/sfx"
os.makedirs(OUT, exist_ok=True)
n = int(SR * 5.0)
t = np.arange(n) / SR
f0 = 261.63  # C4
note = np.zeros(n)
for k, a in enumerate([1.0, 0.5, 0.28, 0.16, 0.09, 0.05], start=1):
    note += a * np.sin(2 * np.pi * f0 * k * t) * np.exp(-t * (1.1 + 0.9 * k))
note *= np.minimum(1, t / 0.006)  # soft hammer attack
b, a_ = butter(2, 3500 / (SR / 2), "low")
note = lfilter(b, a_, note)
note = note / (np.max(np.abs(note)) + 1e-9) * 0.8
wavfile.write(f"{OUT}/piano.wav", SR, (note * 32767).astype(np.int16))
print("ok")
