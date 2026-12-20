#!/bin/bash

INPUT="$1"

if [ -z "$INPUT" ]; then
    echo "Usage: ./compare_demo.sh <audio-file>"
    exit 1
fi

cd ~/SIH_ANC
source .venv_dfnet/bin/activate

mkdir -p comparison_output

echo "=============================================="
echo "   ANC / SPEECH ENHANCEMENT COMPARISON"
echo "=============================================="
echo "Input: $INPUT"
echo ""

echo "[1/3] Converting input audio..."

ffmpeg -y -loglevel error \
-i "$INPUT" \
-ac 1 -ar 48000 \
comparison_output/noisy_input.wav

echo "      DONE"

echo ""
echo "[2/3] Running BASIC SPECTRAL SUBTRACTION..."

python spectral_subtraction.py \
comparison_output/noisy_input.wav \
comparison_output/spectral_subtraction.wav

echo ""
echo "[3/3] Running PRETRAINED DEEPFILTERNET3..."

deepFilter \
--model-base-dir DeepFilterNet3 \
--output-dir comparison_output \
comparison_output/noisy_input.wav

echo ""
echo "=============================================="
echo "             COMPARISON READY"
echo "=============================================="
echo ""
echo "1. ORIGINAL NOISY:"
echo "   comparison_output/noisy_input.wav"
echo ""
echo "2. CONVENTIONAL METHOD:"
echo "   comparison_output/spectral_subtraction.wav"
echo ""
echo "3. DEEP LEARNING:"
echo "   comparison_output/noisy_input_DeepFilterNet3.wav"
echo ""
echo "=============================================="
echo " Spectral Subtraction  VS  DeepFilterNet3"
echo "=============================================="
