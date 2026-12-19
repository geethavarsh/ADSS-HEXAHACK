
import queue
import threading
import time
from datetime import datetime, timezone

import numpy as np
from scipy.signal import resample_poly
from faster_whisper import WhisperModel


class Transcriber:

    def __init__(
        self,
        model_size="small",
        language="en",
        chunk_seconds=4,
        callback=None
    ):
        self.language = language
        self.sample_rate = 48000
        self.chunk_samples = int(
            self.sample_rate * chunk_seconds
        )

        self.callback = callback
        self.audio_queue = queue.Queue(maxsize=500)
        self.running = False
        self.worker = None
        self.dropped_frames = 0

        print("Loading ASR model...", flush=True)

        self.model = WhisperModel(
            model_size,
            device="cpu",
            compute_type="int8",
            local_files_only=True
        )

        print("ASR model loaded successfully.")

    def start(self):

        if self.running:
            return

        if self.worker and self.worker.is_alive():
            raise RuntimeError("Previous worker still running")

        self.running = True

        self.worker = threading.Thread(
            target=self._process_audio,
            daemon=True
        )

        self.worker.start()

        print("Transcription service started.")

    def submit_frame(self, frame, sample_rate=48000):

        if not self.running:
            return False

        if sample_rate != self.sample_rate:
            raise ValueError("Expected 48000 Hz audio")

        frame = np.asarray(frame, dtype=np.float32)

        if frame.ndim != 1 or frame.size != 512:
            raise ValueError("Expected 512 mono samples")

        if not np.all(np.isfinite(frame)):
            raise ValueError("Invalid audio samples")

        try:
            self.audio_queue.put_nowait(frame.copy())
            return True

        except queue.Full:
            self.dropped_frames += 1
            return False

    def _process_audio(self):

        frames = []
        total_samples = 0

        while self.running or not self.audio_queue.empty():

            try:
                frame = self.audio_queue.get(timeout=0.2)

            except queue.Empty:
                continue

            frames.append(frame)
            total_samples += len(frame)

            if total_samples >= self.chunk_samples:

                audio = np.concatenate(frames)

                chunk = audio[:self.chunk_samples]
                remaining = audio[self.chunk_samples:]

                frames = [remaining] if remaining.size else []
                total_samples = remaining.size

                self._transcribe(chunk)

        if total_samples:
            self._transcribe(np.concatenate(frames))

    def _transcribe(self, audio):

        rms = np.sqrt(np.mean(audio ** 2))

        if rms < 0.003:
            return

        audio = resample_poly(
            audio, 1, 3
        ).astype(np.float32)

        start_time = time.perf_counter()

        try:
            segments, info = self.model.transcribe(
                audio,
                language=self.language,
                beam_size=5,
                temperature=0.0,
                vad_filter=False,
                condition_on_previous_text=False,
                repetition_penalty=1.2,
                no_repeat_ngram_size=3
            )

            text = " ".join(
                segment.text.strip()
                for segment in segments
            )

            elapsed = time.perf_counter() - start_time

            if not text:
                return

            event = {
                "type": "transcript",
                "text": text,
                "language": self.language,
                "final": True,
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            print("TRANSCRIPT:", text, flush=True)
            print(f"Processing time: {elapsed:.2f}s")

            if self.callback:
                self.callback(event)

        except Exception as error:
            print("Transcription error:", error)

    def stop(self):

        self.running = False

        if self.worker:
            self.worker.join(timeout=30)

            if self.worker.is_alive():
                print("Worker still processing audio.")
                return

        print("Transcription service stopped.")
        print("Dropped frames:", self.dropped_frames)
