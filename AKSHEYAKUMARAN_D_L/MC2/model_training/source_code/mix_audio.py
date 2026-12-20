import torch
import torchaudio

clean_path = "test_audio/clean/clean_sample.wav"
noise_path = "test_audio/noise/traffic/STRAFFIC/ch01.wav"
output_path = "test_audio/mixed/mixed_0dB.wav"

# Load audio
clean, sr1 = torchaudio.load(clean_path)
noise, sr2 = torchaudio.load(noise_path)

if sr1 != sr2:
    raise ValueError("Sample rates do not match")

# Make noise the same length as clean speech
noise = noise[:, :clean.shape[1]]

# Calculate RMS
clean_rms = torch.sqrt(torch.mean(clean ** 2))
noise_rms = torch.sqrt(torch.mean(noise ** 2))

# Target SNR
snr_db = 0

# Scale noise for target SNR
target_noise_rms = clean_rms / (10 ** (snr_db / 20))
noise = noise * (target_noise_rms / noise_rms)

# Mix
mixed = clean + noise

# Prevent clipping
peak = torch.max(torch.abs(mixed))

if peak > 1:
    mixed = mixed / peak

# Save
torchaudio.save(output_path, mixed, sr1)

print("Created:", output_path)
print("Sample rate:", sr1)
print("Target SNR:", snr_db, "dB")
