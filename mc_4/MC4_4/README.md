# MC4 – Model inference benchmarking

Member 4: AKSHEYAKUMARAN D L

## Objective
Contribute to NFR.1 of ADSS Phase-2 while preserving previous MC work.

## Implementation
Warm up the model, preserve streaming state and original checkpoint, record model/version, device and sample rate. Compare speech quality before and after any optimization. Inference RTF is not end-to-end latency. No actual model weights or measured results included.

## Run and test
Run `python -m unittest discover -s tests`. Import benchmark from the existing model runner and pass the initialized CPU frame processor and representative mono frames.

## Status
Starter implementation and local unit-test sources supplied. Integration and acceptance evidence remain pending.

## Suggested commit
`MC4 - Model inference benchmarking`
