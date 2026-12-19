
import sounddevice as sd
import argparse
from transcription import Transcriber

SAMPLE_RATE = 48000
FRAME_SIZE = 512

parser = argparse.ArgumentParser()
parser.add_argument("--device", type=int, default=14)
args = parser.parse_args()

transcriber = Transcriber(
    model_size="small",
    language="en",
    chunk_seconds=4
)

def audio_callback(indata, frames, time_info, status):

    if status:
        print("Audio status:", status)

    mono_audio = indata[:, 0]

    transcriber.submit_frame(
        mono_audio,
        sample_rate=SAMPLE_RATE
    )

try:
    transcriber.start()

    with sd.InputStream(
        device=args.device,
        samplerate=SAMPLE_RATE,
        channels=2,
        dtype="float32",
        blocksize=FRAME_SIZE,
        callback=audio_callback
    ):

        print("\n================================")
        print(" ADSS - LIVE TRANSCRIPTION TEST")
        print("================================")
        print("Sample rate : 48000 Hz")
        print("Frame size  : 512 samples")
        print("Model       : Whisper Small")
        print("Mode        : Offline")
        print("================================")
        print("\nLISTENING...")
        print("Press Ctrl+C to stop.\n")

        while True:
            sd.sleep(100)

except KeyboardInterrupt:
    print("\nStopping microphone capture...")

finally:
    transcriber.stop()
    print("LIVE MICROPHONE TEST COMPLETED")
