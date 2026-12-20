#!/bin/bash

cd ~/SIH_ANC || exit 1

FILE="$1"
DOWNLOADS="/mnt/c/Users/GANESH/Downloads"

for AUDIO in "$DOWNLOADS/$FILE".*; do
    if [ -f "$AUDIO" ] && ffprobe -v error \
        -select_streams a:0 \
        -show_entries stream=codec_name \
        -of csv=p=0 "$AUDIO" | grep -q .; then

        echo "Detected file: $AUDIO"
        exec ./150recml_v2.sh "$AUDIO"
    fi
done

echo "ERROR: No matching audio or video file found."
