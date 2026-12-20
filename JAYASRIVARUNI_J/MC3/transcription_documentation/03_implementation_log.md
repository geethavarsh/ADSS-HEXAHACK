# Implementation and troubleshooting log
Development environment: Windows CMD, Python 3.13.15, isolated virtual environment.

## 1. Environment setup
```cmd
py --version
py -0p
mkdir ADSS_Transcription
cd ADSS_Transcription
py -3.13 -m venv .venv
.venv\Scripts\activate
python -m pip install faster-whisper numpy scipy sounddevice pytest
```
Python launcher was used because the global python command pointed to a Store alias. The Base model was downloaded and loaded, then Small was downloaded and tested with CPU INT8. Offline cached loading was verified.

## 2. Audio capture and debugging
Initial 16 kHz MME recordings were silent or weak. A headset recording had a peak of 79 in int16 units. Windows microphone settings and device enumeration were checked using `python -m sounddevice`. The working device was the Realtek microphone array via WASAPI, index 14 on this machine, 48 kHz stereo. A 10-second test showed peaks of 11097 in both channels and audible speech. Device indices are machine-specific.

Direct WAV decoding through Faster Whisper raised `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. The workaround was to read WAV samples with scipy.io.wavfile, normalize integer samples to float32 and pass a 16 kHz NumPy array to the model. This avoids the failing file decoder path, not a general PyAV fix.

## 3. Recognition tuning
Base recognition was poor. Small CPU INT8 was tried. Peak normalization and VAD produced repeated hallucinated text in one trial. The tested configuration used beam size 5, temperature 0, disabled VAD and previous-text conditioning, repetition penalty 1.2 and no-repeat n-gram size 3. These are trial settings, not an optimized benchmark.

## 4. Reusable module
Created transcription.py with Transcriber.start(), submit_frame(), stop(), background worker, bounded queue (500 frames), frame copying, shape/rate/finite-value validation, silence gate, resampling and timestamped callback events. Created demo_wav.py for paced WAV input and demo_mic.py for local microphone capture. The microphone demo is not the intended integrated input.

## 5. Verification and packaging
Compiled the module using `python -m py_compile transcription.py`. Ran WAV and microphone smoke tests, then nine mocked pytest tests. Created requirements.txt, README.md, .gitignore and evidence files. `python -m pip check` returned no broken requirements. Packaged the source for handover.

## 6. Version control
Created feature/live-transcription, copied nine intended files into the common repository, removed duplicate ZIP files and redacted local paths in test evidence. Committed, published, created PR #1 and merged into main. Screenshot showed merge commit 94cd827. No GitHub CI checks were shown.
