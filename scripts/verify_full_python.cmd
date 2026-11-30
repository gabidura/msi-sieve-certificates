@echo off
setlocal
cd /d "%~dp0.."
if not defined PYTHON set "PYTHON=python"
if not defined WORKERS set "WORKERS=4"
call scripts\verify_quick.cmd || exit /b 1
"%PYTHON%" -O code\validate_full_batch.py --out runs\full --workers %WORKERS% || exit /b 1
echo PASS: full verification. See runs\full\full_batch_validation.json.
