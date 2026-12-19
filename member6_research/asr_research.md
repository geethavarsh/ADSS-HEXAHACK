# ASR model study — ongoing
Automatic speech recognition (ASR) converts speech into text. We are investigating whether noise suppression improves transcription accuracy.

| Candidate | Advantages | Limitations |
|---|---|---|
| Whisper tiny/base | Smaller models, local inference, multilingual options | May miss words in difficult noise; accuracy must be tested |
| Whisper small/medium | More model capacity; useful quality comparison | Greater compute and memory demand |
| Faster-Whisper | CTranslate2 implementation; quantization options | Speed depends on hardware and decoding settings; not a separate ASR architecture |
| Vosk | Offline recognition and streaming API | Accuracy depends on language model and acoustic conditions |
| wav2vec 2.0 | Self-supervised speech representations; adaptable with fine-tuning | Requires suitable checkpoint and decoding; language/domain mismatch may hurt |

Whisper is the assigned evaluation model; base is the proposed initial prototype, not a final selection. Compare tiny/base/small on validation audio before final held-out evaluation. Published Whisper relative speed figures use an A100 GPU and cannot be assumed on our laptop or Raspberry Pi.

## Metrics under study
- WER = (substitutions + deletions + insertions) / reference words × 100. Lower is better; can exceed 100%.
- Relative reduction = (noisy WER - enhanced WER) / noisy WER × 100. Undefined if noisy WER is zero. Target >=20%.
- Example only: 40% to 30% WER gives 25% relative reduction, not a measured project result.
- Processing time: wall-clock seconds to transcribe a file, excluding model loading.
- RTF = processing seconds / audio duration seconds. Below 1 means faster than audio duration, not proof of live latency.
- Streaming latency: elapsed time from speech arrival to usable transcript; measure separately with timestamps, including buffering.
- ASR quality: WER, missed words, inserted words and substitutions. Review silence hallucinations and errors in quiet speech.

## Fair comparison
Use identical paired recordings, reference text, language, model and decoding settings for noisy and enhanced audio. Aggregate edit counts across all utterances rather than averaging percentages. Record hardware and software versions. Test all five assigned noise categories and SNR conditions when available. Keep audio enhancement latency (R1) separate from ASR latency.
