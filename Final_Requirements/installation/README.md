# AI Defence Sound Shield (ADSS)
HEXAHACK | HWA26-M76K | HackWithAditya 2026

Real-time speech enhancement prototype using DeepFilterNet3, push-to-talk, secure role-based access and offline English speech transcription with Hindi and Telugu translation.

## Installation
Target: Ubuntu/WSL with Python 3.12 for audio/ASR, compatible Python for FastAPI, working audio devices and internet access for initial model downloads. Install system dependencies with `sudo apt install ffmpeg curl iproute2 libportaudio2 libsndfile1 util-linux` and install Python/venv support appropriate to your distribution.

Merge these files into the existing ADSS_FINAL project root, preserving application modules, tests and benchmark assets. The deployment also needs `~/SIH_ANC/LIVECOM_COPY` (DeepFilterNet3 source and ONNX model assets). This package does not contain those assets or the current integrated application source.

```bash
bash setup.sh
```

For first-time account creation:
```bash
(cd incoming_modules/M3 && .venv/bin/python seed_users.py)
```
Choose private passwords. Never commit them or the generated secrets. Dependency lists are bootstrap lists, not verified lockfiles; export exact versions from the working environments for reproducibility.

## Run
```bash
bash start.sh
```
Select 1 and open http://127.0.0.1:8000. Select 2 for tests, 3 for benchmark, 4 for report, 5 to exit. Stop existing audio servers before launching. The encrypted peer call is a separate process; avoid competing for the same audio device.

## Configuration
`incoming_modules/M3/.env`: JWT_SECRET (random, at least 32 characters), JWT_EXPIRY_MINUTES (120 by default). The existing bridge uses `.ml_token` in the same folder; migration to .env remains pending. Audio model path and Python environment are set in the existing `ptt_asr_secure/run.sh`. Audio uses 48 kHz, 512-sample frames. Local backend port 8000; internal engine port 8765. Do not expose these loopback development services directly to the network.

## Tests
```bash
bash test.sh
```
This reproduces the earlier M2/M4/PTT/ASR suite, not complete coverage of the new secure multilingual code. Option 3 runs the recorded-audio benchmark. Option 4 may contain generated demonstration figures; do not use them as measured evidence.

## Architecture and verification
See [architecture](docs/ARCHITECTURE.md) and [verification](docs/VERIFICATION.md). Shell syntax checked for this package; fresh-machine installation and full integration execution remain to be verified.
