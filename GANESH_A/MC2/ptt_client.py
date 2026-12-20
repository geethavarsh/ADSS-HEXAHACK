"""Local PTT audio demo. Supply Member 1's streaming processor as module:function."""
import argparse
import importlib
import threading
import numpy as np
from bypass_toggle import select_audio

def route(original, enhanced, transmitting, enabled):
    return select_audio(original, enhanced, enabled) if transmitting else np.zeros_like(original)

def main():
    import sounddevice as sd
    p = argparse.ArgumentParser()
    p.add_argument('--processor', required=True, help='module:function accepting a mono float32 frame at 48 kHz')
    p.add_argument('--input-device', type=int)
    p.add_argument('--output-device', type=int)
    a = p.parse_args()
    module, function = a.processor.split(':', 1)
    process = getattr(importlib.import_module(module), function)
    transmitting = threading.Event()
    enabled = threading.Event(); enabled.set()
    errors = []
    def callback(indata, outdata, frames, time_info, status):
        try:
            original = indata[:, 0].copy()
            enhanced = np.asarray(process(original.copy()), dtype=np.float32)
            outdata[:, 0] = route(original, enhanced, transmitting.is_set(), enabled.is_set())
            if status: errors.append(str(status))
        except Exception as exc:
            outdata.fill(0); errors.append(str(exc))
    print('Commands: t = start transmission, s = stop, b = toggle bypass, q = quit')
    with sd.Stream(samplerate=48000, blocksize=512, channels=1, dtype='float32', device=(a.input_device,a.output_device), callback=callback):
        while True:
            cmd = input('> ').strip().lower()
            if cmd == 't': transmitting.set(); print('Transmission ON')
            elif cmd == 's': transmitting.clear(); print('Transmission OFF')
            elif cmd == 'b':
                if enabled.is_set(): enabled.clear()
                else: enabled.set()
                print('Enhancement ON' if enabled.is_set() else 'Bypass ON')
            elif cmd == 'q': break
    print('Audio status/errors:', errors[:20])

if __name__ == '__main__': main()
