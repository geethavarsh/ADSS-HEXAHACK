# MC-2 | Member 1 — Real-time audio processing
Status: prototype prepared; live integration and measurements not verified.

## Steps
1. Install Python dependencies: `pip install -r requirements.txt`. Install PortAudio using your OS package manager if needed.
2. List devices: `python -m sounddevice`.
3. Run `python realtime_pipeline.py --input 1 --output 2` (replace device IDs). Use headphones and low volume to avoid feedback. This is a raw audio loopback, not DFN3 enhancement.
4. Connect the existing streaming DFN3 processor using the `process` callback contract described in integration.md. Do not use offline whole-file inference in the callback.
5. Run the integrated pipeline with recorded noise and measure physical input-to-output latency using the procedure in latency_method.md.
6. Share raw and enhanced frame interfaces with Member 2. Record actual measurements in latency_results.csv.

Target: live enhanced speech with end-to-end latency <= 40 ms. No measured result is claimed here.
