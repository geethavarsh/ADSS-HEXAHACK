#!/bin/bash

cd ~/SIH_ANC
source .venv_dfnet/bin/activate

if [ -z "$1" ]; then
    echo "Usage: ./run_live_demo.sh <audio_file.wav>"
    exit 1
fi

INPUT="$1"
OUTPUT=~/SIH_ANC/live_noisy_test

echo "=============================================="
echo "       AI NOISE REDUCTION - LIVE DEMO"
echo "=============================================="
echo "Input: $INPUT"
echo "Model: DeepFilterNet3"
echo "Processing..."
echo ""

deepFilter --model-base-dir DeepFilterNet3 \
    --output-dir "$OUTPUT" \
    "$INPUT"

echo ""
echo "=============================================="
echo "       AI ENHANCEMENT COMPLETED"
echo "=============================================="
