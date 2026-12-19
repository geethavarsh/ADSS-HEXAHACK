import csv
import math
import random
from pathlib import Path

import numpy as np
import torch
import torchaudio

from pystoi import stoi
from pesq import pesq
from df.enhance import init_df, enhance

ROOT = Path("/home/ganesh/SIH_ANC/anc_v2")
DATA = ROOT / "datasets"
OUT = ROOT / "results" / "pretrained_baseline_paired"
AUDIO_OUT = OUT / "audio"

OUT.mkdir(parents=True, exist_ok=True)
AUDIO_OUT.mkdir(parents=True, exist_ok=True)

TARGET_SR = 48000
METRIC_SR = 16000

SNR_LEVELS = [-10, -5, 0, 5, 10, 15, 20]

PAIRS_PER_GROUP = 10

SEED = 26052
random.seed(SEED)
torch.manual_seed(SEED)

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def load_mono(path):
    wav, sr = torchaudio.load(path)

    if wav.shape[0] > 1:
        wav = wav.mean(dim=0, keepdim=True)

    if sr != TARGET_SR:
        wav = torchaudio.functional.resample(
            wav, sr, TARGET_SR
        )

    return wav.float()

def rms(x):
    return torch.sqrt(torch.mean(x ** 2) + 1e-12)

def make_min_duration(x, min_len):
    if x.shape[1] >= min_len:
        return x

    reps = math.ceil(min_len / x.shape[1])
    return x.repeat(1, reps)[:, :min_len]

def match_noise_length(noise, length):
    if noise.shape[1] < length:
        reps = math.ceil(length / noise.shape[1])
        noise = noise.repeat(1, reps)

    if noise.shape[1] > length:
        start = random.randint(0, noise.shape[1] - length)
        noise = noise[:, start:start + length]

    return noise[:, :length]

def mix_at_snr(clean, noise, snr_db):
    noise = match_noise_length(noise, clean.shape[1])

    desired_noise_rms = rms(clean) / (10 ** (snr_db / 20.0))

    noise_scaled = noise * (
        desired_noise_rms / (rms(noise) + 1e-12)
    )

    noisy = clean + noise_scaled

    peak = noisy.abs().max()

    if peak > 0.99:
        scale = 0.99 / peak
        clean = clean * scale
        noise_scaled = noise_scaled * scale
        noisy = noisy * scale

    return clean, noise_scaled, noisy

def align(a, b):
    n = min(a.shape[-1], b.shape[-1])
    return a[..., :n], b[..., :n]

def calculate_snr(clean, test):
    clean, test = align(clean, test)
    error = test - clean

    return 10 * torch.log10(
        torch.sum(clean ** 2) /
        (torch.sum(error ** 2) + 1e-12)
    ).item()

def calculate_sisdr(clean, estimated):
    clean, estimated = align(clean, estimated)

    clean = clean.flatten()
    estimated = estimated.flatten()

    clean = clean - clean.mean()
    estimated = estimated - estimated.mean()

    scale = torch.dot(estimated, clean) / (
        torch.dot(clean, clean) + 1e-12
    )

    target = scale * clean
    residual = estimated - target

    return 10 * torch.log10(
        torch.sum(target ** 2) /
        (torch.sum(residual ** 2) + 1e-12)
    ).item()

def to_16k(x):
    return torchaudio.functional.resample(
        x, TARGET_SR, METRIC_SR
    )

def perceptual_metrics(clean, test):
    clean, test = align(clean, test)

    clean16 = to_16k(clean)
    test16 = to_16k(test)

    n = min(clean16.shape[-1], test16.shape[-1])

    c = clean16[0, :n].cpu().numpy()
    t = test16[0, :n].cpu().numpy()

    c = np.clip(c, -1.0, 1.0)
    t = np.clip(t, -1.0, 1.0)

    try:
        stoi_score = float(
            stoi(c, t, METRIC_SR, extended=False)
        )
    except Exception:
        stoi_score = float("nan")

    try:
        pesq_score = float(
            pesq(METRIC_SR, c, t, "wb")
        )
    except Exception:
        pesq_score = float("nan")

    return stoi_score, pesq_score

speech_rows = read_csv(DATA / "speech_test.csv")
noise_rows = read_csv(DATA / "noise_test.csv")

groups = {
    "stationary": [],
    "nonstationary": [],
    "impulsive": []
}

for row in noise_rows:
    g = row["acoustic_group"]
    if g in groups:
        groups[g].append(row)

print("Test speech:", len(speech_rows))

for g in groups:
    print(g, len(groups[g]))

print("\nLoading DeepFilterNet3...")

model, df_state, suffix = init_df()

print("Loaded:", suffix)

results = []
case_id = 0

for group_name in [
    "stationary",
    "nonstationary",
    "impulsive"
]:

    print(f"\n=== {group_name.upper()} ===")

    for pair_id in range(1, PAIRS_PER_GROUP + 1):

        speech_row = random.choice(speech_rows)
        noise_row = random.choice(groups[group_name])

        clean = load_mono(speech_row["filepath"])
        noise = load_mono(noise_row["filepath"])

        # Ensure benchmark samples are at least 5 seconds
        clean = make_min_duration(
            clean,
            TARGET_SR * 5
        )

        # Cap at 8 seconds
        clean = clean[:, :TARGET_SR * 8]

        for input_snr in SNR_LEVELS:

            case_id += 1

            clean_scaled, noise_scaled, noisy = mix_at_snr(
                clean.clone(),
                noise.clone(),
                input_snr
            )

            with torch.no_grad():
                enhanced = enhance(
                    model,
                    df_state,
                    noisy
                )

            enhanced = enhanced.cpu()
            clean_scaled = clean_scaled.cpu()
            noisy = noisy.cpu()

            clean_eval, enhanced_eval = align(
                clean_scaled,
                enhanced
            )

            clean_noisy, noisy_eval = align(
                clean_scaled,
                noisy
            )

            noisy_snr = calculate_snr(
                clean_noisy,
                noisy_eval
            )

            output_snr = calculate_snr(
                clean_eval,
                enhanced_eval
            )

            noisy_sisdr = calculate_sisdr(
                clean_noisy,
                noisy_eval
            )

            output_sisdr = calculate_sisdr(
                clean_eval,
                enhanced_eval
            )

            noisy_stoi, noisy_pesq = perceptual_metrics(
                clean_noisy,
                noisy_eval
            )

            output_stoi, output_pesq = perceptual_metrics(
                clean_eval,
                enhanced_eval
            )

            result = {
                "case": case_id,
                "pair_id": pair_id,
                "group": group_name,
                "input_snr_target": input_snr,
                "noise_source": noise_row["source"],
                "noise_label": noise_row["label"],
                "speech_file": speech_row["filepath"],
                "noise_file": noise_row["filepath"],

                "noisy_snr": noisy_snr,
                "output_snr": output_snr,
                "delta_snr": output_snr - noisy_snr,

                "noisy_stoi": noisy_stoi,
                "output_stoi": output_stoi,
                "delta_stoi": output_stoi - noisy_stoi,

                "noisy_pesq": noisy_pesq,
                "output_pesq": output_pesq,
                "delta_pesq": output_pesq - noisy_pesq,

                "noisy_sisdr": noisy_sisdr,
                "output_sisdr": output_sisdr,
                "delta_sisdr": output_sisdr - noisy_sisdr,

                "duration_s":
                    clean_eval.shape[1] / TARGET_SR
            }

            results.append(result)

            print(
                f"[{case_id:03d}] "
                f"pair {pair_id:02d} "
                f"{input_snr:+3} dB | "
                f"SNR {output_snr:6.2f} | "
                f"STOI {output_stoi:5.3f} | "
                f"PESQ {output_pesq:5.3f} | "
                f"SI-SDR {output_sisdr:6.2f}"
            )

result_file = OUT / "individual_results.csv"

with open(result_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=results[0].keys()
    )
    writer.writeheader()
    writer.writerows(results)

summary_file = OUT / "summary_by_group_snr.csv"

summary_rows = []

for group_name in groups:
    for snr in SNR_LEVELS:

        r = [
            x for x in results
            if x["group"] == group_name
            and x["input_snr_target"] == snr
        ]

        if not r:
            continue

        summary_rows.append({
            "group": group_name,
            "input_snr": snr,
            "n": len(r),

            "avg_output_snr":
                np.nanmean([x["output_snr"] for x in r]),

            "avg_delta_snr":
                np.nanmean([x["delta_snr"] for x in r]),

            "avg_output_stoi":
                np.nanmean([x["output_stoi"] for x in r]),

            "avg_delta_stoi":
                np.nanmean([x["delta_stoi"] for x in r]),

            "avg_output_pesq":
                np.nanmean([x["output_pesq"] for x in r]),

            "avg_delta_pesq":
                np.nanmean([x["delta_pesq"] for x in r]),

            "avg_output_sisdr":
                np.nanmean([x["output_sisdr"] for x in r]),

            "avg_delta_sisdr":
                np.nanmean([x["delta_sisdr"] for x in r]),

            "pct_snr_gt_15":
                100 * np.mean([
                    x["output_snr"] > 15
                    for x in r
                ]),

            "pct_stoi_gt_085":
                100 * np.mean([
                    x["output_stoi"] > 0.85
                    for x in r
                ]),

            "pct_pesq_gt_25":
                100 * np.mean([
                    x["output_pesq"] > 2.5
                    for x in r
                ]),
        })

with open(
    summary_file,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=summary_rows[0].keys()
    )

    writer.writeheader()
    writer.writerows(summary_rows)

print("\n======================================")
print("PAIRED PRETRAINED BASELINE COMPLETE")
print("======================================")
print("Cases:", len(results))
print("Individual:", result_file)
print("Summary   :", summary_file)

print("\nTARGET PASS RATES - ALL 210 CASES")

print(
    "SNR > 15 dB :",
    f"{100*np.mean([x['output_snr'] > 15 for x in results]):.1f}%"
)

print(
    "STOI > 0.85 :",
    f"{100*np.mean([x['output_stoi'] > 0.85 for x in results]):.1f}%"
)

print(
    "PESQ > 2.5  :",
    f"{100*np.mean([x['output_pesq'] > 2.5 for x in results]):.1f}%"
)

print("\nDONE")
