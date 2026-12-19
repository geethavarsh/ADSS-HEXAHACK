# Member 2: Two-device communication

Status: starter implementation; integration and actual measurements pending. AI-assisted draft; review against event rules.

## Steps
1. Reuse existing live capture/playback code.
2. Import PTT and select raw/enhanced frame only when active.
3. Convert selected frame to little-endian PCM16 (512 samples).
4. Import Member 3 encryption module; use send_frame and receive_frame with UDP sockets on both devices.
5. Add timeout, packet loss handling, replay protection and session authorization before live use. Test both directions with headphones on a private test network. These helpers are not a complete call application.

## Commit after each real step
1. `git add mc3/member2` then `git commit -m "Add PTT routing and encrypted transport interfaces"` after reviewing code.
2. Run the listed tests and save actual evidence; commit evidence separately.
3. Push your own branch and request merge. Do not commit credentials or private audio.

## Mentor explanation
Explain the input, output, dependency, actual test result and remaining limitation. Never claim a target passed without evidence.
