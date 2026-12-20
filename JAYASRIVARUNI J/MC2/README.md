# MC-2 Member 6 — ASR research and evaluation
Status: IN PROGRESS (team-reported). Speech-to-text integration is ongoing. Model comparison, speed, latency and recognition quality are being investigated. No project benchmark values are available yet.

## Steps
1. Review ASR models in asr_research.md and references.md.
2. Obtain paired noisy/enhanced recordings and verified reference transcripts from the held-out dataset.
3. Install Python dependencies: `pip install -r requirements.txt`. Install FFmpeg separately and ensure it is on PATH.
4. Copy manifest_template.csv to manifest.csv and enter actual paths and transcripts. Paths are relative to the manifest directory.
5. Run `python wer_evaluation.py manifest.csv --model base --output wer_results.csv`.
6. Repeat with tiny and small on the same hardware, using separate output filenames. Record CPU/GPU, model, language and settings. First run may download weights; exclude model loading from transcription timing.
7. Compare corpus WER and real-time factor; verify relative WER reduction >=20% for the selected model. Do not tune on the held-out set.
8. Integrate speech-to-text only after offline evaluation; measure streaming latency separately.

The Python script is a proposed offline prototype, not a completed live integration. No audio or model weights are included.

Suggested commit: Research ASR models and prepare WER and speed evaluation prototype
