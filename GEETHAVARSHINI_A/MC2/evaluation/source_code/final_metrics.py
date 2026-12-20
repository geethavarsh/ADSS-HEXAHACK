import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from pystoi import stoi
from pesq import pesq
import matplotlib.pyplot as plt
import os
import math

BASE = "/home/ganesh/SIH_ANC"

clean_file = BASE + "/test_audio/mixed/jet_clean_reference.wav"
noisy_file = BASE + "/test_audio/mixed/jet_noisy_0db.wav"
spectral_file = BASE + "/final_comparison/jet_spectral.wav"
df_file = BASE + "/final_comparison/jet_noisy_0db_DeepFilterNet3.wav"

out_dir = BASE + "/final_comparison"

def load_mono(path):
    x, sr = sf.read(path)
    if x.ndim > 1:
        x = x.mean(axis=1)
    return x.astype(np.float64), sr

def resample(x, old_sr, new_sr):
    if old_sr == new_sr:
        return x
    g = math.gcd(old_sr, new_sr)
    return resample_poly(x, new_sr // g, old_sr // g)

clean, sr = load_mono(clean_file)
noisy, sr_n = load_mono(noisy_file)
spectral, sr_s = load_mono(spectral_file)
dfnet, sr_d = load_mono(df_file)

noisy = resample(noisy, sr_n, sr)
spectral = resample(spectral, sr_s, sr)
dfnet = resample(dfnet, sr_d, sr)

N = min(len(clean), len(noisy), len(spectral), len(dfnet))

clean = clean[:N]
noisy = noisy[:N]
spectral = spectral[:N]
dfnet = dfnet[:N]

def snr(ref, est):
    noise = ref - est
    return 10*np.log10(
        (np.sum(ref**2) + 1e-12) /
        (np.sum(noise**2) + 1e-12)
    )

def sisdr(ref, est):
    ref = ref - np.mean(ref)
    est = est - np.mean(est)

    scale = np.dot(est, ref) / (np.dot(ref, ref) + 1e-12)
    target = scale * ref
    error = est - target

    return 10*np.log10(
        (np.sum(target**2) + 1e-12) /
        (np.sum(error**2) + 1e-12)
    )

def perceptual(ref, est, sr):
    target_sr = 16000

    r = resample(ref, sr, target_sr)
    e = resample(est, sr, target_sr)

    M = min(len(r), len(e))
    r = r[:M]
    e = e[:M]

    stoi_val = stoi(r, e, target_sr, extended=False)

    # PESQ requires safe amplitude range
    peak = max(np.max(np.abs(r)), np.max(np.abs(e)), 1e-12)
    r = r / peak * 0.95
    e = e / peak * 0.95

    pesq_val = pesq(target_sr, r, e, "wb")

    return stoi_val, pesq_val

methods = {
    "Noisy Input": noisy,
    "Spectral Subtraction": spectral,
    "DeepFilterNet3": dfnet
}

results = {}

for name, audio in methods.items():
    s = snr(clean, audio)
    si = sisdr(clean, audio)
    st, pe = perceptual(clean, audio, sr)

    results[name] = {
        "SNR": s,
        "SI-SDR": si,
        "STOI": st,
        "PESQ": pe
    }

print()
print("="*72)
print("       HIGH-NOISE SPEECH ENHANCEMENT PERFORMANCE COMPARISON")
print("       Noise Condition: JET NOISE | Controlled 0 dB Test")
print("="*72)

print(f"{'METHOD':<24}{'SNR(dB)':>11}{'SI-SDR':>11}{'STOI':>11}{'PESQ':>11}")
print("-"*72)

for name, r in results.items():
    print(
        f"{name:<24}"
        f"{r['SNR']:>11.2f}"
        f"{r['SI-SDR']:>11.2f}"
        f"{r['STOI']:>11.3f}"
        f"{r['PESQ']:>11.3f}"
    )

print("-"*72)

spec = results["Spectral Subtraction"]
deep = results["DeepFilterNet3"]

print()
print("CONVENTIONAL vs DEEP LEARNING")
print("-"*72)

for metric in ["SNR", "SI-SDR", "STOI", "PESQ"]:
    winner = (
        "DeepFilterNet3"
        if deep[metric] > spec[metric]
        else "Spectral Subtraction"
    )
    print(f"{metric:<10}: {winner}")

print("="*72)

# -----------------------------
# BAR GRAPH 1: SNR + SI-SDR
# -----------------------------

labels = ["Spectral Subtraction", "DeepFilterNet3"]

x = np.arange(len(labels))
width = 0.35

fig, ax = plt.subplots(figsize=(9,6))

snr_values = [spec["SNR"], deep["SNR"]]
si_values = [spec["SI-SDR"], deep["SI-SDR"]]

ax.bar(x-width/2, snr_values, width, label="SNR")
ax.bar(x+width/2, si_values, width, label="SI-SDR")

ax.set_ylabel("dB")
ax.set_title("Jet Noise: Conventional vs Deep Learning")
ax.set_xticks(x)
ax.set_xticklabels(labels)
ax.legend()
ax.grid(axis="y", alpha=0.25)

fig.tight_layout()
fig.savefig(
    out_dir + "/SNR_SISDR_comparison.png",
    dpi=300
)

plt.close(fig)

# -----------------------------
# BAR GRAPH 2: STOI
# -----------------------------

fig, ax = plt.subplots(figsize=(8,6))

values = [spec["STOI"], deep["STOI"]]

bars = ax.bar(labels, values)

ax.set_ylabel("STOI")
ax.set_ylim(0,1)
ax.set_title("Speech Intelligibility Comparison")

for bar, value in zip(bars, values):
    ax.text(
        bar.get_x()+bar.get_width()/2,
        value+0.02,
        f"{value:.3f}",
        ha="center"
    )

fig.tight_layout()
fig.savefig(
    out_dir + "/STOI_comparison.png",
    dpi=300
)

plt.close(fig)

# -----------------------------
# BAR GRAPH 3: PESQ
# -----------------------------

fig, ax = plt.subplots(figsize=(8,6))

values = [spec["PESQ"], deep["PESQ"]]

bars = ax.bar(labels, values)

ax.set_ylabel("PESQ")
ax.set_ylim(1,4.5)
ax.set_title("Perceptual Speech Quality Comparison")

for bar, value in zip(bars, values):
    ax.text(
        bar.get_x()+bar.get_width()/2,
        value+0.05,
        f"{value:.3f}",
        ha="center"
    )

fig.tight_layout()
fig.savefig(
    out_dir + "/PESQ_comparison.png",
    dpi=300
)

plt.close(fig)

print()
print("BAR GRAPHS GENERATED:")
print("  SNR_SISDR_comparison.png")
print("  STOI_comparison.png")
print("  PESQ_comparison.png")
print()
print("Saved in:", out_dir)
