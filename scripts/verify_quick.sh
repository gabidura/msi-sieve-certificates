#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
WORKERS=${WORKERS:-4}
"$PYTHON" -O scripts/manifest.py
rm -f runs/quick/verification.json runs/quick/diagnostics/extended_validation.json
"$PYTHON" -O code/verify.py --out runs/quick --workers "$WORKERS"
"$PYTHON" -O code/generate_validation.py --out runs/quick/diagnostics
printf '%s\n' 'PASS: quick verification. Full regeneration is separate.'
