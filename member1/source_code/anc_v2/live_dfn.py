import subprocess
import numpy as np
import torch
import torchaudio
from df.enhance import init_df, enhance

CAPTURE_RATE = 44100
DFN_RATE = 48000
CHUNK_SEC = 0.5

capture_samples = int(CAPTURE_RATE * CHUNK_SEC)

print("Loading DeepFilterNet3...")
result = init_df()
model = result[0]
df_state = result[1]

print("Model loaded.")
print("Starting live DFN processing...")
print("Earbud mic -> DFN3 -> laptop speaker")
print("Press Ctrl+C to stop.")

rec = subprocess.Popen(
    [
        "parec",
        "--device=RDPSource",
        f"--rate={CAPTURE_RATE}",
        "--channels=1",
        "--format=s16le",
        "--latency-msec=100",
    ],
    stdout=subprocess.PIPE,
    bufsize=0
)

play = subprocess.Popen(
    [
        "paplay",
        "--device=RDPSink",
        "--raw",
        f"--rate={CAPTURE_RATE}",
        "--channels=1",
        "--format=s16le",
        "--latency-msec=100",
    ],
    stdin=subprocess.PIPE,
    bufsize=0
)

try:
    while True:
        raw = rec.stdout.read(capture_samples * 2)

        if len(raw) < capture_samples * 2:
            continue

        x = np.frombuffer(raw, dtype=np.int16).astype(np.float32)
        x = x / 32768.0

        audio = torch.from_numpy(x).unsqueeze(0)

        audio_48 = torchaudio.functional.resample(
            audio,
            CAPTURE_RATE,
            DFN_RATE
        )

        with torch.no_grad():
            enhanced = enhance(
                model,
                df_state,
                audio_48
            )

        enhanced_44 = torchaudio.functional.resample(
            enhanced.cpu(),
            DFN_RATE,
            CAPTURE_RATE
        )

        y = enhanced_44.squeeze().numpy()
        y = np.clip(y, -1.0, 1.0)
        y16 = (y * 32767).astype(np.int16)

        play.stdin.write(y16.tobytes())

except KeyboardInterrupt:
    print("\nStopping...")

finally:
    rec.terminate()
    play.terminate()

print("Stopped.")
