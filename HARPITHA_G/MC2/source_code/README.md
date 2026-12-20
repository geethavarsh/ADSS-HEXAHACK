# Member 1 - Realtime

## Scope
Live microphone capture and streaming code. The Pi final library and local ALSA scripts are included. The UDP transmitter is not in this archive. Model ONNX and NPZ assets are absent. Frame duration or inference timing is not measured end-to-end latency.

## Source provenance
Original files copied unchanged from ADSS_ML_SOURCE_20261219_042138.zip. This is a source contribution package, not a standalone tested deployment. Original paths and dependencies may need setup. No runtime tests performed during packaging. Preserve upstream attribution.

## Files
- `LIVECOM_PI_FINAL/deepfilter_stream/__init__.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/_meta.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/assets.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/denoiser.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/live.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/model.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/resample.py`
- `LIVECOM_PI_FINAL/deepfilter_stream/ringbuffer.py`
- `LIVECOM_PI_FINAL/dfn3-512-v1/meta.json`
- `LIVECOM_PI_FINAL/laptop_environment.txt`
- `LIVECOM_PI_FINAL/requirements.txt`
- `LIVECOM_PI_FINAL/requirements_laptop_exact.txt`
- `anc_v2/live_dfn.py`
- `livecom_copy.sh`
- `livecom_dfn.py`
- `livecom_v2.py`

## GitHub
Extract this folder into the common repository. Review files, commit using `Add real-time DFN3 audio processing source`, and push from your own account.
