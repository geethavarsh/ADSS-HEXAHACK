import os
import re
import csv
import glob
import time
import subprocess
from pathlib import Path
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly, correlate
from pystoi import stoi
from pesq import pesq


# ============================================================
# PATHS
# ============================================================

PROJECT = Path("/home/ganesh/SIH_ANC")

TEST_ROOT = PROJECT / "random_finetune_dataset/test"

CLEAN_DIR = TEST_ROOT / "clean"
NOISY_DIR = TEST_ROOT / "noisy"

METADATA = PROJECT / "random_finetune_dataset/metadata.csv"

ORIGINAL_MODEL = "DeepFilterNet3"

FINETUNED_MODEL = str(
    PROJECT / "DeepFilterNet3_Defence_Finetuned"
)

RESULT_DIR = (
    PROJECT /
    "final_model_comparison"
)

ORIGINAL_OUT = (
    RESULT_DIR /
    "original_outputs"
)

FINETUNED_OUT = (
    RESULT_DIR /
    "finetuned_outputs"
)

CSV_PATH = (
    RESULT_DIR /
    "original_vs_finetuned_199_testcases.csv"
)

SUMMARY_PATH = (
    RESULT_DIR /
    "comparison_summary.txt"
)

TARGET_SR = 48000
METRIC_SR = 16000

RESULT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

ORIGINAL_OUT.mkdir(
    parents=True,
    exist_ok=True
)

FINETUNED_OUT.mkdir(
    parents=True,
    exist_ok=True
)


# ============================================================
# HELPERS
# ============================================================

def mono(x):
    if x.ndim > 1:
        x = np.mean(x, axis=1)
    return x.astype(np.float32)


def resample_audio(x, old_sr, new_sr):
    if old_sr == new_sr:
        return x.astype(np.float32)

    g = gcd(int(old_sr), int(new_sr))

    return resample_poly(
        x,
        new_sr // g,
        old_sr // g
    ).astype(np.float32)


def load_audio(path):
    x, sr = sf.read(
        path,
        dtype="float32"
    )

    x = mono(x)

    if sr != TARGET_SR:
        x = resample_audio(
            x,
            sr,
            TARGET_SR
        )

    return x


def rms(x):
    return np.sqrt(
        np.mean(
            np.asarray(
                x,
                dtype=np.float64
            ) ** 2
        ) + 1e-12
    )


def snr_from_pair(clean, test):
    n = min(
        len(clean),
        len(test)
    )

    clean = clean[:n]
    test = test[:n]

    error = test - clean

    return 20.0 * np.log10(
        (rms(clean) + 1e-12) /
        (rms(error) + 1e-12)
    )


def align(reference, estimated, sr, max_ms=100):

    n = min(
        len(reference),
        len(estimated)
    )

    ref = reference[:n]
    est = estimated[:n]

    ref0 = ref - np.mean(ref)
    est0 = est - np.mean(est)

    corr = correlate(
        est0,
        ref0,
        mode="full",
        method="fft"
    )

    lags = np.arange(
        -len(ref0) + 1,
        len(est0)
    )

    max_shift = int(
        sr * max_ms / 1000
    )

    mask = (
        np.abs(lags) <= max_shift
    )

    lag = lags[mask][
        np.argmax(
            corr[mask]
        )
    ]

    if lag > 0:
        estimated = estimated[lag:]

    elif lag < 0:
        reference = reference[-lag:]

    n = min(
        len(reference),
        len(estimated)
    )

    return (
        reference[:n],
        estimated[:n],
        int(lag)
    )


def metric_pair(clean, test):

    clean16 = resample_audio(
        clean,
        TARGET_SR,
        METRIC_SR
    )

    test16 = resample_audio(
        test,
        TARGET_SR,
        METRIC_SR
    )

    n = min(
        len(clean16),
        len(test16)
    )

    clean16 = clean16[:n]
    test16 = test16[:n]

    s = stoi(
        clean16,
        test16,
        METRIC_SR,
        extended=False
    )

    try:
        p = pesq(
            METRIC_SR,
            clean16,
            test16,
            "wb"
        )
    except Exception:
        p = np.nan

    return float(s), float(p)


def parse_rtf(text):

    match = re.search(
        r"RT factor:\s*([0-9.]+)",
        text
    )

    if match:
        return float(
            match.group(1)
        )

    return np.nan


def run_model(model_dir, noisy_path, out_dir):

    # Remove an old result for the same input
    stem = Path(noisy_path).stem

    for old in glob.glob(
        str(
            out_dir /
            f"{stem}*.wav"
        )
    ):
        os.remove(old)

    cmd = [
        "deepFilter",
        "--model-base-dir",
        model_dir,
        "--output-dir",
        str(out_dir),
        str(noisy_path)
    ]

    t0 = time.perf_counter()

    proc = subprocess.run(
        cmd,
        cwd=str(PROJECT),
        capture_output=True,
        text=True
    )

    wall_time = (
        time.perf_counter() -
        t0
    )

    text = (
        proc.stdout +
        "\n" +
        proc.stderr
    )

    if proc.returncode != 0:
        raise RuntimeError(
            text[-3000:]
        )

    candidates = glob.glob(
        str(
            out_dir /
            f"{stem}*.wav"
        )
    )

    if not candidates:
        raise RuntimeError(
            f"No output WAV for {noisy_path}"
        )

    output = max(
        candidates,
        key=os.path.getmtime
    )

    return (
        Path(output),
        parse_rtf(text),
        wall_time
    )


# ============================================================
# READ METADATA
# ============================================================

metadata = {}

if METADATA.exists():

    with open(
        METADATA,
        newline=""
    ) as f:

        for row in csv.DictReader(f):

            if row.get("split") == "test":

                metadata[
                    Path(
                        row["noisy_output"]
                    ).name
                ] = row


# ============================================================
# TEST FILES
# ============================================================

test_files = sorted(
    NOISY_DIR.glob("*.wav")
)

print()
print("==============================================")
print("ORIGINAL vs FINE-TUNED DEEPFILTERNET3")
print("==============================================")
print(
    f"Test samples found: {len(test_files)}"
)
print(
    f"Original model: {ORIGINAL_MODEL}"
)
print(
    f"Fine-tuned model: {FINETUNED_MODEL}"
)
print("==============================================")
print()


FIELDS = [
    "filename",
    "noise_count",
    "noise_types",
    "target_snr_db",

    "input_snr_db",

    "original_output_snr_db",
    "finetuned_output_snr_db",

    "original_snr_improvement_db",
    "finetuned_snr_improvement_db",

    "input_stoi",
    "original_stoi",
    "finetuned_stoi",

    "input_pesq",
    "original_pesq",
    "finetuned_pesq",

    "original_rtf",
    "finetuned_rtf",

    "original_total_cli_rtf",
    "finetuned_total_cli_rtf",

    "original_alignment_samples",
    "finetuned_alignment_samples",

    "snr_winner",
    "stoi_winner",
    "pesq_winner",

    "original_output",
    "finetuned_output",
]


rows = []


# ============================================================
# EVALUATION LOOP
# ============================================================

for i, noisy_path in enumerate(
    test_files,
    start=1
):

    clean_path = (
        CLEAN_DIR /
        noisy_path.name
    )

    if not clean_path.exists():
        print(
            f"Skipping {noisy_path.name}: "
            "clean pair missing"
        )
        continue

    print(
        f"[{i:03d}/{len(test_files)}] "
        f"{noisy_path.name}"
    )

    try:

        clean = load_audio(
            clean_path
        )

        noisy = load_audio(
            noisy_path
        )

        n = min(
            len(clean),
            len(noisy)
        )

        clean = clean[:n]
        noisy = noisy[:n]

        duration = (
            n /
            TARGET_SR
        )

        # --------------------------------------------
        # Input metrics
        # --------------------------------------------

        input_snr = snr_from_pair(
            clean,
            noisy
        )

        input_stoi, input_pesq = metric_pair(
            clean,
            noisy
        )


        # --------------------------------------------
        # ORIGINAL MODEL
        # --------------------------------------------

        (
            original_path,
            original_rtf,
            original_wall
        ) = run_model(
            ORIGINAL_MODEL,
            noisy_path,
            ORIGINAL_OUT
        )

        original = load_audio(
            original_path
        )

        (
            clean_orig,
            original_aligned,
            lag_orig
        ) = align(
            clean.copy(),
            original,
            TARGET_SR
        )

        original_snr = snr_from_pair(
            clean_orig,
            original_aligned
        )

        (
            original_stoi,
            original_pesq
        ) = metric_pair(
            clean_orig,
            original_aligned
        )


        # --------------------------------------------
        # FINE-TUNED MODEL
        # --------------------------------------------

        (
            finetuned_path,
            finetuned_rtf,
            finetuned_wall
        ) = run_model(
            FINETUNED_MODEL,
            noisy_path,
            FINETUNED_OUT
        )

        finetuned = load_audio(
            finetuned_path
        )

        (
            clean_ft,
            finetuned_aligned,
            lag_ft
        ) = align(
            clean.copy(),
            finetuned,
            TARGET_SR
        )

        finetuned_snr = snr_from_pair(
            clean_ft,
            finetuned_aligned
        )

        (
            finetuned_stoi,
            finetuned_pesq
        ) = metric_pair(
            clean_ft,
            finetuned_aligned
        )


        # --------------------------------------------
        # METADATA
        # --------------------------------------------

        meta = metadata.get(
            noisy_path.name,
            {}
        )

        target_snr = meta.get(
            "target_snr_db",
            ""
        )

        noise_count = meta.get(
            "noise_count",
            ""
        )

        noise_types = meta.get(
            "noise_types",
            ""
        )


        # --------------------------------------------
        # WINNERS
        # --------------------------------------------

        snr_winner = (
            "FINETUNED"
            if finetuned_snr > original_snr
            else
            "ORIGINAL"
            if original_snr > finetuned_snr
            else
            "TIE"
        )

        stoi_winner = (
            "FINETUNED"
            if finetuned_stoi > original_stoi
            else
            "ORIGINAL"
            if original_stoi > finetuned_stoi
            else
            "TIE"
        )

        if np.isnan(original_pesq) or np.isnan(finetuned_pesq):
            pesq_winner = "N/A"
        else:
            pesq_winner = (
                "FINETUNED"
                if finetuned_pesq > original_pesq
                else
                "ORIGINAL"
                if original_pesq > finetuned_pesq
                else
                "TIE"
            )


        row = {

            "filename":
                noisy_path.name,

            "noise_count":
                noise_count,

            "noise_types":
                noise_types,

            "target_snr_db":
                target_snr,

            "input_snr_db":
                round(input_snr, 4),

            "original_output_snr_db":
                round(original_snr, 4),

            "finetuned_output_snr_db":
                round(finetuned_snr, 4),

            "original_snr_improvement_db":
                round(
                    original_snr -
                    input_snr,
                    4
                ),

            "finetuned_snr_improvement_db":
                round(
                    finetuned_snr -
                    input_snr,
                    4
                ),

            "input_stoi":
                round(input_stoi, 5),

            "original_stoi":
                round(original_stoi, 5),

            "finetuned_stoi":
                round(finetuned_stoi, 5),

            "input_pesq":
                round(input_pesq, 5),

            "original_pesq":
                (
                    round(
                        original_pesq,
                        5
                    )
                    if not np.isnan(
                        original_pesq
                    )
                    else ""
                ),

            "finetuned_pesq":
                (
                    round(
                        finetuned_pesq,
                        5
                    )
                    if not np.isnan(
                        finetuned_pesq
                    )
                    else ""
                ),

            "original_rtf":
                original_rtf,

            "finetuned_rtf":
                finetuned_rtf,

            "original_total_cli_rtf":
                round(
                    original_wall /
                    duration,
                    4
                ),

            "finetuned_total_cli_rtf":
                round(
                    finetuned_wall /
                    duration,
                    4
                ),

            "original_alignment_samples":
                lag_orig,

            "finetuned_alignment_samples":
                lag_ft,

            "snr_winner":
                snr_winner,

            "stoi_winner":
                stoi_winner,

            "pesq_winner":
                pesq_winner,

            "original_output":
                str(original_path),

            "finetuned_output":
                str(finetuned_path),
        }


        rows.append(row)


        # --------------------------------------------
        # SAVE PROGRESS AFTER EVERY SAMPLE
        # --------------------------------------------

        with open(
            CSV_PATH,
            "w",
            newline=""
        ) as f:

            writer = csv.DictWriter(
                f,
                fieldnames=FIELDS
            )

            writer.writeheader()

            writer.writerows(
                rows
            )


        print(
            f"     Input SNR: {input_snr:6.2f} dB"
        )

        print(
            f"     Original : {original_snr:6.2f} dB"
            f" | STOI {original_stoi:.3f}"
            f" | PESQ {original_pesq:.3f}"
        )

        print(
            f"     FineTune : {finetuned_snr:6.2f} dB"
            f" | STOI {finetuned_stoi:.3f}"
            f" | PESQ {finetuned_pesq:.3f}"
        )

        print(
            f"     Winner   : "
            f"SNR={snr_winner}, "
            f"STOI={stoi_winner}, "
            f"PESQ={pesq_winner}"
        )


    except Exception as e:

        print(
            f"     ERROR: {e}"
        )


# ============================================================
# SUMMARY
# ============================================================

if not rows:
    raise RuntimeError(
        "No samples were successfully evaluated."
    )


def mean_col(name):

    vals = []

    for row in rows:

        value = row[name]

        if value == "":
            continue

        try:
            v = float(value)

            if np.isfinite(v):
                vals.append(v)

        except Exception:
            pass

    return (
        np.mean(vals)
        if vals
        else np.nan
    )


orig_snr = mean_col(
    "original_output_snr_db"
)

ft_snr = mean_col(
    "finetuned_output_snr_db"
)

orig_stoi = mean_col(
    "original_stoi"
)

ft_stoi = mean_col(
    "finetuned_stoi"
)

orig_pesq = mean_col(
    "original_pesq"
)

ft_pesq = mean_col(
    "finetuned_pesq"
)

orig_rtf = mean_col(
    "original_rtf"
)

ft_rtf = mean_col(
    "finetuned_rtf"
)


def count_win(metric, value):

    return sum(
        1
        for r in rows
        if r[metric] == value
    )


summary = f"""
============================================================
FINAL ORIGINAL vs FINE-TUNED COMPARISON
============================================================

Successfully evaluated : {len(rows)}

AVERAGE OUTPUT SNR
Original               : {orig_snr:.3f} dB
Fine-tuned             : {ft_snr:.3f} dB
Difference             : {ft_snr - orig_snr:+.3f} dB

AVERAGE STOI
Original               : {orig_stoi:.4f}
Fine-tuned             : {ft_stoi:.4f}
Difference             : {ft_stoi - orig_stoi:+.4f}

AVERAGE PESQ
Original               : {orig_pesq:.4f}
Fine-tuned             : {ft_pesq:.4f}
Difference             : {ft_pesq - orig_pesq:+.4f}

AVERAGE DEEPFILTER RTF
Original               : {orig_rtf:.4f}
Fine-tuned             : {ft_rtf:.4f}

WIN COUNTS

SNR
Fine-tuned             : {count_win("snr_winner", "FINETUNED")}
Original               : {count_win("snr_winner", "ORIGINAL")}
Tie                    : {count_win("snr_winner", "TIE")}

STOI
Fine-tuned             : {count_win("stoi_winner", "FINETUNED")}
Original               : {count_win("stoi_winner", "ORIGINAL")}
Tie                    : {count_win("stoi_winner", "TIE")}

PESQ
Fine-tuned             : {count_win("pesq_winner", "FINETUNED")}
Original               : {count_win("pesq_winner", "ORIGINAL")}
Tie                    : {count_win("pesq_winner", "TIE")}

CSV:
{CSV_PATH}

============================================================
"""

print(summary)

SUMMARY_PATH.write_text(
    summary
)

print(
    f"Summary saved to: {SUMMARY_PATH}"
)
