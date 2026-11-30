#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
PYTHON=${PYTHON:-python3}
WORKERS=${WORKERS:-4}
CXX=${CXX:-g++}
"$PYTHON" -O scripts/manifest.py
"$PYTHON" -O scripts/validate_factor_pair.py --compiler "$CXX" --out runs/factor_pair --workers "$WORKERS"
printf '%s\n' 'PASS: full factor-pair regeneration. See runs/factor_pair/factor_pair_validation.json.'
