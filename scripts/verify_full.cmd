@echo off
setlocal
cd /d "%~dp0.."
call scripts\verify_quick.cmd || exit /b 1
call scripts\verify_factor_pair.cmd || exit /b 1
echo PASS: quick and full compiled verification.
