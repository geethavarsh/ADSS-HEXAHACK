# Observed results and interpretation
These values come from the development conversation, not a new test run.

| Test | Observed result |
|---|---|
| WAV smoke test | 8-second input, one transcript, 1.77 s inference, 0 queue drops |
| Live microphone | Seven transcript outputs, 0 reported queue drops |
| Live inference durations (s) | 1.55, 1.57, 1.58, 1.55, 1.56, 1.64, 1.63 |
| Mean live inference | 1.583 s (rounded 1.58 s) |
| Unit tests first run | 9 passed in 2.66 s |
| Unit tests second run | 9 passed in 2.63 s |
| Dependency check | No broken requirements found |

The nine tests covered valid frame acceptance, invalid frame size, invalid sample rate, invalid values, stereo rejection, silence, start/stop, inactive service and queue overflow. They mocked the Whisper model; they do not establish recognition accuracy or code coverage.

## Accuracy
One recorded eight-word reference sentence had two substitutions after case/punctuation normalization (including a name and another word). WER = (substitutions + deletions + insertions) / reference word count = 2/8 = 25%. The private sentence is omitted. This is one sample, not a dataset-level WER. No paired noisy/enhanced WER reduction was measured. Live recognition showed errors under background noise; exact live reference text was not recorded for scoring.

## Limitations
No actual enhanced audio test, encrypted-call test, dashboard test, CPU/RAM report or end-to-end latency measurement was performed as part of this module. Zero local queue drops does not establish zero network or capture losses. Four-second chunking adds delay and can split words.
