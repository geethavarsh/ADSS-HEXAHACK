# Member 5 – RNNoise baseline and performance metrics

## Objective
Compare RNNoise and fine-tuned DeepFilterNet3 on identical held-out speech mixtures. Report PESQ, STOI and SNR improvement. Target: mean PESQ gain >= 0.3 over RNNoise, or explain the measured gap.

## Step-by-step procedure
1. Obtain held-out clean/noisy pairs and the fine-tuned checkpoint from Member 4. Do not use training samples.
2. Run RNNoise and fine-tuned DFN3 on each identical noisy file using their respective inference tools. RNNoise: https://github.com/xiph/rnnoise ; DFN3: https://github.com/Rikorose/DeepFilterNet . Record versions and checkpoint identity. Use the actual fine-tuned checkpoint, not the default pretrained model.
3. Save WAV outputs using identical relative filenames under `heldout/clean`, `heldout/noisy`, `heldout/rnnoise`, `heldout/dfn3`. Category subfolders can be gunfire, artillery, rotor, vehicle and wind. Preserve level and align outputs to clean reference, compensating known processing delay; do not independently normalize outputs. Ensure equal durations.
4. Install dependencies: `python -m pip install -r requirements.txt` (PESQ may require a C compiler).
5. Run `python evaluate_metrics.py heldout --output metrics_results.csv`. The script converts all audio to mono 16 kHz, checks lengths, computes wideband PESQ, STOI and SNR improvement and prints aggregate means and PESQ gain. Equal length does not guarantee alignment; verify it beforehand.
6. Save the terminal output and review per-category results. If gain is below 0.3, investigate residual noise, speech distortion, alignment and checkpoint suitability; report only supported findings.
7. Commit scripts, measured CSV and logs to the shared repository. Do not commit private audio or large checkpoints without permission.

## Completion status
The team reports that RNNoise and fine-tuned DeepFilterNet3 benchmarking, PESQ, STOI, SNR improvement calculations and PESQ target verification have been completed. The measured scores and benchmark logs were not supplied for this archive; attach the original results before presenting quantitative claims. Target verification completion does not establish that the target was met.

## Commit message
Complete RNNoise and DeepFilterNet3 performance evaluation
