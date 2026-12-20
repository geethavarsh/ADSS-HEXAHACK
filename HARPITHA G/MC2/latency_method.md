# Latency and speed measurement
At 48 kHz, 256/512/1024 samples represent 5.33/10.67/21.33 ms respectively. These are frame durations, not measured end-to-end latency. Smaller blocks may increase CPU overhead and underruns. Model lookahead, buffering, ADC/DAC and scheduling contribute additional delay.

1. Use a synchronized two-channel recorder: channel 1 captures the input test signal at the microphone reference point, channel 2 captures the actual output (use appropriate audio interfaces and safe levels). Account for recorder channel skew and acoustic propagation; document the setup.
2. Use isolated speech-like bursts or a suitable broadband test signal. Avoid periodic tones that create ambiguous correlation peaks. Enhancement may distort test signals; inspect correlation and waveforms, reject ambiguous trials and use speech onset checks as needed.
3. Save stereo WAV and run `python latency_test.py trial.wav`. Repeat at least 10 times with enhancement enabled and record each result.
4. Report median, p95 and maximum; compare against 40 ms, reporting any failures. Record hardware, model, block size and dropouts. Callback timing is a separate processing-speed metric, not physical latency.
