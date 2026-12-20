# Noise testing and stability analysis

## Method
Live speech and recorded background noise are supplied to the DeepFilterNet3 Fixed PF pipeline. Original and enhanced speech are compared for noise reduction, clarity and distortion. The five categories are gunfire, artillery, rotor, vehicle and wind. Testing status is user-reported; category-specific observations and recordings are not available here.

## Completed baseline
The December 15 UDP LiveCom manual records 10,058 frames (107.3 seconds of audio), 6.34 ms average inference, 14 deadline misses, 20,116 UDP sends, zero local drops and clean shutdown. Clear speech, mild residual noise and successful Google Meet communication were reported.

## Stability assessment
The baseline demonstrates operation over the recorded interval. It does not establish 10 minutes of uninterrupted receiver audio. Sender-side drops are not equivalent to receiver-side dropouts.

## Reproduction
Follow livecom_activation.md for receiver startup, transmitter activation and full-duration logging.
