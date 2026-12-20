"""Measure delay between two simultaneously recorded channels of a test recording."""
import argparse
import numpy as np
from scipy.io import wavfile
from scipy.signal import correlate, correlation_lags

def delay_ms(reference, response, rate, max_ms=500):
    a = np.asarray(reference, dtype=float); b = np.asarray(response, dtype=float)
    a -= a.mean(); b -= b.mean()
    if not np.any(a) or not np.any(b):
        raise ValueError('Both channels must contain a test signal')
    corr = correlate(b, a, method='fft')
    lags = correlation_lags(len(b), len(a))
    valid = (lags >= 0) & (lags <= rate*max_ms/1000)
    return float(lags[valid][np.argmax(np.abs(corr[valid]))]*1000/rate)

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('recording'); a = p.parse_args()
    rate, data = wavfile.read(a.recording)
    if data.ndim != 2 or data.shape[1] != 2:
        raise ValueError('Expected stereo recording: reference and output')
    print(f'Estimated delay: {delay_ms(data[:,0], data[:,1], rate):.3f} ms')
