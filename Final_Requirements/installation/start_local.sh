#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")" && pwd); cd "$ROOT"
umask 077
mkdir -p logs
for port in 8000 8765; do
 if ss -ltnH "sport = :$port" | grep -q .; then echo "Port $port already in use; stop existing server."; exit 1; fi
done
pids=()
cleanup(){ trap - EXIT INT TERM; for p in "${pids[@]}"; do kill -TERM -- "-$p" 2>/dev/null || true; done; wait || true; }
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
(cd incoming_modules/M3; exec setsid .venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000) >logs/r4_backend.log 2>&1 &
pids+=("$!")
(cd ptt_asr_secure; exec setsid bash run.sh) >logs/audio_engine.log 2>&1 &
pids+=("$!")
for i in $(seq 1 90); do
 for p in "${pids[@]}"; do kill -0 "$p" 2>/dev/null || { echo 'Startup failed; inspect logs/'; exit 1; }; done
 if curl -fsS http://127.0.0.1:8000/api/health >/dev/null 2>&1 && ss -ltnH 'sport = :8765' | grep -q .; then
  echo 'ADSS dashboard: http://127.0.0.1:8000'; echo 'Test transcript readiness in dashboard. Ctrl+C to stop.'
  wait -n "${pids[@]}"; exit $?
 fi
 sleep 1
done
echo 'Startup timed out; inspect logs/'; exit 1
