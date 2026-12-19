import os
import time
import glob
import subprocess
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, correlate

try:
    from pystoi import stoi
    from pesq import pesq
except ImportError:
    print("\nERROR: pystoi or pesq is not installed.")
    print("Run:")
    print("pip install pystoi pesq")
    raise SystemExit(1)


# ============================================================
# CONFIGURATION
# ============================================================

PROJECT = "/home/ganesh/SIH_ANC"

CLEAN_PATH = "/home/ganesh/SIH_ANC/snr_dataset_test/my_voice_20s.wav"

NOISE_PATH = os.path.join(
    PROJECT,
    "test_audio/noise/air_raid_siren_final_20s.wav"
)

WORK_DIR = os.path.join(PROJECT, "snr_dataset_test")
DF_OUT_DIR = os.path.join(WORK_DIR, "df_output")

MIX_PATH = os.path.join(WORK_DIR, "mixture_0db.wav")
CLEAN_48K_PATH = os.path.join(WORK_DIR, "clean_reference_48k.wav")
SCALED_NOISE_PATH = os.path.join(WORK_DIR, "scaled_noise_0db.wav")

TARGET_SR = 48000
METRIC_SR = 16000
TARGET_SNR_DB = 0.0

# Siren has a 5 s fade-in.
# Start around its strong/steady region for this test.
NOISE_START_SEC = 8.0

# Project/SIH benchmark targets we have been using
TARGET_OUTPUT_SNR = 15.0
TARGET_STOI = 0.85
TARGET_PESQ = 2.50


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def mono(x):
    if x.ndim > 1:
        return np.mean(x, axis=1)
    return x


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
    return np.sqrt(np.mean(np.square(x), dtype=np.float64) + 1e-12)


def snr_db(clean, noise):
    return 20.0 * np.log10(
        (rms(clean) + 1e-12) /
        (rms(noise) + 1e-12)
    )


def align_signals(reference, estimated, sr, max_shift_ms=100):
    """
    Small delay alignment for fair reference-based metrics.
    Searches within +/- max_shift_ms.
    """

    max_shift = int(sr * max_shift_ms / 1000)

    n = min(len(reference), len(estimated))

    ref = reference[:n]
    est = estimated[:n]

    ref = ref - np.mean(ref)
    est = est - np.mean(est)

    corr = correlate(est, ref, mode="full", method="fft")
    lags = np.arange(-len(ref) + 1, len(est))

    mask = np.abs(lags) <= max_shift

    best_lag = lags[mask][np.argmax(corr[mask])]

    if best_lag > 0:
        estimated = estimated[best_lag:]
    elif best_lag < 0:
        reference = reference[-best_lag:]

    n = min(len(reference), len(estimated))

    return reference[:n], estimated[:n], best_lag


# ============================================================
# LOAD CLEAN SPEECH
# ============================================================

clean, clean_sr = sf.read(CLEAN_PATH, dtype="float32")
clean = mono(clean)
clean = resample_audio(clean, clean_sr, TARGET_SR)

duration_sec = len(clean) / TARGET_SR

print("\n============================================")
print(" AI ANC - ONE CASE EVALUATION")
print("============================================")

print(f"\nClean speech duration : {duration_sec:.3f} s")
print(f"Target sample rate    : {TARGET_SR} Hz")


# ============================================================
# LOAD NOISE
# ============================================================

noise, noise_sr = sf.read(NOISE_PATH, dtype="float32")
noise = mono(noise)
noise = resample_audio(noise, noise_sr, TARGET_SR)

start = int(NOISE_START_SEC * TARGET_SR)

if start >= len(noise):
    start = 0

noise_segment = noise[start:start + len(clean)]

if len(noise_segment) < len(clean):

    remaining = len(clean) - len(noise_segment)

    repeats = int(np.ceil(remaining / len(noise))) + 1

    noise_segment = np.concatenate(
        [noise_segment, np.tile(noise, repeats)]
    )

    noise_segment = noise_segment[:len(clean)]


# ============================================================
# SCALE NOISE TO TARGET SNR
# ============================================================

clean_rms = rms(clean)
noise_rms = rms(noise_segment)

required_noise_rms = (
    clean_rms /
    (10.0 ** (TARGET_SNR_DB / 20.0))
)

scale_factor = required_noise_rms / (noise_rms + 1e-12)

scaled_noise = noise_segment * scale_factor

mixture = clean + scaled_noise


# ============================================================
# PREVENT CLIPPING WHILE PRESERVING SNR
# ============================================================

peak = np.max(np.abs(mixture))

if peak > 0.98:

    common_scale = 0.98 / peak

    clean *= common_scale
    scaled_noise *= common_scale
    mixture *= common_scale


# ============================================================
# SAVE CONTROLLED INPUTS
# ============================================================

sf.write(CLEAN_48K_PATH, clean, TARGET_SR)
sf.write(SCALED_NOISE_PATH, scaled_noise, TARGET_SR)
sf.write(MIX_PATH, mixture, TARGET_SR)

actual_input_snr = snr_db(clean, scaled_noise)

print(f"\nTarget input SNR      : {TARGET_SNR_DB:.2f} dB")
print(f"Measured input SNR    : {actual_input_snr:.2f} dB")


# ============================================================
# RUN DEEPFILTERNET3
# ============================================================

os.makedirs(DF_OUT_DIR, exist_ok=True)

# Remove old WAV outputs so we do not accidentally evaluate one
for old_file in glob.glob(os.path.join(DF_OUT_DIR, "*.wav")):
    os.remove(old_file)

cmd = [
    "deepFilter",
    "--model-base-dir",
    "DeepFilterNet3",
    "--output-dir",
    DF_OUT_DIR,
    MIX_PATH
]

print("\nRunning DeepFilterNet3...")
print(" ".join(cmd))

start_time = time.perf_counter()

result = subprocess.run(
    cmd,
    cwd=PROJECT,
    capture_output=True,
    text=True
)

processing_time = time.perf_counter() - start_time

print(result.stdout)

if result.returncode != 0:
    print(result.stderr)
    raise RuntimeError("DeepFilterNet3 processing failed.")


# ============================================================
# LOCATE DEEPFILTERNET OUTPUT
# ============================================================

output_files = glob.glob(os.path.join(DF_OUT_DIR, "*.wav"))

if not output_files:
    raise RuntimeError(
        "DeepFilterNet completed but no output WAV was found."
    )

enhanced_path = max(output_files, key=os.path.getmtime)

print(f"Enhanced file         : {enhanced_path}")


# ============================================================
# LOAD ENHANCED SIGNAL
# ============================================================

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


# ============================================================
# ALIGN CLEAN AND ENHANCED
# ============================================================

clean_aligned, enhanced_aligned, lag = align_signals(
    clean,
    enhanced,
    TARGET_SR
)

print(
    f"Estimated alignment   : "
    f"{lag} samples ({1000*lag/TARGET_SR:.2f} ms)"
)


# ============================================================
# OUTPUT SNR / RESIDUAL ERROR
# ============================================================

residual_error = enhanced_aligned - clean_aligned

output_snr = snr_db(
    clean_aligned,
    residual_error
)

snr_improvement = output_snr - actual_input_snr


# ============================================================
# NOISE / ERROR ATTENUATION
# ============================================================

# Input disturbance is the known added noise.
# Output residual includes remaining noise + enhancement distortion.
# Therefore this is best interpreted as residual-error attenuation.

input_noise_power = np.mean(
    scaled_noise[:len(clean_aligned)] ** 2
)

output_error_power = np.mean(
    residual_error ** 2
)

attenuation_db = 10.0 * np.log10(
    (input_noise_power + 1e-12) /
    (output_error_power + 1e-12)
)


# ============================================================
# STOI + PESQ AT 16 kHz
# ============================================================

clean_16 = resample_audio(
    clean_aligned,
    TARGET_SR,
    METRIC_SR
)

enhanced_16 = resample_audio(
    enhanced_aligned,
    TARGET_SR,
    METRIC_SR
)

n = min(len(clean_16), len(enhanced_16))

clean_16 = clean_16[:n]
enhanced_16 = enhanced_16[:n]

stoi_score = stoi(
    clean_16,
    enhanced_16,
    METRIC_SR,
    extended=False
)

pesq_score = pesq(
    METRIC_SR,
    clean_16,
    enhanced_16,
    "wb"
)


# ============================================================
# PROCESSING SPEED
# ============================================================

audio_duration = len(mixture) / TARGET_SR

rtf = processing_time / audio_duration

throughput_latency_ms = (
    processing_time / audio_duration
) * 1000.0


# ============================================================
# PASS / FAIL AGAINST TARGETS
# ============================================================

snr_status = (
    "PASS"
    if output_snr >= TARGET_OUTPUT_SNR
    else "BELOW TARGET"
)

stoi_status = (
    "PASS"
    if stoi_score >= TARGET_STOI
    else "BELOW TARGET"
)

pesq_status = (
    "PASS"
    if pesq_score >= TARGET_PESQ
    else "BELOW TARGET"
)


# ============================================================
# PRINT RESULTS
# ============================================================

print("\n")
print("============================================")
print(" RESULTS")
print("============================================")

print(f"Noise type                    : AIR-RAID SIREN")

print(f"\nInput SNR                     : {actual_input_snr:.2f} dB")

print(
    f"Output SNR                    : "
    f"{output_snr:.2f} dB"
)

print(
    f"SNR improvement               : "
    f"{snr_improvement:.2f} dB"
)

print(
    f"STOI                           : "
    f"{stoi_score:.3f}"
)

print(
    f"PESQ                           : "
    f"{pesq_score:.3f}"
)

print(
    f"Residual-error attenuation     : "
    f"{attenuation_db:.2f} dB"
)

print(
    f"DeepFilter processing time     : "
    f"{processing_time:.3f} s"
)

print(
    f"Audio duration                 : "
    f"{audio_duration:.3f} s"
)

print(
    f"Real-Time Factor (RTF)         : "
    f"{rtf:.3f}"
)

print("\n============================================")
print(" SIH / PROJECT TARGET COMPARISON")
print("============================================")

print(
    f"Output SNR  : {output_snr:.2f} dB "
    f"| Target >= {TARGET_OUTPUT_SNR:.1f} dB "
    f"| {snr_status}"
)

print(
    f"STOI        : {stoi_score:.3f} "
    f"| Target >= {TARGET_STOI:.2f} "
    f"| {stoi_status}"
)

print(
    f"PESQ        : {pesq_score:.3f} "
    f"| Target >= {TARGET_PESQ:.2f} "
    f"| {pesq_status}"
)

print("\nNoise attenuation:")
print(
    "No fixed SIH threshold entered; measured value "
    "is reported for comparison."
)

print("\nLatency:")
print(
    "This test measures offline processing time and RTF."
)

print(
    "True microphone-to-headset latency must be measured "
    "during the final live/Raspberry Pi test."
)

print("\n============================================")

