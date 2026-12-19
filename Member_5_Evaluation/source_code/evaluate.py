import torch
import torchaudio

clean_path = "test_audio/clean/clean_sample.wav"
noisy_path = "test_audio/mixed/mixed_0dB.wav"
enhanced_path = "output_audio/mixed_0dB_DeepFilterNet3.wav"

clean, sr1 = torchaudio.load(clean_path)
noisy, sr2 = torchaudio.load(noisy_path)
enhanced, sr3 = torchaudio.load(enhanced_path)

# Use same length for all signals
length = min(clean.shape[1], noisy.shape[1], enhanced.shape[1])

clean = clean[:, :length]
noisy = noisy[:, :length]
enhanced = enhanced[:, :length]

def calculate_snr(reference, test):
    noise = reference - test

    signal_power = torch.mean(reference ** 2)
    noise_power = torch.mean(noise ** 2)

    return 10 * torch.log10(signal_power / noise_power)

input_snr = calculate_snr(clean, noisy)
output_snr = calculate_snr(clean, enhanced)

print(f"Input SNR: {input_snr.item():.2f} dB")
print(f"Output SNR: {output_snr.item():.2f} dB")
print(f"SNR Improvement: {(output_snr-input_snr).item():.2f} dB")
