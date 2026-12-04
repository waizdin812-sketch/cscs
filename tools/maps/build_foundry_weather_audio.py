"""Synthesize original, seeded Foundry weather ambience as mono PCM."""
from pathlib import Path
import wave

import numpy as np
from scipy.signal import butter, sosfilt


RATE = 24000
OUT = Path(__file__).resolve().parents[2] / "assets/sounds/foundry"
rng = np.random.default_rng(7517)


def noise(count, limits, loop=False):
    order = 3
    mode = "bandpass" if isinstance(limits, tuple) else "lowpass"
    samples = rng.standard_normal(count)
    filters = butter(order, limits, btype=mode, fs=RATE, output="sos")
    if loop:
        samples = np.tile(samples, 2)
    return sosfilt(filters, samples)[-count:]


def save(name, values, volume):
    peak = np.quantile(np.abs(values), 0.999)
    output = np.tanh(values / max(peak, 1e-9)) * volume
    with wave.open(str(OUT / (name + ".wav")), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        stream.writeframes((output * 32767).astype("<i2").tobytes())


OUT.mkdir(parents=True, exist_ok=True)
count = RATE * 16
cycle = np.arange(count) / count * 2 * np.pi
gust = 0.48 + 0.23 * np.cos(2 * cycle) + 0.15 * np.sin(5 * cycle) + 0.09 * np.sin(9 * cycle)
wind = noise(count, (45, 310), True) * gust + noise(count, (310, 1130), True) * gust**2 * .25
save("wind", wind, .52)
drops = rng.random(count) < .041
drop_taps = sosfilt(butter(2, (950, 4400), btype="bandpass", fs=RATE, output="sos"),
                   drops * rng.uniform(-1, 1, count))
rain = .60 * noise(count, (350, 5600), True) + .33 * noise(count, (125, 640), True) + .85 * drop_taps
save("rain", rain * (0.88 + 0.10 * np.sin(cycle * 4.0)), .74)
t = np.arange(RATE * 9) / RATE
thunder = np.zeros_like(t)
for onset, amplitude, duration in [(.12, 1, .59), (.50, .68, .94), (1.20, .50, 1.44), (2.55, .27, 1.75)]:
    age = np.maximum(0, t - onset)
    envelope = np.minimum(age / .09, 1.0) * np.exp(-age / duration)
    thunder += amplitude * envelope * (noise(t.size, (24, 118)) * 1.6 + noise(t.size, (120, 480)) * .32)
thunder *= np.clip((9-t) / .65, 0, 1)
save("thunder", thunder, .93)
