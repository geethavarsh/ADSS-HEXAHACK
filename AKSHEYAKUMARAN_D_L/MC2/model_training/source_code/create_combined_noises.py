import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
import math
import os

base = "/home/ganesh/SIH_ANC/test_audio/noise"

files = {
    "copter": os.path.join(base, "copter_start_run_stop.wav"),
    "jet": os.path.join(base, "jet_engine_start_run_stop.wav"),
    "vehicle": os.path.join(base, "tracked_heavy_vehicle_start_run_stop.wav"),
}

target_sr = 48000
duration = 20
N = target_sr * duration

def load_audio(path):
    x, sr = sf.read(path)

    if x.ndim > 1:
        x = x.mean(axis=1)

    if sr != target_sr:
        g = math.gcd(sr, target_sr)
        x = resample_poly(x, target_sr // g, sr // g)

    if len(x) < N:
        x = np.tile(x, int(np.ceil(N / len(x))))

    return x[:N]

def normalize_rms(x):
    rms = np.sqrt(np.mean(x**2) + 1e-12)
    return x / rms

copter = normalize_rms(load_audio(files["copter"]))
jet = normalize_rms(load_audio(files["jet"]))
vehicle = normalize_rms(load_audio(files["vehicle"]))

def save_mix(name, signals):
    y = sum(signals) / len(signals)

    peak = np.max(np.abs(y))
    if peak > 0:
        y = y / peak * 0.95

    out = os.path.join(base, name)
    sf.write(out, y, target_sr)

    print("Created:", name)

save_mix(
    "copter_jet_start_run_stop.wav",
    [copter, jet]
)

save_mix(
    "copter_vehicle_start_run_stop.wav",
    [copter, vehicle]
)

save_mix(
    "jet_vehicle_start_run_stop.wav",
    [jet, vehicle]
)

save_mix(
    "copter_jet_vehicle_start_run_stop.wav",
    [copter, jet, vehicle]
)

print("")
print("SUCCESS")
print("All combined noise tests created")
print("Pattern: START -> RUN -> STOP")
