# MC-2 — Push-to-talk client and enhancement bypass

## Current progress
- Push-to-talk transmission control: implemented (terminal start/stop).
- Enhancement ON/OFF bypass logic: implemented.
- Switching between actual original and DeepFilterNet3-enhanced audio with Member 1: in progress.

## Implementation
The transmission gate allows audio output only when transmission is enabled. The bypass selector chooses the original frame when enhancement is OFF and the enhanced frame when enhancement is ON. The routing logic has independent unit tests. The actual live audio comparison depends on Member 1's streaming processor.

## Step-by-step procedure
1. Install dependencies: `python -m pip install -r requirements.txt`.
2. Verify the PTT and bypass logic: `python -m unittest -v test_ptt.py`.
3. Obtain Member 1's streaming processor and expose a callable accepting and returning mono float32 frames (512 samples, 48 kHz). Preserve model state between frames.
4. Once the adapter is available, run `python ptt_client.py --processor dfn_adapter:process` (replace the example module/function with the actual adapter).
5. Use headphones. Enter `t` to start transmission, `b` to switch enhancement, `s` to stop, and `q` to exit.
6. Compare original and enhanced speech and record actual observations in the integration checklist.

## Current evidence
See unit_test_log.txt for software routing tests. These tests do not establish live microphone operation or actual model integration. The client uses terminal start/stop commands rather than a physical hold-to-talk button. The Member 1 adapter is not included.

## Next step
Complete the integration with Member 1 and verify original/enhanced audio switching using live microphone input.

## Commit message
Implement PTT and bypass controls; progress live audio integration
