# ADSS - Non-Functional Requirements

## Automated Testing

- Framework: Pytest 8.3.5
- Total tests: 11
- Passed: 11
- Failed: 0
- Execution time: 0.42 seconds
- Communication module coverage: 72%
- Required coverage target: 60%

## Model Performance

- Model: DeepFilterNet3
- Sampling rate: 48000 Hz
- Frame size: 512 samples
- Tested audio duration: 17.259 seconds
- Total frames: 1618
- Average processing latency: 1.117 ms
- P95 processing latency: 1.395 ms
- Maximum processing latency: 9.742 ms
- Frame deadline: 10.667 ms
- Deadline misses: 0
- Real-Time Factor: 0.1047
- RTF requirement: Below 1
- RTF result: PASS

## One-Command Local Startup

Run:

    ~/ADSS_FINAL/start_local.sh

Open the dashboard:

    http://localhost:8765

The local startup has been successfully verified.

## Test Evidence

- coverage_m4/index.html
- coverage_m4.json
- performance_report.json

## Pending Final Verification

- Complete application code coverage
- End-to-end latency below or equal to 40 ms
- Two-device bidirectional integration
- Security backend integration
- Complete integrated setup and startup

The measured processing latency excludes audio
capture, playback buffering and network delay.
Coverage applies to the communication module.
