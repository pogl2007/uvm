@echo off
cd /d "%~dp0.."

echo ===== Assembler errors =====
for %%f in (programs\errors\*.json) do (
    echo --- %%f
    python src\main.py asm %%f out\error.bin
)

echo --- file not found
python src\main.py asm programs\nope.json out\error.bin
