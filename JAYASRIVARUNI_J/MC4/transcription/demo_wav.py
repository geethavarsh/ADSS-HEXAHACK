
import sys
import time
import numpy as np
from scipy.io.wavfile import read
from scipy.signal import resample_poly
from math import gcd
from transcription import Transcriber

if len(sys.argv) != 2:
    print("Usage: python demo_wav.py audio.wav")
    sys.exit(1)

file_path = sys.argv[1]

sample_rate, audio = read(file_path)

if audio.dtype == np.int16:
    audio = audio.astype(np.float32) / 32768.0
elif audio.dtype == np.int32:
    audio = audio.astype(np.float32) / 2147483648.0
elif audio.dtype == np.uint8:
    audio = (audio.astype(np.float32) - 128) / 128
else:
    audio = audio.astype(np.float32)

if audio.ndim == 2:
    audio = audio.mean(axis=1)

if sample_rate != 48000:
    factor = gcd(sample_rate, 48000)

    audio = resample_poly(
        audio,
        48000 // factor,
        sample_rate // factor
    ).astype(np.float32)

print("Audio file:", file_path)
print("Duration:", round(len(audio) / 48000, 2), "seconds")

transcriber = Transcriber(
    model_size="small",
    language="en",
    chunk_seconds=4
)

transcriber.start()

print("\nSending audio frames...\n")

start = time.monotonic()

try:
    for i in range(0, len(audio), 512):

        frame = audio[i:i + 512]

        if len(frame) < 512:
            frame = np.pad(
                frame, (0, 512 - len(frame))
            )

        transcriber.submit_frame(
            frame, sample_rate=48000
        )

        target = start + (i + 512) / 48000

        time.sleep(
            max(0, target - time.monotonic())
        )

finally:
    transcriber.stop()

print("\nWAV TEST COMPLETED")
