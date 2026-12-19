#!/bin/bash

set -e

INPUT="${1:?Please provide an audio or video file}"
BASE="$HOME/SIH_ANC"

INPUT_FILENAME=$(basename "$INPUT")
NAME="${INPUT_FILENAME%.*}"

OUTPUT_DIR="$BASE/results/${NAME}_DFN"
mkdir -p "$OUTPUT_DIR"

WORK=$(mktemp -d)
LOG="$WORK/processing.log"

trap 'rm -rf "$WORK"' EXIT

source "$BASE/.venv_dfnet/bin/activate"

process_audio() {

    ffmpeg -y \
        -loglevel error \
        -err_detect ignore_err \
        -i "$INPUT" \
        -vn \
        -ac 1 \
        -ar 48000 \
        "$WORK/${NAME}_clean_speech.wav" || return 1

    deepFilter \
        --model-base-dir DeepFilterNet3 \
        --output-dir "$WORK" \
        "$WORK/${NAME}_clean_speech.wav" || return 1

    ffmpeg -y \
        -loglevel error \
        -i "$WORK/${NAME}_clean_speech_DeepFilterNet3.wav" \
        -codec:a libmp3lame \
        -b:a 192k \
        "$WORK/${NAME}_deepfilternet3.mp3" || return 1

    mv -f "$WORK/${NAME}_deepfilternet3.mp3" \
        "$OUTPUT_DIR/${NAME}_deepfilternet3.mp3"
}

process_audio > "$LOG" 2>&1 &
PID=$!

while kill -0 "$PID" 2>/dev/null; do
    for DOTS in "." ".." "..." "...." "....."; do
        kill -0 "$PID" 2>/dev/null || break
        printf "\rProcessing%-5s" "$DOTS"
        sleep 0.3
    done
done

if wait "$PID"; then
    printf "\r\033[K"
    echo "$OUTPUT_DIR/${NAME}_deepfilternet3.mp3"
    explorer.exe "$(wslpath -w "$OUTPUT_DIR")" >/dev/null 2>&1 &
else
    printf "\r\033[K"
    echo "Processing failed."
    cat "$LOG"
    exit 1
fi

