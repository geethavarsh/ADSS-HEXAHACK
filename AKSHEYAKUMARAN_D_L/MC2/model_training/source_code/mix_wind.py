import torch
import torchaudio

clean_path = "test_audio/clean/clean_sample.wav"
noise_path = "test_audio/noise/wind_strong_48k.wav"
output_path = "test_audio/mixed/mixed_wind_0dB.wav"

clean, sr1 = torchaudio.load(clean_path)
noise, sr2 = torchaudio.load(noise_path)

if sr1 != sr2:
    raise ValueError("Sample rates do not match")

# Repeat wind noise until it covers the clean speech
repeat_count = (clean.shape[1] // noise.shape[1]) + 1
noise = noise.repeat(1, repeat_count)

# Trim to same length
noise = noise[:, :clean.shape[1]]

# RMS calculation
clean_rms = torch.sqrt(torch.mean(clean ** 2))
noise_rms = torch.sqrt(torch.mean(noise ** 2))

# 0 dB SNR
snr_db = 0
target_noise_rms = clean_rms / (10 ** (snr_db / 20))
noise = noise * (target_noise_rms / noise_rms)

mixed = clean + noise

# Prevent clipping
peak = torch.max(torch.abs(mixed))
if peak > 1:
    mixed = mixed / peak

torchaudio.save(output_path, mixed, sr1)

print("Created:", output_path)
print("Sample rate:", sr1)
print("Target SNR:", snr_db, "dB")
