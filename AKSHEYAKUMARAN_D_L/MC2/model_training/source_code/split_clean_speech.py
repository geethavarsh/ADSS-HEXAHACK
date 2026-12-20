from pathlib import Path
import random
import shutil

base = Path.home() / "SIH_ANC"

source = base / "rescue_data/Task_ASR/audio_files/clean"
output = base / "rescue_chopper_dataset/speech"

train_dir = output / "train"
valid_dir = output / "valid"
test_dir = output / "test"

for folder in [train_dir, valid_dir, test_dir]:
    folder.mkdir(parents=True, exist_ok=True)

files = list(source.glob("*.wav"))

random.seed(42)
random.shuffle(files)

n = len(files)

train_end = int(0.8 * n)
valid_end = int(0.9 * n)

train = files[:train_end]
valid = files[train_end:valid_end]
test = files[valid_end:]

def copy_files(files, destination):
    for f in files:
        shutil.copy2(f, destination / f.name)

copy_files(train, train_dir)
copy_files(valid, valid_dir)
copy_files(test, test_dir)

print("===== CLEAN SPEECH SPLIT =====")
print("Total:", n)
print("Train:", len(train))
print("Validation:", len(valid))
print("Test:", len(test))
