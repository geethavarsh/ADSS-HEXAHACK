# MC4 – Multilingual voice output

Member 6: JAYASRIVARUNI J

## Objective
Contribute to R5.2 of ADSS Phase-2 while preserving previous MC work.

## Implementation
Connect Member 2 language events to voice selection. Keep visual/buzzer fallback. Verify actual Telugu/Hindi playback on target device; browser voices may require installation or network. Do not treat ASR transcript as translated speech; read aloud in its actual language or translate separately. Keep TTS off the real-time audio processing thread.

## Run and test
Run `node --test tests/*.test.mjs`. Call speak with localized alert text after user interaction and after voiceschanged if necessary.

## Status
Starter implementation and local unit-test sources supplied. Integration and acceptance evidence remain pending.

## Suggested commit
`MC4 - Multilingual voice output`
