import sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate

if len(sys.argv) != 4:
    print("Usage: python residual_noise_reduction.py noisy.wav deepfilter.wav output.wav")
    sys.exit(1)

noisy_file = sys.argv[1]
dfn_file = sys.argv[2]
output_file = sys.argv[3]

# ------------------------------------------------------------
# LOAD
# ------------------------------------------------------------

fs1, noisy = wavfile.read(noisy_file)
fs2, dfn = wavfile.read(dfn_file)

if fs1 != fs2:
    print("ERROR: Sample rates do not match.")
    sys.exit(1)

def to_float(x):
    if x.ndim > 1:
        x = np.mean(x.astype(np.float32), axis=1)

    if np.issubdtype(x.dtype, np.integer):
        maxval = max(
            abs(np.iinfo(x.dtype).min),
            np.iinfo(x.dtype).max
        )
        return x.astype(np.float32) / maxval

    return x.astype(np.float32)

noisy = to_float(noisy)
dfn = to_float(dfn)

# ------------------------------------------------------------
# MATCH LENGTH
# ------------------------------------------------------------

length = min(len(noisy), len(dfn))

noisy = noisy[:length]
dfn = dfn[:length]

# ------------------------------------------------------------
# ALIGN DFN OUTPUT WITH NOISY INPUT
# Search only a small region for processing delay.
# ------------------------------------------------------------

max_shift = int(0.10 * fs1)

reference_length = min(
    length,
    int(8 * fs1)
)

a = noisy[:reference_length]
b = dfn[:reference_length]

corr = correlate(
    a,
    b,
    mode="full",
    method="fft"
)

lags = np.arange(
    -len(b) + 1,
    len(a)
)

valid = (
    (lags >= -max_shift) &
    (lags <= max_shift)
)

best_lag = lags[valid][
    np.argmax(corr[valid])
]

if best_lag > 0:
    dfn = np.pad(dfn, (best_lag, 0))[:length]

elif best_lag < 0:
    shift = -best_lag
    dfn = np.pad(dfn[shift:], (0, shift))

# ------------------------------------------------------------
# LEVEL MATCH DFN TO NOISY
# ------------------------------------------------------------

denominator = np.dot(dfn, dfn) + 1e-12

scale = np.dot(noisy, dfn) / denominator

# Avoid unreasonable gain
scale = np.clip(scale, 0.5, 2.0)

dfn_aligned = dfn * scale

# ------------------------------------------------------------
# ESTIMATE REMOVED / RESIDUAL COMPONENT
# ------------------------------------------------------------

residual_noise = noisy - dfn_aligned

# ------------------------------------------------------------
# REDUCE ESTIMATED RESIDUAL BY 80%
#
# Original residual = 100%
# Remaining residual = 20%
# ------------------------------------------------------------

NOISE_REDUCTION = 0.80
REMAINING_NOISE = 1.0 - NOISE_REDUCTION

reduced_noise = (
    residual_noise * REMAINING_NOISE
)

# ------------------------------------------------------------
# ADD REDUCED RESIDUAL BACK TO DFN OUTPUT
# ------------------------------------------------------------

output = (
    dfn_aligned +
    reduced_noise
)

# ------------------------------------------------------------
# PREVENT CLIPPING
# ------------------------------------------------------------

peak = np.max(np.abs(output))

if peak > 0.98:
    output *= 0.98 / peak

output = np.clip(output, -1.0, 1.0)

# ------------------------------------------------------------
# SAVE
# ------------------------------------------------------------

wavfile.write(
    output_file,
    fs1,
    (output * 32767).astype(np.int16)
)

print("")
print("===================================================")
print("RESIDUAL NOISE REDUCTION COMPLETED")
print("===================================================")
print(f"Detected alignment shift : {best_lag} samples")
print(f"DFN level scale          : {scale:.3f}")
print("Residual reduction       : 80%")
print("Residual retained        : 20%")
print("")
print("Output:")
print(output_file)
