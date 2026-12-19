
import sys
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest

sys.path.insert(
    0, str(Path(__file__).resolve().parents[1])
)

from transcription import Transcriber


@pytest.fixture
def transcriber():

    with patch("transcription.WhisperModel"):
        service = Transcriber()

        yield service

        service.stop()


def test_valid_audio_frame(transcriber):

    transcriber.start()

    frame = np.zeros(512, dtype=np.float32)

    assert transcriber.submit_frame(frame) is True


def test_invalid_frame_size(transcriber):

    transcriber.start()

    frame = np.zeros(256, dtype=np.float32)

    with pytest.raises(ValueError):
        transcriber.submit_frame(frame)


def test_invalid_sample_rate(transcriber):

    transcriber.start()

    frame = np.zeros(512, dtype=np.float32)

    with pytest.raises(ValueError):
        transcriber.submit_frame(frame, 16000)


def test_invalid_audio_values(transcriber):

    transcriber.start()

    frame = np.full(512, np.nan, dtype=np.float32)

    with pytest.raises(ValueError):
        transcriber.submit_frame(frame)


def test_stereo_frame_rejection(transcriber):

    transcriber.start()

    frame = np.zeros((512, 2), dtype=np.float32)

    with pytest.raises(ValueError):
        transcriber.submit_frame(frame)


def test_silence_handling(transcriber):

    audio = np.zeros(192000, dtype=np.float32)

    transcriber._transcribe(audio)

    transcriber.model.transcribe.assert_not_called()


def test_start_and_stop(transcriber):

    transcriber.start()

    assert transcriber.running is True

    transcriber.stop()

    assert transcriber.running is False
    assert not transcriber.worker.is_alive()


def test_inactive_service(transcriber):

    frame = np.zeros(512, dtype=np.float32)

    assert transcriber.submit_frame(frame) is False


def test_queue_overflow(transcriber):

    transcriber.running = True

    frame = np.zeros(512, dtype=np.float32)

    for _ in range(transcriber.audio_queue.maxsize):
        assert transcriber.submit_frame(frame) is True

    assert transcriber.submit_frame(frame) is False
    assert transcriber.dropped_frames == 1

    transcriber.running = False
