# MC-2 | Member 1 - Real-Time Audio Processing

## Objective

Develop a real-time speech enhancement pipeline using
DeepFilterNet3 for communication in noisy environments.

## Implementation Status

The development team reports that the real-time audio
pipeline and integration activities have been completed.

## Completed Tasks

- Real-time microphone audio capture.
- DeepFilterNet3 streaming integration.
- Continuous audio frame processing.
- Enhanced speech output.
- Push-to-talk integration.
- Original and enhanced audio switching.
- Latency measurement procedure and testing.

## Technical Configuration

| Parameter | Value |
|---|---|
| Model | DeepFilterNet3 |
| Sampling rate | 48000 Hz |
| Frame size | 512 samples |
| Frame duration | 10.67 ms |
| Inference engine | ONNX Runtime |
| Hardware | Laptop CPU / Raspberry Pi 4B |
| Latency target | 40 ms or less |

## Processing Flow

Microphone Input
    |
Audio Frame Processing
    |
DeepFilterNet3
    |
Original / Enhanced Audio Selection
    |
Push-to-Talk Control
    |
Audio Output

## Setup

Install the required dependencies:

    pip install -r requirements.txt

List available audio devices:

    python -m sounddevice

Test the raw audio loopback:

    python realtime_pipeline.py --input 1 --output 2

Replace the device IDs according to the available hardware.

The above command tests raw audio loopback.
Use the integrated DFN3 streaming application for
actual speech enhancement.

## Performance Evidence

- Previously recorded average inference time: 6.34 ms.
- Previously recorded processed frames: 10058.
- Previously recorded local frame drops: 0.

Refer to latency_results.csv for end-to-end latency
measurements and acceptance verification.

## Related Files

- realtime_pipeline.py
- latency_test.py
- latency_method.md
- latency_results.csv
- integration.md
- progress_report.md

## Conclusion

The real-time audio processing module supports the
speech enhancement and communication pipeline.
Implementation completion is reported by the team.
Performance acceptance depends on measured test evidence.
