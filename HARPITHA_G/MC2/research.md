# Technical research and trade-offs
| Approach | Advantages | Limitations |
|---|---|---|
| DeepFilterNet3 | Full-band speech enhancement, streaming-oriented architecture | Model state, compute and lookahead must be accounted for |
| RNNoise | Lightweight recurrent baseline | Different noise suppression and speech preservation trade-offs |
| Spectral subtraction | Simple and inexpensive | Musical noise and weak handling of rapidly varying noise |
| SoundDevice/PortAudio | Convenient Python live I/O | OS/device buffering and callback scheduling vary |
| ALSA | Direct Linux audio access | Device configuration and portability challenges |
| ONNX Runtime | Portable model inference | Export compatibility and state handling need validation |

Study processing time, end-to-end latency, underruns, CPU load and speech preservation. Compare block sizes on the actual target hardware. Use the same noise recordings and speech for repeatable comparisons. No performance ranking is claimed without measurements.

## References (links for further reading; not live-verified)
- DeepFilterNet3 paper: https://arxiv.org/abs/2305.08227 ; PDF: https://arxiv.org/pdf/2305.08227
- DeepFilterNet source: https://github.com/Rikorose/DeepFilterNet
- RNNoise: https://github.com/xiph/rnnoise
- SoundDevice: https://python-sounddevice.readthedocs.io/
- PortAudio: https://www.portaudio.com/docs/v19-doxydocs/
- ONNX Runtime: https://onnxruntime.ai/docs/
