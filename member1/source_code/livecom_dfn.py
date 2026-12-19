import subprocess
import numpy as np
import onnxruntime as ort
import signal
import sys
import time

MODEL = "dfn3-512-v1/denoiser_model.onnx"
STATES_FILE = "dfn3-512-v1/initial_states.npz"

CAPTURE_DEVICE = "hw:3,0"
PLAYBACK_DEVICE = "plughw:2,0"

RATE = 48000
FRAME = 512

running = True

def stop(sig=None, frame=None):
    global running
    running = False

signal.signal(signal.SIGINT, stop)
signal.signal(signal.SIGTERM, stop)

print("================================")
print(" Raspberry Pi DFN3 LiveCom")
print("================================")
print("Loading DFN3...")

session = ort.InferenceSession(
    MODEL,
    providers=["CPUExecutionProvider"]
)

inputs = session.get_inputs()

with np.load(STATES_FILE) as z:
    states = {
        name: z[name].astype(np.float32)
        for name in z.files
    }

print("DFN3 loaded")
print("States:", len(states))

# arecord:
# 48 kHz, signed 32-bit, stereo
capture = subprocess.Popen(
    [
        "arecord",
        "-q",
        "-D", CAPTURE_DEVICE,
        "-f", "S32_LE",
        "-r", str(RATE),
        "-c", "2",
        "-t", "raw"
    ],
    stdout=subprocess.PIPE,
    bufsize=0
)

# aplay:
# output 16-bit stereo to headphones
playback = subprocess.Popen(
    [
        "aplay",
        "-q",
        "-D", PLAYBACK_DEVICE,
        "-f", "S16_LE",
        "-r", str(RATE),
        "-c", "2",
        "-t", "raw"
    ],
    stdin=subprocess.PIPE,
    bufsize=0
)

# 512 samples × 2 channels × 4 bytes
BYTES_PER_BLOCK = FRAME * 2 * 4

print("")
print("LIVE PROCESSING STARTED")
print("Mic :", CAPTURE_DEVICE)
print("Out :", PLAYBACK_DEVICE)
print("Rate:", RATE)
print("")
print("Speak into the microphone.")
print("Press Ctrl+C to stop.")
print("")

processed = 0
start_time = time.time()

try:

    while running:

        data = capture.stdout.read(BYTES_PER_BLOCK)

        if not data or len(data) != BYTES_PER_BLOCK:
            continue

        # S32 stereo
        x = np.frombuffer(
            data,
            dtype="<i4"
        ).reshape(-1, 2)

        # Working microphone = channel 0
        mono = x[:, 0].astype(np.float32)

        # Normalize signed 32-bit PCM
        mono /= 2147483648.0

        # DFN3 input
        feed = {
            inputs[0].name: mono
        }

        # Current recurrent states
        for inp in inputs[1:]:
            feed[inp.name] = states[inp.name]

        outputs = session.run(None, feed)

        # Enhanced 512-sample frame
        enhanced = np.asarray(
            outputs[0],
            dtype=np.float32
        ).reshape(-1)

        # Update all recurrent states
        for inp, new_state in zip(
            inputs[1:],
            outputs[1:]
        ):
            states[inp.name] = np.asarray(
                new_state,
                dtype=np.float32
            )

        enhanced = np.nan_to_num(
            enhanced,
            nan=0.0,
            posinf=1.0,
            neginf=-1.0
        )

        enhanced = np.clip(
            enhanced,
            -0.95,
            0.95
        )

        # Float → signed 16-bit
        pcm = (
            enhanced * 32767.0
        ).astype("<i2")

        # Duplicate mono DFN output to L + R
        stereo = np.column_stack(
            (pcm, pcm)
        ).astype("<i2")

        playback.stdin.write(
            stereo.tobytes()
        )

        processed += 1

        # Print status about once per second
        if processed % 94 == 0:

            elapsed = time.time() - start_time

            print(
                f"LIVE | frames={processed} | "
                f"time={elapsed:.1f}s | "
                f"peak={np.max(np.abs(enhanced)):.3f}"
            )

except KeyboardInterrupt:
    pass

finally:

    print("")
    print("Stopping LiveCom...")

    try:
        capture.terminate()
    except:
        pass

    try:
        playback.stdin.close()
    except:
        pass

    try:
        playback.terminate()
    except:
        pass

    print("LiveCom stopped.")

