#!/usr/bin/env bash
set -e

cd "$HOME/ADSS_FINAL/ptt_asr_v2_r5"

echo "================================"
echo " ADSS - AI Defence Sound Shield"
echo " Starting local application..."
echo " Dashboard: http://localhost:8765"
echo "================================"

exec bash run.sh
