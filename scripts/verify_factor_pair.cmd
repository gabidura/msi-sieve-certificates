@echo off
setlocal
cd /d "%~dp0.."
if not defined PYTHON set "PYTHON=python"
if not defined WORKERS set "WORKERS=4"
"%PYTHON%" -O scripts\manifest.py || exit /b 1
where cl >nul 2>nul || (echo ERROR: open x64 Native Tools Command Prompt for Visual Studio & exit /b 1)
"%PYTHON%" -O scripts\validate_factor_pair.py --msvc --out runs\factor_pair --workers %WORKERS% || exit /b 1
echo PASS: full factor-pair regeneration. See runs\factor_pair\factor_pair_validation.json.
