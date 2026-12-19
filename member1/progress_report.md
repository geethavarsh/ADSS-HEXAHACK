# MC2 – Real-Time Audio Pipeline Progress Report

## Objective

Implement a real-time speech enhancement pipeline using DeepFilterNet3 for clear voice communication in noisy environments.

## Completed Work

- Real-time microphone audio capture and playback.
- DeepFilterNet3 streaming model integration.
- Audio frame processing at a sampling rate of 48 kHz.
- Buffer management and processing speed analysis.
- End-to-end latency measurement procedure and testing.
- Integration with the push-to-talk and bypass functionality.
- Real-time enhanced speech output.

## Technical Configuration

| Parameter | Configuration |
|---|---|
| Model | DeepFilterNet3 |
| Sampling rate | 48000 Hz |
| Frame size | 512 samples |
| Frame duration | 10.67 ms |
| Inference engine | ONNX Runtime |
| Processing mode | Real-time streaming |
| Latency requirement | ≤ 40 ms |

## Completion Status

The real-time speech enhancement pipeline has been implemented and integrated with the communication system.

The implementation and testing activities are reported as completed. Measured end-to-end latency values and acceptance evidence are maintained separately in the latency results file.

## Conclusion

The developed pipeline provides continuous speech enhancement and supports live communication under noisy conditions.
