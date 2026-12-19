# Integration handover
Source module is already in main under transcription/. Preserve the working DeepFilterNet3 environment. Windows Python 3.13 dependencies were tested; target WSL Python 3.12 compatibility must be checked before installing. Prefer an isolated environment if dependency conflicts arise.

## Setup
```bash
python -m pip install -r requirements.txt
python -c "from faster_whisper import WhisperModel; WhisperModel('small', device='cpu', compute_type='int8')"
python -m pytest tests -v
```
Run from the transcription module directory. Model download requires initial network access; subsequent local cached inference is offline.

## Proposed interface (illustrative, not executed against ML pipeline)
```python
from transcription import Transcriber

def on_transcript(event):
    # Forward to the authorized backend using a thread-safe bridge.
    pass

asr = Transcriber(callback=on_transcript)
asr.start()
# In the existing enhancement pipeline, submit each enhanced mono frame:
# asr.submit_frame(enhanced_frame, sample_rate=48000)
# Stop audio producer first, then:
# asr.stop()
```
Do not open a second microphone for integrated mode. Use contiguous enhanced float32 mono frames of 512 samples at 48 kHz. Check submit_frame return value for queue overflow. Avoid blocking the audio callback. Route events to authorized session users only, using the backend's thread-safe event bridge; render text as textContent, not HTML. The current module prints transcript text to console: disable that in integrated mode before sensitive testing. No transcript persistence by default.

## Acceptance checklist (pending)
- Verify target dependencies and offline model cache.
- Test actual enhanced frames and live transcript display.
- Verify audio performance is not degraded by ASR.
- Measure transcript delay and paired noisy/enhanced WER.
- Verify role/session access and actual connection status.
- Test quiet speech, queue gaps and shutdown behavior.
