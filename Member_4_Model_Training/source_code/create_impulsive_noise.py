import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, lfilter

# ============================================================
# SYNTHETIC IMPULSIVE NOISE TEST
# Safe test signal for speech-enhancement experiments
# ============================================================

fs = 48000
duration = 20.0

t = np.arange(int(fs * duration)) / fs
signal = np.zeros_like(t, dtype=np.float32)

# Times of impulsive events in seconds
event_times = [3.0, 6.5, 10.0, 13.5, 17.0]

rng = np.random.default_rng(42)

for event_time in event_times:

    start = int(event_time * fs)

    # Short impulse duration
    impulse_duration = 0.18
    length = int(impulse_duration * fs)

    noise = rng.standard_normal(length)

    # Fast attack + exponential decay
    envelope = np.exp(
        -np.linspace(0, 8, length)
    )

    impulse = noise * envelope

    # Add some low-frequency transient energy
    tt = np.arange(length) / fs

    low_component = (
        np.sin(2 * np.pi * 90 * tt) +
        0.5 * np.sin(2 * np.pi * 180 * tt)
    )

    impulse += 0.8 * low_component * envelope

    end = min(start + length, len(signal))

    signal[start:end] += impulse[:end-start]

# Mild band limiting
b, a = butter(
    4,
    [60 / (fs / 2), 7000 / (fs / 2)],
    btype="band"
)

signal = lfilter(b, a, signal)

# Normalize safely
peak = np.max(np.abs(signal))

if peak > 0:
    signal = signal / peak

signal *= 0.85

output_file = (
    "/home/ganesh/SIH_ANC/test_audio/noise/"
    "synthetic_impulsive_noise.wav"
)

wavfile.write(
    output_file,
    fs,
    (signal * 32767).astype(np.int16)
)

print("")
print("Synthetic impulsive test noise created.")
print("Output:")
print(output_file)
