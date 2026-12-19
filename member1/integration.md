# Member 1 / Member 2 integration
Microphone -> raw frame -> streaming DFN3 -> enhanced frame -> Member 2 selector/PTT -> output.

Proposed interface: mono float32, 48 kHz, 512 samples per frame (confirm against actual model). A stateful `process(frame)` adapter returns an equally sized enhanced frame. Initialize model and states before streaming; retain state between frames, avoid file I/O and model loading in callback. If inference cannot meet deadlines, use bounded worker queues and measure their delay. Align raw and enhanced paths for switching; define mute behavior when PTT is released. Verify actual device and model configuration with Member 2. No adapter to the team's existing model is included because its source/interface was not supplied.
