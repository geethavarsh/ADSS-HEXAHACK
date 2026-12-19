from pathlib import Path
import shutil
import random

base = Path.home() / "SIH_ANC"

ids_file = base / "rescue_chopper_dataset/lists/chopper_ids.txt"
source = base / "rescue_data/Task_ASR/audio_files/noise"

train_dir = base / "rescue_chopper_dataset/noise/train"
valid_dir = base / "rescue_chopper_dataset/noise/valid"
test_dir = base / "rescue_chopper_dataset/noise/test"

for folder in [train_dir, valid_dir, test_dir]:
    folder.mkdir(parents=True, exist_ok=True)

with open(ids_file) as f:
    ids = [int(x.strip()) for x in f if x.strip()]

random.seed(42)
random.shuffle(ids)

# 80% train, 10% validation, 10% test
n = len(ids)

train_ids = ids[:int(0.8*n)]
valid_ids = ids[int(0.8*n):int(0.9*n)]
test_ids = ids[int(0.9*n):]

def copy_files(id_list, destination):
    copied = 0
    missing = 0

    for file_id in id_list:
        src = source / f"noise_fileid_{file_id}.wav"

        if src.exists():
            shutil.copy2(src, destination / src.name)
            copied += 1
        else:
            missing += 1

    return copied, missing

tr, tr_missing = copy_files(train_ids, train_dir)
va, va_missing = copy_files(valid_ids, valid_dir)
te, te_missing = copy_files(test_ids, test_dir)

print("===== CHOPPER DATASET =====")
print("Unique chopper IDs:", n)

print("\nTrain:", tr, "Missing:", tr_missing)
print("Validation:", va, "Missing:", va_missing)
print("Test:", te, "Missing:", te_missing)
