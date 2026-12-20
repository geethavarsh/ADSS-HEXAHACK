import numpy as np
import sounddevice as sd
import queue
import threading
import time

from scipy.signal import butter, sosfilt
from deepfilter_stream import DeepFilterModel

RATE = 48000
FRAME = 512

INPUT = "RDPSource"
OUTPUT = "RDPSink"

print("Loading LiveCom V2...")

model = DeepFilterModel()
stream = model.new_stream(atten_lim_db=None)

in_q = queue.Queue(maxsize=8)
out_q = queue.Queue(maxsize=8)

stop = threading.Event()

# Low-frequency noise removal
sos = butter(2, 70, btype="highpass",
             fs=RATE, output="sos")

zi = np.zeros((sos.shape[0], 2))

gain = 1.0
gate = 1.0
rms_smooth = 0.0

def enhance(x):
    global zi, gain, gate, rms_smooth

    # Input filtering
    x, zi = sosfilt(sos, x, zi=zi)
    x = x.astype(np.float32)

    # Pretrained DeepFilterNet3
    y = stream.process(x, RATE)

    if not y.size:
        return y

    y = np.nan_to_num(y, nan=0.0,
                      posinf=0.0, neginf=0.0)

    rms = np.sqrt(np.mean(y*y) + 1e-10)

    rms_smooth = 0.85*rms_smooth + 0.15*rms

    # Gentle residual noise suppression
    target_gate = np.clip(
        rms_smooth / 0.006, 0.25, 1.0
    )

    old_gate = gate
    gate = 0.85*gate + 0.15*target_gate

    y *= np.linspace(old_gate, gate, y.size)

    # Adaptive speech gain
    old_gain = gain

    if rms_smooth > 0.006:
        target_gain = np.clip(
            0.08 / rms_smooth, 0.8, 3.0
        )
    else:
        target_gain = 1.0

    gain = 0.95*gain + 0.05*target_gain

    y *= np.linspace(old_gain, gain, y.size)

    # Soft peak limiting
    peak = np.max(np.abs(y))

    if peak > 0.9:
        y *= 0.9 / peak

    return y.astype(np.float32)


def worker():
    count = 0
    total = 0.0

    while not stop.is_set():

        try:
            x = in_q.get(timeout=0.1)
        except queue.Empty:
            continue

        start = time.perf_counter()

        y = enhance(x)

        elapsed = time.perf_counter() - start

        total += elapsed
        count += 1

        if y.size == FRAME:

            try:
                out_q.put_nowait(y)

            except queue.Full:
                try:
                    out_q.get_nowait()
                except queue.Empty:
                    pass

                try:
                    out_q.put_nowait(y)
                except queue.Full:
                    pass

        if count % 94 == 0:

            print(
                f"LIVE | "
                f"Processing: {total/count*1000:.2f} ms | "
                f"Gain: {gain:.2f}x | "
                f"Queue: {in_q.qsize()}"
            )


def callback(indata, outdata, frames,
             time_info, status):

    outdata.fill(0)

    try:
        in_q.put_nowait(indata[:, 0].copy())

    except queue.Full:
        try:
            in_q.get_nowait()
        except queue.Empty:
            pass

        try:
            in_q.put_nowait(indata[:, 0].copy())
        except queue.Full:
            pass

    try:
        y = out_q.get_nowait()
        outdata[:, 0] = y
    except queue.Empty:
        pass


thread = threading.Thread(
    target=worker,
    daemon=True
)

thread.start()

try:
    with sd.Stream(
        samplerate=RATE,
        blocksize=FRAME,
        dtype="float32",
        channels=1,
        device=(INPUT, OUTPUT),
        callback=callback
    ):

        print("==============================")
        print(" ADSS - LIVECOM V2 ACTIVATED")
        print("==============================")
        print("DFN3: Enabled")
        print("Residual Suppression: Enabled")
        print("Adaptive Gain: Enabled")
        print("Peak Protection: Enabled")
        print("Press Ctrl+C to stop")

        while thread.is_alive():
            time.sleep(0.5)

except KeyboardInterrupt:
    print("\nStopping LiveCom V2...")

finally:
    stop.set()
    thread.join(timeout=2)

