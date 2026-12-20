from pathlib import Path
import re

folder = Path.home() / "SIH_ANC/rescue_data/Task_ASR/audio_files/noisy"

ids = set()

for file in folder.glob("*.wav"):
    if "chopper-noise" in file.name.lower():
        match = re.search(r"fileid_(\d+)", file.name, re.IGNORECASE)

        if match:
            ids.add(int(match.group(1)))

ids = sorted(ids)

output = Path.home() / "SIH_ANC/rescue_chopper_dataset/lists/chopper_ids.txt"
output.parent.mkdir(parents=True, exist_ok=True)

with open(output, "w") as f:
    for i in ids:
        f.write(f"{i}\n")

print("Chopper IDs found:", len(ids))
print("First 20 IDs:", ids[:20])
print("Saved to:", output)
