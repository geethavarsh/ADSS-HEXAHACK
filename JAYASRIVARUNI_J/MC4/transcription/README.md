# ADSS – Offline Multilingual Speech Transcription

## Overview

This module converts live English speech into English text and translates it into Hindi and Telugu using locally cached AI models. No external translation API is required during inference.

## Processing Pipeline

Headset Microphone → Digital Gain → Audio Resampling → Speech Detection → Faster-Whisper → English Transcript → NLLB Translation → Hindi and Telugu Text

## Technologies Used

- Python 3.13.15
- Faster-Whisper Small INT8
- CTranslate2
- NLLB-200 Distilled 600M
- PyTorch CPU
- Hugging Face Transformers
- NumPy and SciPy
- SoundDevice
- Pytest

## Installation

Create and activate a Python virtual environment.

Install the dependencies:

`python -m pip install -r requirements.txt`

Download the Faster-Whisper model:

`python -c "from faster_whisper import WhisperModel; WhisperModel('small',device='cpu',compute_type='int8')"`

Download the translation model:

`python -c "from transformers import AutoTokenizer,AutoModelForSeq2SeqLM; n='facebook/nllb-200-distilled-600M'; AutoTokenizer.from_pretrained(n,src_lang='eng_Latn'); AutoModelForSeq2SeqLM.from_pretrained(n)"`

Internet access is required for initial dependency installation and model downloads.

## Running the Application

Identify available microphone devices:

`python -m sounddevice`

Start live multilingual transcription:

`python -X utf8 demo_mic.py --device 15`

Device 15 was the tested headset microphone. Device numbers may differ on other computers.

The current microphone demo expects 16 kHz mono input.

Press Ctrl+C to stop the application.

## Audio Configuration

| Parameter | Value |
|---|---|
| Tested microphone | Immortal 171 |
| Microphone sample rate | 16000 Hz |
| Input channels | Mono |
| Digital gain | 3x |
| Internal sample rate | 48000 Hz |
| Internal frame size | 512 samples |
| ASR sample rate | 16000 Hz |
| Input language | English |
| Output languages | English, Hindi and Telugu |

## Live Test Results

Test sentence: Hello, what are you doing?

- English: Hello, what are you doing?
- Hindi: हैलो, आप क्या कर रहे हैं?
- Telugu: హలో, మీరు ఏమి చేస్తున్నారు?

| Performance metric | Measured result |
|---|---|
| ASR processing time | 1.46 seconds |
| Translation processing time | 1.72 seconds |
| Combined computation time | 3.18 seconds |
| Automated tests | 9/9 passed |
| Test execution time | 2.70 seconds |
| Dependency check | No broken requirements |

Combined computation time excludes speech capture, silence detection and queue waiting.

## Automated Testing

Run:

`python -m pytest tests -v`

The nine tests cover audio frame validation, sample rate validation, silence handling, service lifecycle and queue overflow handling.

## Integration Interface

The reusable Transcriber class accepts mono float32 audio at 48000 Hz in frames of 512 samples.

Available methods:

- start()
- submit_frame(frame, sample_rate=48000)
- stop()

The transcript callback can be connected to the main application.

The integrated application should supply enhanced audio from its existing speech enhancement pipeline instead of opening another microphone.

## Limitations

- Translation is currently implemented in the standalone microphone demonstration.
- Full enhanced-audio and dashboard integration requires verification.
- Overall transcription and translation accuracy require larger evaluation datasets.
- The tested dependency configuration is Windows-based. Linux and Raspberry Pi compatibility have not been verified.
- NLLB model usage is subject to its non-commercial research license.
- Model weights and virtual environments are not included in the source package.

## References

- https://github.com/SYSTRAN/faster-whisper
- https://huggingface.co/facebook/nllb-200-distilled-600M
- https://github.com/huggingface/transformers
- https://pytorch.org/