import csv
import random
import math
from pathlib import Path
from collections import defaultdict

import torch
import torchaudio

SR = 48000
DURATION = 3.0
N = int(SR * DURATION)
THRESHOLD = 1e-5
SEED = 26053

random.seed(SEED)
torch.manual_seed(SEED)

POOL = Path("training_data/combined_noise_pool")
MANIFEST = Path("training_data/combined_noise_manifest.csv")
NOISE_CSV = Path("datasets/noise_train_clean.csv")
SPEECH_CSV = Path("datasets/speech_train.csv")

def rms(x):
    return torch.sqrt(torch.mean(x*x) + 1e-12)

def load_mono(path):
    wav, sr = torchaudio.load(path)

    if wav.shape[0] > 1:
        wav = wav.mean(dim=0, keepdim=True)

    if sr != SR:
        wav = torchaudio.functional.resample(wav, sr, SR)

    wav = wav.squeeze(0).float()
    wav = wav - wav.mean()

    return wav

def normal_crop(wav):
    if len(wav) >= N:
        start = random.randint(0, len(wav) - N)
        return wav[start:start+N]

    repeats = math.ceil(N / max(1, len(wav)))
    return wav.repeat(repeats)[:N]

def event_crop(wav):
    """
    For impulsive audio, center a 3-second window around
    the strongest-energy region so the event is not missed.
    """
    if len(wav) <= N:
        out = torch.zeros(N)
        start = random.randint(0, N - len(wav))
        out[start:start+len(wav)] = wav
        return out

    abswav = wav.abs()

    # Locate strongest sample/event.
    peak_index = int(torch.argmax(abswav))

    # Put event roughly near middle, with small random movement.
    jitter = random.randint(-SR // 2, SR // 2)
    start = peak_index - N // 2 + jitter
    start = max(0, min(start, len(wav) - N))

    return wav[start:start+N]

# ------------------------------------------------------------
# Build pools
# ------------------------------------------------------------

with open(NOISE_CSV, newline="", encoding="utf-8") as f:
    noise_rows = list(csv.DictReader(f))

with open(SPEECH_CSV, newline="", encoding="utf-8") as f:
    speech_rows = list(csv.DictReader(f))

by_group = defaultdict(list)

for r in noise_rows:
    by_group[r["acoustic_group"].strip().lower()].append(r)

# ------------------------------------------------------------
# Read generated manifest
# ------------------------------------------------------------

with open(MANIFEST, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

bad_indices = []

for i, row in enumerate(rows):
    p = Path(row["filepath"])

    wav, sr = torchaudio.load(p)
    value = rms(wav).item()

    if value < THRESHOLD:
        bad_indices.append(i)

print("Files requiring repair:", len(bad_indices))

# ------------------------------------------------------------
# Repair
# ------------------------------------------------------------

for repair_no, idx in enumerate(bad_indices, 1):

    row = rows[idx]
    output_path = Path(row["filepath"])

    categories = row["categories"].split("|")

    success = False

    for attempt in range(1, 101):

        components = []
        labels = []
        source_files = []
        relative_levels = []

        try:
            for category in categories:

                if category == "communication":
                    selected = random.choice(speech_rows)
                    source = selected["filepath"]
                    label = "speech_interference"

                    wav = load_mono(source)
                    wav = normal_crop(wav)

                else:
                    selected = random.choice(by_group[category])
                    source = selected["filepath"]
                    label = selected["label"]

                    wav = load_mono(source)

                    if category == "impulsive":
                        wav = event_crop(wav)
                    else:
                        wav = normal_crop(wav)

                component_rms = rms(wav).item()

                # Reject genuinely silent source/crop.
                if component_rms < THRESHOLD:
                    raise ValueError("silent component")

                wav = wav / rms(wav)

                relative_db = random.uniform(-12.0, 0.0)
                gain = 10 ** (relative_db / 20.0)

                components.append(wav * gain)
                labels.append(label)
                source_files.append(source)
                relative_levels.append(relative_db)

            mixture = torch.stack(components).sum(dim=0)
            mixture = mixture - mixture.mean()

            mix_rms = rms(mixture).item()

            if mix_rms < THRESHOLD:
                continue

            peak = mixture.abs().max().item()

            if peak > 0.95:
                mixture = mixture * (0.95 / peak)

            final_rms = rms(mixture).item()

            if final_rms < THRESHOLD:
                continue

            torchaudio.save(
                str(output_path),
                mixture.unsqueeze(0),
                SR,
                encoding="PCM_S",
                bits_per_sample=16
            )

            # Update manifest metadata.
            row["labels"] = "|".join(labels)
            row["relative_db"] = "|".join(
                f"{x:.2f}" for x in relative_levels
            )
            row["source_files"] = "|".join(source_files)
            row["peak"] = f"{mixture.abs().max().item():.6f}"

            success = True

            print(
                f"[{repair_no:02d}/{len(bad_indices)}] "
                f"{output_path.name} repaired "
                f"(RMS={final_rms:.6f}, attempt={attempt})"
            )

            break

        except Exception:
            continue

    if not success:
        raise RuntimeError(
            f"Could not repair {output_path.name} after 100 attempts"
        )

# ------------------------------------------------------------
# Rewrite updated manifest
# ------------------------------------------------------------

with open(MANIFEST, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print()
print("REPAIR COMPLETE")
print("Files repaired:", len(bad_indices))
print("Manifest updated:", MANIFEST)
