# MC4 – Performance and one-command deployment

Member 1: HARPITHA G

## Objective
Contribute to NFR.1, NFR.4 of ADSS Phase-2 while preserving previous MC work.

## Implementation
Measure capture-to-playback latency with synchronized timestamps or loopback, including buffering and network. Record audio duration and processing duration separately. Use psutil to collect CPU/RAM. The script assumes a FastAPI backend and does not start separate audio clients; extend it after confirming actual entry points and verify on a clean machine.

## Run and test
Run `python -m unittest discover -s tests` and `python source_code/performance_test.py measurements.json` after collecting real samples. Start with `powershell -ExecutionPolicy Bypass -File source_code/start.ps1 -AppDir <backend-folder>`.

## Status
Starter implementation and local unit-test sources supplied. Integration and acceptance evidence remain pending.

## Suggested commit
`MC4 - Performance and one-command deployment`
