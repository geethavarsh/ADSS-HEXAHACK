import os
import time
import glob
import csv
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, correlate
from pystoi import stoi
from pesq import pesq

PROJECT = "/home/ganesh/SIH_ANC"

CLEAN_PATH = f"{PROJECT}/snr_dataset_test/my_voice_20s_v2.wav"
NOISE_PATH = f"{PROJECT}/test_audio/noise/air_raid_siren_final_20s.wav"

OUT_DIR = f"{PROJECT}/snr_evaluation_results/siren"
DF_DIR = f"{OUT_DIR}/df_output"

TARGET_SR = 48000
METRIC_SR = 16000
SNR_LEVELS = [-10, -5, 0, 5, 10]

TARGET_OUTPUT_SNR = 15.0
TARGET_STOI = 0.85
TARGET_PESQ = 2.50

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(DF_DIR, exist_ok=True)


def mono(x):
    return x.mean(axis=1) if x.ndim > 1 else x


def resample_audio(x, old_sr, new_sr):
    if old_sr == new_sr:
        return x.astype(np.float32)

    from math import gcd
    g = gcd(old_sr, new_sr)

    return resample_poly(
        x,
        new_sr // g,
        old_sr // g
    ).astype(np.float32)


def rms(x):
    return np.sqrt(np.mean(x ** 2, dtype=np.float64) + 1e-12)


def snr_db(clean, noise):
    return 20 * np.log10(
        (rms(clean) + 1e-12) /
        (rms(noise) + 1e-12)
    )


def align(reference, estimated, sr, max_ms=100):
    n = min(len(reference), len(estimated))

    ref = reference[:n]
    est = estimated[:n]

    ref0 = ref - np.mean(ref)
    est0 = est - np.mean(est)

    c = correlate(est0, ref0, mode="full", method="fft")
    lags = np.arange(-len(ref0) + 1, len(est0))

    max_shift = int(sr * max_ms / 1000)
    mask = np.abs(lags) <= max_shift

    lag = lags[mask][np.argmax(c[mask])]

    if lag > 0:
        estimated = estimated[lag:]
    elif lag < 0:
        reference = reference[-lag:]

    n = min(len(reference), len(estimated))

    return reference[:n], estimated[:n], lag


clean, clean_sr = sf.read(CLEAN_PATH, dtype="float32")
noise, noise_sr = sf.read(NOISE_PATH, dtype="float32")

clean = mono(clean)
noise = mono(noise)

clean = resample_audio(clean, clean_sr, TARGET_SR)
noise = resample_audio(noise, noise_sr, TARGET_SR)

if len(noise) < len(clean):
    repeats = int(np.ceil(len(clean) / len(noise))) + 1
    noise = np.tile(noise, repeats)

noise = noise[:len(clean)]

results = []

for target_snr in SNR_LEVELS:

    print("\n========================================")
    print(f"SIREN TEST AT {target_snr:+} dB SNR")
    print("========================================")

    clean_test = clean.copy()
    noise_test = noise.copy()

    required_noise_rms = (
        rms(clean_test) /
        (10 ** (target_snr / 20.0))
    )

    noise_scaled = noise_test * (
        required_noise_rms / (rms(noise_test) + 1e-12)
    )

    mixture = clean_test + noise_scaled

    peak = np.max(np.abs(mixture))

    if peak > 0.98:
        common_scale = 0.98 / peak
        clean_test *= common_scale
        noise_scaled *= common_scale
        mixture *= common_scale

    measured_input_snr = snr_db(
        clean_test,
        noise_scaled
    )

    tag = str(target_snr).replace("-", "minus").replace("+", "plus")

    mix_path = f"{OUT_DIR}/mixture_{tag}db.wav"

    sf.write(
        mix_path,
        mixture,
        TARGET_SR
    )

    for old in glob.glob(f"{DF_DIR}/*.wav"):
        os.remove(old)

    cmd = [
        "deepFilter",
        "--model-base-dir",
        "DeepFilterNet3",
        "--output-dir",
        DF_DIR,
        mix_path
    ]

    start = time.perf_counter()

    proc = subprocess.run(
        cmd,
        cwd=PROJECT,
        capture_output=True,
        text=True
    )

    total_time = time.perf_counter() - start

    if proc.returncode != 0:
        print(proc.stderr)
        raise RuntimeError("DeepFilterNet failed")

    enhanced_files = glob.glob(f"{DF_DIR}/*.wav")

    if not enhanced_files:
        raise RuntimeError("No enhanced WAV found")

    enhanced_path = max(
        enhanced_files,
        key=os.path.getmtime
    )

    enhanced, enhanced_sr = sf.read(
        enhanced_path,
        dtype="float32"
    )

    enhanced = mono(enhanced)
    enhanced = resample_audio(
        enhanced,
        enhanced_sr,
        TARGET_SR
    )

    clean_aligned, enhanced_aligned, lag = align(
        clean_test,
        enhanced,
        TARGET_SR
    )

    residual = enhanced_aligned - clean_aligned

    output_snr = snr_db(
        clean_aligned,
        residual
    )

    snr_improvement = (
        output_snr - measured_input_snr
    )

    attenuation = 10 * np.log10(
        (
            np.mean(
                noise_scaled[:len(clean_aligned)] ** 2
            ) + 1e-12
        )
        /
        (
            np.mean(residual ** 2) + 1e-12
        )
    )

    clean16 = resample_audio(
        clean_aligned,
        TARGET_SR,
        METRIC_SR
    )

    mix16 = resample_audio(
        mixture[:len(clean_aligned)],
        TARGET_SR,
        METRIC_SR
    )

    enh16 = resample_audio(
        enhanced_aligned,
        TARGET_SR,
        METRIC_SR
    )

    n = min(
        len(clean16),
        len(mix16),
        len(enh16)
    )

    clean16 = clean16[:n]
    mix16 = mix16[:n]
    enh16 = enh16[:n]

    input_stoi = stoi(
        clean16,
        mix16,
        METRIC_SR,
        extended=False
    )

    output_stoi = stoi(
        clean16,
        enh16,
        METRIC_SR,
        extended=False
    )

    input_pesq = pesq(
        METRIC_SR,
        clean16,
        mix16,
        "wb"
    )

    output_pesq = pesq(
        METRIC_SR,
        clean16,
        enh16,
        "wb"
    )

    deepfilter_rtf = None

    for line in proc.stdout.splitlines():
        if "RT factor:" in line:
            try:
                deepfilter_rtf = float(
                    line.split("RT factor:")[1]
                    .strip()
                    .rstrip(")")
                )
            except:
                pass

    duration = len(mixture) / TARGET_SR
    total_rtf = total_time / duration

    print(f"Input SNR          : {measured_input_snr:.2f} dB")
    print(f"Output SNR         : {output_snr:.2f} dB")
    print(f"SNR improvement    : {snr_improvement:.2f} dB")

    print(f"Input STOI         : {input_stoi:.3f}")
    print(f"Output STOI        : {output_stoi:.3f}")

    print(f"Input PESQ         : {input_pesq:.3f}")
    print(f"Output PESQ        : {output_pesq:.3f}")

    print(f"Attenuation        : {attenuation:.2f} dB")
    print(f"DeepFilter RTF     : {deepfilter_rtf}")
    print(f"Total RTF          : {total_rtf:.3f}")

    snr_status = "PASS" if output_snr >= TARGET_OUTPUT_SNR else "BELOW"
    stoi_status = "PASS" if output_stoi >= TARGET_STOI else "BELOW"
    pesq_status = "PASS" if output_pesq >= TARGET_PESQ else "BELOW"

    results.append({
        "noise": "air_raid_siren",
        "target_input_snr_db": target_snr,
        "measured_input_snr_db": round(measured_input_snr, 3),
        "output_snr_db": round(output_snr, 3),
        "snr_improvement_db": round(snr_improvement, 3),
        "input_stoi": round(input_stoi, 4),
        "output_stoi": round(output_stoi, 4),
        "stoi_improvement": round(output_stoi - input_stoi, 4),
        "input_pesq": round(input_pesq, 4),
        "output_pesq": round(output_pesq, 4),
        "pesq_improvement": round(output_pesq - input_pesq, 4),
        "attenuation_db": round(attenuation, 3),
        "deepfilter_rtf": deepfilter_rtf,
        "total_rtf": round(total_rtf, 4),
        "snr_target_status": snr_status,
        "stoi_target_status": stoi_status,
        "pesq_target_status": pesq_status,
        "alignment_samples": lag
    })


csv_path = f"{OUT_DIR}/siren_5snr_results.csv"

with open(csv_path, "w", newline="") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)


print("\n========================================")
print("5-SNR SIREN EVALUATION COMPLETE")
print("========================================")
print(f"CSV saved to: {csv_path}")
