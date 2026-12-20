import csv
import math
from pathlib import Path

import numpy as np
import torch
import torchaudio
from pystoi import stoi
from pesq import pesq

from df.enhance import init_df, enhance


ROOT = Path("/home/ganesh/SIH_ANC/anc_v2")
PAIRS_FILE = ROOT / "datasets" / "fixed_benchmark_pairs.csv"
OUT_DIR = ROOT / "results" / "epoch120_vs_epoch121"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TARGET_SR = 48000
METRIC_SR = 16000

SNR_LEVELS = [-10, -5, 0, 5, 10, 15, 20]

PRETRAINED_DIR = "/home/ganesh/.cache/DeepFilterNet/DeepFilterNet3"
FINETUNED_DIR = "/home/ganesh/SIH_ANC/anc_v2/training_runs/dfn3_finetune_v1"


def load_mono(path):
    wav, sr = torchaudio.load(path)

    if wav.shape[0] > 1:
        wav = wav.mean(dim=0, keepdim=True)

    if sr != TARGET_SR:
        wav = torchaudio.functional.resample(wav, sr, TARGET_SR)

    return wav.float()


def rms(x):
    return torch.sqrt(torch.mean(x ** 2) + 1e-12)


def align(a, b):
    n = min(a.shape[-1], b.shape[-1])
    return a[..., :n], b[..., :n]


def calculate_snr(clean, test):
    clean, test = align(clean, test)
    error = test - clean

    return 10.0 * torch.log10(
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

    return 10.0 * torch.log10(
        torch.sum(target ** 2) /
        (torch.sum(residual ** 2) + 1e-12)
    ).item()


def perceptual_metrics(clean, test):
    clean, test = align(clean, test)

    clean16 = torchaudio.functional.resample(
        clean, TARGET_SR, METRIC_SR
    )

    test16 = torchaudio.functional.resample(
        test, TARGET_SR, METRIC_SR
    )

    n = min(clean16.shape[-1], test16.shape[-1])

    c = clean16[0, :n].cpu().numpy()
    t = test16[0, :n].cpu().numpy()

    c = np.clip(c, -1.0, 1.0)
    t = np.clip(t, -1.0, 1.0)

    try:
        s = float(stoi(c, t, METRIC_SR, extended=False))
    except Exception:
        s = float("nan")

    try:
        p = float(pesq(METRIC_SR, c, t, "wb"))
    except Exception:
        p = float("nan")

    return s, p


def make_fixed_mixture(row, snr_db):
    clean = load_mono(row["speech_file"])
    noise = load_mono(row["noise_file"])

    requested_len = int(float(row["segment_sec"]) * TARGET_SR)

    # Natural speech crop only: NO repetition.
    clean = clean[:, :requested_len]

    # If speech happens to be shorter, evaluate only its natural available length.
    length = clean.shape[-1]

    start = int(row["noise_start_sample"])

    if start >= noise.shape[-1]:
        raise RuntimeError(
            f"Noise start outside file for pair {row['pair_id']}"
        )

    noise_crop = noise[:, start:start + length]

    # Fixed benchmark should contain enough noise.
    # If not, truncate both equally rather than repeat anything.
    if noise_crop.shape[-1] < length:
        length = noise_crop.shape[-1]
        clean = clean[:, :length]
        noise_crop = noise_crop[:, :length]

    desired_noise_rms = rms(clean) / (10 ** (snr_db / 20.0))

    noise_scaled = noise_crop * (
        desired_noise_rms / (rms(noise_crop) + 1e-12)
    )

    noisy = clean + noise_scaled

    # Prevent clipping while preserving SNR.
    peak = noisy.abs().max()

    if peak > 0.99:
        scale = 0.99 / peak
        clean = clean * scale
        noise_scaled = noise_scaled * scale
        noisy = noisy * scale

    return clean, noisy


def evaluate_model(model_name, model_dir, epoch, pairs):
    print("\n" + "=" * 72)
    print(f"LOADING {model_name} — EPOCH {epoch}")
    print("=" * 72)

    result = init_df(
        model_base_dir=model_dir,
        post_filter=False,
        log_file=None,
        epoch=epoch,
    )

    if len(result) == 4:
        model, df_state, suffix, loaded_epoch = result
    else:
        model, df_state, suffix = result
        loaded_epoch = epoch

    print(f"Loaded checkpoint epoch: {loaded_epoch}")
    print(f"Device: {next(model.parameters()).device}")

    rows = []
    total = len(pairs) * len(SNR_LEVELS)
    case = 0

    for pair in pairs:
        for input_snr in SNR_LEVELS:
            case += 1

            clean, noisy = make_fixed_mixture(pair, input_snr)

            with torch.no_grad():
                enhanced = enhance(
                    model,
                    df_state,
                    noisy
                ).cpu()

            clean = clean.cpu()
            noisy = noisy.cpu()

            noisy_snr = calculate_snr(clean, noisy)
            output_snr = calculate_snr(clean, enhanced)

            noisy_sisdr = calculate_sisdr(clean, noisy)
            output_sisdr = calculate_sisdr(clean, enhanced)

            noisy_stoi, noisy_pesq = perceptual_metrics(
                clean, noisy
            )

            output_stoi, output_pesq = perceptual_metrics(
                clean, enhanced
            )

            rows.append({
                "model": model_name,
                "epoch": loaded_epoch,
                "pair_id": pair["pair_id"],
                "group": pair["group"],
                "noise_source": pair["noise_source"],
                "noise_label": pair["noise_label"],
                "input_snr_target": input_snr,
                "measured_noisy_snr": noisy_snr,
                "output_snr": output_snr,
                "snr_improvement": output_snr - noisy_snr,
                "noisy_sisdr": noisy_sisdr,
                "output_sisdr": output_sisdr,
                "sisdr_improvement": output_sisdr - noisy_sisdr,
                "noisy_stoi": noisy_stoi,
                "output_stoi": output_stoi,
                "stoi_improvement": output_stoi - noisy_stoi,
                "noisy_pesq": noisy_pesq,
                "output_pesq": output_pesq,
                "pesq_improvement": output_pesq - noisy_pesq,
            })

            if case % 10 == 0 or case == total:
                print(
                    f"{model_name}: {case}/{total} | "
                    f"group={pair['group']} | "
                    f"SNR={input_snr:+d} dB | "
                    f"out SNR={output_snr:.2f} | "
                    f"STOI={output_stoi:.3f} | "
                    f"PESQ={output_pesq:.3f}"
                )

    del model
    del df_state

    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return rows


def mean_valid(values):
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]

    if len(arr) == 0:
        return float("nan")

    return float(arr.mean())


def summarize(rows, name):
    output_snr = [r["output_snr"] for r in rows]
    output_sisdr = [r["output_sisdr"] for r in rows]
    output_stoi = [r["output_stoi"] for r in rows]
    output_pesq = [r["output_pesq"] for r in rows]

    n = len(rows)

    snr_pass = sum(
        np.isfinite(r["output_snr"]) and r["output_snr"] > 15
        for r in rows
    )

    stoi_pass = sum(
        np.isfinite(r["output_stoi"]) and r["output_stoi"] > 0.85
        for r in rows
    )

    pesq_pass = sum(
        np.isfinite(r["output_pesq"]) and r["output_pesq"] > 2.5
        for r in rows
    )

    return {
        "model": name,
        "cases": n,
        "mean_output_snr": mean_valid(output_snr),
        "mean_output_sisdr": mean_valid(output_sisdr),
        "mean_output_stoi": mean_valid(output_stoi),
        "mean_output_pesq": mean_valid(output_pesq),
        "snr_gt_15_count": snr_pass,
        "snr_gt_15_percent": 100 * snr_pass / n,
        "stoi_gt_085_count": stoi_pass,
        "stoi_gt_085_percent": 100 * stoi_pass / n,
        "pesq_gt_25_count": pesq_pass,
        "pesq_gt_25_percent": 100 * pesq_pass / n,
    }


with open(PAIRS_FILE, newline="", encoding="utf-8") as f:
    pairs = list(csv.DictReader(f))

print(f"Locked benchmark pairs: {len(pairs)}")
print(f"SNR levels: {SNR_LEVELS}")
print(f"Cases/model: {len(pairs) * len(SNR_LEVELS)}")

if len(pairs) != 30:
    print(
        "WARNING: Expected 30 locked pairs, "
        f"but found {len(pairs)}."
    )


# ============================================================
# V2 FOUR-MODEL COMPARISON
# ============================================================

OUT_DIR = Path("results/v2_all_epochs")
OUT_DIR.mkdir(parents=True, exist_ok=True)

V2_DIR = "training_runs/dfn3_finetune_v2"

results_120 = evaluate_model(
    "pretrained_epoch120",
    PRETRAINED_DIR,
    120,
    pairs,
)

results_121 = evaluate_model(
    "v2_epoch121",
    V2_DIR,
    121,
    pairs,
)

results_122 = evaluate_model(
    "v2_epoch122",
    V2_DIR,
    122,
    pairs,
)

results_123 = evaluate_model(
    "v2_epoch123",
    V2_DIR,
    123,
    pairs,
)

all_results = (
    results_120 +
    results_121 +
    results_122 +
    results_123
)

results_csv = OUT_DIR / "all_cases.csv"

with open(results_csv, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(all_results[0].keys())
    )
    writer.writeheader()
    writer.writerows(all_results)

summary_rows = [
    summarize(results_120, "pretrained_epoch120"),
    summarize(results_121, "v2_epoch121"),
    summarize(results_122, "v2_epoch122"),
    summarize(results_123, "v2_epoch123"),
]

summary_csv = OUT_DIR / "summary.csv"

with open(summary_csv, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=list(summary_rows[0].keys())
    )
    writer.writeheader()
    writer.writerows(summary_rows)

print("\n" + "=" * 95)
print("FINAL V2 CHECKPOINT COMPARISON")
print("=" * 95)

for s in summary_rows:
    print(
        f"{s['model']:22s} | "
        f"SNR={s['mean_output_snr']:7.3f} | "
        f"SI-SDR={s['mean_output_sisdr']:7.3f} | "
        f"STOI={s['mean_output_stoi']:.4f} | "
        f"PESQ={s['mean_output_pesq']:.4f} | "
        f"SNR>15={s['snr_gt_15_percent']:5.1f}% | "
        f"STOI>.85={s['stoi_gt_085_percent']:5.1f}% | "
        f"PESQ>2.5={s['pesq_gt_25_percent']:5.1f}%"
    )

print("\nSaved:")
print(results_csv)
print(summary_csv)

# Simple ranking — higher average normalized rank is better.
metrics = [
    "mean_output_snr",
    "mean_output_sisdr",
    "mean_output_stoi",
    "mean_output_pesq",
]

scores = {s["model"]: 0 for s in summary_rows}

for metric in metrics:
    ranked = sorted(
        summary_rows,
        key=lambda x: x[metric],
        reverse=True
    )
    for points, row in zip(range(len(ranked), 0, -1), ranked):
        scores[row["model"]] += points

winner = max(scores, key=scores.get)

print("\nRanking scores:")
for k, v in sorted(scores.items(), key=lambda x: x[1], reverse=True):
    print(f"{k:22s}: {v}")

print(f"\nBEST OVERALL BY THIS SIMPLE 4-METRIC RANKING: {winner}")
