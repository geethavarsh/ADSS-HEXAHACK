import numpy as np
import pytest

from communication.audio_format import encode_frame, decode_frame


def test_audio_conversion():
    frame = np.linspace(-0.8, 0.8, 512, dtype=np.float32)

    encoded = encode_frame(frame)
    decoded = decode_frame(encoded)

    assert len(encoded) == 1024
    assert decoded.shape == (512,)
    assert decoded.dtype == np.float32
    assert np.allclose(frame, decoded, atol=1/32768)


def test_invalid_frame_size():
    with pytest.raises(ValueError):
        encode_frame(np.zeros(256))


def test_invalid_audio_samples():
    frame = np.zeros(512, dtype=np.float32)
    frame[0] = np.nan

    with pytest.raises(ValueError):
        encode_frame(frame)


def test_invalid_payload():
    with pytest.raises(ValueError):
        decode_frame(bytes(100))


def test_audio_clipping():
    frame = np.full(512, 2.0, dtype=np.float32)
    decoded = decode_frame(encode_frame(frame))

    assert np.all(decoded <= 1.0)
    assert np.all(decoded >= -1.0)
