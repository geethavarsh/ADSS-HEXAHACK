import numpy as np
from scipy.signal import resample_poly
import os
os.environ["HF_HUB_OFFLINE"] = "1"

import argparse
import queue
import threading
import time
import torch
import sounddevice as sd

from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from transcription import Transcriber

SAMPLE_RATE = 48000
FRAME_SIZE = 512

MIC_RATE = 16000
MIC_CHANNELS = 1
MIC_BLOCK_SIZE = 1600
MIC_GAIN = 3.0

audio_buffer = np.empty(0, dtype=np.float32)

parser = argparse.ArgumentParser()
parser.add_argument("--device", type=int, default=9)
args = parser.parse_args()

torch.set_num_threads(4)

MODEL_NAME = "facebook/nllb-200-distilled-600M"

print("Loading offline translation model...", flush=True)

tokenizer = AutoTokenizer.from_pretrained(
    MODEL_NAME,
    src_lang="eng_Latn",
    local_files_only=True
)

model = AutoModelForSeq2SeqLM.from_pretrained(
    MODEL_NAME,
    local_files_only=True
).eval()

print("Offline translation model loaded successfully.")

translation_queue = queue.Queue(maxsize=20)


def translate(text, language):
    inputs = tokenizer(text, return_tensors="pt")

    with torch.inference_mode():
        output = model.generate(
            **inputs,
            forced_bos_token_id=tokenizer.convert_tokens_to_ids(language),
            max_new_tokens=128,
            num_beams=3
        )

    return tokenizer.batch_decode(
        output,
        skip_special_tokens=True
    )[0]


def translation_worker():
    while True:
        text = translation_queue.get()

        try:
            if text is None:
                return

            start = time.perf_counter()

            hindi = translate(text, "hin_Deva")
            telugu = translate(text, "tel_Telu")

            elapsed = time.perf_counter() - start

            print("\n================================")
            print("MULTILINGUAL TRANSCRIPTION")
            print("================================")
            print("ENGLISH :", text)
            print("HINDI   :", hindi)
            print("TELUGU  :", telugu)
            print(f"Translation time: {elapsed:.2f}s")
            print("================================\n", flush=True)

        except Exception as error:
            print("Translation error:", error)

        finally:
            translation_queue.task_done()


def transcript_callback(event):
    text = event.get("text", "").strip()

    if not text:
        return

    try:
        translation_queue.put_nowait(text)

    except queue.Full:
        print("Translation queue full. Sentence skipped.")


worker = threading.Thread(
    target=translation_worker,
    daemon=True
)

worker.start()

transcriber = Transcriber(
    model_size="small",
    language="en",
    callback=transcript_callback
)


def audio_callback(indata, frames, time_info, status):
    global audio_buffer

    if status:
        print("Audio status:", status)

    audio = indata[:, 0].astype(np.float32)
    audio = np.clip(audio * MIC_GAIN, -1.0, 1.0)
    audio = resample_poly(audio, 3, 1).astype(np.float32)

    audio_buffer = np.concatenate((audio_buffer, audio))

    while len(audio_buffer) >= FRAME_SIZE:
        frame = audio_buffer[:FRAME_SIZE]

        transcriber.submit_frame(
            frame,
            sample_rate=SAMPLE_RATE
        )

        audio_buffer = audio_buffer[FRAME_SIZE:]

try:
    transcriber.start()

    with sd.InputStream(
        device=args.device,
        samplerate=MIC_RATE,
        channels=MIC_CHANNELS,
        dtype="float32",
        blocksize=MIC_BLOCK_SIZE,
        callback=audio_callback
    ):
        print("\n================================")
        print("ADSS - MULTILINGUAL TRANSCRIPTION")
        print("================================")
        print("Input       : English Speech")
        print("Output      : English, Hindi, Telugu")
        print("ASR         : OFFLINE")
        print("Translation : OFFLINE")
        print("================================")
        print("\nLISTENING...")
        print("Press Ctrl+C to stop.\n")

        while True:
            sd.sleep(100)

except KeyboardInterrupt:
    print("\nStopping microphone capture...")

finally:
    transcriber.stop()

    try:
        translation_queue.put(None, timeout=5)
        worker.join(timeout=15)

    except (queue.Full, KeyboardInterrupt):
        print("Translation shutdown interrupted.")

    if worker.is_alive():
        print("Pending translations may be incomplete.")

    print("MULTILINGUAL TEST COMPLETED")
