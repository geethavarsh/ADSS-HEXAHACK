import torch
import torchaudio

clean_path = "rescue_data/Task_ASR/audio_files/clean/TEval_2015_day2_212.wav"
noisy_path = "unseen_test/chopper_noisy_unseen.wav"

pretrained_path = (
    "unseen_test/pretrained_output/"
    "chopper_noisy_unseen_DeepFilterNet3.wav"
)

finetuned_path = (
    "unseen_test/finetuned_output/"
    "chopper_noisy_unseen_copter_finetune.wav"
)

clean, sr_clean = torchaudio.load(clean_path)
noisy, sr_noisy = torchaudio.load(noisy_path)
pretrained, sr_pre = torchaudio.load(pretrained_path)
finetuned, sr_fine = torchaudio.load(finetuned_path)

# Convert everything to mono
clean = clean.mean(dim=0, keepdim=True)
noisy = noisy.mean(dim=0, keepdim=True)
pretrained = pretrained.mean(dim=0, keepdim=True)
finetuned = finetuned.mean(dim=0, keepdim=True)

# DeepFilterNet output is 48 kHz
target_sr = sr_pre

if sr_clean != target_sr:
    clean = torchaudio.functional.resample(clean, sr_clean, target_sr)

if sr_noisy != target_sr:
    noisy = torchaudio.functional.resample(noisy, sr_noisy, target_sr)

if sr_fine != target_sr:
    finetuned = torchaudio.functional.resample(
        finetuned, sr_fine, target_sr
    )

# Match lengths
length = min(
    clean.shape[1],
    noisy.shape[1],
    pretrained.shape[1],
    finetuned.shape[1]
)

clean = clean[:, :length]
noisy = noisy[:, :length]
pretrained = pretrained[:, :length]
finetuned = finetuned[:, :length]

def snr(reference, test):
    signal = torch.mean(reference ** 2)
    error = torch.mean((reference - test) ** 2)

    return 10 * torch.log10(signal / (error + 1e-12))

input_snr = snr(clean, noisy)
pretrained_snr = snr(clean, pretrained)
finetuned_snr = snr(clean, finetuned)

print("\n===== UNSEEN CHOPPER TEST =====")

print(f"Input noisy SNR:        {input_snr.item():.2f} dB")
print(f"Pretrained output SNR:  {pretrained_snr.item():.2f} dB")
print(f"Fine-tuned output SNR:  {finetuned_snr.item():.2f} dB")

print("\n===== IMPROVEMENT =====")

print(
    f"Pretrained improvement: "
    f"{(pretrained_snr-input_snr).item():.2f} dB"
)

print(
    f"Fine-tuned improvement: "
    f"{(finetuned_snr-input_snr).item():.2f} dB"
)

print(
    f"Fine-tuned vs pretrained: "
    f"{(finetuned_snr-pretrained_snr).item():+.2f} dB"
)
