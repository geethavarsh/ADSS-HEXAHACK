# Member 4: Model optimization

Status: starter implementation; integration and actual measurements pending. AI-assisted draft; review against event rules.

## Steps
1. Locate existing ONNX and state NPZ files.
2. Wrap existing inference in process(frame) and set DFN_ADAPTER to its module name.
3. Set CPUExecutionProvider in existing session.
4. Save a real 48 kHz mono float32 sample as .npy and run `python model_optimization.py sample.npy`.
5. Share adapter with Member 1; verify speech quality and record checkpoint identity.

## Commit after each real step
1. `git add mc3/member4` then `git commit -m "Add model integration and CPU timing adapter"` after reviewing code.
2. Run the listed tests and save actual evidence; commit evidence separately.
3. Push your own branch and request merge. Do not commit credentials or private audio.

## Mentor explanation
Explain the input, output, dependency, actual test result and remaining limitation. Never claim a target passed without evidence.
