"""Initial audio I/O prototype. Default processing is identity (no enhancement)."""
import argparse
import time
import numpy as np

def identity(frame):
    return frame.copy()

def run(input_device, output_device, process=identity, block=512):
    import sounddevice as sd
    durations = []
    flags = []
    def callback(indata, outdata, frames, timing, status):
        start = time.perf_counter()
        if status:
            flags.append(str(status))
        result = np.asarray(process(indata[:, 0]), dtype=np.float32)
        if result.shape != (frames,):
            raise sd.CallbackAbort
        outdata[:, 0] = np.clip(result, -1, 1)
        durations.append((time.perf_counter()-start)*1000)
    try:
        with sd.Stream(device=(input_device, output_device), samplerate=48000,
                       blocksize=block, channels=1, dtype='float32', callback=callback):
            print('Audio stream active. Ctrl+C to stop. Default is RAW loopback.')
            while True:
                sd.sleep(1000)
    except KeyboardInterrupt:
        pass
    if durations:
        print('Callback p50/p95 ms:', np.percentile(durations, [50,95]))
    print('Audio status events:', len(flags))

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--input', type=int, required=True)
    p.add_argument('--output', type=int, required=True)
    p.add_argument('--block', type=int, default=512)
    a = p.parse_args()
    run(a.input, a.output, block=a.block)
