import torch
import torchaudio

clean_path = "test_audio/clean/clean_sample.wav"
noise_path = "test_audio/noise/copter_48k.wav"
output_path = "test_audio/mixed/mixed_copter_0dB.wav"

clean, sr1 = torchaudio.load(clean_path)
noise, sr2 = torchaudio.load(noise_path)

if sr1 != sr2:
    raise ValueError("Sample rates do not match")

# Repeat copter noise until it is long enough
repeat_count = (clean.shape[1] // noise.shape[1]) + 1
noise = noise.repeat(1, repeat_count)

# Trim to same length as clean speech
noise = noise[:, :clean.shape[1]]

# Calculate RMS values
clean_rms = torch.sqrt(torch.mean(clean ** 2))
noise_rms = torch.sqrt(torch.mean(noise ** 2))

# Mix at 0 dB SNR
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
