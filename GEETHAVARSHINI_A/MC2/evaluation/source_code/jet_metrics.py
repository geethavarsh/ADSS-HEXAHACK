import numpy as np
import soundfile as sf
from pystoi import stoi
from pesq import pesq
from scipy.signal import resample_poly

clean_path = "test_audio/mixed/jet_clean_reference.wav"
noisy_path = "test_audio/mixed/jet_noisy_0db.wav"
enh_path = "output_audio/jet_noisy_0db_DeepFilterNet3.wav"

clean, sr = sf.read(clean_path)
noisy, sr2 = sf.read(noisy_path)
enh, sr3 = sf.read(enh_path)

if clean.ndim > 1:
    clean = clean.mean(axis=1)
if noisy.ndim > 1:
    noisy = noisy.mean(axis=1)
if enh.ndim > 1:
    enh = enh.mean(axis=1)

N = min(len(clean), len(noisy), len(enh))
clean = clean[:N]
noisy = noisy[:N]
enh = enh[:N]

def snr(ref, est):
    error = est - ref
    return 10 * np.log10(
        (np.sum(ref ** 2) + 1e-12) /
        (np.sum(error ** 2) + 1e-12)
    )

def si_sdr(ref, est):
    ref_energy = np.sum(ref ** 2) + 1e-12
    scale = np.sum(est * ref) / ref_energy

    target = scale * ref
    noise = est - target

    return 10 * np.log10(
        (np.sum(target ** 2) + 1e-12) /
        (np.sum(noise ** 2) + 1e-12)
    )

input_snr = snr(clean, noisy)
output_snr = snr(clean, enh)

input_sisdr = si_sdr(clean, noisy)
output_sisdr = si_sdr(clean, enh)

# Resample to 16 kHz for STOI/PESQ
clean16 = resample_poly(clean, 1, 3)
noisy16 = resample_poly(noisy, 1, 3)
enh16 = resample_poly(enh, 1, 3)

input_stoi = stoi(clean16, noisy16, 16000, extended=False)
output_stoi = stoi(clean16, enh16, 16000, extended=False)

input_pesq = pesq(16000, clean16, noisy16, 'wb')
output_pesq = pesq(16000, clean16, enh16, 'wb')

print()
print("==============================================")
print("      JET / AIRCRAFT NOISE TEST RESULTS")
print("==============================================")
print()
print(f"{'Metric':<15}{'Noisy':>12}{'Enhanced':>15}")
print("-" * 42)
print(f"{'SNR (dB)':<15}{input_snr:>12.2f}{output_snr:>15.2f}")
print(f"{'SI-SDR (dB)':<15}{input_sisdr:>12.2f}{output_sisdr:>15.2f}")
print(f"{'STOI':<15}{input_stoi:>12.3f}{output_stoi:>15.3f}")
print(f"{'PESQ':<15}{input_pesq:>12.3f}{output_pesq:>15.3f}")
print()
print(f"SNR Improvement : {output_snr-input_snr:+.2f} dB")
print(f"STOI Improvement: {output_stoi-input_stoi:+.3f}")
print(f"PESQ Improvement: {output_pesq-input_pesq:+.3f}")
print("==============================================")
