# MC-2 — Member 4: Dataset preparation and model training

## Objective
Adapt pretrained DeepFilterNet3 to military-like acoustic noise while preserving speech. Prepare independent held-out samples for Members 5 and 6.

## Steps
1. Install Python dependencies: `pip install -r requirements.txt`.
2. Collect licensed clean speech and recorded noise WAV files. Arrange them under `source/clean/` and `source/noise/{gunfire,artillery,rotor,vehicle,wind}/`.
3. Ensure each source file represents an independent recording; keep all clips from the same speaker/session or original recording together. The script splits by file, so manually curate sources to avoid speaker/session leakage before running it. At least three independent files per group are required.
4. Run `python dataset_preparation.py --source source --out prepared`.
5. Inspect `prepared/manifest.csv` and listen to paired clean/noisy files. The script produces 48 kHz mixtures at -5, 0, 5 and 10 dB with a shared anti-clipping scale.
6. Convert training and validation audio to the dataset format required by your installed DeepFilterNet training version. Use its official training tools and pretrained DFN3 checkpoint. See model_training.md.
7. Save actual configuration, checkpoint and training logs. Share the selected model with Member 1 and untouched test set with Members 5 and 6.

## Status
Dataset preparation code and proposed experiment settings supplied. Actual source collection, dataset generation and fine-tuning for this package have not been verified. Existing project checkpoints may be reused if their provenance and split are documented.

## Commit message
Prepare military noise dataset and fine-tune DeepFilterNet3
