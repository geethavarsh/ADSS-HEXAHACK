import os
import csv
import random
from pathlib import Path
from math import gcd

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly


# ============================================================
# CONFIGURATION
# ============================================================

ROOT = Path("/home/ganesh/SIH_ANC")

OUTPUT = ROOT / "low_snr_training_dataset"

TARGET_SR = 48000

# Number of generated pairs
NUM_TRAIN = 1200
NUM_VALID = 150
NUM_TEST  = 150

MIN_SNR = -5.0
MAX_SNR = -1.0

SEED = 20260913

random.seed(SEED)
np.random.seed(SEED)


# ============================================================
# CLEAN SPEECH SPLITS
# ============================================================

CLEAN_DIRS = {
    "train": ROOT / "rescue_chopper_dataset/speech/train",
    "valid": ROOT / "rescue_chopper_dataset/speech/valid",
    "test":  ROOT / "rescue_chopper_dataset/speech/test",
}


# ============================================================
# NOISE SOURCE ROOTS
#
# Tank and Crowd intentionally excluded from fine-tuning now.
# Their exact baseline-evaluation recordings should remain
# independent from training.
# ============================================================

NOISE_ROOTS = {
    "copter":
        ROOT / "rescue_chopper_dataset/noise/train",

    "jet_aircraft":
        ROOT / "test_audio/noise/aircraft",

    "heavy_vehicle":
        ROOT / "test_audio/noise/heavy_vehicle/engine-sounds",

    "wind":
        ROOT / "test_audio/noise/wind",

    "siren":
        ROOT / "anc_v2/datasets/noise/nonstationary/esc50/siren",

    "engine":
        ROOT / "anc_v2/datasets/noise/stationary/esc50/engine",
}


# ============================================================
# HELPERS
# ============================================================

def wav_files(folder):
    return sorted([
        p for p in folder.rglob("*.wav")
        if p.is_file()
        and "__MACOSX" not in str(p)
    ])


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


def rms(x):

    return np.sqrt(
        np.mean(
            np.asarray(x, dtype=np.float64) ** 2
        ) + 1e-12
    )


def load_audio(path):

    x, sr = sf.read(
        path,
        dtype="float32"
    )

    x = mono(x)

    x = resample_audio(
        x,
        sr,
        TARGET_SR
    )

    return x


def fit_length_random(x, target_len):

    if len(x) == 0:
        raise ValueError("Empty audio")

    # Repeat short noise if necessary
    if len(x) < target_len:

        repeats = int(
            np.ceil(target_len / len(x))
        )

        x = np.tile(x, repeats)

    # Random crop
    if len(x) > target_len:

        max_start = len(x) - target_len

        start = random.randint(
            0,
            max_start
        )

        x = x[
            start:start + target_len
        ]

    return x[:target_len]


def normalize_component(x):

    level = rms(x)

    if level < 1e-7:
        return x

    return x / level


def measured_snr(clean, noise):

    return 20.0 * np.log10(
        (rms(clean) + 1e-12) /
        (rms(noise) + 1e-12)
    )


# ============================================================
# LOAD SOURCE LISTS
# ============================================================

print("\n============================================")
print("SOURCE DATASET INVENTORY")
print("============================================")

clean_pools = {}

for split, folder in CLEAN_DIRS.items():

    files = wav_files(folder)

    clean_pools[split] = files

    print(
        f"{split.upper():5s} clean speech : "
        f"{len(files)}"
    )


all_noise = {}

for category, folder in NOISE_ROOTS.items():

    files = wav_files(folder)

    if len(files) == 0:
        raise RuntimeError(
            f"No WAV files found for {category}: {folder}"
        )

    all_noise[category] = files

    print(
        f"{category:15s}: "
        f"{len(files)}"
    )


# ============================================================
# SPLIT NON-PRESPLIT NOISE SOURCES
#
# Each category is deterministically separated into:
# 80% training
# 10% validation
# 10% test
# ============================================================

noise_pools = {
    "train": {},
    "valid": {},
    "test": {}
}


for category, files in all_noise.items():

    files = files.copy()

    rnd = random.Random(
        SEED + sum(ord(c) for c in category)
    )

    rnd.shuffle(files)

    n = len(files)

    # Small categories such as ESC50 have enough for 80/10/10.
    train_end = max(
        1,
        int(n * 0.80)
    )

    valid_end = max(
        train_end + 1,
        int(n * 0.90)
    )

    valid_end = min(
        valid_end,
        n
    )

    train_files = files[:train_end]
    valid_files = files[train_end:valid_end]
    test_files = files[valid_end:]

    # Safety fallback
    if not valid_files:
        valid_files = train_files[-1:]

    if not test_files:
        test_files = valid_files[-1:]

    noise_pools["train"][category] = train_files
    noise_pools["valid"][category] = valid_files
    noise_pools["test"][category] = test_files


print("\n============================================")
print("NOISE SPLIT COUNTS")
print("============================================")

for split in ["train", "valid", "test"]:

    print(f"\n{split.upper()}")

    for category in NOISE_ROOTS:

        print(
            f"  {category:15s}: "
            f"{len(noise_pools[split][category])}"
        )


# ============================================================
# CREATE OUTPUT TREE
# ============================================================

for split in ["train", "valid", "test"]:

    (OUTPUT / split / "clean").mkdir(
        parents=True,
        exist_ok=True
    )

    (OUTPUT / split / "noisy").mkdir(
        parents=True,
        exist_ok=True
    )


metadata_path = OUTPUT / "metadata.csv"


# ============================================================
# GENERATION FUNCTION
# ============================================================

rows = []


def create_examples(split, count):

    clean_pool = clean_pools[split]

    if not clean_pool:
        raise RuntimeError(
            f"No clean speech for {split}"
        )

    categories = list(
        noise_pools[split].keys()
    )

    print(
        f"\nGenerating {count} {split} examples..."
    )


    for idx in range(count):

        clean_file = random.choice(
            clean_pool
        )

        clean = load_audio(
            clean_file
        )


        # Skip extremely short or silent files
        if len(clean) < int(
            0.5 * TARGET_SR
        ):

            continue


        if rms(clean) < 1e-5:

            continue


        # Number of simultaneous noise types:
        # ~40% single
        # ~35% two-noise
        # ~25% three-noise

        r = random.random()

        if r < 0.40:
            num_noises = 1

        elif r < 0.75:
            num_noises = 2

        else:
            num_noises = 3


        selected_categories = random.sample(
            categories,
            num_noises
        )


        noise_components = []
        used_files = []


        for category in selected_categories:

            source_file = random.choice(
                noise_pools[split][category]
            )

            noise = load_audio(
                source_file
            )

            noise = fit_length_random(
                noise,
                len(clean)
            )

            if rms(noise) < 1e-7:
                continue


            # Equal RMS starting contribution.
            # Then random category weights add diversity.

            noise = normalize_component(
                noise
            )

            random_weight = random.uniform(
                0.60,
                1.40
            )

            noise *= random_weight

            noise_components.append(
                noise
            )

            used_files.append(
                str(source_file)
            )


        if not noise_components:
            continue


        # Combined total environmental noise
        combined_noise = np.sum(
            np.stack(
                noise_components
            ),
            axis=0
        )


        # Random target SNR:
        # -10.0 ... +10.0 dB
        # one decimal place

        target_snr = round(
            random.uniform(
                MIN_SNR,
                MAX_SNR
            ),
            1
        )


        required_noise_rms = (
            rms(clean) /
            (
                10 ** (
                    target_snr / 20.0
                )
            )
        )


        combined_noise *= (
            required_noise_rms /
            (
                rms(combined_noise)
                + 1e-12
            )
        )


        noisy = clean + combined_noise


        # ----------------------------------------------------
        # Prevent clipping using COMMON scaling.
        # This preserves the desired SNR.
        # ----------------------------------------------------

        peak = max(
            np.max(np.abs(clean)),
            np.max(np.abs(noisy))
        )


        common_scale = 1.0

        if peak > 0.98:

            common_scale = (
                0.98 / peak
            )

            clean = (
                clean *
                common_scale
            )

            combined_noise = (
                combined_noise *
                common_scale
            )

            noisy = (
                noisy *
                common_scale
            )


        actual_snr = measured_snr(
            clean,
            combined_noise
        )


        filename = (
            f"{split}_{idx:05d}.wav"
        )


        clean_output = (
            OUTPUT /
            split /
            "clean" /
            filename
        )


        noisy_output = (
            OUTPUT /
            split /
            "noisy" /
            filename
        )


        sf.write(
            clean_output,
            clean,
            TARGET_SR,
            subtype="PCM_16"
        )


        sf.write(
            noisy_output,
            noisy,
            TARGET_SR,
            subtype="PCM_16"
        )


        rows.append({

            "split":
                split,

            "id":
                filename[:-4],

            "clean_source":
                str(clean_file),

            "noise_count":
                len(selected_categories),

            "noise_types":
                "+".join(
                    selected_categories
                ),

            "noise_sources":
                " | ".join(
                    used_files
                ),

            "target_snr_db":
                target_snr,

            "measured_snr_db":
                round(
                    actual_snr,
                    3
                ),

            "common_scale":
                round(
                    common_scale,
                    6
                ),

            "clean_output":
                str(clean_output),

            "noisy_output":
                str(noisy_output),
        })


        if (
            (idx + 1) % 100 == 0
            or idx == count - 1
        ):

            print(
                f"[{split}] "
                f"{idx + 1}/{count}"
            )


# ============================================================
# GENERATE ALL SPLITS
# ============================================================

create_examples(
    "train",
    NUM_TRAIN
)

create_examples(
    "valid",
    NUM_VALID
)

create_examples(
    "test",
    NUM_TEST
)


# ============================================================
# SAVE METADATA
# ============================================================

with open(
    metadata_path,
    "w",
    newline=""
) as f:

    fieldnames = [
        "split",
        "id",
        "clean_source",
        "noise_count",
        "noise_types",
        "noise_sources",
        "target_snr_db",
        "measured_snr_db",
        "common_scale",
        "clean_output",
        "noisy_output",
    ]

    writer = csv.DictWriter(
        f,
        fieldnames=fieldnames
    )

    writer.writeheader()

    writer.writerows(
        rows
    )


# ============================================================
# FINAL SUMMARY
# ============================================================

print("\n============================================")
print("RANDOM TRAINING DATASET COMPLETE")
print("============================================")

print(
    f"Generated pairs: {len(rows)}"
)

for split in ["train", "valid", "test"]:

    n = sum(
        1
        for r in rows
        if r["split"] == split
    )

    print(
        f"{split.upper():5s}: {n}"
    )


print(
    f"SNR range: "
    f"{MIN_SNR:.1f} to "
    f"{MAX_SNR:.1f} dB"
)

print(
    "Mixtures: "
    "1-noise + 2-noise + 3-noise"
)

print(
    f"Metadata: {metadata_path}"
)

print(
    f"Dataset: {OUTPUT}"
)

print("============================================")
