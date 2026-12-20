import queue
import threading
import time
from collections import deque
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
        self.callback = callback

        self.audio_queue = queue.Queue(maxsize=1500)
        self.running = False
        self.worker = None
        self.dropped_frames = 0

        self.speech_threshold = 0.008
        self.silence_seconds = 0.8
        self.max_speech_seconds = 12
        self.min_speech_seconds = 0.3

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
        pre_buffer = deque(maxlen=30)

        speaking = False
        silence_samples = 0
        speech_samples = 0
        total_samples = 0

        while self.running or not self.audio_queue.empty():

            try:
                frame = self.audio_queue.get(timeout=0.2)

            except queue.Empty:
                continue

            rms = np.sqrt(np.mean(frame ** 2))
            voice_detected = rms >= self.speech_threshold

            if not speaking:

                pre_buffer.append(frame)

                if voice_detected:

                    speaking = True
                    frames = list(pre_buffer)
                    pre_buffer.clear()

                    total_samples = sum(len(f) for f in frames)
                    speech_samples = len(frame)
                    silence_samples = 0

                continue

            frames.append(frame)
            total_samples += len(frame)

            if voice_detected:
                silence_samples = 0
                speech_samples += len(frame)

            else:
                silence_samples += len(frame)

            speech_ended = (
                silence_samples >=
                self.sample_rate * self.silence_seconds
            )

            maximum_reached = (
                total_samples >=
                self.sample_rate * self.max_speech_seconds
            )

            if speech_ended or maximum_reached:

                if speech_samples >= (
                    self.sample_rate * self.min_speech_seconds
                ):
                    audio = np.concatenate(frames)
                    self._transcribe(audio)

                frames = []
                speaking = False
                silence_samples = 0
                speech_samples = 0
                total_samples = 0
                pre_buffer.clear()

        if frames and speech_samples >= (
            self.sample_rate * self.min_speech_seconds
        ):
            self._transcribe(np.concatenate(frames))

    def _transcribe(self, audio):

        if audio.size == 0 or np.sqrt(np.mean(audio ** 2)) < 0.003:
            return

        audio = resample_poly(
            audio, 1, 3
        ).astype(np.float32)

        start_time = time.perf_counter()

        try:

            selected_language = self.language
            if selected_language is None:
                _, _, probabilities = self.model.detect_language(audio=audio)
                allowed = [(lang, prob) for lang, prob in probabilities if lang in ('en', 'hi', 'te')]
                selected_language = max(allowed, key=lambda x: x[1])[0] if allowed else 'en'
            print('Detected language:', selected_language)
            segments, info = self.model.transcribe(
                audio,
                language=selected_language,
                task="transcribe",
                beam_size=5,
                repetition_penalty=1.0,
                no_repeat_ngram_size=0,
                max_new_tokens=None,
                temperature=0.0,
                vad_filter=True,
                vad_parameters=None,
                condition_on_previous_text=False
            )

            text = " ".join(
                segment.text.strip()
                for segment in segments
            ).strip()

            elapsed = time.perf_counter() - start_time

            if not text:
                return

            event = {
                "type": "transcript",
                "text": text,
                "language": selected_language,
                "final": True,
                "timestamp": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            print("\nTRANSCRIPT:", text, flush=True)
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