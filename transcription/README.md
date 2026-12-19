\# ADSS – Live Speech Transcription



\## Overview



This module converts continuous audio streams into text using Faster Whisper. It is designed to receive enhanced speech from the DeepFilterNet3 noise suppression pipeline.



\## Technologies Used



\- Python

\- Faster Whisper Small

\- CTranslate2 INT8 CPU inference

\- NumPy and SciPy

\- SoundDevice

\- Pytest

\- Multithreading and bounded audio queues



\## Processing Pipeline



Audio Input → 512-Sample Frames → Audio Queue → 4-Second Audio Chunks → Resampling (48 kHz to 16 kHz) → Whisper ASR → Text Output



\## Features



\- Continuous speech-to-text conversion

\- Offline speech recognition after model setup

\- CPU-based inference

\- Background thread processing

\- Audio input validation

\- Silence detection

\- Queue overflow handling

\- Timestamped transcript events

\- Callback interface for backend integration



\## Installation



Install the required dependencies:



```bash

python -m pip install -r requirements.txt

```



Download and initialize the Whisper model once:



```bash

python -c "from faster\_whisper import WhisperModel; WhisperModel('small', device='cpu', compute\_type='int8')"

```



\## Recorded Audio Testing



```bash

python demo\_wav.py path/to/audio.wav

```



\## Live Microphone Testing



List available audio devices:



```bash

python -m sounddevice

```



Run the microphone demo using the appropriate device index:



```bash

python demo\_mic.py --device 14

```



Press Ctrl+C to stop the application.



\## Automated Testing



```bash

python -m pytest tests -v

```



\## Observed Test Results



| Parameter | Result |

|---|---|

| Operating system | Windows |

| Python version | 3.13.15 |

| ASR model | Whisper Small |

| Computation | CPU INT8 |

| Input sample rate | 48000 Hz |

| Frame size | 512 samples |

| Audio chunk duration | 4 seconds |

| Average live ASR processing time | 1.58 seconds |

| Dropped frames during live test | 0 |

| Automated tests | 9/9 passed |

| Test execution time | 2.66 seconds |

| Dependency verification | Passed |



\## DeepFilterNet3 Integration



The transcription module provides three main methods:



\- `start()` – Starts the transcription worker.

\- `submit\_frame()` – Accepts 512 mono float32 audio samples at 48 kHz.

\- `stop()` – Stops the transcription worker.



The enhancement pipeline should submit its processed audio frames to the transcription module. Speech recognition runs in a separate background thread.



\## Limitations and Pending Integration



\- Background noise affects speech recognition accuracy.

\- Fixed audio chunks may split words or sentences.

\- Transcription processing time is separate from audio communication latency.

\- Actual DeepFilterNet3 integration is pending.

\- Enhanced speech accuracy and WER improvement must be evaluated.

\- Linux and Python 3.12 compatibility must be verified on the target ML laptop.

\- Frontend transcript display integration is pending.



\## Privacy



Speech recognition runs locally after the model is downloaded. The module does not save raw audio or transcripts to files by default. Transcript output is displayed in the terminal and can be passed to an authorized backend through the callback interface.

