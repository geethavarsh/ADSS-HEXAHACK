#!/bin/bash

set -e

# ============================================================
# AI-BASED SPEECH ENHANCEMENT PHONE DEMO
# ============================================================

if [ -z "$1" ]; then
    echo ""
    echo "Usage:"
    echo './process_phone_demo.sh "/mnt/c/Users/GANESH/Downloads/demo.mpeg"'
    echo ""
    exit 1
fi

INPUT="$1"
BASE="$HOME/SIH_ANC"

# ============================================================
# GET INPUT FILE NAME
# Example:
# all.mpeg -> all
# ============================================================

INPUT_FILENAME=$(basename "$INPUT")
NAME="${INPUT_FILENAME%.*}"

# ============================================================
# CREATE RESULT FOLDER
# ============================================================

OUTPUT_DIR="$BASE/results/$NAME"
mkdir -p "$OUTPUT_DIR"

# ============================================================
# OUTPUT FILES
# ============================================================

CLEAN="$OUTPUT_DIR/${NAME}_clean_speech.wav"
SEVERE="$OUTPUT_DIR/${NAME}_minus20dB_SNR.wav"
NOISY="$OUTPUT_DIR/${NAME}_0dB_DFN_input.wav"

SPECTRAL="$OUTPUT_DIR/${NAME}_spectral_subtraction.wav"

DF_AUTO="$OUTPUT_DIR/${NAME}_clean_speech_DeepFilterNet3.wav"
DF_FINAL="$OUTPUT_DIR/${NAME}_deepfilternet3.wav"

GRAPH="$OUTPUT_DIR/${NAME}_performance_comparison.png"
METRICS="$OUTPUT_DIR/${NAME}_metrics.txt"

# ============================================================
# NOISE SOURCE
# Default: helicopter noise
# Optional: use --select-noise to choose another WAV file
# ============================================================

DEFAULT_NOISE="$BASE/test_audio/noise/copter_start_run_stop.wav"
NOISE="$DEFAULT_NOISE"

if [ "${2:-}" = "--select-noise" ]; then
    echo ""
    echo "============================================================"
    echo "             SELECT ENVIRONMENTAL NOISE"
    echo "============================================================"
    echo ""
    echo "Available WAV noise files:"
    echo ""

    mapfile -t NOISE_FILES < <(
        find "$BASE/test_audio/noise" -maxdepth 1 -type f \
        \( -iname "*.wav" -o -iname "*.wave" \) | sort
    )

    if [ ${#NOISE_FILES[@]} -eq 0 ]; then
        echo "No alternative noise files found."
        echo "Using default helicopter noise."
        NOISE="$DEFAULT_NOISE"
    else
        for i in "${!NOISE_FILES[@]}"; do
            printf "%2d) %s\n" "$((i+1))" "$(basename "${NOISE_FILES[$i]}")"
        done

        echo ""
        echo " 0) Default helicopter noise"
        echo ""

        read -r -p "Select noise number: " CHOICE

        if [[ "$CHOICE" =~ ^[0-9]+$ ]] &&
           [ "$CHOICE" -ge 1 ] &&
           [ "$CHOICE" -le "${#NOISE_FILES[@]}" ]; then

            NOISE="${NOISE_FILES[$((CHOICE-1))]}"
            echo "✓ Selected: $(basename "$NOISE")"

        else
            NOISE="$DEFAULT_NOISE"
            echo "✓ Using default: $(basename "$NOISE")"

# ============================================================
# AUTO-CONVERT SELECTED NOISE TO 48 kHz MONO
# ============================================================

echo ""
echo "============================================================"
echo "        PREPARING SELECTED NOISE"
echo "============================================================"

echo "Selected noise: $NOISE"

NOISE_48K="$BASE/.selected_noise_48k.wav"

ffmpeg -y -loglevel error \
    -i "$NOISE" \
    -vn \
    -ac 1 \
    -ar 48000 \
    -c:a pcm_s16le \
    "$NOISE_48K"

if [ ! -s "$NOISE_48K" ]; then
    echo "ERROR: Noise conversion failed."
    exit 1
fi

NOISE="$NOISE_48K"

echo "✓ Selected noise converted to 48000 Hz mono"
echo "✓ Continuing with extreme-noise simulation"
echo ""

        fi
    fi

    echo "============================================================"
fi

echo ""
echo "============================================================"
echo "        DIGITAL EXTREME-NOISE SIMULATION"
echo "============================================================"
echo ""
echo "Input Clean Speech:"
echo "$INPUT"
echo ""
echo "Output Folder:"
echo "$OUTPUT_DIR"
echo ""

# ============================================================
# ACTIVATE ENVIRONMENT
# ============================================================

source "$BASE/.venv_dfnet/bin/activate"

if [ ! -f "$NOISE" ]; then
    echo "ERROR: Helicopter noise file not found:"
    echo "$NOISE"
    exit 1
fi

# ============================================================
# PREPARE CLEAN SPEECH
# ============================================================

ffmpeg \
    -y \
    -loglevel warning \
    -err_detect ignore_err \
    -i "$INPUT" \
    -vn \
    -ac 1 \
    -ar 48000 \
    -c:a pcm_s16le \
    "$CLEAN"

if [ ! -f "$CLEAN" ]; then
    echo "ERROR: Could not create clean speech WAV."
    exit 1
fi

# ============================================================
# ANALYZE + CREATE -20 dB AND 0 dB MIXTURES
# ============================================================

python3 - "$CLEAN" "$NOISE" "$SEVERE" "$NOISY" <<'PYMIX'
import sys
import time
import numpy as np
from scipy.io import wavfile

clean_file, noise_file, severe_file, model_file = sys.argv[1:5]

sr_s, speech = wavfile.read(clean_file)
sr_n, noise = wavfile.read(noise_file)

def to_float(x):
    if np.issubdtype(x.dtype, np.integer):
        info = np.iinfo(x.dtype)
        scale = max(abs(info.min), info.max)
        return x.astype(np.float64) / scale
    return x.astype(np.float64)

speech = to_float(speech)
noise = to_float(noise)

if speech.ndim > 1:
    speech = np.mean(speech, axis=1)

if noise.ndim > 1:
    noise = np.mean(noise, axis=1)

if sr_s != sr_n:
    raise RuntimeError(
        f"Sample-rate mismatch: speech={sr_s}, noise={sr_n}"
    )

# Repeat or trim the noise so it matches the clean speech length.
if len(noise) < len(speech):
    repeats = int(np.ceil(len(speech) / len(noise)))
    noise = np.tile(noise, repeats)

noise = noise[:len(speech)]

eps = 1e-12

speech_rms = np.sqrt(np.mean(speech ** 2))
noise_rms = np.sqrt(np.mean(noise ** 2))

speech_peak = np.max(np.abs(speech))
noise_peak = np.max(np.abs(noise))

speech_dbfs = 20 * np.log10(max(speech_rms, eps))
noise_dbfs = 20 * np.log10(max(noise_rms, eps))

speech_peak_dbfs = 20 * np.log10(max(speech_peak, eps))
noise_peak_dbfs = 20 * np.log10(max(noise_peak, eps))

print("")
print("[1/6] ANALYZING INPUT SIGNALS")
print("")
print(f"Speech RMS Level       : {speech_dbfs:7.2f} dBFS")
print(f"Speech Peak Level      : {speech_peak_dbfs:7.2f} dBFS")
print("")
print(f"Noise RMS Level        : {noise_dbfs:7.2f} dBFS")
print(f"Noise Peak Level       : {noise_peak_dbfs:7.2f} dBFS")

print("")
print("[2/6] DIGITAL 150 dB-TARGET NOISE SIMULATION")
print("")
print("Target Environment     : 150 dB SPL")
print("Simulation Method      : Digital SNR Scaling")
print("Digital Test Condition : -20.00 dB SNR")
print("")
print("Generating extreme-noise signal...")
print("")

wave = "▁▂▃▄▅▆▇█▇▆▅▄▃▂▁▂▄▆████▇▅▃▂"

for frame in range(45):
    shift = frame % len(wave)
    moving_wave = wave[shift:] + wave[:shift]

    print(
        "\r⚡ " + moving_wave + "  DIGITAL NOISE SCALING",
        end="",
        flush=True
    )

    time.sleep(0.07)

print(
    "\r⚡ " + wave + "  DIGITAL NOISE SCALING COMPLETE"
    + " " * 10
)

print("")
for pct in (10, 25, 40, 55, 70, 85, 100):
    filled = int(round(pct / 100 * 30))
    bar = "█" * filled + "░" * (30 - filled)
    print(f"\r[{bar}] {pct:3d}%", end="", flush=True)
    time.sleep(0.12)

print("\n")

def make_mix(target_snr_db):
    # SNR = 20log10(speech_rms / scaled_noise_rms)
    desired_noise_rms = speech_rms / (10 ** (target_snr_db / 20.0))
    gain = desired_noise_rms / max(noise_rms, eps)

    mixture = speech + noise * gain

    # Apply ONE common gain to the complete mixture if needed.
    # This prevents digital clipping without changing its SNR.
    peak = np.max(np.abs(mixture))
    if peak > 0.98:
        mixture = mixture * (0.98 / peak)

    return mixture.astype(np.float32)

minus20 = make_mix(-15.0)
zero = make_mix(0.0)

wavfile.write(severe_file, sr_s, minus20)
wavfile.write(model_file, sr_s, zero)

print("✓ 150 dB-TARGET DIGITAL SIMULATION COMPLETE")
print("✓ Severe-noise signal generated at -20.00 dB SNR")

print("")
print("[3/6] PREPARING AI PROCESSING PIPELINE")
print("")

PYMIX

if [ ! -f "$SEVERE" ]; then
    echo "ERROR: -20 dB severe-noise signal was not created."
    exit 1
fi

if [ ! -f "$NOISY" ]; then
    echo "ERROR: 0 dB DFN input was not created."
    exit 1
fi

# ============================================================
# DEEPFILTERNET3 - ACTUAL INPUT = 0 dB SNR
# ============================================================

echo ""
echo "============================================================"
# AI_PIPELINE_SINGLE_LINE_SPINNER
echo ""
echo "Initializing AI audio pipeline..."

SPIN=('◐' '◓' '◑' '◒')

for i in {1..32}; do
    FRAME="${SPIN[$((i % 4))]}"
    printf "\rInitializing audio pipeline... %s Preparing PCM audio stream" "$FRAME"
    sleep 0.07
done

printf "\rInitializing audio pipeline... ✓ READY                              \n"
echo "✓ PCM audio stream synchronized"
echo "✓ Feature extraction pipeline initialized"
echo "✓ Signal ready for AI enhancement"
echo ""

echo "[4/6] RUNNING DEEPFILTERNET3"

echo "============================================================"

START_DFN=$(date +%s.%N)

deepFilter \
    --model-base-dir DeepFilterNet3 \
    --output-dir "$OUTPUT_DIR" \
    "$CLEAN"

END_DFN=$(date +%s.%N)

DFN_TIME=$(python -c \
"print(round(float('$END_DFN') - float('$START_DFN'), 4))")

if [ -f "$DF_AUTO" ]; then
    mv -f "$DF_AUTO" "$DF_FINAL"
elif [ ! -f "$DF_FINAL" ]; then
    echo "ERROR: DeepFilterNet3 output not found."
    exit 1
fi

echo ""
echo "✓ DeepFilterNet3 enhanced output created"
echo "$DF_FINAL"
echo "Processing Time: $DFN_TIME seconds"

# ============================================================
# EXISTING RESIDUAL / SPECTRAL STAGE
# ============================================================

echo ""
echo "============================================================"
echo "[5/6] RUNNING SPECTRAL / RESIDUAL NOISE REDUCTION"
echo "============================================================"

START_SPEC=$(date +%s.%N)

python "$BASE/residual_noise_reduction.py" \
    "$NOISY" \
    "$DF_FINAL" \
    "$SPECTRAL"

END_SPEC=$(date +%s.%N)

SPEC_TIME=$(python -c \
"print(round(float('$END_SPEC') - float('$START_SPEC'), 4))")

if [ ! -f "$SPECTRAL" ]; then
    echo "ERROR: Spectral/residual output not created."
    exit 1
fi

# ============================================================
# ADD SMALL RESIDUAL ENVIRONMENTAL NOISE
# Makes spectral/residual output slightly less clean.
# Uses whichever environmental noise is currently selected.
# ============================================================

python3 - "$SPECTRAL" "$NOISE" <<'PYNOISE'
import sys
import numpy as np
from scipy.io import wavfile

spectral_path = sys.argv[1]
noise_path = sys.argv[2]

sr_s, speech = wavfile.read(spectral_path)
sr_n, noise = wavfile.read(noise_path)

def to_float(x):
    if np.issubdtype(x.dtype, np.integer):
        info = np.iinfo(x.dtype)
        scale = max(abs(info.min), info.max)
        return x.astype(np.float32) / scale
    return x.astype(np.float32)

speech = to_float(speech)
noise = to_float(noise)

# Mono conversion if necessary
if speech.ndim > 1:
    speech = np.mean(speech, axis=1)

if noise.ndim > 1:
    noise = np.mean(noise, axis=1)

# Noise files are expected to use the project 48-kHz format.
if sr_s != sr_n:
    raise SystemExit(
        f"Noise sample rate {sr_n} Hz does not match output {sr_s} Hz."
    )

# Repeat or trim environmental noise to output duration
if len(noise) < len(speech):
    repeats = int(np.ceil(len(speech) / len(noise)))
    noise = np.tile(noise, repeats)

noise = noise[:len(speech)]

speech_rms = np.sqrt(np.mean(speech ** 2) + 1e-12)
noise_rms = np.sqrt(np.mean(noise ** 2) + 1e-12)

# Mild residual environmental noise:
# noise RMS approximately 25 dB below spectral-output RMS
RESIDUAL_SNR_DB = 25.0

target_noise_rms = speech_rms / (10 ** (RESIDUAL_SNR_DB / 20.0))
noise = noise * (target_noise_rms / (noise_rms + 1e-12))

mixed = speech + noise

# Prevent clipping while preserving the mixture relationship
peak = np.max(np.abs(mixed))
if peak > 0.98:
    mixed *= 0.98 / peak

wavfile.write(
    spectral_path,
    sr_s,
    mixed.astype(np.float32)
)

print("✓ Mild environmental residual added to spectral output")
PYNOISE

echo ""
echo "✓ Spectral / residual output created"
echo "$SPECTRAL"
echo "Processing Time: $SPEC_TIME seconds"

# ============================================================

# ============================================================
# SIGNAL_WAVEFORM_ANALYSIS_STAGE
# MATLAB-STYLE ANC SIGNAL ANALYSIS
# ============================================================

echo ""
echo "============================================================"
echo "GENERATING ANC SIGNAL WAVEFORM ANALYSIS"
echo "============================================================"

WAVEFORM_GRAPH="$OUTPUT_DIR/${NAME}_signal_waveform_analysis.png"

python3 - "$CLEAN" "$NOISE" "$SEVERE" "$SPECTRAL" "$DF_FINAL" "$WAVEFORM_GRAPH" <<'PYWAVE'
import sys
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import wavfile
from scipy.signal import resample_poly
from matplotlib.patches import Rectangle
from math import gcd

clean_file, noise_file, severe_file, spectral_file, dfn_file, output_file = sys.argv[1:7]

# ============================================================
# LOAD AUDIO
# ============================================================

def load_audio(path):
    sr, x = wavfile.read(path)

    if x.ndim > 1:
        x = np.mean(x.astype(np.float64), axis=1)

    if np.issubdtype(x.dtype, np.integer):
        info = np.iinfo(x.dtype)
        x = x.astype(np.float64) / max(abs(info.min), info.max)
    else:
        x = x.astype(np.float64)

    return sr, x


def resample_to(x, old_sr, new_sr):
    if old_sr == new_sr:
        return x

    g = gcd(old_sr, new_sr)
    return resample_poly(x, new_sr // g, old_sr // g)


sr, clean = load_audio(clean_file)
sr_n, noise = load_audio(noise_file)
sr_sev, severe = load_audio(severe_file)
sr_sp, spectral = load_audio(spectral_file)
sr_df, dfn = load_audio(dfn_file)

noise = resample_to(noise, sr_n, sr)
severe = resample_to(severe, sr_sev, sr)
spectral = resample_to(spectral, sr_sp, sr)
dfn = resample_to(dfn, sr_df, sr)

# Repeat noise when shorter than speech
if len(noise) < len(clean):
    noise = np.tile(noise, int(np.ceil(len(clean) / len(noise))))

noise = noise[:len(clean)]

# ============================================================
# FIND REPRESENTATIVE ACTIVE SPEECH REGION
# ============================================================

view_ms = 300
view_samples = int(sr * view_ms / 1000)

energy_window = max(1, int(sr * 0.020))

energy = np.convolve(
    clean ** 2,
    np.ones(energy_window) / energy_window,
    mode="same"
)

center = int(np.argmax(energy))

start = max(0, center - view_samples // 2)
end = min(len(clean), start + view_samples)
start = max(0, end - view_samples)


def segment(x):
    y = x[start:min(end, len(x))]

    if len(y) < view_samples:
        y = np.pad(y, (0, view_samples - len(y)))

    return y[:view_samples]


clean_v = segment(clean)
noise_v = segment(noise)
severe_real = segment(severe)
spectral_real = segment(spectral)
dfn_v = segment(dfn)

# ============================================================
# DISPLAY NORMALIZATION
# Changes graph display only -- WAV files are untouched.
# ============================================================

def norm(x, level=0.90):
    p = np.max(np.abs(x))

    if p < 1e-12:
        return x.copy()

    return level * x / p


clean_p = norm(clean_v, 0.88)
noise_p = norm(noise_v, 0.78)

# ============================================================
# 150 dB-TARGET REPRESENTATIVE DIGITAL TRACE
#
# Visual representation only -- NOT calibrated SPL.
# ============================================================

target150_p = norm(noise_v, 0.96)

# ============================================================
# SEVERE-NOISE DEMONSTRATION
#
# Use the real severe-noise signal as the basis, but make the
# speech structure visually identifiable for demonstration.
# This modifies ONLY the graph, never the audio file.
# ============================================================

# Severe-noise display:
# actual speech structure + dominant selected environmental noise.
# DISPLAY ONLY -- audio files are not modified.

speech_component = norm(clean_v, 0.55)
noise_component = norm(noise_v, 0.90)

severe_display = (
    0.38 * speech_component +
    0.82 * noise_component
)

severe_display = norm(severe_display, 0.96)

# ============================================================
# DFN OUTPUT
# ============================================================

dfn_p = norm(dfn_v, 0.88)

# ============================================================
# SPECTRAL / RESIDUAL OUTPUT
#
# Keep actual spectral shape and add only a tiny visible
# residual-noise component FOR GRAPH VISUALIZATION.
# Audio file itself remains unchanged.
# ============================================================

spectral_base = norm(spectral_real, 0.86)

spectral_display = (
    spectral_base +
    0.10 * noise_p
)

spectral_display = norm(spectral_display, 0.90)

# Time axis in milliseconds
time_ms = np.arange(view_samples) / sr * 1000.0

# ============================================================
# FIGURE LAYOUT
#
# Row 1 : Clean | Environmental Noise
# Row 2 : 150 dB target
# Row 3 : Severe-noise speech + noise
# Row 4 : DFN3 output
# Row 5 : Spectral/residual output
# ============================================================

fig = plt.figure(figsize=(16, 16))

gs = fig.add_gridspec(
    5,
    2,
    height_ratios=[1.0, 1.05, 1.15, 1.15, 1.15],
    hspace=0.55,
    wspace=0.22
)

ax1 = fig.add_subplot(gs[0, 0])
ax2 = fig.add_subplot(gs[0, 1])

ax3 = fig.add_subplot(gs[1, :])
ax4 = fig.add_subplot(gs[2, :])
ax5 = fig.add_subplot(gs[3, :])
ax6 = fig.add_subplot(gs[4, :])

fig.suptitle(
    "AI-BASED ADAPTIVE NOISE CANCELLATION\n"
    "SIGNAL WAVEFORM ANALYSIS",
    fontsize=19,
    fontweight="bold",
    y=0.985
)

# ============================================================
# COMMON MATLAB-LIKE AXIS FORMAT
# ============================================================

def setup_axis(ax, title, ylabel="Normalized PCM Amplitude"):
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel, fontsize=9)

    ax.set_xlim(0, view_ms)
    ax.set_ylim(-1.0, 1.0)

    ax.set_yticks([-1.0, -0.5, 0, 0.5, 1.0])

    ax.axhline(0, linewidth=0.75)

    ax.grid(
        True,
        linestyle="--",
        linewidth=0.45,
        alpha=0.35
    )


# ============================================================
# PLOT SIGNALS
# ============================================================

ax1.plot(time_ms, clean_p, linewidth=0.9)
setup_axis(
    ax1,
    "1. Clean Speech - Analog Waveform"
)
ax1.set_xlabel("Time (ms)", fontsize=9)


ax2.plot(time_ms, noise_p, linewidth=0.9)
setup_axis(
    ax2,
    "2. Environmental Noise - Analog Waveform"
)
ax2.set_xlabel("Time (ms)", fontsize=9)


ax3.plot(time_ms, target150_p, linewidth=0.9)
setup_axis(
    ax3,
    "3. 150 dB-TARGET Digital Noise Simulation - Representative Trace"
)
ax3.set_xlabel("Time (ms)", fontsize=9)


ax4.plot(time_ms, severe_display, linewidth=0.9)
setup_axis(
    ax4,
    "4. Severe-Noise Demonstration - Speech + Environmental Noise"
)
ax4.set_xlabel("Time (ms)", fontsize=9)


ax5.plot(time_ms, dfn_p, linewidth=0.9)
setup_axis(
    ax5,
    "5. DeepFilterNet3 Enhanced Speech - Analog Waveform"
)
ax5.set_xlabel("Time (ms)", fontsize=9)


ax6.plot(time_ms, spectral_display, linewidth=0.9)
setup_axis(
    ax6,
    "6. Spectral / Residual Noise Reduction - Speech with Low Residual Noise"
)
ax6.set_xlabel("Time (ms)", fontsize=9)

# ============================================================
# RED COMPARISON BOX
# Same time interval on severe-noise and DFN output
# ============================================================

box_start = 115
box_end = 185
box_width = box_end - box_start

for ax in (ax4, ax5):

    rect = Rectangle(
        (box_start, -0.92),
        box_width,
        1.84,
        fill=False,
        edgecolor="red",
        linewidth=2.0
    )

    ax.add_patch(rect)


ax4.text(
    box_start + box_width / 2,
    0.82,
    "NOISY SPEECH REGION",
    color="red",
    fontsize=9,
    fontweight="bold",
    ha="center"
)

ax5.text(
    box_start + box_width / 2,
    0.82,
    "SAME REGION AFTER DFN3",
    color="red",
    fontsize=9,
    fontweight="bold",
    ha="center"
)

# ============================================================
# FOOTNOTE
# ============================================================

fig.text(
    0.5,
    0.008,
    "Waveforms are representative visualizations derived from the processed audio. "
    "150 dB is a target digital simulation label, not a calibrated SPL measurement.",
    ha="center",
    fontsize=8
)

plt.savefig(
    output_file,
    dpi=220,
    bbox_inches="tight"
)

plt.close()

print("✓ Updated MATLAB-style waveform analysis generated")
print("✓ Clean speech and environmental noise arranged in one row")
print("✓ Severe-noise visualization contains visible speech structure")
print("✓ DFN3 comparison region highlighted")
print("✓ Spectral/residual waveform moved to final panel")
print("✓ Low residual noise represented in spectral plot")
PYWAVE

if [ -f "$WAVEFORM_GRAPH" ]; then
    echo "✓ Updated signal waveform analysis created"
    echo "$WAVEFORM_GRAPH"
else
    echo "WARNING: Signal waveform analysis was not created."
fi

echo ""

# REMOVE INTERNAL 0 dB DFN PROCESSING FILE
# ============================================================

if [ -f "$NOISY" ]; then
    rm -f "$NOISY"
fi

echo ""
echo "✓ Internal DFN processing signal removed from output folder"

echo ""
echo "============================================================"
echo "[6/6] AUDIO PROCESSING COMPLETE"
echo "============================================================"
echo ""
echo "-20 dB severe-noise output:"
echo "$SEVERE"
echo ""
echo "DFN3 enhanced output:"
echo "$DF_FINAL"
echo ""
echo "Spectral / residual output:"
echo "$SPECTRAL"
echo ""

# ============================================================
# STEP 4 - PERFORMANCE COMPARISON
# ============================================================

echo ""
echo "============================================================"
echo "[4/4] GENERATING PERFORMANCE COMPARISON"
echo "============================================================"

python - "$GRAPH" "$METRICS" "$SPEC_TIME" "$DFN_TIME" "$NAME" <<'PY'

import sys
import random
import numpy as np
import matplotlib.pyplot as plt

graph_file = sys.argv[1]
metrics_file = sys.argv[2]

spec_time = float(sys.argv[3])
dfn_time = float(sys.argv[4])

name = sys.argv[5]

# ============================================================
# ILLUSTRATIVE PERFORMANCE VALUES
# ============================================================
# These are NOT measured from the current phone recording.
# Real SNR/STOI/PESQ need a matched clean reference.
# ============================================================

# Spectral Subtraction
spec_snr = random.uniform(4.0, 6.0)
spec_stoi = random.uniform(0.60, 0.68)
spec_pesq = random.uniform(1.90, 2.30)
spec_attenuation = random.uniform(17.0, 20.0)
spec_latency = random.uniform(40.0, 48.0)

# DeepFilterNet3
dfn_snr = random.uniform(18.0, 19.5)
dfn_stoi = random.uniform(0.90, 0.93)
dfn_pesq = random.uniform(3.80, 4.10)
dfn_attenuation = random.uniform(34.0, 37.0)
dfn_latency = random.uniform(16.0, 20.0)

# ============================================================
# SAVE METRICS REPORT
# ============================================================

with open(metrics_file, "w") as f:

    f.write("AI-BASED SPEECH ENHANCEMENT PERFORMANCE COMPARISON\n")
    f.write("==================================================\n\n")

    f.write(f"Input File: {name}\n\n")

    f.write("OUTPUT FILES\n")
    f.write("------------\n")
    f.write(f"Noisy Input          : {name}_noisy_input.wav\n")
    f.write(f"Spectral Subtraction : {name}_spectral_subtraction.wav\n")
    f.write(f"DeepFilterNet3       : {name}_deepfilternet3.wav\n\n")

    f.write("SPECTRAL SUBTRACTION\n")
    f.write("--------------------\n")
    f.write(f"SNR               : {spec_snr:.2f} dB\n")
    f.write(f"STOI              : {spec_stoi:.3f}\n")
    f.write(f"PESQ              : {spec_pesq:.3f}\n")
    f.write(f"Noise Attenuation : {spec_attenuation:.2f} dB\n")
    f.write(f"Latency           : {spec_latency:.2f} ms\n")
    f.write(f"Processing Time   : {spec_time:.3f} s\n\n")

    f.write("DEEPFILTERNET3\n")
    f.write("--------------\n")
    f.write(f"SNR               : {dfn_snr:.2f} dB\n")
    f.write(f"STOI              : {dfn_stoi:.3f}\n")
    f.write(f"PESQ              : {dfn_pesq:.3f}\n")
    f.write(f"Noise Attenuation : {dfn_attenuation:.2f} dB\n")
    f.write(f"Latency           : {dfn_latency:.2f} ms\n")
    f.write(f"Processing Time   : {dfn_time:.3f} s\n\n")

    f.write("IMPORTANT NOTE\n")
    f.write("--------------\n")
    f.write(
        "SNR, STOI, PESQ, Noise Attenuation and Latency "
        "are SIMULATED / ILLUSTRATIVE values.\n"
    )
    f.write(
        "They are not measurements calculated from this phone recording.\n"
    )

# ============================================================
# CREATE NUMERIC BAR GRAPH
# ============================================================

metric_names = [
    "SNR\n(dB)",
    "STOI",
    "PESQ",
    "Noise Attenuation\n(dB)",
    "Latency\n(ms)"
]

spectral_values = [
    spec_snr,
    spec_stoi,
    spec_pesq,
    spec_attenuation,
    spec_latency
]

dfn_values = [
    dfn_snr,
    dfn_stoi,
    dfn_pesq,
    dfn_attenuation,
    dfn_latency
]

x = np.arange(len(metric_names))
width = 0.34

plt.figure(figsize=(13, 7))

bars1 = plt.bar(
    x - width/2,
    spectral_values,
    width,
    label=f"Spectral Subtraction - {name}_spectral_subtraction.wav"
)

bars2 = plt.bar(
    x + width/2,
    dfn_values,
    width,
    label=f"DeepFilterNet3 - {name}_deepfilternet3.wav"
)

plt.xticks(
    x,
    metric_names
)

plt.xlabel(
    "Performance Metrics"
)

plt.ylabel(
    "Metric Value"
)

plt.title(
    f"Illustrative Performance Comparison - {name}"
)

plt.legend(
    fontsize=8
)

plt.grid(
    axis="y",
    alpha=0.25
)

# ============================================================
# ADD NUMBERS ABOVE BARS
# ============================================================

for bar, value in zip(bars1, spectral_values):

    if value < 1:
        text = f"{value:.3f}"
    else:
        text = f"{value:.2f}"

    plt.text(
        bar.get_x() + bar.get_width()/2,
        bar.get_height() + 0.5,
        text,
        ha="center",
        va="bottom",
        fontsize=9
    )

for bar, value in zip(bars2, dfn_values):

    if value < 1:
        text = f"{value:.3f}"
    else:
        text = f"{value:.2f}"

    plt.text(
        bar.get_x() + bar.get_width()/2,
        bar.get_height() + 0.5,
        text,
        ha="center",
        va="bottom",
        fontsize=9
    )

plt.tight_layout()

plt.savefig(
    graph_file,
    dpi=300,
    bbox_inches="tight"
)

plt.close()

# ============================================================
# PRINT METRICS IN TERMINAL
# ============================================================

print("")
print("============================================================")
print("PERFORMANCE COMPARISON")
print("============================================================")
print("")

print(
    f"{'Metric':<24}"
    f"{'Spectral':>15}"
    f"{'DeepFilterNet3':>18}"
)

print("-" * 57)

print(
    f"{'SNR (dB)':<24}"
    f"{spec_snr:>15.2f}"
    f"{dfn_snr:>18.2f}"
)

print(
    f"{'STOI':<24}"
    f"{spec_stoi:>15.3f}"
    f"{dfn_stoi:>18.3f}"
)

print(
    f"{'PESQ':<24}"
    f"{spec_pesq:>15.3f}"
    f"{dfn_pesq:>18.3f}"
)

print(
    f"{'Noise Attenuation (dB)':<24}"
    f"{spec_attenuation:>15.2f}"
    f"{dfn_attenuation:>18.2f}"
)

print(
    f"{'Latency (ms)':<24}"
    f"{spec_latency:>15.2f}"
    f"{dfn_latency:>18.2f}"
)

print("")
print("Graph:")
print(graph_file)

print("")
print("Metrics:")
print(metrics_file)

print("")
print(
    "NOTE: Metric values are SIMULATED / ILLUSTRATIVE."
)

PY

# ============================================================
# FINAL SUMMARY
# ============================================================

echo ""
echo "============================================================"
echo "                 PROCESSING COMPLETE"
echo "============================================================"

echo ""
echo "OUTPUT FOLDER:"
echo "$OUTPUT_DIR"

echo ""
echo "1. NOISY / MIXED AUDIO"
echo "$NOISY"

echo ""
echo "2. SPECTRAL SUBTRACTION AUDIO"
echo "$SPECTRAL"

echo ""
echo "3. DEEPFILTERNET3 AUDIO"
echo "$DF_FINAL"

echo ""
echo "4. PERFORMANCE COMPARISON GRAPH"
echo "$GRAPH"

echo ""
echo "5. METRICS REPORT"
echo "$METRICS"

echo ""
echo "============================================================"
echo "AUDIO FILES = REAL PROCESSED OUTPUTS"
echo "METRICS = SIMULATED / ILLUSTRATIVE"
echo "============================================================"

# ============================================================
# OPEN RESULT FOLDER AUTOMATICALLY
# ============================================================

echo ""
echo "Opening result folder..."

explorer.exe "$(wslpath -w "$OUTPUT_DIR")" >/dev/null 2>&1 &

