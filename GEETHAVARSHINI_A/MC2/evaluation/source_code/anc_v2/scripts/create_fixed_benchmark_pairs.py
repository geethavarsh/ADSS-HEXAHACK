import csv
import random
import torchaudio
from pathlib import Path

ROOT = Path("/home/ganesh/SIH_ANC/anc_v2")
DATA = ROOT / "datasets"
OUT = DATA / "fixed_benchmark_pairs.csv"

SEED = 26052
random.seed(SEED)

TARGET_SR = 48000
SEGMENT_SEC = 3.0
SEGMENT_SAMPLES = int(TARGET_SR * SEGMENT_SEC)

def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

speech_rows = read_csv(DATA / "speech_test_3s.csv")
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

def load_mono(path):
    wav, sr = torchaudio.load(path)

    if wav.shape[0] > 1:
        wav = wav.mean(dim=0, keepdim=True)

    if sr != TARGET_SR:
        wav = torchaudio.functional.resample(
            wav, sr, TARGET_SR
        )

    return wav

def valid_noise_segment(path):
    try:
        wav = load_mono(path)
        return wav.shape[1] >= SEGMENT_SAMPLES
    except:
        return False

for g in groups:
    groups[g] = [
        r for r in groups[g]
        if valid_noise_segment(r["filepath"])
    ]

print("Available 3s+ noise files:")
for g in groups:
    print(f"{g:15}: {len(groups[g])}")

pairs = []
pair_id = 0

speech_pool = speech_rows[:]
random.shuffle(speech_pool)
speech_index = 0

for group_name in [
    "stationary",
    "nonstationary",
    "impulsive"
]:

    if len(groups[group_name]) < 10:
        raise RuntimeError(
            f"Not enough 3-second noise files in {group_name}"
        )

    chosen_noise = random.sample(
        groups[group_name],
        10
    )

    for noise_row in chosen_noise:

        speech_row = speech_pool[speech_index]
        speech_index += 1

        noise = load_mono(
            noise_row["filepath"]
        )

        max_start = (
            noise.shape[1] -
            SEGMENT_SAMPLES
        )

        start_sample = (
            random.randint(0, max_start)
            if max_start > 0
            else 0
        )

        pair_id += 1

        pairs.append({
            "pair_id": pair_id,
            "group": group_name,
            "speech_file":
                speech_row["filepath"],
            "noise_file":
                noise_row["filepath"],
            "noise_source":
                noise_row["source"],
            "noise_label":
                noise_row["label"],
            "noise_start_sample":
                start_sample,
            "noise_start_sec":
                start_sample / TARGET_SR,
            "segment_sec":
                SEGMENT_SEC
        })

with open(
    OUT,
    "w",
    newline="",
    encoding="utf-8"
) as f:

    writer = csv.DictWriter(
        f,
        fieldnames=pairs[0].keys()
    )

    writer.writeheader()
    writer.writerows(pairs)

print("\n================================")
print("FIXED BENCHMARK PAIRS CREATED")
print("================================")
print("Pairs:", len(pairs))
print("Saved:", OUT)

print("\nBy group:")
for group_name in [
    "stationary",
    "nonstationary",
    "impulsive"
]:
    count = sum(
        1 for p in pairs
        if p["group"] == group_name
    )

    print(f"{group_name:15}: {count}")

print("\nIMPORTANT:")
print("Do not regenerate this file after training starts.")
