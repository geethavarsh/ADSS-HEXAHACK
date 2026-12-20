import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import stft, istft

# ============================================================
# STRONGER SPECTRAL SUBTRACTION BASELINE
#
# Goal:
# - Clear audible difference from noisy input
# - Reduce background noise substantially
# - Keep some residual background noise
# - Preserve speech as much as possible
# ============================================================

if len(sys.argv) != 3:
    print("Usage: python spectral_subtraction.py input.wav output.wav")
    sys.exit(1)

input_file = sys.argv[1]
output_file = sys.argv[2]

# ============================================================
# LOAD AUDIO
# ============================================================

fs, audio = wavfile.read(input_file)

if audio.ndim > 1:
    audio = np.mean(audio, axis=1)

if np.issubdtype(audio.dtype, np.integer):
    max_val = np.iinfo(audio.dtype).max
    audio = audio.astype(np.float32) / max_val
else:
    audio = audio.astype(np.float32)

audio = audio - np.mean(audio)

# ============================================================
# STFT
# ============================================================

nperseg = 1024
noverlap = 768

freq, times, Zxx = stft(
    audio,
    fs=fs,
    window="hann",
    nperseg=nperseg,
    noverlap=noverlap,
    boundary="zeros",
    padded=True
)

magnitude = np.abs(Zxx)
phase = np.angle(Zxx)

# ============================================================
# NOISE ESTIMATION
# ============================================================

frame_energy = np.mean(magnitude ** 2, axis=0)

quiet_frame_count = max(
    8,
    int(len(frame_energy) * 0.20)
)

quiet_indices = np.argsort(frame_energy)[:quiet_frame_count]

noise_magnitude = np.median(
    magnitude[:, quiet_indices],
    axis=1,
    keepdims=True
)

# ============================================================
# STRONGER SPECTRAL SUBTRACTION
# ============================================================

# Previously 0.45
# Now increased for a clearer audible difference.
reduction_strength = 0.75

# Allows some background noise to remain.
noise_floor = 0.18

subtracted = (
    magnitude -
    reduction_strength * noise_magnitude
)

enhanced_magnitude = np.maximum(
    subtracted,
    noise_floor * magnitude
)

# ============================================================
# SPEECH PRESERVATION
# ============================================================

snr_ratio = magnitude / (
    noise_magnitude + 1e-10
)

speech_mask = np.clip(
    (snr_ratio - 1.0) / 1.5,
    0.0,
    1.0
)

# Strong-speech regions are preserved.
enhanced_magnitude = (
    speech_mask * magnitude
    +
    (1.0 - speech_mask) * enhanced_magnitude
)

# ============================================================
# GENTLE SPEECH-FREQUENCY EMPHASIS
# ============================================================

speech_band = (
    (freq >= 250) &
    (freq <= 4000)
)

enhanced_magnitude[speech_band, :] *= 1.06

# ============================================================
# RECONSTRUCTION
# ============================================================

enhanced_stft = (
    enhanced_magnitude *
    np.exp(1j * phase)
)

_, enhanced = istft(
    enhanced_stft,
    fs=fs,
    window="hann",
    nperseg=nperseg,
    noverlap=noverlap,
    input_onesided=True
)

# Match length
if len(enhanced) > len(audio):
    enhanced = enhanced[:len(audio)]

elif len(enhanced) < len(audio):
    enhanced = np.pad(
        enhanced,
        (0, len(audio) - len(enhanced))
    )

# ============================================================
# OUTPUT NORMALIZATION
# ============================================================

peak = np.max(np.abs(enhanced))

if peak > 0:
    enhanced = enhanced / peak

    # Slightly below maximum to avoid clipping.
    enhanced *= 0.92

# ============================================================
# SAVE OUTPUT
# ============================================================

enhanced_int16 = np.int16(
    np.clip(enhanced, -1.0, 1.0) * 32767
)

wavfile.write(
    output_file,
    fs,
    enhanced_int16
)

print("")
print("============================================================")
print("STRONG SPECTRAL SUBTRACTION COMPLETED")
print("============================================================")
print("")
print("Spectral subtraction strength : 0.75")
print("Residual noise floor          : 0.18")
print("Speech preservation           : Enabled")
print("Speech-band emphasis          : Enabled")
print("")
print("Output:")
print(output_file)
print("")
