#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd); cd "$ROOT"
umask 077
ML_SOURCE="$HOME/SIH_ANC/LIVECOM_COPY"
ML_ENV="$HOME/SIH_ANC/.venv_dfnet"
ASR_ENV="$ROOT/evaluation/wer/.venv"
for cmd in python3 curl ffmpeg ss; do command -v "$cmd" >/dev/null || { echo "Missing $cmd"; exit 1; }; done
for file in incoming_modules/M3/main.py incoming_modules/M3/requirements.txt ptt_asr_secure/server.py ptt_asr_secure/run.sh "$ML_SOURCE/dfn3-512-v1/denoiser_model.onnx"; do
  [[ -f "$file" ]] || { echo "Missing project asset: $file"; exit 1; }
done
if [[ ! -x "$ML_ENV/bin/python" ]]; then
 python3.12 -m venv "$ML_ENV"
 "$ML_ENV/bin/python" -m pip install -r installation/requirements_ml.txt
fi
if [[ ! -x "$ASR_ENV/bin/python" ]]; then
 python3.12 -m venv "$ASR_ENV"
 "$ASR_ENV/bin/python" -m pip install torch --index-url https://download.pytorch.org/whl/cpu
 "$ASR_ENV/bin/python" -m pip install -r installation/requirements_asr.txt
fi
PYTHONPATH="$ML_SOURCE" "$ML_ENV/bin/python" -c 'from deepfilter_stream import DeepFilterModel; import sounddevice'
"$ASR_ENV/bin/python" -m pip check
"$ASR_ENV/bin/python" - <<'PY'
from faster_whisper import WhisperModel
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
for name in ('small.en','base.en'):
    WhisperModel(name, device='cpu', compute_type='int8')
name='facebook/nllb-200-distilled-600M'
AutoTokenizer.from_pretrained(name, src_lang='eng_Latn')
AutoModelForSeq2SeqLM.from_pretrained(name)
PY
cd "$ROOT/incoming_modules/M3"
if [[ ! -x .venv/bin/python ]]; then
 python3 -m venv .venv
 .venv/bin/python -m pip install -r requirements.txt
fi
.venv/bin/python -m pip check
.venv/bin/python - <<'PY'
from pathlib import Path
import secrets
for name, value in {'.env':'JWT_SECRET='+secrets.token_hex(32)+'\nJWT_EXPIRY_MINUTES=120\n','.ml_token':secrets.token_urlsafe(48)}.items():
    p=Path(name)
    if not p.exists(): p.write_text(value)
    p.chmod(0o600)
PY
cd "$ROOT"
mkdir -p logs
chmod +x start.sh start_local.sh setup.sh
printf '%s\n' 'Setup checks complete.' 'For new accounts: (cd incoming_modules/M3 && .venv/bin/python seed_users.py)' 'Start: ./start.sh'
