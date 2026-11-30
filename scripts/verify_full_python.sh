#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
WORKERS=${WORKERS:-4}
sh scripts/verify_quick.sh
"$PYTHON" -O code/validate_full_batch.py --out runs/full --workers "$WORKERS"
printf '%s\n' 'PASS: full verification. See runs/full/full_batch_validation.json.'
