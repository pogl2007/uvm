@echo off
cd /d "%~dp0.."
echo Cyclic shift right of 32-bit words, programs\ror.json:
echo   values 320-325: 1, 74565, 240, 12345, 240, 67108863
echo   shifts 310-315: 1, 4, 4, 0, 36, 13
echo   results 330-335: ror(value, shift)
echo.
python src\main.py asm programs\ror.json out\ror.bin
python src\main.py run out\ror.bin out\ror.xml --range 310-335
