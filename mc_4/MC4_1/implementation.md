# Implementation and handover

## Design
Measure capture-to-playback latency with synchronized timestamps or loopback, including buffering and network. Record audio duration and processing duration separately. Use psutil to collect CPU/RAM. The script assumes a FastAPI backend and does not start separate audio clients; extend it after confirming actual entry points and verify on a clean machine.

## Integration procedure
1. Review the existing application and identify the actual integration point.
2. Copy source files into the appropriate application module without overwriting existing work.
3. Run the local tests and connect to the real application.
4. Record actual acceptance evidence and explain the changes to the mentor.

## Verification
Run `python -m unittest discover -s tests` and `python source_code/performance_test.py measurements.json` after collecting real samples. Start with `powershell -ExecutionPolicy Bypass -File source_code/start.ps1 -AppDir <backend-folder>`.

## Limitations
No full application integration or field-device validation has been performed in this package.
