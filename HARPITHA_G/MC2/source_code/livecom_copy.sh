#!/bin/bash

cd "$HOME/SIH_ANC"
source .venv_dfnet/bin/activate

export PYTHONPATH="$HOME/SIH_ANC/LIVECOM_COPY:$PYTHONPATH"
export DEEPFILTER_STREAM_MODEL_DIR="$HOME/SIH_ANC/LIVECOM_COPY/dfn3-512-v1"

python -m deepfilter_stream.live "$@"
