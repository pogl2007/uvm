@echo off
cd /d "%~dp0.."

echo ===== Spec tests: fields of every command (--test) =====
python src\main.py asm programs\spec.json out\spec.bin --test

echo.
echo Expected from the UVM specification:
echo A=6, B=627, C=423
echo A=21, B=367, C=277
echo A=2, B=586, C=802
echo A=15, B=78, C=665, D=201, E=552
