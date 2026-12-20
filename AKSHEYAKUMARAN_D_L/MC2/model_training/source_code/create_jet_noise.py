import numpy as np
import soundfile as sf

sr = 48000
duration = 20
N = sr * duration
t = np.arange(N) / sr

rng = np.random.default_rng(42)

white = rng.normal(0, 1, N)
kernel = np.ones(10) / 10
roar = np.convolve(white, kernel, mode="same")

rumble = (
    0.8 * np.sin(2 * np.pi * 70 * t) +
    0.5 * np.sin(2 * np.pi * 110 * t) +
    0.3 * np.sin(2 * np.pi * 160 * t)
)

f0 = 500
f1 = 2200

freq = np.ones(N) * f1

startN = 4 * sr
stopN = 16 * sr

freq[:startN] = np.linspace(f0, f1, startN)
freq[stopN:] = np.linspace(f1, 700, N - stopN)

phase = 2 * np.pi * np.cumsum(freq) / sr
whine = np.sin(phase)

x = (
    0.65 * roar +
    0.30 * rumble +
    0.25 * whine
)

env = np.ones(N)
env[:startN] = np.linspace(0.10, 1.0, startN)
env[startN:stopN] = 1.0
env[stopN:] = np.linspace(1.0, 0.10, N - stopN)

x = x * env

peak = np.max(np.abs(x))
if peak > 0:
    x = x / peak

x = x * 0.95

out = "/home/ganesh/SIH_ANC/test_audio/noise/jet_engine_start_run_stop.wav"

sf.write(out, x, sr)

print("JET-STYLE TEST NOISE CREATED")
print("File:", out)
print("Duration:", duration, "seconds")
print("Sample rate:", sr, "Hz")
