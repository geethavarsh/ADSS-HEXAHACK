# Technical research and design rationale
Automatic speech recognition (ASR) converts speech into text. It is different from noise suppression (which improves audio) and encryption (which protects audio in transit).

## Candidate tools
| Option | Design consideration |
|---|---|
| Vosk | Offline recognition and streaming API; candidate listed in the plan |
| Faster Whisper | Whisper inference through CTranslate2; CPU INT8 and multilingual model options |
| Whisper Base | Tried locally; recognition was poor on the available recordings |
| Whisper Small | Selected after local trials; accuracy still imperfect |

Vosk was not benchmarked against Faster Whisper. Small was not proven faster than Base. CPU INT8 was selected to limit computational cost; memory and CPU usage were not measured for this module.

## Signal processing
The enhancement interface uses mono float32 audio at 48,000 samples/s, 512 samples/frame. A frame represents 10.67 ms. Whisper receives 16 kHz audio. SciPy resample_poly with factors 1 and 3 performs the conversion with filtering. Frames are accumulated into four-second chunks (192,000 samples before resampling, 64,000 after). A bounded queue separates audio submission from inference. The worker skips chunks with RMS below 0.003; this heuristic may reject quiet speech.

```mermaid
flowchart TD
 A[Enhanced audio: proposed integration] --> B[512 sample mono frames]
 B --> C[Bounded queue]
 C --> D[Four second chunks]
 D --> E[Silence check and 48 to 16 kHz resampling]
 E --> F[Faster Whisper Small CPU INT8]
 F --> G[Timestamped text event]
 G --> H[Terminal demo tested]
 G --> I[Authorized dashboard pending]
```

The fixed chunks can split words. ASR inference duration is not end-to-end audio latency. Initial text can arrive after chunk accumulation plus inference and scheduling delay. No claim of sub-40-ms transcription is made.
