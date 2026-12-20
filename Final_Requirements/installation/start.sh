#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
while true; do
 printf '\nADSS\n1. Start ADSS Application\n2. Run Automated Tests\n3. Run Performance Benchmark\n4. View Performance Report\n5. Exit\n'
 read -rp 'Select an option: ' choice || exit 0
 case "$choice" in
 1) bash start_local.sh || echo 'Application stopped or failed';;
 2) bash test.sh || echo 'Tests failed';;
 3) (source "$HOME/SIH_ANC/.venv_dfnet/bin/activate"; export PYTHONPATH="$HOME/SIH_ANC/LIVECOM_COPY" DEEPFILTER_STREAM_MODEL_DIR="$HOME/SIH_ANC/LIVECOM_COPY/dfn3-512-v1"; python nfr/benchmark.py) || echo 'Benchmark failed';;
 4) python3 nfr/show_report.py || echo 'Report unavailable';;
 5) exit 0;;
 *) echo 'Invalid option';;
 esac
done
