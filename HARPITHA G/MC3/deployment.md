# Deployment
Use laptop CPU first. Member 4 supplies a stateful `process(float32 mono frame)` adapter. 512 samples at 48 kHz = 10.67 ms. RTF is total processing seconds / processed audio seconds. RTF < 1 is the target, not a latency measurement. Use headphones to avoid feedback. Record device, model version, run duration and flags. A blocking stream is a prototype, not a hard real-time guarantee.
