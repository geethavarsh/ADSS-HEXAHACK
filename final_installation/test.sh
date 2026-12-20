#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
export PYTHONPATH="$PWD/incoming_modules/M2:$PWD/incoming_modules/M4:${PYTHONPATH:-}"
evaluation/wer/.venv/bin/python -m pytest incoming_modules/M2/tests incoming_modules/M4/tests tests/test_ptt_control.py tests/test_asr_integration.py -v --cov="$PWD/incoming_modules/M2" --cov="$PWD/incoming_modules/M4/communication" --cov="$PWD/ptt_asr_v2_r5" --cov-config=nfr/coverage.ini --cov-report=term-missing --cov-report=html:nfr/coverage_integrated --cov-report=json:nfr/coverage_integrated.json
