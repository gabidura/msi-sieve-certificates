#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
sh scripts/verify_quick.sh
sh scripts/verify_factor_pair.sh
printf '%s\n' 'PASS: quick and full compiled verification.'
