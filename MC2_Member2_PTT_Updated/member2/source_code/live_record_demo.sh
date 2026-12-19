#!/bin/bash

set -e

BASE="$HOME/SIH_ANC"
REC_DIR="$BASE/LIVE_RECORDINGS"

mkdir -p "$REC_DIR"

STAMP=$(date +"%Y%m%d_%H%M%S")
REC="$REC_DIR/live_${STAMP}.wav"

echo ""
echo "============================================================"
echo "       LIVECOM + LIVE RECORDING DEMO"
echo "============================================================"
echo ""
echo "Microphone : RDPSource"
echo "Recording  : $REC"
echo ""
echo "Starting recorder..."
echo "Speak normally and create the required background noise."
echo ""
echo "Press CTRL+C when finished."
echo ""

# Record the Windows microphone through PulseAudio.
# 48 kHz mono WAV matches the offline processing pipeline.
ffmpeg \
    -hide_banner \
    -loglevel warning \
    -f pulse \
    -i RDPSource \
    -ac 1 \
    -ar 48000 \
    -c:a pcm_s16le \
    "$REC" &

REC_PID=$!

sleep 1

cleanup() {
    echo ""
    echo "============================================================"
    echo "STOPPING RECORDING"
    echo "============================================================"

    kill -INT "$REC_PID" 2>/dev/null || true
    wait "$REC_PID" 2>/dev/null || true

    echo ""
    echo "Recorded audio:"
    echo "$REC"

    if [ ! -s "$REC" ]; then
        echo "ERROR: Recording was not created correctly."
        exit 1
    fi

    echo ""
    echo "============================================================"
    echo "RUNNING EXISTING OFFLINE PROCESSING"
    echo "============================================================"
    echo ""

    "$BASE/process_phone_demo.sh" "$REC"

    exit 0
}

trap cleanup INT TERM

# ORIGINAL WORKING LIVECOM
deepfilter-stream \
    --input-device RDPSource \
    --output-device RDPSink

cleanup
