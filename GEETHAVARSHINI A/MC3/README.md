# Member 5: Monitoring and security testing

Status: starter implementation; integration and actual measurements pending. AI-assisted draft; review against event rules.

## Steps
1. Install psutil fastapi.
2. During actual call run `python performance_monitor.py PID --seconds 30`. CPU may exceed 100% for multi-core process.
3. Add Limiter.check to Member 3 endpoints using authenticated identity or trusted client IP for login. Single-process prototype only.
4. Record fixed action names using Audit.record; never log secrets or transcripts. Expose Audit.read only with verified role.
5. Test invalid input, 403, 429 and admin log access; fill CSV with actual HTTP results.

## Commit after each real step
1. `git add mc3/member5` then `git commit -m "Add resource monitoring and security test helpers"` after reviewing code.
2. Run the listed tests and save actual evidence; commit evidence separately.
3. Push your own branch and request merge. Do not commit credentials or private audio.

## Mentor explanation
Explain the input, output, dependency, actual test result and remaining limitation. Never claim a target passed without evidence.
