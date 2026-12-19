# Member 1: Edge deployment

Status: starter implementation; integration and actual measurements pending. AI-assisted draft; review against event rules.

## Steps
1. Install numpy and sounddevice.
2. Put Member 4 adapter on PYTHONPATH and configure its model.
3. Run `python edge_deployment.py --seconds 10`.
4. Inspect CSV and listen for speech distortion; repeat for 60 seconds.

## Commit after each real step
1. `git add mc3/member1` then `git commit -m "Add CPU edge deployment and RTF measurement"` after reviewing code.
2. Run the listed tests and save actual evidence; commit evidence separately.
3. Push your own branch and request merge. Do not commit credentials or private audio.

## Mentor explanation
Explain the input, output, dependency, actual test result and remaining limitation. Never claim a target passed without evidence.
