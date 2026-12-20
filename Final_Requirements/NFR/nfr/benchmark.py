import time
import json
import numpy as np
import soundfile as sf
from pathlib import Path
from deepfilter_stream.model import DeepFilterModel

RATE = 48000
FRAME = 512

folder = Path.home() / "ADSS_FINAL/evaluation/wer/dataset/noisy"
files = sorted(folder.glob("*.wav"))

if not files:
    raise RuntimeError("No test audio found")

path = files[0]
audio, sr = sf.read(path, dtype="float32")

assert sr == RATE
assert audio.ndim == 1

model = DeepFilterModel()
stream = model.new_stream()

# Warm up the model
for _ in range(20):
    stream.process_frame(np.zeros(FRAME, dtype=np.float32))

stream = model.new_stream()
times = []

for i in range(0, len(audio), FRAME):
    frame = audio[i:i + FRAME]

    if len(frame) < FRAME:
        frame = np.pad(frame, (0, FRAME - len(frame)))

    start = time.perf_counter()
    stream.process_frame(frame)
    times.append(time.perf_counter() - start)

times = np.array(times)
duration = len(audio) / RATE
rtf = float(times.sum() / duration)
deadline = FRAME / RATE

report = {
    "test_audio": path.name,
    "audio_duration_s": round(duration, 3),
    "frames": len(times),
    "average_processing_ms": round(float(times.mean()*1000), 3),
    "p95_processing_ms": round(float(np.percentile(times, 95)*1000), 3),
    "maximum_processing_ms": round(float(times.max()*1000), 3),
    "frame_deadline_ms": round(deadline*1000, 3),
    "deadline_misses": int(np.sum(times > deadline)),
    "rtf": round(rtf, 4),
    "rtf_result": "PASS" if rtf < 1 else "FAIL"
}

print("\n===== ADSS PERFORMANCE BENCHMARK =====")
for key, value in report.items():
    print(f"{key}: {value}")

output = Path.home() / "ADSS_FINAL/nfr/performance_report.json"
output.write_text(json.dumps(report, indent=4))

print("\nReport saved:", output)
