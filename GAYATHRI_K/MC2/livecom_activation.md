# LiveCom UDP activation and stability testing

Connect Raspberry Pi and Windows laptop to the same hotspot. Use headphones at a safe volume. Check that the saved transmitter HOST matches the current laptop Wi-Fi IPv4 address (`ipconfig`). No existing ML code needs to be changed if the address is correct.

## 1. Windows PowerShell: connect to Pi
```powershell
ssh hexahack@ml-anc.local
```

## 2. New Windows PowerShell: start receiver
```powershell
ffplay -nodisp -loglevel info -probesize 32 -analyzeduration 0 -flags low_delay -f s16le -ar 48000 -ch_layout stereo "udp://0.0.0.0:5005"
```

## 3. Pi terminal: normal activation
```bash
cd ~/LIVECOM_PI_FINAL && source .venv312/bin/activate && export DEEPFILTER_STREAM_MODEL_DIR="$PWD/dfn3-512-v1" && python livecom_fixed_pf_udp_oneplus.py
```
Expected startup messages: ML MODEL LOADED, UDP SOCKET READY, MEMS MICROPHONE ACTIVATED, LIVE UDP ML TRANSMISSION STARTED.

## 4. Pi terminal: stability test with log
Stop the normal transmitter with Ctrl+C before starting this alternative command. Keep FFplay running.
```bash
cd ~/LIVECOM_PI_FINAL && source .venv312/bin/activate && export DEEPFILTER_STREAM_MODEL_DIR="$PWD/dfn3-512-v1" && python -u livecom_fixed_pf_udp_oneplus.py 2>&1 | tee stability_log.txt
```
Once enhanced speech is audible, start the 10-minute receiver-side observation logger in a separate Windows terminal from this package folder:
```powershell
python stability_test.py
```
Press Enter when ready, monitor continuously, report events as prompted, and confirm continuous monitoring at the end. Stop the Pi transmitter with Ctrl+C only after the full observation period. This avoids counting model startup as live test time.

Optional timed command (600 seconds including startup, not proof of 600 seconds of live audio):
```bash
cd ~/LIVECOM_PI_FINAL && source .venv312/bin/activate && export DEEPFILTER_STREAM_MODEL_DIR="$PWD/dfn3-512-v1" && timeout -s INT 600s python -u livecom_fixed_pf_udp_oneplus.py 2>&1 | tee stability_log.txt
```

## 5. Windows PowerShell: retrieve actual transmitter log
```powershell
scp hexahack@ml-anc.local:/home/hexahack/LIVECOM_PI_FINAL/stability_log.txt "$env:USERPROFILE\Downloads\livecom_sender_log.txt"
```
Copy the downloaded file into this package. Keep the receiver observation log `stability_log.txt` separately. Sender-side zero drops do not prove zero receiver-side interruptions.

## Configuration
DeepFilterNet3 + Fixed PF, 48 kHz, 512 samples per frame, UDP port 5005. These are saved setup parameters, not newly measured results.
