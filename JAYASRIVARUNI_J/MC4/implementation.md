# Implementation and handover

## Design
Connect Member 2 language events to voice selection. Keep visual/buzzer fallback. Verify actual Telugu/Hindi playback on target device; browser voices may require installation or network. Do not treat ASR transcript as translated speech; read aloud in its actual language or translate separately. Keep TTS off the real-time audio processing thread.

## Integration procedure
1. Review the existing application and identify the actual integration point.
2. Copy source files into the appropriate application module without overwriting existing work.
3. Run the local tests and connect to the real application.
4. Record actual acceptance evidence and explain the changes to the mentor.

## Verification
Run `node --test tests/*.test.mjs`. Call speak with localized alert text after user interaction and after voiceschanged if necessary.

## Limitations
No full application integration or field-device validation has been performed in this package.
