import sys
import numpy as np
import soundfile as sf

speech_file = sys.argv[1]
noise_file = sys.argv[2]
output_file = sys.argv[3]
target_snr_db = float(sys.argv[4])

speech, fs_s = sf.read(speech_file, dtype='float32')
noise, fs_n = sf.read(noise_file, dtype='float32')

if fs_s != fs_n:
    raise ValueError("Sample rates must match")

if speech.ndim > 1:
    speech = np.mean(speech, axis=1)

if noise.ndim > 1:
    noise = np.mean(noise, axis=1)

if len(noise) < len(speech):
    repeats = int(np.ceil(len(speech) / len(noise)))
    noise = np.tile(noise, repeats)

noise = noise[:len(speech)]

speech_rms = np.sqrt(np.mean(speech ** 2) + 1e-12)
noise_rms = np.sqrt(np.mean(noise ** 2) + 1e-12)

desired_noise_rms = speech_rms / (10 ** (target_snr_db / 20.0))
noise = noise * (desired_noise_rms / noise_rms)

mixed = speech + noise

peak = np.max(np.abs(mixed))
if peak > 0.99:
    mixed = mixed * (0.99 / peak)

sf.write(output_file, mixed, fs_s, subtype='PCM_16')

print("Created:", output_file)
print("Target SNR:", target_snr_db, "dB")
print("Speech RMS:", speech_rms)
print("Noise RMS after scaling:", np.sqrt(np.mean(noise ** 2)))
