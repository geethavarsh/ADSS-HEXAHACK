"""Select original or enhanced audio without changing frame dimensions."""
import numpy as np

def select_audio(original, enhanced, enabled):
    if original.shape != enhanced.shape:
        raise ValueError('Audio frame shapes must match')
    return enhanced if enabled else original
