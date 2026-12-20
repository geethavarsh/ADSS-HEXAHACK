import csv
import random
import math
from pathlib import Path
from itertools import combinations

import torch
import torchaudio

# ============================================================
# SETTINGS
# ============================================================

SEED = 26052
random.seed(SEED)
torch.manual_seed(SEED)

SR = 48000
DURATION = 3.0
N_SAMPLES = int(SR * DURATION)

# TEST FIRST. Change to 10000 only after verification.
N_OUTPUT = 10000

INPUT_CSV = Path("datasets/noise_train_clean.csv")
SPEECH_CSV = Path("datasets/speech_train.csv")

OUT_DIR = Path("training_data/combined_noise_pool")
MANIFEST = Path("training_data/combined_noise_manifest.csv")

OUT_DIR.mkdir(parents=True, exist_ok=True)

CATEGORIES = [
    "stationary",
    "nonstationary",
    "impulsive",
    "communication"
]

# ============================================================
# READ MANIFESTS
# ============================================================

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

noise_rows = read_csv(INPUT_CSV)
speech_rows = read_csv(SPEECH_CSV)

noise_by_group_label = {}

for row in noise_rows:
    group = row["acoustic_group"].strip().lower()
    label = row["label"].strip()

    noise_by_group_label.setdefault(group, {})
    noise_by_group_label[group].setdefault(label, [])
    noise_by_group_label[group][label].append(row["filepath"])

print("Noise files:", len(noise_rows))
print("Speech files:", len(speech_rows))

# ============================================================
# AUDIO FUNCTIONS
# ============================================================

def load_audio(path):
    wav, sr = torchaudio.load(path)

    # Mono
    if wav.shape[0] > 1:
        wav = wav.mean(dim=0, keepdim=True)

    # Resample
    if sr != SR:
        wav = torchaudio.functional.resample(wav, sr, SR)

    wav = wav.squeeze(0).float()

    if wav.numel() == 0:
        raise ValueError("Empty audio")

    # Remove DC
    wav = wav - wav.mean()

    return wav


def make_length(wav):
    """Create exactly 3 seconds."""
    n = wav.numel()

    if n >= N_SAMPLES:
        start = random.randint(0, n - N_SAMPLES)
        return wav[start:start + N_SAMPLES]

    # Repeat short environmental audio only as necessary.
    repeats = math.ceil(N_SAMPLES / n)
    wav = wav.repeat(repeats)

    max_start = wav.numel() - N_SAMPLES
    start = random.randint(0, max_start) if max_start > 0 else 0

    return wav[start:start + N_SAMPLES]


def rms(x):
    return torch.sqrt(torch.mean(x * x) + 1e-12)


def normalize_component(x):
    r = rms(x)

    if r < 1e-7:
        raise ValueError("Near-silent audio")

    return x / r


# ============================================================
# COMPONENT SELECTION
# ============================================================

def choose_environmental(group):
    labels = list(noise_by_group_label[group].keys())

    # Important:
    # choose LABEL first, rather than choosing a file from the
    # entire group. This prevents huge datasets such as aircraft
    # from dominating training.
    label = random.choice(labels)
    path = random.choice(noise_by_group_label[group][label])

    return path, label


def choose_communication():
    row = random.choice(speech_rows)
    return row["filepath"], "speech_interference"


# ============================================================
# ALL 15 CATEGORY COMBINATIONS
# ============================================================

all_combos = []

for size in range(1, len(CATEGORIES) + 1):
    all_combos.extend(combinations(CATEGORIES, size))

all_combos = [tuple(x) for x in all_combos]

print("Category combinations:", len(all_combos))

for x in all_combos:
    print(" + ".join(x))

# Cycle through all combinations so every combination gets used.
combo_schedule = []

while len(combo_schedule) < N_OUTPUT:
    cycle = all_combos.copy()
    random.shuffle(cycle)
    combo_schedule.extend(cycle)

combo_schedule = combo_schedule[:N_OUTPUT]

# ============================================================
# GENERATE
# ============================================================

manifest_rows = []

for index, combo in enumerate(combo_schedule, 1):

    components = []
    metadata = []

    for category in combo:

        if category == "communication":
            path, label = choose_communication()
        else:
            path, label = choose_environmental(category)

        try:
            wav = make_length(load_audio(path))
            wav = normalize_component(wav)

        except Exception as e:
            print(f"\nFailed to load {path}")
            raise e

        # Independent relative level for each component.
        relative_db = random.uniform(-12.0, 0.0)
        gain = 10 ** (relative_db / 20.0)

        wav = wav * gain

        components.append(wav)

        metadata.append({
            "category": category,
            "label": label,
            "path": path,
            "relative_db": relative_db
        })

    mixture = torch.stack(components).sum(dim=0)

    # Remove DC.
    mixture = mixture - mixture.mean()

    # Protect against clipping.
    peak_before = mixture.abs().max().item()

    if peak_before > 0.95:
        mixture = mixture * (0.95 / peak_before)

    peak_after = mixture.abs().max().item()

    filename = f"combined_noise_{index:05d}.wav"
    output_path = OUT_DIR / filename

    torchaudio.save(
        str(output_path),
        mixture.unsqueeze(0),
        SR,
        encoding="PCM_S",
        bits_per_sample=16
    )

    manifest_rows.append({
        "filepath": str(output_path.resolve()),
        "combination": "+".join(combo),
        "num_components": len(combo),
        "labels": "|".join(x["label"] for x in metadata),
        "categories": "|".join(x["category"] for x in metadata),
        "relative_db": "|".join(
            f'{x["relative_db"]:.2f}' for x in metadata
        ),
        "source_files": "|".join(x["path"] for x in metadata),
        "peak": f"{peak_after:.6f}",
        "seed": SEED
    })

    if index % 10 == 0 or index == N_OUTPUT:
        print(f"\rGenerated {index}/{N_OUTPUT}", end="", flush=True)

print()

# ============================================================
# WRITE MANIFEST
# ============================================================

with open(MANIFEST, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(
        f,
        fieldnames=[
            "filepath",
            "combination",
            "num_components",
            "labels",
            "categories",
            "relative_db",
            "source_files",
            "peak",
            "seed"
        ]
    )

    writer.writeheader()
    writer.writerows(manifest_rows)

print("\nDONE")
print("Generated:", N_OUTPUT)
print("Output:", OUT_DIR)
print("Manifest:", MANIFEST)
