import torch
import torchaudio

clean_path = "test_audio/mixed/demo_clean_reference.wav"
noisy_path = "test_audio/mixed/demo_copter_20s_correct.wav"
enhanced_path = "output_finetuned/demo_copter_20s_correct_copter_finetune.wav"

clean, _ = torchaudio.load(clean_path)
noisy, _ = torchaudio.load(noisy_path)
enhanced, _ = torchaudio.load(enhanced_path)

length = min(clean.shape[1], noisy.shape[1], enhanced.shape[1])

clean = clean[:, :length]
noisy = noisy[:, :length]
enhanced = enhanced[:, :length]

def calculate_snr(reference, test):
    error = reference - test
    signal_power = torch.mean(reference ** 2)
    error_power = torch.mean(error ** 2)
    return 10 * torch.log10(signal_power / error_power)

input_snr = calculate_snr(clean, noisy)
output_snr = calculate_snr(clean, enhanced)

print(f"Input SNR: {input_snr.item():.2f} dB")
print(f"Output SNR: {output_snr.item():.2f} dB")
print(f"SNR Improvement: {(output_snr-input_snr).item():.2f} dB")
