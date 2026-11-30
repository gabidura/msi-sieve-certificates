@echo off
setlocal
cd /d "%~dp0.."
if not defined PYTHON set "PYTHON=python"
if not defined WORKERS set "WORKERS=4"
"%PYTHON%" -O scripts\manifest.py || exit /b 1
if exist runs\quick\verification.json del /q runs\quick\verification.json
if exist runs\quick\diagnostics\extended_validation.json del /q runs\quick\diagnostics\extended_validation.json
"%PYTHON%" -O code\verify.py --out runs\quick --workers %WORKERS% || exit /b 1
"%PYTHON%" -O code\generate_validation.py --out runs\quick\diagnostics || exit /b 1
echo PASS: quick verification. Full regeneration is separate.
